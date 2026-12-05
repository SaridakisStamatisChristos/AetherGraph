"""Measured wall/CPU/RSS baselines. No performance claim without observed report."""
import argparse
import hashlib
import importlib.metadata as md
import json
import math
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import networkx as nx
import psutil
from aethergraph import GraphSpec,MethodRequest,run_algorithm,verify_result
from aethergraph.providers import network
from aethergraph.model import numeric
from aethergraph.io import load_graph,write_json
from aethergraph.render import build_scene,render_scene

def graph(family,n,seed):
    if family=="path":g=nx.path_graph(n,create_using=nx.DiGraph)
    elif family=="er":g=nx.gnp_random_graph(n,min(1,5/max(1,n-1)),seed=seed,directed=True)
    elif family=="ba":g=nx.barabasi_albert_graph(n,2,seed=seed).to_directed()
    elif family=="dense-small":g=nx.gnp_random_graph(n,.65,seed=seed,directed=True)
    elif family=="target-sparse":
        g=nx.DiGraph();g.add_nodes_from(range(n));g.add_edges_from((u,(u+j)%n) for u in range(n) for j in (1,2,3,7,13))
    else:raise ValueError(family)
    return GraphSpec({"schema":"aether.graph/v1","id":family,"kind":"directed_simple","attribute_schema":{"w":{"type":"int64","role":"cost"}},
        "nodes":[{"id":str(u)} for u in g],"edges":[{"id":str(i),"source":str(u),"target":str(v),"attributes":{"w":1}} for i,(u,v) in enumerate(sorted(g.edges()))]})

def measure(fn,warmups,repeats,validate=lambda x:None):
    import gc
    process=psutil.Process();samples=[];failures=[];warm_failures=[]
    for i in range(warmups):
        try:validate(fn())
        except Exception as e:warm_failures.append({"index":i,"reason":str(e)})
    for i in range(repeats):
        gc.collect();baseline=process.memory_info().rss;peak=[baseline];stop=threading.Event()
        def monitor():
            while not stop.wait(.005):
                peak[0]=max(peak[0],process.memory_info().rss)
        worker=threading.Thread(target=monitor);worker.start();wall=time.perf_counter();cpu=time.process_time()
        try:
            result=fn();elapsed=time.perf_counter()-wall;cpu_elapsed=time.process_time()-cpu
            peak[0]=max(peak[0],process.memory_info().rss)
            validate(result)
            samples.append({"wall_seconds":elapsed,"cpu_seconds":cpu_elapsed,"peak_rss_bytes":peak[0],"incremental_rss_bytes":max(0,peak[0]-baseline)})
        except Exception as e:failures.append({"index":i,"reason":str(e)})
        finally:stop.set();worker.join()
    t=sorted(x["wall_seconds"] for x in samples)
    return {"warmups":warmups,"repeats":repeats,"samples":samples,"failures":failures,"warmup_failures":warm_failures,
            "median_seconds":statistics.median(t) if t else None,"p95_seconds":t[math.ceil(.95*len(t))-1] if t else None,
            "peak_rss_bytes":max((x["peak_rss_bytes"] for x in samples),default=None)}

def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True);p.add_argument("--warmups",type=int,default=5);p.add_argument("--repeats",type=int,default=10);p.add_argument("--target",action="store_true");a=p.parse_args()
    if not 0<=a.warmups<=10 or not 1<=a.repeats<=30:raise ValueError("benchmark count bounds")
    workloads=[("path",100),("er",100),("ba",100),("dense-small",40)]
    if a.target:workloads.append(("target-sparse",10000))
    report={"schema":"aether.graph.benchmark/v1","hardware":{"platform":platform.platform(),"machine":platform.machine(),"processor":platform.processor(),"logical_cpus":os.cpu_count(),"memory_bytes":psutil.virtual_memory().total,"cpu_affinity":getattr(psutil.Process(),"cpu_affinity",lambda:[])()},
            "python":sys.version,"versions":{n:md.version(n) for n in ("aethergraph","networkx","numpy","scipy","matplotlib","psutil")},
            "blas_environment":{k:os.getenv(k) for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS")},
            "rss_method":"process RSS sampled every 5 ms; not a hard peak guarantee","p95_method":"nearest rank on successful repeats; failures retained","workloads":[]}
    def timed(fn,validate=lambda x:None):return measure(fn,a.warmups,a.repeats,validate)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for family,n in workloads:
            g=graph(family,n,193);d=g.to_dict();provider=network(g,numeric(g,"w","cost"));source="0"
            expected=dict(nx.single_source_dijkstra_path_length(provider,source,weight="value"))
            labels={v:expected.get(v) for v in provider}
            request=MethodRequest("shortest.dijkstra",{"source":source,"field":"w","trace_limit":0})
            bfs=MethodRequest("traversal.bfs",{"source":source,"trace_limit":0})
            def verify_path(r):
                if r.to_dict()["data"]["labels"]!=labels or not verify_result(g,r)["verified"]:raise RuntimeError("path oracle mismatch")
            verify_path(run_algorithm(g,request));verify_path(run_algorithm(g,bfs))
            row={"family":family,"n":n,"m":len(d["edges"]),"seed":193,"hash":g.hash,"kind":g.kind,"weight_type":"int64","source":source,"measurements":{}}
            m=row["measurements"]
            def assert_direct(x):
                if x!=expected:raise RuntimeError("direct NetworkX mismatch")
            write_json(tmp/"graph.json",d)
            m["normalize"]=timed(lambda:GraphSpec(d),lambda x:None if x.hash==g.hash else (_ for _ in ()).throw(RuntimeError("hash mismatch")))
            m["import"]=timed(lambda:load_graph(tmp/"graph.json","json",{}),lambda x:None if x.hash==g.hash else (_ for _ in ()).throw(RuntimeError("hash mismatch")))
            m["adapter"]=timed(lambda:network(g,numeric(g,"w","cost")))
            m["networkx_dijkstra_kernel"]=timed(lambda:nx.single_source_dijkstra_path_length(provider,source,weight="value"),assert_direct)
            m["networkx_dijkstra_with_adapter"]=timed(lambda:nx.single_source_dijkstra_path_length(network(g,numeric(g,"w","cost")),source,weight="value"),assert_direct)
            m["sdk_dijkstra_with_certificate"]=timed(lambda:run_algorithm(g,request),verify_path)
            m["sdk_bfs_with_certificate"]=timed(lambda:run_algorithm(g,bfs),verify_path)
            m["components"]=timed(lambda:run_algorithm(g,MethodRequest("structure.components")))
            rank_request=MethodRequest("metrics.pagerank")
            def rank_validate(r):
                if not r.to_dict()["data"]["converged"] or not verify_result(g,r)["verified"]:raise RuntimeError("PageRank did not converge or residual rejected")
            rank_validate(run_algorithm(g,rank_request))
            row["pagerank_options"]={"max_iter":1000,"alpha":.85,"tolerance":1e-10,"note":"application default; previous 100-iteration stress failure retained in earlier report"}
            m["pagerank"]=timed(lambda:run_algorithm(g,rank_request),rank_validate)
            if n<=500:
                m["spring_layout"]=timed(lambda:build_scene(g,layout="spring",seed=193))
                s=build_scene(g)
                m["png_render"]=timed(lambda:render_scene(s,tmp/"figure.png"))
                m["end_to_end"]=timed(lambda:render_scene(build_scene(g,run_algorithm(g,request)),tmp/"full.png"))
            if family=="target-sparse":
                targets={"import":3,"sdk_dijkstra_with_certificate":1,"sdk_bfs_with_certificate":1,"components":2,"pagerank":5}
                row["proposed_target_evaluation"]={k:{"seconds":v,"met":bool(m[k]["median_seconds"] is not None and m[k]["median_seconds"]<=v and not m[k]["failures"] and not m[k]["warmup_failures"])} for k,v in targets.items()}
            report["workloads"].append(row)
        report["cold_cli_startup"]=timed(lambda:subprocess.run([sys.executable,"-m","aethergraph","doctor"],capture_output=True,check=True))
    output=Path(a.out);output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({"workloads":len(report["workloads"]),"warmups":a.warmups,"repeats":a.repeats,"failures":sum(len(m["failures"])+len(m["warmup_failures"]) for row in report["workloads"] for m in row["measurements"].values())}))
if __name__=="__main__":main()
