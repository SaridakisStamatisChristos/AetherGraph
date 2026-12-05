import pytest
from aethergraph.examples import catalog,make
from aethergraph.sdk import MethodRequest,run_algorithm,GraphResult,verify_result
from aethergraph.publication import metric_rows
from aethergraph.io import Project
from aethergraph.errors import GraphError
from aethergraph.model import edit_graph
from aethergraph.cli import main

def test_result_evidence_and_explicit_units(tmp_path):
    g,m,o=catalog()["shortest-paths"];r=run_algorithm(g,MethodRequest(m,o))
    assert r.to_dict()["data"]["distance_type"]=="int64"
    assert next(x for x in metric_rows(r) if x["metric"]=="distance")["type"]=="int64"
    p=Project.create(tmp_path/"p",g);d=r.to_dict();d["data"]["distance"]=99
    with pytest.raises(GraphError):p.record(GraphResult.from_dict(d))
    assert not p.manifest()["runs"]
    assert p.record(r) in p.manifest()["runs"]

def test_rank_nonconvergence_is_not_certificate():
    g,_,_=catalog()["pagerank"]
    r=run_algorithm(g,MethodRequest("metrics.pagerank",{"max_iter":1,"tolerance":1e-15}))
    d=r.to_dict();assert not d["data"]["converged"]
    assert d["scientific_status"]=="approximate" and not verify_result(g,r)["verified"]
    assert "did not converge" in d["verification"]["reason"]

def test_invalid_edit_flag_and_unknown_key():
    g,_,_=catalog()["shortest-paths"]
    with pytest.raises(GraphError):edit_graph(g,[{"kind":"remove_node","node_id":"a","cascade":"yes"}],g.hash)
    with pytest.raises(GraphError):edit_graph(g,[{"kind":"remove_edge","edge_id":"e0","extra":True}],g.hash)
