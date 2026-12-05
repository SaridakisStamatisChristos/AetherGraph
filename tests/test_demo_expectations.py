import json
from importlib.resources import files
from aethergraph.examples import catalog
from aethergraph.sdk import MethodRequest,run_algorithm
def test_independent_demo_expectations():
    specs=json.loads(files("aethergraph").joinpath("examples/expectations.json").read_text(encoding="utf-8"))
    assert set(specs)==set(catalog())
    for name,(g,m,o) in catalog().items():
        result=run_algorithm(g,MethodRequest(m,o)).to_dict()["data"]
        for key,value in specs[name].items():
            if key in result:assert result[key]==value,(name,key,result[key],value)
