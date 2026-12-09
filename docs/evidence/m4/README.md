# M4 database performance baseline

The 10,000-product baseline exposed three different costs. Search scanned the product table, page-four filtering examined thousands of products in primary-key order, and concurrent purchases of one product waited on PostgreSQL locks. These results support assignment questions 4–6. Optimization comparisons remain for M5.

## Environment and reproduction

Measured on 2026-12-09 UTC with unchanged application code from `c866a31` in a disposable Codespaces Compose project. The Linux x86-64 environment exposed two CPUs and about 7.8 GiB of memory. Docker Engine was 29.9.2-2, Compose was 5.6.1, Python was 3.13.8, and PostgreSQL was 17.7 with 128 MB shared buffers, 4 MB work memory, and 100 allowed connections. Seed 5250 produced 10,000 products, four categories, and one synthetic user. The database started with zero orders and order items. The seven existing indexes support primary or unique keys. Health and the built-storefront smoke check passed. [Measured application revision](https://github.com/asand7191/git-strategy/commit/c866a31b8dc2e838c020d4820b93684e5307573a)

Run from the repository root with a fresh disposable project name and an available port. The driver places real simulated orders in that project's synthetic database. Use a fresh volume for each rerun.

```bash
export POSTGRES_PASSWORD="$(openssl rand -hex 24)"
export APP_PORT=18034
m4_compose() { docker compose -p catalog-m4-repro "$@"; }

m4_compose up --build --detach --wait app
m4_compose exec -T app python -m backend.seed --seed 5250 --count 10000
m4_compose exec -T app python scripts/smoke.py
m4_compose exec -T app python - < benchmarks/m4_baseline.py > /tmp/catalog-m4-baseline.json
m4_compose run --build --rm tests
m4_compose down --volumes
```

The [diagnostic driver](../../../benchmarks/m4_baseline.py) runs `ANALYZE products, categories` once and extracts the exact parameterized SQL from the catalog route. The [raw capture](baseline.json) contains the SQL, bound inputs, all six unedited `EXPLAIN (ANALYZE, BUFFERS)` plans, returned IDs, per-request timings and status, sampled waits, and inventory checks. Checkout uses the existing [transaction SQL and endpoint](../../../backend/app.py).

## Results

Each condition has three measured trials. For catalog reads, one warm-up preceded each condition. SQL execution time is the plan's `Execution Time`. App time is the API's `Server-Timing` header, and HTTP time is client elapsed time through the response-body read. Each checkout trial placed ten requests without retries. The three one-client and three ten-client trials used different Technology products with the same starting stock of 30. One separate purchase warmed up the endpoint. Trial order was 1, 10, 10, 1, 1, 10. In parallel trials, a barrier released all ten client workers together.

| Workload | Median SQL ms | Median app ms | Median HTTP ms | Outcome |
| --- | ---: | ---: | ---: | --- |
| Search `q=0999`, page 1, size 12 | 10.568 | 24.83 | 26.816 | 11 matches in each trial |
| Technology, price $100–$200, rating ≥ 4, page 4, size 12 | 1.098 | 12.62 | 14.418 | 12 returned and one look-ahead row in each trial |
| Checkout, one client | — | 21.07 | 23.827 | 30 HTTP 201, zero errors |
| Checkout, ten clients | — | 148.98 | 159.617 | 30 HTTP 201, zero errors |

Checkout summaries are medians of the three trial medians. Sequential HTTP trial medians were 19.022, 32.766, and 23.827 ms. Concurrent trial medians were 159.617, 416.455, and 121.320 ms. Median batch elapsed time was 297.614 ms sequential and 220.570 ms concurrent. The small, variable batches measure request latency more directly than sustained throughput.

- **Search (E3).** The product sequential scan evaluated 10,000 rows, rejected 9,989, and returned 11. The join and final sort preserved all 11 matches. The plan estimated one row at the product scan. The product scan had 151 shared buffer hits and the whole plan had 162, with zero reported shared reads. Sorting used an in-memory 26 kB quicksort. The sequential scan took most of the SQL execution time. [PostgreSQL plan interpretation](https://www.postgresql.org/docs/17/using-explain.html)
- **Filters (E4).** The `products_pkey` index supplied ID order with no explicit sort. Its product scan examined 4,144 rows, removed 3,924 by price/rating, and passed 220 to the join. The category join discarded 171, leaving 49. Offset pagination skipped 36, SQL returned 13, and the API returned 12. The execution recorded 77 shared buffer hits with zero reported shared reads. The index supplied order while filtering still took place on visited rows.
- **Checkout (E5).** The observer polled `pg_stat_activity`, `pg_locks`, and `pg_blocking_pids` with a 5 ms pause between samples. It found waits in 10/25, 16/37, and 11/19 samples in the concurrent trials and zero wait samples across the sequential trials. Concurrent samples showed transaction ID and tuple waits, with blocking backends present. Every trial reduced stock from 30 to 20 and persisted ten orders, ten lines, and matching price snapshots. The database ended with 61 orders and lines including warm-up. [PostgreSQL lock monitoring](https://www.postgresql.org/docs/17/view-pg-locks.html)

## Candidate changes for M5

1. Compare trigram indexes on name and description against the same literal substring SQL. Compare ordered IDs, buffer work, read latency, and import overhead. [PostgreSQL trigram support](https://www.postgresql.org/docs/17/pgtrgm.html)
2. Compare a category-resolved query and an index ordered by `(category_id, id)`, keeping price and rating predicates and the same ID order. Vary filter selectivity and page depth. Test keyset pagination separately if sequential navigation is acceptable.
3. Compare a shorter atomic checkout transaction with fewer SQL round trips. Add a distributed-product control to separate hot-row contention from connection and scheduling effects. Repeat rollback and last-unit assertions for any candidate.

The 10,000-row dataset was sufficient to expose the plan behavior. The study used one search term, one filter combination, warm buffers, one host, and short bursts. Checkout used separate products with matched stock and a sampler that can miss short waits and add overhead. The observed concurrency gap cannot be attributed solely to locks. `pg_stat_statements` was absent and had no preload setting, and `track_io_timing` was off. The baseline therefore has no aggregated statement timings, I/O duration, or isolated checkout SQL timing. Candidate benefit and capacity remain unverified. [PostgreSQL statement statistics](https://www.postgresql.org/docs/17/pgstatstatements.html)

The existing regression suite passed all nine tests after measurement, with one Starlette/AnyIO deprecation warning. The smoke check passed again, and a PostgreSQL catalog check confirmed identical index definitions after measurement and regression testing. M4 changes are confined to the diagnostic driver and documentation, including the raw capture.
