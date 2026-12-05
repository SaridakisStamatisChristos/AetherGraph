"""Small independent structural and traversal reference checks.

These checks use reachability/deletion instead of NetworkX and deliberately
bound expensive reference operations. Large-domain producer results are not
misrepresented as independently certified.
"""
def structure_check(graph, data):
    d=graph.to_dict()
    nodes={n["id"] for n in d["nodes"]}
    edges=d["edges"]
    if len(nodes)>100 or len(edges)>500:
        return None
    def reach(start, directed, omit_edge=None, omit_node=None, reverse=False):
        adj={v:[] for v in nodes if v!=omit_node}
        for e in edges:
            u,v=e["source"],e["target"]
            if e["id"]==omit_edge or omit_node in (u,v):continue
            if reverse:u,v=v,u
            adj[u].append(v)
            if not directed:adj[v].append(u)
        seen={start};queue=[start]
        while queue:
            u=queue.pop()
            for v in adj[u]:
                if v not in seen:seen.add(v);queue.append(v)
        return seen
    def groups(strong=False, omit_edge=None, omit_node=None):
        pending=nodes-{omit_node};out=[]
        while pending:
            u=min(pending);c=reach(u,strong,omit_edge,omit_node)
            if strong:c&=reach(u,True,omit_edge,omit_node,reverse=True)
            out.append(sorted(c));pending-=c
        return sorted(out)
    if graph.directed:
        strong=groups(True)
        if data["strong"]!=strong or data["weak"]!=groups():return False
        member={v:i for i,g in enumerate(strong) for v in g};mapping={}
        for e in edges:
            u,v=member[e["source"]],member[e["target"]]
            if u!=v:mapping.setdefault((u,v),[]).append(e["id"])
        expected=[dict(source=u,target=v,edges=ids) for (u,v),ids in sorted(mapping.items())]
        if data["condensation"]!=expected:return False
        cyclic=any(len(c)>1 for c in strong) or any(e["source"]==e["target"] for e in edges)
        if cyclic:
            c=data["cycle"]
            if data["topological"] is not None or not c:return False
            pairs={(e["source"],e["target"]) for e in edges}
            return all(tuple(x[:2]) in pairs and x[1]==c[(i+1)%len(c)][0] for i,x in enumerate(c))
        order=data["topological"]
        if not isinstance(order,list) or set(order)!=nodes or len(order)!=len(nodes) or data["cycle"] is not None:return False
        pos={v:i for i,v in enumerate(order)}
        return all(pos[e["source"]]<pos[e["target"]] for e in edges)
    baseline=groups()
    if data["components"]!=baseline:return False
    if graph.multi:return data["bridges"] is None and data["articulations"] is None
    return (data["bridges"]==sorted(e["id"] for e in edges if len(groups(omit_edge=e["id"]))>len(baseline))
        and data["articulations"]==sorted(u for u in nodes if len(groups(omit_node=u))>len(baseline)))

def dfs_check(graph,p):
    d=graph.to_dict();adj={n["id"]:[] for n in d["nodes"]}
    for e in d["edges"]:
        u,v,i=e["source"],e["target"],e["id"]
        adj[u].append((v,i))
        if not graph.directed and u!=v:adj[v].append((u,i))
    source=p["source"];target=p["target"]
    # Explicit continuation frames instead of the producer's iterator stack.
    pending=[(source,None,None)];depth={};parents={};order=[]
    while pending:
        u,parent,edge=pending.pop()
        if u in depth:continue
        order.append(u);depth[u]=0 if parent is None else depth[parent]+1
        if parent is not None:parents[u]=[parent,edge]
        for v,i in reversed(sorted(adj[u])):
            if v not in depth:pending.append((v,u,i))
    if p["order"]!=order or p["parents"]!=parents or p["labels"]!={u:depth.get(u) for u in adj} or p["affected"]:return False
    if target is None:return True
    if target not in depth:return p["outcome"]=="UNREACHABLE" and p["distance"] is None and not p["nodes"] and not p["edges"]
    path=[target];es=[]
    while path[-1]!=source:
        u,i=parents[path[-1]];path.append(u);es.append(i)
    return p["outcome"]=="FINITE" and p["distance"]==depth[target] and p["nodes"]==path[::-1] and p["edges"]==es[::-1]

def centrality_check(graph,p):
    """Independent all-source shortest-path count identity on small graphs."""
    import math
    d=graph.to_dict();ns=[n["id"] for n in d["nodes"]];n=len(ns)
    if n>40:return None
    adj={u:set() for u in ns}
    for e in d["edges"]:
        u,v=e["source"],e["target"];adj[u].add(v)
        if not graph.directed:adj[v].add(u)
    distances={};counts={}
    for s in ns:
        dist={s:0};sigma={s:1};front={s}
        while front:
            nxt=set()
            for u in front:
                for v in adj[u]:
                    if v not in dist:dist[v]=dist[u]+1;sigma[v]=0;nxt.add(v)
                    if dist[v]==dist[u]+1:sigma[v]+=sigma[u]
            front=nxt
        distances[s]=dist;counts[s]=sigma
    expected={k:{} for k in ("closeness","harmonic","betweenness")}
    for v in ns:
        others=[x for u,x in distances[v].items() if u!=v];r=len(others)
        expected["closeness"][v]=r*r/((n-1)*sum(others)) if r and n>1 else 0
        expected["harmonic"][v]=sum(1/x for x in others)
        total=0
        for s in ns:
            if s==v or v not in distances[s]:continue
            for t in ns:
                if t in (s,v) or t not in distances[v] or t not in distances[s]:continue
                if distances[s][v]+distances[v][t]==distances[s][t]:
                    total+=counts[s][v]*counts[v][t]/counts[s][t]
        expected["betweenness"][v]=total/((n-1)*(n-2)) if n>2 else 0
    return all(set(p[k])==set(ns) and all(math.isclose(p[k][v],x,rel_tol=1e-10,abs_tol=1e-12) for v,x in table.items()) for k,table in expected.items())

def descriptive_check(graph,p,options):
    from .model import numeric
    import math
    d=graph.to_dict();ns=[n["id"] for n in d["nodes"]];n=len(ns);m=len(d["edges"])
    incoming=dict.fromkeys(ns,0);outgoing=dict.fromkeys(ns,0);adj={u:set() for u in ns}
    field=options.get("field");weights=numeric(graph,field,"strength") if field is not None else None
    strength=dict.fromkeys(ns,0)
    for e in d["edges"]:
        u,v=e["source"],e["target"];outgoing[u]+=1;incoming[v]+=1
        adj[u].add(v);adj[v].add(u)
        if weights is not None:
            strength[u]+=weights[e["id"]];strength[v]+=weights[e["id"]]
    degree={u:incoming[u]+outgoing[u] for u in ns};hist={}
    for x in degree.values():hist[str(x)]=hist.get(str(x),0)+1
    density=None if graph.multi or n<2 else m*(1 if graph.directed else 2)/(n*(n-1))
    seen=set();sizes=[]
    for u in ns:
        if u in seen:continue
        queue=[u];seen.add(u);size=0
        while queue:
            v=queue.pop();size+=1
            for w in adj[v]-seen:seen.add(w);queue.append(w)
        sizes.append(size)
    if p["nodes"]!=n or p["edges"]!=m or p["degree"]!=degree or p["degree_histogram"]!=hist or p["density"]!=density or p["component_sizes"]!=sorted(sizes,reverse=True):return False
    if graph.directed and (p["in_degree"]!=incoming or p["out_degree"]!=outgoing):return False
    if weights is not None:
        if set(p["strength"])!=set(ns) or any(p["strength"][u]!=strength[u] and (type(strength[u]) is int or not math.isclose(p["strength"][u],strength[u],rel_tol=1e-10,abs_tol=1e-12)) for u in ns):return False
    if not graph.directed and not graph.multi:
        # Count closed ordered wedges; the provider uses triangle enumeration.
        if sum(x*x for x in degree.values())>2_000_000:return None
        wedges={u:len(adj[u])*(len(adj[u])-1) for u in ns}
        closed={u:sum(w in adj[v] for v in adj[u] for w in adj[u] if v!=w) for u in ns}
        c={u:closed[u]/wedges[u] if wedges[u] else 0 for u in ns}
        total=sum(wedges.values());trans=sum(closed.values())/total if total else None
        if p["clustering"]!=c or p["transitivity"]!=trans:return False
        avg=sum(c.values())/n if n else None
        if avg is None:
            if p["average_clustering"] is not None:return False
        elif not math.isclose(avg,p["average_clustering"],rel_tol=1e-10,abs_tol=1e-12):return False
        pairs=[(degree[e["source"]],degree[e["target"]]) for e in d["edges"]]
        if pairs:
            mean=sum(a+b for a,b in pairs)/(2*m)
            denom=sum((a-mean)**2+(b-mean)**2 for a,b in pairs)
            expected=2*sum((a-mean)*(b-mean) for a,b in pairs)/denom if denom else None
        else:expected=None
        if expected is None:
            if p["assortativity"] is not None:return False
        elif not math.isclose(expected,p["assortativity"],abs_tol=1e-12,rel_tol=1e-10):return False
    return True
