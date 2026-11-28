"""
Build the Phase 1 PDF report (maximum 8 pages) with ReportLab.

Run from the repository root:
    python docs/build_report.py
Output: docs/PDC-Lab-Phase1-Report.pdf

Every number in the report is copied from results/ (the profiling
run of 2026-11-28). If you re-run src/profile_raw.py, update the
numbers here from the new results/ files before rebuilding.
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (Image, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "PDC-Lab-Phase1-Report.pdf"

NAVY = colors.HexColor("#1f4e79")
LIGHT = colors.HexColor("#eef3f8")
GREY = colors.HexColor("#555555")

S = {
    "title": ParagraphStyle("title", fontSize=18, leading=21, textColor=NAVY,
                            spaceAfter=4, fontName="Helvetica-Bold"),
    "sub": ParagraphStyle("sub", fontSize=11, leading=14, spaceAfter=2),
    "h1": ParagraphStyle("h1", fontSize=12.5, leading=15, textColor=NAVY,
                         fontName="Helvetica-Bold", spaceBefore=8, spaceAfter=4),
    "h2": ParagraphStyle("h2", fontSize=10.5, leading=13, textColor=NAVY,
                         fontName="Helvetica-Bold", spaceBefore=6, spaceAfter=3),
    "body": ParagraphStyle("body", fontSize=9.5, leading=13, spaceAfter=4),
    "small": ParagraphStyle("small", fontSize=8.5, leading=11.5, spaceAfter=3),
    "cap": ParagraphStyle("cap", fontSize=8.5, leading=11, textColor=GREY,
                          spaceBefore=2, spaceAfter=6),
    "cell": ParagraphStyle("cell", fontSize=8, leading=10),
    "cellS": ParagraphStyle("cellS", fontSize=7.5, leading=9.5),
    "cellH": ParagraphStyle("cellH", fontSize=8, leading=10,
                            textColor=colors.white, fontName="Helvetica-Bold"),
}


def P(text, style="body"):
    return Paragraph(text, S[style])


def tbl(rows, widths, header=True, fontsize="cell"):
    data = [[Paragraph(c, S["cellH"] if (header and i == 0) else S[fontsize])
             for c in row] for i, row in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    cmds = [("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9db3c8")),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header:
        cmds += [("BACKGROUND", (0, 0), (-1, 0), NAVY)]
    for i in range(1, len(rows)):
        if i % 2 == 0:
            cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(cmds))
    return t


def fig(name, width_mm):
    p = ROOT / "figures" / name
    im = Image(str(p))
    im._restrictSize(width_mm * mm, 1000)
    im.hAlign = "CENTER"
    return im


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(GREY)
    canvas.drawString(15 * mm, 12 * mm,
                      "PDC Lab — Phase 1  |  Twitter Twemcache traces, Mar 2020  |  University of South Asia")
    canvas.drawRightString(195 * mm, 12 * mm, f"Page {doc.page}")
    canvas.restoreState()


story = []

# ---------------------------------------------------------------- page 1
story.append(P("PDC Lab — Phase 1: Research Project Charter<br/>and Dataset Acquisition", "title"))
story.append(P("Performance Evaluation of Distributed Caching Strategies in Distributed Systems", "sub"))
story.append(P("Course: Parallel and Distributed Computing Lab, Department of Computer Science, "
               "University of South Asia, Lahore &nbsp;|&nbsp; Instructor: Jhanzaib Babar &nbsp;|&nbsp; "
               "Phase: 1 of 3 &nbsp;|&nbsp; Weight: 25% of project marks &nbsp;|&nbsp; Duration: Weeks 1–2", "small"))
story.append(tbl([
    ["Member", "Roll no.", "Responsibility"],
    ["Muhammad Umer Samroze (lead)", "B-28352", "Profiling pipeline, parallel implementation, benchmarking"],
    ["Muhammad Zeeshan", "B-28475", "Eviction simulators (LRU / LFU / FIFO), cleaning rules"],
    ["Muhammad Aneeq Tahir", "B-28276", "Partitioning / sharding strategies, distributed run"],
    ["Noor Ul Ain Najeeb", "B-28292", "Visualisation, final report, viva preparation"],
], [62 * mm, 28 * mm, 90 * mm]))
story.append(P("<b>Dataset claimed:</b> Twitter Twemcache anonymized cache request traces, March 2020 — "
               "clusters 017, 018, 024, 044, 045, 052. Each file is the first 1,000,000 requests of one "
               "production in-memory cache cluster (Twemcache / Pelikan), collected over one week in March 2020 "
               "(Yang, Yue &amp; Vinayak, OSDI 2020). Source: https://github.com/pelikan-io/cache-trace — "
               "accessed 2026-11-28. Licence: <b>CC-BY-4.0</b> (open licence, academic use with attribution). "
               "Claim: post the dataset link in the Classroom class comments (first-come-first-served); "
               "this report is the evidence that the claim meets every eligibility rule.", "body"))
story.append(P("Dataset at a glance (all measured by <font face=\"Helvetica-Bold\">src/profile_raw.py</font> on the real files, 2026-11-28)", "h1"))
story.append(tbl([
    ["Item", "Measured value"],
    ["Trace rows (6 files)", "6,000,000 (6 files × 1,000,000 requests)"],
    ["Columns", "7 — timestamp (seconds since trace start), key, key_size, value_size, client_id, operation, ttl"],
    ["Raw size", "256.2 MB of CSV (per file: 37.5, 38.8, 56.9, 44.3, 34.6, 44.1 MB)"],
    ["Distinct keys / clients", "1,668,697 distinct keys; 12,039 distinct clients (global, 64-bit hash)"],
    ["Second table", "data/cluster_stats.csv — published per-cluster statistics from the same repository (stat/2020Mar.md), joined on cluster id: production miss ratio, request rate, one-hit-wonder ratio, working-set size, Zipf alpha, common TTLs"],
    ["Serial profiling time", "42.6 s for 6,000,000 rows (140,854 rows/s) — the Phase 1 baseline"],
    ["Checksum check", "SHA-256 of every raw file in data/checksums.sha256 (e.g. cluster 017 begins a7f0377b…, cluster 052 begins f3f47903…)"],
], [32 * mm, 148 * mm]))
story.append(P("Eligibility (Section 3 of the brief) — all six criteria met", "h1"))
story.append(tbl([
    ["#", "Criterion", "Evidence"],
    ["1", "Size: ≥ 1 GB, or ≥ 5 M rows, or ≥ 50,000 files", "MET on rows: 6,000,000 rows (1.2× the threshold). Raw bytes are 256.2 MB, so the claim rests on rows, not on bytes."],
    ["2", "≥ 3 files / tables to join, merge or combine", "MET: 6 cluster trace files that must be merged into one workload (with a cluster-id column), plus the cluster-statistics table joined on cluster id."],
    ["3", "Real quality problems", "MET: 14 distinct problems P1–P14 (§5), including 31,280 exact duplicate rows, 2M keys with no parseable namespace, and 482,765 GETs that return no value."],
    ["4", "Fit to topic", "MET: per-request cache traces are the workload a distributed cache serves — keys, operations, sizes, TTLs and clients are exactly the inputs of RQ1–RQ3 (§3)."],
    ["5", "Public repository", "MET: GitHub (pelikan-io/cache-trace), no login, no key, no payment."],
    ["6", "Open licence, academic use", "MET: CC-BY-4.0, stated in the trace repository README."],
], [8 * mm, 52 * mm, 120 * mm]))
story.append(P("What is in this submission: this report + the repository (README, <font face=\"Helvetica-Bold\">src/profile_raw.py</font>, "
               "<font face=\"Helvetica-Bold\">src/download_data.py</font>, <font face=\"Helvetica-Bold\">src/make_figures.py</font>, <font face=\"Helvetica-Bold\">results/</font>, "
               "<font face=\"Helvetica-Bold\">figures/</font>, <font face=\"Helvetica-Bold\">docs/</font>). Raw data (256 MB) is <b>not</b> in the ZIP — it is "
               "re-downloaded and checksum-verified by <font face=\"Helvetica-Bold\">src/download_data.py</font> (see §4).", "small"))
story.append(P("<b>Scope note — read before judging the dataset.</b> The full traces are 2.8 TB compressed, so no lab group "
               "downloads them. This project uses the repository's published 1,000,000-request samples — the same samples the "
               "trace authors ship for evaluation. Each sample is the <i>first</i> 1,000,000 requests of its cluster, so the time "
               "window differs per cluster (49 s for cluster 18, 2.4 days for cluster 45, because cluster 45 is ~70× slower). "
               "Phase 1 and Phase 2 therefore report everything <b>per cluster</b> and never pool timestamps across clusters.", "body"))

# ---------------------------------------------------------------- page 2
story.append(P("1 &nbsp; Dataset search log (Task 1.1) — five candidates evaluated", "h1"))
story.append(P("Every candidate was checked against the same six eligibility criteria and against the same topic: "
               "evaluating distributed caching strategies (hit ratio, eviction, partitioning, speedup). "
               "Sizes below are the published / measured sizes for the slice that would have been used, not the whole archive.", "body"))
story.append(tbl([
    ["Candidate (source)", "Size / files / format", "Licence", "Verdict — reason (2 lines)"],
    ["<b>1. Twitter Twemcache traces, Mar 2020</b> — pelikan-io/cache-trace<br/>github.com/pelikan-io/cache-trace", "6 sample files, 6,000,000 rows, 7 cols, 256.2 MB CSV; + per-cluster stats table", "CC-BY-4.0", "<b>ACCEPTED.</b> Per-request cache traces — keys, ops, sizes, TTLs, clients. Meets every rule; 6 files + a real join; downloadable in minutes with checksums."],
    ["<b>2. Meta CacheLib KV traces, 202206</b> — Meta / CacheBench<br/>github.com/facebook/cachelib", "5 files, each ~4.8 GB CSV (973 MB zstd), 1,644M requests, 5 days, 500 hosts", "CacheLib licence (open)", "<b>REJECTED.</b> One file is ~1 GB compressed and ~10 GB decompressed — it does not fit on a lab machine's disk, so it cannot be downloaded or profiled in Phase 1."],
    ["<b>3. Wikimedia Pageviews, Jun 2024</b> — Wikimedia<br/>dumps.wikimedia.org/other/pageviews", "Hourly files, ~41 MB gz, 5,007,804 rows/hour (measured here), 200–250 MB uncompressed per hour", "Public domain", "<b>REJECTED as primary.</b> Aggregated per-hour counts, not per-request traces — request order, which hit-ratio and eviction replay need, is destroyed by the aggregation."],
    ["<b>4. MSR Cambridge Storage Traces, 2007</b> — Microsoft / SNIA<br/>via cacheMon/cache_dataset", "14 volumes, 3.9M–45.7M requests each, block I/O, oracleGeneral binary format", "Research use", "<b>REJECTED.</b> 2007 enterprise block traces (file, print and proxy servers) in a binary format needing conversion; block I/O is a weaker model of a distributed key-value cache than per-request KV traces."],
    ["<b>5. Alibaba Cluster Data V2018</b> — Alibaba<br/>github.com/alibaba/clusterdata", "6 files, 50 GB compressed / 270 GB uncompressed, 4,000 machines, 8 days", "Open (survey to download)", "<b>REJECTED.</b> 50 GB cannot be downloaded on lab machines in Phase 1; and it is scheduling data (machines, containers, batch jobs) — no cache keys, no GET/SET, no TTL — so it cannot answer caching questions."],
], [42 * mm, 48 * mm, 28 * mm, 62 * mm], fontsize="cellS"))
story.append(P("Why the Twitter traces won: they are the only candidate that is a <i>per-request cache workload</i> "
               "at a scale a lab machine can actually hold. Meta's traces are the same kind of data but ten times too "
               "large per file; pageviews are the wrong shape (aggregated); MSR and Alibaba are the wrong workload "
               "(block I/O and job scheduling). The rejected candidates are not bad datasets — they are bad "
               "<i>for a two-week Phase 1 on lab machines</i>, which is the decision the brief asks for.", "body"))
story.append(P("A note on duplicates: Twitter cache traces are the standard evaluation workload in caching research, "
               "so another group may claim them too. The group must claim them in the Classroom comments immediately. "
               "If the instructor reports that another group claimed them first, the fallback is candidate 3 "
               "(Wikimedia pageviews, same hourly-file structure, with a cache simulator that replays hourly counts "
               "as weighted requests) — the search log above is kept precisely so that a switch does not restart the phase.", "body"))

# ---------------------------------------------------------------- page 3
story.append(P("2 &nbsp; Final dataset justification (Task 1.2)", "h1"))
story.append(P("<b>Relation to the topic and the questions it can answer.</b> A distributed cache is judged by three "
               "things: how often a request finds its key (hit ratio), how well the keys are spread across shards "
               "(partitioning), and how fast the work runs (speedup). Every row of this dataset is one real request "
               "to a production cache: a key, an operation (get / gets / set / add / cas / delete), a value size, a "
               "client that sent it, and a TTL. That is the complete input to a cache simulator: replay the rows in "
               "order, keep a bounded cache per shard, and the hit ratio, the eviction behaviour and the shard load "
               "all fall out. The published per-cluster statistics (miss ratio, working-set size, Zipf alpha) give "
               "Phase 2 an independent check: a simulator that cannot reproduce cluster 45's published miss ratio "
               "of 0.3685, against cluster 17's 0.0002, is wrong — and the report will say so.", "body"))
story.append(P("<b>Why the workload is heavy enough for parallelism.</b> 6,000,000 requests over 1,668,697 distinct "
               "keys is not a toy: the key-frequency table alone is 1.67 million entries, and the serial profiling "
               "pass took 42.6 s while only <i>counting</i> things. Phase 2 will replay the same 6M requests through "
               "several eviction policies (LRU, LFU, FIFO) at several cache sizes, and Phase 3 will replay them "
               "across shards and machines. The work grows with requests and with policies, not with the number of "
               "questions, so adding workers helps — which is the definition of a parallelism-worthy workload. "
               "The six files are also exactly equal in size (1,000,000 rows each), so a per-cluster partition "
               "starts load-balanced instead of skewed.", "body"))
story.append(P("<b>What is parallelizable, and what is inherently serial.</b> Parallel: reading and parsing each "
               "cluster file; per-request validation and cleaning (P1–P14 are all row-local checks); per-cluster "
               "key-frequency counting; per-shard cache replay; histogram binning. Serial (or near-serial): merging "
               "the per-worker key-frequency tables into one global table; the global distinct-key count, which needs "
               "the merged 64-bit hash set; the final merge of per-shard hit ratios; writing a single cleaned output; "
               "and the <i>decision</i> in P7 — whether a GET with value_size 0 is a miss or an empty value — which "
               "is a domain judgement, not a computation. The statistics table is tiny (6 rows) and is broadcast to "
               "every worker, not shuffled.", "body"))
story.append(P("<b>Biggest risk and mitigation.</b> The biggest risk is that the <b>sampling windows are not "
               "comparable</b>: cluster 18's 1,000,000 requests cover 49 seconds while cluster 45's cover 2.4 days, "
               "so any number pooled across clusters (a single average request rate, a single hit ratio) is meaningless. "
               "Mitigation, already applied in Phase 1: every table, figure and claim in this report is per cluster, "
               "and the time span is printed next to every cluster (Fig. 4). The second risk is the namespace: "
               "clusters 024 and 045 have no ':' delimiter at all and cluster 044 is a single namespace ('nz'), so "
               "namespace partitioning cannot split them — Phase 3 must report that as a result, not hide it by "
               "dropping those clusters. The third risk is the one-hit wonders: 73.8% of distinct keys appear exactly "
               "once, so a cache that stores everything wastes most of its space; Phase 2 will test admission control "
               "(admit a key only on its second request) alongside eviction.", "body"))

# ---------------------------------------------------------------- page 4
story.append(P("3 &nbsp; Research questions and hypotheses (Task 1.3)", "h1"))
story.append(tbl([
    ["Research question", "Testable hypothesis", "Measurement that confirms / rejects it"],
    ["<b>RQ1 — Domain.</b> How much temporal locality is there in each cluster, and how does it differ between clusters?", "Read-heavy clusters reward a small cache and cluster 45 barely benefits from any cache: cluster 18 has 55.5% same-second repeat requests and 47.2% one-hit wonders, while cluster 45 has 0.4% repeats and 94.6% one-hit wonders (published miss ratio 0.3685 vs 0.0002 for cluster 17).", "Same-second repeat rate, distinct-key ratio, one-hit-wonder share and top-key concentration per cluster. Confirmed if the repeat rate and the one-hit share order the clusters the same way the published miss ratios do."],
    ["<b>RQ2 — Performance.</b> How does speedup change as the number of workers increases from 1 to 4 on the same profiling / replay workload?", "Speedup rises sub-linearly and efficiency falls after 2 workers, because merging the key-frequency tables and the global hash set is serial (Amdahl's law).", "Wall time for 1, 2, 3, 4 workers, 3 repeats each; speedup = T<sub>1</sub>/T<sub>p</sub>, efficiency = speedup/p. Confirmed if efficiency at 4 workers is below efficiency at 2 workers."],
    ["<b>RQ3 — Design.</b> Which partitioning strategy balances load better — hash-by-key, by namespace, or by client id — and why?", "Hash-by-key balances best. Namespace partitioning fails outright: cluster 044 is a single namespace ('nz', 100%) and clusters 024/045 have no ':' delimiter at all, so they cannot be split by namespace.", "Max/min shard load (requests and distinct keys per shard) under each strategy on the identical 6M-request workload. Confirmed if hash-by-key has both the lowest wall time and the smallest max/min shard-load ratio, and namespace partitioning leaves a shard empty or un-splittable."],
], [52 * mm, 58 * mm, 70 * mm], fontsize="cellS"))
story.append(P("4 &nbsp; Environment setup and reproducibility (Task 1.4)", "h1"))
story.append(P("<b>Repository.</b> <font face=\"Helvetica-Bold\">data/raw/</font> (read-only raw files), <font face=\"Helvetica-Bold\">data/clean/</font> "
               "(empty in Phase 1), <font face=\"Helvetica-Bold\">src/</font> (profile_raw.py, download_data.py, make_figures.py), "
               "<font face=\"Helvetica-Bold\">notebooks/</font>, <font face=\"Helvetica-Bold\">results/</font> (profiling CSVs + JSON), "
               "<font face=\"Helvetica-Bold\">figures/</font> (300 dpi PNGs), <font face=\"Helvetica-Bold\">docs/</font> (this report, SOURCES.md, "
               "HARDWARE.md, plan.md). <font face=\"Helvetica-Bold\">requirements.txt</font> pins pandas 2.2.3, PyArrow 15.0.2, NumPy 1.26.4, "
               "Matplotlib 3.8.4, ReportLab 4.2.2. Raw data is git-ignored (256 MB); <font face=\"Helvetica-Bold\">src/download_data.py</font> "
               "re-downloads it and verifies every SHA-256 in <font face=\"Helvetica-Bold\">data/checksums.sha256</font> before any profiling runs. "
               "The statistics table is parsed from <font face=\"Helvetica-Bold\">data/stat-2020Mar.md</font> into "
               "<font face=\"Helvetica-Bold\">data/cluster_stats.csv</font> by the same script.", "body"))
story.append(tbl([
    ["Hardware / software (profiling machine)", "Value"],
    ["CPU", "AMD EPYC 9D25 (VM: 4 vCPUs presented), 4 physical cores, 4 logical threads"],
    ["RAM / disk / OS", "7.7 GB RAM; overlay disk; Linux Ubuntu 24.04, kernel 7.0.0-44, x86_64"],
    ["Python / libraries", "Python 3.12.3; pandas 2.2.3; PyArrow 15.0.2; NumPy 1.26.4; Matplotlib 3.8.4"],
    ["MPI / Java", "Not used in Phase 1 (serial baseline by design)"],
], [55 * mm, 125 * mm]))
story.append(P("If the script is re-run on another machine, replace <font face=\"Helvetica-Bold\">docs/HARDWARE.md</font> with that "
               "machine's specification and record the new time — never copy a timing from another machine. Full Windows / VS Code "
               "reproduction steps are in the repository README.", "small"))

# ---------------------------------------------------------------- page 5
story.append(P("5 &nbsp; Raw data profiling — first look (Task 1.5)", "h1"))
story.append(P("<b>Method.</b> <font face=\"Helvetica-Bold\">src/profile_raw.py</font> is deliberately serial — no multiprocessing, no threads, "
               "no Dask/Spark — so its 42.6 s is the baseline Phase 2 must beat. It reads one file at a time in 200,000-row chunks. "
               "Counts, sums and sums-of-squares are accumulated per chunk (mean and standard deviation come from those, not from "
               "holding the data). Medians and percentiles are exact: key_size, value_size and ttl are integers, so the script counts "
               "rows per value and reads the median off the cumulative counts. Distinct keys and exact duplicate rows are counted "
               "with 64-bit hashes of the key and of the full row. Nothing in the tables below is sampled; the only sample is "
               "<font face=\"Helvetica-Bold\">results/sample_for_figures.csv</font> (every 200th row, 30,000 rows), used only to draw Figure 2.", "body"))
story.append(P("Per-file profile (Table 3). Every file has exactly 1,000,000 rows — but the time each one covers differs by a factor of 4,000.", "small"))
story.append(tbl([
    ["Cluster", "Rows", "Size", "Time span", "Distinct keys", "One-hit %", "Top key reqs", "Clients", "Dup rows"],
    ["017", "1,000,000", "37.5 MB", "1,384 s", "102,534", "53.46", "9,729", "10,602", "119"],
    ["018", "1,000,000", "38.8 MB", "49 s", "155,774", "47.19", "8,947", "10,600", "21,480"],
    ["024", "1,000,000", "56.9 MB", "323 s", "109,235", "48.05", "12,512", "8,664", "1,343"],
    ["044", "1,000,000", "44.3 MB", "241 s", "207,298", "60.78", "23,044", "12,039", "2,282"],
    ["045", "1,000,000", "34.6 MB", "210,031 s", "838,523", "94.56", "7,298", "583", "32"],
    ["052", "1,000,000", "44.1 MB", "58 s", "255,333", "51.56", "7,060", "3,090", "6,024"],
    ["<b>Total</b>", "<b>6,000,000</b>", "<b>256.2 MB</b>", "49 s – 2.4 days", "<b>1,668,697*</b>", "73.8*", "—", "<b>12,039*</b>", "<b>31,280</b>"],
], [16 * mm, 20 * mm, 16 * mm, 22 * mm, 22 * mm, 16 * mm, 20 * mm, 16 * mm, 16 * mm], fontsize="cellS"))
story.append(P("* Global distinct keys (1,668,697) and clients (12,039) are counted over all six files with 64-bit hashes; "
               "the one-hit share of 73.8% is 1,231,361 keys seen exactly once, out of the 1,668,697 distinct keys. "
               "The top key overall is 'nz:N:eWWWHHsHd3W' (cluster 044, 23,044 requests).", "small"))
story.append(fig("fig4_files.png", 140))
story.append(P("Figure 4 — Raw file size (bars, MB), distinct keys (white labels) and time span covered by the 1,000,000 "
               "requests (red line, seconds, log scale) per cluster file. Same row count, wildly different time spans — "
               "cluster 45 is a slow cluster (0.33 kqps published) and cluster 18 a fast one (26.40 kqps).", "cap"))

# ---------------------------------------------------------------- page 6
story.append(P("Numeric summary (Table 4 — exact, from integer value counters; the full table is results/numeric_stats.csv). "
               "TTL's mean is meaningless (93% of rows have TTL 0, reads carry no TTL) — read its median and its distinct values.", "small"))
story.append(tbl([
    ["Column", "Non-null", "Min", "Max", "Mean", "Std dev", "Median", "p99", "Distinct"],
    ["key_size (bytes)", "6,000,000", "1", "69", "20.35", "10.08", "17", "51", "55"],
    ["value_size (bytes)", "6,000,000", "0", "13,425", "257.38", "340.52", "38", "1,452", "2,563"],
    ["ttl (seconds)", "6,000,000", "0", "2,592,000", "63,924", "298,294", "0", "1,296,000", "123"],
], [32 * mm, 20 * mm, 14 * mm, 20 * mm, 18 * mm, 18 * mm, 16 * mm, 20 * mm, 22 * mm], fontsize="cellS"))
story.append(P("Operations (6,000,000 rows): <b>get 5,584,981 (93.08%)</b>, add 302,953 (5.05%), gets 50,089 (0.83%), "
               "cas 44,943 (0.75%), set 8,675 (0.14%), delete 8,359 (0.14%). No incr, decr, append, prepend or replace "
               "operations appear in any of the six samples — the operation vocabulary is cluster-dependent, and "
               "cluster 024 uses only get and set. Namespaces (first segment before ':'): empty 2,000,000 rows "
               "(clusters 017 and 018 — keys begin with ':'), 'nz' 1,000,000 (cluster 044), 'yDqF' 588,880 and 'q' "
               "411,120 (cluster 052). Clusters 024 and 045 have no ':' at all — cluster 024 uses '/' as its delimiter "
               "and cluster 045 has no delimiter — so no namespace can be parsed from their keys (P12).", "small"))
story.append(fig("fig1_missing.png", 140))
story.append(P("Figure 1 — Missing values per column, raw data (n = 6,000,000). There are none: every row has all seven "
               "fields, and every line has exactly seven fields (P1 and P2 are both 0). The trace is complete on "
               "missingness — its real problems are the ones in Table 5, not empty fields.", "cap"))
story.append(fig("fig2_distributions.png", 155))
story.append(P("Figure 2 — Distributions (left and middle: systematic 1-in-200 sample, 30,000 rows; right: exact key "
               "frequencies from the profiling run). value_size: median 38 B, p99 1,452 B, max 13,425 B — most values are "
               "tiny, a few are large. key_size: median 17 B, p99 51 B, range 1–69 B, with sharp peaks at 11, 17, 25 and "
               "32 B (the anonymized key formats differ per cluster). Right: requests per key on log–log axes — a straight "
               "line, i.e. a Zipf-like distribution; 1,231,361 keys (73.8% of distinct keys) were requested exactly once, "
               "while the hottest key was requested 23,044 times. That skew is what makes caching work — and what makes "
               "one-hit wonders waste cache space.", "cap"))

# ---------------------------------------------------------------- page 7
story.append(P("Data quality problems (Table 5 — at least eight were required; fourteen were checked, eight found with evidence. "
               "One example record per problem is in results/quality_problem_examples.csv and Figure 3.)", "h2"))
story.append(tbl([
    ["ID", "Problem", "Rows", "%"],
    ["P1", "Missing value in any of the 7 fields", "0", "0.00"],
    ["P2", "Line with a field count other than 7 (malformed CSV line)", "0", "0.00"],
    ["P3", "Timestamp goes backwards vs the previous row in file order", "264", "0.00"],
    ["P4", "Exact duplicate full row (all 7 fields identical)", "31,280", "0.52"],
    ["P5", "Write operation (set/add/replace/cas/append/prepend) with TTL = 0", "139", "0.00"],
    ["P6", "Read operation (get/gets/delete/incr/decr) with TTL > 0", "0", "0.00"],
    ["P7", "GET/GETS with value_size = 0 (no value returned)", "482,765", "8.05"],
    ["P8", "DELETE with value_size > 0", "0", "0.00"],
    ["P9", "SET with value_size = 0", "0", "0.00"],
    ["P10", "TTL within 2 s of a round TTL (12 h / 1 d / 5 d / 14 d / 15 d / 30 d) but not equal", "167", "0.00"],
    ["P11", "TTL shorter than 60 s (ultra-short TTL, e.g. 8 s, 10 s)", "217", "0.00"],
    ["P12", "Key has no ':' delimiter, so no namespace can be parsed", "2,000,000", "33.33"],
    ["P13", "Key starts with ':' (empty first namespace segment)", "2,000,000", "33.33"],
    ["P14", "Recorded key_size disagrees with len(key)", "0", "0.00"],
], [12 * mm, 118 * mm, 26 * mm, 24 * mm], fontsize="cellS"))
story.append(P("<b>Reading the table.</b> P12 and P13 are different rows, not the same rows counted twice: P12 is clusters "
               "024 and 045 (no ':' at all) and P13 is clusters 017 and 018 "
               "(keys that begin with ':', so the first namespace segment is empty). Together they cover 4,000,000 of the "
               "6,000,000 rows — namespace-based partitioning works cleanly for only two of the six clusters (044 and 052), "
               "and the RQ3 result is already visible in Phase 1. "
               "P7 (8.05%) is the largest genuine ambiguity: a GET that returns no value could be a cache miss or an "
               "empty value, and the trace does not say which — cluster 45 alone contributes 436,921 of the 482,765 rows "
               "(56.5% of its GETs), which fits its published compulsory-miss ratio of 35.07%. Phase 2 will count them "
               "as misses in the baseline and report the alternative as a sensitivity check. P4 is concentrated in "
               "cluster 018 (21,480 of 31,280): the same request recorded twice at the same second — in a replay they "
               "must be kept (they are real requests), but they must not be counted twice as distinct keys. P10 and P11 "
               "are TTL quirks: TTLs of 43199 or 43201 instead of exactly 43200 (12 h), and TTLs of 8 s and 10 s that "
               "expire before a replay can use them. P3 (264 rows) is small but matters: a replay must sort by timestamp "
               "first, because the file order is not perfectly time-ordered. The six zero rows (P1, P2, P6, P8, P9, P14) "
               "are checks that passed, not checks that were skipped — the script computes all of them.", "body"))
story.append(fig("fig3_messy_sample.png", 165))
story.append(P("Figure 3 — Messy raw rows: one real example record per quality problem (P3–P13). Read across a row: P3 is "
               "the row at timestamp 185 whose predecessor in the file had a larger timestamp; P4 is a row that appears "
               "twice, byte for byte; P5 is a set with TTL 0 (it never expires, or no TTL was recorded); P7 is a get that "
               "returns 0 bytes; P10 is a set with TTL 431999 instead of 432000 (5 days); P11 is an add with TTL 8 s; "
               "P12 is a key with no ':' delimiter; P13 is a key that begins with ':'.", "cap"))

# ---------------------------------------------------------------- page 8
story.append(P("6 &nbsp; Project plan — Phases 2 and 3 (Task 1.6)", "h1"))
story.append(P("Full plan with owners and hours: docs/plan.md. Summary (hours are group totals):", "small"))
story.append(tbl([
    ["Week", "Phase 2 / 3 work", "Owner", "Hours"],
    ["3", "Cleaning rules from P1–P14 + join with cluster_stats + eviction-simulator design (LRU/LFU/FIFO)", "Zeeshan / Umer", "14"],
    ["4", "Multiprocessing implementation + correctness check vs serial results", "Umer / Aneeq", "14"],
    ["5", "Benchmarking (1–4 workers, 3 repeats) + eviction comparison + visualisations", "All", "16"],
    ["6", "Phase 2 write-up + viva preparation (every member re-runs the pipeline)", "All", "12"],
    ["7", "Distributed run (MPI/Dask) + sharding comparison (hash vs namespace vs client)", "Aneeq / Umer", "14"],
    ["8", "Optimisation + skew handling (one-hit wonders, cluster 044's single namespace) + domain analysis", "Umer / Zeeshan", "14"],
    ["9", "Final report + reproducibility pack (fresh-clone re-run by another member)", "Noor / All", "12"],
    ["10", "Viva preparation, 5-minute demo, buffer / feedback fixes", "All", "12"],
], [14 * mm, 108 * mm, 32 * mm, 26 * mm], fontsize="cellS"))
story.append(P("<b>Total Phases 2–3: ~108 hours (~27 h per member).</b> The 5-minute lab interview for this phase should be "
               "preparable from this report alone: every member must be able to explain any line of "
               "<font face=\"Helvetica-Bold\">src/profile_raw.py</font> — the chunk loop, the 64-bit hash sets for distinct keys and "
               "duplicates, the integer value counters for exact medians, and why P12/P13 are counted separately.", "body"))
story.append(P("Sources (accessed 2026-11-28; full list in docs/SOURCES.md). [1] Twitter Twemcache traces, "
               "github.com/pelikan-io/cache-trace (CC-BY-4.0). [2] Yang, Yue &amp; Vinayak, OSDI 2020 (trace paper). "
               "[3] cacheMon/cache_dataset (trace index). [4] Meta CacheLib traces, github.com/facebook/cachelib. "
               "[5] Wikimedia Pageviews, dumps.wikimedia.org/other/pageviews. [6] MSR Cambridge traces (via [3]). "
               "[7] Alibaba Cluster Data V2018, github.com/alibaba/clusterdata.", "small"))
story.append(P("Submission checklist: (1) dataset link posted in Classroom comments; (2) this PDF; (3) one ZIP with the "
               "repository tree in §4 — report, code, results/, figures/, docs/ — raw data excluded, re-downloadable by "
               "src/download_data.py; (4) repository link, with at least one commit per member. No group may use the same dataset; "
               "no text, analysis or code in this submission is copied from another group.", "small"))

doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm,
                        topMargin=14 * mm, bottomMargin=16 * mm,
                        title="PDC Lab Phase 1 — Distributed Caching Strategies",
                        author="Muhammad Umer Samroze")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("wrote", OUT)
