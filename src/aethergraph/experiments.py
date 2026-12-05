"""Reproducible bounded trials and fresh snapshot replay."""
from itertools import product
import time
from .model import digest, edit_graph, GraphSpec
from .sdk import run_algorithm, MethodRequest
from .generators import make_graph
from .errors import GraphError, Conflict

def replay(base,events,queries,budget=1000,progress=None,cancelled=None):
    if len(events)>budget: raise GraphError("event budget exceeded")
    current=base; seen=set(); previous=None; records=[]
    def snapshot(tick,sequence,g,update_seconds):
        results=[]
        for q in queries:
            results.append(run_algorithm(g,MethodRequest(q["method"],q.get("options",{}))).to_dict())
        return dict(tick=tick,sequence=sequence,graph=g.to_dict(),hash=g.hash,update_seconds=update_seconds,results=results)
    records.append(snapshot(None,None,current,0))
    for e in events:
        if cancelled is not None and cancelled():raise GraphError("replay cancelled")
        k=(e["tick"],e["sequence"])
        if any(type(x) is not int for x in k) or (previous is not None and k<=previous) or e["event_id"] in seen: raise GraphError("invalid event order or duplicate ID")
        start=time.perf_counter()
        if e.get("expected_hash")!=current.hash: raise Conflict("event parent hash mismatch")
        ops=e.get("operations")
        if ops is None: ops=[{k:v for k,v in e.items() if k not in ("tick","sequence","event_id","expected_hash")}]
        current=edit_graph(current,ops,current.hash); elapsed=time.perf_counter()-start
        records.append(snapshot(*k,current,elapsed)); seen.add(e["event_id"]); previous=k
        if progress is not None:progress(len(records)-1,len(events))
    return records

def snapshot_at(records,tick,sequence=None):
    """Last committed state at an inclusive event boundary; None means end of tick."""
    if type(tick) is not int or (sequence is not None and type(sequence) is not int):
        raise GraphError("invalid snapshot boundary")
    candidates=[r for r in records if r["tick"] is None or r["tick"]<tick or
        (r["tick"]==tick and (sequence is None or r["sequence"]<=sequence))]
    if not candidates:raise GraphError("missing initial snapshot")
    return candidates[-1]

def run_experiment(graph,spec,checkpoint=None,resume=None,progress=None,cancelled=None):
    """Deterministic paired trials with atomic caller-controlled checkpointing.

    Wall budget applies to each invocation; identity covers scientific inputs.
    Checkpoints carry a digest to detect corruption, not authenticate authorship.
    """
    import math
    from .wire import encode_result,decode_result
    if not isinstance(spec,dict):raise GraphError("experiment object required")
    sweeps=spec.get("sweeps",{}); keys=sorted(sweeps); reps=spec.get("replicates",1)
    if type(reps) is not int or not 1<=reps<=100: raise GraphError("invalid replicate count")
    count=reps
    for k in keys:
        if not isinstance(sweeps[k],list) or not sweeps[k]: raise GraphError("invalid sweep")
        count*=len(sweeps[k])
    methods=spec.get("methods",[{"method":spec.get("method"),"options":spec.get("options",{})}])
    if not isinstance(methods,list) or not 1<=len(methods)<=8 or any(not isinstance(m,dict) or not isinstance(m.get("method"),str) or not isinstance(m.get("options",{}),dict) for m in methods):raise GraphError("invalid paired methods")
    if count*len(methods)>100:raise GraphError("trial budget exceeded")
    budget=spec.get("wall_seconds",60)
    if type(budget) not in (int,float) or not math.isfinite(budget) or not 0<budget<=3600:raise GraphError("invalid wall budget")
    identity=digest({"graph":None if graph is None else graph.hash,"spec":{k:v for k,v in spec.items() if k!="wall_seconds"}})
    plan=[]
    for idx,vals in enumerate(product(*(sweeps[k] for k in keys))):
        for rep in range(reps):
            seed=int(digest([identity,idx,rep,"graph"])[:8],16)
            plan.append(dict(index=idx,replicate=rep,seed=seed,parameters=dict(zip(keys,vals))))
    trials=[];start=time.monotonic()
    if resume is not None:
        resume=decode_result(resume)
        if resume.get("id")!=identity or digest(resume.get("trials"))!=resume.get("checkpoint_hash"):raise GraphError("checkpoint identity or integrity mismatch")
        trials=resume["trials"]
        if not isinstance(trials,list) or len(trials)>count:raise GraphError("checkpoint trial count")
        for r,p in zip(trials,plan):
            if any(r.get(k)!=v for k,v in p.items()) or r.get("status") not in ("completed","failed"):raise GraphError("checkpoint trial mismatch")
    def report(status):
        completed=sum(r["status"]=="completed" for r in trials)
        return dict(id=identity,trials=trials.copy(),remaining=count-len(trials),status=status,checkpoint_hash=digest(trials),counts={"completed":completed,"failed":len(trials)-completed,"planned":count})
    for row in plan[len(trials):]:
        if cancelled is not None and cancelled():return report("cancelled")
        if time.monotonic()-start>=budget:return report("budget_exhausted")
        row=dict(row);params=row["parameters"]
        try:
            g=graph if "generator" not in spec else make_graph(dict(spec["generator"],**params,seed=row["seed"]))
            if g is None:raise GraphError("graph required")
            row["graph_hash"]=g.hash;results=[]
            for j,m in enumerate(methods):
                opts=dict(m.get("options",{}))
                if "generator" not in spec:opts.update(params)
                if m["method"]=="community.louvain" and "seed" not in opts:
                    opts["seed"]=int(digest([identity,row["index"],row["replicate"],j,"algorithm"])[:8],16)
                try:
                    result=run_algorithm(g,MethodRequest(m["method"],opts)).to_dict()
                    results.append(dict(method=m["method"],status="completed",result=result))
                except (ValueError,ArithmeticError,KeyError,TypeError) as e:
                    results.append(dict(method=m["method"],status="failed",reason=str(e)))
            row["results"]=results
            row["status"]="completed" if all(r["status"]=="completed" for r in results) else "failed"
            if len(results)==1 and "result" in results[0]:row["result"]=results[0]["result"]
        except (ValueError,ArithmeticError,KeyError,TypeError) as e:row.update(status="failed",reason=str(e))
        trials.append(row)
        if progress is not None:progress(len(trials),count)
        if checkpoint is not None:checkpoint(encode_result(report("completed" if len(trials)==count else "in_progress")))
    return report("completed")
