"""Same-origin local API with bounded mutations, durable job records and opaque artifact IDs."""
import asyncio
from pathlib import Path
import re
import secrets
import uuid
import hashlib
import tempfile
from contextlib import asynccontextmanager
from threading import RLock
from fastapi import FastAPI,Request,HTTPException
from . import __version__
from fastapi.responses import FileResponse,JSONResponse
from .io import Project,safe_path,write_json,read_bytes,load_graph,set_scene_preferences
from .model import GraphSpec,strict_json,digest
from .sdk import list_methods,GraphResult
from .examples import catalog
from .jobs import Jobs,now
from .errors import GraphError,Conflict
from .render import build_scene,render_scene
from .exchange import write_exchange

class Boundary:
    def __init__(self,app,hosts,token):self.app=app;self.hosts=hosts;self.token=token
    async def __call__(self,scope,receive,send):
        if scope["type"]!="http":return await self.app(scope,receive,send)
        headers={k.decode("latin1").lower():v.decode("latin1") for k,v in scope["headers"]};host=headers.get("host")
        async def fail(code,reason):await JSONResponse({"error":reason},status_code=code)(scope,receive,send)
        if host not in self.hosts:return await fail(403,"invalid host")
        if scope["method"] not in ("GET","HEAD"):
            if headers.get("origin")!="http://"+host or not secrets.compare_digest(headers.get("x-aether-token",""),self.token):return await fail(403,"origin/token required")
            if headers.get("content-type","").split(";")[0]!="application/json":return await fail(415,"JSON required")
            length=headers.get("content-length")
            if length is None or not length.isdecimal() or int(length)>4_000_000:return await fail(413,"body limit")
            raw=bytearray()
            while True:
                message=await receive()
                if message["type"]=="http.disconnect":return
                raw.extend(message.get("body",b""))
                if len(raw)>4_000_000:return await fail(413,"body limit")
                if not message.get("more_body",False):break
            if len(raw)!=int(length):return await fail(400,"body length mismatch")
            try:
                if not isinstance(strict_json(raw),dict):raise GraphError("JSON object required")
            except GraphError as e:return await fail(422,str(e))
            original=receive;done=False
            async def replay():
                nonlocal done
                if not done:done=True;return {"type":"http.request","body":bytes(raw),"more_body":False}
                return await original()
            receive=replay
        async def secured(message):
            if message["type"]=="http.response.start":
                message.setdefault("headers",[]).extend([(b"content-security-policy",b"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; connect-src 'self'"),(b"x-content-type-options",b"nosniff"),(b"cache-control",b"no-store")])
            await send(message)
        return await self.app(scope,receive,secured)

def wire(x):
    if type(x) is int and abs(x)>2**53-1:return str(x)
    if isinstance(x,dict):return {k:wire(v) for k,v in x.items()}
    if isinstance(x,list):return [wire(v) for v in x]
    return x

def create_app(workspace,port=8774):
    root=Path(workspace).resolve();root.mkdir(parents=True,exist_ok=True)
    jobroot=safe_path(root,".jobs");jobroot.mkdir(exist_ok=True)
    artroot=safe_path(root,".artifacts");artroot.mkdir(exist_ok=True)
    token=secrets.token_urlsafe(32);jobs=Jobs();lock=RLock();owners={};saved={};artifacts={}
    web=Path(__file__).with_name("web")
    allowed={f"127.0.0.1:{port}",f"localhost:{port}"}
    for path in jobroot.glob("*.json"):
        if path.is_symlink():continue
        row=strict_json(read_bytes(path))
        if row.get("status") in ("queued","running"):
            row.update(status="failed",detail={"reason":"server restarted before job completed"},finished_at=now());write_json(path,row)
        if row.get("status") in ("completed","failed","cancelled","timeout") and re.fullmatch(r"[A-Za-z0-9_-]{1,80}",row.get("project","")):
            p=Project(safe_path(root,row["project"]))
            if (p.root/"project.json").is_file():p.record_operation(row)
        saved[row["id"]]=row
    def file_hash(path):
        h=hashlib.sha256()
        with path.open("rb") as file:
            for block in iter(lambda:file.read(1024*1024),b""):h.update(block)
        return h.hexdigest()
    def register_artifact(aid,path,expected=None):
        h=file_hash(path)
        if expected is not None and h!=expected:raise GraphError("artifact hash mismatch")
        write_json(safe_path(artroot,aid+".json"),{"file":path.name,"sha256":h})
        artifacts[aid]=(path,h)
        return h
    for entry in artroot.glob("*.json"):
        if entry.is_symlink() or not re.fullmatch(r"[a-f0-9]{32}",entry.stem):continue
        try:
            meta=strict_json(read_bytes(entry));name=meta["file"]
            if not re.fullmatch(re.escape(entry.stem)+r"\.(svg|png|graph|zip)",name):continue
            path=safe_path(artroot,name)
            if path.is_file():artifacts[entry.stem]=(path,meta["sha256"])
        except (ValueError,OSError,KeyError,TypeError):continue
    def project(i):
        if not isinstance(i,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",i):raise GraphError("invalid project ID")
        p=Project(safe_path(root,i))
        if not p.root.joinpath("project.json").is_file():raise HTTPException(404,"project not found")
        return p
    def persist(j):
        r=jobs.get(j);i,method=owners[j]
        r["project"]=i;r["method"]=method
        if r["status"]=="completed" and not method.startswith("@"):
            if "run_id" not in jobs.records[j]:
                try:
                    rid=project(i).record(GraphResult.from_dict(r["detail"]));jobs.records[j]["run_id"]=rid
                except (ValueError,OSError,KeyError) as e:
                    jobs.records[j].update(status="failed",detail={"reason":"result persistence failed: "+str(e)})
                    r.update(jobs.records[j])
            if "run_id" in jobs.records[j]:r["run_id"]=jobs.records[j]["run_id"]
        if r["status"]=="completed" and method in ("@experiment","@replay"):
            if "analysis_id" not in jobs.records[j]:
                try:
                    aid=project(i).record_analysis(method[1:],r["graph_hash"],r["analysis_spec"],r["detail"])
                    jobs.records[j]["analysis_id"]=aid
                except (ValueError,OSError,KeyError) as e:
                    jobs.records[j].update(status="failed",detail={"reason":"analysis persistence failed: "+str(e)})
                    r.update(jobs.records[j])
            if "analysis_id" in jobs.records[j]:r["analysis_id"]=jobs.records[j]["analysis_id"]
        if r["status"]=="completed" and method=="@animation":
            detail=r["detail"];aid=detail["artifact_id"];path=safe_path(artroot,aid+".zip")
            try:
                if aid not in artifacts:register_artifact(aid,path,detail["sha256"])
                r["detail"]=dict(detail,url="/api/v1/artifacts/"+aid)
            except (ValueError,OSError,KeyError) as e:
                jobs.records[j].update(status="failed",detail={"reason":"artifact persistence failed: "+str(e)})
                r.update(jobs.records[j])
        # Persist only state transitions, not every poll.
        if saved.get(j)!=r:
            write_json(safe_path(jobroot,j+".json"),r)
            if r["status"] in ("completed","failed","cancelled","timeout"):project(i).record_operation(r)
            saved[j]=r
        return r
    def public_job(r):
        out=dict(r)
        if r.get("status")=="completed" and not r.get("method","").startswith("@"):
            out["detail"]=GraphResult.from_dict(r["detail"]).to_wire()
        elif r.get("status")=="completed":
            from .wire import encode_result
            out=encode_result(out)
        else:out=wire(out)
        return out
    async def pump():
        while True:
            with lock:
                jobs.poll()
                for j in list(owners):persist(j)
            await asyncio.sleep(.2)
    @asynccontextmanager
    async def life(app):
        task=asyncio.create_task(pump())
        try:yield
        finally:
            task.cancel()
            try:await task
            except asyncio.CancelledError:pass
            with lock:
                jobs.close()
                for j in owners:persist(j)
    app=FastAPI(lifespan=life,docs_url=None,redoc_url=None,version=__version__)
    app.add_middleware(Boundary,hosts=allowed,token=token)
    @app.exception_handler(GraphError)
    async def err(req,e):
        return JSONResponse({"error":str(e),"code":e.code},status_code=409 if isinstance(e,Conflict) else 429 if str(e)=="queue full" else 422)
    @app.get("/")
    def index():return FileResponse(web/"index.html")
    @app.get("/assets/{name}")
    def asset(name):
        if name=="cytoscape.min.js":return FileResponse(web/"vendor"/name,media_type="application/javascript")
        if name not in ("app.js","styles.css"):raise HTTPException(404)
        return FileResponse(web/name)
    @app.get("/api/v1/health")
    def health():return {"ready":True,"token":token}
    @app.get("/api/v1/capabilities")
    def capabilities():return list_methods()
    @app.get("/api/v1/examples")
    def examples():return {k:{"method":m,"options":o} for k,(g,m,o) in catalog().items()}
    @app.get("/api/v1/projects")
    def projects():return sorted(p.name for p in root.iterdir() if re.fullmatch(r"[A-Za-z0-9_-]{1,80}",p.name) and p.is_dir() and not p.is_symlink() and (p/"project.json").is_file())
    @app.post("/api/v1/projects")
    def create(body:dict):
        i=body.get("id","")
        if not isinstance(i,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",i):raise GraphError("invalid project ID")
        p=safe_path(root,i)
        with lock:
            if p.exists():raise Conflict("project already exists")
            if "graph" in body:g=GraphSpec(body["graph"])
            else:
                name=body.get("template","shortest-paths")
                if name not in catalog():raise GraphError("unknown template")
                g=catalog()[name][0]
            Project.create(p,g)
        return {"id":i,"hash":g.hash}
    @app.get("/api/v1/projects/{i}/graph")
    def graph(i:str,revision:str|None=None):
        p=project(i);g=p.graph(revision)
        return {"graph":g.to_dict(),"hash":g.hash,"manifest":p.manifest(),"methods":list_methods(g)}
    @app.post("/api/v1/projects/{i}/edits")
    def edits(i:str,body:dict):
        with lock:g=project(i).commit(body.get("operations",[]),body.get("expected_hash"))
        return {"graph":g.to_dict(),"hash":g.hash}
    @app.post("/api/v1/projects/{i}/navigate")
    def navigate(i:str,body:dict):
        with lock:g=project(i).navigate(body["revision"],body["expected_hash"])
        return {"hash":g.hash}
    @app.post("/api/v1/projects/{i}/imports")
    def imports(i:str,body:dict):
        p=project(i);fmt=body.get("format","json");content=body.get("content")
        if fmt not in ("json","csv","graphml") or not isinstance(content,str):raise GraphError("invalid import")
        opts=body.get("options",{})
        if not isinstance(opts,dict):raise GraphError("import options required")
        if "nodes" in opts:raise GraphError("browser cannot specify filesystem path")
        opts=dict(opts)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"graph";path.write_text(content,encoding="utf-8")
            if fmt=="csv" and "node_content" in body:
                if not isinstance(body["node_content"],str):raise GraphError("invalid node table")
                nodes=Path(tmp)/"nodes.csv";nodes.write_text(body["node_content"],encoding="utf-8");opts["nodes"]=str(nodes)
            if fmt=="json":opts["record_import"]=True
            g=load_graph(path,fmt,opts)
        if body.get("commit") is True:
            with lock:p.import_revision(g,body["expected_hash"])
        d=g.to_dict()
        return dict(graph=d,hash=g.hash,nodes=len(d["nodes"]),edges=len(d["edges"]),committed=body.get("commit") is True)
    def submit(i,body,method=None):
        with lock:
            if not body.get("revision"):raise GraphError("explicit revision required")
            g=project(i).graph(body["revision"]);method=method or body.get("method")
            opts=body.get("options",{})
            if not isinstance(method,str):raise GraphError("invalid job method")
            j=jobs.submit(g,method,opts,body.get("timeout",60));owners[j]=(i,method);persist(j)
        return {"job":j}
    @app.post("/api/v1/projects/{i}/runs")
    def runs(i:str,body:dict):
        if not isinstance(body.get("method"),str) or body["method"].startswith("@"):raise GraphError("invalid run method")
        return submit(i,body)
    @app.post("/api/v1/projects/{i}/experiments")
    def experiment(i:str,body:dict):return submit(i,body,"@experiment")
    @app.post("/api/v1/projects/{i}/replay")
    def replay(i:str,body:dict):return submit(i,body,"@replay")
    @app.get("/api/v1/jobs/{j}")
    def getjob(j:str):
        with lock:
            if j in owners:r=persist(j)
            elif j in saved:r=saved[j]
            else:raise HTTPException(404)
            return public_job(r)
    @app.post("/api/v1/jobs/{j}/cancel")
    def cancel(j:str,body:dict):
        with lock:
            if j not in owners:raise HTTPException(404)
            jobs.cancel(j);return public_job(persist(j))
    def result_data(p,r):
        if r not in p.manifest()["runs"]:raise HTTPException(404)
        d=strict_json(read_bytes(safe_path(p.root,"runs/"+r+".json")))
        if digest(d)!=r:raise GraphError("corrupt result")
        return GraphResult.from_dict(d)
    @app.get("/api/v1/projects/{i}/results/{r}")
    def result(i:str,r:str):return result_data(project(i),r).to_wire()
    @app.get("/api/v1/projects/{i}/analyses/{aid}")
    def analysis(i:str,aid:str):
        from .wire import encode_result
        return encode_result(project(i).analysis(aid))
    @app.post("/api/v1/projects/{i}/scene")
    def scene(i:str,body:dict):
        p=project(i);g=p.graph(body.get("revision"));r=result_data(p,body["run_id"]) if body.get("run_id") else None
        opts=body.get("options",{})
        if set(opts)-{"layout","seed","pinned","theme","width","height"}:raise GraphError("invalid scene options")
        s=build_scene(g,r,**opts)
        if body.get("save") is True:set_scene_preferences(p,g.hash,opts)
        return wire(s)
    @app.post("/api/v1/projects/{i}/timeline")
    def timeline(i:str,body:dict):
        from .timeline import presentation_tracks,frame_scene
        p=project(i);r=result_data(p,body["run_id"]);g=p.graph(r.to_dict()["input_hash"])
        frames=body.get("frames",60);frame=body.get("frame",0)
        if type(frames) is not int or type(frame) is not int or not 1<=frames<=300 or not 0<=frame<frames:raise GraphError("invalid timeline frame")
        scene=build_scene(g,r,**body.get("scene",{}));tracks=presentation_tracks(body.get("keyframes",[]),frames,[n["id"] for n in scene["nodes"]])
        if body.get("save") is True:
            p.save_timeline(body["run_id"],{"frames":frames,"fps":body.get("fps",30),"keyframes":body.get("keyframes",[]),"scene":body.get("scene",{})})
        return wire(frame_scene(scene,tracks,frame))
    @app.post("/api/v1/projects/{i}/animation")
    def animation(i:str,body:dict):
        p=project(i);r=result_data(p,body["run_id"]);g=p.graph(r.to_dict()["input_hash"]);aid=uuid.uuid4().hex
        frames=body.get("frames",60);fps=body.get("fps",30);scene=body.get("scene",{})
        if type(frames) is not int or type(fps) is not int or not 1<=frames<=300 or not 1<=fps<=60:raise GraphError("invalid animation budget")
        # Output path is server-issued, never accepted from the browser.
        options={"result":r.to_dict(),"directory":str(safe_path(artroot,aid)),"frames":frames,"fps":fps,"keyframes":body.get("keyframes",[]),"scene":scene,"video":body.get("video") is True}
        return submit(i,{"revision":g.hash,"options":options,"timeout":600},"@animation")
    @app.post("/api/v1/projects/{i}/exports")
    def exports(i:str,body:dict):
        p=project(i);g=p.graph(body.get("revision"));r=result_data(p,body["run_id"]) if body.get("run_id") else None
        fmt=body.get("format","svg")
        if fmt not in ("svg","png","json"):raise GraphError("unsupported export")
        aid=uuid.uuid4().hex;path=safe_path(artroot,aid+"."+("graph" if fmt=="json" else fmt))
        if fmt=="json":write_json(path,g.to_dict(),False)
        else:render_scene(build_scene(g,r,**body.get("options",{})),path,fmt)
        register_artifact(aid,path)
        return {"id":aid,"sha256":artifacts[aid][1],"url":"/api/v1/artifacts/"+aid}
    @app.get("/api/v1/artifacts/{i}")
    def artifact(i:str):
        if i not in artifacts:raise HTTPException(404)
        p,h=artifacts[i];p=safe_path(artroot,p.name)
        if file_hash(p)!=h:raise GraphError("artifact hash mismatch")
        return FileResponse(p,filename="aethergraph"+(".json" if p.suffix==".graph" else p.suffix),media_type="application/json" if p.suffix==".graph" else None)
    return app
