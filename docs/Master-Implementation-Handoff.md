# AetherGraph — Master Implementation Handoff

**Wave III / 03 of 10 · Specification 1.0 · 3 December 2026**  
Target repository: https://github.com/SaridakisStamatisChristos/AetherGraph  
Status: engineering specification, not implemented product. Exactly 60 subcampaigns, A1–L5; A–F initial release and G–L advanced expansion. No repository mutation authorized or performed. Executed reference calculations are identified in Section 10. All future implementation, qualification and performance claims remain open.

## 1. Product charter

AetherGraph is a local-first scientific network laboratory that combines an editable, versioned graph model, dependable graph algorithms, interactive topology-aware visualization, reproducible computational experiments and publication-ready exports. It is not simply a force-directed drawing tool. It makes a graph's semantics, algorithm applicability, results, uncertainties, provenance and changes observable and testable. It is also a headless Python library that other Aether engines may call without starting a browser or requiring a network service.

Target users include mathematicians, computer scientists, operations researchers, educators, social-network analysts, scientific software developers and researchers studying infrastructure, biological interactions, citations or temporal networks. The product should support a student explaining why a shortest path changes, a researcher testing the effect of removing edges, and an engineer comparing two algorithms against a trace of weighted updates. It should make the difference between mathematical adjacency, an inferred relationship, a geographic route and a visual connection unambiguous. Labels such as centrality, community and influence are model-specific quantities, not automatically causal conclusions.

### 1.1 Release tiers

A–F form a real initial workstation: native installation and offline use; import/export graph JSON, CSV edge/node tables and a bounded GraphML subset; editable directed/undirected simple and multigraph models with explicit algorithm compatibility; deterministic BFS/DFS, paths, components, DAG order, MST, max flow, degree and selected centralities, clustering, modularity/community detection, seeded graph generation, temporal snapshots and weight-update replay with fresh exact computation; interactive layouts, metric charts, algorithm traces, timeline, scientific plots, frame sequences and optional MP4; CLI, SDK and verifiable project artifacts. Core advanced-looking features must actually work on the stated domains rather than merely expose controls. Multigraph storage is full in A–F, while methods that require simple graphs must refuse or demand an explicit derived projection.

G–L add sparse and scalable backends, dynamic algorithm research including a conditional ADES adapter, advanced community/spectral and network-science methods, combinatorial optimization, temporal/multilayer networks, interoperability and release hardening. They are individually gated additions, not initial marketing claims. Initial A–F is an ambitious two-day engineering target, not a guarantee or authority to relax a gate. Select mature libraries and concise APIs before custom optimized kernels. A–F must not depend on unbuilt G–L capabilities or sibling installations.

Hard constraints: native Windows and Ubuntu, Python 3.11/3.12 initially, ordinary CPU hardware, no paid API or account, no mandatory cloud, GPU, Blender, Docker, Java, external database, Node build or live map service. Internet may be used for initial package installation; offline wheelhouse path is required. All packaged demos are available locally. No synthetic measurements, benchmark gaming, fake graph data provenance, silent edge aggregation, silently changed weights, fabricated paths or fake algorithm animations. Explicit optional FFmpeg/ffprobe enables video; without it valid PNG frames remain available. No copying assets or code without license/provenance.

### 1.2 User workflows

1. **Construct and inspect:** create or import graph, preview parse diagnostics, choose direction/multiplicity and column mappings, confirm node/edge identifiers, inspect missing attributes and graph summary, edit via node/edge forms or table. Commit immutable graph revision; undo/redo creates navigation or an explicitly new revision rather than mutating historical runs.
2. **Shortest-path laboratory:** select source/target, weight field and algorithm, view admissibility and graph statistics; compare BFS, Dijkstra or Bellman–Ford on compatible graphs. Distinguish unreachable from a negative-cycle-undefined shortest distance. Reveal edge IDs in path, sum weights independently, and animate actual settled/relaxed states only for instrumented methods. Edit an edge weight and replay the identical query on successive revisions.
3. **Structural science:** compute components, bridges, articulation points, SCC condensation or DAG order. Highlight results in canvas, linked table and adjacency matrix. Save a reproducible metric report with normalization and unreachable-node convention. A directed strongly connected graph is not mislabeled as undirected.
4. **Network statistics:** create a seeded Erdős–Rényi, preferential-attachment or Watts–Strogatz graph, compute degree histogram, clustering, assortativity (where valid), PageRank and centralities. Compare distributions and connectedness across independent replicates without treating adjacent nodes as independent samples. Inspect isolated nodes, convergence, sampling error and any approximation explicitly.
5. **Optimization:** compute a spanning forest or maximum flow; display selected edges, total cost, capacities, feasible flow and cut witness. Explain why disconnected input is a forest, not a tree. For advanced matching, routing or constrained graph design use method-specific proofs or feasibility checks rather than visual guesswork.
6. **Community and robustness:** run a seeded partition method, compare objective scores and membership, inspect graph-removal experiments with explicit attack policy and recomputation. Show that layout clusters alone are not verified communities, and heuristic modularity does not establish a uniquely correct partition.
7. **Time:** import ordered events, validate every mutation against the previous snapshot, scrub integer frames or event sequence, compare the pre/post graph and its metrics, render evolution or algorithm replay. Never infer a historical fact from a simulated animation. Graph state changes at declared event boundaries; interpolation of screen positions is presentation only.
8. **Publication/embedded use:** export figures, data tables, graph revisions, method options, metrics and evidence bundle. Embed a reusable library call from AetherStatistics, Optimization, Bio, Economics or Scholar with explicit input, version, result and claim scope. AetherAtlas receives geographically referenced graph edges without treating a graph edge as a geographic route. Use an offline, read-only exchange file if native adapter is unavailable.

### 1.3 Explicit non-goals

No clone of Gephi, Cytoscape, Neo4j, Graphviz, GIS software, SPARQL engine, graph database server, universal knowledge graph reasoner or graph-neural-network training platform. No generic spreadsheet or mathematical scene authoring replacement. No vehicle-routing optimizer or GIS network navigation without explicit map topology and cost. No web crawling, social-media harvesting, online account scraping, deanonymization or real-world influence attribution by default. No universal dynamic shortest path improvement, no graph partition global optimality claim based solely on a heuristic, no exact all-pairs computations at unbounded graph sizes, no hidden GPU fallback, no unsupported GraphML semantics. No external graph-service query from a project file. No arbitrary Python, pickle, eval or unsafe XML processing. Layout positions have no scientific meaning unless declared as actual data coordinates. Scientific claims remain conditional on graph construction and measurements.

## 2. Research, selective reuse and ecosystem boundaries

### 2.1 Observed repository evidence

Read-only GitHub connector inspection on 2026-12-03 retrieved the following README content (blob hashes identify the inspected documents, not independently verified implementation commits):

- [AetherAtlas](https://github.com/SaridakisStamatisChristos/AetherAtlas/blob/main/README.md), `a50995df0a0814c06644863c03d3387ad9d54756`: CPU map/story engine using GEOS/PROJ, shared SVG display list, frame-addressed timeline, local browser/CLI, geography/provenance and source-aware maps. Trade network demo and source-linked evidence graph features do not imply a general graph computation service. Atlas owns geographic projection, geography, cartographic styling and historical source interpretation. Graph owns graph semantics, metrics and algorithm evidence.
- [AetherMathStudio](https://github.com/SaridakisStamatisChristos/AetherMathStudio/blob/main/README.md), `94fe02105a8894d8d263d6b2aa25d944de7a403c`: local educational mathematical scenes, graphs for shortest paths, BFS/DFS, nonnegative Dijkstra and deterministic Kruskal, SVG/data/video exports, numerical and symbolic methods. Graph shall not recreate its general scene expression engine; supply reusable algorithms, data interchange, trace and layout. Avoid forcing MathStudio to depend on Graph at runtime until native compatibility is separately proven.
- [ADES-Adaptive-Dynamic-Exact-Shortest-Paths](https://github.com/SaridakisStamatisChristos/ADES-Adaptive-Dynamic-Exact-Shortest-Paths/blob/main/README.md), `97a993fba07ff2b2302d4dc135fb795fe5acd4b8`: C++20 research system for directed nonnegative integer edges with online weight updates and exact shortest-path distance queries. Existing CLI loads DIMACS and answers one source/target query; README describes B0–B4 comparative semantics and dynamic experiments. Do not copy/rewrite its adaptive repair kernel or assume a persistent update CLI exists. G/H expansion investigates actual headers, license and interface, binds only supported operations to revision-aware protocol. Existing results do not imply general dominance or path witness support. A–F reference recomputation stays independent.
- [AetherScholar](https://github.com/SaridakisStamatisChristos/Aetherscholar-/blob/main/README.md), `cc6fcabb87811499c070bb6acc12594899ddab4d`: local SQLite research evidence, stable identity, exact source spans, screening/extractions and research JSON. Graph receives explicit edge semantics and evidence links, not ownership of scholarly identity resolution.

AetherGraph, AetherGrid and AetherOptimization README queries at proposed owner/name returned 404; this is not proof of absence. AetherOptimization and AetherStatistics handoffs establish proposed interfaces, not existing native runtime. AetherBio, Economics, Geometry and Numerics are planned projects here. All native integration gates must inspect actual target revision, schema, license and public APIs before implementation; neutral exchange is useful independently. Do not modify sibling repositories in this specification or later without separate authority. No assertion about live CI or branch status is made beyond observed documentation.

### 2.2 Technology selection

| Provider | Decision and boundary |
|---|---|
| NetworkX | Required reference algorithms and graph classes. Wrap with strict node/edge identity, explicit weight fields, deterministic ordering, capability table, independent checks; no auto-creation of nodes on malformed imports. BSD-3-Clause expected, confirm pinned artifact. |
| NumPy, SciPy | CPU arrays, sparse CSR, eigensolvers, sparse linear algebra and graph routines for G; explicit zero edges and asymmetric inputs are a hazard. No dense materialization of sparse graph unless size cap permits. BSD licenses expected; verify wheels. |
| Cytoscape.js | MIT interactive graph component, vendored pinned distribution and license. Use preset layout coordinates supplied by core when reproducibility matters. Offline static bundle; no CDN. Native JS DOM for inspector, tables, timeline. |
| Matplotlib | CPU Agg/SVG scientific plots and headless graph drawing using common scene data. Use one display model for styles, directions, layers and labels; no screenshot-as-publication substitute. |
| FastAPI, Pydantic, Uvicorn | Thin loopback API, validation and job control. Core has no web imports. Use standard-library CLI with `argparse` or existing small consistent ecosystem conventions. |
| defusedxml | Required for bounded GraphML subset; reject external entities, DTD, oversized and unsupported mixed structures before conversion. |
| Gephi / Gephi Lite | Mature network analysis and visual exploration alternative; interoperate by CSV/GraphML subset, not fork GPL application or replicate its entire large-network UX. |
| Cytoscape Desktop | Mature biological network ecosystem; preserve external identifiers and attributes; no duplicate biology plugins or network data services. |
| Graphviz | Optional layout provider for DAGs in G; subprocess fixed executable and argument list, no shell or untrusted image/include attributes, bounded timeout, version recorded; not mandatory. |
| igraph / Leiden implementations | Optional advanced alternative, GPL package/extension obligations must be checked before bundling or importing. Not mandatory; prefer permissive and independently qualified backends, leave optional external installation when appropriate and legal. |
| NetworKit / graph-tool | Evaluate for scale in G; wheel availability and license must be verified per OS; avoid mandatory Linux-only packages. Do not assume compatible semantics. |
| cuGraph / RAPIDS | Optional candidate L only, separate environment if supported; Windows native portability cannot be assumed. CPU reference retained. No default dependency. |
| ADES | Existing specialized research engine, conditional adapter; only actual supported query/update domain and witness/trace capability. Fresh oracle remains baseline; do not modify ADES or fabricate speedups. |
| OR-Tools / SciPy optimization | Advanced graph optimization via bounded explicit model translation; use AetherOptimization exchange, optional solver provider. Matching, flow and spanning trees remain graph-native. |
| Neo4j, DuckDB, graph databases | General persistence/query systems not required for project directories; export explicit tables, not a service dependency. |

Evidence anchors checked in this session: [NetworkX graph types](https://networkx.org/documentation/stable/reference/classes/index.html), [NetworkX algorithms](https://networkx.org/documentation/stable/reference/algorithms/index.html), [shortest-path API](https://networkx.org/documentation/stable/reference/algorithms/shortest_paths.html), [SciPy sparse graph methods](https://docs.scipy.org/doc/scipy/reference/sparse.csgraph.html), [SciPy shortest_path caveat](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csgraph.shortest_path.html), [Cytoscape.js](https://js.cytoscape.org/), [Gephi Desktop](https://gephi.org/desktop/), [Gephi Lite](https://gephi.org/lite/), [igraph distribution/license](https://pypi.org/project/igraph/). Additional implementation references: [GraphML specification](http://graphml.graphdrawing.org/), [Graphviz](https://graphviz.org/), [NetworKit](https://networkit.github.io/), [SNAP datasets](https://snap.stanford.edu/data/), [Network Repository](https://networkrepository.com/), [DIMACS shortest path challenge](http://www.dis.uniroma1.it/challenge9/), [NetworkX license](https://github.com/networkx/networkx/blob/main/LICENSE.txt). These are design/reference anchors, not a frozen dependency lock or license clearance of future transitive dependencies.

### 2.3 Responsibility and exchange contracts

AetherGraph owns node/edge identities, topology, graph revisions, selected graph algorithms, algorithm evidence and result display. It exposes pure in-process operations; no private import from neighboring engines. Neutral bundle `aether.graph.exchange/v1` contains manifest, graph JSON and optional node/edge/metric CSV or compressed sparse arrays, schema version, IDs, units, source locator/license, hash, graph revision, algorithm version, method/options and diagnostics. Explicit relative file paths and safe extraction rules. Result references immutable graph hash and derived-view hash. Unknown metadata stays under a namespace, never executed. Unsupported major version is rejected with actionable reason.

| Consumer / producer | Boundary |
|---|---|
| AetherAtlas | Node geographic coordinates in CRS84 (lon,lat) only when explicitly sourced; edge endpoints and optional externally supplied polylines. Atlas projects them, handles dateline/geodesy and map styling. Graph positions never become lat/lon by default; no inferred routes from straight lines. |
| AetherMathStudio | Export graph snapshot, selected path/forest, trace events and 2D coordinates in abstract layout units. Import educational graph fixture with explicit edge cost. Scene renderer and general mathematics remain MathStudio. |
| AetherGrid | CSV plus typed column dictionary, explicit IDs, edge weights/units, metrics, NA reasons; no arbitrary spreadsheet formulas, no merging duplicate edges on import. Native schema not observed. |
| AetherStatistics | Export sampled metric values, unit of replication, seed, graph family parameters and dependence caveats; inference and confidence-interval policy belongs to Statistics, not to graph layout. |
| AetherOptimization | Neutral finite linear/integer models with stable decision↔edge mapping, constraints and units; validate imported candidate against original graph before displaying as feasible. Solver owns status/gap, Graph owns path/flow/matching constraints. |
| AetherBio / AetherLife | Interaction, reaction or lineage graphs with declared direction, sign, type and units; Graph does not simulate molecular kinetics or biological population dynamics. |
| AetherEconomics / CIVITAS | Market and supply network snapshots, capacity/cost versus observed transaction flow, temporal edge updates and graph statistics; no agent-based economy duplicate. |
| AetherGeometry / Numerics | Future geometry adjacency and sparse operator exchange; geometry owns coordinates and predicates, numerical engine owns general sparse methods. A–F is independent. |
| AetherScholar | Evidence-linked edges with stable work/person/claim identifiers, source hashes and relation type; preserve directed citation semantics and explicitly distinguish author-provided vs inferred relation. Export evidence bundle, never auto-promote a network statistic to a scholarly claim. |
| ADES | Optional domain-restricted exact distance/update service and benchmark trace interchange, not the general graph model. Preserve integer domain, revision and edge-ID mapping; verify actual adapter compatibility and license before enabling. |

Native interoperability only after independent cross-repo fixture against a pinned revision; fixture-only compatibility must not be marketed as native integration. A missing neighbor disables its adapter, not graph core. Import provenance is immutable, including any transformations and attribute aggregation policies.

## 3. Mathematical and scientific foundations

### 3.1 Graph model, multiplicity and identities

Let G=(V,E,dir), finite sets of stable UTF-8 string IDs; nodes and edge IDs unique within type. Each edge has ordered endpoints for directed graph; undirected graph canonicalizes endpoint pair by code-point order for identity-independent indexing while preserves original entry in import provenance. `kind` is one of `directed_simple`, `undirected_simple`, `directed_multi`, `undirected_multi`. A simple graph rejects parallel edges and self-loops in v1 (loops require explicit multi kind). Multigraph permits self-loops, parallel edges and independently attributed edges. Edge identity is never just a pair; IDs survive edits. Every endpoint exists; dangling references reject atomically. Graph has explicit finite numeric attributes, arbitrary bounded text, boolean or null; no nested executable code, non-finite numeric tokens or arbitrary Python objects. `weight`, `capacity`, `cost`, `strength` are different semantic fields, even if units happen to match. Never default missing weight to 1 in a weighted run; unweighted run explicitly uses one per traversal. Missing capacity is not infinite. Numeric schema: exact integers for integral algorithms within signed 64-bit inputs and bounded path/cost aggregation; use Python `int` for intermediate exact accumulation. JSON integer magnitudes beyond 2^53−1 use typed decimal strings for browser round-trip, not silently converted to JS Number. Float path accepts finite binary64 and reports overflow as error, not unreachable. Preserve all isolated nodes.

Project revision is immutable canonical serialization (sorted keys, stable IDs, UTF-8, strict JSON, normalized numeric type and explicit exact integer format); SHA-256 semantic graph hash separate from mutable display preferences. Time event order `(tick,sequence)` lexicographic integers, no floating comparison. An edit transaction stages changes on a copy, validates final graph and intermediate event semantics, commits atomically against expected parent hash. All run identities include graph hash and algorithm options; stale results visibly pinned to original revision. Layout positions are not graph topology. Derived simple projection of multigraph requires explicit mapping, loss policy and reducer (min cost for paths, sum capacity for parallel flow if mathematically appropriate, sum strength for selected modularity) and reverse witness mapping when available. Never sum costs for shortest paths or discard arbitrary parallel edges. A–F flow, MST, SCC/connected, clustering and community can restrict supported kinds via capability registry; multigraph traversal/path supported explicitly or refuse with explanation rather than misroute. Multi degrees count each edge and loops twice for undirected; directed loop contributes one in and one out. Count denominator conventions matter; normalized degree can exceed one in multigraph and is restricted to simple graph.

### 3.2 Traversal and distances

BFS finds minimum number of edges in directed or undirected adjacency, O(V+E) time and O(V) auxiliary memory; DFS is deterministic with iterative stack and stable neighbors (including edge IDs for parallel edges), not recursion-dependent. Discovery order, parent tree, edge examination and finish events separate. Source==target returns path of length zero even if edges exist; if weighted shortest walk is undefined due to a reachable negative cycle reaching target, that overrides zero-length for general Bellman–Ford query. Missing node is validation error, not unreachable. Reachability respects direction. Path witnesses contain ordered vertex and edge IDs; verifier checks endpoint membership, orientation, each edge against graph hash, sum and status. Stable ties choose first discovered under declared ordered adjacency/priority; do not require lexicographically minimal full path or identical ties across providers. Strict predecessor improvement avoids zero-weight predecessor cycles; avoid recursive path reconstruction, cap by |V| for a simple witness, detect cycle or missing predecessor as internal error.

Dijkstra supports finite nonnegative weights only; priority queue stale entries ignored; compare exact integers exactly, float values by real computed order without adding artificial epsilon to relaxation. Zero-weight edges are real edges. For nonnegative weights shortest-path witness plus distance labels (source 0, triangle inequalities on reachable outgoing edges, witness from source to each reachable labeled vertex) supports certificate for exact integer distances; floating labels support numerical checks only. O((V+E)log V) typical heap bound for binary-heap decrease-key or O(E log E) lazy duplicates; state actual implementation. Bellman–Ford supports finite signed weights, O(VE), strict updates; detect source-reachable negative cycle after |V|−1 rounds, propagate affected nodes along outgoing edges. Target not reachable from cycle can remain finite even if cycle exists elsewhere. Undirected negative edge yields negative closed walk under bidirectional traversal; v1 signed algorithm restricts directed graphs. Negative cycle in isolated component does not poison unrelated source query. Expose status `FINITE`, `UNREACHABLE`, `NEGATIVE_CYCLE_AFFECTED`, `NUMERIC_ERROR`, never serialize infinities as JSON. For affected target, return no finite path; optional cycle witness must be checked and reachable-to-target certified. If reference provider rejects graph-wide rather than target-specific, implement scoped reachability filtering or explicit independent small Bellman–Ford kernel, do not mislabel.

All-pairs results in G: Floyd–Warshall O(V^3) time, O(V^2) memory with cap (default 1,000 vertices and memory budget); Johnson for signed graphs without negative cycle via potentials; sparse repeated Dijkstra for nonnegative; method chosen by explicit capabilities and user budget. Dense zeros may encode no-edge in some libraries: build CSR with stored zero entries and verify provider behavior; duplicate coordinates require chosen reducer before CSR construction. Symmetric undirected graph storage must be explicit; never pass asymmetric costs with directed=False to Dijkstra/Johnson. `A[i,j]` corresponds to i→j. Self-loop adjacency in matrix uses one stored diagonal entry, degree convention separate. Distances can exceed safe integers or float range; exact path arithmetic not replaced by float backend without declared range proof.

### 3.3 Connectivity, DAGs, forests and flows

Weak components are components of underlying undirected graph; SCCs use mutual directed reachability. Component membership partitions all nodes, including isolated singleton nodes; empty graph returns empty partition, no undefined connected boolean silently interpreted as true. Topological ordering requires directed acyclic graph; verify every arc satisfies index(u)<index(v), return a valid order or cycle evidence. Use Kahn with sorted ready frontier for deterministic tie choice. SCC condensation is DAG, preserve source membership and intercomponent edge mapping. Bridges/articulation only defined on undirected simple graph in initial methods; verify with deletion counts and avoid using connectedness of whole graph as sole criterion.

Minimum spanning forest for undirected simple weighted graph permits negative costs; Kruskal ordered `(weight,edge_id)` and union-find. Forest contains |V|−k edges where k components; every original component is spanned, acyclic, total weight checked. Independent optimality by exhaustive spanning subsets on small fixtures, or cycle property: for each non-tree edge, max weight along unique tree path ≤ its weight (numerical tolerance for float). Ties need same total, not necessarily same edges when comparing providers. No MST for directed graph by pretending undirected; advanced directed arborescence explicitly separate if added later.

Max flow supports directed simple graph with finite nonnegative integer capacities, distinct source/sink, no self-loop. Antiparallel arcs handled by adapter preserving per-original-arc nonnegative flow; do not confuse signed residual arcs with submitted edge flows. For every edge 0≤f≤capacity, conservation at internal vertices; net outflow at s equals net inflow at t; verify cut partition includes s excludes t; cut capacity sum across S→T equals reported value (exact integer arithmetic). Zero capacity allowed. Disconnected network produces 0 flow and a valid cut. Max-flow/min-cut equality gives witness for this domain. No implicit infinite capacity. Preserve full residual trace only when instrumented, avoid presenting a reconstructed cut as actual historical augmenting path. Advanced min-cost flow supports signed costs with finite capacities and integer supplies, balances exact. Feasible solution does not alone establish minimum cost: verify residual graph contains no negative-cost directed residual cycle with positive residual capacities or use supported dual witness; small exhaustive oracle required.

### 3.4 Centrality and statistics definitions

Degree, in/out-degree and strength explicit. For simple undirected graph, degree/(n−1) if n>1; singleton normalized degree set 0 with convention, empty graph gives empty vector. Directed degree normalize in/out separately. Density for loopless simple undirected 2m/[n(n−1)], directed m/[n(n−1)]; n<2 return undefined null/reason, not false finite estimate. Multigraph density is not probability; restrict normalized density. Closeness initial method uses unweighted outward reachability and Wasserman–Faust correction: if r other vertices reachable, C=(r/(n−1))*(r/sum d) for r>0 and n>1; 0 otherwise, explicit direction. NetworkX directed closeness defaults to incoming distances; adapter must reverse graph for outward convention. Harmonic centrality sum of reciprocal positive finite distances, default unnormalized, unreachable contributes zero. Weighted centralities only positive costs in supported domain; zero-cost paths cause division ambiguity and betweenness path multiplicity issues, reject weighted betweenness with zero/nonpositive costs. Betweenness uses fractions of shortest paths passing through vertex excluding endpoints, unordered pairs for undirected, ordered for directed; normalized 2/[(n−1)(n−2)] or 1/[(n−1)(n−2)], n≤2 returns zero. Exact Brandes unweighted O(VE) time for connected sparse graphs (plus isolated bookkeeping); sampled variant future records sampled sources, seed, estimator, no fabricated CI.

Local clustering undirected simple C_v=2T_v/[d_v(d_v−1)] for d_v≥2, zero otherwise; transitivity 3×triangles/connected triples, null when denominator zero (if library returns 0 preserve product convention explicitly). Average local clustering includes zero-degree nodes by default. Degree assortativity is Pearson correlation over oriented edge endpoint degrees (undirected each edge twice); constant-degree denominator yields null reason. PageRank uses transition matrix P row-stochastic with nonnegative strength, dangling row replaced by personalization vector p, strictly normalized positive total p. Solve r = alpha P^T r + (1−alpha)p for 0≤alpha<1; initial method uniform p and alpha default 0.85, nonnegative r sums to 1, certify residual in L1 within declared tolerance, report nonconvergence and last iterate separately. Alpha=0 returns p. Empty graph returns empty vector with explicit convention, no division by zero. No claim that PageRank indicates social power or causality. Convergence tolerance and provider iteration count captured; do not invent history if library returns final only.

### 3.5 Community, spectral and generated networks

Undirected simple nonnegative-strength modularity Q = (1/2m_w) sum_ij (A_ij−gamma k_i k_j/(2m_w)) δ(c_i,c_j), where m_w=sum undirected strengths, gamma>0, weights finite nonnegative. Empty/zero-total-weight graph yields undefined modularity, use singleton partition only with separate reason, not fake Q=0. Partition covers all nodes exactly once; label IDs canonical by sorted member IDs; compare by co-membership or adjusted Rand, not arbitrary labels. Louvain/greedy modularity are heuristics, seeded where relevant, exact objective independently recomputed. Layout grouping not community detection; gamma changes objective, not guaranteed monotonic community number. Advanced spectral Laplacian L=D−A for undirected nonnegative symmetric weights; isolated degrees handle normalized Laplacian by zero rows/diagonal for isolates. Verify L symmetric, row sums zero, PSD within scale-sensitive residual; nullity equals number of positive-weight connectivity components (zero-weight edges do not contribute to Laplacian). Eigenvector sign arbitrary, repeated eigenspaces compare projectors, not coordinate equality. Report residual ||Lv−λv|| and orthogonality; do not label algebraic connectivity for disconnected graph as positive due to tiny numerical eigenvalues. Spectral clustering is heuristic; seed and k explicit, degenerate embeddings warned.

Generators: `G(n,p)` independent Bernoulli edges over canonical candidate pairs, no self-loops; p∈[0,1], n≥0. Exact extremes empty/complete, expected m=p n(n−1)/2 for undirected, variance p(1−p) n(n−1)/2; do not assert observed m equals expectation. Barabási–Albert with n≥m+1, 1≤m<n, explicitly defined seed graph (e.g. star on m+1 vertices) and preferential attachment without replacement; edge count m+m(n−m−1) with star seed. Watts–Strogatz use even k, 0≤k<n, p∈[0,1], fixed node ordering and no duplicate/self-loop rewires, preserve edge count nk/2 (for valid k). Distinguish connected variant requiring retry budget. Seed PCG64/SeedSequence or backend-specific deterministic RNG isolated from global state; stable method/version and seeds recorded. Independent graph replicates, not individual vertices, are the units for Monte Carlo confidence estimation. Model family is not evidence that real data follow it.

### 3.6 Dynamic and temporal semantics

Snapshot sequence starts with immutable base, events add/remove node/edge, change declared attribute; node removal requires explicit incident edge removal in the same transaction or explicit cascade policy recorded. Event order stable; duplicate event ID rejected; old value included for weight update precondition; expected previous hash checked. Event tick groups applied atomically if declared batch; query before and after each group has explicit boundary. A–F dynamic query is fresh exact baseline with bounded cached immutable snapshots. Do not reuse stale shortest distances, incremental metrics or stale layouts across changed hash. G/H acceleration can implement invalidation plus existing ADES domain; exact integer distance compared to fresh oracle for every qualifying trace operation. For ADES only static vertex/edge sets and nonnegative integer weight updates within actual supported arithmetic, no edge insertion/deletion or negative weights. If adapter supports distance only, render no invented path; witness path computed separately by reference and identified as such.

Advanced temporal graph has contacts/intervals [start,end), possibly nonnegative traversal duration; no time-travel. Earliest-arrival paths require departure≥arrival at previous node, edge active for declared traversal policy, waiting permitted only when specified. Contacts with zero duration at same tick require explicit fixed-point semantics or restricted strictly increasing time; initial advanced implementation restricts positive traversal ticks and waits allowed, event intervals permit arrival at end if traversal completed, departure < end. Snapshot shortest path and time-respecting path are different operations; report departure/arrival and event IDs. Multilayer graph node identity `(layer,base_id)` with explicitly declared interlayer coupling, no automatic collapse or summing unlike weights. Temporal animation visual interpolation doesn't change graph membership or event data. Dynamic experiments compare same query trace, same semantics, identical revisions; record update and query costs separately and combined.

### 3.7 Numerical, random and claim contracts

Reference exact integral results checked by exact equality; float comparisons `abs(a-b) <= atol + rtol*max(abs(a),abs(b))`, default `atol=1e-10`, `rtol=1e-8` for bounded reference data; per-method scale and condition diagnostics documented. Integer domain never silently converted for exact solver. Large magnitude overflow or provider range rejection is visible. Residual and objective are separately checked; solver return alone never becomes proof. Status layers: operation (`completed`, `validation_error`, `unsupported`, `timeout`, `cancelled`, `failed`); scientific result (`exact_witness_checked`, `numeric_residual_checked`, `provider_result_only`, `heuristic`, `approximate`, `undefined`, `not_applicable`); domain outcome (finite/unreachable/negative_cycle/etc). Claims cannot exceed evidence. Heuristic outputs can be useful with provenance and no global claim; exact graph algorithms require witness or differential gate where practical. Seeded reproducibility exact for same lock/platform/config/order where deterministic; across OS/library floating differences within documented tolerance and valid tied outputs; render pixels not asserted identical. No benchmark superiority until matched workload, evidence and analysis. Empty/unreachable/undefined is encoded as `null` with reason, not NaN, infinity, zero or fabricated path. Metadata specifies method, provider/version, input graph and view hashes, options, start time, durations, seed, warnings, resource budget and evidence pointers.

## 4. Architecture and repository contract

### 4.1 Component topology and decisions

One Python distribution `aethergraph` with clear layers: immutable model and validation; pure algorithm and provider layer; verification/certificates; experiment and job orchestration; persistence/interchange; graph scene compiler and exports; SDK/CLI; loopback server and browser. NetworkX is the initial external engine, not the public graph schema. The application never hands mutable NetworkX objects across trust boundaries. Adapters get validated snapshots and return typed results. Use Python dataclasses or Pydantic frozen models, standard JSON, bounded file I/O, NumPy for arrays. No service is needed to invoke SDK. Optional backends register capabilities only after import and self-test; absent methods are disabled with reasons. No dynamic module name from imported projects.

```mermaid
flowchart LR
  U[Browser studio] --> API[Loopback API]
  C[CLI / SDK] --> S[Application services]
  API --> S
  S --> M[Immutable graph + revision]
  S --> J[Bounded experiment worker]
  J --> P[Algorithms / backend registry]
  P --> V[Independent validators]
  V --> R[Result + evidence]
  M --> D[Versioned workspace]
  R --> D
  R --> X[Graph scene compiler]
  X --> Y[SVG / PNG / MP4 / frames]
  D --> I[Neutral exchange]
```

A single local server binds 127.0.0.1 by default, configurable port (e.g. 8774 after checking conflicts), not the shared default assumed by other Aether tools. No externally accessible bind in v1. Browser has no direct arbitrary filesystem access. Job manager uses spawn-compatible process workers (explicit `if __name__ == '__main__'` in scripts), bounded queue (default one heavy worker, at most two pending; configurable with caps), immutable job inputs, CPU/memory/output-size budgets and polling; no child handles shared mutable graph. Worker cancellation cooperative when instrumented and hard terminate/join after grace otherwise; cancelled/timeout outputs never committed as completed. Server close releases children and temporary files. File operations atomic replace for small files; immutable blobs plus atomic manifest commit for multi-file transactions; append-only run records. Stale revision conflict HTTP 409, typed validation error 422, missing 404, overload 429, controlled timeout response in job record. Use same Python service path for CLI and UI, no JS reimplementation of algorithms. JS graph selection and dragging update display preferences only, except explicit committed edit operations. Background computations remain bounded, users can inspect progress and cancel without blocking interaction.

### 4.2 Required repository layout

```text
AetherGraph/
  AGENTS.md CLAUDE.md README.md LICENSE THIRD_PARTY_NOTICES.md
  pyproject.toml requirements-lock.txt requirements-dev-lock.txt
  install.sh install.ps1 aethergraph.sh aethergraph.ps1
  src/aethergraph/
    __init__.py __main__.py cli.py sdk.py errors.py capabilities.py
    model/          # graph, attributes, exact numbers, revisions, events, options, results
    io/             # JSON, CSV, GraphML, project store, exchange, migration
    algorithms/     # traversal, paths, structure, spanning, flow, metrics, communities, generators
    providers/      # NetworkX, pure reference, optional sparse/ADES/other registry
    verification/   # witness checkers, residuals, tiny exhaustive oracles
    experiments/    # sweeps, replay, ensembles, worker, checkpoint
    render/         # scene, layouts, themes, plot, SVG/PNG, timeline, video
    server/         # API, app, job manager, loopback protections
    web/            # packaged HTML CSS JS and vendor notices
    examples/       # versioned editable projects and bundled data manifests
  schemas/          # graph-v1, project-v1, run-v1, exchange-v1, event-v1
  tests/
    unit/ property/ oracle/ regression/ integration/ browser/ packaging/
    fixtures/       # analytic, invalid, adversarial, seeded, interchange
  benchmarks/       # workload generator, runner, schema, reports, dataset registry
  docs/             # contracts, ADRs, CLI, SDK, methods, visual guide, install, evidence
  scripts/          # offline pack, audit, smoke, reference harness, example build
  .github/workflows/ # scoped tests, integrated matrix, packaging/license/visual gates
```

Each package has one defined responsibility, documented public functions, no circular dependencies. `algorithms` may import model and provider-neutral helpers, not server, render or workspace. `verification` must recompute witnesses independently of producing method when feasible. Rendering consumes graph/scene/result data, never invokes silent algorithm reruns; changes to numerical configuration require new run. Optional advanced modules placed under same domain boundary and extras. Initial wheel contains web assets, schemas, demos, license notices; no network install after dependencies are present. Tests exercise installed package as well as editable checkout. Record current branch, base commit and project instructions before choosing implementation branch; never overwrite existing code or license blindly.

## 5. Data and API

### 5.1 Canonical schemas

Graph document example (UTF-8 strict JSON):

```json
{
  "schema":"aether.graph/v1", "kind":"directed_simple", "id":"route-demo",
  "attribute_schema":{"cost":{"type":"int64","unit":"s","role":"cost"},"capacity":{"type":"int64","unit":"items/s","role":"capacity"}},
  "nodes":[{"id":"a","label":"Start","attributes":{}},{"id":"b","label":"End","attributes":{}}],
  "edges":[{"id":"e1","source":"a","target":"b","attributes":{"cost":0,"capacity":3}}],
  "provenance":{"origin":"synthetic example","license":"project example license","source":null},"metadata":{}
}
```

IDs length 1–256 UTF-8 bytes, no control characters, unique exactly as provided; do not trim/casefold or normalize distinct IDs on import. Labels are display text only. Attribute field names stable, type in `bool|text|int64|float64`, optional role/units, nullable flag; exact int JSON string tagged by declared type when unsafe JS integer. Numeric zero distinct from null and missing. An optional display alias has no identity impact. Source URI stored as text, never fetched automatically. Project `aether.graph.project/v1` includes workspace ID, graph history with parent/hash, active revision, experiment specs, scene preferences, timeline, run references, source registry. Run config includes method ID, option schema version, graph ref, derived-view ref, seed, provider choice, resource limits, requested outputs, comparison baseline. Job state includes id, lifecycle timestamps, stop reason and result reference. Immutable output `aether.graph.result/v1` includes scientific status, method/provider versions, `input_hash`, `view_hash`, `options_hash`, typed data payload, diagnostic rows, witness, evidence state, execution environment and artifact manifest. Store actual raw provider warning text separately (escape in UI); structured warnings include code, severity, explanation and affected item IDs.

For path, payload example `{"outcome":"finite","nodes":["a","b"],"edges":["e1"],"distance":{"type":"int64","value":0,"unit":"s"}}`. Unreachable has null distance and empty path, reason code; negative-cycle-affected similarly with distinct code and optional witness. For node metrics, table keyed by node ID with column type, unit, value, reason and method convention; undefined row preserved. For partition, membership table plus score and projection metadata; for flow, original edge flow/capacity table, net value and cut. For traces, event types from method registry with monotonic index, operation, node/edge IDs, values before/after, status and optional summary counters; sampling/truncation clearly marked. For temporal events, `{"tick":10,"sequence":0,"event_id":"ev-1","kind":"set_edge_attribute","edge_id":"e1","field":"cost","old":0,"new":5}` with previous revision hash attached at transaction level. No event replay if precondition fails. For scene preferences store layout positions, style mapping, layer visibility, dimensions, timeline tracks separately; pinned graph revision and metric result refs ensure scientific identity.

Canonical hashing: normalize schema before hashing, encode UTF-8 sorted keys, sort nodes/edges by ID, canonicalize undirected endpoints, stable numeric encoding (`-0.0` normalized only for float domain; exact integer separate). Do not hash display selection or timestamps into graph semantic hash; provenance/source hash tracked separately. Import raw SHA, transform hash and normalized SHA retained. Project save keeps last valid manifest and atomic replacement, no overwrite of unrelated workspace. Relative artifact paths reject `..`, absolute, drive-qualified, symlinks/reparse points escaping root, duplicate/case-insensitive collisions. JSON byte/depth cap, CSV row/column/string caps, GraphML parser limits and DTD rejection, decompression size/ratio bounds. Reject unknown required fields/versions; forward optional metadata namespaced. Migration is explicit copy with backup and validation; never silently downgrade unknown version. Portable archive export only if safe path validation and hash verification succeed. Security is local file and loopback boundary, not a multi-user access system.

### 5.2 SDK and CLI

Public Python interfaces (names normative unless documented compatible changes): `GraphSpec.from_dict`, `GraphSpec.to_dict`, `validate_graph`, `edit_graph(graph, operations, expected_hash)`, `load_graph(path, format, options)`, `save_graph`, `list_methods`, `run_algorithm(graph, MethodRequest) -> GraphResult`, `verify_result(graph,result) -> VerificationReport`, `make_graph(GeneratorSpec)`, `replay(base,events,queries,budget)`, `run_experiment`, `build_scene`, `render_scene`, `write_exchange`, `read_exchange`. No implicit file/network side effects except named I/O. Inputs copied/frozen; outputs do not alias mutable input. A public method registry has name, schema, version, domain predicates, complexity/resource estimates, trace capability, evidence kind, optional requirements and examples. Python exceptions have stable codes; CLI reports structured JSON on stdout (when `--json`) and human diagnostics on stderr. Exit 0 successful scientific operation even if unreachable or undefined; 2 validation/unsupported, 3 execution failure, 4 cancellation/timeout, 5 verification failure. `doctor` returns availability per method, versions, FFmpeg and offline dependencies.

```bash
aethergraph doctor --json
aethergraph new mygraph --template shortest-paths
aethergraph import mygraph edges.csv --format csv --nodes nodes.csv --kind directed_simple --mapping mapping.json
aethergraph validate mygraph
aethergraph methods --json
aethergraph run mygraph shortest.dijkstra --options query.json --out run1.json
aethergraph verify mygraph run1.json
aethergraph experiment mygraph --spec sweep.json --out results/
aethergraph replay mygraph --events events.json --queries queries.json
aethergraph render mygraph --run run1.json --format svg --out figure.svg
aethergraph animate mygraph --run run1.json --fps 30 --frames frames/
aethergraph video mygraph --frames frames/ --out graph.mp4
aethergraph exchange export mygraph --out exchange/
aethergraph serve --port 8774
```

Paths relative to user working directory for CLI, relative to chosen workspace for API; do not conflate. `new` refuses existing path without explicit operation, no destructive defaults. Method options are validated by registry; no undocumented automatic provider fallback. `auto` may select declared compatible backend, records chosen provider and rejection causes; explicit unavailable method returns unsupported. `verify` verifies original revision not currently selected graph. `run` and `experiment` outputs write atomically, no data clobber by default. SDK usage in docs includes graph creation, zero-weight path, flow witness, dynamic replay and export; examples executed in CI. A package version change affecting mathematical results increments method version. Keep schemas and CLI options backward compatible within major versions.

### 5.3 Loopback API

`GET /api/v1/capabilities`, `GET /api/v1/health`, `GET /api/v1/projects`, `POST /api/v1/projects`, `GET /api/v1/projects/{id}/graph?revision=...`, `POST /api/v1/projects/{id}/edits`, `POST /api/v1/projects/{id}/imports`, `POST /api/v1/projects/{id}/runs`, `GET /api/v1/jobs/{id}`, `POST /api/v1/jobs/{id}/cancel`, `GET /api/v1/projects/{id}/results/{run_id}`, `POST /api/v1/projects/{id}/exports`, `GET /api/v1/artifacts/{id}`. Explicit revision hash on edits and run requests. No path strings interpreted as arbitrary OS paths from browser; upload through bounded multipart or JSON with user selection. Server startup chooses workspace root explicitly. Host/origin validated, same-origin token for mutation, no CORS wildcard, strict content types, no external scripts, use HTML text insertion for untrusted labels, reject DNS rebinding host; loopback alone is not protection against malicious pages. API response schema committed and compared with generated OpenAPI. Test large/special IDs, cancellations, stale responses, invalid inputs and resource pressure. Default maximum 20,000 nodes, 200,000 edges for import with override explicitly budgeted; expensive algorithms have tighter per-method caps. Browser preview defaults to at most 2,000 nodes / 10,000 edges, with explicit visible-subgraph selection and counts rather than misleading omissions. Dense matrix default ≤500 nodes, larger sparse view shows bins or selected rows with labeled aggregation. Limits are initial budgets to be tuned transparently with measured evidence, not scientific restrictions silently applied to headless core.

## 6. Scientific user interface and rendering

### 6.1 Workbench layout

Desktop-first resizable three-pane layout: left project navigator (graph revisions, generated examples, imports, experiments, results, timeline); central graph canvas with zoom/pan, fit, search, multi-select, highlighted path/flow/community, labeled scale legend and top toolbar; right inspector with selected node/edge data, method options, validation messages, evidence and run comparison. Bottom drawer holds node/edge tables, adjacency matrix, metric histogram, trace/timeline scrubber and diagnostics. Tabs use keyboard navigation, focus rings, ARIA labels, noncolor status symbols and accessible table alternative. Editing workflow clearly separates change draft, validation, commit and undo; changes to topology update immutable revision and invalidate active-run display until user selects past result or runs again. Method picker shows applicable domain, complexity estimate, unsupported reason, required fields and sample result. For multigraphs curved parallel edges, explicit direction arrows, distinct loop glyphs, hover/selection exact edge ID. Label density reduced only at visual layer with explicit count; no algorithm data omitted. Modal confirmation for deletion/cascade and export overwrite. Offline first launch opens a bundled sample rather than empty dashboard. No remote fonts/CDNs.

### 6.2 Layout and graphic design

Deterministic circular/ring (sorted IDs), shell (declared group), seeded spring via NetworkX with capped iterations and stable node order, hierarchical DAG levels from topological longest predecessor depth, bipartite two-column view for declared valid partitions, optional fixed coordinates; positions normalized to layout units with aspect-preserving transform. Distinct from true coordinate mode; graph layout not geographic. User can pin/drag nodes, save layout separately, compare two runs on fixed coordinates. Large graph view uses selected neighborhood and optionally coarse visual aggregates, counts original nodes/edges, not used for metrics unless explicit derived analysis. Matrices and charts share selection IDs. Graph scene model includes canvas dimensions, graph hash, layout positions, edge curves, arrowheads, nodes, label boxes, annotations, legend, status notes, metric data/style ranges, layers. SVG use stable safe IDs independent of user-supplied strings, text escaped; line clipping and arrowhead geometry respect node boundaries. Matplotlib or common SVG-to-PNG path; renderer must consume same scene mapping and data. Themes: ivory research paper (serif titles, restrained blue/teal), dark scientific slate (high contrast cyan/amber), monochrome print (patterns and line styles), educational diagram (readable larger labels). Semantic color scales for signed/sequential/categorical metrics; null hatched/neutral, zero valid, no rainbow by default. Linear/log mapping explicit; log nonpositive values not silently excluded. Node area, not radius, proportional to nonnegative metric by default with declared min/max and clipping. Edge width comparable only with shared scale, direction arrow legible in grayscale. Legends show units, graph kind, projection, data revision, method and evidence status. Typography and line weights tested in actual exported images; do not claim exceptional quality solely from README illustration.

### 6.3 Visual workflows and export

Core charts: degree histogram (discrete counts), node ranking (tie labels and missing values), adjacency matrix heatmap with explicit aggregation policy, component/community size bars, convergence plot only when real iteration/evaluation data collected, path distance vs update event, flow cut view with capacity and flow separately. Axis labels, units, denominator and n included. Log degree plot optional and zero bins handled. Comparison panels use fixed scales/layouts, semantic diffs (added/removed/changed edges) and exact run references. Trace visualization highlights actual traversal edges, queue/stack, predecessor and distance changes. For provider that exposes only final output, show result reveal animation labeled presentation; never invent relaxation/augmentation order. Store event index distinct from visual frame; scrubbing arbitrary frame uses deterministic state and interpolation rules, no numerical rerun. Layout transitions interpolate positions while topology changes exactly at events; fading removed edge is visual ghost labeled inactive, never current topology. Timeline editable keyframes for camera, annotations, layers, selection, speed; cannot edit recorded algorithm trace. Frame count `N=round(duration*fps)` only with explicit positive integer frame count or duration that exactly maps; frame indices 0..N−1, timestamps i/fps. PNG numbered fixed width, manifest every frame and hash, partial sequence marked incomplete; FFmpeg invoked by safe argv, fixed rational fps, yuv420p and even dimensions or documented padding, verify frame count/duration via ffprobe. No video claim without file and verification. SVG scalable text/vector, PNG at 1280×720 and 1920×1080 with explicit DPI; data CSV/JSON/NPZ (allow_pickle=False), graph interchange and optional PDF advanced if supported. Export contains model/run hash, theme, dimensions, layout seed, frame schedule, environment, manifest. Ensure figure contains no silently rendered out-of-date result. For reports export Markdown plus figures and evidence references, not automatic causal conclusions.

## 7. Editable demo and experiment catalog

All demos are actual editable graph/project files with synthetic/source manifest and expected outcomes, no image-only examples. A–F minimum 16: (1) path on four nodes with zero-weight edge; (2) directed unreachable pair; (3) negative edge with no negative cycle; (4) reachable negative cycle that does and does not affect target; (5) BFS vs weighted path; (6) SCC condensation; (7) DAG schedule dependency; (8) disconnected weighted spanning forest; (9) capacity network with flow/cut; (10) path/star/triangle centrality; (11) isolated node and dangling PageRank; (12) two-clique modularity; (13) ER seed/p sweep; (14) BA versus WS comparison; (15) dynamic weight update shortest path change; (16) multigraph projection/parallel edge demo. Each has user-adjustable inputs and reference expectation where mathematical result known, not immutable screenshot. Additional advanced demos: sparse road-like synthetic graph, temporal waiting path, multilayer coupling, spectral disconnected embedding, robustness removal, matching/cover, min-cost flow, graph optimization model, reproducible ADES-compatible trace, interop geography and citation graph with synthetic labels and explicit nonhistorical status. Source datasets optional user-provided; bundled third-party data only after license and checksum confirmation.

Experiment spec `aether.graph.experiment/v1` selects graph/generator, method requests, sweeps over typed parameters, ordered Cartesian product (default max 100 runs), replicates, seed derivation, query list, metrics, total wall budget, failure policy, output columns and checkpoint policy. Each trial immutable, seed indexed by experiment ID/parameter indices/replicate rather than completion order, failed trials preserved with statuses and counts. Stop on budget/cancel without fabricating remaining values. Comparison uses same input and projection hash; paired seeds/graphs across methods, distinguish algorithm randomness from graph randomness. Summary excludes missing results only with explicit denominator and reason count; no inference on biased complete cases without caveat. Checkpoint commits only completed trial results with hash and config; resume checks every prior trial, no duplicate execution or stale reuse. A graph change yields new experiment identity. Scientific animation of trials uses completed observed graph states and results, with failures visible as gaps.

## 8. Implementation campaigns A–L (exactly 60 subcampaigns)

Every subcampaign is a separately auditable work package with dependency, scope, deliverables and measurable acceptance. IDs are stable. Initial A–F is topologically executable without any G–L work. Dependencies are prerequisites, not evidence that prerequisite tests passed on a new branch. Implement in order unless actual dependency graph supports parallel independent work; all tests against the consolidated revision before release. Each subcampaign must add focused production-path tests and evidence records; tests that only exercise mocks cannot establish scientific correctness. Unless a row states a stricter condition, the numerical and resource contracts in Sections 3, 5 and 11 apply. A row is complete only when its required deliverables actually work, acceptance evidence is observed and any nonapplicability explicitly justified; no placeholder or skipped hard gate.

### Campaign A — Graph kernel, interchange and provenance

Initial release. Exit requires all five listed packages and branch-compatible evidence; no blanket claim from a single passing smoke test.

#### A1 — Repository and immutable scientific types

- **Dependencies:** none.
- **Implementation requirements:** Create package, pyproject, typed errors, versioned schemas, canonical exact-int/float representations and bounded metadata. Establish branch checkpoint, inspect repository/license before mutation, install reproducible CPU dependencies and implement doctor.
- **Deliverables:** model/, capabilities.py, schemas/graph-v1.json, pyproject, dependency and decision ledger.
- **Measurable acceptance:** Round-trip graph containing isolated node, Unicode IDs, cost 0 and integer 9007199254740993 exactly; reject nonfinite, dangling and duplicate IDs, unsafe coercion and unsupported schema. Installed core imports with network blocked; schema and Python validation agree on fixture corpus.

#### A2 — Graph invariants and immutable edit transactions

- **Dependencies:** A1.
- **Implementation requirements:** Implement four graph kinds, explicit multiplicity/loop policy, stable edge IDs and canonical graph hashing; maintain indexed adjacency and node/edge tables. Stage edits on copy; reject stale expected hash, conflicting changes and unauthorized cascade. Separate layout from scientific graph.
- **Deliverables:** model/graph.py, model/revision.py, invariant and property fixtures.
- **Measurable acceptance:** Permutation of node/edge records preserves hash and original undirected endpoint reversal preserves hash; changing cost/identity changes hash; malformed edit leaves original hash and graph untouched. Test parallel loops, zero edges, duplicate IDs and 100 randomized valid/invalid edits.

#### A3 — Safe local graph import/export

- **Dependencies:** A1,A2.
- **Implementation requirements:** Implement strict graph JSON, CSV node/edge mappings with explicit graph kind, types/units and null markers, and bounded GraphML subset using secure parser. Preserve raw input hash, transformation and stable IDs; never infer a vertex from unknown endpoint when node table is declared. Provide import preview with row-level diagnostics and atomic commit.
- **Deliverables:** io/json_graph.py, csv_graph.py, graphml.py, import mapping schema, CLI import.
- **Measurable acceptance:** Round-trip isolated nodes, unicode, multigraph and zero/missing attributes; unsupported nested graph, mixed direction or unsafe XML fails without partial graph. Test 1,000-row mapping, quoted commas, duplicate columns, DTD, oversized input and explicit node discovery when no node table.

#### A4 — Project store, revisions and result evidence

- **Dependencies:** A2,A3.
- **Implementation requirements:** Implement immutable graph blobs, project manifest, expected-parent commits, run artifacts and safe relative paths. Distinguish semantic graph hash, import raw hash and scene hash; append run record for success, failure and cancellation. Migration copies and validates, no blind downgrade.
- **Deliverables:** io/project.py, io/migrate.py, run/project schemas, recovery fixture.
- **Measurable acceptance:** Fault inject between blob write and manifest commit; old revision remains openable, orphan only garbage collectible explicitly. Reject symlink escape, traversal, case collisions and malformed archive. Reopen exact IDs and old results after edit; stale run retains original graph hash.

#### A5 — Provider registry and reusable SDK foundation

- **Dependencies:** A1,A2,A4.
- **Implementation requirements:** Define MethodRequest/GraphResult, outcome/evidence enums, capability predicates, budget, provenance, method options; adapt NetworkX with controlled ordering and no silent defaults. Build SDK pure entry points and CLI validation/method discovery. Record dependency versions and warnings, separate unsupported from runtime errors.
- **Deliverables:** sdk.py, providers/networkx.py, methods registry, CLI doctor/methods, contract tests.
- **Measurable acceptance:** All four graph kinds discover only compatible methods; explicit missing weight or absent backend yields unsupported/validation error, no fallback. SDK avoids mutation/global RNG changes and web import; CLI JSON parses strictly and exits documented codes. Compare canonical graph to adapter graph counts and edge IDs.

### Campaign B — Foundational graph algorithms

Initial release. Exit requires all five listed packages and branch-compatible evidence; no blanket claim from a single passing smoke test.

#### B1 — Deterministic traversal and reachability

- **Dependencies:** A2,A5.
- **Implementation requirements:** Implement iterative BFS and DFS over stable adjacency with source selection, parent edge, distances/discovery/finish, bounded trace capture. Include isolated nodes and multigraph edge identity, handle zero-length path. Separate traversal from weighted optimization and preserve direction.
- **Deliverables:** algorithms/traversal.py, trace schema, reference BFS/DFS tests.
- **Measurable acceptance:** Path graph P4 gives BFS distances 0,1,2,3, directed reverse unreachable, disconnected isolate not visited. Check tree parent edge exists and each discovered node once, order invariant under shuffled records. Trace replay produces returned tree; tiny exhaustive reachability differential across all 4-node loopless digraphs in bounded test lane.

#### B2 — Nonnegative weighted shortest-path laboratory

- **Dependencies:** A5,B1.
- **Implementation requirements:** Implement Dijkstra with stable tie policy, exact integer path arithmetic and float finite checks, edge-resolved witness, optional target or full source, instrumented trace for actual operations. Explicit weight field, zero edges allowed and strict improvement only; support multi edges via IDs. Compare provider outputs by distance/witness rather than tie identity.
- **Deliverables:** algorithms/paths.py, verification/path.py, shortest path demos.
- **Measurable acceptance:** Fixture a→b=0,b→c=2,a→c=5 returns 2, verify path sum and labels; zero cycle terminates without cyclic predecessor; negative edge rejects. Test >2^53 integer distance, max finite overflow, ties and unreachable. Compare 100 seeded small graphs to independent Floyd oracle; no fake relaxation trace.

#### B3 — Signed paths and target-specific negative cycles

- **Dependencies:** B2.
- **Implementation requirements:** Implement Bellman–Ford on directed graphs with finite signed weights; after n−1 rounds propagate affected set from relaxable edges, distinguish unrelated negative cycles and targets not downstream. Provide cycle witness only if verifiable, keep trace budget and numeric errors separate.
- **Deliverables:** algorithms/signed_paths.py, negative cycle fixtures, verifier.
- **Measurable acceptance:** s→a=1,a→b=−3,b→a=1,b→t=1 marks t affected; separate s→z=4 finite, isolated cycle irrelevant, unreachable nodes null. Negative edge acyclic yields valid finite witness. Test source==target affected vs finite, self-loop in directed multi, overflow and insertion-order independence against tiny exhaustive oracles.

#### B4 — Connectivity, bridges and DAG analysis

- **Dependencies:** A5,B1.
- **Implementation requirements:** Implement undirected components, directed weak/strong components, SCC condensation, deterministic topological order, cycle diagnostic, bridges/articulation on declared simple domain. Return partitions/edge mapping and graph summary, no direction coercion. Include isolated and empty graphs with defined output.
- **Deliverables:** algorithms/structure.py, verification/partition.py, SCC and DAG projects.
- **Measurable acceptance:** Two directed SCCs plus isolate yield three SCCs and acyclic condensation; DAG order obeys every edge; directed cycle returns no order. Path P4 bridges all three, articulation two internal nodes. Independently compare component partition via reachability and bridges via edge deletion on 100 small graphs.

#### B5 — Spanning forest and exact integer maximum flow

- **Dependencies:** A5,B4.
- **Implementation requirements:** Wrap or implement deterministic Kruskal and verified max-flow provider for supported graph kinds, original-edge flow and min-cut witness. Reject ambiguous capacities, source=sink, negative capacity and missing fields; support antiparallel directed arcs by checking per-edge net balances. Provide final flow/cut, no fabricated augmenting trace.
- **Deliverables:** algorithms/spanning.py, flow.py, verification/forest.py, flow.py, two demos.
- **Measurable acceptance:** Disconnected forest covers each component with n−k edges and verified cycle property; negative costs accepted. Fixture flow 5 with independently enumerated cut capacity 5; reject altered flow and cut; test 0-capacity, opposite arcs, unreachable sink, tied MST costs. Exhaustively enumerate small spanning subsets and cuts against backend.

### Campaign C — Network metrics, communities and experiments

Initial release. Exit requires all five listed packages and branch-compatible evidence; no blanket claim from a single passing smoke test.

#### C1 — Node and graph descriptive metrics

- **Dependencies:** A5,B4.
- **Implementation requirements:** Implement in/out-degree, strength, density, component sizes, degree distribution, undirected clustering/transitivity and assortativity with stated conventions. Use typed result table with null reasons and graph kind. Preserve original metric weights/units and avoid excluding isolated nodes.
- **Deliverables:** algorithms/metrics.py, metric schemas, P4/star/triangle examples.
- **Measurable acceptance:** P4 degrees [1,2,2,1], density .5, triangle clustering 1; star leaves clustering 0, regular graph assortativity undefined; singleton density null. Hand-count triangles/triples on all simple undirected graphs up to 5 nodes in slow oracle lane; reject invalid weight semantics and normalize multi only where declared.

#### C2 — Centrality and PageRank

- **Dependencies:** B1,B2,C1.
- **Implementation requirements:** Implement outward unweighted WF closeness, harmonic and unweighted normalized betweenness; positive weighted variants only if independently qualified. PageRank nonnegative strength, uniform personalization initial, dangling rows, alpha and residual control. Store exact vs numerical claim, convergence diagnostics.
- **Deliverables:** algorithms/centrality.py, verification/pagerank.py, centrality demos.
- **Measurable acceptance:** P3 center normalized betweenness 1 and leaf WF closeness 2/3; directed path outward differs from incoming. 3-cycle PageRank uniform, alpha=0 uniform, isolate dangling mass conserved. Check L1 residual, nonconvergence status, zero/negative strength behavior, weighted zero betweenness rejection, and analytic dense solve parity.
#### C3 — Community analysis and reproducible partitions

- **Dependencies:** C1,A5.
- **Implementation requirements:** Implement seeded Louvain and greedy modularity on undirected simple graph with nonnegative strengths; independently recompute modularity from membership, gamma, total strength. Canonicalize partition labels and preserve zero-degree nodes. Explicit zero-total-weight handling and heuristic evidence status.
- **Deliverables:** algorithms/community.py, verification/modularity.py, clique example.
- **Measurable acceptance:** Two disconnected triangles give natural two-way Q=.5 at gamma=1; check any returned partition covers all vertices once and reported Q agrees with independent formula. Same lock/seed yields same co-membership; relabeled partition score unchanged. Reject signed strength and invalid gamma; no proof of global optimum inferred.

#### C4 — Graph generators and seeded ensembles

- **Dependencies:** A5,C1.
- **Implementation requirements:** Implement ER G(n,p), BA with explicit star seed, WS with even k and bounded n; seeded local streams, family parameters and metadata, caps before O(n²) candidate enumeration. Include graph comparison and replicate metric computation. Preserve graph generation seeds independent from algorithm seed.
- **Deliverables:** algorithms/generators.py, generator schemas, experiment seed helper, demos.
- **Measurable acceptance:** ER p=0/1 exact empty/complete, BA n=8,m=2 returns 12 edges, WS n=10,k=4 returns 20 edges. No self-loops or duplicates; same config/seed/hash repeat; global RNG unchanged. Monte Carlo expectation tests use predeclared large tolerance/seed and not equality of one draw; input bounds reject invalid n,p,m,k.

#### C5 — Network experiment and comparison engine

- **Dependencies:** A4,B5,C2,C3,C4.
- **Implementation requirements:** Create parameter sweeps, paired method comparison, replicate metrics, failure and seed tracking, typed outputs and bounded worker-neutral execution. Report counts and raw observations; no inferential claim about dependent nodes. Store run identity by graph/config hash and preserve all results, including undefined metrics.
- **Deliverables:** experiments/sweep.py, comparison.py, experiment schema, CLI experiment.
- **Measurable acceptance:** Run 3 p values × 4 seeds with deterministic 12 trial records, including failed fixture; reorder completion yields same seed/run mapping. Compare two Dijkstra inputs only with equal graph/view hashes. Cancellation or budget truncates with explicit remaining count; no silent drop or duplicate results on replay.

### Campaign D — Temporal snapshots, jobs and rendering core

Initial release. Exit requires all five listed packages and branch-compatible evidence; no blanket claim from a single passing smoke test.

#### D1 — Temporal event model and snapshot replay

- **Dependencies:** A2,A4.
- **Implementation requirements:** Implement ordered event schema, add/remove node/edge, attribute updates with old value and expected hash, transaction groups and checkpoints. Support precise tick/sequence boundary; enforce incident removal or explicit cascade. Snapshot retrieval by tick, immutable history and semantic diffs.
- **Deliverables:** model/events.py, experiments/replay.py, event schema, timeline fixture.
- **Measurable acceptance:** Replay add/edit/remove yields expected hashes and counts; out-of-order, duplicate ID or mismatched old value rejected without partial group. Tick 10 before/after states distinct; random valid replay equals independently recomputed snapshots. Unknown future event kind fails closed.

#### D2 — Dynamic shortest-path and metric experiments

- **Dependencies:** D1,B2,B3,C2,C5.
- **Implementation requirements:** Build fresh recomputation reference on each graph revision, identical query trace and status sequence, cache keyed by immutable hash/method/options only. Compare before/after distance, path, components and PageRank; preserve original per-event cost and query cost. No claim of incremental acceleration.
- **Deliverables:** experiments/dynamic.py, replay CLI, dynamic graph examples.
- **Measurable acceptance:** Initial 0+2 path distance 2, update first cost to 6 changes best distance to direct 5, deletion changes reachability as expected. Test update unrelated to source, weight increase/decrease, edge insertion/deletion and stale-cache witness; same trace replay deterministic. Differential fresh oracle every operation.

#### D3 — Bounded worker lifecycle and cancellation

- **Dependencies:** A4,A5,C5,D2.
- **Implementation requirements:** Implement cross-platform spawn jobs, bounded queues, resource preflight, progress counters for real work, cooperative cancel and terminate fallback. Commit completed result only when manifest and checks valid; worker failures preserve reason, restart recovers incomplete state. Avoid orphan processes and unbounded trace memory.
- **Deliverables:** experiments/jobs.py, server/job adapter, lifecycle tests.
- **Measurable acceptance:** Run concurrent requests within cap; reject overload; cancel a deliberately long job and confirm child joined and no completed result published. Simulate worker exception, timeout and server restart; jobs resolve terminal state, temp files cleaned, previous project intact. Verify Windows spawn without fork assumptions.

#### D4 — Deterministic layout and scene data

- **Dependencies:** A2,A5,C2,C3,D1.
- **Implementation requirements:** Implement circular, seeded spring, hierarchical DAG and bipartite layouts, pinned coordinates, aspect transform, parallel-edge and loop geometry, typed scene layers and style maps. Preserve layout independently of graph hash; reject geographic coordinate inference. Data selection IDs shared across renderers.
- **Deliverables:** render/layout.py, scene.py, styles.py, scene schema.
- **Measurable acceptance:** All nodes positioned finite, singleton/empty safe, equal seed and pinned coords reproducible on same lock; DAG arcs respect layer order, bipartite edges across declared sides. Parallel edge curves distinguish IDs, arrows clip to node boundaries. Graph hash unchanged by layout edit; node area mapping independently checked.

#### D5 — Headless scientific figures and data exchange

- **Dependencies:** A4,C5,D2,D4.
- **Implementation requirements:** Implement SVG and PNG graph/metric plots from common scene, CSV/JSON/NPZ export, hashes and manifest; neutral exchange v1 includes graph, provenance, layout and result. Explicit range, units, labels, missing reasons and graph kind; escape text, no external URLs or script in SVG.
- **Deliverables:** render/static.py, plots.py, io/exchange.py, CLI render/exchange.
- **Measurable acceptance:** Render same graph in light/dark/print at 1280×720 and 1920×1080; check actual SVG element geometry/labels and PNG dimensions. Reimport exchange preserving graph hash, exact int and null reasons; corrupted file rejected. Ensure no NaN JSON or injected markup, no omitted edge data after visual filtering.

### Campaign E — Interactive graph workstation and publishing

Initial release. Exit requires all five listed packages and branch-compatible evidence; no blanket claim from a single passing smoke test.

#### E1 — Local API and application navigation

- **Dependencies:** A4,A5,D3,D5.
- **Implementation requirements:** Implement loopback FastAPI routes, local assets, project selector, gallery, capability panel, job progress and validation errors. Guard workspace root, host/origin, CSRF mutation and content types. Serve on configurable port; no sibling server dependency, no runtime CDN.
- **Deliverables:** server/app.py, web/index.html, app.js, styles.css, OpenAPI contract.
- **Measurable acceptance:** Browser opens sample offline, creates project, runs path, displays exact result via API; stale expected hash conflict and unsupported method diagnostics. Host/origin/path traversal tests; API contract parity and launch from installed wheel. UI calls same SDK path, no JS algorithm duplication.

#### E2 — Interactive graph editor and linked inspectors

- **Dependencies:** D4,E1.
- **Implementation requirements:** Vendor Cytoscape.js; preset layout, zoom/pan, fit/search, node/edge selection and inspector, create/edit/delete transactions, confirmation of cascade and revision navigation. Linked node/edge table, adjacency view and filters with visible vs total counts. Use safe DOM text and keyboard controls.
- **Deliverables:** web/graph.js, edit.js, tables.js, interaction tests.
- **Measurable acceptance:** Edit edge cost to zero, save and reopen, reject stale duplicate edge, undo to prior revision and select old run. Select one of parallel edges by exact ID and inspect loop; filter view never changes graph hash. Keyboard/tab selection, resize, 2k-node preview cap and explicit truncation counts.

#### E3 — Analysis panels and comparative views

- **Dependencies:** C5,D2,D5,E2.
- **Implementation requirements:** Build method picker with applicability, query form, result/certificate inspector, degree/centrality/community/flow plots, fixed-layout side-by-side runs, semantic diff and experiment tables. Show missing/undefined and heuristic labels; render only current or explicitly pinned result.
- **Deliverables:** web/analysis.js, charts.js, comparison.js, result UI tests.
- **Measurable acceptance:** Complete BFS/Dijkstra, flow, PageRank and community workflows from browser; verify displayed numeric values from SDK result, different graph hash clearly marked, missing density not rendered zero. Compare path changes with same position map; verify cut vs capacity legend and no stale asynchronous overwrite.

#### E4 — Trace player, timeline and offline video

- **Dependencies:** D2,D4,D5,E3.
- **Implementation requirements:** Implement frame-indexed trace playback and temporal snapshots, user keyframes for camera/layers/annotations, interpolation of positions only. Export numbered PNG frames and optional FFmpeg/ffprobe MP4; differentiate actual trace and result reveal. Keep graph changes at event boundaries and manifest frame hashes.
- **Deliverables:** render/timeline.py, animation.py, video.py, web/timeline.js, animation CLI.
- **Measurable acceptance:** Render 60 frames at 30 fps from real BFS trace, scrub frame 0/last and event boundary match replay. Missing FFmpeg produces actionable warning and complete frames; when present verify 60 frames, 2s nominal within frame tolerance and correct dimensions. Cancellation leaves incomplete manifest, no partial MP4 marked complete.

#### E5 — Curated experiments and scientific visual polish

- **Dependencies:** E2,E3,E4.
- **Implementation requirements:** Ship minimum 16 editable examples from Section 7, expected outcomes, tutorials and theme presets. Improve label collision handling, direction, edge width, color/shape legends, print and dark readability; document layout not scientific location. Produce actual engine contact sheet and figures, not mockups.
- **Deliverables:** examples/, docs/gallery/, visual tests, sample tutorial.
- **Measurable acceptance:** All 16 examples load, execute applicable method, save editable copy and export figure; 4 representative scenes in 3 themes and 2 sizes visually inspected for clipping/readability and null/zero handling. Browser keyboard and mobile-width fallback inspector usable; no remote assets. Demo expectation tests exact or numerical as specified.

### Campaign F — Initial release qualification

Initial release. Exit requires all five listed packages and branch-compatible evidence; no blanket claim from a single passing smoke test.

#### F1 — Independent oracle and adversarial qualification

- **Dependencies:** A5,B3,B5,C3,C5,D2,D3,E5.
- **Implementation requirements:** Integrate fixture registry, pure Python/exhaustive oracles, property-based tests, numeric boundary and malformed-input suite. Test production SDK paths, separate reference oracle from provider calls, persist smallest failures and repair with dependent reruns. Include graph projection loss and revision/cache attacks.
- **Deliverables:** tests/oracle/, property/, regression/, audit report.
- **Measurable acceptance:** All mandatory fixtures run and pass on both native OS CI lanes; at least 100 seeded random graphs per path/flow/partition applicable domain, exhaustive 4-node reachability and 5-node undirected triangle counts in qualification lane. Corrupted witness fails. Report actual seed/sample count, no skipped required gate.

#### F2 — Performance baseline and honest resource budgets

- **Dependencies:** D3,E5,F1.
- **Implementation requirements:** Measure import, traversal, path, metric, layout, rendering and end-to-end cold/warm runs; report graph family, n,m, weight type, seeds, versions, hardware, median/p95 and peak RSS. Compare direct NetworkX with same semantics and separately wrapper overhead; profile bottlenecks before any change.
- **Deliverables:** benchmarks/runner.py, workload registry, raw reports, resource guide.
- **Measurable acceptance:** Execute at least sparse path, ER, BA and dense-small families, 5 warmups and ≥10 measured repeats or disclosed bounded variant. Verify outputs before timing, include failures and startup separately. Proposed targets Section 11 evaluated, unmet targets explicitly recorded; no synthetic numbers or superiority claim.

#### F3 — Cross-platform install, offline and release wheel

- **Dependencies:** A4,E1,E4,F1.
- **Implementation requirements:** Create Windows PowerShell and Ubuntu shell installers/launchers, venv pinned lock, offline wheelhouse workflow and optional video detection. Package schemas/static assets/examples/license notices; verify no runtime network dependency. Documentation follows actual installed commands.
- **Deliverables:** install.ps1, install.sh, launchers, pyproject build, packaging tests.
- **Measurable acceptance:** Fresh native Windows and Ubuntu Python 3.11/3.12 install from wheelhouse, run doctor/new/run/render/serve; no Node/Blender/GPU. Wheel contains all assets and demos; run SDK from temp cwd. Missing ffmpeg static output works; offline import/runtime tested with egress disabled.

#### F4 — Documentation, provenance and operations

- **Dependencies:** E5,F1,F2,F3.
- **Implementation requirements:** Write README with actual exports, method/domain/complexity table, CLI/SDK guide, graph semantics, troubleshooting and backup/recovery. Record lock and license/SBOM, vendor Cytoscape notices, synthetic data licenses, source links. Produce AGENTS/CLAUDE instructions and honest evidence/known limitations ledger.
- **Deliverables:** README, docs/contracts.md, INSTALL, evidence ledger, SBOM, notices, agent files.
- **Measurable acceptance:** Every documented quickstart executed; every method/example and unsupported-domain reason listed; audit all shipped third-party assets and transitive lock. Figure links resolve, no fabricated screenshot/CI badge. Restore project backup and verify hash; license ambiguity blocks redistribution of affected dependency.

#### F5 — Initial release integrated gate and handoff

- **Dependencies:** A5,B5,C5,D5,E5,F1,F2,F3,F4.
- **Implementation requirements:** Run complete Windows/Ubuntu matrix on exact consolidated commit, unit/oracle/property, installed wheel, offline browser, actual visual/video artifacts and provenance. Reconcile requirement ledger and residual risk, classify release candidate vs qualified release. Keep G–L unimplemented features out of available registry.
- **Deliverables:** CI workflows, release evidence manifest, final report, successor checkpoint.
- **Measurable acceptance:** All hard A–F gates verified on candidate SHA or explicit user-approved deviation; no false PASS for missing OS/video lane (video optional but supported path tested where available). Each 30 subcampaign linked to evidence; release decision records failures and no automatic merge/tag without authority.

### Campaign G — Sparse graphs and scalable computation

Advanced expansion. Exit requires all five listed packages and branch-compatible evidence; no blanket claim from a single passing smoke test.

#### G1 — Sparse representation and graph conversion contracts

- **Dependencies:** F5,A2,B2.
- **Implementation requirements:** Build immutable CSR with sorted node-index map, explicit stored zero edges, symmetric undirected entries, safe reducers for parallel edges and capacity/weight roles. Use SciPy only on qualified domains; preserve original edge IDs for witnesses. Cap dense conversion and exact-int float risk.
- **Deliverables:** providers/sparse.py, CSR schema, mapping verifier.
- **Measurable acceptance:** Round-trip isolate, zero-weight edge, parallel projection, direction and weights; assert zero remains stored and reachable. Reject asymmetric undirected input and unsafe exact-int float cast. Compare 100 sparse graphs with canonical adjacency and reference distance; memory estimates checked before allocation.

#### G2 — All-pairs and multi-source paths

- **Dependencies:** G1,B3.
- **Implementation requirements:** Provide bounded all-pairs Floyd–Warshall and sparse repeated Dijkstra, optional Johnson signed domain with no negative cycle and checked reweighting; expose selected-source matrix and memory budget. Never conflate unreachable with zeros. Multi-source nearest distances retain source attribution and ties.
- **Deliverables:** algorithms/all_pairs.py, sparse adapter, matrix exports.
- **Measurable acceptance:** On tiny directed signed acyclic fixture compare all pairs to independent exhaustive simple paths; negative cycle returns explicit unsupported/affected contract, no bogus finite matrix. For nonnegative sparse graph compare selected rows to B2; zero edges and asymmetric caveat regressions; reject n>cap before dense allocation.

#### G3 — Spectral and large graph layout foundations

- **Dependencies:** G1,D4.
- **Implementation requirements:** Implement bounded sparse Laplacian, normalized Laplacian and eigensolver with residual/orthogonality checks; add scalable layout via sampled neighborhoods or qualified Graphviz optional DAG backend. No hidden scientific aggregation; store subset mapping and layout precision.
- **Deliverables:** algorithms/spectral.py, render/large_layout.py, provider guard.
- **Measurable acceptance:** P3 eigenvalues 0,1,3; disjoint components nullity correct for positive strengths, isolates handled. Repeated eigenvalue compare subspace/projector, residual within scale tolerance. Layout 10k node sample preserves selected IDs and displays omitted counts; Graphviz absence does not break CPU core.

#### G4 — Scalable backend comparison and feature routing

- **Dependencies:** G1,G2,G3,F2.
- **Implementation requirements:** Evaluate SciPy sparse and optional NetworKit/igraph alternatives by actual wheel/license/feature checks. Choose provider per method/domain with reproducible capability matrix; preserve exact and approximate labels and reject unsupported types. No mandatory Linux-only dependency.
- **Deliverables:** providers/registry.py, optional extras, parity suite, ADR.
- **Measurable acceptance:** At least reference and SciPy supported-path parity checked on 100 random graphs, zero edges and integer limits. Optional providers enabled only with verified license/install and method parity; missing provider clearly disabled. Record separate conversion and compute times, failure cases and no universal speedup assertion.

#### G5 — Sparse scale and visualization qualification

- **Dependencies:** G2,G3,G4.
- **Implementation requirements:** Qualify sparse algorithms at documented resource tiers; implement selected rows/columns, export compressed sparse arrays and progressive view with explicit omitted counts. Check memory/CPU caps and cancellation; preserve baseline and provider metadata.
- **Deliverables:** benchmarks/sparse.py, sparse gallery, G evidence.
- **Measurable acceptance:** Run 10k/100k and 100k/1M node/edge target workloads where memory permits, exact small parity and sampled larger spot checks against reference; actual measured timings and RSS. Large matrix never allocates dense by default; optional backend failures cannot corrupt project. Close G1–G5 evidence separately.

### Campaign H — Dynamic graph research and ADES integration

Advanced expansion. Exit requires all five listed packages and branch-compatible evidence; no blanket claim from a single passing smoke test.

#### H1 — Dynamic trace interchange and fresh baseline

- **Dependencies:** F5,D2,G1.
- **Implementation requirements:** Define ADES-compatible static directed topology, integer nonnegative cost domain, stable edge IDs, ordered update/query operations and previous-value checks. Convert only within actual provider range; freeze graph/trace hashes and B0 fresh reference. Keep unsupported topology mutations in general D2 engine.
- **Deliverables:** experiments/dynamic_trace.py, schema, trace corpus, B0 baseline.
- **Measurable acceptance:** 100 mixed query/update operations replay exactly; invalid old value, missing edge, negative cost and unsafe range fail before backend call. Compare every query to independent exact integer shortest-path oracle, including unreachable. Trace serialization round-trip and same identity across reordered storage.

#### H2 — Read-only ADES interface and conditional adapter

- **Dependencies:** H1,G4.
- **Implementation requirements:** Inspect actual pinned ADES headers, build/API, license, arithmetic, update semantics, path support and native Windows/Ubuntu feasibility. Prefer documented executable or supported public binding; if no persistent public update API exists, provide offline trace exchange plus explicit disabled runtime adapter, not mock. No sibling modification. Use isolated process, bounded calls, version hash.
- **Deliverables:** providers/ades.py, adapter capability contract, compatibility report, optional build instructions.
- **Measurable acceptance:** On qualified real backend, exact query/update parity for every operation in fixed traces, restart and stale revision rejection; verify unreachable sentinel mapping and overflow. Distance-only results labeled, independent path witness separate. If unavailable, evidence records blocked native adapter; neutral exchange passes but H2 native gate not silently closed.

#### H3 — Exact dynamic experiment comparisons

- **Dependencies:** H1,H2,F2.
- **Implementation requirements:** Implement matched B0/B1 fresh and supported ADES comparison (B2–B4 only if exposed); define online sequence, cold/warm state, update/query timing, memory, admission policy and restart. Preserve failed experiments, no replay of unseen future operations to adaptive method.
- **Deliverables:** experiments/dynamic_benchmark.py, raw trace evidence, comparison UI.
- **Measurable acceptance:** For fixed seeds and query mix, same distance/status on each operation required before timing; intentionally stale state detected. Timing includes adapter/initialization separately and all update cost, no hidden warmup data. If ADES unavailable, B0/B1 and trace export still run; mark external comparisons unverified.

#### H4 — Dynamic robustness and topology-aware invalidation

- **Dependencies:** H1,D2,G1.
- **Implementation requirements:** Build controlled cache invalidation for graph-level metrics and queries, graph deletion/insert experiments, connectedness and targeted/random removal. Fresh recomputation default; optional incremental algorithm only after independent exact invariant tests. Track removal policy and ties, disconnected baseline and normalization.
- **Deliverables:** experiments/robustness.py, invalidation tests, resilience demo.
- **Measurable acceptance:** Bridge deletion splits components exactly, removing isolate doesn't change other connectivity, targeted vs random sequence reproducible. Compare cached versus fresh every update across 200 traces; no stale results under same display name/different graph hash. Distinguish giant-component fraction denominator original vs remaining.

#### H5 — Dynamic research workstation and qualification

- **Dependencies:** H2,H3,H4,E4.
- **Implementation requirements:** Expose trace builder/editor, update/query timeline, distance and latency charts, graph-change highlighting and evidence export. Mark real backend availability, distance witness origin, cache decisions and invalidations. Export raw trace compatible with ADES experiments when supported.
- **Deliverables:** web/dynamic.js, dynamic gallery, H evidence manifest.
- **Measurable acceptance:** Replay a 100-op trace, inspect arbitrary tick, compare every response and export data+video. Unavailable ADES option disabled, no fabricated latency series. Verify worker cancellation/restart and repeated query exactness; native H2/H3 blockers remain visible, H release conditional on actual required evidence.

### Campaign I — Advanced network science

Advanced expansion. Exit requires all five listed packages and branch-compatible evidence; no blanket claim from a single passing smoke test.

#### I1 — Advanced community evaluation

- **Dependencies:** C3,G3,G4.
- **Implementation requirements:** Implement modularity resolution sweeps, seed ensembles, stability by co-membership/adjusted Rand and optional Leiden only after license/backend qualification. Provide baseline partition and objective score; label heuristic and sensitivity, no ground-truth assumption.
- **Deliverables:** algorithms/advanced_community.py, experiments/stability.py, community comparison.
- **Measurable acceptance:** Two cliques weakly linked: partitions valid and Q independently verified across 5 seeds × 3 gamma values; relabeling leaves ARI 1. Edgeless and all-zero-strength cases undefined Q, no fake optimum. Optional Leiden unavailable clearly reported; no unjustified superiority claim.

#### I2 — Spectral clustering and graph embeddings

- **Dependencies:** G3,I1.
- **Implementation requirements:** Implement k-way spectral clustering using qualified eigensolver and seeded CPU k-means; explicit isolate/zero degree policy, dimensions, normalized or unnormalized Laplacian, residual and degeneracy checks. Provide 2D embedding visualization and partition comparison, no GNN training.
- **Deliverables:** algorithms/spectral_cluster.py, embedding scene, test fixtures.
- **Measurable acceptance:** Disconnected two positive components can be separated with k=2, compare membership not label; degenerate eigenvalues tested by subspace check. Reject k>eligible n, negative strengths and nonconvergent eigenvectors. Expose actual residual and seed, embedding not geographic distance.

#### I3 — Advanced centrality and sampling

- **Dependencies:** C2,G2,G4.
- **Implementation requirements:** Provide weighted positive-cost centralities, sampled betweenness with explicit source sample and estimator, personalized PageRank and HITS with numerical convergence/degeneracy diagnostics. Bound O(nm) and expose sampling limitations; no made-up uncertainty intervals.
- **Deliverables:** algorithms/advanced_metrics.py, sampled fixtures, metric comparison.
- **Measurable acceptance:** Weighted triangle with unequal costs matches independent all-simple-path enumeration; zero-weight betweenness rejects. PageRank alpha=0 equals declared personalization, dangling rule verified; sample all sources equals exact within tolerance. HITS on trivial bipartite example residual checked, nonunique result caveat.

#### I4 — Network science, diffusion and null experiments

- **Dependencies:** C4,C5,H4,I3.
- **Implementation requirements:** Implement bounded independent-cascade diffusion with explicit probabilities, synchronous discrete time, seed initial active set, no reinfection and isolated random streams. Add degree-preserving simple-graph double-edge swap null model with bounded attempts, label not uniform sampler; compare degree, clustering and reachability.
- **Deliverables:** experiments/diffusion.py, null_model.py, network science demos.
- **Measurable acceptance:** p=0 remains seeds, p=1 reaches all directed-reachable nodes; deterministic graph/seed repeat, no duplicate activation. Edge-swap preserves degree sequence, no loops/duplicates, accepted/attempted swaps recorded; stalled swaps visible. Replicate-level raw outcomes and dependence caveat included.

#### I5 — Network analytics research reports

- **Dependencies:** I1,I2,I3,I4,E5.
- **Implementation requirements:** Combine metric families, community stability, null experiments and diffusion into editable dashboard and publication report. Link graph construction/projection, seed, sample and denominator; export underlying tables for AetherStatistics rather than inferential engine duplication.
- **Deliverables:** web/network_lab.js, reports/, research examples, I gate.
- **Measurable acceptance:** At least 4 reproducible experiments export results and accessible figures; compare methods with identical graph hashes, same scale, no mislabeled heuristic or causal claim. Run tests across disconnected/degenerate data and approximation status; all I subcampaign evidence linked.

### Campaign J — Combinatorial graph optimization

Advanced expansion. Exit requires all five listed packages and branch-compatible evidence; no blanket claim from a single passing smoke test.

#### J1 — Matching, bipartite assignment and covers

- **Dependencies:** B5,G4.
- **Implementation requirements:** Implement maximum-cardinality bipartite matching on validated partition and min vertex cover witness via alternating reachability, weighted bipartite assignment with finite cost and explicit unmatched policy. Use established backend, stable edge mapping and independent constraints.
- **Deliverables:** algorithms/matching.py, verification/matching.py, assignment demo.
- **Measurable acceptance:** K2,3 max matching size 2, min cover size 2; verify no repeated endpoints and every edge covered. Tiny weighted assignment compare exhaustive permutations; infeasible full matching explicit. Reject invalid bipartition, direction and ambiguous parallel edges; isolated nodes preserved.

#### J2 — Min-cost flow and network transportation

- **Dependencies:** B5,G1,J1.
- **Implementation requirements:** Add finite integer capacities/costs and node supply/demand (sum zero), explicit sign convention supply = net outflow, adapter mapping to provider demand. Check capacity, balances, exact cost, residual negative cycles or dual evidence. No implicit infinite bounds.
- **Deliverables:** algorithms/min_cost_flow.py, verifier, transport example.
- **Measurable acceptance:** Two routes supply 3 with cheaper capacity 2, expensive capacity 3, costs 1 and 4: optimal allocation 2+1 cost 6. Exhaustively enumerate tiny flows; altered balance/cost witness rejected. Negative finite-cost cycle handled within capacity; infeasible supply and overflow checked.

#### J3 — Advanced combinatorial graph optimization

- **Dependencies:** J1,J2,B4.
- **Implementation requirements:** Provide exact small vertex-cover/independent-set enumeration with cap, heuristic greedy cover with certified feasibility and 2-approx only for unweighted maximal matching construction; directed arborescence optional after validated domain. Add bounded k-shortest simple paths with explicit tie/uniqueness and no negative costs.
- **Deliverables:** algorithms/combinatorial.py, exact tiny oracle, optimization demos.
- **Measurable acceptance:** Triangle min cover 2, independent set 1, verify complement and cover; heuristic never advertised optimal. k paths on diamond unique simple witnesses ordered nondecreasing cost, count <=k and no hidden duplicates. Reject exponential workload beyond cap; arborescence not advertised unless implemented/qualified.

#### J4 — AetherOptimization model bridge

- **Dependencies:** J1,J2,J3,A4.
- **Implementation requirements:** Map selected graph problems to finite LP/MILP exchange with edge decision IDs, capacity/flow conservation, objective and units. Import solver result as candidate, validate original graph constraints and objective, preserve solver claim evidence. No mandatory sibling dependency or implicit arbitrary code.
- **Deliverables:** io/optimization_exchange.py, model fixtures, native adapter if available.
- **Measurable acceptance:** Flow/assignment model exported, independent tiny enumeration verifies optimum and imported feasible vector; corrupt edge mapping, fractional integer decision, stale model hash and wrong objective rejected. Native integration against pinned actual API only after read-only inspection; fixture parity not native claim.

#### J5 — Optimization visual lab and gate

- **Dependencies:** J1,J2,J3,J4,E3.
- **Implementation requirements:** Build matching/cover/flow allocation views with capacities, original edge identity, feasible/infeasible candidates, cost and objective status. Compare graph-native and model solver results using same constraints. Export model, result, witness and report.
- **Deliverables:** web/optimization.js, examples/optimization/, J evidence.
- **Measurable acceptance:** Solve editable assignment and transport examples, validate all displayed balances and costs; infeasible input shown with reason, no zero allocation fabricated. Render witness in SVG/PNG and data; comparison refuses different graph/model hash. Native adapter limitations explicit; J gates traced to actual artifacts.

### Campaign K — Temporal and multilayer network science

Advanced expansion. Exit requires all five listed packages and branch-compatible evidence; no blanket claim from a single passing smoke test.

#### K1 — Temporal interval graph and earliest arrival

- **Dependencies:** D1,H1,G1.
- **Implementation requirements:** Implement contacts and half-open intervals with positive traversal tick duration, wait allowed as explicit mode, ordered temporal query and earliest arrival via time-aware priority/search. Preserve event IDs, departure/arrival and static vs temporal distinction. Reject unsupported zero-duration same-tick semantics.
- **Deliverables:** model/temporal.py, algorithms/temporal_paths.py, temporal schema.
- **Measurable acceptance:** s→a active [1,4), duration 1; a→t [5,8), duration 2, departure 0 gives arrival 7 with waits; reversed time order unreachable. Compare tiny time-expanded graph oracle, boundary arrival at end valid, departure=end invalid. Negative/zero duration rejected, disconnected cases null.

#### K2 — Temporal metrics and windowed analysis

- **Dependencies:** K1,C2,C5.
- **Implementation requirements:** Implement snapshot/window edge aggregation with explicit count/duration/strength reducer and unit, degree/activity over time, components and PageRank per snapshot, temporal reachability counts bounded. No automatic mixing between contact counts and costs; record window conventions.
- **Deliverables:** experiments/temporal_metrics.py, window schema, time-series exports.
- **Measurable acceptance:** Known interval event counts and durations across adjacent half-open windows match hand calculation, no double count at boundary. Compare snapshot metric to static core; empty windows preserved with null reason where appropriate. Different reducers change derived-view hash; verify overlap semantics and query budget.

#### K3 — Multilayer and multiplex network model

- **Dependencies:** K1,G1,I1.
- **Implementation requirements:** Add layer-qualified identities, intra/interlayer edge types and explicit coupling weights, view/filter and supra-adjacency with preserved mapping. Support selected static algorithms on explicit layer or supra graph only, not silently collapse unlike roles. Temporal layers separate from intervals.
- **Deliverables:** model/multilayer.py, io/layers.py, supra fixtures.
- **Measurable acceptance:** Same base node ID in two layers remains two distinct vertices; absent coupling produces disconnected supra components, positive explicit coupling connects. Round-trip layer attributes, mapping and units; reject ambiguous collapse and mismatched weight roles. Verify zero-coupling spectral behavior on tiny graph.

#### K4 — Temporal and multilayer visualization studio

- **Dependencies:** K2,K3,E4.
- **Implementation requirements:** Implement layer small multiples, coordinated selection, timeline, contact arcs and earliest-arrival itinerary with waits, temporal metrics and explicit aggregation legend. Snapshot animation displays exact boundary events, visual ghosts inactive. Export series and layered graph scenes.
- **Deliverables:** web/temporal.js, render/layers.py, temporal examples.
- **Measurable acceptance:** Scrub before/after event and check graph membership/metric, render temporal path with waiting interval not movement. Compare two layers without merging identities; keyboard selection and print legend. Export 60-frame timeline and CSV timestamps with exact event IDs; no interpolated topology.

#### K5 — Temporal research verification and exchange

- **Dependencies:** K1,K2,K3,K4,H5.
- **Implementation requirements:** Qualify temporal paths via independent time-expanded oracle and multilayer mappings via tiny exhaustive cases, export interval/event/layer schema plus data to planned Bio/Economics/Atlas. Record semantic restrictions and scale budgets. Native adapters separately qualified only on actual schema.
- **Deliverables:** tests/oracle/temporal/, exchange fixtures, K evidence.
- **Measurable acceptance:** At least 100 seeded small temporal traces compare earliest arrival, waiting and unreachable status; invalid interval/order rejected. Layer projection hash and edge identities survive interchange; corrupt event reference rejected. Actual UI/video artifacts inspected; unsupported temporal domains explicitly disabled.

### Campaign L — Ecosystem interoperability and advanced qualification

Advanced expansion. Exit requires all five listed packages and branch-compatible evidence; no blanket claim from a single passing smoke test.

#### L1 — Ecosystem integration and provenance adapters

- **Dependencies:** F5,G5,H5,I5,J5,K5.
- **Implementation requirements:** Inspect actual sibling revisions; implement neutral adapters for Grid CSV, MathStudio scenes, Atlas sourced CRS84 nodes/edges, Scholar evidence links and Optimization model exchange. Keep package optional and no sibling writes. Compare source hashes and preserve semantics, units and direction; avoid geographic inference.
- **Deliverables:** io/adapters/, integration matrix, contract fixtures.
- **Measurable acceptance:** Neutral round-trip for every named exchange type; source revision and hashes preserved. Atlas abstract coordinates rejected as geographic, missing route polyline not inferred. Native parity only for observed pinned compatible API; unavailable project listed blocked with no claim of integration. No reverse modification.

#### L2 — Optional acceleration and memory-aware execution

- **Dependencies:** G5,H4,F2.
- **Implementation requirements:** Profile real workloads; consider optimized CSR, optional compiled/GPU providers only where benefit and semantics demonstrated. CPU reference always available; explicit precision, transfer cost and device capability. Do not convert exact integers unsafely or require CUDA on Windows. Implement chunking and memory preflight.
- **Deliverables:** providers/acceleration.py, benchmark and parity suite, ADR.
- **Measurable acceptance:** Run CPU reference and candidate on equal graph/weight domain, compare exact distance/witness or numeric tolerances. Measure transfer, setup and memory separately; unsupported GPU disabled without runtime failure. No performance claim without observed repetitions; reject acceleration that fails parity or license/portability.

#### L3 — Research benchmark laboratory and reproducibility

- **Dependencies:** G5,H3,I5,J5,K5,L2.
- **Implementation requirements:** Create dataset registry (synthetic and licensed external), experiment manifests, repeatable seed/workload traces, baseline and candidate comparisons, machine-readable raw reports and checksums. Include sparse, dense, skewed degree, dynamic and temporal cases, negative results and resource limits.
- **Deliverables:** benchmarks/research/, dataset manifests, reproducibility docs.
- **Measurable acceptance:** Rerun fixture report with same data/seed, verify identical exact scientific results and full raw timing records. No fetching by default, dataset rights/hash verified, failed runs retained. Compare equivalent backend semantics, disclose preprocessing and hardware; independent oracle sample validates larger cases.

#### L4 — Advanced operations, extensibility and evidence audit
- **Dependencies:** L1,L2,L3.
- **Implementation requirements:** Stabilize public method registry, schema compatibility/migration, optional provider registration from trusted installed package only, API/CLI/SDK docs and backup recovery. Add license/SBOM audit for all optional extras and known-risk ledger. No untrusted plugin auto-execution.
- **Deliverables:** docs/advanced/, compatibility tests, migration and license manifest.
- **Measurable acceptance:** Read previous v1 project without mutation, explicit copy migration preserves graph hash and old result evidence; unknown major reject. Offline install per qualified extras, unavailable methods visible. Audit every dependency/source/dataset, no unauthorized license blending. Falsify stale/corrupt archives and crash recovery.

#### L5 — Advanced release and final research handoff

- **Dependencies:** L1,L2,L3,L4,G5,H5,I5,J5,K5.
- **Implementation requirements:** Run complete qualified advanced matrix and initial regression; separate native integrations and optional provider evidence, document open gates/disabled features. Produce actual gallery and final requirement/evidence ledger, branch-specific checkpoint and next actions. No broad SOTA or production claims without independent evidence.
- **Deliverables:** CI matrix, release manifest, final audit, successor checkpoint.
- **Measurable acceptance:** All 60 subcampaigns reconciled individually; required supported features pass on exact candidate revision native Windows/Ubuntu, optional external/GPU gate status explicit with applicability rationale. Any unverified required native adapter keeps corresponding claim open; no silently waived gates. Preserve all prior evidence and authority boundaries.

## 9. Execution sequence, dependency management and evidence gates

Initial critical path: A1→A2→A3→A4→A5, then B1–B5 and C1–C5; implement D1–D5 against tested core, E1–E5 after render/worker surfaces, F1–F5 after user workflows work. Parallel work is possible only across independent branches of the dependency graph with contract tests; no duplicated graph model. G–L start at the qualified initial release. G enables sparse, H dynamic, I scientific analytics, J optimization, K temporal/multilayer, L integration and qualification. Do not treat calendar time as a gate. Core-code-first means test model and algorithms before polish, not omit verification or interface. When a prerequisite is blocked, work on unaffected packages without declaring the blocked dependent closed. In particular H2 may be blocked by lack of public ADES API/license/platform support: preserve neutral trace interoperability and document actual blocker; no simulated ADES API, no mandatory sibling patch. Optional features excluded from a release must be explicitly classified as unsupported/not enabled with evidence; if a hard required capability remains open, release claim stays partial.

Each package has a ledger entry `{id, requirement_refs, prerequisites, owner, implementation_paths, base_sha, head_sha, tests, commands, environment, artifact_hashes, observed_outcomes, failure_witnesses, status, next_action}`. States OPEN, IMPLEMENTED_UNVERIFIED, PARTIAL, VERIFIED, FAILED, BLOCKED, N/A with rationale. A hard criterion closes only with direct evidence from relevant revision or explicit user-accepted deviation. Tests run on actual production path. If failing, identify earliest invalid contract, preserve reproducer, fix smallest impacted surface, rerun affected tests plus independent oracle, then full required matrix. After three unchanged-cause attempts stop repeating and record blocker. No test deletion, tolerance inflation, arbitrary seed change or narrowed input to make CI green. Branch evidence must be revalidated after integration; no stale PASS. R7 sequence contract→plan→spec→implementation→integration→verify→falsify→repair/reverify→package→evidence is reserved for the implementation session. Here only contract, specification, structural audit and small reference calculations are performed. Trillion, Algorithm Foundry, Cognitive Expansion, Aether Synthesis and Assurance roles provide scoped design/review methods; no spawned independent agent, real OmO bridge or identity-independent external certification is claimed. Native reasoning fallback used; true independent numerical oracles are distinct mechanisms where indicated, not independent human reviewers.

## 10. Analytic reference solutions and executable fixtures

Use following as regression fixture identities, with concrete graph data from Section 3 and the executable harness below. The reference harness is not production software. It checks expectations in this specification using Python exact arithmetic, tiny enumeration, matrix linear solve, SciPy and NetworkX as appropriate. NetworkX-based comparisons against the same production provider are regression/differential evidence, not independent algorithm proofs. The independent small oracle is separately implemented where shown, and should be expanded during implementation. For signed paths a negative diagonal plus reachability identifies an affected target; finite distances for unaffected targets remain valid. For the flow example capacities s→a 3, s→b 2, a→b 1, a→t 2, b→t 3, flow 3/2/1/2/3 reaches cut capacity 5. For P3 Laplacian characteristic polynomial is λ(λ−1)(λ−3). For two triangles modularity is 2(3/6−(6/12)^2)=1/2. For min-cost two-route example x+y=3, 0≤x≤2, 0≤y≤3 and objective x+4y=12−3x, so x=2,y=1,cost 6. These reference answers are not values hardcoded into production algorithms.

| Fixture | Expected | Future production verification |
|---|---|---|
| R01–R04 | distance 2, unreachable isolate, self distance 0, exact 2^53+3 | Witness orientation/sum and full label validation; explicit JS-safe integer serialization |
| R05–R06 | only downstream cycle target affected; acyclic signed optimum −1 | Target-specific Bellman–Ford, unrelated cycle, negative self-loop, independent tiny reachability |
| R07–R10 | P4 BFS, bridges, articulation; three SCCs and DAG | Exhaustive tiny reachability and deletion checks |
| R11–R13 | spanning forest cost 2 with 3 edges; flow/cut 5, conservation | Exhaustive forest subset/cut, corrupted witness rejection |
| R14–R17 | degree/density, triangle clustering, P3 center 1, outward closeness 4/9 | Independent counts and direction normalization |
| R18–R20 | PageRank linear-system solution, alpha=0 uniform, Q=.5 | L1 residual and independent partition score, no fake convergence |
| R21 | ER extremes, BA=12, WS=20 | Seed/order invariance and graph distribution tests |
| R22–R23 | stored-zero shortest 2, eigenvalues 0,1,3 | Sparse parity and eigenspace residuals |
| R24–R25 | matching/cover 2, min-cost flow 6 | Witness and exact enumeration |
| R26–R28 | changed path 5, earliest arrival 7, no arrival 6 | Revision/cache and time-expanded oracle |

### 10.1 Executable reference harness

Copy into `scripts/spec_reference.py` for future implementation reference, preserve source and environment. The following code was executed in the specification environment only; actual Python target matrix 3.11/3.12 is not tested here.

```python
"""Independent small reference calculations for the handoff; not application tests."""
import itertools as it
import math, heapq, sys
import networkx as nx
import numpy as np
import scipy
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
checks=[]
def check(name, cond):
    assert bool(cond), name
    checks.append(name)
def floyd(nodes,edges):
    d={(u,v): 0 if u==v else math.inf for u in nodes for v in nodes}
    for u,v,w in edges: d[u,v]=min(d[u,v],w)
    for k in nodes:
        for i in nodes:
            for j in nodes: d[i,j]=min(d[i,j],d[i,k]+d[k,j])
    return d
V=['a','b','c','z']; E=[('a','b',0),('b','c',2),('a','c',5)]
g=nx.DiGraph();g.add_nodes_from(V);g.add_weighted_edges_from(E)
d=floyd(V,E)
check('R01 zero-weight shortest path',d['a','c']==nx.dijkstra_path_length(g,'a','c')==2)
check('R02 unreachable isolate',math.isinf(d['a','z']) and not nx.has_path(g,'a','z'))
check('R03 self distance',d['a','a']==0==nx.dijkstra_path_length(g,'a','a'))
check('R04 exact integer beyond JS range',floyd([0,1,2],[(0,1,2**53+1),(1,2,2)])[0,2]==2**53+3)
V=list('sabtzq'); E=[('s','a',1),('a','b',-3),('b','a',1),('b','t',1),('s','z',4)]
d=floyd(V,E)
affected=lambda s,t:any(d[s,k]<math.inf and d[k,k]<0 and d[k,t]<math.inf for k in V)
check('R05 target-specific negative cycle',affected('s','t') and not affected('s','z') and d['s','z']==4 and not affected('q','q'))
check('R06 signed acyclic path',floyd([0,1,2],[(0,1,-2),(1,2,1),(0,2,3)])[0,2]==-1)
p=nx.path_graph(4)
check('R07 BFS distances',[nx.shortest_path_length(p,0,i) for i in range(4)]==[0,1,2,3])
check('R08 path bridge/articulation',len(list(nx.bridges(p)))==3 and set(nx.articulation_points(p))=={1,2})
s=nx.DiGraph([(0,1),(1,0),(1,2),(2,3),(3,2)]);s.add_node(4)
check('R09 SCC partition', {frozenset(c) for c in nx.strongly_connected_components(s)}=={frozenset({0,1}),frozenset({2,3}),frozenset({4})})
check('R10 condensation DAG',nx.is_directed_acyclic_graph(nx.condensation(s)))
g=nx.Graph();g.add_weighted_edges_from([(0,1,1),(1,2,-2),(0,2,4),(3,4,3)])
# Independent exhaustive cycle-free connectivity test using disjoint sets.
def forest_ok(es):
    roots=list(range(5))
    def root(i):
        while roots[i]!=i: i=roots[i]
        return i
    for u,v,w in es:
        a,b=root(u),root(v)
        if a==b:return False
        roots[a]=b
    return root(0)==root(1)==root(2) and root(3)==root(4)
vals=[sum(w for _,_,w in es) for es in it.combinations([(0,1,1),(1,2,-2),(0,2,4),(3,4,3)],3) if forest_ok(es)]
f=nx.minimum_spanning_tree(g)
check('R11 disconnected spanning forest',f.number_of_edges()==3 and min(vals)==f.size(weight='weight')==2)
V=list('sabt'); E=[('s','a',3),('s','b',2),('a','b',1),('a','t',2),('b','t',3)]
g=nx.DiGraph();g.add_weighted_edges_from(E,weight='capacity')
cuts=[{'s'}|set(sub) for n in range(3) for sub in it.combinations(['a','b'],n)]
cut=min(sum(w for u,v,w in E if u in S and v not in S) for S in cuts)
value,flow=nx.maximum_flow(g,'s','t')
check('R12 max flow/min cut',cut==value==5)
check('R13 flow witness',all(0<=flow[u][v]<=w for u,v,w in E) and all(sum(flow[u][v] for u,v2,w in E if v2==v)==sum(flow[v][w] for u,w,c in E if u==v) for v in ['a','b']))
check('R14 path degrees/density', [d for _,d in p.degree]==[1,2,2,1] and nx.density(p)==0.5)
check('R15 triangle clustering', all(c==1 for c in nx.clustering(nx.complete_graph(3)).values()))
p3=nx.path_graph(3)
check('R16 P3 centrality',nx.betweenness_centrality(p3)[1]==1 and abs(nx.closeness_centrality(p3)[0]-2/3)<1e-12)
g=nx.DiGraph([(0,1),(1,2)]);g.add_node(3)
check('R17 outward WF closeness',abs(nx.closeness_centrality(g.reverse())[0]-4/9)<1e-12 and nx.closeness_centrality(g)[0]==0)
# Independent linear solve, dangling rows uniform.
P=np.array([[0,1,0],[0,0,1],[1/3,1/3,1/3]],float); a=.85; pers=np.ones(3)/3
r=np.linalg.solve(np.eye(3)-a*P.T,(1-a)*pers)
g=nx.DiGraph([(0,1),(1,2)])
pr=nx.pagerank(g,alpha=a,tol=1e-13,max_iter=1000)
check('R18 dangling PageRank',np.allclose(r,[pr[i] for i in range(3)],atol=1e-10,rtol=0) and abs(r.sum()-1)<1e-12 and np.linalg.norm(r-a*P.T@r-(1-a)*pers,1)<1e-12)
check('R19 alpha zero personalization', all(abs(v-1/3)<1e-12 for v in nx.pagerank(g,alpha=0).values()))
g=nx.disjoint_union(nx.complete_graph(3),nx.complete_graph(3)); part=[{0,1,2},{3,4,5}]
Q=sum(sum(1 for u,v in g.edges if u in C and v in C)/6-(sum(g.degree(u) for u in C)/12)**2 for C in part)
check('R20 two triangle modularity',Q==nx.community.modularity(g,part)==.5)
check('R21 generator extremes/counts',nx.gnp_random_graph(6,0).number_of_edges()==0 and nx.gnp_random_graph(6,1).number_of_edges()==15 and nx.barabasi_albert_graph(8,2,seed=1).number_of_edges()==12 and nx.watts_strogatz_graph(10,4,.5,seed=1).number_of_edges()==20)
# Explicit sparse zero edge and isolate.
A=csr_matrix((np.array([0.,2.,5.]),([0,1,0],[1,2,2])),shape=(4,4))
check('R22 sparse explicit zero edge',A.nnz==3 and dijkstra(A,indices=0,directed=True)[2]==2)
L=np.array([[1,-1,0],[-1,2,-1],[0,-1,1]],float)
check('R23 P3 Laplacian spectrum',np.allclose(np.linalg.eigvalsh(L),[0,1,3],atol=1e-12,rtol=0))
g=nx.complete_bipartite_graph(2,3);m=nx.bipartite.maximum_matching(g,top_nodes={0,1})
check('R24 bipartite matching/cover',len(m)//2==2 and len(nx.bipartite.to_vertex_cover(g,m,top_nodes={0,1}))==2)
check('R25 min-cost flow enumeration',min(x+4*y for x in range(3) for y in range(4) if x+y==3)==6)
check('R26 dynamic path update',floyd(['a','b','c'],[('a','b',6),('b','c',2),('a','c',5)])['a','c']==5)
# Independent discrete time expansion with wait edges for bounded horizon.
contacts=[('s','a',1,4,1),('a','t',5,8,2)];reachable={('s',0)}
for t in range(9):
    for v in ['s','a','t']:
        if (v,t) not in reachable:continue
        reachable.add((v,t+1))
        for u,w,start,end,dur in contacts:
            if u==v and start<=t<end and t+dur<=end:reachable.add((w,t+dur))
check('R27 time-expanded earliest arrival',min(t for v,t in reachable if v=='t')==7)
check('R28 temporal boundary',('a',2) in reachable and ('t',6) not in reachable)
print(f'Python {sys.version.split()[0]}; NetworkX {nx.__version__}; NumPy {np.__version__}; SciPy {scipy.__version__}')
for name in checks:print('PASS',name)
print(f'{len(checks)}/{len(checks)} reference checks passed')
```

Observed stdout (3 December 2026):

```text
Python 3.13.5; NetworkX 3.6.1; NumPy 2.3.5; SciPy 1.17.0
PASS R01 zero-weight shortest path
PASS R02 unreachable isolate
PASS R03 self distance
PASS R04 exact integer beyond JS range
PASS R05 target-specific negative cycle
PASS R06 signed acyclic path
PASS R07 BFS distances
PASS R08 path bridge/articulation
PASS R09 SCC partition
PASS R10 condensation DAG
PASS R11 disconnected spanning forest
PASS R12 max flow/min cut
PASS R13 flow witness
PASS R14 path degrees/density
PASS R15 triangle clustering
PASS R16 P3 centrality
PASS R17 outward WF closeness
PASS R18 dangling PageRank
PASS R19 alpha zero personalization
PASS R20 two triangle modularity
PASS R21 generator extremes/counts
PASS R22 sparse explicit zero edge
PASS R23 P3 Laplacian spectrum
PASS R24 bipartite matching/cover
PASS R25 min-cost flow enumeration
PASS R26 dynamic path update
PASS R27 time-expanded earliest arrival
PASS R28 temporal boundary
28/28 reference checks passed
```

Observed: 28/28 reference checks passed. This is specification-level arithmetic and provider sanity evidence. It does not show that the target repository implements any method, that all specified fixtures pass, that optional ADES/Graphviz/igraph/GPU adapters work, or that Windows/Ubuntu installation or CI passed. No application benchmark was executed. Future tests must run against the actual implemented SDK, include adversarial and property checks, and use independent mechanisms rather than copying the same provider call as oracle.

## 11. Verification, performance and falsification

### 11.1 Gate matrix

| Gate | Required evidence |
|---|---|
| Contract | Schema/implementation consistency, stable IDs, strict numeric types, explicit direction/multiplicity, no silent aggregation, known applicability |
| Mathematical | Independent exact witnesses for supported path/forest/flow/matching; analytic fixtures; tiny exhaustive enumeration; residual checks and method-scoped uncertainty |
| Regression | All discovered counterexamples as permanent fixtures, versioned old schema and project reopen, no stale/cache drift |
| Property | Hypothesis or seeded independent generator, relabeling/permutation invariance, no topology mutation, monotonic path cost under increases (fixed nonnegative topology), partition coverage, flow conservation, exact hash rules |
| Dynamic | Every query on same revision and trace, before/after old-value validation, cache invalidation, temporal boundary and oracle |
| Integration | API/CLI/SDK same model/run semantics, browser edits, cancellation, project reopen, exchange round-trip, stale job isolation |
| Visual | Actual output gallery, inspect graph arrows/labels/legend/parallel and null/zero, frame validation, keyboard and text alternative, scientific data linked |
| Portability | Native Windows and Ubuntu, Python 3.11/3.12, wheel install, offline runtime, FFmpeg optional path and absent dependency test |
| Provenance | Lock, checksums, SPDX/third-party notices, data origins, license compatibility, no untrusted script execution |
| Performance | Raw measurements, same semantics, reproducibility, measured resource limits, no superiority without matched and independently checked evidence |

CI scoped lanes on touched packages during development; complete matrix on final integrated commit and necessary platform checks during development. Fast lane deterministic unit and small oracle; slow lane exhaustive fixtures, bounded randomized tests, installed wheel and browser with packaged Playwright Chromium as dev dependency, actual PNG/SVG and video artifacts. Optional video test can be explicitly skipped only on lane without FFmpeg; at least one qualified video lane with FFmpeg must run and verify. Browser runtime itself uses existing local browser, no mandatory Playwright for users. Upload logs, JUnit, benchmark raw reports, sample exports, manifests; don't include private user data. Native Windows spawn worker lifecycle tested, Ubuntu no X server needed for headless rendering. All green claims name exact SHA/run ID. Security analysis proportionate local app: untrusted XML/CSV/JSON, path escape, loopback CSRF, XSS, dependency integrity, denial of service; multi-tenant RBAC, public deployment/Kubernetes and payments N/A because no remote service.

### 11.2 Performance targets (proposed, unmeasured)

Reference test machine for goal setting: ordinary x86-64 CPU, 4 logical cores, 8 GB RAM, SSD, single job, Python 3.11/3.12 lock. Explicitly record actual hardware, CPU model, thread count, BLAS environment, OS, Python and provider versions. The following are engineering budgets, not observed performance or unconditional complexity guarantees. Tune only with recorded evidence; if target fails, preserve correctness and disclose. Avoid comparing a wrapper with optimized backend while excluding conversion from only one contender.

| Workload | Proposed budget |
|---|---|
| Local cold server to ready | ≤5 s excluding install, dependency loading measured |
| Import 10k nodes/50k edges | ≤3 s and ≤500 MB incremental peak RSS |
| BFS and integer Dijkstra, sparse 10k/50k | ≤1 s per query including adapter conversion, separately report kernel time |
| SCC same graph | ≤2 s, no dense materialization |
| PageRank 10k/50k | ≤5 s if converged within configured 100 iterations; failure reported |
| Exact unweighted betweenness | cap default n=2,000 and budget 30 s, not forced on larger graphs; advanced sampling available only after I3 |
| Spring layout 500 nodes/2,000 edges | ≤5 s with configured iteration count; larger preview uses explicit caps or optional G method |
| Interaction 2k/10k visible graph | target p95 pan/select latency ≤100 ms, measure browser on reference machine |
| Headless PNG 1280×720, 500 nodes | target ≤3 s; video frame budget and total size estimated before starting |
| G sparse 100k/1M | target peak incremental RSS ≤2 GB; query ≤5 s on declared nonnegative weight domain; verify actual feasibility on machine before attempt |

Benchmark families: line/grid with analytic distance; ER sparse/dense-small; BA skewed degrees; disconnected/isolated; zero/tied weights; directed adversarial high-degree and negative-edge small; parallel-edge storage; fixed dynamic traces with varied query/update mixes. Fix n,m, graph kind, weights, generator seed, input hash, source distribution and resource caps. For timing run 5 warmups and ≥10 measured repeats when feasible, report median and p95 (sample definition), max, raw times and failures. Record startup, parse, conversion, solver, witness check, layout and output separately and total. CPU wall and process time, peak RSS measurement method, Python allocation limitations; no counting tracemalloc as full native memory. GPU candidate includes transfers, compilation, allocation and fallback costs; compare exact same outputs. Dynamic workloads use same starting snapshot, online event order, no hidden future access; record cold/warm policy, update and query time separately, throughput and memory. Verify scientific outputs before timing, at least sample-check after runs; retain all negative results, no selective timeout exclusion. No SOTA claim.

### 11.3 Adversarial review table

| Attack | Mandatory behavior / falsifier |
|---|---|
| parallel weights 0 and 5, same endpoints | choose correct edge for path; no CSR implicit sum, verify edge ID |
| negative cycle not on target route | unaffected target stays finite; graph-wide blanket error fails contract |
| exact 2^53+1 and zero loop | no JSON/JS precision loss; no predecessor cycle |
| directed closeness provider default | outward P3 convention validated by reversed graph; incoming mislabeled fails |
| asymmetric undirected sparse matrix | reject or explicit symmetric construction, never assume provider handles |
| all-zero strengths and isolated nodes | modularity undefined; zero vs missing visually distinct |
| flow residual with antiparallel arcs | original edge flow/capacity and net conservation independently checked |
| tie optimum, equivalent relabeling | same objective/valid witness, no forced backend tie path unless contracted |
| stale graph hash / edited old cost | reject stale edits, no result substitution, historical run stays pinned |
| cancellation during manifest commit | never publish incomplete result, prior project intact, child joined |
| GraphML DTD/zip bomb/path traversal/XSS | reject without filesystem escape, memory exhaustion or executable markup |
| temporal departure exactly interval end | reject traversal; arrival at end permitted when full duration fits |
| layout visual ghost | no ghost in current topology/metric; clearly inactive in animation |
| heuristic or unsupported adapter | no global optimum, fake trace or simulated ADES integration; explicit status |

## 12. Installation, licensing and operational runbook

Implementation shall provide documented commands that actually execute. Windows PowerShell `powershell -ExecutionPolicy Bypass -File .\install.ps1` creates `.venv` with supported native Python, installs from lock, then ` .\aethergraph.ps1 doctor` and ` .\aethergraph.ps1 serve`. Ubuntu `bash install.sh` uses `python3 -m venv .venv` (document `python3-venv` package if needed), lock installation, `bash aethergraph.sh doctor` and `bash aethergraph.sh serve`. Both launchers use exact interpreter within repo, quote paths with spaces, forward exit codes and arguments, refuse unsupported Python without silently replacing system install. `install` supports explicit offline wheelhouse flag (`pip --no-index --find-links ...`), separate matching per platform/architecture/Python; prepare wheelhouse while online, verify hashes, then test on isolated environment with network blocked. No automatic system package installation, no downloading FFmpeg silently. FFmpeg and ffprobe trusted binaries on PATH optional; doctor verifies availability. Runtime CPU single-job baseline; use `--port` for conflicts, log loopback URL and stop with Ctrl+C. User data lives in explicit workspace root, no writing to package source. Backup immutable manifests/blobs and verify with `validate`; restore to new directory not overwrite. Diagnostics include lock versions, supported methods, graph size caps, FFmpeg, worker and workspace permissions. Recovery instructions for interrupted install, schema migration, stale jobs and corrupted artifact. No auto-delete old results.

Dependency candidates must be pinned and audited: NetworkX BSD-3-Clause, NumPy/SciPy BSD variants, Matplotlib PSF-derived license, FastAPI/Pydantic/Uvicorn permissive expected, Cytoscape.js MIT, defusedxml PSF-derived/confirm actual license; actual installed artifact and transitive dependencies control obligations, not this preliminary table. Keep `THIRD_PARTY_NOTICES.md`, SPDX identifiers, source URLs/version and hashes, wheel lock, vendored JS license, dataset source and redistribution rights. Gephi and igraph GPL obligations require explicit review before any bundling/derivative integration; using exchange formats does not imply code incorporation. ADES existing repository license and API must be inspected; no vendoring without authority. Do not choose proprietary project license automatically: preserve existing project license or surface absent license as owner decision before public redistribution. Synthetic demos generated by project with declared license; external datasets not bundled unless rights established. Maintain SBOM (machine-readable SPDX or CycloneDX), dependency vulnerabilities reviewed in release qualification; offline runtime independent of external audit services. User privacy: no telemetry, no default network access, no private graph upload, no automatic remote literature or map fetch. Export includes user-approved source metadata and can omit sensitive attributes via explicit derived export, not mutate source data.

## 13. Repository agent instructions (complete initial files)

### AGENTS.md

```markdown
# AetherGraph agent instructions

## Mission and authority
Build the attached Master Implementation Handoff, with A–F first and G–L only when authorized. Preserve existing repository history, instructions and license. Inspect branch, status, existing tests, CI and actual public interfaces before changing files. Do not mutate sibling repositories, merge, tag, release or change secrets without explicit authority. Record base/head and scope. No placeholders, fake CI, benchmark results or unsupported readiness claims.

## Scientific invariants
Graph identity is stable node and edge IDs, explicit graph kind, direction, multiplicity and typed attributes. Zero is not missing; no hidden reducer or weight default. Use exact Python integer arithmetic where contracted and preserve JS-unsafe numbers in typed decimal form. Separate graph hash, view hash, run and layout. Never mutate prior graph snapshots or attach stale result to current revision. Path witness must use original edge IDs and valid direction; negative cycles affect only downstream reachable targets. Distinguish finite, unreachable, undefined, unsupported and numerical error. Flow validates original capacities, balances and cut; spanning forest verifies component coverage/optimality; modularity heuristic is not global optimum; approximate centrality explicitly labeled. Temporal state at declared event boundaries, no interpolation of topology. Layout is presentation, not geographic evidence. Do not fabricate algorithm traces or measurements. Respect actual backend capabilities, no silent fallback or precision downgrade.

## Architecture
Core graph/model, algorithms, providers and verifiers independent of UI and persistence. Use mature NetworkX/SciPy and approved pinned dependencies. Browser/CLI/SDK share typed services. Loopback only, no CDN, no network by default; untrusted projects cannot execute code. Optional native/GPU/ADES backend disabled unless supported and verified. Do not reimplement ADES or assume public update API. A–F CPU-only native Windows/Ubuntu, no mandatory sibling engine, cloud, Java, Node build, Blender or GPU.

## Process and tests
Use campaign IDs and dependency graph. Core-code-first: model and algorithm contracts, tests, then UI/export and final qualification. Record requirement→implementation→test→evidence by revision. Scoped checks while developing, full OS matrix for integrated gate. Every fix adds regression for concrete witness; independent tiny oracle and property tests for math. Keep seed and graph hashes; benchmark equivalent inputs, disclose raw measurements, failures and setup/transfer. Never weaken gate or hide uncertainty. Distinguish actual executed check from future plan. No fake parallel execution or independent review claim. If three unchanged-cause repair attempts fail, mark blocked and identify evidence needed. Continue unaffected work.

## Operations and completion
Use project-native commands and installed-wheel smoke; installer must work on Windows PowerShell and Ubuntu shell. Verify offline, real SVG/PNG and frame/video path, resource caps, safe file/GraphML parsing, cancellation, loopback API and recovery. Update README with actual exports and known limitations, source provenance and SBOM. Completion requires each hard applicable criterion VERIFIED on exact integrated revision or explicit authorized deviation; otherwise PARTIAL/BLOCKED. Preserve advanced campaign handoff, current base/head, ledger and next action. No branch merge/tag/release inferred from green CI alone.
```

### CLAUDE.md

```markdown
# AetherGraph development contract

Read AGENTS.md and Master Implementation Handoff. Operate on inspected actual repository and current branch, not assumed empty state. Do not repeatedly reread irrelevant history. Maintain campaign ledger and forward progress from verified checkpoint; reconcile divergent ancestry and stale evidence before proceeding. Implement A1–F5 for initial release, G1–L5 only under subsequent instruction. Each package has precise scope/dependencies/deliverables/acceptance; do not skip required functionality or reduce scope to green tests. Use NetworkX/SciPy mature library adapters with independently checked graph semantics. Prioritize pure graph model and scientific algorithms before UI. Do not touch sibling repos, reinvent ADES, advertise unverified integration or fabricate metrics.

Use stable identity and exact integer encoding, strict JSON and safe local I/O. Distinguish weight, capacity, strength, cost and missing values. Explicit supported domain per method, immutable revision and cache keys, negative-cycle target-specific status, flow/cut and path witnesses, numerical residuals, seeded randomness, temporal boundaries and heuristic labels. Never present layout as actual location or simulated event as observed history. No arbitrary eval, pickle, CDN, mandatory GPU or network. Local loopback server and Windows/Ubuntu native installer. No unauthorized merge/release.

Run targeted production-path tests per change, keep adversarial witnesses and independent oracles, then full integrated CI matrix. Report what actually ran, versions, exact SHA, observed outcomes and remaining gates. Retain failures; no fabricated benchmarks, superficial UI, placeholders or hidden changes of tolerances. If capability is absent, mark it blocked or optional-disabled with rationale, not completed. Deliver real example projects, CLI/SDK, exports, docs and evidence. Keep user updated with concise actual results and checkpoint. End with scoped release status and next executable action.
```

## 14. Starting and expansion prompts

### Initial implementation prompt

```text
Execute the attached AetherGraph Master Implementation Handoff end to end.
Activate Trillion Protocol.
Use UCS-Pro R7, Trillion Developer++, Algorithm Foundry, Cognitive Expansion Operator v2.0, OmO Controller, Aether Synthesis, Adversarial Reviewer, Assurance Kernel and any other relevant available skills.
Target repository: https://github.com/SaridakisStamatisChristos/AetherGraph
Inspect actual repository, current branch, existing code, instructions and CI. Implement Campaigns A–F in full, all 30 subcampaigns A1–F5. Follow core-code-first. Deliver a genuinely usable local-first offline CPU-capable graph and network science workstation, native Windows/Ubuntu, reusable SDK and CLI, editable experiments and exceptional scientific visuals. Reuse mature graph libraries, preserve exact graph identities, weights, directions, negative-cycle and witness contracts. Do not reinvent ADES; fresh exact reference replay is mandatory. Distinguish heuristics and numerical checks from exact results. Use scoped verification during development, full integrated matrix and necessary OS checks for qualification. Run independent oracle/property/adversarial tests, preserve evidence and failed experiments. No placeholders, superficial functionality, fabricated benchmarks or weakened gates. Autonomous engineering decisions within scope. Do not claim v1.0 qualification without all required evidence; preserve G–L for subsequent expansion.
```

### Subsequent expansion prompt

```text
Continue AetherGraph from the actual integrated A–F implementation and evidence ledger. Attach the same Master Implementation Handoff. Activate Trillion Protocol and use UCS-Pro R7, Trillion Developer++, Algorithm Foundry, Cognitive Expansion Operator v2.0, OmO Controller, Aether Synthesis, Adversarial Reviewer, Assurance Kernel and relevant skills. Target https://github.com/SaridakisStamatisChristos/AetherGraph. Inspect exact branch/head, CI, existing code and open initial gates; reconcile ancestry and preserve verified behavior. Execute Campaigns G–L, all 30 advanced subcampaigns G1–L5, in dependency order, with scoped tests then full integrated qualification. Preserve CPU reference and native Windows/Ubuntu; optional backends only on demonstrated compatible domains. Inspect actual ADES public API/license/OS support before enabling adapter; no sibling repository modification. If native integration is blocked, retain neutral exchange and mark native gate explicitly unverified. Ensure sparse zero-edge semantics, exact dynamic distance, temporal/multilayer identities, heuristic labels, independent oracle checks, reproducibility and actual scientific exports. No fabricated performance, fake traces or weakened gates. Maintain branch-scoped evidence ledger and publish final release status only from verified criteria; no automatic merge/release outside explicit authority.
```

## 15. Requirement coverage, assumptions and audit

| Requirement | Coverage | Specification / implementation status |
|---|---|---|
| R01 Product vision, workflow, non-goals | 1 | specified / unimplemented |
| R02 Mature library selection and sibling overlap | 2, G4,H2,L1 | observed README/docs and design; native compatibility unverified |
| R03 Mathematical contracts | 3, B1–C4,G1–K3 | specified; selected fixture expectations executed |
| R04 Software architecture and schema/API | 4–5,A1–A5,E1 | specified / unimplemented |
| R05 Graphical UI, editable experiments and animation | 6–7,D4–E5,I5,J5,K4 | specified / unimplemented |
| R06 SDK, CLI, export | 5–7,A5,D5,E4,F3,L1 | specified / unimplemented |
| R07 Offline CPU/native Windows/Ubuntu | 1,4,11–12,F3,F5 | specified / unverified |
| R08 Optional acceleration | G4,L2 | specified conditional / unverified |
| R09 Exact 60 packages, dependencies, tests, deliverables | 8–9 | structural audit below |
| R10 Independent science/analytic executable references | 3,10,F1 | 28 reference checks executed; future actual application gates open |
| R11 Honest benchmarks and adversarial CI | 9–12,F1–F5,L3–L5 | specified / unverified |
| R12 License/provenance, installers and agent instructions | 12–13,F3–F4,L4 | specified; actual dependency lock/license qualification pending |
| R13 Initial/expansion prompts | 14 | delivered |

Material design assumptions: D-01 Python+NetworkX/SciPy reference rather than custom C++ graph engine, reversible via provider boundary; D-02 Cytoscape.js local vendored UI, FastAPI loopback, Matplotlib CPU static output, subject to packaging and actual visual inspection; D-03 simple kinds exclude loops, multi kinds preserve loops/parallel, explicit algorithm compatibility; D-04 exact integer vs float domain and typed large integer encoding, hard scientific invariant; D-05 default resource budgets and port are configurable initial engineering assumptions, invalidated by real tests; D-06 fresh dynamic recomputation baseline, ADES optional qualified research integration, native gate subject to observed actual interface/license; D-07 waiting temporal interval semantics and advanced positive durations chosen explicitly, no zero-duration extension; D-08 no forced sibling import, neutral exchanges first; D-09 initial two-day sprint goal not guaranteed. Other project availability/branch/license remains unknown except inspected README snapshots. All implementation and CI gates open; no mutation of repository. No independent external certification or performance claim. The following structural audit verifies presence/order/dependencies and requirement-field coverage, not scientific correctness of future code.

**Structural audit executed:** PASS — 60 unique ordered subcampaigns; 12 campaigns × 5; 203 explicit dependency edges, all refer to strictly earlier packages (acyclic); F5 transitive closure covers all other initial packages, L5 transitive closure covers all other packages; all 60 contain nonempty implementation requirements, deliverables and measurable acceptance; initial tier has no advanced dependency. Markdown fences balanced. Reference harness: 28/28 passed as above. No application or repository CI executed.
