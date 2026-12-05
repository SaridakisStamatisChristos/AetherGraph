# Repair ledger

| Failure | Observed evidence | Root cause | Repair and dependent checks |
|---|---|---|---|
| R-001 animation progress | Scoped run [47501810622](https://github.com/SaridakisStamatisChristos/AetherGraph/actions/runs/47501810622), two failures at d8e74e6 | Frame fraction reused the callback parameter name, making a float callable | Separate fraction and progress callback; rerun both timeline/animation and all dependent scoped tests; final native matrix remains mandatory |

No test was removed or weakened. The final gate requires fresh evidence on its exact integrated SHA.

## First native qualification repairs

- Run 47502923597: all four native installed-wheel smoke checks completed; Ubuntu browser provisioning was blocked by unsupported Ubuntu 26.04, and Windows browser test attempted string evaluation prohibited by the application's CSP. Use supported Ubuntu 24.04 and Playwright locator assertions; do not allow unsafe-eval.
- Windows Python 3.11 worker timeout test found coarse monotonic clock resolution. Use high-resolution perf_counter for worker elapsed budgets and bounded polling for the observed terminal state.
- Runtime vulnerability audit: 74 findings in six packages. Exact patched lock resolved on both Python versions, scoped run 47503249260 passed. Final native and security gate must confirm the new lock.
