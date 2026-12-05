"""Bounded local interchange and append-only workspace manifests."""
import csv
import hashlib
import io
import os
from pathlib import Path
import tempfile
from defusedxml import ElementTree as ET
from .model import GraphSpec, strict_json, canonical, digest, edit_graph
from .errors import GraphError, Conflict

LIMIT=32*1024*1024
def read_bytes(path):
    with open(path,"rb") as f: b=f.read(LIMIT+1)
    if len(b)>LIMIT: raise GraphError("file byte budget exceeded")
    return b

def atomic(path, data, overwrite=True):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix=".aether-")
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        if overwrite: os.replace(tmp,path)
        else: os.link(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def write_json(path,d,overwrite=True):
    atomic(path,(canonical(d)+"\n").encode("utf-8"),overwrite)

def load_graph(path,format="json",options=None):
    raw=read_bytes(path); options=options or {}
    if format=="json": return GraphSpec(strict_json(raw))
    if format=="csv": d=csv_graph(raw,options)
    elif format=="graphml": d=graphml(raw)
    else: raise GraphError("unsupported import format")
    d["provenance"]={"raw_sha256":hashlib.sha256(raw).hexdigest(),"transform_sha256":digest(options),"format":format}
    return GraphSpec(d)

def save_graph(graph,path,overwrite=False):
    write_json(path,graph.to_dict(),overwrite)

def rows(raw):
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    keys=reader.fieldnames
    if not keys or len(keys)>256 or len(keys)!=len(set(keys)): raise GraphError("invalid CSV header")
    out=[]
    for i,r in enumerate(reader,2):
        if i>200002 or None in r or any(v is None or len(v)>65536 for v in r.values()): raise GraphError("invalid CSV row "+str(i))
        out.append(r)
    return out

def convert(v,s,null):
    if v==null:
        if not s.get("nullable",False): raise GraphError("null in nonnullable field")
        return None
    t=s["type"]
    if t=="int64": return int(v)
    if t=="float64": return float(v)
    if t=="bool":
        if v not in ("true","false"): raise GraphError("invalid boolean")
        return v=="true"
    return v

def csv_graph(raw,o):
    schema=o.get("attribute_schema",{}); mapping=o.get("edge_attributes",{}); nm=o.get("node_attributes",{}); null=o.get("null_marker","")
    def attrs(row,m):
        return {k:convert(row[col],schema[k],null) for k,col in m.items()}
    try:
        edges=[dict(id=r[o["edge_id"]],source=r[o["source"]],target=r[o["target"]],attributes=attrs(r,mapping)) for r in rows(raw)]
        if "nodes" in o:
            nodes=[dict(id=r[o["node_id"]],attributes=attrs(r,nm)) for r in rows(read_bytes(o["nodes"]))]
        elif o.get("discover_nodes") is True: nodes=[{"id":i} for i in sorted({e[k] for e in edges for k in ("source","target")})]
        else: raise GraphError("explicit node table or discovery required")
    except (KeyError,ValueError) as e: raise GraphError("CSV mapping/conversion failed: "+str(e)) from e
    return dict(schema="aether.graph/v1",kind=o["kind"],id=o.get("id","import"),attribute_schema=schema,nodes=nodes,edges=edges)

def graphml(raw):
    try: root=ET.fromstring(raw,forbid_dtd=True,forbid_entities=True,forbid_external=True)
    except Exception as e: raise GraphError("unsafe or malformed GraphML") from e
    ns="{http://graphml.graphdrawing.org/xmlns}"
    if root.tag!=ns+"graphml": raise GraphError("GraphML namespace required")
    if any(c.tag not in (ns+"key",ns+"graph") for c in root): raise GraphError("unsupported GraphML root element")
    gs=root.findall(ns+"graph")
    if len(gs)!=1: raise GraphError("one graph required")
    g=gs[0]
    if g.get("edgedefault") not in ("directed","undirected"): raise GraphError("explicit direction required")
    keys={}; schema={}
    for k in root.findall(ns+"key"):
        name=k.get("attr.name"); kid=k.get("id"); typ={"int":"int64","long":"int64","float":"float64","double":"float64","string":"text","boolean":"bool"}.get(k.get("attr.type"))
        if not name or not kid or not typ or name in schema or kid in keys or len(k): raise GraphError("unsupported GraphML key")
        keys[kid]=(name,k.get("for","all")); schema[name]={"type":typ}
    nodes=[]; edges=[]
    for c in g:
        t=c.tag.removeprefix(ns)
        if t not in ("node","edge") or "directed" in c.attrib or not c.get("id"): raise GraphError("unsupported GraphML graph element")
        a={}
        for item in c:
            if item.tag!=ns+"data" or len(item) or item.get("key") not in keys: raise GraphError("unsupported GraphML data")
            name,scope=keys[item.get("key")]
            if scope not in ("all",t) or name in a: raise GraphError("invalid key scope or duplicate data")
            a[name]=convert(item.text or "",schema[name],None)
        if t=="node": nodes.append(dict(id=c.get("id"),attributes=a))
        else: edges.append(dict(id=c.get("id"),source=c.get("source"),target=c.get("target"),attributes=a))
    # GraphML is explicitly imported as multi, preserving every edge identity.
    return dict(schema="aether.graph/v1",kind=g.get("edgedefault")+"_multi",id=g.get("id","import"),attribute_schema=schema,nodes=nodes,edges=edges)

def safe_path(root,relative):
    root=Path(root).resolve(); p=Path(relative)
    if not relative or p.is_absolute() or p.drive or "\\" in str(relative) or ":" in str(relative) or any(x in (".","..") for x in p.parts): raise GraphError("unsafe relative path")
    candidate=root/p
    if not candidate.resolve().is_relative_to(root): raise GraphError("workspace escape")
    return candidate

class Project:
    def __init__(self,root): self.root=Path(root).resolve()
    @classmethod
    def create(cls,root,graph):
        p=cls(root); p.root.mkdir(parents=True,exist_ok=False)
        p._blob(graph)
        write_json(p.root/"project.json",dict(schema="aether.graph.project/v1",active=graph.hash,revisions=[dict(hash=graph.hash,parent=None)],runs=[]),False)
        return p
    def manifest(self):
        m=strict_json(read_bytes(self.root/"project.json"))
        if m.get("schema")!="aether.graph.project/v1": raise GraphError("unsupported project schema")
        return m
    def _blob(self,g):
        path=safe_path(self.root,"graphs/"+g.hash+".json")
        if not path.exists(): save_graph(g,path)
        elif load_graph(path).hash!=g.hash: raise GraphError("corrupt graph blob")
    def graph(self,revision=None):
        m=self.manifest(); h=revision or m["active"]
        if h not in {r["hash"] for r in m["revisions"]}: raise GraphError("unknown revision")
        g=load_graph(safe_path(self.root,"graphs/"+h+".json"))
        if g.hash!=h: raise GraphError("corrupt graph hash")
        return g
    def commit(self,ops,expected_hash):
        m=self.manifest()
        if m["active"]!=expected_hash: raise Conflict("stale revision")
        g=edit_graph(self.graph(expected_hash),ops,expected_hash); self._blob(g)
        if self.manifest()!=m: raise Conflict("concurrent manifest change")
        if g.hash!=expected_hash: m["revisions"].append(dict(hash=g.hash,parent=expected_hash))
        m["active"]=g.hash; write_json(self.root/"project.json",m)
        return g
    def record(self,result):
        d=result.to_dict(); m=self.manifest()
        if d["input_hash"] not in {r["hash"] for r in m["revisions"]}: raise GraphError("unknown result revision")
        run=digest(d); path=safe_path(self.root,"runs/"+run+".json")
        if not path.exists(): write_json(path,d,False)
        if run not in m["runs"]: m["runs"].append(run); write_json(self.root/"project.json",m)
        return run
