# M2 evidence

**Scope** — Minimum viable academic demonstration. See the [traceability matrix](../../requirements-traceability.md).

## Revisions and review

- [M1 baseline](https://github.com/asand7191/git-strategy/commit/315f7eb046fc2e0cecea07409c3558f95ba869e7) remains the head of `main`. [Application and CI](https://github.com/asand7191/git-strategy/commit/abe2a60f829c656342c9d2ee3a02ef88d58520db) and [scope documentation](https://github.com/asand7191/git-strategy/commit/995cbdfab80fae2ce3c8c8d3650a8ee41e39a69a) are on `feature/m2-minimal-application`.
- [PR #1](https://github.com/asand7191/git-strategy/pull/1) was opened by `asand7191` against `develop`. Self-review on the maintainer branch covered the SQL parameters, rollback and stock tests, read-only workflow permissions, empty-database startup, and the requirement mappings. The M2 review used the maintainer account only.
- The planned M3 fork exercise uses `andasand` for a search validation change and regression test. Both accounts have the same project owner. See the [M3 workflow](../../git-strategy.md#m3-two-account-workflow).

## Verification

| Check | Observed result |
| --- | --- |
| Local import and HTTP smoke | Seed 5250 imported 10,000 products. A direct PostgreSQL count returned 10,000. The app served the built JavaScript and returned `Keyboard 00001` from the database-backed catalog. |
| Local Pytest | 8 passed, covering transformation and validation, health, pagination, literal search, inclusive filters, checkout, rollback, and concurrent last-unit purchases. Pytest reported one Starlette/AnyIO deprecation warning. |
| Local browser | Headless Chromium 159.0.8154.6 rendered 12 database-backed rows, advanced to page 2, applied combined search and filters, confirmed a one-item purchase and stock decrement, and displayed the inverted-price-range error. |
| GitHub Actions | The [first PR run](https://github.com/asand7191/git-strategy/actions/runs/48281276946) succeeded at `995cbdf`. The runner built the frontend, passed all 8 tests, imported 40 products, and passed the disposable smoke check. A subsequent [checkout action upgrade](https://github.com/asand7191/git-strategy/commit/0e1ee1a47a53a2b22a11154b645441240130a1fc) addressed the runner's Node 20 annotation. See [current PR checks](https://github.com/asand7191/git-strategy/pull/1/checks). |

Reproduce the local checks with the [startup and verification commands](../../../README.md#run-the-demo) using PostgreSQL 17.7, Python 3.13.8, Node 22.21.1, and the default seed. Fork CI execution, deliberate CI failure, conflict handling, and performance comparisons remain for later milestones.
