import networkx as nx

def network(graph, values=None):
    d=graph.to_dict()
    cls={(False,False):nx.Graph,(True,False):nx.DiGraph,(False,True):nx.MultiGraph,(True,True):nx.MultiDiGraph}[graph.directed,graph.multi]
    g=cls()
    g.add_nodes_from(n["id"] for n in d["nodes"])
    for e in d["edges"]:
        data={"edge_id":e["id"]}
        if values is not None: data["value"]=values[e["id"]]
        if graph.multi: g.add_edge(e["source"],e["target"],key=e["id"],**data)
        else: g.add_edge(e["source"],e["target"],**data)
    return g
