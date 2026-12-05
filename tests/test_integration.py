from pathlib import Path
from aethergraph.examples import catalog
from aethergraph.sdk import run_algorithm,MethodRequest
from aethergraph.render import build_scene,render_scene
from aethergraph.exchange import write_exchange,read_exchange
from aethergraph.jobs import Jobs
import time
from PIL import Image

def test_demo_catalog():
    assert len(catalog())==16
    for g,m,o in catalog().values():
        assert run_algorithm(g,MethodRequest(m,o)).to_dict()["operation"]=="completed"

def test_render_exchange(tmp_path):
    g,m,o=catalog()["shortest-paths"];r=run_algorithm(g,MethodRequest(m,o))
    scene=build_scene(g,r)
    render_scene(scene,tmp_path/"g.svg");render_scene(scene,tmp_path/"g.png")
    assert Image.open(tmp_path/"g.png").size==(1280,720)
    assert "AETHERGRAPH" in (tmp_path/"g.svg").read_text()
    write_exchange(g,tmp_path/"exchange",r,scene)
    assert read_exchange(tmp_path/"exchange")[0].hash==g.hash

def test_spawn():
    g,m,o=catalog()["shortest-paths"];jobs=Jobs()
    try:
        j=jobs.submit(g,m,o,timeout=30);start=time.monotonic()
        while jobs.get(j)["status"] in ("queued","running") and time.monotonic()-start<30:time.sleep(.03)
        r=jobs.get(j);assert r["status"]=="completed"
        assert r["detail"]["data"]["distance"]==2
        k=jobs.submit(g,m,o);assert jobs.cancel(k)["status"]=="cancelled"
    finally:jobs.close()
