"""Headless CLI, identical SDK execution path."""
import argparse
import json
import sys
import shutil
from pathlib import Path
from .model import strict_json,canonical
from .io import Project,load_graph,write_json,read_bytes
from .sdk import MethodRequest,GraphResult,list_methods,run_algorithm,verify_result
from .errors import GraphError
from .examples import catalog
from .experiments import replay,run_experiment
from .render import build_scene,render_scene,animate,video
from .exchange import write_exchange

def read(path):return strict_json(read_bytes(path))
def emit(x):print(canonical(x))
def main(argv=None):
    p=argparse.ArgumentParser(prog="aethergraph");sub=p.add_subparsers(dest="command",required=True)
    for name in ("doctor","methods"):
        q=sub.add_parser(name);q.add_argument("--json",action="store_true")
    q=sub.add_parser("examples");q.add_argument("directory")
    q=sub.add_parser("new");q.add_argument("project");q.add_argument("--template",default="shortest-paths")
    q=sub.add_parser("import");q.add_argument("project");q.add_argument("file");q.add_argument("--format",default="json");q.add_argument("--mapping");q.add_argument("--nodes");q.add_argument("--kind")
    q=sub.add_parser("validate");q.add_argument("project")
    q=sub.add_parser("archive");q.add_argument("project");q.add_argument("--out",required=True)
    q=sub.add_parser("restore");q.add_argument("archive");q.add_argument("destination")
    q=sub.add_parser("migrate-copy");q.add_argument("project");q.add_argument("destination")
    q=sub.add_parser("run");q.add_argument("project");q.add_argument("method");q.add_argument("--options");q.add_argument("--out")
    q=sub.add_parser("verify");q.add_argument("project");q.add_argument("result")
    q=sub.add_parser("experiment");q.add_argument("project");q.add_argument("--spec",required=True);q.add_argument("--out");q.add_argument("--checkpoint");q.add_argument("--resume")
    q=sub.add_parser("replay");q.add_argument("project");q.add_argument("--events",required=True);q.add_argument("--queries",required=True)
    for name in ("render","animate"):
        q=sub.add_parser(name);q.add_argument("project");q.add_argument("--run");q.add_argument("--theme",default="paper");q.add_argument("--layout",default="circular")
        if name=="render":q.add_argument("--format",default="svg");q.add_argument("--out",required=True)
        else:q.add_argument("--fps",type=int,default=30);q.add_argument("--count",type=int,default=60);q.add_argument("--frames",required=True);q.add_argument("--keyframes")
    q=sub.add_parser("metrics-export");q.add_argument("project");q.add_argument("--run",required=True);q.add_argument("--out",required=True)
    q=sub.add_parser("plot");q.add_argument("project");q.add_argument("--run",required=True);q.add_argument("--metric",required=True);q.add_argument("--out",required=True);q.add_argument("--theme",default="paper")
    q=sub.add_parser("video");q.add_argument("project");q.add_argument("--frames",required=True);q.add_argument("--out",required=True)
    q=sub.add_parser("exchange");q.add_argument("action",choices=["export"]);q.add_argument("project");q.add_argument("--out",required=True);q.add_argument("--run");q.add_argument("--layout",default="circular");q.add_argument("--theme",default="paper")
    q=sub.add_parser("serve");q.add_argument("--port",type=int,default=8774);q.add_argument("--workspace",default="aethergraph-workspace")
    a=p.parse_args(argv)
    try:
        if a.command=="doctor":
            import networkx,platform,importlib.metadata
            from .model import MAX_N,MAX_E
            names=("networkx","numpy","scipy","matplotlib","defusedxml","fastapi","uvicorn","filelock","psutil")
            emit(dict(python=sys.version.split()[0],platform=platform.platform(),networkx=networkx.__version__,dependencies={n:importlib.metadata.version(n) for n in names},ffmpeg=bool(shutil.which("ffmpeg") and shutil.which("ffprobe")),graph_limits={"nodes":MAX_N,"edges":MAX_E},worker={"start_method":"spawn","memory_bytes":512*1024*1024},methods=list_methods()));return 0
        if a.command=="methods":emit(list_methods());return 0
        if a.command=="examples":
            from .examples import export_examples
            emit(export_examples(a.directory));return 0
        if a.command=="new":
            g,_,_=catalog()[a.template];Project.create(a.project,g);emit({"hash":g.hash});return 0
        if a.command=="import":
            o=read(a.mapping) if a.mapping else {}
            if a.mapping and "nodes" in o and not Path(o["nodes"]).is_absolute():o["nodes"]=str(Path(a.mapping).resolve().parent/o["nodes"])
            if a.format=="json":o["record_import"]=True
            if a.nodes:o["nodes"]=a.nodes
            if a.kind:o["kind"]=a.kind
            g=load_graph(a.file,a.format,o);Project.create(a.project,g);emit({"hash":g.hash});return 0
        if a.command=="serve":
            import uvicorn
            from .server import create_app
            uvicorn.run(create_app(a.workspace,a.port),host="127.0.0.1",port=a.port);return 0
        if a.command=="restore":
            from .archive import restore_archive
            emit(restore_archive(a.archive,a.destination));return 0
        project=Project(a.project);g=project.graph()
        if a.command=="validate":
            from .archive import validate_project
            emit(validate_project(project))
        elif a.command=="archive":
            from .archive import write_archive
            emit({"path":str(write_archive(project,a.out))})
        elif a.command=="migrate-copy":
            from .archive import migrate_copy
            emit(migrate_copy(project,a.destination))
        elif a.command=="run":
            r=run_algorithm(g,MethodRequest(a.method,read(a.options) if a.options else {}))
            if a.out:write_json(a.out,r.to_wire(),False)
            project.record(r);emit(r.to_wire())
        elif a.command=="verify":
            r=GraphResult.from_dict(read(a.result));g=project.graph(r.to_dict()["input_hash"]);check=verify_result(g,r);emit(check);return 0 if check["verified"] else 5
        elif a.command=="experiment":
            from .wire import encode_result
            spec=read(a.spec);result=run_experiment(g,spec,checkpoint=(lambda r:write_json(a.checkpoint,r)) if a.checkpoint else None,resume=read(a.resume) if a.resume else None)
            project.record_analysis("experiment",g.hash,spec,result)
            result=encode_result(result)
            if a.out:write_json(a.out,result,False)
            emit(result)
            if result["status"] in ("cancelled","budget_exhausted"):return 4
        elif a.command=="replay":
            from .wire import encode_result
            spec={"events":read(a.events),"queries":read(a.queries)};rows=replay(g,spec["events"],spec["queries"])
            project.record_analysis("replay",g.hash,spec,rows)
            emit([encode_result(row) for row in rows])
        elif a.command in ("render","animate"):
            r=GraphResult.from_dict(read(a.run)) if a.run else None
            if r:g=project.graph(r.to_dict()["input_hash"])
            if a.command=="render":
                if Path(a.out).exists():raise FileExistsError(a.out)
                render_scene(build_scene(g,r,a.layout,theme=a.theme),a.out,a.format)
            else:
                if r is None:raise GraphError("animation requires recorded result")
                emit(animate(g,r,a.frames,a.count,a.fps,keyframes=read(a.keyframes) if a.keyframes else None,layout=a.layout,theme=a.theme))
        elif a.command in ("metrics-export","plot"):
            from .publication import export_metrics,plot_metrics
            r=GraphResult.from_dict(read(a.run));project.graph(r.to_dict()["input_hash"])
            if a.command=="metrics-export":emit(export_metrics(r,a.out))
            else:
                if Path(a.out).exists():raise FileExistsError(a.out)
                plot_metrics(r,a.metric,a.out,a.theme)
        elif a.command=="video":emit(video(a.frames,a.out))
        elif a.command=="exchange":
            r=GraphResult.from_dict(read(a.run)) if a.run else None
            if r:g=project.graph(r.to_dict()["input_hash"])
            write_exchange(g,a.out,r,build_scene(g,r,a.layout,theme=a.theme))
        return 0
    except KeyboardInterrupt:
        print("cancelled",file=sys.stderr);return 4
    except (GraphError,KeyError,FileNotFoundError,FileExistsError,TypeError) as e:
        print(str(e),file=sys.stderr);return 2
    except Exception as e:
        print(str(e),file=sys.stderr);return 3
