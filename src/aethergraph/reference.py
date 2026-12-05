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
    def reach(start, directed, omit_edge=None, omit_node=None):
        seen={start}
        while True:
            nxt=seen.copy()
            for e in edges:
                u,v=e["source"],e["target"]
                if e["id"]==omit_edge or omit_node in (u,v):continue
                if u in seen:nxt.add(v)
                if not directed and v in seen:nxt.add(u)
            if nxt==seen:return seen
            seen=nxt
    def groups(strong=False, omit_edge=None, omit_node=None):
        pending=nodes-{omit_node};out=[]
        while pending:
            u=min(pending);c=reach(u,strong,omit_edge,omit_node)
            if strong:c={v for v in c if u in reach(v,True)}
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
