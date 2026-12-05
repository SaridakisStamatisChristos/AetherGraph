from aethergraph.timeline import presentation_tracks,frame_scene
from aethergraph.render import build_scene,animate
from aethergraph.examples import catalog,export_examples
from aethergraph.sdk import MethodRequest,run_algorithm
from aethergraph.io import Project
import pytest
from aethergraph.errors import GraphError

def test_timeline_positions_and_boundary(tmp_path):
    g,m,o=catalog()["shortest-paths"];r=run_algorithm(g,MethodRequest(m,o));s=build_scene(g,r)
    keys=[{"frame":0,"positions":{"a":[0,0]},"annotation":"Start"},{"frame":2,"positions":{"a":[2,4]},"annotation":"End"}]
    tracks=presentation_tracks(keys,3,[n["id"] for n in s["nodes"]])
    a=frame_scene(s,tracks,1)
    assert a["nodes"][0]["position"]==[1,2] and a["annotation"]=="Start"
    assert a["graph_hash"]==g.hash and a["edges"]==s["edges"]
    report=animate(g,r,tmp_path/"frames",frames=3,fps=30,keyframes=keys,width=320,height=240)
    assert report["complete"] and report["frames"][0]["event_count"]==0
    assert report["frames"][-1]["event_count"]==len(r.to_dict()["data"]["trace"])
    with pytest.raises(GraphError):presentation_tracks([{"frame":0,"positions":{"unknown":[0,0]}}],3,["a"])

def test_editable_examples(tmp_path):
    report=export_examples(tmp_path/"examples")
    assert report["count"]==16
    for row in report["examples"]:
        p=Project(tmp_path/"examples"/row["id"])
        assert p.graph().hash==row["graph_hash"]
        assert len(p.manifest()["runs"])==1
