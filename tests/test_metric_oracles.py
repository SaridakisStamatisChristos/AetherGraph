import itertools
import random
import math
import numpy as np
from aethergraph.sdk import MethodRequest,run_algorithm,verify_result,GraphResult
from aethergraph.examples import make

def test_independent_metric_and_partition_ensembles():
    rng=random.Random(1254)
    for directed in (False,True):
        for trial in range(100):
            ns=list("abcdef")[:rng.randrange(1,7)]
            edges=[(u,v,rng.randrange(0,5)) for u in ns for v in ns if u!=v and (directed or u<v) and rng.random()<.45]
            g=make("ensemble",edges,ns,"directed_simple" if directed else "undirected_simple",role="strength")
            for m,o in [("metrics.descriptive",{"field":"w"}),("metrics.centrality",{})]:
                r=run_algorithm(g,MethodRequest(m,o))
                assert r.to_dict()["verification"]["verified"]
            if not directed:
                for m in ("community.louvain","community.greedy"):
                    r=run_algorithm(g,MethodRequest(m,{"field":"w","seed":trial}))
                    assert r.to_dict()["verification"]["verified"]
            r=run_algorithm(g,MethodRequest("metrics.pagerank",{"field":"w","alpha":.75,"tolerance":1e-11}))
            a=np.zeros((len(ns),len(ns)));idx={v:i for i,v in enumerate(ns)}
            for u,v,w in edges:
                a[idx[u],idx[v]]+=w
                if not directed:a[idx[v],idx[u]]+=w
            for i in range(len(ns)):
                s=a[i].sum();a[i]=a[i]/s if s else np.ones(len(ns))/len(ns)
            expected=np.linalg.solve(np.eye(len(ns))-.75*a.T,np.ones(len(ns))*.25/len(ns))
            actual=np.array([r.to_dict()["data"]["values"][v] for v in ns])
            assert np.allclose(actual,expected,rtol=0,atol=5e-11)
            assert verify_result(g,r)["verified"]

def test_forest_exhaustive_subsets():
    rng=random.Random(1109);ns=list("abcd")
    for trial in range(100):
        es=[(u,v,rng.randrange(-5,6)) for u,v in itertools.combinations(ns,2) if rng.random()<.6]
        g=make("forest",es,ns,"undirected_simple")
        def partition(selected):
            groups=[{u} for u in ns]
            for i in selected:
                u,v,w=es[i];a=next(x for x in groups if u in x);b=next(x for x in groups if v in x)
                if a is b:return None
                groups.remove(a);groups.remove(b);groups.append(a|b)
            return sorted(sorted(x) for x in groups)
        valid=[]
        for k in range(len(es)+1):
            for selected in itertools.combinations(range(len(es)),k):
                p=partition(selected)
                if p is not None:valid.append((len(p),sum(es[i][2] for i in selected)))
        expected=min(valid)
        r=run_algorithm(g,MethodRequest("spanning.kruskal",{"field":"w"}))
        assert (len(r.to_dict()["data"]["components"]),r.to_dict()["data"]["total"])==expected
        assert verify_result(g,r)["verified"]
