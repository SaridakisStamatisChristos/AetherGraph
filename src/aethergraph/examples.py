"""Editable synthetic example catalog."""
from .model import GraphSpec
from .generators import make_graph

def make(name,edges,nodes,kind="directed_simple",role="cost"):
    return GraphSpec(dict(schema="aether.graph/v1",id=name,kind=kind,attribute_schema={"w":{"type":"int64","role":role}},nodes=[{"id":v} for v in nodes],edges=[dict(id="e"+str(i),source=u,target=v,attributes={"w":w}) for i,(u,v,w) in enumerate(edges)],provenance={"origin":"synthetic example"}))
def catalog():
    p=[("a","b",0),("b","c",2),("a","c",5)]
    u="undirected_simple"
    records={
        "shortest-paths":(make("shortest-paths",p,"abcd"),"shortest.dijkstra",dict(source="a",target="c",field="w")),
        "unreachable":(make("unreachable",[("a","b",1)],"abc"),"shortest.dijkstra",dict(source="b",target="a",field="w")),
        "signed-path":(make("signed-path",[("a","b",-2),("b","c",1)],"abc"),"shortest.bellman_ford",dict(source="a",target="c",field="w")),
        "negative-cycle":(make("negative-cycle",[("a","b",-3),("b","a",1),("b","c",1)],"abcd"),"shortest.bellman_ford",dict(source="a",target="c",field="w")),
        "bfs-vs-weight":(make("bfs-vs-weight",p,"abc"),"traversal.bfs",dict(source="a",target="c")),
        "scc":(make("scc",[("a","b",1),("b","a",1),("b","c",1),("c","d",1),("d","c",1)],"abcde"),"structure.components",{}),
        "dag":(make("dag",[("a","b",1),("a","c",1),("b","d",1),("c","d",1)],"abcd"),"structure.components",{}),
        "forest":(make("forest",[("a","b",-2),("b","c",3),("a","c",5),("d","e",1)],"abcde",u),"spanning.kruskal",dict(field="w")),
        "flow":(make("flow",[("a","b",3),("a","c",2),("b","d",3),("c","d",2)],"abcd",role="capacity"),"flow.maximum",dict(source="a",sink="d",field="w")),
        "centrality":(make("centrality",[("a","b",1),("b","c",1)],"abc",u),"metrics.centrality",{}),
        "pagerank":(make("pagerank",[("a","b",1),("b","c",1),("c","a",1)],"abcd"),"metrics.pagerank",{}),
        "communities":(make("communities",[("a","b",1),("b","c",1),("a","c",1),("d","e",1),("e","f",1),("d","f",1)],"abcdef",u),"community.louvain",{}),
        "er":(make_graph(dict(family="er",n=20,p=.15,seed=11)),"metrics.descriptive",{}),
        "ba-ws":(make_graph(dict(family="ba",n=20,m=2,seed=12)),"metrics.descriptive",{}),
        "dynamic":(make("dynamic",p,"abc"),"shortest.dijkstra",dict(source="a",target="c",field="w")),
        "parallel":(make("parallel",[("a","b",5),("a","b",0),("b","b",0),("b","c",2)],"abc","directed_multi"),"shortest.dijkstra",dict(source="a",target="c",field="w"))
    }
    return records

def export_examples(directory):
    """Materialize editable project copies, query files, and verified expected outputs."""
    from pathlib import Path
    from .io import Project,write_json
    from .sdk import run_algorithm,MethodRequest
    from .model import edit_graph
    root=Path(directory);root.mkdir(parents=True,exist_ok=False)
    import json
    from importlib.resources import files
    expectations=json.loads(files("aethergraph").joinpath("examples/expectations.json").read_text(encoding="utf-8"))
    items=[]
    for name,(g,m,o) in catalog().items():
        project=Project.create(root/name,g);r=run_algorithm(g,MethodRequest(m,o));project.record(r)
        write_json(root/name/"options.json",o,False)
        write_json(root/name/"reference-expectation.json",expectations[name],False)
        write_json(root/name/"observed.json",r.to_wire(),False)
        items.append({"id":name,"graph_hash":g.hash,"method":m,"options":o})
        if name=="dynamic":
            event={"tick":10,"sequence":0,"event_id":"increase-cost","expected_hash":g.hash,"operations":[{"kind":"set_edge_attribute","edge_id":"e0","field":"w","old":0,"new":6}]}
            write_json(root/name/"events.json",[event],False);write_json(root/name/"queries.json",[{"method":m,"options":o}],False)
        if name=="er":
            write_json(root/name/"experiment.json",{"schema":"aether.graph.experiment/v1","generator":{"family":"er","n":20},"sweeps":{"p":[.1,.2,.3]},"replicates":4,"method":"metrics.descriptive"},False)
        if name=="ba-ws":
            write_json(root/name/"ws.json",make_graph({"family":"ws","n":20,"k":4,"p":.1,"seed":12}).to_dict(),False)
    write_json(root/"catalog.json",items,False)
    return {"count":len(items),"examples":items}
