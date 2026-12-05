import pytest
from aethergraph import GraphSpec,MethodRequest,run_algorithm,verify_result,project_simple
from aethergraph.sdk import GraphResult
from aethergraph.errors import GraphError,Conflict
from test_core import graph

def test_projection_and_exact_wire():
    g=graph([("a","b",9007199254740993),("a","b",9007199254740994),("b","b",0)],"directed_multi")
    with pytest.raises(GraphError):project_simple(g,"w","min_cost")
    h,report=project_simple(g,"w","min_cost",drop_loops=True)
    assert report["mapping"]["0"]["selected_original"]=="0"
    r=run_algorithm(h,MethodRequest("shortest.dijkstra",dict(source="a",target="b",field="w")))
    wire=r.to_wire()
    assert wire["data"]["distance"]=="9007199254740993"
    assert "/data/distance" in wire["exact_integer_paths"]
    assert GraphResult.from_dict(wire).to_dict()==r.to_dict()

def test_forest_cycle_property():
    g=graph([("a","b",-5),("b","c",-2),("a","c",1),("c","d",2)],"undirected_simple")
    r=run_algorithm(g,MethodRequest("spanning.kruskal",dict(field="w")))
    assert verify_result(g,r)["verified"]
    d=r.to_dict();d["data"]["edges"]=["0","2","3"];d["data"]["total"]=-2
    assert not verify_result(g,GraphResult.from_dict(d))["verified"]

def test_rank_and_communities():
    g=graph([("a","b",1),("b","a",1)])
    r=run_algorithm(g,MethodRequest("metrics.pagerank"))
    assert verify_result(g,r)["verified"]
    d=r.to_dict();d["data"]["values"]["a"]+=.1
    assert not verify_result(g,GraphResult.from_dict(d))["verified"]
    g=graph([("a","b",1),("b","c",1),("a","c",1),("d","e",1),("e","f",1),("d","f",1)],"undirected_simple",tuple("abcdef"))
    r=run_algorithm(g,MethodRequest("community.louvain"))
    assert r.to_dict()["scientific_status"]=="heuristic"
    assert r.to_dict()["data"]["modularity"]==.5 and verify_result(g,r)["verified"]
