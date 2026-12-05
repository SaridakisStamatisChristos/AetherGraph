import networkx as nx
from .model import GraphSpec
from .errors import GraphError

def make_graph(spec):
    family=spec.get("family"); n=spec.get("n"); seed=spec.get("seed",0)
    if type(n) is not int or not 0<=n<=2000 or type(seed) is not int: raise GraphError("invalid generation budget or seed")
    if family=="er":
        p=spec.get("p")
        if type(p) not in (int,float) or not 0<=p<=1 or n*(n-1)//2>2_000_000 or n*(n-1)//2*p>200_000: raise GraphError("invalid ER parameters")
        g=nx.gnp_random_graph(n,p,seed=seed)
    elif family=="ba":
        m=spec.get("m")
        if type(m) is not int or not 1<=m<n or m*(n-m)>200000: raise GraphError("invalid BA parameters")
        g=nx.barabasi_albert_graph(n,m,seed=seed,initial_graph=nx.star_graph(m))
    elif family=="ws":
        k,p=spec.get("k"),spec.get("p")
        if type(k) is not int or k%2 or not 0<=k<n or type(p) not in (int,float) or not 0<=p<=1 or n*k//2>200000: raise GraphError("invalid WS parameters")
        g=nx.watts_strogatz_graph(n,k,p,seed=seed)
    else: raise GraphError("unknown generator family")
    edges=sorted(tuple(sorted(e)) for e in g.edges())
    return GraphSpec(dict(schema="aether.graph/v1",kind="undirected_simple",id=family,nodes=[{"id":str(v)} for v in sorted(g)],edges=[dict(id="e"+str(i),source=str(u),target=str(v)) for i,(u,v) in enumerate(edges)],provenance={"origin":"synthetic","generator":family,"seed":seed,"parameters":spec,"provider_version":nx.__version__}))
