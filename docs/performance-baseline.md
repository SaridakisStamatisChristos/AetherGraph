# Initial measured performance baseline

Source: candidate 3a82265, [qualification run 47502923597](https://github.com/SaridakisStamatisChristos/AetherGraph/actions/runs/47502923597), benchmark-raw artifact 15926195137. Raw report contains five warmups, ten measured repeats, failures, CPU/wall time and sampled RSS. Runner: x86-64 Ubuntu, 4 logical CPUs, 16,759,431,168 bytes RAM, Python 3.11. All path results matched the oracle before timing. These measurements precede the dependency-security update and must not be attributed to its successor.

| Target-sparse 10,000 nodes / 50,000 edges | Median seconds | Proposed seconds | Result |
|---|---:|---:|---|
| JSON import | 0.7383 | 3 | Met |
| Dijkstra incl. certificate | 1.1139 | 1 | Not met |
| BFS incl. certificate | 0.7255 | 1 | Met |
| Components | 0.9938 | 2 | Met |
| PageRank | 0.9634 | 5 | Met |

Direct NetworkX Dijkstra kernel median 0.0236 s; with adapter 0.4784 s. Cold CLI startup 0.1610 s. These are not equivalent to a certified SDK pipeline, and no superiority claim is made. On the 100-node path PageRank did not converge within 100 iterations (5 warmup failures and 10 measured failures); the report retains the failures. Other four families' operations completed. Limits are reported as goals, not universal SLAs. Peak RSS is sampled every 5 ms, not an OS hard peak guarantee.

## Subsequent measured baseline

Candidate `95d030e7042b7a7e93354be096e719d62b5744a4`, [run 47503718889](https://github.com/SaridakisStamatisChristos/AetherGraph/actions/runs/47503718889), raw benchmark artifact 15925204995 (SHA256 c94e3798f0670ffb090109d42ae902c28824e8ff074bbd1c8b71d71e9645148c for the ZIP). Four logical CPU runner, 16,464,273,408 bytes RAM, x86-64 Ubuntu 24.04, Python 3.11. Five warmups and ten measured repeats.

| Target-sparse operation | Observed median s | Proposed target s | Result |
|---|---:|---:|---|
| JSON import | 0.5962 | 3 | Met |
| Certified Dijkstra | 0.8005 | 1 | Met |
| Certified BFS | 0.5880 | 1 | Met |
| Components | 0.7404 | 2 | Met |
| PageRank | 0.7534 | 5 | Met |

Direct NetworkX Dijkstra kernel median 0.02237 s; including adapter 0.34626 s; cold CLI startup 0.13530 s. The 100-node path PageRank stress configuration (100 iterations) again failed to converge in all five warmups and ten repeats; report records all 15 failures. The successor benchmark uses the actual application's default 1000 iterations, explicitly labeled as a changed workload, rather than relabeling these historical results. A successful benchmark workflow does not imply every recorded measurement succeeded.
