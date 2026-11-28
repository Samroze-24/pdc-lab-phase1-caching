# PDC Lab — Phase 1: Research Project Charter and Dataset Acquisition

**Course:** Parallel and Distributed Computing Lab, Department of Computer Science,
University of South Asia, Lahore
**Instructor:** Jhanzaib Babar
**Phase:** 1 of 3 (25% of project marks, Weeks 1–2)
**Topic:** Performance Evaluation of Distributed Caching Strategies in Distributed Systems

## Group

| Member | Roll no. | Responsibility (Phase 1) |
|---|---|---|
| Muhammad Umer Samroze (lead) | B-28352 | Profiling pipeline, parallel implementation, benchmarking |
| Muhammad Zeeshan | B-28475 | Eviction simulators (LRU/LFU/FIFO), cleaning rules (P1–P20) |
| Muhammad Aneeq Tahir | B-28276 | Partitioning / sharding strategies, distributed run |
| Noor Ul Ain Najeeb | B-28292 | Visualisation (Figures 1–4), final report, viva preparation |


## Dataset claimed

**Twitter Twemcache anonymized cache request traces, March 2020 — clusters 017, 018, 024, 044, 045, 052.**
Each file is the first 1,000,000 requests of one production cache cluster, collected
from Twitter's in-memory caching (Twemcache/Pelikan) clusters over one week in March 2020
(Yang, Yue & Vinayak, OSDI 2020). Source repository: https://github.com/pelikan-io/cache-trace
— licence **CC-BY-4.0** (open licence, academic use with attribution).
Access date: 2026-11-28.

| Item | Measured value |
|---|---|
| Trace rows (6 files) | 6,000,000 (6 × 1,000,000) |
| Columns | 7 — timestamp, key, key_size, value_size, client_id, operation, ttl |
| Raw size | 256.2 MB of CSV |
| Distinct keys (global) | 1,668,697 |
| Distinct clients (global) | 12,039 |
| Second table | `data/cluster_stats.csv` — published per-cluster statistics from the same repository (`stat/2020Mar.md`), joined on cluster id: production miss ratio, request rate, one-hit-wonder ratio, working-set size, Zipf alpha, common TTLs |
| Serial profiling time | 42.6 s for 6,000,000 rows (140,854 rows/s) — the Phase 1 baseline |

**Scope note (read this before judging the dataset):** the full traces are 2.8 TB compressed,
so no lab group downloads them. This project uses the repository's published 1,000,000-request
samples — the same samples the trace authors ship for evaluation. Each sample is the *first*
1,000,000 requests of its cluster, so the time window differs per cluster (49 s for cluster 18,
2.4 days for cluster 45, because cluster 45 is ~70× slower). Phase 1 and Phase 2 therefore
report everything **per cluster** and never pool timestamps across clusters.

## Repository layout

```
data/raw/          raw trace files (read-only, git-ignored, re-downloadable)
data/clean/        cleaned data (Phase 2; empty in Phase 1)
data/checksums.sha256
data/cluster_stats.csv
data/stat-2020Mar.md
src/profile_raw.py      serial profiling (Task 1.5) — run this first
src/download_data.py    re-downloads + checksum-verifies the raw files
src/make_figures.py     builds figures/ from results/ (300 dpi)
notebooks/              exploration notebooks (Phase 2)
results/                profiling outputs (CSVs + JSON + log)
figures/                fig1_missing.png ... fig4_files.png (300 dpi)
docs/                   this report, SOURCES.md, HARDWARE.md, plan.md
```

## Reproduce (Windows / VS Code, PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/download_data.py     # downloads + SHA-256 verification
python src/profile_raw.py       # serial profiling, ~45 s
python src/make_figures.py      # figures at 300 dpi
python docs/build_report.py     # rebuilds the PDF report
```

On Linux the same commands work with `python3 -m venv .venv` and `source .venv/bin/activate`.

## Honesty note

Every number in the report and in `results/` was measured by `src/profile_raw.py`
on the real files on 2026-11-28. The only sample in the project is the one the trace
authors themselves publish (1M requests per cluster) and the every-200th-row sample
used only to draw Figure 2. Nothing is invented, and no number is copied from the
published statistics table without saying so — the table is a reference for the
full week-long traces, and where it disagrees with our 1M-request samples (e.g.
one-hit-wonder share), the report says which one it is quoting.
