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
