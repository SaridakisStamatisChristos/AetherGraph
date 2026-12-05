import itertools
import random
import pytest
from hypothesis import given,settings,strategies as st
from aethergraph import GraphSpec,MethodRequest,run_algorithm,verify_result,edit_graph
from aethergraph.sdk import GraphResult
from aethergraph.errors import GraphError,Conflict
from aethergraph.io import safe_path
from aethergraph.experiments import replay,run_experiment
from test_core import graph

@given(st.lists(st.tuples(st.sampled_from("abcd"),st.sampled_from("abcd"),st.integers(0,100)),max_size=30),st.integers(0,1000))
@settings(max_examples=100,deadline=None)
def test_multigraph_hash_and_monotonicity(es,delta):
    g=graph(es,"directed_multi")
    d=g.to_dict();d["nodes"].reverse();d["edges"].reverse()
    assert GraphSpec(d).hash==g.hash
    q=MethodRequest("shortest.dijkstra",dict(source="a",target="d",field="w"))
    a=run_algorithm(g,q).to_dict()["data"]["distance"]
    if es:
        e=d["edges"][0];old=e["attributes"]["w"]
        h=edit_graph(g,[dict(kind="set_edge_attribute",edge_id=e["id"],field="w",old=old,new=old+delta)],g.hash)
        b=run_algorithm(h,q).to_dict()["data"]["distance"]
        assert (a is None and b is None) or (a is not None and b>=a)

def test_signed_floyd_oracle():
    rng=random.Random(631);ns=list("abcd")
    for _ in range(100):
        es=[(u,v,rng.randrange(-5,8)) for u,v in itertools.permutations(ns,2) if rng.random()<.4]
        g=graph(es); inf=float("inf"); dist={(u,v):0 if u==v else inf for u in ns for v in ns}
        for u,v,w in es:dist[u,v]=w
        for k in ns:
            for u in ns:
                for v in ns:dist[u,v]=min(dist[u,v],dist[u,k]+dist[k,v])
        for u in ns:
            for v in ns:
                expected="NEGATIVE_CYCLE_AFFECTED" if any(dist[u,k]!=inf and dist[k,k]<0 and dist[k,v]!=inf for k in ns) else "UNREACHABLE" if dist[u,v]==inf else "FINITE"
                r=run_algorithm(g,MethodRequest("shortest.bellman_ford",dict(source=u,target=v,field="w")))
                data=r.to_dict()["data"]
                assert data["outcome"]==expected
                assert verify_result(g,r)["verified"]
                if expected=="FINITE":assert data["distance"]==dist[u,v]

def test_tampered_witness():
    g=graph([("a","b",0),("b","d",2),("a","d",9)])
    r=run_algorithm(g,MethodRequest("shortest.dijkstra",dict(source="a",target="d",field="w"))).to_dict()
    r["data"]["distance"]=9
    assert not verify_result(g,GraphResult.from_dict(r))["verified"]
    f=graph([("a","b",3),("b","d",3)],role="capacity")
    r=run_algorithm(f,MethodRequest("flow.maximum",dict(source="a",sink="d",field="w"))).to_dict()
    r["data"]["flows"]["0"]=4
    assert not verify_result(f,GraphResult.from_dict(r))["verified"]

def test_unsafe_path(tmp_path):
    for p in ("../outside","/absolute","C:/root","..\\outside"):
        with pytest.raises(GraphError):safe_path(tmp_path,p)

def test_replay_exact():
    g=graph([("a","b",0),("b","c",2),("a","c",5)])
    q=dict(method="shortest.dijkstra",options=dict(source="a",target="c",field="w"))
    e=dict(tick=10,sequence=0,event_id="ev",expected_hash=g.hash,kind="set_edge_attribute",edge_id="0",field="w",old=0,new=6)
    r=replay(g,[e],[q]);assert [x["results"][0]["data"]["distance"] for x in r]==[2,5]
    with pytest.raises(Conflict):replay(g,[dict(e,old=1)],[q])
    assert len(run_experiment(None,dict(generator={"family":"er","n":10},sweeps={"p":[0,.5,1]},replicates=4,method="metrics.descriptive"))["trials"])==12

def test_exact_large_and_zero():
    g=graph([("a","b",9007199254740993),("b","c",0)])
    r=run_algorithm(g,MethodRequest("shortest.dijkstra",dict(source="a",target="c",field="w")))
    assert r.to_dict()["data"]["distance"]==9007199254740993 and verify_result(g,r)["verified"]
    g=graph([("a","b",5),("a","b",0),("b","b",0),("b","c",2)],"directed_multi")
    r=run_algorithm(g,MethodRequest("shortest.dijkstra",dict(source="a",target="c",field="w")))
    assert r.to_dict()["data"]["edges"]==["1","3"]
