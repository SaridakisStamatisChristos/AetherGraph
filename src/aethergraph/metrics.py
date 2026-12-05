"""Network science contracts. Layout is never a metric."""
import math
import networkx as nx
from .errors import GraphError, Unsupported
from .providers import network
from .model import numeric
from .structure import partition

def descriptive(graph,field=None):
    g=network(graph); n=len(g); m=g.number_of_edges()
    result=dict(nodes=n,edges=m,degree=dict(g.degree()),density=None if graph.multi or n<2 else (1 if graph.directed else 2)*m/(n*(n-1)))
    result["density_reason"]="multigraph or fewer than two nodes" if result["density"] is None else None
    if graph.directed:
        result.update(in_degree=dict(g.in_degree()),out_degree=dict(g.out_degree()))
        result["component_sizes"]=sorted(map(len,nx.weakly_connected_components(g)),reverse=True)
        if not graph.multi:
            result["normalized_in_degree"]={v:(x/(n-1) if n>1 else 0) for v,x in g.in_degree()}
            result["normalized_out_degree"]={v:(x/(n-1) if n>1 else 0) for v,x in g.out_degree()}
    else:
        result["component_sizes"]=sorted(map(len,nx.connected_components(g)),reverse=True)
        if not graph.multi:result["normalized_degree"]={v:(x/(n-1) if n>1 else 0) for v,x in g.degree()}
    if field is not None:
        w=numeric(graph,field,"strength"); wg=network(graph,w)
        result["strength"]=dict(wg.degree(weight="value"))
        result["strength_unit"]=graph.to_dict()["attribute_schema"][field].get("unit","declared edge units")
        if graph.directed:
            result["in_strength"]=dict(wg.in_degree(weight="value"));result["out_strength"]=dict(wg.out_degree(weight="value"))
    hist={}
    for d in result["degree"].values(): hist[str(d)]=hist.get(str(d),0)+1
    result["degree_histogram"]=hist
    if not graph.directed and not graph.multi:
        c=nx.clustering(g); triples=sum(d*(d-1)//2 for _,d in g.degree())
        pairs=[(g.degree(u),g.degree(v)) for u,v in g.edges()]
        oriented=pairs+[(v,u) for u,v in pairs]
        assort=None
        if oriented:
            mu=sum(u for u,v in oriented)/len(oriented)
            denom=sum((u-mu)**2 for u,v in oriented)
            if denom: assort=sum((u-mu)*(v-mu) for u,v in oriented)/denom
        result.update(clustering=c,average_clustering=sum(c.values())/n if n else None,average_clustering_reason=None if n else "empty graph",transitivity=nx.transitivity(g) if triples else None,transitivity_reason=None if triples else "no connected triples",assortativity=assort,assortativity_reason="constant degree or empty" if assort is None else None)
    return result

def centrality(graph):
    if graph.multi: raise Unsupported("centralities require simple graph")
    g=network(graph); rev=g.reverse(copy=False) if graph.directed else g
    if len(g)>2000 or len(g)*max(1,g.number_of_edges())>20_000_000: raise GraphError("centrality work budget exceeded")
    return dict(closeness=nx.closeness_centrality(rev,wf_improved=True),harmonic=nx.harmonic_centrality(rev),betweenness=nx.betweenness_centrality(g,normalized=True),convention="outward unweighted WF; harmonic unnormalized; normalized betweenness")

def pagerank(graph,field=None,alpha=.85,tolerance=1e-10,max_iter=1000):
    if not 0<=alpha<1 or not 0<tolerance<=.01 or type(max_iter) is not int or not 1<=max_iter<=10000: raise GraphError("invalid PageRank options")
    w=None if field is None else numeric(graph,field,"strength")
    if w is not None and any(x<0 for x in w.values()): raise GraphError("negative strength")
    g=network(graph,w); ns=list(g); n=len(ns)
    if max_iter*(n+g.number_of_edges())>200_000_000:raise GraphError("PageRank work budget exceeded")
    if not n:return dict(values={},residual=None,converged=True,iterations=0,reason="empty graph")
    adj={u:[] for u in ns}
    for e in graph.to_dict()["edges"]:
        u,v,i=e["source"],e["target"],e["id"]; value=1 if w is None else w[i]
        adj[u].append((v,value))
        if not graph.directed and u!=v: adj[v].append((u,value))
    trans={}
    for u,a in adj.items():
        total=sum(v for _,v in a)
        if isinstance(total,float) and not math.isfinite(total): raise GraphError("strength sum overflow")
        trans[u]=[(v,x/total) for v,x in a] if total else []
    def step(r):
        dangling=sum(r[u] for u in ns if not trans[u]); out=dict.fromkeys(ns,(1-alpha+alpha*dangling)/n)
        for u in ns:
            for v,p in trans[u]: out[v]+=alpha*r[u]*p
        return out
    r=dict.fromkeys(ns,1/n); history=[]
    for i in range(max_iter):
        nxt=step(r); delta=sum(abs(nxt[u]-r[u]) for u in ns); r=nxt; history.append(delta)
        if delta<=tolerance: break
    checked=step(r)
    residual=sum(abs(checked[u]-r[u]) for u in ns)
    return dict(values=r,residual=residual,iterations=len(history),converged=residual<=tolerance,history=history)

def modularity(graph,groups,field=None,gamma=1.0):
    w=None if field is None else numeric(graph,field,"strength"); es=graph.to_dict()["edges"]
    if w is None:w={e["id"]:1 for e in es}
    total=sum(w.values())
    if not total:return None
    members={v:i for i,c in enumerate(groups) for v in c}; deg=[0]*len(groups); internal=[0]*len(groups)
    for e in es:
        u,v=members[e["source"]],members[e["target"]]; x=w[e["id"]]
        deg[u]+=x; deg[v]+=x
        if u==v: internal[u]+=x
    return sum(a/total-gamma*(b/(2*total))**2 for a,b in zip(internal,deg))

def communities(graph,field=None,gamma=1.0,seed=0,method="louvain"):
    if graph.directed or graph.multi: raise Unsupported("communities require undirected simple graph")
    if not math.isfinite(gamma) or gamma<=0 or type(seed) is not int: raise GraphError("invalid community options")
    w=None if field is None else numeric(graph,field,"strength")
    if w is not None and any(x<0 for x in w.values()): raise GraphError("negative strength")
    g=network(graph,w); weight=None if w is None else "value"
    if not g.size(weight=weight): groups=[[v] for v in g]; score=None
    else:
        if method=="louvain": groups=partition(nx.community.louvain_communities(g,weight=weight,resolution=gamma,seed=seed))
        elif method=="greedy": groups=partition(nx.community.greedy_modularity_communities(g,weight=weight,resolution=gamma))
        else: raise GraphError("unknown community method")
        score=modularity(graph,groups,field,gamma)
    return dict(groups=groups,modularity=score,reason="zero total strength" if score is None else None,seed=seed,gamma=gamma,heuristic=True)
