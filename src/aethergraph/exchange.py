from pathlib import Path
import hashlib
from .io import safe_path,write_json,read_bytes
from .model import strict_json,GraphSpec
from .errors import GraphError

def write_exchange(graph,directory,result=None,scene=None):
    p=Path(directory);p.mkdir(parents=True,exist_ok=False)
    files={"graph.json":graph.to_dict()}
    if result is not None:
        d=result.to_dict()
        if d["input_hash"]!=graph.hash:raise GraphError("result revision mismatch")
        files["result.json"]=result.to_wire()
    if scene is not None:
        if scene["graph_hash"]!=graph.hash:raise GraphError("scene revision mismatch")
        files["scene.json"]=scene
    checks={}
    for name,d in files.items():
        write_json(p/name,d,False);checks[name]=hashlib.sha256(read_bytes(p/name)).hexdigest()
    write_json(p/"manifest.json",dict(schema="aether.graph.exchange/v1",graph_hash=graph.hash,files=checks),False)
    return p

def read_exchange(directory):
    p=Path(directory); m=strict_json(read_bytes(p/"manifest.json"))
    if m.get("schema")!="aether.graph.exchange/v1" or "graph.json" not in m["files"]:raise GraphError("invalid exchange manifest")
    out={}
    for name,h in m["files"].items():
        if name not in ("graph.json","result.json","scene.json"):raise GraphError("unsupported artifact")
        raw=read_bytes(safe_path(p,name))
        if hashlib.sha256(raw).hexdigest()!=h:raise GraphError("artifact hash mismatch")
        out[name]=strict_json(raw)
    g=GraphSpec(out["graph.json"])
    if g.hash!=m["graph_hash"]:raise GraphError("semantic hash mismatch")
    for key,field in (("result.json","input_hash"),("scene.json","graph_hash")):
        if key in out and out[key][field]!=g.hash:raise GraphError("artifact revision mismatch")
    return g,out
