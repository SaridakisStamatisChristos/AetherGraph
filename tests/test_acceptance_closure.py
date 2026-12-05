import itertools,random,time,json
import pytest
from aethergraph import GraphSpec,MethodRequest,run_algorithm,edit_graph,verify_result
from aethergraph.examples import catalog,make
from aethergraph.generators import make_graph
from aethergraph.experiments import replay
from aethergraph.errors import GraphError,Conflict
from aethergraph.io import load_graph,save_graph,preview_import,Project
from aethergraph.jobs import Jobs
from aethergraph.render import build_scene
from aethergraph.model import digest
from aethergraph.exchange import write_exchange,read_exchange

def test_random_edit_and_replay_100():
    rng=random.Random(938)
    g=make("random-replay",[],"abcd","directed_simple")
    events=[];reference=g.to_dict()
    states=[g.hash];current=g
    for i in range(100):
        edges=reference["edges"]
        if edges and rng.random()<.5:
            edge=rng.choice(edges);op={"kind":"remove_edge","edge_id":edge["id"]};edges.remove(edge)
        else:
            present={(e["source"],e["target"]) for e in edges}
            choices=[(u,v) for u,v in itertools.permutations("abcd",2) if (u,v) not in present]
            if choices:
                u,v=rng.choice(choices);edge={"id":"x"+str(i),"source":u,"target":v,"attributes":{"w":rng.randrange(10)}};edges.append(edge);op={"kind":"add_edge","edge":edge}
            else:
                edge=edges.pop();op={"kind":"remove_edge","edge_id":edge["id"]}
        events.append({"tick":i,"sequence":0,"event_id":str(i),"expected_hash":current.hash,"operations":[op]})
        expected=GraphSpec(reference);current=edit_graph(current,[op],current.hash)
        assert current.hash==expected.hash;states.append(current.hash)
        with pytest.raises(GraphError):edit_graph(current,[{"kind":"add_node","node":{"id":"a"}}],current.hash)
        assert current.hash==expected.hash
    queries=[{"method":"shortest.dijkstra","options":{"source":"a","target":"d","field":"w"}},{"method":"structure.components"},{"method":"metrics.pagerank"}]
    snapshots=replay(g,events,queries)
    assert [r["hash"] for r in snapshots]==states
    for row in snapshots:
        d=GraphSpec(row["graph"])
        for q,r in zip(queries,row["results"]):
            assert r["data"]==run_algorithm(d,MethodRequest(q["method"],q.get("options",{}))).to_dict()["data"]
    with pytest.raises(GraphError):replay(g,[events[0],events[0]],queries)

def test_csv_1000_unicode_null_and_bad_rows(tmp_path):
    p=tmp_path/"edges.csv";nodes=tmp_path/"nodes.csv"
    nodes.write_text('id,label\nα,"quoted, label"\nβ,beta\n孤,isolated\n',encoding="utf-8")
    p.write_text("id,source,target,w\n"+"".join(f"e{i},α,β,{i if i else 0}\n" for i in range(1000)),encoding="utf-8")
    o={"kind":"directed_multi","nodes":str(nodes),"node_id":"id","node_label":"label","edge_id":"id","source":"source","target":"target","attribute_schema":{"w":{"type":"int64","role":"cost","nullable":True}},"edge_attributes":{"w":"w"}}
    g=load_graph(p,"csv",o);assert len(g.to_dict()["edges"])==1000
    assert any(n["id"]=="孤" for n in g.to_dict()["nodes"])
    save_graph(g,tmp_path/"g.json");assert load_graph(tmp_path/"g.json").hash==g.hash
    p.write_text("id,source,target,w\ne0,α,β,\ne1,α,β,no\n",encoding="utf-8")
    preview=preview_import(p,"csv",o);assert not preview["valid"] and "row 3" in preview["diagnostics"][0]["message"]
    p.write_text("id,source,target,w,w\ne0,α,β,1,1\n",encoding="utf-8")
    assert not preview_import(p,"csv",o)["valid"]
    p.write_text("id,source,target,w\ne0,α,unknown,0\n",encoding="utf-8")
    assert not preview_import(p,"csv",o)["valid"]
    del o["nodes"];o["discover_nodes"]=True
    assert len(load_graph(p,"csv",o).to_dict()["nodes"])==2

def test_generator_expectations_and_rng():
    before=random.getstate()
    for spec,count in [({"family":"er","n":10,"p":0},0),({"family":"er","n":10,"p":1},45),({"family":"ba","n":8,"m":2},12),({"family":"ws","n":10,"k":4,"p":.5},20)]:
        g=make_graph(dict(spec,seed=5));assert len(g.to_dict()["edges"])==count
        assert make_graph(dict(spec,seed=5)).hash==g.hash
    counts=[len(make_graph({"family":"er","n":20,"p":.3,"seed":i}).to_dict()["edges"]) for i in range(100)]
    assert abs(sum(counts)/len(counts)-57)<5
    assert random.getstate()==before

def test_layouts_and_exchange_integrity(tmp_path):
    g,m,o=catalog()["dag"];r=run_algorithm(g,MethodRequest(m,o))
    s=build_scene(g,r,layout="dag");pos={n["id"]:n["position"] for n in s["nodes"]}
    assert all(pos[e["source"]][0]<pos[e["target"]][0] for e in g.to_dict()["edges"])
    assert build_scene(g,r,layout="spring",seed=4)==build_scene(g,r,layout="spring",seed=4)
    h,_,_=catalog()["centrality"];p=build_scene(h,layout="bipartite")
    pos={n["id"]:n["position"] for n in p["nodes"]}
    assert all(pos[e["source"]][0]!=pos[e["target"]][0] for e in h.to_dict()["edges"])
    assert build_scene(h,pinned={"a":[10,20]})["nodes"][0]["position"]==[10,20]
    path=write_exchange(g,tmp_path/"ex",r,s);assert read_exchange(path)[0].hash==g.hash
    (path/"graph.json").write_text("{}",encoding="utf-8")
    with pytest.raises(GraphError):read_exchange(path)

def test_worker_queue_failure_and_cleanup(tmp_path):
    g,_,_=catalog()["shortest-paths"];jobs=Jobs(max_pending=1)
    try:
        i=jobs.submit(g,"@animation",{"result":run_algorithm(g,MethodRequest("traversal.bfs",{"source":"a"})).to_dict(),"directory":str(tmp_path/"frames"),"frames":300,"fps":30})
        # The first spawn is still initializing; queue and cancel the second.
        j=jobs.submit(g,"@animation",{"result":run_algorithm(g,MethodRequest("traversal.bfs",{"source":"a"})).to_dict(),"directory":str(tmp_path/"second"),"frames":300,"fps":30})
        assert jobs.active and jobs.active[0]==i
        with pytest.raises(GraphError,match="queue full"):jobs.submit(g,"unknown",{})
        assert jobs.cancel(j)["status"]=="cancelled"
        assert jobs.cancel(i)["status"]=="cancelled"
        k=jobs.submit(g,"unknown",{})
        deadline=time.perf_counter()+30
        while jobs.get(k)["status"] in ("running","queued"):
            assert time.perf_counter()<deadline;time.sleep(.02)
        assert jobs.get(k)["status"]=="failed"
        assert jobs.active is None
    finally:jobs.close()
