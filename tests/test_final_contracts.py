import pytest
from aethergraph.examples import catalog
from aethergraph.sdk import MethodRequest,run_algorithm,verify_result,GraphResult
from aethergraph.model import digest,edit_graph
from aethergraph.comparison import semantic_diff,compare_results
from aethergraph.experiments import run_experiment,replay
from aethergraph.errors import GraphError
from aethergraph.io import Project
from aethergraph.archive import write_archive,restore_archive

def test_checkpoint_self_consistent_tampering():
    g,m,o=catalog()["shortest-paths"]
    spec={"method":m,"options":o,"replicates":2}
    cp=run_experiment(g,spec)
    cp["trials"][0]["results"][0]["result"]["data"]["distance"]=123
    cp["checkpoint_hash"]=digest(cp["trials"])
    with pytest.raises(GraphError):run_experiment(g,spec,resume=cp)

def test_failed_trials_and_comparability():
    g,m,o=catalog()["shortest-paths"]
    r=run_experiment(g,{"method":m,"options":o,"sweeps":{"source":["a","unknown"]}})
    assert r["counts"]=={"completed":1,"failed":1,"planned":2}
    assert r["summary"][0]["failed"]==1
    a=run_algorithm(g,MethodRequest(m,o))
    op={"kind":"set_edge_attribute","edge_id":"e0","field":"w","old":0,"new":6}
    h=edit_graph(g,[op],g.hash)
    b=run_algorithm(h,MethodRequest(m,o))
    assert semantic_diff(g,h)["edges"]["changed"][0]["id"]=="e0"
    assert compare_results(a,a)["fields"]["distance"]["equal"]
    with pytest.raises(GraphError):compare_results(a,b)
    rows=replay(g,[{"tick":1,"sequence":0,"event_id":"x","expected_hash":g.hash,"operations":[op]}],[{"method":m,"options":o}])
    assert rows[-1]["diff"]==semantic_diff(g,h)

def test_traversal_trace_integrity():
    g,_,_=catalog()["shortest-paths"]
    for m in ("traversal.bfs","traversal.dfs"):
        r=run_algorithm(g,MethodRequest(m,{"source":"a","target":"c"}))
        assert verify_result(g,r)["verified"]
        d=r.to_dict();d["data"]["trace"][-1]["index"]=100
        assert not verify_result(g,GraphResult.from_dict(d))["verified"]

def test_terminal_operation_archive(tmp_path):
    g,m,o=catalog()["shortest-paths"];p=Project.create(tmp_path/"p",g)
    j={"id":"a"*32,"method":m,"graph_hash":g.hash,"status":"cancelled","detail":{"reason":"user cancelled"}}
    p.record_operation(j);p.record_operation(j)
    assert p.manifest()["operations"]==[j["id"]]
    z=write_archive(p,tmp_path/"p.zip")
    restore_archive(z,tmp_path/"restored")
    assert Project(tmp_path/"restored").manifest()["operations"]==[j["id"]]
