# Sources — all accessed 2026-11-28

## Chosen dataset

1. **Twitter Twemcache anonymized cache request traces (March 2020)** — trace repository
   and documentation: https://github.com/pelikan-io/cache-trace
   Samples used: `samples/2020Mar/cluster017`, `cluster018`, `cluster024`,
   `cluster044`, `cluster045`, `cluster052` (1,000,000 requests each).
   Per-cluster statistics: `stat/2020Mar.md` in the same repository.
   Licence: **CC-BY-4.0** (stated in the repository README).
2. **Yang, Yue & Vinayak, "A large scale analysis of hundreds of in-memory cache
   clusters at Twitter", OSDI 2020** — the paper behind the traces; trace
   collection, cluster categories and the published statistics table.
   Slides: https://www.usenix.org/sites/default/files/conference/protected-files/osdi20_slides_yang.pdf
3. **cacheMon/cache_dataset** — a curated index of open cache traces (Twitter,
   Meta, MSR, Wikimedia, Alibaba) with sizes and download links, used to check
   the alternatives in the search log: https://github.com/cacheMon/cache_dataset

## Candidates evaluated and rejected

4. **Meta CacheLib / CacheBench traces (KV 202206)** — list of traces and file
   sizes: https://github.com/facebook/cachelib/blob/HEAD/website/docs/Cache_Library_User_Guides/Cachebench_FB_HW_eval.md
   (5 files, each ~4.8 GB CSV; S3 bucket `cachelib-workload-sharing`).
5. **Wikimedia Pageviews, June 2024** — hourly dumps:
   https://dumps.wikimedia.org/other/pageviews/2024/2024-06/
   One hourly file measured here: `pageviews-20240601-000000.gz`, 41 MB gzipped,
   5,007,804 rows. Format and semantics:
   https://wikitech.wikimedia.org/wiki/Analytics/Data_Lake/Traffic/Pageviews
6. **MSR Cambridge Storage Traces (2007)** — via the cache_dataset index (source 3):
   14 volumes, 3.9M–45.7M requests each, block I/O, oracleGeneral format.
7. **Alibaba Cluster Data V2018** — 6 files, 50 GB compressed / 270 GB uncompressed,
   4,000 machines, 8 days: https://github.com/alibaba/clusterdata and
   https://hackernoon.com/open-season-for-research-alibaba-releases-cluster-data-from-4000-servers-12d013bd6b4e
