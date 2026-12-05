"""Stable edge-resolved traversals and target-specific shortest walks."""
from collections import deque
import heapq
import math
from .errors import GraphError, NumericError
from .model import numeric

def adjacency(graph, weights=None):
    d=graph.to_dict(); adj={n["id"]:[] for n in d["nodes"]}
    for e in d["edges"]:
        u,v,i=e["source"],e["target"],e["id"]; w=1 if weights is None else weights[i]
        adj[u].append((v,i,w))
        if not graph.directed and u!=v: adj[v].append((u,i,w))
    for a in adj.values(): a.sort()
    return adj

def add(a,b):
    v=a+b
    if isinstance(v,float) and not math.isfinite(v): raise NumericError("path arithmetic overflow")
    return v

def paths(graph, method, source, target=None, field=None, trace_limit=10000):
    if type(trace_limit) is not int or not 0<=trace_limit<=100000: raise GraphError("invalid trace limit")
    weights=None if method in ("bfs","dfs") else numeric(graph,field,"cost")
    if method=="dijkstra" and any(w<0 for w in weights.values()): raise GraphError("negative Dijkstra weight")
    if method=="bellman_ford" and not graph.directed: raise GraphError("signed paths require directed graph")
    adj=adjacency(graph,weights)
    if source not in adj or (target is not None and target not in adj): raise GraphError("unknown query vertex")
    dist={source:0}; pred={}; trace=[]; count=0; order=[]; affected=set()
    def event(kind, **kw):
        nonlocal count
        if count<trace_limit: trace.append(dict(index=count,operation=kind,**kw))
        count+=1
    event("discover",node=source,distance=0)
    if method=="bfs":
        q=deque([source])
        while q:
            u=q.popleft(); order.append(u); event("visit",node=u)
            for v,i,w in adj[u]:
                event("examine",edge=i,node=v)
                if v not in dist:
                    dist[v]=dist[u]+1; pred[v]=(u,i); q.append(v); event("discover",node=v,edge=i,parent=u,distance=dist[v])
            event("finish",node=u)
    elif method=="dfs":
        order=[source]; stack=[(source,iter(adj[source]))]
        while stack:
            u,it=stack[-1]
            try: v,i,w=next(it)
            except StopIteration:
                event("finish",node=u); stack.pop(); continue
            event("examine",edge=i,node=v)
            if v not in dist:
                pred[v]=(u,i); dist[v]=dist[u]+1; order.append(v); event("discover",node=v,edge=i,parent=u,distance=dist[v]); stack.append((v,iter(adj[v])))
    elif method=="dijkstra":
        q=[(0,source)]; done=set()
        while q:
            du,u=heapq.heappop(q)
            if u in done or du!=dist[u]: continue
            done.add(u); order.append(u); event("settle",node=u,distance=du)
            for v,i,w in adj[u]:
                cand=add(du,w); event("examine",edge=i,node=v)
                if v not in dist or cand<dist[v]:
                    old=dist.get(v); dist[v]=cand; pred[v]=(u,i); heapq.heappush(q,(cand,v)); event("relax",edge=i,node=v,parent=u,before=old,after=cand)
    elif method=="bellman_ford":
        arcs=[(u,v,i,w) for u,items in adj.items() for v,i,w in items]
        if len(adj)*len(arcs)>10_000_000: raise GraphError("Bellman-Ford work budget exceeded")
        for _ in range(max(0,len(adj)-1)):
            changed=False
            for u,v,i,w in arcs:
                if u not in dist: continue
                cand=add(dist[u],w)
                if v not in dist or cand<dist[v]:
                    old=dist.get(v); dist[v]=cand; pred[v]=(u,i); changed=True; event("relax",edge=i,node=v,parent=u,before=old,after=cand)
            if not changed: break
        for u,v,i,w in arcs:
            if u in dist and (v not in dist or add(dist[u],w)<dist[v]): affected.add(v)
        q=deque(sorted(affected))
        while q:
            for v,i,w in adj[q.popleft()]:
                if v not in affected: affected.add(v); q.append(v)
    else: raise GraphError("unknown traversal method")
    labels={v:None if v in affected else dist.get(v) for v in adj}
    out=dict(source=source,target=target,labels=labels,parents={v:list(p) for v,p in pred.items() if v not in affected},order=order,affected=sorted(affected),trace=trace,trace_count=count,trace_truncated=count>len(trace))
    if target is not None:
        status="NEGATIVE_CYCLE_AFFECTED" if target in affected else "FINITE" if target in dist else "UNREACHABLE"
        nodes=[]; edges=[]
        if status=="FINITE":
            v=target; nodes=[v]
            while v!=source:
                if v not in pred or len(nodes)>=len(adj): raise NumericError("invalid predecessor chain")
                v,i=pred[v]; nodes.append(v); edges.append(i)
            nodes.reverse(); edges.reverse()
        spec=graph.to_dict()["attribute_schema"].get(field,{}) if field else {}
        out.update(outcome=status,nodes=nodes,edges=edges,distance=labels[target],distance_type=spec.get("type","int64"),distance_unit=spec.get("unit","edges" if weights is None else "declared edge units"),distance_reason=None if status=="FINITE" else status.lower())
    return out
