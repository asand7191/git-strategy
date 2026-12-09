# Project requirements

The approved M2 scope retains the requirements that directly support the assignment. Stable IDs preserve the M1 trace. See the [scope decision](decisions/0005-minimal-academic-scope.md) and [evidence register](evidence/README.md) for the rationale and verification status.

## Functional requirements

| ID | Requirement | Acceptance criteria |
| --- | --- | --- |
| FR-01 | Fetch a simulated upstream product API | The seed command fetches a bounded JSON fixture from the synthetic HTTP route. |
| FR-02 | Validate and transform products | Valid records yield stable IDs, normalized category names, and exact decimal prices and ratings. Invalid records and duplicate IDs reject the batch before any write. |
| FR-03 | Store products in PostgreSQL | Imported products are queryable. Re-importing the same fixture creates no duplicates and preserves stock changes. |
| FR-04 | Browse a paginated catalog | The storefront renders database-backed products in stable ID order with bounded pages and next/previous navigation. |
| FR-05 | Search name or description | Test case-insensitive literal substring matches and no match. Treat wildcard characters as literal text. |
| FR-06 | Filter by category, price, and rating | Verify combined category, inclusive price range, and inclusive minimum rating. Reject inverted prices and out-of-range ratings. |
| FR-07 | Shopping cart | Retired in M2. A one-item purchase covers the checkout case. |
| FR-08 | Process a simulated purchase | Checkout creates an order and price snapshot and updates inventory in one transaction. Injected line-write failure rolls back the complete transaction. |
| FR-09 | Preserve inventory | Two attempts to purchase the last unit produce one successful order and one stock conflict. |
| FR-10 | Order history | Retired in M2. Orders remain in the database as transaction evidence. |
| FR-11 | Record request timing | Log HTTP method, path, status, and duration. Normal responses include an application timing header. |
| FR-12 | Generate deterministic synthetic products | Use configurable seed and count. The default produces 10,000 products and automated checks use smaller fixtures. |
| FR-13 | Enable repeatable baseline and optimization experiments | Document setup and the seed, data profile, workload, correctness checks, and evidence expected in later comparisons. |
| FR-14 | Automate tests, build, and deployment verification | On PRs to `develop` and pushes to `develop`, build the storefront, run Pytest against PostgreSQL, and verify the built application with an HTTP smoke check. Use read-only permissions and an ephemeral database password for fork PRs. |

## Quality requirements

| ID | Quality | Acceptance criteria |
| --- | --- | --- |
| NFR-01 | Performance | Preserve an untuned baseline. Measure API, query, and checkout latency in later experiments and report p50/p95/p99 where sample counts support them. |
| NFR-02 | Scalability | Vary concurrency in later runs against documented dataset profiles within available resources. |
| NFR-03 | Reliability | Assert checkout atomicity and nonnegative inventory under competition and induced database failure. |
| NFR-04 | Maintainability | Keep the single React page, HTTP service, and SQL initialization separate. |
| NFR-05 | Testability | Run focused transformation, endpoint, and PostgreSQL tests. Check the compiled application over HTTP. |
| NFR-06 | Reproducibility | Use versioned dependencies, a fresh Compose database, seeds, and documented startup and test commands. |
| NFR-07 | Security | Bind SQL inputs, validate request values, keep credentials out of Git, and use synthetic data exclusively. |
| NFR-08 | Observability | Capture basic HTTP timing in M2 and collect query plans and contention observations during later experiments. |

Additional pages, cart management, authentication, online payments, product images, production hosting, and performance-specific indexes are outside M2.
