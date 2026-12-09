# ADR-005 — Minimum viable academic demonstration

**Status** — Accepted for M2. Supersedes scope assumptions in ADR-001 through ADR-004 where they differ.

The owner approved reducing implementation effort so the project can produce reproducible evidence for the six assignment questions on time. M1 history remains the original design record.

Use a single React page with product search, filters, pagination, and a one-item simulated purchase. Serve the Vite build from FastAPI. Simulate upstream traffic with a deterministic HTTP fixture and use the seed command to validate and import it. Use PostgreSQL initialization SQL, psycopg, and focused Pytest coverage. The CI workflow builds and verifies the application in disposable Compose.

The fixture route shares the application process and omits independence of an external service. A single-row checkout still exposes transactional rollback and hot-row contention. Basic React build verification and a local browser check cover the UI for this milestone. Additional storefront features, complex migrations, production hosting, and a dedicated load testing framework remain outside the minimum scope. Later database experiments can select simple tools appropriate to the measured workload.

The M3 fork exercise uses a small search validation improvement. One owner controls both GitHub accounts. See the [Git strategy](../git-strategy.md#m3-two-account-workflow).
