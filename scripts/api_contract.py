"""Generate the actual FastAPI OpenAPI contract; compare it in qualification."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from aethergraph.server import create_app
def contract():
    with TemporaryDirectory() as root:return create_app(root).openapi()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out");p.add_argument("--check");p.add_argument("--emit",action="store_true");a=p.parse_args()
    actual=contract()
    if a.out:Path(a.out).write_text(json.dumps(actual,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    if a.check:assert actual==json.loads(Path(a.check).read_text(encoding="utf-8")),"OpenAPI contract drift"
    if a.emit:
        import base64
        print("OPENAPI_JSON "+base64.b64encode(json.dumps(actual,sort_keys=True).encode()).decode(),flush=True)
