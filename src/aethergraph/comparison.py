"""Revision-safe semantic comparisons and observed experiment summaries."""
from .model import canonical
from .errors import GraphError

def semantic_diff(before,after):
    a,b=before.to_dict(),after.to_dict()
    out={"before":before.hash,"after":after.hash,"kind_changed":a["kind"]!=b["kind"],
         "schema_changed":a["attribute_schema"]!=b["attribute_schema"]}
    for kind in ("nodes","edges"):
        x={r["id"]:r for r in a[kind]};y={r["id"]:r for r in b[kind]}
        out[kind]={"added":sorted(y.keys()-x.keys()),"removed":sorted(x.keys()-y.keys()),
            "changed":[{"id":i,"before":x[i],"after":y[i]} for i in sorted(x.keys()&y.keys()) if canonical(x[i])!=canonical(y[i])]}
    return out

def compare_results(left,right):
    a=left.to_dict() if hasattr(left,"to_dict") else left
    b=right.to_dict() if hasattr(right,"to_dict") else right
    if (a["input_hash"],a["view_hash"])!=(b["input_hash"],b["view_hash"]):
        raise GraphError("comparison requires identical graph and view hashes")
    if a["operation"]!="completed" or b["operation"]!="completed":raise GraphError("completed results required")
    fields={}
    for k in sorted(a["data"].keys()&b["data"].keys()):
        x,y=a["data"][k],b["data"][k]
        if (x is None or type(x) in (str,int,float,bool)) and (y is None or type(y) in (str,int,float,bool)):
            fields[k]={"left":x,"right":y,"equal":canonical(x)==canonical(y)}
    return {"graph_hash":a["input_hash"],"view_hash":a["view_hash"],"methods":[a["method"],b["method"]],
            "same_query":a["options_hash"]==b["options_hash"],"fields":fields,
            "note":"Side-by-side observations; no equivalence of different metric definitions is inferred."}

def summarize_trials(trials):
    grouped={}
    for trial in trials:
        for i,r in enumerate(trial.get("results",[])):
            key=(i,r["method"]);bucket=grouped.setdefault(key,{"method_index":i,"method":r["method"],"completed":0,"failed":0,"metrics":{}})
            if r["status"]!="completed":bucket["failed"]+=1;continue
            bucket["completed"]+=1
            for field,value in r["result"]["data"].items():
                if value is None or type(value) in (int,float):
                    m=bucket["metrics"].setdefault(field,{"observations":[],"undefined":0})
                    if value is None:m["undefined"]+=1
                    else:m["observations"].append(value)
    for bucket in grouped.values():
        for m in bucket["metrics"].values():
            m["observed"]=len(m["observations"])
            m["absent"]=bucket["completed"]-m["observed"]-m["undefined"]
            m["denominator"]=len(trials)
            m["failed_or_unattempted"]=len(trials)-bucket["completed"]
    return list(grouped.values())
