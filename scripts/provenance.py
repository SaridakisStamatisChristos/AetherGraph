"""Machine-readable CycloneDX SBOM and actual installed license metadata."""
import argparse
import hashlib
import importlib.metadata as md
import json
from pathlib import Path
import sys
from datetime import datetime,timezone

def build(directory):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    components=[];notices=[]
    for dist in sorted(md.distributions(),key=lambda d:d.metadata["Name"].lower()):
        name=dist.metadata["Name"];version=dist.version
        expression=dist.metadata.get("License-Expression")
        classifiers=[x for x in dist.metadata.get_all("Classifier",[]) if x.startswith("License ::")]
        license_text=dist.metadata.get("License")
        component={"type":"library","name":name,"version":version,"purl":f"pkg:pypi/{name.lower().replace('_','-')}@{version}"}
        if expression:component["licenses"]=[{"expression":expression}]
        elif license_text and len(license_text)<100:component["licenses"]=[{"license":{"name":license_text}}]
        components.append(component)
        notices.append({"name":name,"version":version,"license_expression":expression,"license_metadata":license_text,"license_classifiers":classifiers,"source_urls":dist.metadata.get_all("Project-URL",[]),"license_files":[str(p) for p in (dist.files or []) if "license" in str(p).lower() or "copying" in str(p).lower()]})
    import aethergraph
    vendor=Path(aethergraph.__file__).parent/"web"/"vendor"/"cytoscape.min.js"
    components.append({"type":"library","name":"cytoscape.js","version":"3.31.2","purl":"pkg:npm/cytoscape@3.31.2","licenses":[{"license":{"id":"MIT"}}],"hashes":[{"alg":"SHA-256","content":hashlib.sha256(vendor.read_bytes()).hexdigest()}]})
    sbom={"bomFormat":"CycloneDX","specVersion":"1.5","version":1,"metadata":{"timestamp":datetime.now(timezone.utc).isoformat()},"components":components}
    (directory/"sbom.cdx.json").write_text(json.dumps(sbom,indent=2)+"\n",encoding="utf-8")
    (directory/"installed-license-metadata.json").write_text(json.dumps(notices,indent=2)+"\n",encoding="utf-8")
    return {"components":len(components)}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("directory");a=p.parse_args();print(json.dumps(build(a.directory)))
