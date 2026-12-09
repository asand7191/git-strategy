# Requirements traceability

The [academic questions](assignment-requirements.md) define the assignment. The [project requirements](project-requirements.md) give full acceptance criteria. Check the [evidence register](evidence/README.md) for observed and planned artifacts.

| Academic question | Requirement | Component | Experiment or verification | Acceptance evidence | Reference |
| --- | --- | --- | --- | --- | --- |
| AQ-01 | Branching strategy, NFR-04 | Git branches and GitHub PRs | M2 feature PR, E6 M3 fork | M2 targets `develop`, preserves `main`, and records self-review. M3 adds the observed fork PR and approval. | EV-12, EV-06 |
| AQ-02 | FR-14, NFR-05, NFR-07 | GitHub Actions and Compose | E7 build, integration, and deployment smoke | Observe a passing run with tests, build, seed, and smoke; inspect fork-safe permissions. | EV-12, EV-07 |
| AQ-03 | FR-14, NFR-05 | PR review, regression tests and status checks | E6 and E7 | Record the two-account review, automated quality checks, and any demonstrated conflict or failure. | EV-06, EV-07, EV-12 |
| AQ-03 | FR-05, NFR-05 | Product search endpoint | M3 PostgreSQL regression test | A whitespace-only `q` returns HTTP 422. An omitted or empty `q` returns the default catalog listing. | [Integration test](../tests/test_integration.py), EV-06 |
| AQ-04 | FR-04–FR-06, FR-08, NFR-01 | Catalog SQL and checkout transaction | E3–E5 baseline diagnosis | Identify suspected causes using representative scan, filter, sort, and lock measurements. | [M4 baseline](evidence/m4/README.md#results), EV-03–EV-05 |
| AQ-05 | FR-01–FR-03, FR-11, FR-12, NFR-08 | Synthetic endpoint, seed importer, HTTP timing, PostgreSQL | M2 health/import checks and E3–E5 diagnostics | Validate transformation and import and use safe timing, execution plans, or wait data to explain bottlenecks. | EV-12, [M4 baseline](evidence/m4/README.md#results), EV-03–EV-05 |
| AQ-06 | FR-05, FR-06, FR-08, FR-09, FR-13, NFR-01–NFR-03, NFR-06 | Search, filters, and inventory update | E3–E5 paired workloads | Use M4 baselines for a later paired comparison while preserving search, filter, rollback, and last-unit correctness. | [M4 baseline and candidates](evidence/m4/README.md), EV-03–EV-05, EV-09, EV-12 |

FR-07 and FR-10 are retired for this assignment scope. The original criteria remain in M1 history.
