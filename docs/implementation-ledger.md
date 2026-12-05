# A–F requirement and evidence ledger

Base `f3835d1`; fully green predecessor `95d030e`. See [observed qualification baseline](qualification-baseline.md) for exact evidence and scope. The follow-up candidate includes additional fixes and its complete native matrix must be observed before final technical acceptance.

| ID | Production implementation and evidence surface | Remaining acceptance qualification |
|---|---|---|
| A1 | GraphSpec/strict JSON, graph schema, doctor; test_io_closure, test_final_contracts, test_acceptance_closure | Structural schema vs Python semantic validation explicitly distinct; native installed-wheel rerun |
| A2 | Stable four-kind identities, atomic edit transactions, explicit projection; test_core, test_adversarial, test_acceptance_closure (100 edits) | Native rerun |
| A3 | CSV/JSON/GraphML, raw and transform hashes, row diagnostics; test_io_closure, test_acceptance_closure (1,000 rows) | GraphML subset limitations explicit; native rerun |
| A4 | Immutable revisions, atomic manifest, terminal job, analysis/timeline archive; test_io_closure, test_archive, test_final_contracts, test_saved_analysis | Native rerun |
| A5 | SDK, method/domain registry, CLI, exact wire, evidence checks; test_contract_closure, test_evidence_closure | Native rerun |
| B1 | Stable BFS/DFS and independent trace/tree replay; test_closure_reference, test_final_contracts, exhaustive 4-node reachability | Native exhaustive rerun |
| B2 | Exact heap shortest paths and witness; test_core (100 Floyd graphs), test_adversarial | Native rerun |
| B3 | Signed shortest paths and affected-set witness; test_adversarial (100 signed graphs × all pairs) | Native rerun |
| B4 | SCC/topological/bridge results, independent reference; test_closure_reference (100 each directed and undirected) | Native rerun |
| B5 | Integral flow/cut and forest certificates; test_core (100 cut graphs), test_metric_oracles (100 subset families) | Native rerun |
| C1 | Descriptive metrics, typed metric tables, strength units, null reasons; test_metric_oracles, exhaustive five-node triangles | Native exhaustive rerun |
| C2 | Outward centrality, dense-solve PageRank reference, nonconvergence labeled approximate; test_metric_oracles, test_evidence_closure | Native rerun |
| C3 | Louvain/greedy, independent modularity and partition witness; test_metric_oracles | Native rerun |
| C4 | ER/BA/WS seed contracts, 100-seed expectation check, global RNG isolation; test_acceptance_closure | Native rerun |
| C5 | Paired sweeps, raw results, failure counts, checkpoint revalidation, compatible comparison; test_experiment_closure, test_final_contracts | Resume validation recomputes scientific data; native rerun |
| D1 | Ordered events, snapshot boundary, semantic diff; test_experiment_closure, test_acceptance_closure | Native rerun |
| D2 | Fresh recomputation and 100-edit replay; test_adversarial, test_acceptance_closure | No incremental speedup claim; native rerun |
| D3 | Spawn queues, progress, timeout, cancellation, child cleanup, terminal history; test_worker_closure, test_acceptance_closure | Sampled RSS not hard OS sandbox; native rerun |
| D4 | Circular/spring/DAG/bipartite scenes, pinned positions, metric area; test_visual_closure, test_acceptance_closure, test_trace_visual_evidence | Four core layouts, no arbitrary geographic claim; latest render review pending |
| D5 | SVG/PNG, typed CSV/JSON/NPZ, checked exchange and scene hashes; test_publication, test_integration, test_visual_closure | Native rerun and gallery review |
| E1 | Loopback API, CSRF, local assets, actual OpenAPI, browser installed wheel; test_api, test_browser | Expanded browser rerun |
| E2 | Cytoscape editing, exact edge IDs, revision switching, keyboard and focused view; test_browser | Expanded browser rerun |
| E3 | Result/certificate inspector, method plots, fixed coordinates, semantic comparison, observed convergence/replay charts | Expanded browser rerun |
| E4 | Recorded trace, frame selection, keyframes, persisted timeline, optional MP4; test_timeline_examples, test_artifact_closure, test_visual_closure | 60-frame successor video and browser rerun |
| E5 | 16 editable projects, reference expectations, figures, 36 native gallery cases; test_demo_expectations, test_timeline_examples | New 24-case visual inspection |
| F1 | Production unit, seeded, property, exhaustive and adversarial suites | Final native matrix exact SHA |
| F2 | Measured baseline, direct NetworkX comparison, raw samples, prior stress failure retained | New default PageRank workload and target evaluation |
| F3 | Native installers, exact wheelhouse, hashes, installed smoke, Python socket/browser offline guards | Native rerun; not OS-wide network isolation |
| F4 | README with actual exported SVGs, installed-wheel guides, contracts, SBOM, notices, actual license capture | MIT selected by owner; actual license inventory retained, platform artifact terms apply |
| F5 | Native qualification workflow, exact artifact references, prior green baseline | Final integrated successor passed; MIT selected, packaging metadata qualification required |

## Residual limitations

The Python JSON Schema expresses structural checks; cross-record edge uniqueness, endpoint existence and numeric attribute semantics are enforced by GraphSpec. GraphML support is explicitly a strict subset and rejects unrepresentable data, with JSON available for lossless interchange. Independent deletion/centrality/wedge checks are bounded; above the limits the SDK does not claim independent certification. PageRank nonconvergence is a visible approximate result. RSS watchdog samples memory, rather than an OS hard cap. Offline qualification blocks Python socket/DNS egress and Chromium external requests; it is not an OS-wide sandbox. Native interoperability and all G–L features remain outside this release.

The handoff reserves license selection to the owner. On December 5, 2026 the owner authorized MIT and a regular merge to main. Original synthetic examples are covered by the project MIT license. Third-party terms remain intact; no automatic tag or package publication.

## Integrated successor evidence — December 5, 2026

The successor code at `8eb5a905148b26ea931283b48391fd7f28664a6d` passed the full six-job native matrix and scoped workflow. All 59 tests passed on all four native environments; 36 render cases and verified MP4 were generated, benchmark reported zero failures and all five proposed large-graph timing targets were met, and the runtime audit reported no known vulnerabilities. See [final qualification](final-qualification.md) for precise artifact references and reviewed limitations. All native rerun entries in the table are satisfied by this evidence where the relevant tests are actually exercised. The owner subsequently selected MIT and authorized merging to main. Actual third-party license inventory is retained; redistribution of separate platform wheelhouses remains subject to their own terms. The evidence is not a blanket claim that untested individual requirements passed.
