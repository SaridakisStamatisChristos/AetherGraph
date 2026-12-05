"""Independent witness checks, without calling the producing algorithms."""
import math
from .model import numeric

def equal(a,b):
    if type(a) is int and type(b) is int: return a==b
    return math.isclose(a,b,abs_tol=1e-10,rel_tol=1e-8)

def flow_check(graph,p,field):
    cap=numeric(graph,field,"capacity"); nodes={n["id"] for n in graph.to_dict()["nodes"]}
    s,t=map(set,p["cut"])
    if s&t or s|t!=nodes or p["source"] not in s or p["sink"] not in t or set(p["flows"])!=set(cap): return False
    balance=dict.fromkeys(nodes,0); cut=0
    for e in graph.to_dict()["edges"]:
        u,v,i=e["source"],e["target"],e["id"]; f=p["flows"][i]
        if type(f) is not int or not 0<=f<=cap[i]: return False
        balance[u]+=f; balance[v]-=f
        if u in s and v in t: cut+=cap[i]
    return type(p["value"]) is int and cut==p["value"] and all(b==(p["value"] if v==p["source"] else -p["value"] if v==p["sink"] else 0) for v,b in balance.items())

def path_check(graph,p,field=None):
    d=graph.to_dict(); edges={e["id"]:e for e in d["edges"]}; labels=p["labels"]
    weights=numeric(graph,field,"cost") if field is not None else dict.fromkeys(edges,1)
    affected=set(p["affected"]); source=p["source"]
    if set(labels)!={n["id"] for n in d["nodes"]} or affected: return False
    if labels[source]!=0: return False
    parents=p["parents"]
    def arc(u,v,i):
        e=edges.get(i)
        return e is not None and ((e["source"],e["target"])==(u,v) or (not graph.directed and (e["target"],e["source"])==(u,v)))
    # Every finite label must be realized by a predecessor chain.
    for v,l in labels.items():
        if l is None: continue
        x=v; seen=set()
        while x!=source:
            if x in seen or x not in parents: return False
            seen.add(x); u,i=parents[x]
            if not arc(u,x,i) or labels.get(u) is None or not equal(labels[u]+weights[i],labels[x]): return False
            x=u
    for i,e in edges.items():
        arcs=[(e["source"],e["target"])]
        if not graph.directed: arcs.append(tuple(reversed(arcs[0])))
        for u,v in arcs:
            if labels[u] is not None and (labels[v] is None or (labels[v]>labels[u]+weights[i] and not equal(labels[v],labels[u]+weights[i]))): return False
    t=p.get("target")
    if t is not None:
        if labels[t] is None: return p["outcome"]=="UNREACHABLE" and p["distance"] is None and not p["nodes"] and not p["edges"]
        ns,es=p["nodes"],p["edges"]
        if p["outcome"]!="FINITE" or not ns or ns[0]!=source or ns[-1]!=t or len(ns)!=len(es)+1 or len(set(ns))!=len(ns): return False
        if not all(arc(u,v,i) for u,v,i in zip(ns,ns[1:],es)): return False
        return equal(sum(weights[i] for i in es),p["distance"]) and equal(labels[t],p["distance"])
    return True

def forest_check(graph,p,field):
    d=graph.to_dict(); w=numeric(graph,field,"cost"); edges={e["id"]:e for e in d["edges"]}; chosen=p["edges"]
    if len(set(chosen))!=len(chosen) or set(chosen)-set(edges): return False
    adj={n["id"]:[] for n in d["nodes"]}
    def search(u,v):
        stack=[(u,None)]; seen={u}
        while stack:
            x,m=stack.pop()
            if x==v: return True,m
            for y,c in adj[x]:
                if y not in seen: seen.add(y); stack.append((y,c if m is None else max(c,m)))
        return False,None
    for i in chosen:
        e=edges[i]; u,v=e["source"],e["target"]
        if search(u,v)[0]: return False
        adj[u].append((v,w[i])); adj[v].append((u,w[i]))
    for i,e in edges.items():
        connected,m=search(e["source"],e["target"])
        if not connected or m is None or (m>w[i] and not equal(m,w[i])): return False
    return equal(sum(w[i] for i in chosen),p["total"])
