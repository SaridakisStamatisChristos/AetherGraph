"""Bounded local interchange and append-only workspace manifests."""
import csv
import hashlib
import io
import os
from pathlib import Path
import tempfile
from filelock import FileLock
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
    if format=="json":
        d=strict_json(raw)
        if options.get("record_import") is True:
            if not isinstance(d,dict):raise GraphError("graph object required")
            d["provenance"]={"raw_sha256":hashlib.sha256(raw).hexdigest(),"format":"json","source_provenance":d.get("provenance",{})}
        return GraphSpec(d)
    node_raw=read_bytes(options["nodes"]) if format=="csv" and "nodes" in options else None
    if format=="csv": d=csv_graph(raw,options,node_raw)
    elif format=="graphml": d=graphml(raw,options)
    else: raise GraphError("unsupported import format")
    transform=dict(options)
    if format=="csv" and "nodes" in transform:
        transform.pop("nodes");transform["nodes_sha256"]=hashlib.sha256(node_raw).hexdigest()
    d["provenance"]={"raw_sha256":hashlib.sha256(raw).hexdigest(),"transform_sha256":digest(transform),"format":format}
    if "nodes_sha256" in transform:d["provenance"]["nodes_sha256"]=transform["nodes_sha256"]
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

def csv_graph(raw,o,node_raw=None):
    schema=o.get("attribute_schema",{}); mapping=o.get("edge_attributes",{}); nm=o.get("node_attributes",{}); null=o.get("null_marker","")
    def attrs(row,m):
        missing=o.get("missing_marker")
        return {k:convert(row[col],schema[k],null) for k,col in m.items() if missing is None or row[col]!=missing}
    def mapped_rows(data,kind,convert_row):
        records=[]
        for i,row in enumerate(rows(data),2):
            try:records.append(convert_row(row))
            except (KeyError,ValueError,TypeError) as e:raise GraphError(f"CSV {kind} row {i}: {e}") from e
        return records
    try:
        edges=mapped_rows(raw,"edge",lambda r:dict(id=r[o["edge_id"]],source=r[o["source"]],target=r[o["target"]],attributes=attrs(r,mapping)))
        if "nodes" in o:
            nodes=mapped_rows(node_raw if node_raw is not None else read_bytes(o["nodes"]),"node",lambda r:dict(id=r[o["node_id"]],label=r[o["node_label"]] if "node_label" in o else r[o["node_id"]],attributes=attrs(r,nm)))
        elif o.get("discover_nodes") is True: nodes=[{"id":i} for i in sorted({e[k] for e in edges for k in ("source","target")})]
        else: raise GraphError("explicit node table or discovery required")
    except (KeyError,ValueError) as e: raise GraphError("CSV mapping/conversion failed: "+str(e)) from e
    return dict(schema="aether.graph/v1",kind=o["kind"],id=o.get("id","import"),attribute_schema=schema,nodes=nodes,edges=edges)

def graphml(raw,options=None):
    options=options or {}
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
    kind=options.get("kind",g.get("edgedefault")+"_multi")
    if not kind.startswith(g.get("edgedefault")+"_"):raise GraphError("GraphML direction mismatch")
    annotations=options.get("attribute_schema",{})
    for k,s in annotations.items():
        if k not in schema or s.get("type")!=schema[k]["type"]:raise GraphError("GraphML annotation mismatch")
        schema[k]=s
    return dict(schema="aether.graph/v1",kind=kind,id=g.get("id","import"),attribute_schema=schema,nodes=nodes,edges=edges)

def safe_path(root,relative):
    root=Path(root).resolve()
    if not isinstance(relative,str) or not relative or "\\" in relative or ":" in relative or relative.startswith("/") or any(x in ("",".","..") for x in relative.split("/")):raise GraphError("unsafe relative path")
    candidate=root
    for part in relative.split("/"):
        if part.endswith((".", " ")) or part.split(".")[0].upper() in {"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))}:raise GraphError("unsafe Windows path")
        if candidate.is_dir():
            for child in candidate.iterdir():
                if child.name.casefold()==part.casefold() and child.name!=part:raise GraphError("case-insensitive path collision")
        candidate=candidate/part
        if candidate.is_symlink() or getattr(candidate,"is_junction",lambda:False)():raise GraphError("symlink or junction forbidden")
        if not candidate.resolve().is_relative_to(root):raise GraphError("workspace escape")
    return candidate

class Project:
    def __init__(self,root):
        self.root=Path(root).resolve()
    def _lock(self):return FileLock(str(safe_path(self.root,".project.lock")),timeout=10)
    @classmethod
    def create(cls,root,graph):
        p=cls(root); p.root.mkdir(parents=True,exist_ok=False)
        p._blob(graph)
        provenance=graph.to_dict()["provenance"];sources=[]
        if provenance:
            source_id=digest(provenance);write_json(p.root/"sources"/(source_id+".json"),provenance,False)
            sources.append(dict(graph_hash=graph.hash,source_hash=source_id))
        write_json(p.root/"project.json",dict(schema="aether.graph.project/v1",active=graph.hash,revisions=[dict(hash=graph.hash,parent=None)],runs=[],sources=sources),False)
        return p
    def manifest(self):
        m=strict_json(read_bytes(safe_path(self.root,"project.json")))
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
        with self._lock():return self._commit(ops,expected_hash)
    def _commit(self,ops,expected_hash):
        m=self.manifest()
        if m["active"]!=expected_hash: raise Conflict("stale revision")
        g=edit_graph(self.graph(expected_hash),ops,expected_hash); self._blob(g)
        if self.manifest()!=m: raise Conflict("concurrent manifest change")
        if g.hash not in {r["hash"] for r in m["revisions"]}: m["revisions"].append(dict(hash=g.hash,parent=expected_hash))
        m["active"]=g.hash; write_json(safe_path(self.root,"project.json"),m)
        return g
    def record(self,result):
        with self._lock():return self._record(result)
    def _record(self,result):
        d=result.to_dict(); m=self.manifest()
        if d["input_hash"] not in {r["hash"] for r in m["revisions"]}: raise GraphError("unknown result revision")
        from .sdk import verify_result
        check=verify_result(self.graph(d["input_hash"]),result)
        if d.get("operation")!="completed" or (d.get("verification",{}).get("verified") is True and not check["verified"]):raise GraphError("result evidence rejected")
        run=digest(d); path=safe_path(self.root,"runs/"+run+".json")
        if not path.exists(): write_json(path,d,False)
        elif digest(strict_json(read_bytes(path)))!=run:raise GraphError("corrupt existing run blob")
        if run not in m["runs"]: m["runs"].append(run); write_json(self.root/"project.json",m)
        return run

    def record_analysis(self,kind,revision,spec,result):
        if kind not in ("experiment","replay"):raise GraphError("unsupported analysis kind")
        with self._lock():
            self.graph(revision);m=self.manifest()
            record={"schema":"aether.graph.analysis/v1","kind":kind,"graph_hash":revision,"spec":spec,"result":result}
            ident=digest(record);path=safe_path(self.root,"analyses/"+ident+".json")
            if not path.exists():write_json(path,record,False)
            elif digest(strict_json(read_bytes(path)))!=ident:raise GraphError("corrupt analysis")
            items=m.setdefault("analyses",[])
            if ident not in items:items.append(ident);write_json(safe_path(self.root,"project.json"),m)
            return ident
    def analysis(self,ident):
        if ident not in self.manifest().get("analyses",[]):raise GraphError("unknown analysis")
        data=strict_json(read_bytes(safe_path(self.root,"analyses/"+ident+".json")))
        if digest(data)!=ident:raise GraphError("analysis hash mismatch")
        self.graph(data["graph_hash"])
        return data
    def save_timeline(self,run_id,definition):
        with self._lock():
            m=self.manifest()
            if run_id not in m["runs"]:raise GraphError("unknown timeline run")
            r=strict_json(read_bytes(safe_path(self.root,"runs/"+run_id+".json")))
            if digest(r)!=run_id:raise GraphError("corrupt timeline run")
            from .timeline import presentation_tracks
            g=self.graph(r["input_hash"]);frames=definition["frames"];fps=definition["fps"]
            if type(frames) is not int or type(fps) is not int or not 1<=frames<=300 or not 1<=fps<=60:raise GraphError("invalid timeline schedule")
            presentation_tracks(definition["keyframes"],frames,[n["id"] for n in g.to_dict()["nodes"]])
            m.setdefault("timelines",{})[run_id]=definition
            write_json(safe_path(self.root,"project.json"),m)

    def record_operation(self,job):
        """Append a terminal job envelope separately from scientific run files."""
        if job.get("status") not in ("completed","failed","cancelled","timeout"):raise GraphError("terminal operation required")
        import re
        jid=job.get("id","")
        if not re.fullmatch(r"[a-f0-9]{32}",jid):raise GraphError("invalid job identity")
        with self._lock():
            m=self.manifest()
            if job["graph_hash"] not in {r["hash"] for r in m["revisions"]}:raise GraphError("unknown operation revision")
            path=safe_path(self.root,"operations/"+jid+".json")
            envelope={k:job[k] for k in ("id","status","method","graph_hash","run_id","analysis_id","progress","peak_rss_bytes","queued_at","started_at","finished_at","timeout_seconds") if k in job}
            if job["status"]!="completed":envelope["detail"]=job.get("detail")
            if path.exists():
                if strict_json(read_bytes(path))!=envelope:raise GraphError("terminal operation conflict")
            else:write_json(path,envelope,False)
            ids=m.setdefault("operations",[])
            if jid not in ids:ids.append(jid);write_json(safe_path(self.root,"project.json"),m)
        return jid

    def navigate(self,revision,expected_hash):
        with self._lock():
            m=self.manifest()
            if m["active"]!=expected_hash:raise Conflict("stale revision")
            self.graph(revision);m["active"]=revision
            write_json(safe_path(self.root,"project.json"),m)
            return self.graph(revision)
    def import_revision(self,graph,expected_hash):
        with self._lock():
            m=self.manifest()
            if m["active"]!=expected_hash:raise Conflict("stale revision")
            self._blob(graph)
            if graph.hash not in {r["hash"] for r in m["revisions"]}:m["revisions"].append(dict(hash=graph.hash,parent=expected_hash))
            provenance=graph.to_dict()["provenance"];source_id=digest(provenance)
            source_path=safe_path(self.root,"sources/"+source_id+".json")
            if not source_path.exists():write_json(source_path,provenance,False)
            m.setdefault("sources",[]).append(dict(graph_hash=graph.hash,source_hash=source_id))
            m["active"]=graph.hash;write_json(safe_path(self.root,"project.json"),m)
            return graph

def preview_import(path,format="json",options=None):
    try:
        g=load_graph(path,format,options)
        d=g.to_dict()
        return dict(valid=True,kind=g.kind,nodes=len(d["nodes"]),edges=len(d["edges"]),hash=g.hash,graph=d,diagnostics=[])
    except (ValueError,TypeError,KeyError,OSError) as e:
        return dict(valid=False,diagnostics=[dict(code="import_error",message=str(e))])

def export_csv(graph,directory):
    d=graph.to_dict();root=Path(directory);root.mkdir(parents=True,exist_ok=False)
    fields=sorted(d["attribute_schema"]);missing="__AETHER_MISSING__";null="__AETHER_NULL__"
    mapped={k:"attribute:"+k for k in fields}
    def value(x):
        if x is None:return null
        if type(x) is bool:return "true" if x else "false"
        return str(x)
    for name,base,records in (("nodes.csv",["id","label"],d["nodes"]),("edges.csv",["id","source","target"],d["edges"])):
        buf=io.StringIO(newline="");writer=csv.DictWriter(buf,fieldnames=base+list(mapped.values()));writer.writeheader()
        for rec in records:
            a=rec["attributes"]
            if any(type(x) is str and x in (missing,null) for x in a.values()):raise GraphError("CSV sentinel collision")
            writer.writerow({**{k:rec[k] for k in base},**{mapped[k]:value(a[k]) if k in a else missing for k in fields}})
        atomic(root/name,buf.getvalue().encode("utf-8"),False)
    options=dict(kind=d["kind"],id=d["id"],attribute_schema=d["attribute_schema"],edge_id="id",source="source",target="target",node_id="id",node_label="label",nodes="nodes.csv",edge_attributes=mapped,node_attributes=mapped,missing_marker=missing,null_marker=null)
    write_json(root/"mapping.json",options,False)
    return options

def export_graphml(graph,path):
    from xml.etree import ElementTree as XML
    d=graph.to_dict();namespace="http://graphml.graphdrawing.org/xmlns"
    XML.register_namespace("",namespace);tag=lambda name:"{"+namespace+"}"+name
    root=XML.Element(tag("graphml"));types={"int64":"long","float64":"double","bool":"boolean","text":"string"}
    keys={}
    for i,(name,s) in enumerate(sorted(d["attribute_schema"].items())):
        key="k"+str(i);keys[name]=key
        XML.SubElement(root,tag("key"),{"id":key,"for":"all","attr.name":name,"attr.type":types[s["type"]]})
    g=XML.SubElement(root,tag("graph"),{"id":d["id"],"edgedefault":"directed" if graph.directed else "undirected"})
    for name,records in (("node",d["nodes"]),("edge",d["edges"])):
        for r in records:
            if name=="node" and r["label"]!=r["id"]:raise GraphError("GraphML subset cannot preserve display label; export JSON")
            attrs={k:r[k] for k in (("id",) if name=="node" else ("id","source","target"))}
            el=XML.SubElement(g,tag(name),attrs)
            for k,v in r["attributes"].items():
                if v is None:raise GraphError("GraphML subset cannot represent explicit null; export JSON")
                child=XML.SubElement(el,tag("data"),{"key":keys[k]});child.text=("true" if v else "false") if type(v) is bool else str(v)
    # Graph kind and units are explicit companion metadata, not inferred.
    atomic(path,XML.tostring(root,encoding="utf-8",xml_declaration=True),False)
    return {"kind":graph.kind,"attribute_schema":d["attribute_schema"]}

def backup_project(project,destination):
    import shutil
    destination=Path(destination)
    if destination.exists():raise FileExistsError(destination)
    with project._lock():
        m=project.manifest()
        destination.mkdir(parents=True,exist_ok=False)
        for folder in ("graphs","runs","sources","operations","analyses"):
            src=safe_path(project.root,folder)
            if not src.exists():continue
            for p in src.iterdir():
                safe_path(project.root,folder+"/"+p.name)
                if not p.is_file():raise GraphError("unexpected project entry")
                atomic(destination/folder/p.name,read_bytes(p),False)
        write_json(destination/"project.json",m,False)
    restored=Project(destination)
    for rev in m["revisions"]:restored.graph(rev["hash"])
    return restored

    # Scene preferences are not part of graph identity.
def set_scene_preferences(project,revision,prefs):
    with project._lock():
        project.graph(revision)
        m=project.manifest();m.setdefault("scenes",{})[revision]=prefs
        write_json(safe_path(project.root,"project.json"),m)
