"""Independent bitset reachability and hand-counted triangle/triple checks."""
import itertools
import pytest
from aethergraph import MethodRequest,run_algorithm
from test_core import graph

@pytest.mark.oracle
def test_all_four_vertex_digraphs():
    ns=tuple("abcd");arcs=list(itertools.permutations(ns,2))
    for mask in range(1<<len(arcs)):
        es=[(u,v,1) for i,(u,v) in enumerate(arcs) if mask>>i&1]
        g=graph(es,nodes=ns)
        for s in ns:
            seen={s}
            while True:
                nxt=seen|{v for u,v,w in es if u in seen}
                if nxt==seen:break
                seen=nxt
            r=run_algorithm(g,MethodRequest("traversal.bfs",dict(source=s,trace_limit=0))).to_dict()["data"]
            assert {v for v,l in r["labels"].items() if l is not None}==seen

@pytest.mark.oracle
def test_all_five_vertex_undirected_graphs():
    ns=tuple("abcde");pairs=list(itertools.combinations(ns,2))
    for mask in range(1<<len(pairs)):
        edges={p for i,p in enumerate(pairs) if mask>>i&1}
        g=graph([(u,v,1) for u,v in sorted(edges)],"undirected_simple",ns)
        d={u:sum(u in e for e in edges) for u in ns}
        triangles=sum(all(p in edges for p in itertools.combinations(t,2)) for t in itertools.combinations(ns,3))
        triples=sum(x*(x-1)//2 for x in d.values())
        r=run_algorithm(g,MethodRequest("metrics.descriptive")).to_dict()["data"]
        assert r["degree"]==d
        assert r["transitivity"]==(3*triangles/triples if triples else None)
