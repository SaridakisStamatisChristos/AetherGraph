"""Generate real gallery assets, editable example projects and image evidence."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
from aethergraph.examples import catalog,export_examples
from aethergraph.sdk import MethodRequest,run_algorithm
from aethergraph.render import build_scene,render_scene,animate,video
from aethergraph.publication import plot_metrics

def main():
    p=argparse.ArgumentParser();p.add_argument("out");p.add_argument("--compact",action="store_true");p.add_argument("--emit-svg",action="store_true");a=p.parse_args()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True);catalogue=catalog();thumbs=[]
    selected=("shortest-paths","flow","communities","parallel")
    cases=[]
    if not a.compact:export_examples(out/"editable-examples")
    for name,(g,m,o) in catalogue.items():
        if a.compact and name not in selected:continue
        r=run_algorithm(g,MethodRequest(m,o))
        sizes=[(1280,720)] if a.compact or name not in selected else [(1280,720),(1920,1080)]
        themes=["paper"] if a.compact or name not in selected else ["paper","dark","print"]
        for theme in themes:
            for w,h in sizes:
                stem=f"{name}-{theme}-{w}";s=build_scene(g,r,theme=theme,width=w,height=h)
                png=render_scene(s,out/(stem+".png"));svg=render_scene(s,out/(stem+".svg"))
                with Image.open(png) as im:
                    assert im.size==(w,h)
                    if theme=="paper" and w==1280:thumbs.append((name,im.copy().convert("RGB")))
                cases.append({"name":name,"theme":theme,"width":w,"height":h,"graph_hash":g.hash,"scene_hash":s["scene_hash"],"png_sha256":hashlib.sha256(png.read_bytes()).hexdigest(),"svg_sha256":hashlib.sha256(svg.read_bytes()).hexdigest()})
                if a.emit_svg and theme=="paper" and w==1280 and name in selected:
                    print("GALLERY_SVG "+name+" "+base64.b64encode(svg.read_bytes()).decode(),flush=True)
    sheet=Image.new("RGB",(960,((len(thumbs)+1)//2)*300),"#e8e4da");draw=ImageDraw.Draw(sheet)
    for i,(name,im) in enumerate(thumbs):
        x=(i%2)*480;y=(i//2)*300
        sheet.paste(ImageOps.contain(im,(460,260)),(x+10,y+20));draw.text((x+10,y+3),name,fill="#243447")
    sheet.save(out/"contact-sheet.png")
    if not a.compact:
        g,m,o=catalogue["centrality"];plot_metrics(run_algorithm(g,MethodRequest(m,o)),"betweenness",out/"centrality.png")
        g,m,o=catalogue["bfs-vs-weight"];r=run_algorithm(g,MethodRequest(m,o))
        frames=animate(g,r,out/"frames",frames=60,fps=30,width=640,height=360)
        assert frames["frames"][0]["event_count"]==0 and frames["frames"][-1]["event_count"]==len(r.to_dict()["data"]["trace"])
        import shutil
        if shutil.which("ffmpeg") and shutil.which("ffprobe"):
            video_result=video(out/"frames",out/"trace.mp4")
        else:video_result={"status":"optional_ffmpeg_unavailable"}
        (out/"video-evidence.json").write_text(json.dumps(video_result,indent=2),encoding="utf-8")
    (out/"gallery-evidence.json").write_text(json.dumps(cases,indent=2),encoding="utf-8")
    print("GALLERY_CASES",len(cases))
if __name__=="__main__":main()
