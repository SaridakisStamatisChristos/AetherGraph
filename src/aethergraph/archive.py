"""Validated project-copy migration and bounded ZIP interchange; never overwrite."""
from pathlib import Path
import tempfile
import zipfile
import stat
import re
import hashlib
from .io import Project,safe_path,read_bytes,write_json,atomic,backup_project
from .model import strict_json,digest
from .errors import GraphError

MAX_ARCHIVE=128*1024*1024
def validate_project(project):
    p=project if isinstance(project,Project) else Project(project)
    m=p.manifest();revisions=m.get("revisions",[])
    hashes=[r["hash"] for r in revisions]
    if not hashes or len(set(hashes))!=len(hashes) or m["active"] not in hashes:raise GraphError("invalid project revision manifest")
    previous=set()
    for r in revisions:
        if not re.fullmatch(r"[a-f0-9]{64}",r["hash"]) or (previous and r["parent"] not in previous) or (not previous and r["parent"] is not None):raise GraphError("invalid revision ancestry")
        p.graph(r["hash"]);previous.add(r["hash"])
    runs=m.get("runs",[])
    if len(set(runs))!=len(runs):raise GraphError("duplicate run")
    for rid in runs:
        if not re.fullmatch(r"[a-f0-9]{64}",rid):raise GraphError("invalid run ID")
        r=strict_json(read_bytes(safe_path(p.root,"runs/"+rid+".json")))
        if digest(r)!=rid or r["input_hash"] not in previous:raise GraphError("corrupt or stale run")
    for source in m.get("sources",[]):
        sid=source["source_hash"]
        if not re.fullmatch(r"[a-f0-9]{64}",sid) or source["graph_hash"] not in previous:raise GraphError("invalid source reference")
        if digest(strict_json(read_bytes(safe_path(p.root,"sources/"+sid+".json"))))!=sid:raise GraphError("corrupt source record")
    analyses=m.get("analyses",[])
    if len(set(analyses))!=len(analyses):raise GraphError("duplicate analysis")
    for aid in analyses:
        if not re.fullmatch(r"[a-f0-9]{64}",aid):raise GraphError("invalid analysis ID")
        data=p.analysis(aid)
        if data.get("schema")!="aether.graph.analysis/v1" or data.get("kind") not in ("experiment","replay"):raise GraphError("invalid analysis schema")
    from .timeline import presentation_tracks
    for rid,definition in m.get("timelines",{}).items():
        if rid not in runs:raise GraphError("unknown timeline run")
        r=strict_json(read_bytes(safe_path(p.root,"runs/"+rid+".json")));g=p.graph(r["input_hash"])
        if type(definition["frames"]) is not int or not 1<=definition["frames"]<=300 or type(definition["fps"]) is not int or not 1<=definition["fps"]<=60:raise GraphError("invalid timeline schedule")
        presentation_tracks(definition["keyframes"],definition["frames"],[n["id"] for n in g.to_dict()["nodes"]])
    ops=m.get("operations",[])
    if len(set(ops))!=len(ops):raise GraphError("duplicate operation")
    for jid in ops:
        if not re.fullmatch(r"[a-f0-9]{32}",jid):raise GraphError("invalid operation ID")
        job=strict_json(read_bytes(safe_path(p.root,"operations/"+jid+".json")))
        if job.get("id")!=jid or job.get("graph_hash") not in previous or job.get("status") not in ("completed","failed","cancelled","timeout") or ("run_id" in job and job["run_id"] not in runs) or ("analysis_id" in job and job["analysis_id"] not in analyses):raise GraphError("invalid operation record")
    return {"valid":True,"hash":m["active"],"revisions":len(hashes),"runs":len(runs),"schema":m["schema"]}

def migrate_copy(project,destination,target="aether.graph.project/v1"):
    if target!="aether.graph.project/v1":raise GraphError("unsupported migration target")
    p=project if isinstance(project,Project) else Project(project)
    validate_project(p);copy=backup_project(p,destination);return validate_project(copy)

def write_archive(project,path):
    import io
    p=project if isinstance(project,Project) else Project(project);path=Path(path)
    if path.exists():raise FileExistsError(path)
    with p._lock():
        validate_project(p);entries=[("project.json",safe_path(p.root,"project.json"))]
        for folder in ("graphs","runs","sources","operations","analyses"):
            root=safe_path(p.root,folder)
            if root.exists():
                for f in root.iterdir():entries.append((folder+"/"+f.name,safe_path(p.root,folder+"/"+f.name)))
        total=0;buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED) as z:
            for name,f in entries:
                raw=read_bytes(f);total+=len(raw)
                if total>MAX_ARCHIVE:raise GraphError("archive size limit")
                z.writestr(name,raw)
        atomic(path,buf.getvalue(),False)
    return path

def restore_archive(path,destination):
    path=Path(path);destination=Path(destination)
    if destination.exists():raise FileExistsError(destination)
    if path.stat().st_size>MAX_ARCHIVE:raise GraphError("archive size limit")
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)/"project";root.mkdir();seen=set();total=0
        with zipfile.ZipFile(path) as z:
            if len(z.infolist())>10000:raise GraphError("archive entry limit")
            for info in z.infolist():
                name=info.filename;total+=info.file_size
                if total>MAX_ARCHIVE or info.file_size>32*1024*1024 or info.flag_bits&1 or stat.S_ISLNK(info.external_attr>>16):raise GraphError("unsafe archive entry")
                if name!="project.json" and not re.fullmatch(r"(?:(?:graphs|runs|sources|analyses)/[a-f0-9]{64}|operations/[a-f0-9]{32})\.json",name):raise GraphError("unsafe archive path")
                if name.casefold() in seen:raise GraphError("duplicate archive path")
                seen.add(name.casefold())
                with z.open(info) as file:raw=file.read(32*1024*1024+1)
                if len(raw)!=info.file_size:raise GraphError("archive length mismatch")
                atomic(safe_path(root,name),raw,False)
        p=Project(root);validate_project(p)
        copy=backup_project(p,destination);return validate_project(copy)
