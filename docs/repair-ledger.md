# Repair ledger

| Failure | Observed evidence | Root cause | Repair and dependent checks |
|---|---|---|---|
| R-001 animation progress | Scoped run [47501810622](https://github.com/SaridakisStamatisChristos/AetherGraph/actions/runs/47501810622), two failures at d8e74e6 | Frame fraction reused the callback parameter name, making a float callable | Separate fraction and progress callback; rerun both timeline/animation and all dependent scoped tests; final native matrix remains mandatory |

No test was removed or weakened. The final gate requires fresh evidence on its exact integrated SHA.
