import random
import pytest
from aethergraph.model import strict_json
from aethergraph.errors import GraphError
from aethergraph.examples import make
from aethergraph.sdk import MethodRequest,run_algorithm,verify_result,GraphResult

def test_nonfinite_exponents():
    for value in ('1e309','-1e999','{"v":1e309}'):
        with pytest.raises(GraphError):strict_json(value)

def test_structural_and_dfs_reference():
    rng=random.Random(631)
    for directed in (False,True):
        for j in range(100):
            nodes=list("abcdef")[:rng.randrange(1,7)]
            edges=[(u,v,1) for u in nodes for v in nodes if u!=v and (directed or u<v) and rng.random()<.3]
            g=make("reference",edges,nodes,"directed_simple" if directed else "undirected_simple")
            for m,o in [("structure.components",{}),("traversal.dfs",{"source":nodes[0],"target":nodes[-1]})]:
                r=run_algorithm(g,MethodRequest(m,o))
                assert r.to_dict()["verification"]["verified"]
                broken=r.to_dict()
                key="order" if m=="traversal.dfs" else "strong" if directed else "components"
                broken["data"][key]=[]
                assert not verify_result(g,GraphResult.from_dict(broken))["verified"]
