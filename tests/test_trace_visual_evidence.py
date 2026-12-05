from aethergraph.examples import catalog
from aethergraph.sdk import MethodRequest,run_algorithm,verify_result
from aethergraph.render import build_scene
from aethergraph.model import digest

def test_recorded_parent_and_rank_area():
    g,_,_=catalog()["shortest-paths"];r=run_algorithm(g,MethodRequest("traversal.bfs",{"source":"a"}))
    assert all("parent" in e for e in r.to_dict()["data"]["trace"] if e["operation"]=="discover" and e.get("edge"))
    assert verify_result(g,r)["verified"]
    g,m,o=catalog()["pagerank"];r=run_algorithm(g,MethodRequest(m,o));s=build_scene(g,r)
    assert s["metric_max"]==max(r.to_dict()["data"]["values"].values())
    assert max(n["area"] for n in s["nodes"])==630
    assert s["scene_hash"]==digest({k:v for k,v in s.items() if k!="scene_hash"})
