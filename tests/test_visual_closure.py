from aethergraph.examples import catalog
from aethergraph.sdk import MethodRequest,run_algorithm
from aethergraph.render import build_scene,render_scene,animate
from PIL import Image
from defusedxml.ElementTree import fromstring

def test_full_size_svg_and_loop_labels(tmp_path):
    g,m,o=catalog()["parallel"];r=run_algorithm(g,MethodRequest(m,o))
    for theme in ("paper","dark","print"):
        s=build_scene(g,r,theme=theme,width=1920,height=1080)
        svg=render_scene(s,tmp_path/(theme+".svg"))
        root=fromstring(svg.read_bytes())
        text=[n.text for n in root.iter() if n.tag.endswith("}text")]
        assert text.count("0")>=2  # parallel zero and loop zero
        png=render_scene(s,tmp_path/(theme+".png"))
        assert Image.open(png).size==(1920,1080)

def test_trace_never_reveals_final_selection(tmp_path,monkeypatch):
    from aethergraph import render
    g,m,o=catalog()["bfs-vs-weight"];r=run_algorithm(g,MethodRequest(m,o))
    seen=[];original=render.render_scene
    def capture(scene,path,*args):
        seen.append(scene);return original(scene,path,*args)
    monkeypatch.setattr(render,"render_scene",capture)
    animate(g,r,tmp_path/"frames",frames=3,fps=30,width=320,height=240)
    assert not any(n["selected"] for n in seen[0]["nodes"])
    assert not any(e["selected"] for e in seen[0]["edges"])
    assert all("summary" not in s for s in seen)
    assert any(n["selected"] for n in seen[-1]["nodes"])
