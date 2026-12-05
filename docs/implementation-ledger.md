# A–F implementation and qualification ledger

Base: f3835d1. Existing scientific checkpoint: cb2e2269. All 60 A–L packages remain in Master-Implementation-Handoff.md. No G–L capability registered.

| Package | Implementation and verification surfaces | State before final qualification |
|---|---|---|
| A1 | model.py, graph schema, doctor, numeric boundary tests | PARTIAL |
| A2 | model.py, graph hashes, projection, edit/property tests | PARTIAL |
| A3 | io.py, JSON/CSV/GraphML tests, raw hashes | PARTIAL |
| A4 | Project, archive.py, fault/backup tests | PARTIAL |
| A5 | SDK and CLI, provider adapter, exact wire | PARTIAL |
| B1 | paths.py, DFS reference, exhaustive BFS oracle | PARTIAL |
| B2 | Dijkstra, Floyd oracle, witness check | PARTIAL |
| B3 | signed path, synchronous and Floyd oracles | PARTIAL |
| B4 | structure.py, independent component/deletion checks | PARTIAL |
| B5 | flow/forest, cut/subset/certificate checks | PARTIAL |
| C1 | metrics.py, wedge and degree oracle | PARTIAL |
| C2 | centrality/PageRank, shortest-count and dense solve | PARTIAL |
| C3 | community, partition and modularity checks | PARTIAL |
| C4 | seeded graph generators and ensembles | PARTIAL |
| C5 | experiments, paired trials, checkpoint and resume | PARTIAL |
| D1 | replay, boundary snapshot retrieval, transaction checks | PARTIAL |
| D2 | fresh reference recomputation, replay tests | PARTIAL |
| D3 | jobs, spawn/timeout/RSS/progress, API job history | PARTIAL |
| D4 | render scenes, deterministic layouts and styles | PARTIAL |
| D5 | static exports, metric tables/NPZ, exchange | PARTIAL |
| E1 | API, loopback boundary, browser assets and tests | PARTIAL |
| E2 | Cytoscape, editor and linked tables | PARTIAL |
| E3 | result inspector, graphs/charts/comparison | PARTIAL |
| E4 | timeline tracks, actual trace and frame/video export | PARTIAL |
| E5 | 16 materializable examples, gallery generator | PARTIAL |
| F1 | independent random/exhaustive/property/regression tests | PARTIAL |
| F2 | benchmark runner, actual raw samples required | UNVERIFIED |
| F3 | lock, wheelhouse, installers, launchers | UNVERIFIED |
| F4 | notices, documentation, SBOM, owner license selection pending | PARTIAL |
| F5 | complete native evidence required | UNVERIFIED |

Scoped CI green is not full release qualification. Explicitly open: owner project license, independent visual inspection, actual Windows and Ubuntu 3.11/3.12 wheelhouse/browser qualification, benchmark target evaluation, license/vulnerability review. RSS watchdog samples rather than enforcing a hard OS sandbox. No automatic release/tag/merge. 
