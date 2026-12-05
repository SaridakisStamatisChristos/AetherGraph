"""Prepare/verify a platform-specific wheelhouse. No network during verify."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import sysconfig

ROOT=Path(__file__).resolve().parents[1]
def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda:file.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def identity():
    return {"python":f"{sys.version_info.major}.{sys.version_info.minor}","platform":sysconfig.get_platform(),"machine":platform.machine()}
def verify(directory):
    directory=Path(directory)
    manifest=json.loads((directory/"wheelhouse.json").read_text(encoding="utf-8"))
    if manifest["target"]!=identity():raise RuntimeError("wheelhouse target mismatch")
    actual={p.name:sha(p) for p in directory.glob("*.whl") if p.is_file() and not p.is_symlink()}
    if not actual or manifest["wheels"]!=actual:raise RuntimeError("wheelhouse hash mismatch or extra/missing wheel")
    if len(list(directory.glob("aethergraph-*.whl")))!=1:raise RuntimeError("expected exactly one application wheel")
    return manifest
def prepare(directory,test=False):
    directory=Path(directory).resolve();directory.mkdir(parents=True,exist_ok=False)
    req="requirements-test-lock.txt" if test else "requirements-lock.txt"
    def pip(*args):
        subprocess.run([sys.executable,"-m","pip",*args],check=True,cwd=ROOT)
    pip("install","-r","requirements-build.txt")
    pip("download","--only-binary=:all:","-r",req,"--dest",str(directory))
    pip("wheel","--no-deps","--no-build-isolation","--wheel-dir",str(directory),".")
    manifest={"target":identity(),"test":test,"wheels":{p.name:sha(p) for p in sorted(directory.glob("*.whl"))}}
    (directory/"wheelhouse.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    verify(directory)
    return manifest
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("action",choices=["prepare","verify"]);p.add_argument("directory");p.add_argument("--test",action="store_true");a=p.parse_args()
    print(json.dumps(prepare(a.directory,a.test) if a.action=="prepare" else verify(a.directory),indent=2))
