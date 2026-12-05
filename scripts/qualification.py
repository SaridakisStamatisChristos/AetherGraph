"""Installed-wheel smoke from a clean working directory; raw evidence output."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import socket
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument("out");a=p.parse_args()
    out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True)
    import aethergraph
    from aethergraph.examples import catalog
    from aethergraph.sdk import MethodRequest,run_algorithm,verify_result
    package=Path(aethergraph.__file__).resolve().parent
    assert package.is_relative_to(Path(sys.prefix).resolve()),str(package)
    assert not package.is_relative_to(ROOT/"src")
    assert len(catalog())>=16
    for name in ("web/vendor/cytoscape.min.js","THIRD_PARTY_NOTICES.md"):
        assert (package/name).is_file(),name
    assert list((package/"schemas").glob("*.json"))
    assert list((package/"examples").glob("*.json"))
    assert os.environ.get("AETHERGRAPH_OFFLINE_GUARD")=="1"
    with socket.socket() as s:
        try:s.connect(("192.0.2.1",443))
        except PermissionError:pass
        else:raise AssertionError("offline guard failed")
    evidence={"platform":platform.platform(),"python":sys.version,"package":str(package),"offline_guard":"Python loopback-only socket/DNS guard, not OS sandbox","steps":[]}
    with tempfile.TemporaryDirectory(prefix="aethergraph-installed-") as directory:
        cwd=Path(directory)
        def run(*args,env=None,launcher=False):
            if launcher:
                cmd=["pwsh","-NoProfile","-File",str(ROOT/"aethergraph.ps1"),*args] if os.name=="nt" else ["bash",str(ROOT/"aethergraph.sh"),*args]
            else:cmd=[sys.executable,"-m","aethergraph",*args]
            t=time.perf_counter();r=subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,text=True,encoding="utf-8",timeout=120)
            evidence["steps"].append({"args":args,"seconds":time.perf_counter()-t,"returncode":r.returncode,"stdout":r.stdout,"stderr":r.stderr})
            if r.returncode:raise RuntimeError(str(args)+": "+r.stderr)
            return json.loads(r.stdout) if r.stdout.strip() else None
        try:
            run("doctor","--json",launcher=True)
            run("methods","--json")
            env=dict(os.environ,PATH=str(cwd))
            assert not run("doctor","--json",env=env)["ffmpeg"]
            run("new","demo","--template","shortest-paths")
            opts=cwd/"opts.json";opts.write_text(json.dumps({"source":"a","target":"c","field":"w"}),encoding="utf-8")
            r=run("run","demo","shortest.dijkstra","--options","opts.json","--out","result.json")
            assert r["data"]["distance"]==2
            assert run("verify","demo","result.json")["verified"]
            run("render","demo","--run","result.json","--format","svg","--out","figure.svg",env=env)
            run("render","demo","--run","result.json","--format","png","--out","figure.png",env=env)
            assert (cwd/"figure.png").read_bytes().startswith(b"\x89PNG")
            run("archive","demo","--out","backup.agz");run("restore","backup.agz","restored")
            from aethergraph.io import Project
            assert Project(cwd/"demo").graph().hash==Project(cwd/"restored").graph().hash
            run("validate","restored")
            run("examples","examples")
            for name,(g,m,o) in catalog().items():
                result=run_algorithm(g,MethodRequest(m,o))
                assert result.to_dict()["input_hash"]==g.hash
            evidence["sdk_examples"]=len(catalog())
            evidence["figures"]={n:hashlib.sha256((cwd/n).read_bytes()).hexdigest() for n in ("figure.svg","figure.png")}
            evidence["status"]="PASS"
        finally:
            (out/"installed-smoke.json").write_text(json.dumps(evidence,indent=2),encoding="utf-8")
    print("INSTALLED_WHEEL_SMOKE_PASS",platform.platform(),sys.version.split()[0])
if __name__=="__main__":main()
