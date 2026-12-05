"""Single-user loopback API; no arbitrary browser paths."""
from pathlib import Path
import re
import secrets
from contextlib import asynccontextmanager
from threading import RLock
from fastapi import FastAPI,Request,HTTPException
from fastapi.responses import FileResponse,JSONResponse
from .io import Project,safe_path
from .model import GraphSpec
from .sdk import list_methods,GraphResult
from .examples import catalog
from .jobs import Jobs
from .errors import GraphError,Conflict

def wire(x):
    if type(x) is int and abs(x)>2**53-1:return str(x)
    if isinstance(x,dict):return {k:wire(v) for k,v in x.items()}
    if isinstance(x,list):return [wire(v) for v in x]
    return x

def create_app(workspace,port=8774):
    root=Path(workspace).resolve();root.mkdir(parents=True,exist_ok=True)
    token=secrets.token_urlsafe(32); jobs=Jobs(); lock=RLock(); owners={}
    web=Path(__file__).with_name("web")
    allowed={f"127.0.0.1:{port}",f"localhost:{port}"}
    @asynccontextmanager
    async def life(app):
        yield
        with lock:jobs.close()
    app=FastAPI(lifespan=life,docs_url=None,redoc_url=None)
    @app.middleware("http")
    async def boundary(req:Request,call):
        host=req.headers.get("host")
        if host not in allowed:return JSONResponse({"error":"invalid host"},status_code=403)
        if req.method not in ("GET","HEAD"):
            if req.headers.get("origin")!="http://"+host or req.headers.get("x-aether-token")!=token:return JSONResponse({"error":"origin/token required"},status_code=403)
            if req.headers.get("content-type","").split(";")[0]!="application/json":return JSONResponse({"error":"JSON required"},status_code=415)
            length=req.headers.get("content-length")
            if length is None or not length.isdecimal() or int(length)>4_000_000:return JSONResponse({"error":"body limit"},status_code=413)
        response=await call(req)
        response.headers["Content-Security-Policy"]="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'"
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["Cache-Control"]="no-store"
        return response
    @app.exception_handler(GraphError)
    async def err(req,e):
        return JSONResponse({"error":str(e),"code":e.code},status_code=409 if isinstance(e,Conflict) else 422)
    def project(i):
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",i):raise GraphError("invalid project ID")
        p=Project(safe_path(root,i))
        if not p.root.joinpath("project.json").is_file():raise HTTPException(404,"project not found")
        return p
    @app.get("/")
    def index():return FileResponse(web/"index.html")
    @app.get("/assets/{name}")
    def asset(name):
        if name not in ("app.js","styles.css"):raise HTTPException(404)
        return FileResponse(web/name)
    @app.get("/api/v1/health")
    def health():return {"ready":True,"token":token}
    @app.get("/api/v1/capabilities")
    def capabilities():return list_methods()
    @app.get("/api/v1/examples")
    def examples():return list(catalog())
    @app.get("/api/v1/projects")
    def projects():return sorted(p.name for p in root.iterdir() if p.is_dir() and not p.is_symlink() and (p/"project.json").is_file())
    @app.post("/api/v1/projects")
    def create(body:dict):
        i=body.get("id","")
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",i):raise GraphError("invalid project ID")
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
    @app.post("/api/v1/projects/{i}/runs")
    def runs(i:str,body:dict):
        with lock:
            if not body.get("revision"):raise GraphError("explicit revision required")
            g=project(i).graph(body["revision"]);j=jobs.submit(g,body.get("method"),body.get("options",{}),body.get("timeout",60));owners[j]=i
        return {"job":j}
    @app.get("/api/v1/jobs/{j}")
    def getjob(j:str):
        with lock:
            if j not in owners:raise HTTPException(404)
            r=jobs.get(j)
            if r["status"]=="completed":
                rid=project(owners[j]).record(GraphResult.from_dict(r["detail"]));r["run_id"]=rid
            return wire(r)
    @app.post("/api/v1/jobs/{j}/cancel")
    def cancel(j:str,body:dict):
        with lock:
            if j not in owners:raise HTTPException(404)
            return wire(jobs.cancel(j))
    @app.get("/api/v1/projects/{i}/results/{r}")
    def result(i:str,r:str):
        from .io import read_bytes
        from .model import strict_json,digest
        p=project(i)
        if r not in p.manifest()["runs"]:raise HTTPException(404)
        d=strict_json(read_bytes(safe_path(p.root,"runs/"+r+".json")))
        if digest(d)!=r:raise GraphError("corrupt result")
        return wire(d)
    return app
