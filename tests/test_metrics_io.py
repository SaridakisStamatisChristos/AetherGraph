import pytest
import math
from aethergraph import GraphSpec,MethodRequest,run_algorithm
from aethergraph.generators import make_graph
from aethergraph.io import Project, load_graph
from aethergraph.errors import GraphError
from test_core import graph

def test_generators():
    assert len(make_graph(dict(family="er",n=5,p=0)).to_dict()["edges"])==0
    assert len(make_graph(dict(family="er",n=5,p=1)).to_dict()["edges"])==10
    assert len(make_graph(dict(family="ba",n=8,m=2)).to_dict()["edges"])==12
    assert len(make_graph(dict(family="ws",n=10,k=4,p=.2)).to_dict()["edges"])==20

def test_metrics():
    g=graph([("a","b",1),("b","c",1),("c","d",1)],"undirected_simple")
    p=run_algorithm(g,MethodRequest("metrics.descriptive")).to_dict()["data"]
    assert list(p["degree"].values())==[1,2,2,1] and p["density"]==.5
    p=run_algorithm(g,MethodRequest("metrics.pagerank",{"alpha":0})).to_dict()["data"]
    assert p["converged"] and all(v==.25 for v in p["values"].values())

def test_project(tmp_path):
    g=graph([("a","b",1)])
    p=Project.create(tmp_path/"p",g)
    new=p.commit([dict(kind="set_edge_attribute",edge_id="0",field="w",old=1,new=0)],g.hash)
    assert p.graph(g.hash).hash==g.hash and p.graph().hash==new.hash!=g.hash

def test_dtd(tmp_path):
    p=tmp_path/"evil.graphml";p.write_text('<!DOCTYPE graphml [<!ENTITY x SYSTEM "file:///etc/passwd">]><graphml/>')
    with pytest.raises(GraphError):load_graph(p,"graphml")
