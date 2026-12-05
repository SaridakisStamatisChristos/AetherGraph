"""Scientific metric tables and figures; exact values preserved outside plot geometry."""
import csv
import hashlib
import io
from pathlib import Path
from .errors import GraphError
from .io import atomic,write_json
from .model import digest

def metric_rows(result):
    r=result.to_dict() if hasattr(result,"to_dict") else result
    p=r["data"];out=[]
    for field in ("degree","in_degree","out_degree","strength","in_strength","out_strength","clustering","closeness","harmonic","betweenness","values","degree_histogram","flows","labels"):
        data=p.get(field)
        if isinstance(data,dict):
            unit="probability" if field=="values" else "count" if field in ("degree","in_degree","out_degree","degree_histogram","harmonic") else "declared edge units" if field in ("strength","flows","labels") else "dimensionless"
            if field in ("strength","in_strength","out_strength"):unit=p.get("strength_unit","declared edge units")
            for k,v in sorted(data.items()):
                out.append(dict(metric=field,id=k,value=v,unit=unit,reason="undefined or unreachable" if v is None else None))
    for field in ("density","average_clustering","transitivity","assortativity","modularity","residual","distance","total","value"):
        if field in p:
            out.append(dict(metric=field,id="graph",value=p[field],unit="declared edge units" if field in ("distance","total","value") else "dimensionless",reason=(p.get(field+"_reason") or p.get("reason") or p.get("outcome") or "undefined") if p[field] is None else None))
    for j,g in enumerate(p.get("groups",[])):
        out.append(dict(metric="community_size",id=str(j),value=len(g),unit="count",reason=None))
    for row in out:
        value=row["value"];row["type"]="int64" if type(value) is int and -(2**63)<=value<2**63 else "exact_integer" if type(value) is int else "float64"
        row["convention"]=p.get("convention",r["method"])
        if row["metric"]=="distance":
            row["unit"]=p.get("distance_unit",row["unit"]);row["type"]=p.get("distance_type",row["type"]) if type(value) is not int or -(2**63)<=value<2**63 else "exact_integer"
    return out

def export_metrics(result,directory):
    """Emit lossless CSV/JSON and safe non-object NPZ with decimal text values."""
    import numpy as np
    from .wire import encode_result
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=False)
    r=result.to_dict() if hasattr(result,"to_dict") else result
    rows=metric_rows(r);fields=["metric","id","value","unit","reason","type","convention"]
    buf=io.StringIO(newline="");writer=csv.DictWriter(buf,fieldnames=fields);writer.writeheader()
    for row in rows:writer.writerow(row)
    atomic(directory/"metrics.csv",buf.getvalue().encode("utf-8"),False)
    write_json(directory/"metrics.json",encode_result({"rows":rows}),False)
    buf2=io.BytesIO()
    np.savez_compressed(buf2,**{k:np.asarray(["" if row[k] is None else str(row[k]) for row in rows],dtype=str) for k in fields},
        missing=np.asarray([row["value"] is None for row in rows],dtype=bool))
    atomic(directory/"metrics.npz",buf2.getvalue(),False)
    manifest={"schema":"aether.graph.metric-export/v1","graph_hash":r["input_hash"],"result_hash":digest(r),"rows":len(rows),
        "files":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.iterdir()}}
    write_json(directory/"manifest.json",manifest,False);return manifest

def plot_metrics(result,metric,path,theme="paper",width=1280,height=720):
    from .render import THEMES
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import math
    if theme not in THEMES or not 320<=width<=3840 or not 240<=height<=2160:raise GraphError("invalid plot options")
    rows=[r for r in metric_rows(result) if r["metric"]==metric]
    if not rows:raise GraphError("metric not available")
    if len(rows)>200:raise GraphError("plot exceeds 200 rows; use full table export")
    values=[float(r["value"]) if r["value"] is not None else 0 for r in rows]
    if not all(math.isfinite(x) for x in values):raise GraphError("plot range overflow")
    c=THEMES[theme];path=Path(path);fmt=path.suffix.lstrip(".")
    if fmt not in ("svg","png"):raise GraphError("SVG or PNG required")
    with matplotlib.rc_context({"text.parse_math":False,"text.usetex":False,"svg.fonttype":"none"}):
        fig,ax=plt.subplots(figsize=(width/100,height/100),dpi=100)
        try:
            fig.patch.set_facecolor(c["background"]);ax.set_facecolor(c["background"])
            ax.bar(range(len(rows)),values,color=c["node"])
            for i,row in enumerate(rows):
                if row["value"] is None:
                    ax.annotate("undefined",(i,0),rotation=90,color=c["foreground"],fontsize=8)
            ax.set_xticks(range(len(rows)),[row["id"] for row in rows],rotation=60 if len(rows)>6 else 0)
            ax.set_ylabel(rows[0]["unit"]);ax.set_title("AetherGraph | "+metric)
            ax.tick_params(colors=c["foreground"]);ax.title.set_color(c["foreground"]);ax.yaxis.label.set_color(c["foreground"])
            fig.tight_layout();buf=io.BytesIO();fig.savefig(buf,format=fmt,dpi=100)
            from .render import clean_svg
            raw=buf.getvalue();atomic(path,clean_svg(raw) if fmt=="svg" else raw)
        finally:plt.close(fig)
    return path
