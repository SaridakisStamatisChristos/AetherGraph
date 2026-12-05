import networkx as nx
from .providers import network
from .model import numeric
from .errors import GraphError, Unsupported

def partition(groups):
    return sorted([sorted(c) for c in groups])

def structure(graph):
    g=network(graph)
    if graph.directed:
        weak=partition(nx.weakly_connected_components(g)); strong=partition(nx.strongly_connected_components(g))
        members={v:i for i,c in enumerate(strong) for v in c}
        mapping={}
        for e in graph.to_dict()["edges"]:
            u,v=members[e["source"]],members[e["target"]]
            if u!=v: mapping.setdefault((u,v),[]).append(e["id"])
        dag=nx.is_directed_acyclic_graph(g)
        return dict(weak=weak,strong=strong,condensation=[dict(source=u,target=v,edges=ids) for (u,v),ids in sorted(mapping.items())],topological=list(nx.lexicographical_topological_sort(g)) if dag else None,cycle=None if dag else [list(e) for e in nx.find_cycle(g)])
    return dict(components=partition(nx.connected_components(g)),bridges=None if graph.multi else sorted(g[u][v]["edge_id"] for u,v in nx.bridges(g)),articulations=None if graph.multi else sorted(nx.articulation_points(g)))

def forest(graph, field):
    if graph.directed or graph.multi: raise Unsupported("forest requires undirected simple graph")
    values=numeric(graph,field,"cost"); g=network(graph,values)
    uf=nx.utils.UnionFind(g.nodes); chosen=[]
    for e in sorted(graph.to_dict()["edges"],key=lambda e:(values[e["id"]],e["id"])):
        u,v=e["source"],e["target"]
        if uf[u]!=uf[v]: uf.union(u,v); chosen.append(e["id"])
    total=sum(values[i] for i in chosen)
    return dict(edges=chosen,total=total,components=partition(nx.connected_components(g)))

def flow(graph, source, sink, field):
    if not graph.directed or graph.multi: raise Unsupported("flow requires directed simple graph")
    cap=numeric(graph,field,"capacity")
    if any(type(w) is not int or w<0 for w in cap.values()): raise GraphError("nonnegative integral capacity required")
    g=network(graph,cap)
    if source not in g or sink not in g or source==sink: raise GraphError("invalid source/sink")
    value,flows=nx.maximum_flow(g,source,sink,capacity="value",flow_func=nx.algorithms.flow.edmonds_karp)
    cut,(s,t)=nx.minimum_cut(g,source,sink,capacity="value",flow_func=nx.algorithms.flow.edmonds_karp)
    if cut!=value: raise ArithmeticError("flow/cut mismatch")
    return dict(source=source,sink=sink,value=value,flows={e["id"]:flows[e["source"]][e["target"]] for e in graph.to_dict()["edges"]},cut=[sorted(s),sorted(t)])
