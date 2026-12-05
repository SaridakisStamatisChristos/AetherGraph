"""Check actual release wheel metadata and bundled notices, without network."""
from pathlib import Path
from email.parser import BytesParser
from zipfile import ZipFile
import sys
import tomllib

root=Path(__file__).resolve().parents[1]
project=tomllib.loads((root/"pyproject.toml").read_text(encoding="utf-8"))["project"]
wheels=list(Path(sys.argv[1]).glob("aethergraph-*.whl"))
assert len(wheels)==1,wheels
with ZipFile(wheels[0]) as z:
    names=z.namelist()
    metadata=[n for n in names if n.endswith(".dist-info/METADATA")]
    assert len(metadata)==1
    m=BytesParser().parsebytes(z.read(metadata[0]))
    assert m["Version"]==project["version"]=="1.0.0"
    assert m["License-Expression"]=="MIT"
    licenses=[n for n in names if n.endswith(".dist-info/licenses/LICENSE")]
    assert len(licenses)==1 and z.read(licenses[0])==(root/"LICENSE").read_bytes()
    notice="aethergraph/THIRD_PARTY_NOTICES.md"
    assert notice in names and z.read(notice)==(root/"THIRD_PARTY_NOTICES.md").read_bytes()
    assert any(n.startswith("aethergraph/web/vendor/") and "license" in n.lower() for n in names)
print("RELEASE_WHEEL_METADATA_PASS",wheels[0].name)
