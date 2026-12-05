"""Frame-indexed presentation tracks; graph topology is never interpolated."""
import math
from .errors import GraphError

def presentation_tracks(keyframes,frames,nodes):
    if not isinstance(keyframes,list) or len(keyframes)>100:raise GraphError("invalid timeline")
    tracks={};previous=-1
    for key in keyframes:
        if not isinstance(key,dict) or set(key)-{"frame","positions","camera","annotation","layers"}:raise GraphError("unknown timeline key")
        i=key.get("frame")
        if type(i) is not int or not previous<i<frames:raise GraphError("keyframes must be ordered and unique")
        previous=i
        def pair(x):
            if not isinstance(x,list) or len(x)!=2 or not all(type(v) in (int,float) and math.isfinite(v) for v in x):raise GraphError("invalid track coordinates")
            return x
        positions=key.get("positions",{})
        if not isinstance(positions,dict) or set(positions)-set(nodes):raise GraphError("unknown timeline node")
        for n,xy in positions.items():tracks.setdefault(("position",n),[]).append((i,pair(xy)))
        if "camera" in key:
            c=key["camera"]
            if not isinstance(c,dict) or set(c)!={"center","zoom"} or type(c["zoom"]) not in (int,float) or not .1<=c["zoom"]<=10:raise GraphError("invalid camera")
            tracks.setdefault(("camera",None),[]).append((i,pair(c["center"])+[c["zoom"]]))
        if "annotation" in key:
            a=key["annotation"]
            if not isinstance(a,str) or len(a)>500:raise GraphError("invalid annotation")
            tracks.setdefault(("annotation",None),[]).append((i,a))
        if "layers" in key:
            layer=key["layers"]
            if not isinstance(layer,dict) or set(layer)-{"labels","edges"} or any(type(v) is not bool for v in layer.values()):raise GraphError("invalid layers")
            for n,v in layer.items():tracks.setdefault(("layer",n),[]).append((i,v))
    return tracks

def frame_scene(scene,tracks,frame):
    from copy import deepcopy
    out=deepcopy(scene);positions={n["id"]:n for n in out["nodes"]}
    for (kind,name),keys in tracks.items():
        before=[(i,x) for i,x in keys if i<=frame]
        if not before:continue
        i,x=before[-1]
        after=[(j,y) for j,y in keys if j>frame]
        # Only node coordinates interpolate. Camera, layers and text step at keyframes.
        if kind=="position":
            if after:
                j,y=after[0];a=(frame-i)/(j-i);x=[u+(v-u)*a for u,v in zip(x,y)]
            positions[name]["position"]=x
        elif kind=="camera":out["camera"]={"center":x[:2],"zoom":x[2]}
        elif kind=="annotation":out["annotation"]=x
        elif kind=="layer":out.setdefault("layers",{})[name]=x
    out.pop("scene_hash",None)
    return out
