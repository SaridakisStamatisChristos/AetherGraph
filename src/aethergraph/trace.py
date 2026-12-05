"""Independent replay of recorded BFS/DFS discovery events."""
from .errors import GraphError

def traversal_trace(graph,data):
    if data["trace_truncated"]:return {"complete":False,"events":len(data["trace"])}
    edges={e["id"]:e for e in graph.to_dict()["edges"]}
    discovered={};parents={};finished=set();source=data["source"]
    for i,e in enumerate(data["trace"]):
        if e["index"]!=i:raise GraphError("trace event index mismatch")
        kind=e["operation"];v=e.get("node")
        if kind=="discover":
            if v in discovered:raise GraphError("duplicate discovery")
            if i==0:
                if v!=source or e["distance"]!=0 or "edge" in e:raise GraphError("invalid source discovery")
            else:
                edge=edges[e["edge"]];u=edge["source"]
                if not graph.directed and u==v:u=edge["target"]
                if u not in discovered or u==v or (graph.directed and edge["target"]!=v) or v not in (edge["source"],edge["target"]) or discovered[u]+1!=e["distance"]:raise GraphError("invalid trace discovery")
                if "parent" in e and e["parent"]!=u:raise GraphError("trace parent mismatch")
                parents[v]=[u,e["edge"]]
            discovered[v]=e["distance"]
        elif kind=="examine":
            if e["edge"] not in edges:raise GraphError("unknown examined edge")
        elif kind=="visit":
            if v not in discovered:raise GraphError("visit before discovery")
        elif kind=="finish":
            if v not in discovered or v in finished:raise GraphError("invalid finish event")
            finished.add(v)
        else:raise GraphError("unknown traversal event")
    if parents!=data["parents"] or {v:d for v,d in data["labels"].items() if d is not None}!=discovered or finished!=set(discovered) or list(discovered)!=data["order"] or len(data["trace"])!=data["trace_count"]:raise GraphError("trace result mismatch")
    return {"complete":True,"events":len(data["trace"])}
