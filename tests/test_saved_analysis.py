from aethergraph.examples import catalog
from aethergraph.io import Project
from aethergraph.archive import write_archive,restore_archive
from aethergraph.sdk import MethodRequest,run_algorithm
from aethergraph.experiments import run_experiment,replay

def test_persistent_analysis_and_timeline(tmp_path):
    g,m,o=catalog()["shortest-paths"];p=Project.create(tmp_path/"p",g)
    rid=p.record(run_algorithm(g,MethodRequest(m,o)))
    spec={"method":m,"options":o}
    r=run_experiment(g,spec);aid=p.record_analysis("experiment",g.hash,spec,r)
    p.record_operation({"id":"b"*32,"status":"completed","graph_hash":g.hash,"method":"@experiment","analysis_id":aid})
    key={"frames":60,"fps":30,"scene":{"layout":"circular"},"keyframes":[{"frame":0,"annotation":"start"}]}
    p.save_timeline(rid,key)
    z=write_archive(p,tmp_path/"p.zip");restore_archive(z,tmp_path/"restored")
    q=Project(tmp_path/"restored")
    assert q.analysis(aid)["result"]==r
    assert q.manifest()["timelines"][rid]==key
    assert q.manifest()["operations"]==["b"*32]
