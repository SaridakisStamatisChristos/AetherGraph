"""Spawn workers: small control messages, bounded disk result, RSS watchdog."""
import multiprocessing as mp
import time
from datetime import datetime,timezone
import uuid
import hashlib
import tempfile
from pathlib import Path
from collections import deque
import psutil
from .model import canonical,strict_json,GraphSpec
from .sdk import MethodRequest,run_algorithm
from .errors import GraphError

MAX_OUTPUT=16*1024*1024
def now():return datetime.now(timezone.utc).isoformat()

def _worker(conn,graph,method,options,out,cancel,progress):
    try:
        g=GraphSpec(graph)
        def advance(done,total):
            with progress.get_lock():progress[0]=done;progress[1]=total
        if method=="@experiment":
            from .experiments import run_experiment
            r=run_experiment(g,options,progress=advance,cancelled=cancel.is_set)
        elif method=="@animation":
            from .render import animate,video
            from .sdk import GraphResult
            import shutil,zipfile
            directory=Path(options["directory"]);r0=GraphResult.from_dict(options["result"])
            frames=options["frames"];advance(0,frames)
            def frame_progress(done,total):advance(done,total)
            manifest=animate(g,r0,directory,frames,options["fps"],keyframes=options.get("keyframes"),cancelled=cancel.is_set,progress=frame_progress,**options.get("scene",{}))
            if not manifest["complete"]:conn.send(("cancelled",None));return
            video_status="not_requested"
            if options.get("video"):
                if shutil.which("ffmpeg") and shutil.which("ffprobe"):
                    video(directory,directory/"trace.mp4");video_status="complete"
                else:video_status="ffmpeg_unavailable"
            if cancel.is_set():conn.send(("cancelled",None));return
            archive=directory.with_suffix(".zip");partial=archive.with_suffix(".partial")
            try:
                with zipfile.ZipFile(partial,"x",compression=zipfile.ZIP_DEFLATED) as z:
                    for p in sorted(directory.iterdir()):
                        if p.is_file():z.write(p,p.name)
                partial.replace(archive)
            finally:
                partial.unlink(missing_ok=True)
            h=hashlib.sha256()
            with archive.open("rb") as file:
                for block in iter(lambda:file.read(1024*1024),b""):h.update(block)
            r={"artifact_id":directory.name,"sha256":h.hexdigest(),"frames":len(manifest["frames"]),"fps":manifest["fps"],"video":video_status}
        elif method=="@replay":
            from .experiments import replay
            r=replay(g,options["events"],options["queries"],progress=advance,cancelled=cancel.is_set)
        else:
            advance(0,1);r=run_algorithm(g,MethodRequest(method,options)).to_dict();advance(1,1)
        if cancel.is_set():
            conn.send(("cancelled",None));return
        raw=canonical(r).encode("utf-8")
        if len(raw)>MAX_OUTPUT:raise GraphError("job result output budget exceeded")
        from .io import atomic
        atomic(out,raw,False)
        conn.send(("completed",hashlib.sha256(raw).hexdigest()))
    except Exception as e:
        try:conn.send(("failed",{"reason":str(e)[:2048],"type":type(e).__name__}))
        except (BrokenPipeError,OSError):pass
    finally:conn.close()

class Jobs:
    def __init__(self,max_pending=2,memory_bytes=512*1024*1024):
        self.ctx=mp.get_context("spawn");self.pending=deque();self.records={};self.active=None;self.max_pending=max_pending
        if type(memory_bytes) is not int or memory_bytes<32*1024*1024:raise GraphError("invalid worker memory budget")
        self.memory_bytes=memory_bytes
    def submit(self,graph,method,options,timeout=60):
        self.poll()
        if len(self.records)>=1000:raise GraphError("job history limit; restart local server")
        if type(timeout) not in (int,float) or not 0<timeout<=600:raise GraphError("invalid timeout")
        if not isinstance(options,dict) or not isinstance(method,str):raise GraphError("invalid job request")
        if self.active and len(self.pending)>=self.max_pending:raise GraphError("queue full")
        doc=graph.to_dict()
        if len(canonical({"graph":doc,"options":options}).encode("utf-8"))>MAX_OUTPUT:raise GraphError("worker input budget exceeded")
        i=uuid.uuid4().hex;self.records[i]={"id":i,"status":"queued","graph_hash":graph.hash,"queued_at":now(),"timeout_seconds":timeout,"progress":{"done":0,"total":None}}
        if method in ("@experiment","@replay"):self.records[i]["analysis_spec"]=strict_json(canonical(options))
        self.pending.append((i,doc,method,options,timeout));self.poll();return i
    def _stop(self,status,detail=None):
        i,p,conn,start,timeout,tmp,cancel,progress=self.active
        if status=="cancelled":
            cancel.set();p.join(.2)
        else:p.join(.1)
        if p.is_alive():
            # Include children such as FFmpeg before terminating the worker.
            try:children=psutil.Process(p.pid).children(recursive=True)
            except (psutil.NoSuchProcess,psutil.AccessDenied):children=[]
            for child in reversed(children):
                try:child.terminate()
                except (psutil.NoSuchProcess,psutil.AccessDenied):pass
            p.terminate()
            _,alive=psutil.wait_procs(children,timeout=1)
            for child in alive:
                try:child.kill()
                except (psutil.NoSuchProcess,psutil.AccessDenied):pass
            psutil.wait_procs(alive,timeout=1)
        p.join(2)
        if p.is_alive():p.kill();p.join()
        conn.close();p.close();tmp.cleanup()
        self.records[i].update(status=status,detail=detail,finished_at=now());self.active=None
    def poll(self):
        if self.active:
            i,p,c,start,timeout,tmp,cancel,progress=self.active
            with progress.get_lock():done,total=progress[:]
            self.records[i]["progress"]={"done":done,"total":total or None}
            if time.perf_counter()-start>=timeout:self._stop("timeout",{"reason":"wall budget exceeded"})
            else:
                rss=0
                try:rss=psutil.Process(p.pid).memory_info().rss
                except (psutil.NoSuchProcess,psutil.AccessDenied):pass
                self.records[i]["peak_rss_bytes"]=max(rss,self.records[i].get("peak_rss_bytes",0))
                if rss>self.memory_bytes:self._stop("failed",{"reason":"worker RSS budget exceeded"})
                elif c.poll():
                    try:
                        status,data=c.recv()
                        if status=="completed":
                            path=Path(tmp.name)/"result.json"
                            with path.open("rb") as file:raw=file.read(MAX_OUTPUT+1)
                            if len(raw)>MAX_OUTPUT or hashlib.sha256(raw).hexdigest()!=data:raise GraphError("worker output integrity failure")
                            data=strict_json(raw)
                    except (EOFError,OSError,GraphError) as e:status,data="failed",{"reason":"worker result failure: "+str(e)}
                    self._stop(status,data)
                elif not p.is_alive():self._stop("failed",{"reason":"worker exited"})
        if not self.active and self.pending:
            i,g,m,o,t=self.pending.popleft()
            read,write=self.ctx.Pipe(duplex=False);tmp=tempfile.TemporaryDirectory(prefix="aethergraph-job-");cancel=self.ctx.Event();progress=self.ctx.Array("q",[0,0])
            p=self.ctx.Process(target=_worker,args=(write,g,m,o,str(Path(tmp.name)/"result.json"),cancel,progress))
            try:p.start()
            except Exception:
                read.close();write.close();p.close();tmp.cleanup();self.records[i].update(status="failed",detail={"reason":"spawn failed"},finished_at=now());return
            write.close();self.records[i].update(status="running",started_at=now());self.active=(i,p,read,time.perf_counter(),t,tmp,cancel,progress)
    def get(self,i):
        self.poll();return dict(self.records[i])
    def cancel(self,i):
        if self.active and self.active[0]==i:self._stop("cancelled")
        elif self.records[i]["status"]=="queued":
            self.pending=deque(x for x in self.pending if x[0]!=i);self.records[i].update(status="cancelled",finished_at=now(),detail={"reason":"cancelled before start"})
        return self.get(i)
    def close(self):
        for i,*_ in self.pending:self.records[i].update(status="cancelled",finished_at=now(),detail={"reason":"server shutdown"})
        self.pending.clear()
        if self.active:self._stop("cancelled")
