# Dependency security repair

The initial exact-lock audit on candidate 3a82265, [run 47502923597](https://github.com/SaridakisStamatisChristos/AetherGraph/actions/runs/47502923597), reported 74 advisories in six packages (anyio 2, filelock 4, fonttools 1, idna 1, Pillow 59, Starlette 7). The report is retained as Actions artifact 15925690860. No findings were suppressed.

A binary-wheel resolution probe on Python 3.11 and 3.12 ([run 47503171477](https://github.com/SaridakisStamatisChristos/AetherGraph/actions/runs/47503171477)) independently resolved identical patched versions for the supported Python versions. FastAPI and its Pydantic/typing dependencies are updated together rather than downgrading FastAPI or forcing an incompatible Starlette version. New exact pins must pass the complete native and security gates before release.

The initial Ubuntu installed-wheel smoke tests passed, but Playwright 1.52.0 could not provision Chromium on the runner's Ubuntu 26.04 image. The final matrix uses Ubuntu 24.04 LTS, which is an explicit supported native target; no browser test is removed.
