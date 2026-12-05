"""Reproducible bounded trials and fresh snapshot replay."""
from itertools import product
import time
from .model import digest, edit_graph, GraphSpec
from .sdk import run_algorithm, MethodRequest
from .generators import make_graph
from .errors import GraphError, Conflict

def replay(base,events,queries,budget=1000):
    if len(events)>budget: raise GraphError("event budget exceeded")
    current=base; seen=set(); previous=None; records=[]
    def snapshot(tick,sequence,g,update_seconds):
        results=[]
        for q in queries:
            results.append(run_algorithm(g,MethodRequest(q["method"],q.get("options",{}))).to_dict())
        return dict(tick=tick,sequence=sequence,graph=g.to_dict(),hash=g.hash,update_seconds=update_seconds,results=results)
    records.append(snapshot(None,None,current,0))
    for e in events:
        k=(e["tick"],e["sequence"])
        if any(type(x) is not int for x in k) or (previous is not None and k<=previous) or e["event_id"] in seen: raise GraphError("invalid event order or duplicate ID")
        start=time.perf_counter()
        if e.get("expected_hash")!=current.hash: raise Conflict("event parent hash mismatch")
        ops=e.get("operations")
        if ops is None: ops=[{k:v for k,v in e.items() if k not in ("tick","sequence","event_id","expected_hash")}]
        current=edit_graph(current,ops,current.hash); elapsed=time.perf_counter()-start
        records.append(snapshot(*k,current,elapsed)); seen.add(e["event_id"]); previous=k
    return records

def run_experiment(graph,spec):
    sweeps=spec.get("sweeps",{}); keys=sorted(sweeps); reps=spec.get("replicates",1)
    if type(reps) is not int or not 1<=reps<=100: raise GraphError("invalid replicate count")
    count=reps
    for k in keys:
        if not isinstance(sweeps[k],list) or not sweeps[k]: raise GraphError("invalid sweep")
        count*=len(sweeps[k])
    if count>100: raise GraphError("trial budget exceeded")
    identity=digest({"graph":None if graph is None else graph.hash,"spec":spec}); trials=[]; start=time.monotonic()
    budget=spec.get("wall_seconds",60)
    if type(budget) not in (int,float) or not 0<budget<=3600: raise GraphError("invalid wall budget")
    for idx,vals in enumerate(product(*(sweeps[k] for k in keys))):
        for rep in range(reps):
            if time.monotonic()-start>=budget: return dict(id=identity,trials=trials,remaining=count-len(trials),status="budget_exhausted")
            seed=int(digest([identity,idx,rep])[:8],16); params=dict(zip(keys,vals))
            row=dict(index=idx,replicate=rep,seed=seed,parameters=params)
            try:
                g=graph if "generator" not in spec else make_graph(dict(spec["generator"],**params,seed=seed))
                if g is None: raise GraphError("graph required")
                row["graph_hash"]=g.hash
                opts=dict(spec.get("options",{}))
                if "generator" not in spec:opts.update(params)
                row["result"]=run_algorithm(g,MethodRequest(spec["method"],opts)).to_dict(); row["status"]="completed"
            except (ValueError,ArithmeticError,KeyError) as e: row.update(status="failed",reason=str(e))
            trials.append(row)
    return dict(id=identity,trials=trials,remaining=0,status="completed")
