from dataclasses import dataclass, field
import json
import time
import sys
import platform
import importlib.metadata
import networkx as nx
from .model import GraphSpec, canonical, digest, validate_graph, edit_graph
from .errors import GraphError, Unsupported, NumericError
from .paths import paths
from .structure import structure, forest, flow
from .verification import flow_check, forest_check, path_check, signed_check, rank_check, partition_check
from .metrics import descriptive, centrality, pagerank, communities
from .reference import structure_check, dfs_check, centrality_check, descriptive_check

METHODS={
    "traversal.bfs":("all",{"source","target","trace_limit"}),
    "traversal.dfs":("all",{"source","target","trace_limit"}),
    "shortest.dijkstra":("all",{"source","target","field","trace_limit"}),
    "shortest.bellman_ford":("directed",{"source","target","field","trace_limit"}),
    "structure.components":("all",set()),
    "spanning.kruskal":("undirected_simple",{"field"}),
    "flow.maximum":("directed_simple",{"source","sink","field"}),
    "metrics.descriptive":("all",{"field"}),
    "metrics.centrality":("simple",set()),
    "metrics.pagerank":("all",{"field","alpha","tolerance","max_iter"}),
    "community.louvain":("undirected_simple",{"field","gamma","seed"}),
    "community.greedy":("undirected_simple",{"field","gamma","seed"}),
}
def compatible(graph, domain):
    return domain=="all" or (domain=="directed" and graph.directed) or (domain=="simple" and not graph.multi) or graph.kind==domain

METHOD_CONTRACTS={
    "traversal.bfs":("O(V+E)",["source"],"exact","bfs-vs-weight"),
    "traversal.dfs":("O(V+E)",["source"],"exact","shortest-paths"),
    "shortest.dijkstra":("O(E log E + V) lazy heap",["source","field"],"exact or numerical","shortest-paths"),
    "shortest.bellman_ford":("O(VE)",["source","field"],"exact or numerical","signed-path"),
    "structure.components":("O(V+E) provider; bounded reference",[],"structural","scc"),
    "spanning.kruskal":("O(E log E)",["field"],"exact or numerical","forest"),
    "flow.maximum":("O(VE²)",["source","sink","field"],"exact integral","flow"),
    "metrics.descriptive":("degree O(V+E); clustering degree-dependent",[],"numerical","er"),
    "metrics.centrality":("O(VE) unweighted; 2000-node cap",[],"numerical","centrality"),
    "metrics.pagerank":("O(iterations × (V+E))",[],"residual","pagerank"),
    "community.louvain":("heuristic; work depends on graph",[],"heuristic","communities"),
    "community.greedy":("heuristic; work depends on graph",[],"heuristic","communities")
}
def list_methods(graph=None):
    rows=[]
    for k,(d,o) in METHODS.items():
        applicable=graph is None or compatible(graph,d);complexity,required,evidence,example=METHOD_CONTRACTS[k]
        rows.append(dict(id=k,domain=d,options=sorted(o),required=required,applicable=applicable,reason=None if applicable else "incompatible graph kind",version="1",complexity=complexity,evidence=evidence,trace=k.startswith(("traversal.","shortest.")),example=example))
    return rows

@dataclass(frozen=True)
class MethodRequest:
    method: str
    options: dict = field(default_factory=dict)

@dataclass(frozen=True)
class GraphResult:
    _json: str
    def to_dict(self): return json.loads(self._json)
    def to_wire(self):
        from .wire import encode_result
        return encode_result(self.to_dict())
    @classmethod
    def from_dict(cls,d):
        from .wire import decode_result
        return cls(canonical(decode_result(d)))

def verify_result(graph,result):
    try:
        r=result.to_dict()
        if r.get("schema")!="aether.graph.result/v1" or r.get("operation")!="completed" or r.get("method_version")!="1" or r.get("input_hash")!=graph.hash or r.get("view_hash")!=graph.hash or r.get("options_hash")!=digest(r.get("options")):return {"verified":False,"reason":"revision, method version or options mismatch"}
        m,p,o=r["method"],r["data"],r["options"]
        if m not in METHODS or not compatible(graph,METHODS[m][0]) or set(o)-METHODS[m][1]:return {"verified":False,"reason":"unsupported method contract"}
        if m=="flow.maximum": ok=flow_check(graph,p,o["field"]) and p["source"]==o["source"] and p["sink"]==o["sink"]
        elif m=="spanning.kruskal": ok=forest_check(graph,p,o["field"])
        elif m=="shortest.bellman_ford":
            ok=p["source"]==o["source"] and p["target"]==o.get("target") and signed_check(graph,p,o["field"])
        elif m in ("traversal.bfs","shortest.dijkstra"):
            ok=p["source"]==o["source"] and p["target"]==o.get("target") and path_check(graph,p,o.get("field"))
        elif m=="traversal.dfs":ok=p["source"]==o["source"] and p["target"]==o.get("target") and dfs_check(graph,p)
        elif m=="structure.components":
            ok=structure_check(graph,p)
            if ok is None:return {"verified":False,"reason":"independent deletion oracle size budget"}
        elif m=="metrics.centrality":
            ok=centrality_check(graph,p)
            if ok is None:return {"verified":False,"reason":"independent centrality oracle size budget"}
        elif m=="metrics.descriptive":
            ok=descriptive_check(graph,p,o)
            if ok is None:return {"verified":False,"reason":"independent wedge oracle work budget"}
        elif m=="metrics.pagerank":
            if not p["converged"]:return {"verified":False,"reason":"PageRank did not converge within requested tolerance"}
            ok=rank_check(graph,p,o)
        elif m.startswith("community."):ok=partition_check(graph,p,o)
        else: return {"verified":False,"reason":"independent witness not implemented for method"}
        if ok and m in ("traversal.bfs","traversal.dfs"):
            from .trace import traversal_trace
            traversal_trace(graph,p)
        return {"verified":bool(ok),"reason":None if ok else "witness rejected"}
    except (KeyError,TypeError,ValueError,ArithmeticError): return {"verified":False,"reason":"malformed witness"}

def run_algorithm(graph,request):
    m=request.method
    if m not in METHODS: raise Unsupported("method not registered")
    domain,allowed=METHODS[m]
    if not compatible(graph,domain): raise Unsupported("incompatible graph kind")
    if not isinstance(request.options,dict):raise GraphError("method options must be an object")
    o=json.loads(canonical(request.options))
    if set(o)-allowed: raise GraphError("unknown method option")
    start=time.perf_counter()
    try:
        if m.startswith(("traversal.","shortest.")): p=paths(graph,m.split(".")[1],**o)
        elif m=="structure.components": p=structure(graph)
        elif m=="spanning.kruskal": p=forest(graph,**o)
        elif m=="flow.maximum": p=flow(graph,**o)
        elif m=="metrics.descriptive": p=descriptive(graph,**o)
        elif m=="metrics.centrality": p=centrality(graph)
        elif m=="metrics.pagerank": p=pagerank(graph,**o)
        elif m.startswith("community."): p=communities(graph,method=m.split(".")[1],**o)
        else: raise Unsupported(m)
    except TypeError as e: raise GraphError("invalid method options") from e
    r=dict(schema="aether.graph.result/v1",method=m,method_version="1",provider="aethergraph/networkx",provider_version=nx.__version__,input_hash=graph.hash,view_hash=graph.hash,options=o,options_hash=digest(o),operation="completed",scientific_status="provider_result_only",data=p,duration_seconds=time.perf_counter()-start)
    check=verify_result(graph,GraphResult.from_dict(r))
    if not check["verified"] and check["reason"] in ("witness rejected","malformed witness"):raise NumericError("scientific witness rejected: "+m)
    if check["verified"]:
        float_domain=any(s["type"]=="float64" for s in graph.to_dict()["attribute_schema"].values())
        r["scientific_status"]="numeric_residual_checked" if float_domain or m.startswith("metrics.") else "exact_witness_checked"
    if m.startswith("community."): r["scientific_status"]="heuristic" if p["modularity"] is not None else "undefined"
    if m=="metrics.pagerank": r["scientific_status"]="numeric_residual_checked" if check["verified"] and p["values"] else "undefined" if not p["values"] else "provider_result_only"
    if m=="metrics.pagerank" and not p["converged"]:r["scientific_status"]="approximate"
    r["verification"]=check
    r["environment"]={"python":sys.version.split()[0],"platform":platform.platform(),"dependencies":{name:importlib.metadata.version(name) for name in ("networkx","numpy","scipy")}}
    r["warnings"]=[]
    if not check["verified"]:r["warnings"].append({"code":"verification_unavailable_or_rejected","severity":"warning","message":check["reason"]})
    if p.get("trace_truncated"):r["warnings"].append({"code":"trace_truncated","severity":"info","message":"Recorded trace is a bounded prefix"})
    return GraphResult.from_dict(r)
