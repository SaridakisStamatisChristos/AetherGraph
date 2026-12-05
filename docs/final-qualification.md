# Final integrated qualification evidence

Qualified code candidate: `8eb5a905148b26ea931283b48391fd7f28664a6d`. [Native qualification 47517343439](https://github.com/SaridakisStamatisChristos/AetherGraph/actions/runs/47517343439) and [scoped scientific core 47517343421](https://github.com/SaridakisStamatisChristos/AetherGraph/actions/runs/47517343421) completed successfully on December 5, 2026.

All six native workflow jobs passed, with 59 tests on each of Ubuntu 24.04 and Windows for Python 3.11 and 3.12 (236 test executions, not 236 distinct tests). Each lane also passed installed-wheel offline smoke. Two warnings per suite remain reported. The Ubuntu 3.11 lane produced 36 render cases and verified a 60-frame, 640×360, 2.000000-second video. The actual paper contact sheet and twelve 1080p theme/scene combinations were visually inspected; the previous overlap, loop-label and print-color issues were addressed. This is representative visual review, not certification of every possible graph layout.

The vulnerability audit reported no known vulnerabilities in the audited runtime lock. Ubuntu 3.11 provenance includes 35 SBOM components and 80 license-file records representing 64 distinct captured texts; every referenced text's SHA-256 matched the manifest. This is integrity and inventory evidence, not a legal opinion or a blanket review of all platform-specific bundled terms.

## Observed benchmark

Five graph workloads, five warmups, ten repetitions, zero recorded failures. Application-default PageRank iteration limit used; the historical 100-iteration stress-test failures remain in [performance-baseline.md](performance-baseline.md).

| 10,000-node / 50,000-edge workload | Median seconds | Proposed target seconds |
|---|---:|---:|
| JSON import | 0.590926 | 3 |
| Certified Dijkstra | 0.768030 | 1 |
| Certified BFS | 0.522512 | 1 |
| Components | 0.670257 | 2 |
| PageRank | 0.674695 | 5 |

All five proposed targets were met on the measured runner. No universal SLA or speedup claim.

## Exact artifact references

| Artifact ID | Name | SHA-256 of GitHub artifact ZIP |
|---|---|---|
| 15931394085 | native-ubuntu-24.04-py3.11 | 5b7978a377e914d3e0d945ff46eebb390bc2b84099be9cd9f8438b9df5dde970 |
| 15931836263 | native-ubuntu-24.04-py3.12 | 3aa69b5bdadbd060c169f56310d74c21531726f3d86d568d84bcaef1bd3006a0 |
| 15931063315 | native-windows-latest-py3.11 | 90f54b324cd4e7b51d6baf5027a493a2308a127018b313003c5476c43223522a |
| 15930864363 | native-windows-latest-py3.12 | 9aad12857d5f57278cb4f714780aa973a5d31be1d45f6c56b6b2f031d472f555 |
| 15930994991 | benchmark-raw | dc9794206bf1372b30c410e8fbdaebe092c5c067f8ce932803cbaa43c7f23ec9 |
| 15931636668 | vulnerability-audit | 6ca4f14bfd578c7fb8738711f034e6498068ad8ab757e52ceb73955428f81626 |

## Release decision

The integrated automated technical qualification passed on the exact code candidate above. The requirement ledger remains the scope authority, including bounded verification, sampled RSS monitoring, and strict GraphML subset limitations. Green CI is not proof of untested acceptance criteria. Owner approval of the project license and distribution review remains required; no release, tag, or merge is authorized by this evidence record. G–L remain preserved and unimplemented. This documentation-only record does not change application code or claim a new independently tested binary.

## Owner release authorization — December 5, 2026

The owner subsequently selected MIT and authorized version 1.0.0 and a regular merge to main. The MIT text and SPDX package metadata are included in the repository and wheel, and third-party notices remain unchanged in legal scope. The native matrix above qualified the application core; the subsequent version, API metadata, licensing and packaging-only changes use a scoped scientific and installed-wheel metadata check, not a second full native matrix. No package publication or tag is required by this authorization. Separate wheelhouse redistribution must retain and comply with the exact dependencies' license notices.
