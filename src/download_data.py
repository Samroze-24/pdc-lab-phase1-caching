"""
Download the raw Twitter Twemcache trace samples (Phase 1).

Run from the repository root:
    python src/download_data.py

Downloads the first-1,000,000-request samples of clusters
017, 018, 024, 044, 045 and 052 from the pelikan-io/cache-trace
repository (GitHub, CC-BY-4.0), plus the published per-cluster
statistics table (stat/2020Mar.md), which is parsed into
data/cluster_stats.csv. Every trace file is verified against
data/checksums.sha256 and set read-only (chmod 444) so the raw
data is never edited by accident. If a checksum does not match,
the script exits with an error and deletes the bad file. (The
statistics file is a small documentation page, not a trace file,
so it is parsed, not checksum-verified.)

The full traces are 2.8 TB compressed — nobody downloads those for
a lab phase. The samples are the dataset this project uses, and
the report says so plainly.
"""

import csv
import hashlib
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

BASE = "https://raw.githubusercontent.com/pelikan-io/cache-trace/main"
CLUSTERS = ("017", "018", "024", "044", "045", "052")
STAT_COLUMNS = ["cluster", "production_miss_ratio", "category", "key_size_mean",
                "value_size_mean", "request_rate_kqps", "mean_freq",
                "one_hit_wonder_pct", "compulsory_miss_pct", "common_ttl",
                "wss_mb_no_ttl", "wss_mb", "operation_mix", "zipf_alpha"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def download(url, dest):
    print(f"downloading {url} -> {dest}")
    urllib.request.urlretrieve(url, dest)


def main():
    checksums = {}
    for line in (ROOT / "data" / "checksums.sha256").read_text().splitlines():
        digest, name = line.split(None, 1)
        checksums[name.strip()] = digest
    for cluster in CLUSTERS:
        name = f"twitter_cluster{cluster}.csv"
        dest = RAW / name
        if not dest.exists():
            download(f"{BASE}/samples/2020Mar/cluster{cluster}", dest)
        actual = sha256(dest)
        if actual != checksums[name]:
            dest.unlink(missing_ok=True)
            sys.exit(f"CHECKSUM MISMATCH for {name}: got {actual}")
        dest.chmod(0o444)
        print(f"OK {name} ({dest.stat().st_size / 1e6:.1f} MB)")
    # Per-cluster statistics table (published by the trace authors).
    stat_md = ROOT / "data" / "stat-2020Mar.md"
    if not stat_md.exists():
        download(f"{BASE}/stat/2020Mar.md", stat_md)
    rows = []
    for line in stat_md.read_text().splitlines():
        line = line.strip()
        if not line.startswith("|") or re.match(r"^\|[\s:|-]+\|$", line):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) != 14:
            continue
        m = re.match(r"cluster(\d+)", cells[0])
        if not m or cells[0].startswith("cluster") and "production" in cells[1]:
            continue
        if m and int(m.group(1)) in {int(c) for c in CLUSTERS}:
            rows.append([int(m.group(1))] + cells[1:])
    rows.sort()
    with open(ROOT / "data" / "cluster_stats.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(STAT_COLUMNS)
        w.writerows(rows)
    print(f"OK data/cluster_stats.csv ({len(rows)} clusters)")
    print("All downloads verified.")


if __name__ == "__main__":
    main()
