"""
Serial profiling of the raw Twitter Twemcache trace samples (Phase 1, Task 1.5).

Run from the repository root:
    python src/profile_raw.py

Inputs (data/raw/, read-only, never edited):
  * twitter_cluster{017,018,024,044,045,052}.csv — 1,000,000 rows each,
    7 columns, no header:
        timestamp, key, key_size, value_size, client_id, operation, ttl
    timestamp is seconds since the start of that cluster's week-long
    trace (relative, not a calendar date). The samples are the FIRST
    1,000,000 requests of each cluster, so the time window they cover
    differs per cluster (49 s for cluster 18, 2.4 days for cluster 45).
  * data/cluster_stats.csv — the published per-cluster statistics
    (stat/2020Mar.md from the same repository), joined on cluster id
    for reference only; every number in this script is measured from
    the trace files themselves.

This script is deliberately SERIAL: one file at a time, 200,000-row
chunks, no multiprocessing, no Dask/Spark. Its wall time is the
Phase 1 baseline that Phase 2 must beat. Medians and percentiles are
exact (integer value counters), duplicates are exact full-row hashes,
distinct keys are exact 64-bit hashes — nothing is sampled except the
rows saved for the figures (every 200th row).

Quality problems (all counted with vectorised pandas masks):
  P1  a field is missing (empty) in a row
  P2  a line has a field count other than 7 (malformed CSV line)
  P3  timestamp goes backwards vs the previous row in file order
  P4  exact duplicate full row (all 7 fields identical)
  P5  write operation (set/add/replace/cas/append/prepend) with TTL = 0
  P6  read operation (get/gets/delete/incr/decr) with TTL > 0
  P7  GET/GETS with value_size = 0 (no value returned)
  P8  DELETE with value_size > 0
  P9  SET with value_size = 0
  P10 TTL within 2 s of a round TTL (12 h / 1 d / 5 d / 14 d / 15 d / 30 d)
      but not equal to it (off-by-one TTLs, e.g. 43199 or 43201)
  P11 TTL shorter than 60 s (ultra-short TTL, e.g. 8 s, 10 s)
  P12 key has no ':' delimiter, so no namespace can be parsed from it
  P13 key starts with ':' (empty first namespace segment)
  P14 recorded key_size disagrees with len(key) of the anonymised key
"""

import json
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

COLS = ["timestamp", "key", "key_size", "value_size", "client_id",
        "operation", "ttl"]
NUMERIC = ["key_size", "value_size", "ttl"]
WRITE_OPS = ["set", "add", "replace", "cas", "append", "prepend"]
READ_OPS = ["get", "gets", "delete", "incr", "decr"]
KNOWN_OPS = set(WRITE_OPS + READ_OPS)
ROUND_TTLS = [43200, 86400, 432000, 1209600, 1296000, 2592000]  # 12h,1d,5d,14d,15d,30d
FILES = {f"twitter_cluster{c}.csv": c
         for c in ("017", "018", "024", "044", "045", "052")}

LABELS = {
    "P1": "Missing value in any of the 7 fields",
    "P2": "Line with a field count other than 7 (malformed CSV line)",
    "P3": "Timestamp goes backwards vs the previous row in file order",
    "P4": "Exact duplicate full row (all 7 fields identical)",
    "P5": "Write operation (set/add/replace/cas/append/prepend) with TTL = 0",
    "P6": "Read operation (get/gets/delete/incr/decr) with TTL > 0",
    "P7": "GET/GETS with value_size = 0 (no value returned)",
    "P8": "DELETE with value_size > 0",
    "P9": "SET with value_size = 0",
    "P10": "TTL within 2 s of a round TTL but not equal to it",
    "P11": "TTL shorter than 60 s (ultra-short TTL)",
    "P12": "Key has no ':' delimiter, so no namespace can be parsed",
    "P13": "Key starts with ':' (empty first namespace segment)",
    "P14": "Recorded key_size disagrees with len(key)",
}


def line_scan(path):
    """Cheap pre-pass: count lines, and lines whose comma count is not 6."""
    n_lines = 0
    bad_lines = 0
    with open(path, "rb") as f:
        for line in f:
            n_lines += 1
            if line.count(b",") != 6:
                bad_lines += 1
    return n_lines, bad_lines


def main():
    t0 = time.time()
    total_rows = 0
    missing = Counter()
    num_sum = {c: 0.0 for c in NUMERIC}
    num_sumsq = {c: 0.0 for c in NUMERIC}
    num_min = {c: None for c in NUMERIC}
    num_max = {c: None for c in NUMERIC}
    value_counter = {c: Counter() for c in NUMERIC}
    op_counter = Counter()
    ns_counter = Counter()
    problems = defaultdict(int)
    examples = {}
    per_file = []
    key_freq_rows = []          # (cluster, requests_per_key, n_keys)
    sample_rows = []
    global_key_hashes = set()
    global_clients = set()
    stats = pd.read_csv(ROOT / "data" / "cluster_stats.csv")
    stats_by_cluster = {int(r["cluster"]): r for _, r in stats.iterrows()}

    def count_problem(pid, mask, df):
        n = int(mask.sum())
        problems[pid] += n
        if n and pid not in examples:
            r = df[mask].iloc[0]
            examples[pid] = {k: str(v) for k, v in r.items()}

    for fname, cluster in FILES.items():
        path = RAW / fname
        n_lines, bad_lines = line_scan(path)
        problems["P2"] += bad_lines
        rows = 0
        ts_min = None
        ts_max = None
        prev_ts = None
        out_of_order = 0
        key_hashes = set()
        key_freq = Counter()
        row_hashes = set()
        tskop_hashes = set()
        repeat_tskop = 0
        clients = set()
        file_size = path.stat().st_size
        for chunk in pd.read_csv(path, header=None, names=COLS, chunksize=200_000,
                                 dtype={"timestamp": "int64", "key": "object",
                                        "key_size": "int64", "value_size": "int64",
                                        "client_id": "object", "operation": "object",
                                        "ttl": "int64"}):
            rows += len(chunk)
            # ---- missing values ----
            for c in COLS:
                missing[c] += int(chunk[c].isna().sum())
            problems["P1"] += int(chunk.isna().any(axis=1).sum())
            # ---- numeric accumulators + exact value counters ----
            for c in NUMERIC:
                s = chunk[c]
                num_sum[c] += float(s.sum())
                num_sumsq[c] += float((s.astype("float64") ** 2).sum())
                num_min[c] = s.min() if num_min[c] is None else min(num_min[c], s.min())
                num_max[c] = s.max() if num_max[c] is None else max(num_max[c], s.max())
                value_counter[c].update(Counter(s.tolist()))
            # ---- timestamps ----
            ts = chunk["timestamp"]
            ts_min = ts.min() if ts_min is None else min(ts_min, ts.min())
            ts_max = ts.max() if ts_max is None else max(ts_max, ts.max())
            vals = ts.tolist()
            for i, v in enumerate(vals):
                prev = prev_ts if i == 0 else vals[i - 1]
                if prev is not None and v < prev:
                    out_of_order += 1
            prev_ts = vals[-1]
            # ---- operations, clients, namespaces ----
            op_counter.update(Counter(chunk["operation"].tolist()))
            clients.update(chunk["client_id"].dropna().unique().tolist())
            has_colon = chunk["key"].str.contains(":", regex=False)
            problems["P12"] += int((~has_colon).sum())
            problems["P13"] += int(chunk["key"].str.startswith(":").sum())
            ns = chunk.loc[has_colon, "key"].str.split(":", n=1).str[0]
            ns_counter.update(Counter(ns.tolist()))
            # ---- distinct keys, key frequency, repeats, duplicates ----
            kh = pd.util.hash_pandas_object(chunk["key"], index=False)
            key_hashes.update(kh.tolist())
            key_freq.update(Counter(kh.tolist()))
            rh = pd.util.hash_pandas_object(chunk, index=False)
            before = len(row_hashes)
            row_hashes.update(rh.tolist())
            problems["P4"] += len(chunk) - (len(row_hashes) - before)
            th = pd.util.hash_pandas_object(
                chunk[["timestamp", "key", "operation"]], index=False)
            before = len(tskop_hashes)
            tskop_hashes.update(th.tolist())
            repeat_tskop += len(chunk) - (len(tskop_hashes) - before)
            # ---- the remaining problems (vectorised masks) ----
            is_write = chunk["operation"].isin(WRITE_OPS)
            is_read = chunk["operation"].isin(READ_OPS)
            count_problem("P5", is_write & (chunk["ttl"] == 0), chunk)
            count_problem("P6", is_read & (chunk["ttl"] > 0), chunk)
            count_problem("P7", chunk["operation"].isin(["get", "gets"])
                          & (chunk["value_size"] == 0), chunk)
            count_problem("P8", (chunk["operation"] == "delete")
                          & (chunk["value_size"] > 0), chunk)
            count_problem("P9", (chunk["operation"] == "set")
                          & (chunk["value_size"] == 0), chunk)
            ttl = chunk["ttl"]
            off_by = pd.Series(False, index=chunk.index)
            for rt in ROUND_TTLS:
                off_by |= (ttl - rt).abs().isin([1, 2])
            count_problem("P10", (ttl > 0) & off_by, chunk)
            count_problem("P11", (ttl > 0) & (ttl < 60), chunk)
            count_problem("P14", chunk["key_size"] != chunk["key"].str.len(), chunk)
            sample_rows.append(chunk.iloc[::200].copy())
        problems["P3"] += out_of_order
        total_rows += rows
        global_key_hashes.update(key_hashes)
        global_clients.update(clients)
        one_hit = sum(1 for v in key_freq.values() if v == 1)
        top_hashes = {h for h, _ in key_freq.most_common(5)}
        top_key_by_hash = {}
        for chunk in pd.read_csv(path, header=None, names=COLS, chunksize=200_000,
                                 usecols=["key"]):
            kh = pd.util.hash_pandas_object(chunk["key"], index=False)
            mask = kh.isin(top_hashes)
            for h, k in zip(kh[mask].tolist(), chunk.loc[mask, "key"].tolist()):
                top_key_by_hash.setdefault(int(h), k)
            if len(top_key_by_hash) == len(top_hashes):
                break
        top_key_hash, top_key_n = key_freq.most_common(1)[0]
        top_key = top_key_by_hash.get(int(top_key_hash))
        freq_hist = Counter(key_freq.values())
        for freq, n_keys in sorted(freq_hist.items()):
            key_freq_rows.append({"cluster": cluster,
                                  "requests_per_key": int(freq),
                                  "n_keys": int(n_keys)})
        per_file.append({
            "file": fname, "cluster": cluster, "rows": rows,
            "lines_in_file": n_lines, "size_mb": round(file_size / 1e6, 1),
            "ts_min": int(ts_min), "ts_max": int(ts_max),
            "ts_span_s": int(ts_max - ts_min),
            "distinct_keys": len(key_hashes),
            "one_hit_wonder_keys": one_hit,
            "one_hit_wonder_pct": round(100 * one_hit / len(key_hashes), 2),
            "top_key": top_key, "top_key_requests": int(top_key_n),
            "distinct_clients": len(clients),
            "exact_duplicate_rows": problems["P4"] - sum(
                p["exact_duplicate_rows"] for p in per_file),
            "out_of_order_timestamps": out_of_order,
            "same_second_repeats": repeat_tskop,
        })
        print(f"{fname}: {rows} rows, {len(key_hashes)} distinct keys, "
              f"ts {ts_min}..{ts_max} ({ts_max - ts_min} s)")

    elapsed = time.time() - t0
    # ---- numeric stats from exact counters ----
    stats_rows = []
    for c in NUMERIC:
        cnt = value_counter[c]
        n = sum(cnt.values())
        mean = num_sum[c] / n
        var = num_sumsq[c] / n - mean ** 2
        cum, med = 0, None
        p25 = p75 = p99 = None
        for v in sorted(cnt):
            cum += cnt[v]
            if med is None and cum >= (n + 1) / 2:
                med = v
            if p25 is None and cum >= 0.25 * n:
                p25 = v
            if p75 is None and cum >= 0.75 * n:
                p75 = v
            if p99 is None and cum >= 0.99 * n:
                p99 = v
        stats_rows.append({"column": c, "non_null": n,
                           "missing": int(missing[c]),
                           "missing_pct": round(100 * missing[c] / total_rows, 4),
                           "min": int(num_min[c]), "max": int(num_max[c]),
                           "mean": round(mean, 4),
                           "std": round(float(np.sqrt(max(var, 0.0))), 4),
                           "distinct": len(cnt), "median": med,
                           "p25": p25, "p75": p75, "p99": p99})
    summary = {
        "dataset": "Twitter Twemcache anonymized cache request traces, Mar 2020, "
                   "clusters 017/018/024/044/045/052 (1M-request samples)",
        "access_date": "2026-11-28",
        "licence": "CC-BY-4.0 (pelikan-io/cache-trace)",
        "total_rows": total_rows,
        "total_files": len(FILES),
        "columns": len(COLS),
        "column_names": COLS,
        "total_raw_size_mb": round(sum(p["size_mb"] for p in per_file), 1),
        "distinct_keys_global": len(global_key_hashes),
        "distinct_clients_global": len(global_clients),
        "same_second_repeats_total": sum(p["same_second_repeats"] for p in per_file),
        "serial_profiling_seconds": round(elapsed, 1),
        "serial_profiling_rows_per_second": round(total_rows / elapsed),
        "cluster_stats_join": {str(k): {kk: str(vv) for kk, vv in v.items()
                               if kk != "cluster"}
                               for k, v in stats_by_cluster.items()},
    }
    (RESULTS / "profiling_summary.json").write_text(json.dumps(summary, indent=2))
    pd.DataFrame(per_file).to_csv(RESULTS / "profiling_per_file.csv", index=False)
    pd.DataFrame([{"column": c, "missing": int(missing[c]),
                   "missing_pct": round(100 * missing[c] / total_rows, 4)}
                  for c in COLS]).to_csv(RESULTS / "missing_values.csv", index=False)
    pd.DataFrame(stats_rows).to_csv(RESULTS / "numeric_stats.csv", index=False)
    pd.DataFrame([{"id": pid, "problem": LABELS[pid],
                   "rows": int(problems.get(pid, 0)),
                   "pct": round(100 * problems.get(pid, 0) / total_rows, 4)}
                  for pid in LABELS]).to_csv(RESULTS / "quality_problems.csv", index=False)
    pd.DataFrame([{"id": pid, **ex} for pid, ex in examples.items()]).to_csv(
        RESULTS / "quality_problem_examples.csv", index=False)
    pd.DataFrame([{"namespace": k, "rows": int(v)}
                  for k, v in ns_counter.most_common()]).to_csv(
        RESULTS / "namespaces.csv", index=False)
    pd.DataFrame([{"operation": k, "rows": int(v)}
                  for k, v in op_counter.most_common()]).to_csv(
        RESULTS / "operations.csv", index=False)
    pd.DataFrame(key_freq_rows).to_csv(RESULTS / "key_frequency.csv", index=False)
    pd.concat(sample_rows).to_csv(RESULTS / "sample_for_figures.csv", index=False)
    log = [f"Serial profiling finished in {elapsed:.1f} s "
           f"({total_rows} rows, {total_rows / elapsed:,.0f} rows/s)",
           f"Total rows: {total_rows}",
           f"Distinct keys (global, 64-bit hash): {len(global_key_hashes)}"]
    for pid in LABELS:
        log.append(f"{pid}: {problems.get(pid, 0)} rows "
                   f"({100 * problems.get(pid, 0) / total_rows:.4f}%) -- {LABELS[pid]}")
    (RESULTS / "profiling_log.txt").write_text("\n".join(log) + "\n")
    print("\n".join(log))


if __name__ == "__main__":
    main()
