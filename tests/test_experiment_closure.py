import pytest
from aethergraph.examples import catalog
from aethergraph.experiments import run_experiment,replay,snapshot_at
from aethergraph.errors import GraphError

def test_paired_checkpoint_resume():
    graph=catalog()["shortest-paths"][0]
    spec={"generator":{"family":"er","n":6},"sweeps":{"p":[0,.5,1]},"replicates":4,
          "methods":[{"method":"metrics.descriptive"},{"method":"metrics.pagerank"}]}
    checkpoints=[]
    result=run_experiment(graph,spec,checkpoint=checkpoints.append)
    assert result["counts"]=={"completed":12,"failed":0,"planned":12}
    resumed=run_experiment(graph,spec,resume=checkpoints[5])
    assert [r["graph_hash"] for r in result["trials"]]==[r["graph_hash"] for r in resumed["trials"]]
    assert len({(r["index"],r["replicate"]) for r in resumed["trials"]})==12
    assert all(x["result"]["input_hash"]==r["graph_hash"] for r in resumed["trials"] for x in r["results"])
    checkpoints[5]["trials"][0]["seed"]=42
    with pytest.raises(GraphError):run_experiment(graph,spec,resume=checkpoints[5])

def test_snapshot_boundaries():
    g=catalog()["shortest-paths"][0]
    e={"tick":10,"sequence":0,"event_id":"change","expected_hash":g.hash,
       "operations":[{"kind":"set_edge_attribute","edge_id":"e0","field":"w","old":0,"new":6}]}
    q=[{"method":"shortest.dijkstra","options":{"source":"a","target":"c","field":"w"}}]
    rows=replay(g,[e],q)
    assert snapshot_at(rows,10,-1)["results"][0]["data"]["distance"]==2
    assert snapshot_at(rows,10)["results"][0]["data"]["distance"]==5
