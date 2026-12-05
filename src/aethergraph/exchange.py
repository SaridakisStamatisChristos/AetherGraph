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
        from .model import digest
        if scene["graph_hash"]!=graph.hash or scene.get("scene_hash")!=digest({k:v for k,v in scene.items() if k!="scene_hash"}):raise GraphError("scene revision or content hash mismatch")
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
    if "scene.json" in out:
        from .model import digest
        scene=out["scene.json"]
        if scene.get("scene_hash")!=digest({k:v for k,v in scene.items() if k!="scene_hash"}):raise GraphError("scene identity mismatch")
    if "result.json" in out:
        from .sdk import GraphResult,verify_result
        r=GraphResult.from_dict(out["result.json"]);check=verify_result(g,r)
        if r.to_dict().get("verification",{}).get("verified") is True and not check["verified"]:raise GraphError("exchange witness rejected")
    return g,out
