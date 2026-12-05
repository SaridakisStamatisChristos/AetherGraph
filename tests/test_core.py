import itertools
import random
import pytest
from aethergraph import GraphSpec, MethodRequest, run_algorithm, verify_result, edit_graph
from aethergraph.errors import GraphError, Conflict

def graph(edges,kind="directed_simple",nodes=("a","b","c","d"),role="cost"):
    return GraphSpec.from_dict(dict(schema="aether.graph/v1",id="g",kind=kind,attribute_schema={"w":{"type":"int64","role":role}},nodes=[{"id":i} for i in nodes],edges=[{"id":str(i),"source":u,"target":v,"attributes":{"w":w}} for i,(u,v,w) in enumerate(edges)]))

def run(g,m,**o): return run_algorithm(g,MethodRequest(m,o)).to_dict()["data"]

def test_identity():
    g=graph([("a","b",0),("b","c",9007199254740993)],"undirected_simple")
    d=g.to_dict(); d["nodes"].reverse(); d["edges"].reverse()
    for e in d["edges"]: e["source"],e["target"]=e["target"],e["source"]
    assert GraphSpec(d).hash==g.hash
    assert g.to_dict()["edges"][1]["attributes"]["w"]=="9007199254740993"
    with pytest.raises(Conflict): edit_graph(g,[],"wrong")
    with pytest.raises(GraphError): edit_graph(g,[{"kind":"remove_node","node_id":"b"}],g.hash)
    assert len(g.to_dict()["nodes"])==4

def test_paths():
    g=graph([("a","b",0),("b","a",0),("b","c",2),("a","c",5)])
    r=run_algorithm(g,MethodRequest("shortest.dijkstra",dict(source="a",target="c",field="w")))
    assert r.to_dict()["data"]["distance"]==2
    assert verify_result(g,r)["verified"]
    assert run(g,"traversal.bfs",source="c",target="a")["outcome"]=="UNREACHABLE"

def test_signed():
    g=graph([("a","b",-3),("b","a",1),("b","c",1)])
    assert run(g,"shortest.bellman_ford",source="a",target="c",field="w")["outcome"]=="NEGATIVE_CYCLE_AFFECTED"
    assert run(g,"shortest.bellman_ford",source="d",target="d",field="w")["distance"]==0

def test_floyd_oracle():
    rng=random.Random(921)
    ns=tuple("abcd")
    for _ in range(100):
        es=[(u,v,rng.randrange(9)) for u,v in itertools.permutations(ns,2) if rng.random()<.4]
        g=graph(es)
        d={(u,v):0 if u==v else float("inf") for u in ns for v in ns}
        for u,v,w in es:d[u,v]=w
        for k in ns:
            for u in ns:
                for v in ns:d[u,v]=min(d[u,v],d[u,k]+d[k,v])
        for u in ns:
            r=run(g,"shortest.dijkstra",source=u,field="w")
            assert r["labels"]=={v:None if d[u,v]==float("inf") else d[u,v] for v in ns}

def test_flow_cut_oracle():
    rng=random.Random(725); ns=tuple("abcd")
    for _ in range(100):
        es=[(u,v,rng.randrange(9)) for u,v in itertools.permutations(ns,2) if rng.random()<.5]
        g=graph(es,role="capacity"); r=run_algorithm(g,MethodRequest("flow.maximum",dict(source="a",sink="d",field="w")))
        expected=min(sum(w for u,v,w in es if u in s and v not in s) for s in [{"a"},{"a","b"},{"a","c"},{"a","b","c"}])
        assert r.to_dict()["data"]["value"]==expected
        assert verify_result(g,r)["verified"]
