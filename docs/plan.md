# Project plan — Phases 2 and 3 (Task 1.6)

Topic: Performance Evaluation of Distributed Caching Strategies in Distributed Systems.
Dataset: Twitter Twemcache traces, clusters 017/018/024/044/045/052 (1M requests each).
Hours are group totals; ~108 hours in total, ~27 hours per member.

## Roles

- **Muhammad Umer Samroze (B-28352, lead)** — profiling pipeline, parallel implementation, benchmarking.
- **Muhammad Zeeshan (B-28475)** — eviction simulators (LRU / LFU / FIFO), cleaning rules from P1–P14.
- **Muhammad Aneeq Tahir (B-28276)** — partitioning / sharding strategies, distributed run.
- **Noor Ul Ain Najeeb (B-28292)** — visualisation, final report, viva preparation.

## Phase 2 — Weeks 3–6 (~56 h)

| Week | Work | Owner | Hours |
|---|---|---|---|
| 3 | Cleaning rules from P1–P14 (drop exact duplicates P4, sort out-of-order rows P3, handle TTL=0 writes P5, decide how GETs with no value P7 are counted) + join with cluster_stats.csv + eviction-simulator design doc (LRU, LFU, FIFO, same cache sizes, same replay order) | Zeeshan / Umer | 14 |
| 4 | Multiprocessing implementation (one worker per cluster file; key-frequency counting merged after) + correctness check: parallel results must equal the serial results in `results/` exactly | Umer / Aneeq | 14 |
| 5 | Benchmarking (1–4 workers, 3 repeats each) + eviction comparison (hit ratio vs cache size per cluster) + visualisations (hit-ratio curves, speedup/efficiency) | Umer, Zeeshan, Aneeq, Noor | 16 |
| 6 | Phase 2 write-up + viva preparation (every member re-runs the pipeline and the simulator on their own machine) | All | 12 |

## Phase 3 — Weeks 7–10 (~52 h)

| Week | Work | Owner | Hours |
|---|---|---|---|
| 7 | Distributed run (MPI or Dask) + sharding comparison: hash-by-key vs namespace vs client-id partitioning, same 6M-request workload | Aneeq / Umer | 14 |
| 8 | Optimisation and skew handling (cluster 45 is 94.6% one-hit wonders; cluster 44's single namespace 'nz' cannot be split by namespace at all — report both, and test replication of the hottest keys) + final domain analysis (which eviction policy wins per cluster, and why) | Umer / Zeeshan | 14 |
| 9 | Final report + reproducibility pack (fresh-clone re-run by a different member, from `src/download_data.py` onwards) | Noor / All | 12 |
| 10 | Viva preparation, 5-minute demo, buffer / feedback fixes | All | 12 |

## Risks carried from Phase 1

1. **Sampling windows are not comparable.** Cluster 18's 1M requests cover 49 s; cluster 45's cover 2.4 days. Never pool timestamps across clusters; report per cluster, and say so in every figure.
2. **Namespace is cluster-specific.** Clusters 024 and 045 have no ':' delimiter at all; cluster 044 is a single namespace ('nz'). Namespace partitioning cannot split cluster 044 — the Phase 3 comparison must include this as a result, not hide it.
3. **One-hit wonders dominate.** 1,231,361 of 1,668,697 distinct keys (73.8%) appear exactly once in their window. Any cache policy that stores them wastes space; Phase 2 must test admission control (e.g. only admit a key on its second request) as well as eviction.
4. **GETs with no value (P7, 8.05%) are ambiguous.** The trace does not say whether a GET with value_size 0 is a miss or an empty value. Phase 2 counts them as misses in the baseline and reports the alternative (exclude them) as a sensitivity check — never silently pick one.
5. **Memory.** Keep the 200,000-row chunking from Phase 1; a worker that loads a whole cluster file plus a full key-frequency table will exhaust an 8 GB laptop.
