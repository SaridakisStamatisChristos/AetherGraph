from dataclasses import dataclass, field
import json
import time
import networkx as nx
from .model import GraphSpec, canonical, digest, validate_graph, edit_graph
from .errors import GraphError, Unsupported
from .paths import paths
from .structure import structure, forest, flow
from .verification import flow_check, forest_check, path_check

METHODS={
    "traversal.bfs":("all",{"source","target","trace_limit"}),
    "traversal.dfs":("all",{"source","target","trace_limit"}),
    "shortest.dijkstra":("all",{"source","target","field","trace_limit"}),
    "shortest.bellman_ford":("directed",{"source","target","field","trace_limit"}),
    "structure.components":("all",set()),
    "spanning.kruskal":("undirected_simple",{"field"}),
    "flow.maximum":("directed_simple",{"source","sink","field"}),
}
def compatible(graph, domain):
    return domain=="all" or (domain=="directed" and graph.directed) or graph.kind==domain

def list_methods(graph=None):
    return [dict(id=k,domain=d,options=sorted(o),applicable=graph is None or compatible(graph,d),version="1") for k,(d,o) in METHODS.items()]

@dataclass(frozen=True)
class MethodRequest:
    method: str
    options: dict = field(default_factory=dict)

@dataclass(frozen=True)
class GraphResult:
    _json: str
    def to_dict(self): return json.loads(self._json)
    @classmethod
    def from_dict(cls,d): return cls(canonical(d))

def verify_result(graph,result):
    r=result.to_dict()
    if r.get("input_hash")!=graph.hash or r.get("options_hash")!=digest(r.get("options")): return {"verified":False,"reason":"revision or options mismatch"}
    m,p,o=r["method"],r["data"],r["options"]
    try:
        if m=="flow.maximum": ok=flow_check(graph,p,o["field"]) and p["source"]==o["source"] and p["sink"]==o["sink"]
        elif m=="spanning.kruskal": ok=forest_check(graph,p,o["field"])
        elif m in ("traversal.bfs","shortest.dijkstra","shortest.bellman_ford"):
            ok=p["source"]==o["source"] and p["target"]==o.get("target") and path_check(graph,p,o.get("field"))
        else: return {"verified":False,"reason":"independent witness not implemented for method"}
        return {"verified":bool(ok),"reason":None if ok else "witness rejected"}
    except (KeyError,TypeError,ValueError,ArithmeticError): return {"verified":False,"reason":"malformed witness"}

def run_algorithm(graph,request):
    m=request.method
    if m not in METHODS: raise Unsupported("method not registered")
    domain,allowed=METHODS[m]
    if not compatible(graph,domain): raise Unsupported("incompatible graph kind")
    o=json.loads(canonical(request.options))
    if set(o)-allowed: raise GraphError("unknown method option")
    start=time.perf_counter()
    try:
        if m.startswith(("traversal.","shortest.")): p=paths(graph,m.split(".")[1],**o)
        elif m=="structure.components": p=structure(graph)
        elif m=="spanning.kruskal": p=forest(graph,**o)
        elif m=="flow.maximum": p=flow(graph,**o)
        else: raise Unsupported(m)
    except TypeError as e: raise GraphError("invalid method options") from e
    r=dict(schema="aether.graph.result/v1",method=m,method_version="1",provider="aethergraph/networkx",provider_version=nx.__version__,input_hash=graph.hash,view_hash=graph.hash,options=o,options_hash=digest(o),operation="completed",scientific_status="provider_result_only",data=p,duration_seconds=time.perf_counter()-start)
    check=verify_result(graph,GraphResult.from_dict(r))
    if check["verified"]:
        float_domain=any(s["type"]=="float64" for s in graph.to_dict()["attribute_schema"].values())
        r["scientific_status"]="numeric_residual_checked" if float_domain else "exact_witness_checked"
    r["verification"]=check
    return GraphResult.from_dict(r)
