"""Independent witness checks, without calling the producing algorithms."""
import math
from .model import numeric

def equal(a,b):
    if type(a) not in (int,float) or type(b) not in (int,float):return False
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
    certified={source}
    for v,l in labels.items():
        if l is None: continue
        x=v; seen=set()
        while x not in certified:
            if x in seen or x not in parents: return False
            seen.add(x); u,i=parents[x]
            if not arc(u,x,i) or labels.get(u) is None or not equal(labels[u]+weights[i],labels[x]): return False
            x=u
        certified.update(seen)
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
    # Independent cycle-property certificate with binary lifting; O((V+E)log V).
    d=graph.to_dict();w=numeric(graph,field,"cost");edges={e["id"]:e for e in d["edges"]};chosen=p["edges"]
    if len(set(chosen))!=len(chosen) or set(chosen)-set(edges):return False
    ns=[n["id"] for n in d["nodes"]];ix={u:i for i,u in enumerate(ns)};n=len(ns)
    adj=[[] for _ in ns]
    for e in chosen:
        u,v=ix[edges[e]["source"]],ix[edges[e]["target"]];adj[u].append((v,w[e]));adj[v].append((u,w[e]))
    parent=[-1]*n;depth=[0]*n;component=[-1]*n;cost=[None]*n;groups=[]
    for root in range(n):
        if component[root]>=0:continue
        component[root]=root;parent[root]=root;stack=[root];members=[]
        while stack:
            u=stack.pop();members.append(ns[u])
            for v,c in adj[u]:
                if v==parent[u]:continue
                if component[v]>=0:return False
                component[v]=root;parent[v]=u;cost[v]=c;depth[v]=depth[u]+1;stack.append(v)
        groups.append(sorted(members))
    if sorted(groups)!=sorted(sorted(c) for c in p["components"]):return False
    up=[parent];mx=[cost]
    def high(a,b):return b if a is None else a if b is None else max(a,b)
    for k in range(1,max(1,n.bit_length())):
        prev=up[-1];val=mx[-1]
        up.append([prev[prev[u]] for u in range(n)]);mx.append([high(val[u],val[prev[u]]) for u in range(n)])
    def maximum(u,v):
        best=None
        if depth[u]<depth[v]:u,v=v,u
        diff=depth[u]-depth[v]
        for k in range(len(up)):
            if diff>>k&1:best=high(best,mx[k][u]);u=up[k][u]
        if u==v:return best
        for k in reversed(range(len(up))):
            if up[k][u]!=up[k][v]:
                best=high(best,high(mx[k][u],mx[k][v]));u,v=up[k][u],up[k][v]
        return high(best,high(mx[0][u],mx[0][v]))
    for e in edges.values():
        u,v=ix[e["source"]],ix[e["target"]]
        if component[u]!=component[v]:return False
        m=maximum(u,v)
        if m is None or (m>w[e["id"]] and not equal(m,w[e["id"]])):return False
    return equal(sum(w[i] for i in chosen),p["total"])

def signed_check(graph,p,field):
    # Synchronous dynamic programming with independent reachability closure.
    # This differs from the in-place relaxation and queue used by the producer.
    d=graph.to_dict(); ns=[n["id"] for n in d["nodes"]]; weights=numeric(graph,field,"cost")
    arcs=[(e["source"],e["target"],weights[e["id"]]) for e in d["edges"]]
    source=p["source"]; labels={v:None for v in ns}; labels[source]=0
    for _ in range(max(0,len(ns)-1)):
        nxt=labels.copy()
        for u,w,c in arcs:
            if labels[u] is not None:
                candidate=labels[u]+c
                if nxt[w] is None or candidate<nxt[w]:nxt[w]=candidate
        if nxt==labels:break
        labels=nxt
    affected={w for u,w,c in arcs if labels[u] is not None and (labels[w] is None or labels[u]+c<labels[w])}
    while True:
        extended=affected|{w for u,w,c in arcs if u in affected}
        if extended==affected:break
        affected=extended
    if affected!=set(p["affected"]) or set(p["labels"])!=set(ns):return False
    for n in ns:
        expected=None if n in affected else labels[n]; actual=p["labels"][n]
        if expected is None or actual is None:
            if actual is not expected:return False
        elif not equal(expected,actual):return False
    # Delete affected vertices and validate the finite witness on unaffected domain.
    # Source affected implies no unaffected reachable vertices.
    if source in affected:
        if any(v is not None for v in p["labels"].values()):return False
    else:
        from .model import GraphSpec
        d["nodes"]=[n for n in d["nodes"] if n["id"] not in affected]
        d["edges"]=[e for e in d["edges"] if e["source"] not in affected and e["target"] not in affected]
        q=dict(p,affected=[],labels={k:v for k,v in p["labels"].items() if k not in affected})
        if q["target"] in affected:q["target"]=None
        if not path_check(GraphSpec(d),q,field):return False
    target=p["target"]
    if target is not None:
        expected="NEGATIVE_CYCLE_AFFECTED" if target in affected else "UNREACHABLE" if labels[target] is None else "FINITE"
        if p["outcome"]!=expected:return False
        if expected!="FINITE" and (p["nodes"] or p["edges"] or p["distance"] is not None):return False
    return True

def rank_check(graph,p,options):
    d=graph.to_dict(); nodes=[n["id"] for n in d["nodes"]]; r=p["values"]; n=len(nodes)
    if set(nodes)!=set(r):return False
    if not n:return p["residual"] is None and p["converged"]
    if any(not isinstance(x,(float,int)) or x<0 or not math.isfinite(x) for x in r.values()) or not equal(sum(r.values()),1):return False
    field=options.get("field"); weights=numeric(graph,field,"strength") if field is not None else {e["id"]:1 for e in d["edges"]}
    totals=dict.fromkeys(nodes,0)
    arcs=[]
    for e in d["edges"]:
        u,v,w=e["source"],e["target"],weights[e["id"]];arcs.append((u,v,w))
        if not graph.directed and u!=v:arcs.append((v,u,w))
    for u,v,w in arcs:totals[u]+=w
    alpha=options.get("alpha",.85);tol=options.get("tolerance",1e-10)
    incoming=dict.fromkeys(nodes,(1-alpha)/n+alpha*sum(r[u] for u in nodes if totals[u]==0)/n)
    for u,v,w in arcs:
        if totals[u]:incoming[v]+=alpha*(w/totals[u])*r[u]
    residual=sum(abs(r[u]-incoming[u]) for u in nodes)
    return p["converged"] and residual<=tol+1e-14 and abs(p["residual"]-residual)<=1e-12

def partition_check(graph,p,options):
    d=graph.to_dict(); ns={n["id"] for n in d["nodes"]}; groups=p["groups"]
    flat=[v for c in groups for v in c]
    if set(flat)!=ns or len(flat)!=len(ns) or any(not c for c in groups):return False
    field=options.get("field"); w=numeric(graph,field,"strength") if field is not None else {e["id"]:1 for e in d["edges"]}
    total=sum(w.values())
    if not total:return p["modularity"] is None
    membership={v:i for i,c in enumerate(groups) for v in c}
    degrees=dict.fromkeys(ns,0); same=0
    for e in d["edges"]:
        u,v=e["source"],e["target"]; x=w[e["id"]]
        degrees[u]+=x;degrees[v]+=x
        if membership[u]==membership[v]:same+=x
    expected=same/total-options.get("gamma",1.0)*sum((sum(degrees[v] for v in c)/(2*total))**2 for c in groups)
    return p["heuristic"] is True and p["modularity"] is not None and equal(expected,p["modularity"])
