# Experimental methodology

The assignment focuses on E3–E7. E1 and E2 are optional extensions from M1. The [M2 evidence](evidence/m2/README.md) covers build and correctness checks. The [M4 evidence](evidence/m4/README.md) records E3–E5 baselines. Optimization comparisons and deliberate failure or conflict exercises remain pending. Compare a correct baseline against a focused change on the same data and environment.

## Workload configurations

| Dataset profile | Product count |
| --- | ---: |
| Small | 1,000 |
| Medium | 10,000 |
| Large | 100,000 |
| Extended | 1,000,000, future generator extension subject to available resources |

Use **1, 10, 50, and 100 concurrent users** as configurable load levels. Start with Small and one user, then increase product count or concurrency in steps. Record skipped cells and the reason if Codespace CPU, memory, storage, or load-generator saturation makes a comparison impractical. These configurations express experimental demand. Verified capacity remains pending.

Record generator version and seed, product distribution and category skew, selectivity, purchase mix, stock distribution, and per-user think time. M2 seeds Medium by default. Use isolated read and checkout scenarios to attribute bottlenecks and a fixed recorded mixed workload to evaluate interactions. Calibrate arrival rate, ramp-up, warm-up, and measurement durations in a pilot before collecting comparison data. Record dependencies, source SHA, database settings and migration version, browser and hardware details, and the load-generator host or container.

## Measurements and comparison

- Reset to the same seeded snapshot for mutating runs. Keep read-only data, query mixes, page sizes, and user behavior fixed across paired runs. Record warm and cold cache states independently. Repeat each feasible pair at least three times and alternate baseline and candidate order.
- Record successful and failed request counts, timeouts, throughput, and API and checkout p50/p95/p99 from raw samples. Include the quantile method, sample counts, run-to-run spread, and separate outcome timings. Treat a sparsely sampled tail as uncertain. Capture frontend input-to-results and render times, database execution times, lock and pool waits, and sampled CPU, memory, and available I/O data.
- Use request IDs and timing spans to distinguish upstream, application, database, and browser time. Rank normalized queries by total execution time, call count, and mean time using `pg_stat_statements` when available. Use raw timings for percentiles. Capture `EXPLAIN (ANALYZE, BUFFERS)` for representative reads and compare row estimates, actual rows, sorting, and buffer use. It executes the statement, so collect write plans only against an isolated resettable fixture. Observe blocking pairs with `pg_stat_activity` and `pg_locks`. [PostgreSQL EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html), [PostgreSQL query statistics](https://www.postgresql.org/docs/current/pgstatstatements.html)
- Run the same correctness assertions for each variant before comparing timing. Calculate absolute and percentage changes from paired runs, show variation, and report regressions alongside gains. In M4, set provisional latency and minimum effect thresholds based on baselines and freeze them before M5.
- Store a run manifest, exact commands and parameters, measurement exports, result and correctness summaries, relevant plans or profiles, and artifacts linked to their source SHAs. Use the [evidence register](evidence/README.md).

## E1 — Slow upstream API

- **Research question and hypothesis** — How does injected delay affect product freshness and import completion? Bounded async requests, caching, and carefully limited retries may improve completion or freshness without amplifying failures. Timeouts cap waits but may reduce successful imports.
- **Baseline configuration** — A single seeded HTTP fixture, no cache or retries, and a bounded request deadline. Add fixed latency and fault settings if running this optional experiment.
- **Experimental configuration** — Vary timeout first, then test bounded async fetching, a cache with fixed TTL, and bounded retries with backoff for transient failures. Inject the same seeded delays and faults. For the concurrency comparison, expose independently addressable pages within one fixture revision and give both fetch variants the same page list. Keep cursor-dependent retrieval sequential. Test combined changes after isolated runs.
- **Variables and method** — Independent variables are delay/fault profile and fetch policy. Measure fetch and import latency, time to visible catalog refresh, failures, cache age and hit rate, and upstream call count. Replay the same fixture changes and assert transformed and persisted values.
- **Limitations and alternatives** — Simulated network faults omit real provider behavior. An import queue isolates latency but adds operational work. Longer TTL lowers load at the expense of freshness.
- **Observed results and conclusions** — Pending.

## E2 — Frontend lag

- **Research question and hypothesis** — Can bounded pages, debounced search, and targeted rendering changes improve interactive latency? Fewer rows and requests should reduce browser and server work while preserving the final search.
- **Baseline configuration** — The M2 catalog uses bounded pages, an explicit Apply button, and ordinary rendering. A separate eager-input variant can create a controlled comparison if this optional experiment is run.
- **Experimental configuration** — Reduce page size, add debounce with stale-response protection, then test memoization or virtualization when a profile shows a rendering hotspot. Compare one change at a time.
- **Variables and method** — Independent variables are page size, request policy, and rendering variant. Replay the same typing and navigation sequence with fixed browser and throttling settings. Measure input-to-results, render/commit time, request count, and stale-result violations. Check sort, filters, selection, and page traversal.
- **Limitations and alternatives** — Browser profiles are device-dependent. Debounce adds deliberate delay. Virtualization reduces node count but can complicate focus and accessibility. Request cancellation can complement debounce.
- **Observed results and conclusions** — Pending.

## E3 — Product search

- **Research question and hypothesis** — Which PostgreSQL strategy reduces text search latency while preserving catalog search semantics? Trigram indexes may improve selective case-insensitive substring searches as dataset size grows.
- **Baseline configuration** — Parameterized and wildcard-escaped `ILIKE` on name or description, deterministic sorting, baseline integrity indexes, and fixed search terms.
- **Experimental configuration** — Compare GIN trigram indexes for the name and description predicates. Evaluate GIN full-text search separately with token-based expected results because it changes matching semantics. [PostgreSQL trigram matching](https://www.postgresql.org/docs/current/pgtrgm.html), [PostgreSQL text search indexes](https://www.postgresql.org/docs/current/textsearch-indexes.html)
- **Variables and method** — Independent variables are search strategy, dataset size, term selectivity, and concurrency. Compare API latency, statement timing and buffers, throughput, index size, and import write cost. Use identical terms, check short, common, rare, and no-match searches, and compare ordered IDs for substring variants.
- **Limitations and alternatives** — Very short or common terms can favor a scan. Indexes consume space and write time. Full-text ranking and stemming may be desirable for a future contract. A dedicated search service adds synchronization and operational cost.
- **Observed results and conclusions** — M4 measured a full product scan for a selective literal search. The candidate comparison remains pending.

## E4 — Product filtering

- **Research question and hypothesis** — Can query shape, composite indexes, or cursor pagination improve selective filters and deep page traversal? An index aligned with a frequent filter and sort order may reduce scans and sorting.
- **Baseline configuration** — Parameterized category, inclusive price and rating predicates, and stable offset pagination with no performance-specific index.
- **Experimental configuration** — Compare fixed optional predicates with parameterized query shapes containing only active filters. Compare a targeted B-tree on category ID and product ID for the existing ID order. Then compare keyset pagination using the same order and equivalent traversal.
- **Variables and method** — Independent variables are query shape, index, pagination method, selectivity, page depth, and workload. Capture plans, estimates, rows visited, buffers, timing, and p95 page latency. Verify equivalent ordered IDs over static data and test exact filter boundaries.
- **Limitations and alternatives** — Keyset pagination trades arbitrary page jumps for stable navigation. One composite index serves only some filter and sort shapes. Single-column indexes or bitmap scans may be preferable for mixed predicates.
- **Observed results and conclusions** — M4 observed an ID-ordered index scan with residual filtering and offset work. The candidate comparison remains pending.

## E5 — Checkout performance

- **Research question and hypothesis** — Are lock waits, round trips, or connection waits the main drivers of checkout tail latency? Shorter transactions and a pool sized to measured demand may reduce queuing while preserving stock integrity.
- **Baseline configuration** — One-item transactional checkout with a conditional inventory update, separate order and line writes, and one connection per request. Compare low-contention purchases with purchases concentrated on a few products.
- **Experimental configuration** — Compare reduced SQL round trips and optional connection reuse in independent trials under the same workload. Keep stock and order writes atomic.
- **Variables and method** — Independent variables are transaction shape, connection configuration, users, and hot-product ratio. Measure checkout p50/p95/p99, lock and pool waits, throughput, deadlocks, and outcomes. Start each run with fresh stock and orders or use previously unpurchased products with matched stock in each trial. Test rollback, price snapshots, and last-unit contention in addition to the load runs.
- **Limitations and alternatives** — Hot rows impose serialization. Increasing pool size may move queues into PostgreSQL. Explicit row locking is an alternative comparison. Optimistic retries can add work under high contention.
- **Observed results and conclusions** — M4 recorded lock waits in every ten-client hot-product trial and correct inventory in all trials. The candidate comparison remains pending.

## E6 — Git collaboration

- **Research question and hypothesis** — Can short-lived feature branches, early synchronization, and a regression gate reduce late merge conflicts or rework? Early synchronization should surface overlapping edits sooner, while tests expose errors introduced during resolution.
- **Baseline configuration** — Record the M2 maintainer PR as the starting workflow. A separate scripted replay can use overlapping lines from the same base to demonstrate a controlled conflict.
- **Experimental configuration** — Use the M3 two-account fork PR for the search regression. If comparing conflict prevention, replay the scripted overlap with earlier synchronization and record resolution effort.
- **Variables and method** — Independent variables are integration timing, change size, and the regression gate. Run the same scripted changes, log conflicts per PR, files affected, resolution time and attempts, and regression outcomes. Capture PRs, SHAs, and resolution notes. Attribute any real reviewer activity explicitly.
- **Limitations and alternatives** — The two accounts have one owner, which limits claims about team productivity. Practice effects can bias timing. GitHub Flow and trunk-based integration reduce long-lived branch maintenance but exercise fewer Gitflow paths.
- **Observed results and conclusions** — M3 recorded a fork PR, maintainer approval, and merge. See the [M3 evidence](evidence/m3/README.md).

## E7 — Continuous integration

- **Research question and hypothesis** — Do required automated checks detect failures before artifacts are promoted? A required check should stop a deliberately broken change and a repaired run should build and pass the disposable deployment smoke check.
- **Baseline configuration** — Record a clean candidate with manual checks and no automated promotion gate in the controlled comparison. Keep the deliberately broken candidate isolated in a PR or test environment.
- **Experimental configuration** — Use the M2 passing version, then exercise a deliberate failure and correction on a later PR. Compare test status and whether the disposable deployment reaches the smoke check.
- **Variables and method** — Independent variables are gate configuration and candidate state. Capture commit and run links, job status and time, whether smoke ran, and whether merge protection was actually enforced.
- **Limitations and alternatives** — Environment protection depends on repository capabilities, and a Compose rehearsal cannot establish hosted availability. Scheduled batch validation lowers per-PR compute at the expense of slower feedback.
- **Observed results and conclusions** — M2 and M3 recorded passing runs. The deliberate-failure comparison remains pending.
