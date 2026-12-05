import json
import pytest
from pathlib import Path
from importlib.resources import files
from jsonschema import Draft202012Validator
from aethergraph import GraphSpec,MethodRequest,run_algorithm
from aethergraph.io import Project,export_csv,export_graphml,load_graph,backup_project,safe_path
from aethergraph.errors import GraphError
from test_core import graph

def test_schema_packaged():
    p=files("aethergraph").joinpath("schemas","graph-v1.json")
    schema=json.loads(p.read_text(encoding="utf-8"))
    g=graph([("a","b",0),("b","c",9007199254740993)],"directed_multi")
    Draft202012Validator(schema).validate(g.to_dict())
    bad=g.to_dict();bad["kind"]="bogus"
    assert not Draft202012Validator(schema).is_valid(bad)
    with pytest.raises(GraphError):GraphSpec(bad)

def test_csv_graphml_roundtrip(tmp_path):
    g=graph([("a","b",0),("b","c",9007199254740993)],"directed_multi")
    options=export_csv(g,tmp_path/"csv");options["nodes"]=str(tmp_path/"csv"/"nodes.csv")
    assert load_graph(tmp_path/"csv"/"edges.csv","csv",options).hash==g.hash
    o=export_graphml(g,tmp_path/"g.graphml")
    assert load_graph(tmp_path/"g.graphml","graphml",o).hash==g.hash

def test_backup_and_fault(tmp_path,monkeypatch):
    g=graph([("a","b",1)]);p=Project.create(tmp_path/"p",g)
    import aethergraph.io as io
    original=io.write_json
    def fault(path,*args,**kwargs):
        if Path(path).name=="project.json":raise OSError("fault before manifest")
        return original(path,*args,**kwargs)
    with monkeypatch.context() as ctx:
        ctx.setattr(io,"write_json",fault)
        with pytest.raises(OSError):p.commit([dict(kind="set_edge_attribute",edge_id="0",field="w",old=1,new=0)],g.hash)
    assert p.graph().hash==g.hash
    b=backup_project(p,tmp_path/"backup");assert b.graph().hash==g.hash

def test_case_collision(tmp_path):
    (tmp_path/"Graph").mkdir()
    with pytest.raises(GraphError):safe_path(tmp_path,"graph")
