# Scientific contracts

The canonical immutable graph is the authority for identities, edge direction, attributes, and revision hashes. Numeric fields are typed; a missing field is not a zero-weight edge. Exact unsafe JavaScript integers cross the wire as decimal strings with explicit type context. Unreachable distances are null, not zero. Result certificates must be bound to the exact input revision and method/options. A result's scientific status distinguishes verified exact/numerical output from heuristic or descriptive output.

The live method registry is exposed through `python -m aethergraph methods --json` and the API; it lists each method's supported domain, required options, complexity estimate, evidence class and example. Unsupported domains are rejected, not silently projected.

| Family | Domain and complexity considerations |
|---|---|
| BFS / DFS | Directed or undirected; O(V+E), explicit edge identity |
| Dijkstra | Nonnegative weights; heap-based O((V+E) log V) |
| Bellman–Ford | Signed weights; O(VE), negative-cycle reachability |
| Components / SCC / topology | Connectivity and reachability; O(V+E) provider kernels, directed DAG required for topological sorting |
| Flow / cut | Explicit capacity field and supported directed domain; verified conservation and cut equality |
| Spanning forest | Undirected weighted graph; O(E log E) Kruskal reference checks |
| Degree / clustering / centrality | Explicit domain; clustering work depends on wedges, exact betweenness is bounded |
| PageRank | Iterative sparse propagation, reported convergence and residual |
| Communities | Seeded heuristic partitions; no optimality claim |
| Generators / experiments | Seeded synthetic graph families, paired trial provenance, checkpoints |
| Temporal replay | Ordered event application and fresh recomputation; no unimplemented incremental algorithm claim |

See the complete [handoff](Master-Implementation-Handoff.md) for formal requirements and [ledger](implementation-ledger.md) for evidence status. The actual registry, not a speculative roadmap, determines available methods. G–L remain unregistered.

## Visual and data conventions

Graphs have abstract coordinates. Edge labels display the requested weight or flow/capacity. Selected paths/forest edges, cut edges, and community membership have separate meanings. Figures record graph hash and method status; comparisons use shared scale. Exported JSON/CSV/NPZ preserves underlying values, and animation manifests record frame/event counts and hashes. Presentation keyframes do not alter the scientific history.
