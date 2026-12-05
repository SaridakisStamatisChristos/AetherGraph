# Third-party notices and provenance

The application uses pinned Python packages declared in `requirements-lock.txt`. The exact wheel hashes, installed dependency license metadata, captured license text files (with SHA-256 manifest) and CycloneDX SBOM are produced by `scripts/wheelhouse.py` and `scripts/provenance.py` for each native qualification environment. Those records, not an assumed license table, are the release evidence. Retain the original wheel license files when distributing the wheelhouse.

| Component | Source | License family (review actual artifact) |
|---|---|---|
| NetworkX | https://github.com/networkx/networkx | BSD-3-Clause |
| NumPy | https://github.com/numpy/numpy | BSD-3-Clause and bundled notices |
| SciPy | https://github.com/scipy/scipy | BSD-3-Clause and bundled notices |
| Matplotlib | https://github.com/matplotlib/matplotlib | Matplotlib/PSF-derived |
| FastAPI, Uvicorn, filelock | PyPI project sources | permissive; actual artifact metadata |
| defusedxml | https://github.com/tiran/defusedxml | PSF-derived; actual artifact metadata |
| psutil | https://github.com/giampaolo/psutil | BSD-3-Clause |
| Cytoscape.js 3.31.2 | https://github.com/cytoscape/cytoscape.js/tree/v3.31.2 | MIT, bundled verbatim notice |

Cytoscape distribution and notice are vendored at `src/aethergraph/web/vendor/`; original Git blob IDs are `9a4615d1524d3f1e2f8aedb6f4a530d872214498` and `d40ea99a0e9f2e06a639083bc240c61c4f14d40d` respectively. The SBOM computes the actual vendored byte hash.

All initial examples are synthetic; no external datasets, Gephi/igraph code, ADES code, cloud dependency, or mandatory FFmpeg binary is bundled. FFmpeg is an optional separately installed tool subject to the license of that distribution.

**Project license:** MIT, selected by the repository owner on December 5, 2026. See LICENSE at the repository root and in the wheel's distribution metadata directory. Original project code, documentation and synthetic examples are covered by that license; separately licensed third-party components retain their original terms. No third-party wheel or FFmpeg binary is relicensed. When redistributing a wheelhouse, retain all of its original license and notice files and assess the obligations of the exact platform artifacts.

Observed runtime metadata from the native green predecessor includes MIT (annotated-doc, annotated-types, anyio, FastAPI, filelock, h11, fonttools, Pydantic, pyparsing, six, typing-inspection), BSD-3-Clause or BSD-family (click, contourpy, cycler, idna, kiwisolver, NetworkX, NumPy, psutil, SciPy, Starlette, Uvicorn), Apache-2.0 (OpenTelemetry API), dual Apache/BSD (packaging, python-dateutil), MIT OR Apache-2.0 (sniffio), PSF-family (defusedxml, Matplotlib, typing-extensions), and MIT-CMU (Pillow). The native artifacts contain distribution metadata and embedded license notices; platform wheel bundled components can have additional terms. The final captured license-file manifest is the evidence for review, not this summary. Project license selection is recorded above.
