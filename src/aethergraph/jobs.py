"""Spawn worker lifecycle with bounded queue and explicit terminal status."""
import multiprocessing as mp
import time
import uuid
from .model import canonical,strict_json
from collections import deque
from .model import GraphSpec
from .sdk import MethodRequest,run_algorithm
from .errors import GraphError

def _worker(conn,graph,method,options):
    try:
        g=GraphSpec(graph)
        if method=="@experiment":
            from .experiments import run_experiment
            r=run_experiment(g,options)
        elif method=="@replay":
            from .experiments import replay
            r=replay(g,options["events"],options["queries"])
        else:r=run_algorithm(g,MethodRequest(method,options)).to_dict()
        if len(canonical(r).encode("utf-8"))>16*1024*1024:raise GraphError("job result output budget exceeded")
        conn.send(("completed",r))
    except Exception as e:conn.send(("failed",{"reason":str(e),"type":type(e).__name__}))
    finally:conn.close()

class Jobs:
    def __init__(self,max_pending=2):
        self.ctx=mp.get_context("spawn");self.pending=deque();self.records={};self.active=None;self.max_pending=max_pending
    def submit(self,graph,method,options,timeout=60):
        self.poll()
        if len(self.records)>=1000:raise GraphError("job history limit; restart local server")
        if type(timeout) not in (int,float) or not 0<timeout<=600:raise GraphError("invalid timeout")
        if self.active and len(self.pending)>=self.max_pending:raise GraphError("queue full")
        i=uuid.uuid4().hex; self.records[i]={"id":i,"status":"queued","graph_hash":graph.hash}
        self.pending.append((i,graph.to_dict(),method,options,timeout)); self.poll();return i
    def _stop(self,status,detail=None):
        i,p,conn,start,timeout=self.active
        if p.is_alive():p.terminate()
        p.join(2)
        if p.is_alive():p.kill();p.join()
        conn.close();p.close()
        self.records[i].update(status=status,detail=detail);self.active=None
    def poll(self):
        if self.active:
            i,p,c,start,timeout=self.active
            if time.monotonic()-start>=timeout:self._stop("timeout")
            elif c.poll():
                try: status,data=c.recv()
                except EOFError:status,data="failed",{"reason":"worker exited without result"}
                self._stop(status,data)
            elif not p.is_alive():self._stop("failed",{"reason":"worker exited"})
        if not self.active and self.pending:
            i,g,m,o,t=self.pending.popleft()
            read,write=self.ctx.Pipe(duplex=False);p=self.ctx.Process(target=_worker,args=(write,g,m,o))
            try:p.start()
            except Exception:
                read.close();write.close();p.close();self.records[i].update(status="failed",detail={"reason":"spawn failed"});return
            write.close();self.records[i]["status"]="running";self.active=(i,p,read,time.monotonic(),t)
    def get(self,i):
        self.poll();return dict(self.records[i])
    def cancel(self,i):
        if self.active and self.active[0]==i:self._stop("cancelled")
        elif self.records[i]["status"]=="queued":
            self.pending=deque(x for x in self.pending if x[0]!=i);self.records[i]["status"]="cancelled"
        return self.get(i)
    def close(self):
        for i,*_ in self.pending:self.records[i]["status"]="cancelled"
        self.pending.clear()
        if self.active:self._stop("cancelled")
