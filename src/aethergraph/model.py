"""Canonical immutable graph documents. No mutable provider object escapes."""
from dataclasses import dataclass
import hashlib
import json
import math
import unicodedata
from .errors import GraphError, Conflict

KINDS = {"directed_simple", "undirected_simple", "directed_multi", "undirected_multi"}
SAFE = 2**53-1
MAX_N, MAX_E = 20_000, 200_000

def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":"))

def digest(obj):
    return hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()

def strict_json(data):
    def pairs(xs):
        d = {}
        for k,v in xs:
            if k in d: raise GraphError("duplicate JSON key: "+k)
            d[k] = v
        return d
    def constant(s): raise GraphError("nonfinite JSON: "+s)
    try:
        if len(data) > 32*1024*1024: raise GraphError("JSON byte budget exceeded")
        def finite(s):
            v=float(s)
            if not math.isfinite(v):raise GraphError("nonfinite JSON number")
            return v
        obj=json.loads(data, object_pairs_hook=pairs, parse_constant=constant, parse_float=finite)
        stack=[(obj,0)]
        while stack:
            value,depth=stack.pop()
            if depth>32:raise GraphError("JSON depth limit")
            if isinstance(value,dict):stack.extend((v,depth+1) for v in value.values())
            elif isinstance(value,list):stack.extend((v,depth+1) for v in value)
        return obj
    except (ValueError, RecursionError, UnicodeError) as e:
        raise GraphError(str(e)) from e

def ident(s):
    if not isinstance(s,str) or not 1<=len(s.encode("utf-8"))<=256 or any(unicodedata.category(c) in {"Cc","Cs"} for c in s):
        raise GraphError("invalid identifier")
    return s

def bounded(x, depth=0):
    if depth>16: raise GraphError("metadata depth exceeded")
    if x is None or type(x) is bool: return
    if type(x) is int:
        if abs(x)>SAFE: raise GraphError("unsafe metadata integer")
    elif type(x) is float:
        if not math.isfinite(x): raise GraphError("nonfinite number")
    elif isinstance(x,str):
        if len(x.encode("utf-8"))>65536: raise GraphError("text too long")
    elif isinstance(x,list):
        if len(x)>20000: raise GraphError("metadata list too long")
        for y in x: bounded(y,depth+1)
    elif isinstance(x,dict):
        if len(x)>20000: raise GraphError("metadata map too large")
        for k,y in x.items(): ident(k); bounded(y,depth+1)
    else: raise GraphError("unsupported metadata")

def typed(v, spec):
    if v is None:
        if not spec.get("nullable", False): raise GraphError("nonnullable attribute")
        return None
    t=spec["type"]
    if t=="int64":
        if isinstance(v,str):
            try: i=int(v)
            except ValueError as e: raise GraphError("invalid decimal integer") from e
            if str(i)!=v or abs(i)<=SAFE: raise GraphError("noncanonical integer string")
            v=i
        if type(v) is not int or not -(2**63)<=v<2**63: raise GraphError("invalid int64")
        return str(v) if abs(v)>SAFE else v
    if t=="float64":
        if type(v) not in (int,float) or (type(v) is int and abs(v)>SAFE) or not math.isfinite(v):
            raise GraphError("invalid float64")
        return float(v) if v else 0.0
    if t=="bool" and type(v) is bool: return v
    if t=="text" and isinstance(v,str): bounded(v); return v
    raise GraphError("attribute type mismatch")

def normalize(doc):
    if not isinstance(doc,dict) or doc.get("schema")!="aether.graph/v1" or doc.get("kind") not in KINDS: raise GraphError("unsupported graph schema or kind")
    if set(doc)-{"schema","kind","id","attribute_schema","nodes","edges","metadata","provenance"}: raise GraphError("unknown graph field")
    schema=doc.get("attribute_schema",{})
    if not isinstance(schema,dict): raise GraphError("attribute schema must be object")
    for k,s in schema.items():
        ident(k)
        if not isinstance(s,dict) or s.get("type") not in {"int64","float64","text","bool"} or set(s)-{"type","unit","role","nullable"}: raise GraphError("invalid attribute schema")
        if "nullable" in s and type(s["nullable"]) is not bool: raise GraphError("invalid nullable")
        for field in ("unit","role"):
            if field in s and not isinstance(s[field],str): raise GraphError("invalid attribute annotation")
        bounded(s)
    def attrs(a):
        if not isinstance(a,dict) or set(a)-set(schema): raise GraphError("unknown attribute")
        return {k:typed(v,schema[k]) for k,v in a.items()}
    nodes,edges=doc.get("nodes"),doc.get("edges")
    if not isinstance(nodes,list) or not isinstance(edges,list) or len(nodes)>MAX_N or len(edges)>MAX_E: raise GraphError("graph budget or collection invalid")
    ns={}; es={}; seen=set()
    for n in nodes:
        if not isinstance(n,dict) or set(n)-{"id","label","attributes"}: raise GraphError("invalid node")
        i=ident(n.get("id")); label=n.get("label",i)
        if i in ns or not isinstance(label,str): raise GraphError("duplicate node or invalid label")
        bounded(label)
        ns[i]={"id":i,"label":label,"attributes":attrs(n.get("attributes",{}))}
    multi=doc["kind"].endswith("_multi"); directed=doc["kind"].startswith("directed")
    for e in edges:
        if not isinstance(e,dict) or set(e)-{"id","source","target","attributes"}: raise GraphError("invalid edge")
        i=ident(e.get("id")); u=ident(e.get("source")); v=ident(e.get("target"))
        if i in es or u not in ns or v not in ns: raise GraphError("duplicate edge or dangling endpoint")
        if not directed: u,v=sorted((u,v))
        if not multi and (u==v or (u,v) in seen): raise GraphError("simple graph rejects loops and parallel edges")
        seen.add((u,v)); es[i]={"id":i,"source":u,"target":v,"attributes":attrs(e.get("attributes",{}))}
    metadata=doc.get("metadata",{}); provenance=doc.get("provenance",{})
    if not isinstance(metadata,dict) or not isinstance(provenance,dict): raise GraphError("invalid metadata")
    bounded(metadata); bounded(provenance)
    return dict(schema="aether.graph/v1",kind=doc["kind"],id=ident(doc.get("id")),attribute_schema=schema,nodes=[ns[i] for i in sorted(ns)],edges=[es[i] for i in sorted(es)],metadata=metadata,provenance=provenance)

@dataclass(frozen=True, slots=True, init=False)
class GraphSpec:
    _json: str
    _hash: str
    _kind: str
    def __init__(self, doc):
        normalized=normalize(doc)
        object.__setattr__(self,"_json",canonical(normalized))
        object.__setattr__(self,"_kind",normalized["kind"])
        semantic={k:v for k,v in normalized.items() if k not in ("metadata","provenance")}
        object.__setattr__(self,"_hash",digest(semantic))
    @classmethod
    def from_dict(cls, doc): return cls(doc)
    def to_dict(self): return json.loads(self._json)
    @property
    def hash(self):
        return self._hash
    @property
    def kind(self): return self._kind
    @property
    def directed(self): return self.kind.startswith("directed")
    @property
    def multi(self): return self.kind.endswith("_multi")

def validate_graph(graph):
    return GraphSpec.from_dict(graph.to_dict() if isinstance(graph,GraphSpec) else graph)

def edit_graph(graph, operations, expected_hash):
    if graph.hash!=expected_hash: raise Conflict("expected graph hash does not match")
    d=graph.to_dict(); nodes={n["id"]:n for n in d["nodes"]}; edges={e["id"]:e for e in d["edges"]}
    if not isinstance(operations,list) or len(operations)>200000:raise GraphError("invalid edit transaction")
    for op in operations:
        if not isinstance(op,dict):raise GraphError("invalid edit operation")
        kind=op.get("kind")
        allowed={"add_node":{"kind","node"},"add_edge":{"kind","edge"},"remove_node":{"kind","node_id","cascade"},"remove_edge":{"kind","edge_id"},"set_edge_attribute":{"kind","edge_id","field","old","old_missing","new","remove_attribute"},"set_node_attribute":{"kind","node_id","field","old","old_missing","new","remove_attribute"}}
        if not isinstance(kind,str) or kind not in allowed or set(op)-allowed[kind]:raise GraphError("unknown edit kind or field")
        for flag in ("cascade","old_missing","remove_attribute"):
            if flag in op and type(op[flag]) is not bool:raise GraphError("invalid edit flag")
        if kind in ("add_node","add_edge"):
            key="node" if kind=="add_node" else "edge"; table=nodes if key=="node" else edges
            item=op[key]; i=ident(item.get("id"))
            if i in table: raise GraphError("duplicate edit identity")
            table[i]=dict(item)
        elif kind in ("remove_node","remove_edge"):
            key="node" if kind=="remove_node" else "edge"; table=nodes if key=="node" else edges; i=op[key+"_id"]
            if i not in table: raise GraphError("missing edit identity")
            if key=="node" and op.get("cascade") is True:
                edges={k:e for k,e in edges.items() if i not in (e["source"],e["target"])}
            del table[i]
        elif kind in ("set_edge_attribute","set_node_attribute"):
            key="edge" if kind=="set_edge_attribute" else "node"; table=edges if key=="edge" else nodes
            i=op[key+"_id"]; f=op["field"]
            if i not in table or f not in d["attribute_schema"]: raise GraphError("unknown attribute edit")
            a=dict(table[i].get("attributes",{}))
            if op.get("old_missing") is True:
                if f in a or "old" in op:raise Conflict("missing-value precondition mismatch")
            elif f not in a or "old" not in op or a[f]!=typed(op["old"],d["attribute_schema"][f]):
                raise Conflict("old value mismatch")
            if op.get("remove_attribute") is True:
                if f not in a:raise Conflict("attribute absent")
                del a[f]
            else:a[f]=typed(op["new"],d["attribute_schema"][f])
            table[i]=dict(table[i],attributes=a)
        else: raise GraphError("unknown edit kind")
    d["nodes"]=list(nodes.values()); d["edges"]=list(edges.values())
    return GraphSpec(d)

def numeric(graph, field, role=None):
    d=graph.to_dict(); s=d["attribute_schema"].get(field)
    if not s or s["type"] not in ("int64","float64") or (role and s.get("role") not in (None,role)):
        raise GraphError("explicit numeric field required")
    result={}
    for e in d["edges"]:
        v=e["attributes"].get(field)
        if v is None: raise GraphError("missing numeric attribute: "+e["id"])
        result[e["id"]]=int(v) if s["type"]=="int64" else v
    return result
