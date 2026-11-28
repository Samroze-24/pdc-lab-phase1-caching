"""
Build the four Phase 1 figures (300 dpi) from the profiling results.

Run from the repository root, after src/profile_raw.py:
    python src/make_figures.py

Inputs (all in results/, all produced by the profiling script):
  * missing_values.csv, numeric_stats.csv, profiling_per_file.csv
  * key_frequency.csv (requests-per-key histogram per cluster)
  * sample_for_figures.csv (every 200th row — figures only)
Messy example rows for Figure 3 are found by a fresh scan of the
raw files (first occurrence of each problem), so every row shown is
a real row from the data.

Outputs: figures/fig1_missing.png ... figures/fig4_files.png
"""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
RAW = ROOT / "data" / "raw"
FIG = ROOT / "figures"
FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({"font.size": 10, "axes.titlesize": 12,
                     "axes.labelsize": 10, "figure.dpi": 300})
ROUND_TTLS = [43200, 86400, 432000, 1209600, 1296000, 2592000]


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=300)
    plt.close(fig)
    print("wrote", FIG / name)


def fig1_missing():
    df = pd.read_csv(RES / "missing_values.csv")
    df = df.sort_values("missing_pct", ascending=True)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.barh(df["column"], df["missing_pct"], color="#1f4e79")
    for i, v in enumerate(df["missing_pct"]):
        ax.text(v + 0.02, i, f"{v:.2f}%", va="center", fontsize=9)
    ax.set_xlim(0, 0.6)
    ax.set_xlabel("Rows missing (%)")
    ax.set_ylabel("Column")
    ax.set_title("Figure 1 — Missing values per column, raw data (n = 6,000,000 rows)")
    ax.grid(axis="x", alpha=0.3)
    save(fig, "fig1_missing.png")


def fig2_distributions():
    stats = pd.read_csv(RES / "numeric_stats.csv", index_col="column")
    samp = pd.read_csv(RES / "sample_for_figures.csv")
    kf = pd.read_csv(RES / "key_frequency.csv")
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.6))
    # value_size: heavily skewed, log y-axis; 99.9% of the sample is <= 1452
    ax = axes[0]
    vs = samp["value_size"]
    ax.hist(vs[vs <= 1500], bins=50, color="#1f4e79", edgecolor="white", linewidth=0.3)
    ax.set_yscale("log")
    ax.set_xlabel("value_size (bytes, clipped at 1,500)")
    ax.set_ylabel("Sampled rows (count, log scale)")
    ax.set_title("value_size")
    ax.grid(axis="y", alpha=0.3)
    # key_size
    ax = axes[1]
    ks = samp["key_size"]
    ax.hist(ks, bins=range(0, 71, 2), color="#1f4e79", edgecolor="white", linewidth=0.3)
    ax.set_xlabel("key_size (bytes)")
    ax.set_ylabel("Sampled rows (count)")
    ax.set_title("key_size")
    ax.grid(axis="y", alpha=0.3)
    # requests per key (log-log), one line per cluster
    ax = axes[2]
    for cluster, g in kf.groupby("cluster"):
        ax.plot(g["requests_per_key"], g["n_keys"], marker=".", markersize=3,
                linewidth=1, label=f"cluster {cluster}")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Requests per key (log scale)")
    ax.set_ylabel("Number of keys (log scale)")
    ax.set_title("Requests per key")
    ax.legend(fontsize=7, loc="lower left")
    ax.grid(alpha=0.3)
    fig.suptitle("Figure 2 — Raw distributions: object sizes and key popularity",
                 fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(FIG / "fig2_distributions.png", dpi=300)
    plt.close(fig)
    print("wrote", FIG / "fig2_distributions.png")


def find_examples():
    """First real row for each problem that needs a visual example."""
    need = {"P3", "P4", "P5", "P7", "P10", "P11", "P12", "P13"}
    found = {}
    files = sorted(RAW.glob("twitter_cluster*.csv"))
    for path in files:
        seen = set()
        prev_ts = None
        with open(path, newline="") as f:
            for row in csv.reader(f):
                if len(row) != 7:
                    continue
                ts, key, ksz, vsz, cli, op, ttl = row
                ts, ksz, vsz, ttl = int(ts), int(ksz), int(vsz), int(ttl)
                if "P3" in need and prev_ts is not None and ts < prev_ts:
                    found.setdefault("P3", [path.name] + row)
                prev_ts = ts
                line = ",".join(row)
                if "P4" in need and line in seen:
                    found.setdefault("P4", [path.name] + row)
                seen.add(line)
                if "P5" in need and op in ("set", "add", "replace", "cas",
                                           "append", "prepend") and ttl == 0:
                    found.setdefault("P5", [path.name] + row)
                if "P7" in need and op in ("get", "gets") and vsz == 0:
                    found.setdefault("P7", [path.name] + row)
                if "P10" in need and ttl > 0 and any(
                        abs(ttl - rt) in (1, 2) for rt in ROUND_TTLS):
                    found.setdefault("P10", [path.name] + row)
                if "P11" in need and 0 < ttl < 60:
                    found.setdefault("P11", [path.name] + row)
                if "P12" in need and ":" not in key:
                    found.setdefault("P12", [path.name] + row)
                if "P13" in need and key.startswith(":"):
                    found.setdefault("P13", [path.name] + row)
                if len(found) == len(need):
                    return found
        if len(found) == len(need):
            break
    return found


def fig3_messy_sample():
    ex = find_examples()
    order = ["P3", "P4", "P5", "P7", "P10", "P11", "P12", "P13"]
    cols = ["id", "file", "timestamp", "key", "key_size", "value_size",
            "client_id", "operation", "ttl"]
    rows = []
    for pid in order:
        if pid in ex:
            rows.append([pid] + ex[pid])
    show = pd.DataFrame(rows, columns=cols)
    show["key"] = show["key"].str.slice(0, 28)
    show["file"] = show["file"].str.replace("twitter_cluster", "c").str.replace(".csv", "")
    fig, ax = plt.subplots(figsize=(12, 4.4))
    ax.axis("off")
    ax.set_title("Figure 3 — Messy raw rows: one example record per quality problem",
                 fontsize=12, pad=14)
    table = ax.table(cellText=show.values, colLabels=show.columns,
                     loc="center", cellLoc="left")
    table.auto_set_font_size(False)
    table.set_fontsize(7)
    table.scale(1, 1.6)
    for (r, c), cell in table.get_celld().items():
        if r == 0:
            cell.set_facecolor("#1f4e79")
            cell.set_text_props(color="white", weight="bold")
        elif r % 2 == 0:
            cell.set_facecolor("#eef3f8")
    save(fig, "fig3_messy_sample.png")


def fig4_files():
    df = pd.read_csv(RES / "profiling_per_file.csv")
    labels = ["c017", "c018", "c024", "c044", "c045", "c052"]
    fig, ax1 = plt.subplots(figsize=(10, 5.5))
    bars = ax1.bar(labels, df["size_mb"], color="#1f4e79")
    for b, v, dk in zip(bars, df["size_mb"], df["distinct_keys"]):
        ax1.text(b.get_x() + b.get_width() / 2, v + 1,
                 f"{v:.1f} MB", ha="center", fontsize=9)
        ax1.text(b.get_x() + b.get_width() / 2, v / 2,
                 f"{dk:,} distinct\nkeys", ha="center", va="center",
                 fontsize=8, color="white")
    ax1.set_ylim(0, 65)
    ax1.set_ylabel("Raw file size (MB)")
    ax1.set_xlabel("Cluster (each file = the first 1,000,000 requests of that cluster)")
    ax2 = ax1.twinx()
    ax2.plot(labels, df["ts_span_s"], "o-", color="#c0392b")
    for x, y in zip(labels, df["ts_span_s"]):
        ax2.text(x, y * 1.25 + 2000, f"{y:,} s", ha="center", fontsize=9,
                 color="#c0392b")
    ax2.set_yscale("log")
    ax2.set_ylabel("Time span covered by the 1M requests (seconds, log scale)")
    ax1.set_title("Figure 4 — File size, distinct keys and time span per cluster file")
    ax1.grid(axis="y", alpha=0.3)
    save(fig, "fig4_files.png")


if __name__ == "__main__":
    fig1_missing()
    fig2_distributions()
    fig3_messy_sample()
    fig4_files()
    print("All figures written to figures/ at 300 dpi.")
