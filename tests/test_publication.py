from aethergraph.examples import catalog
from aethergraph.sdk import MethodRequest,run_algorithm
from aethergraph.publication import export_metrics,plot_metrics
from aethergraph.render import build_scene
from PIL import Image
import numpy as np

def test_metric_export(tmp_path):
    g,m,o=catalog()["centrality"];r=run_algorithm(g,MethodRequest(m,o))
    report=export_metrics(r,tmp_path/"data")
    assert report["rows"]==9
    with np.load(tmp_path/"data"/"metrics.npz",allow_pickle=False) as data:
        assert len(data["value"])==9
        assert data["missing"].sum()==0
    plot_metrics(r,"betweenness",tmp_path/"plot.png")
    assert Image.open(tmp_path/"plot.png").size==(1280,720)

def test_scene_flow_and_communities():
    g,m,o=catalog()["flow"];s=build_scene(g,run_algorithm(g,MethodRequest(m,o)))
    assert all(e["capacity"] is not None for e in s["edges"])
    assert sum(e["capacity"] for e in s["edges"] if e["cut"])==5
    g,m,o=catalog()["communities"];s=build_scene(g,run_algorithm(g,MethodRequest(m,o)))
    assert len({n["community"] for n in s["nodes"]})==2
