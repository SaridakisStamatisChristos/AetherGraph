"""Deterministic CPU scene and publication exports."""
import math
from pathlib import Path
import hashlib
import shutil
import subprocess
import json
from .providers import network
from .model import canonical, digest
from .io import write_json
from .errors import GraphError
import networkx as nx

def clean_svg(raw):
    """Remove external DTD and reject executable or remote resource references."""
    import re
    from defusedxml.ElementTree import fromstring
    raw=re.sub(br'<!DOCTYPE[^>]*>',b'',raw,flags=re.DOTALL)
    root=fromstring(raw)
    for node in root.iter():
        if node.tag.rsplit("}",1)[-1].lower()=="script":raise GraphError("executable SVG")
        for key,value in node.attrib.items():
            name=key.rsplit("}",1)[-1].lower()
            if name.startswith("on") or (name=="href" and not value.startswith(("#","data:image/"))):raise GraphError("unsafe SVG reference")
    return raw

THEMES={
    "paper":dict(background="#faf7ef",foreground="#243447",node="#327b8b",edge="#8b9ca4",highlight="#bd632f"),
    "dark":dict(background="#182532",foreground="#ecf1f3",node="#47b8c5",edge="#8295a3",highlight="#ffbf69"),
    "print":dict(background="#ffffff",foreground="#111111",node="#dddddd",edge="#555555",highlight="#000000"),
    "education":dict(background="#f3f7ff",foreground="#253251",node="#709ce4",edge="#687b94",highlight="#bf4a34")
}
def build_scene(graph, result=None, layout="circular",seed=0,pinned=None,theme="paper",width=1280,height=720):
    if theme not in THEMES or type(width) is not int or type(height) is not int or not 320<=width<=3840 or not 240<=height<=2160: raise GraphError("invalid render options")
    d=graph.to_dict(); g=network(graph); pinned=pinned or {}
    if len(g)>2000 or g.number_of_edges()>10000:raise GraphError("scene budget exceeded; explicit subgraph needed")
    if result is not None:
        r=result.to_dict() if hasattr(result,"to_dict") else result
        if r["input_hash"]!=graph.hash:raise GraphError("result revision mismatch")
    else:r=None
    if layout=="circular": p=nx.circular_layout(g)
    elif layout=="spring":
        if len(g)>500:raise GraphError("spring layout budget exceeded")
        p=nx.spring_layout(g,seed=seed,iterations=50,weight=None)
    elif layout=="dag":
        if not graph.directed or not nx.is_directed_acyclic_graph(g):raise GraphError("DAG required")
        p={v:(i,-j) for i,group in enumerate(nx.topological_generations(g)) for j,v in enumerate(sorted(group))}
    elif layout=="bipartite":
        if graph.directed or not nx.is_bipartite(g):raise GraphError("undirected bipartite graph required")
        color=nx.bipartite.color(g); groups=[[v for v in g if color[v]==c] for c in (0,1)]
        p={v:(i,j-(len(group)-1)/2) for i,group in enumerate(groups) for j,v in enumerate(group)}
    else:raise GraphError("unknown layout")
    p={v:[float(x),float(y)] for v,(x,y) in p.items()}
    for v,xy in pinned.items():
        if v not in p or len(xy)!=2 or not all(isinstance(z,(int,float)) and math.isfinite(z) for z in xy):raise GraphError("invalid pinned position")
        p[v]=list(xy)
    selected=set(); active=set(); status="graph only"; metric={}; membership={}; flows={}; cut=set(); capacity={}
    if r:
        data=r["data"]; status=r["method"]+" · "+r["scientific_status"]
        if isinstance(data.get("edges"),list):selected=set(data["edges"])
        if isinstance(data.get("nodes"),list):active=set(data["nodes"])
        if isinstance(data.get("values"),dict):metric=data["values"]
        if isinstance(data.get("degree"),dict):metric=data["degree"]
        if isinstance(data.get("flows"),dict):
            flows=data["flows"]; selected={e for e,v in flows.items() if v>0}
            left=set(data["cut"][0]);cut={e["id"] for e in d["edges"] if e["source"] in left and e["target"] not in left}
            from .model import numeric
            capacity=numeric(graph,r["options"]["field"],"capacity")
        if isinstance(data.get("groups"),list):membership={v:i for i,group in enumerate(data["groups"]) for v in group}
        if isinstance(data.get("betweenness"),dict):metric=data["betweenness"]
    groups={}
    for e in d["edges"]:
        pair=tuple(sorted((e["source"],e["target"])));groups.setdefault(pair,[]).append(e["id"])
    colors=THEMES[theme]; nodes=[]; edges=[]
    max_metric=max([v for v in metric.values() if v is not None and v>0],default=1)
    for n in d["nodes"]:
        v=n["id"]; val=metric.get(v)
        nodes.append(dict(id=v,label=n["label"],position=p[v],area=(220 if len(d['nodes'])<=20 else 90)+410*val/max_metric if val is not None and val>=0 else (220 if len(d['nodes'])<=20 else 90),selected=v in active,metric=val,community=membership.get(v)))
    for e in d["edges"]:
        u,v,i=e["source"],e["target"],e["id"]; group=groups[tuple(sorted((u,v)))]; rad=(group.index(i)-(len(group)-1)/2)*.24
        if u>v:rad=-rad
        edges.append(dict(id=i,source=u,target=v,curvature=rad,loop_index=group.index(i),selected=i in selected,attributes=e["attributes"],flow=flows.get(i),capacity=capacity.get(i),cut=i in cut))
    scene=dict(schema="aether.graph.scene/v1",graph_hash=graph.hash,kind=graph.kind,layout=layout,seed=seed,theme=theme,colors=colors,width=width,height=height,nodes=nodes,edges=edges,status=status,metric_max=max_metric,legend="flow/capacity; dashed: cut" if flows else "color: community membership" if membership else "highlight: selected result")
    if r:
        scene["summary"]={k:data[k] for k in ("distance","outcome","value","total","modularity","residual") if k in data and isinstance(data[k],(int,float,str))}
        if membership:scene["summary"]["communities"]=len(set(membership.values()))
        if metric:scene["legend"]+="; node area linear, max "+format_number(max_metric)
        field=r["options"].get("field")
        if field:scene["edge_field"]=field
    scene["scene_hash"]=digest(scene)
    return scene

def format_number(value):
    return f"{value:.6g}" if isinstance(value,float) else str(value)

def render_scene(scene,path,format=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch
    from matplotlib.path import Path as MplPath
    from .io import atomic
    from io import BytesIO
    path=Path(path); fmt=format or path.suffix.lstrip(".")
    if fmt not in ("png","svg"):raise GraphError("PNG or SVG required")
    c=scene["colors"]; dpi=100*max(.5,min(scene["width"]/1280,scene["height"]/720))
    with matplotlib.rc_context({"svg.fonttype":"none","font.family":"DejaVu Sans","text.usetex":False,"text.parse_math":False}):
        fig,ax=plt.subplots(figsize=(scene["width"]/dpi,scene["height"]/dpi),dpi=dpi)
        try:
            fig.patch.set_facecolor(c["background"]);ax.set_facecolor(c["background"])
            small=len(scene["nodes"])<=20 and scene["width"]>=800
            panel=small and bool(scene.get("summary"))
            fig.subplots_adjust(left=.06,right=.73 if panel else .94,bottom=.15,top=.82)
            p={n["id"]:n for n in scene["nodes"]}
            labels=[]
            for e in scene["edges"] if scene.get("layers",{}).get("edges",True) else []:
                u,v=e["source"],e["target"];a,b=p[u]["position"],p[v]["position"]
                color=c["highlight"] if e["selected"] else c["edge"]; lw=2.5 if e["selected"] else 1.1
                if e.get("cut"):color=c["foreground"]
                style="--" if e.get("cut") else "-"
                label=f'{e["flow"]}/{e["capacity"]}' if e.get("flow") is not None else e["attributes"].get(scene.get("edge_field"))
                if not scene.get("layers",{}).get("labels",True):label=None
                if u==v:
                    rad=.20+.10*e.get("loop_index",0)
                    x,y=a
                    loop=MplPath([(x-.055,y+.055),(x-rad,y+rad*2),(x+rad,y+rad*2),(x+.055,y+.055)],[MplPath.MOVETO,MplPath.CURVE4,MplPath.CURVE4,MplPath.CURVE4])
                    ax.add_patch(FancyArrowPatch(path=loop,arrowstyle="-|>" if scene["kind"].startswith("directed") else "-",mutation_scale=16 if small else 12,color=color,linewidth=lw))
                    if label is not None and len(scene["edges"])<=40:labels.append((str(label),(x,y+rad*1.5),(9,5)))
                else:
                    ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>" if scene["kind"].startswith("directed") else "-",connectionstyle="arc3,rad="+str(e["curvature"]),shrinkA=math.sqrt(p[u]["area"])/2,shrinkB=math.sqrt(p[v]["area"])/2,mutation_scale=16 if small else 12,color=color,linewidth=lw,linestyle=style))
                    if label is not None and len(scene["edges"])<=40:
                        dx,dy=b[0]-a[0],b[1]-a[1];rad=e["curvature"]
                        # Shift labels along vertical/horizontal edges to avoid
                        # the central crossing in a circular flow layout.
                        fraction=.37 if e.get("flow") is not None else .5
                        labels.append((str(label),(a[0]+dx*fraction+dy*rad/2,a[1]+dy*fraction-dx*rad/2),(0,5)))
            for n in scene["nodes"]:
                x,y=n["position"];group=n.get("community");palette=plt.get_cmap("tab20")
                color=c["highlight"] if n["selected"] else ("#666666" if group%2==0 else "#dddddd") if group is not None and scene["theme"]=="print" else palette(group%20) if group is not None else c["node"]
                marker=["o","s","^","D","v","P"][group%6] if group is not None else "o"
                ax.scatter([x],[y],s=n["area"],color=color,marker=marker,edgecolors=c["foreground"],linewidths=.6,zorder=3)
                if len(p)<=100 and scene.get("layers",{}).get("labels",True):ax.annotate(n["label"],(x,y),xytext=(0,17 if small else 12),textcoords="offset points",ha="center",fontsize=13 if small else 9,color=c["foreground"],zorder=4)
            ax.autoscale_view();ax.margins(.25 if small else .2);ax.set_aspect("equal",adjustable="datalim");ax.axis("off")
            if "camera" in scene:
                cx,cy=scene["camera"]["center"];z=scene["camera"]["zoom"];xlo,xhi=ax.get_xlim();ylo,yhi=ax.get_ylim();rx=(xhi-xlo)/(2*z);ry=(yhi-ylo)/(2*z)
                ax.set_xlim(cx-rx,cx+rx);ax.set_ylim(cy-ry,cy+ry)
            # Bounded deterministic collision avoidance in display coordinates.
            fig.canvas.draw()
            renderer=fig.canvas.get_renderer()
            occupied=[t.get_window_extent(renderer).expanded(1.05,1.1) for t in ax.texts]
            for value,xy,offset in labels:
                t=ax.annotate(value,xy,xytext=offset,textcoords="offset points",fontsize=11 if small else 8,color=c["foreground"],ha="center",bbox=dict(facecolor=c["background"],edgecolor="none",pad=1.5))
                for dx,dy in (offset,(0,15),(12,6),(-12,6),(0,-14),(18,-12),(-18,-12)):
                    t.set_position((dx,dy));box=t.get_window_extent(renderer).expanded(1.08,1.15)
                    if not any(box.overlaps(other) for other in occupied):break
                occupied.append(box)
            if panel:
                fig.text(.77,.74,"COMPUTED RESULT",fontsize=11,weight="bold",color=c["foreground"])
                for idx,(key,value) in enumerate(scene["summary"].items()):
                    y=.66-idx*.10
                    fig.text(.77,y,key.replace("_"," ").upper(),fontsize=9,color=c["foreground"])
                    val=format_number(value)
                    fig.text(.77,y-.045,val,fontsize=19 if len(val)<14 else 11,weight="bold",color=c["highlight"])
            if scene.get("annotation"):fig.text(.06,.11,scene["annotation"],fontsize=9,color=c["foreground"])
            fig.text(.06,.91,"AETHERGRAPH  /  NETWORK LABORATORY",fontsize=16,weight="bold",color=c["foreground"])
            fig.text(.06,.86,scene["status"],fontsize=11,color=c["foreground"])
            fig.text(.06,.07,f'{len(scene["nodes"])} nodes · {len(scene["edges"])} edges · {scene["kind"]} · {scene["layout"]} layout (abstract coordinates)',fontsize=9,color=c["foreground"])
            fig.text(.06,.04,"Graph revision "+scene["graph_hash"][:16]+" · "+scene.get("legend","highlight: selected result"),fontsize=8,color=c["foreground"])
            path.parent.mkdir(parents=True,exist_ok=True)
            buffer=BytesIO();fig.savefig(buffer,format=fmt,dpi=dpi,facecolor=c["background"],metadata={"Creator":"AetherGraph"})
            raw=buffer.getvalue();atomic(path,clean_svg(raw) if fmt=="svg" else raw)
        finally:plt.close(fig)
    return path

def animate(graph,result,directory,frames=60,fps=30,keyframes=None,cancelled=None,progress=None,**scene_opts):
    if type(frames) is not int or not 1<=frames<=300 or type(fps) is not int or not 1<=fps<=60:raise GraphError("frame budget")
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=False)
    r=result.to_dict(); trace=r["data"].get("trace",[]); manifest=dict(schema="aether.graph.frames/v1",graph_hash=graph.hash,frames=[],fps=fps,complete=False,mode="recorded_trace" if trace else "result_reveal")
    scene=build_scene(graph,result,**scene_opts)
    from .timeline import presentation_tracks,frame_scene
    tracks=presentation_tracks(keyframes or [],frames,[n["id"] for n in scene["nodes"]]);manifest["keyframes"]=keyframes or [];manifest["width"]=scene["width"];manifest["height"]=scene["height"];manifest["scene_hash"]=scene["scene_hash"];manifest["result_hash"]=digest(r);manifest["theme"]=scene["theme"];manifest["layout"]=scene["layout"];manifest["seed"]=scene["seed"]
    try:
        for i in range(frames):
            if cancelled is not None and cancelled():return manifest
            fraction=i/max(frames-1,1); end=math.ceil(fraction*len(trace)); selected={e.get("edge") for e in trace[:end] if e["operation"] in ("discover","relax")}
            current=frame_scene(scene,tracks,i)
            current["edges"]=[dict(e,selected=e["id"] in selected if trace else e["selected"] and fraction>=.5) for e in current["edges"]]
            if trace:
                visited={e.get("node") for e in trace[:end] if e["operation"] in ("discover","visit","settle","relax")}
                current["nodes"]=[dict(n,selected=n["id"] in visited) for n in current["nodes"]]
                current.pop("summary",None)
            if trace:current["status"]+=f" · recorded events {end}/{len(trace)}"
            p=render_scene(current,directory/f"frame-{i:06d}.png")
            manifest["frames"].append(dict(index=i,time_numerator=i,time_denominator=fps,event_count=end,file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
            write_json(directory/"manifest.json",manifest)
            if progress is not None:progress(i+1,frames)
        manifest["complete"]=True
    finally:write_json(directory/"manifest.json",manifest)
    return manifest

def video(directory,out):
    directory=Path(directory);out=Path(out)
    ffmpeg=shutil.which("ffmpeg"); ffprobe=shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:raise GraphError("FFmpeg and ffprobe optional; PNG frames remain available")
    from .model import strict_json
    from .io import read_bytes
    m=strict_json(read_bytes(directory/"manifest.json"))
    if not m.get("complete") or not m.get("frames"):raise GraphError("incomplete frame sequence")
    for i,f in enumerate(m["frames"]):
        expected=f"frame-{i:06d}.png"
        if f["file"]!=expected or hashlib.sha256((directory/expected).read_bytes()).hexdigest()!=f["sha256"]:raise GraphError("frame integrity failure")
    if out.exists():raise GraphError("video output exists")
    tmp=out.with_name(out.stem+".partial.mp4")
    try:
        subprocess.run([ffmpeg,"-nostdin","-v","error","-n","-framerate",str(m["fps"]),"-i",str(directory/"frame-%06d.png"),"-vf","pad=ceil(iw/2)*2:ceil(ih/2)*2","-c:v","libx264","-pix_fmt","yuv420p",str(tmp)],check=True,timeout=300)
        probe=json.loads(subprocess.check_output([ffprobe,"-v","error","-count_frames","-select_streams","v:0","-show_entries","stream=nb_read_frames,duration,width,height","-of","json",str(tmp)],timeout=30))["streams"][0]
        if int(probe["nb_read_frames"])!=len(m["frames"]) or abs(float(probe["duration"])-len(m["frames"])/m["fps"])>1/m["fps"] or (m.get("width") is not None and (probe["width"]!=(m["width"]+1)//2*2 or probe["height"]!=(m["height"]+1)//2*2)):raise GraphError("video qualification failed")
        tmp.replace(out);return probe
    finally:
        if tmp.exists():tmp.unlink()
