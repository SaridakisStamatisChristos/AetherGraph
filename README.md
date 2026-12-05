# AetherGraph

**Local-first scientific graph and network analysis workstation.** Version 1.0.0 — initial A–F workstation release, licensed under [MIT](LICENSE). The complete [master handoff](docs/Master-Implementation-Handoff.md) retains the subsequent G–L development program.

![Actual computed shortest-path publication](docs/gallery/shortest-paths.svg)

AetherGraph uses an immutable canonical graph model, exact integer-aware JSON, independently checked scientific results, and one shared SDK for the headless CLI and offline Cytoscape browser workstation. No GPU, external account, model API, Node or Blender is required. Video is optional and uses locally available FFmpeg/ffprobe.

## Scientific outputs

| Flow and cut | Community partition |
|---|---|
| ![Computed flow and cut](docs/gallery/flow.svg) | ![Computed communities](docs/gallery/communities.svg) |

![Computed parallel-edge example](docs/gallery/parallel.svg)

These are actual SVG exports from the pinned-dependency CI run [47517024396](https://github.com/SaridakisStamatisChristos/AetherGraph/actions/runs/47517024396), not mockups. Layout coordinates are abstract, not physical measurements. Scientific values and provenance remain in the result files; display approximations do not replace exact values.

## Install and start

See [INSTALL.md](INSTALL.md) for wheelhouse preparation, offline installation, and native launchers. Python 3.11 or 3.12 is required.

Ubuntu:
```bash
bash install.sh
bash aethergraph.sh doctor --json
bash aethergraph.sh serve --workspace my-workspace
```

Windows:
```powershell
./install.ps1
./aethergraph.ps1 doctor --json
./aethergraph.ps1 serve --workspace my-workspace
```

Open the loopback address printed by the server (default http://127.0.0.1:8774). The browser can inspect and edit graphs, run compatible methods, compare revisions, and export scientific figures without external assets.

## CLI walkthrough

Run these commands using the installed virtual environment's Python interpreter. For Ubuntu activate it with `source .venv/bin/activate`; for PowerShell use `./.venv/Scripts/Activate.ps1` or call `./.venv/Scripts/python.exe` directly. Use a fresh project/output location.

```bash
python -m aethergraph doctor --json
python -m aethergraph methods --json
python -m aethergraph new demo --template shortest-paths
```

Create `opts.json` containing:
```json
{"source":"a","target":"c","field":"w"}
```

```bash
python -m aethergraph run demo shortest.dijkstra --options opts.json --out result.json
python -m aethergraph verify demo result.json
python -m aethergraph render demo --run result.json --format svg --out figure.svg
python -m aethergraph render demo --run result.json --format png --out figure.png
python -m aethergraph archive demo --out backup.agz
python -m aethergraph restore backup.agz restored
python -m aethergraph validate restored
python -m aethergraph examples examples
```

The example shortest distance is 2. Existing output paths are not silently replaced. The restore command checks archive and graph hashes.

## Python SDK

```python
from aethergraph.examples import catalog
from aethergraph.sdk import MethodRequest, run_algorithm, verify_result

graph, method, options = catalog()["shortest-paths"]
result = run_algorithm(graph, MethodRequest(method, options))
assert result.to_dict()["data"]["distance"] == 2
assert verify_result(graph, result)["verified"]
```

The catalog includes 16 editable examples; `examples` materializes their graphs, queries, reference expectations and results in project directories.

## Scientific contracts

See [method and domain contracts](docs/contracts.md), [API contract](docs/openapi.json), [implementation ledger](docs/implementation-ledger.md), [repair ledger](docs/repair-ledger.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

The numeric contracts distinguish zero, absent attributes and unreachable results. Parallel edges retain identity; algorithms that require a simpler domain reject incompatible graphs or require an explicit projection. Resource limits are bounded, not performance promises. The RSS watchdog samples process memory; it is not an OS-enforced sandbox. Local Python socket guards and browser request interception provide qualification evidence, not a guarantee of OS-wide egress isolation.

## Troubleshooting and recovery

- Use `doctor --json` to inspect installed versions, limits and optional video tools.
- An incompatible method/domain is not automatically converted to a different graph. Use the registry and explicit graph transformations.
- If FFmpeg is unavailable, PNG and SVG still work. Frame archives remain available.
- Use the archive/restore commands for portable, verified backups. Keep original projects until restored hashes match.
- Use a new output directory if a target already exists; preserve recorded revisions.
- If the local port is occupied, pass a different `--port` to `serve`.

## Qualification and distribution

Saved experiment/replay analyses, terminal job history and timeline keyframes travel with project archives. The release matrix tests the installed wheel and native offline installers on Windows/Ubuntu and Python 3.11/3.12. Scientific oracle, browser, raw benchmark, gallery/video and provenance results are retained in Actions artifacts. A passing scoped test alone is not release qualification. The owner selected the MIT license for the original AetherGraph code, documentation and synthetic examples. Third-party components retain their own licenses and notices. See the [final qualification](docs/final-qualification.md) and [release notes](CHANGELOG.md). The four-platform matrix qualified the application core before this version/packaging-only update; the release metadata and installed wheel are checked separately.
