# Observed native baseline and closure evidence

Qualified predecessor: `95d030e7042b7a7e93354be096e719d62b5744a4`.

[Full native qualification run 47503718889](https://github.com/SaridakisStamatisChristos/AetherGraph/actions/runs/47503718889) completed successfully, including all six jobs. This evidence applies to that exact predecessor, not untested successor code.

| Job | Actual evidence |
|---|---|
| Ubuntu 24.04 Python 3.11 | 43 passed, installed-wheel smoke passed, 36 scientific render cases, video gate |
| Ubuntu 24.04 Python 3.12 | 43 passed, installed-wheel smoke passed |
| Windows Python 3.11 | 43 passed, installed-wheel smoke passed |
| Windows Python 3.12 | 43 passed, installed-wheel smoke passed |
| Benchmark | 5 workloads, 5 warmups and 10 repeats, 15 explicitly retained path PageRank stress failures |
| Vulnerability | No known vulnerabilities reported for runtime lock |

The actual video artifact was inspected: 640 × 360 pixels, 60 frames, duration 2.000000 seconds. The 24 representative scientific PNGs (four scenes, three themes, two sizes) were visually inspected. They exposed small typography at 1080p, overlapping central flow labels, unlabelled self-loop and nonmonochrome community fill. Successor code fixes these and adds tests; the successor gallery requires fresh inspection.

## Exact artifact references

All SHA256 values below are GitHub artifact ZIP digests, not individual file hashes.

| Artifact ID | Name | SHA256 |
|---|---|---|
| 15925877699 | native-ubuntu-24.04-py3.11 | 5de4a676cfdf84ad7ee629685170e669ae2c74d2b9d02a2b1e806aa433483658 |
| 15926201508 | native-ubuntu-24.04-py3.12 | cf931cc2788de21712358939a14a8da11cb5d155f037fcd566265a4e7751e347 |
| 15926127367 | native-windows-latest-py3.11 | 6b38b44cc2c2dd2539865f0e9d8c1f31b4a943d41407ae6b88f681f8e893d671 |
| 15925952577 | native-windows-latest-py3.12 | 1d0c1d6b8d0b4ba2cb961eac6a08c1c053bf68e09c2bc7989e3af08e2e1dcf04 |
| 15925204995 | benchmark-raw | c94e3798f0670ffb090109d42ae902c28824e8ff074bbd1c8b71d71e9645148c |
| 15925342684 | vulnerability-audit | d40846bb1e58286860f356b387b5bf3595309ae6eb77b9fbb71b7a83abbfacce |

## Follow-up closure checkpoints

- 130ab207: terminal operation history, semantic diff and resume revalidation, independent traversal replay; scoped run 47516020464, 44 passed.
- d984db34: true frame selection, resolution-aware visuals, loop labels, cut overlays; scoped run 47516176218, 46 passed, real gallery.
- 5bf3fffe: 100 randomized edit/replay operations, CSV 1,000-row mapping, generator and worker checks, expanded browser scenario; scoped run 47516357780, 51 passed.
- 730a5e2a: evidence rejection, typed metrics and path unit metadata, operation timestamps, default PageRank benchmark; scoped run 47516625607, 54 passed.
- 2ca4113b: portable analysis and timeline records, archive tests; scoped run 47516815040, 55 passed.
- 3d673184: recorded parent/state visualization, convergence and replay charts, focused graph views, actual license text capture; scoped run 47517024396, 56 passed, API contract and gallery generated.
- 25cf81e8: historical run navigation and broader browser test.

No merge, tag, release, or project license assignment. G–L remain intact in the master specification and outside the initial method registry.
