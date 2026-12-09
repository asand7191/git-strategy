# M3 collaboration evidence

The project owner controls both GitHub accounts in this simulated two-developer workflow. GitHub recorded separate contributor and maintainer actions.

| Event | Verified evidence |
| --- | --- |
| Fork contribution | `andasand` submitted cross-repository PR #2 from `feature/search-validation` to `develop`. The change rejects whitespace-only search terms and adds a PostgreSQL regression test. [PR #2](https://github.com/asand7191/git-strategy/pull/2), [contributor commit `c633805`](https://github.com/asand7191/git-strategy/commit/c633805cd8380bd50aa06833d0886c570881935a) |
| Fork CI | Catalog CI passed on the PR. [PR run](https://github.com/asand7191/git-strategy/actions/runs/48304573296) |
| Maintainer review | `asand7191` approved contributor commit `c633805` on 2026-12-09 at 12:50 UTC after reviewing validation, regression coverage, and traceability. [Approval](https://github.com/asand7191/git-strategy/pull/2#pullrequestreview-6260483802) |
| Merge and post-merge CI | PR #2 merged into `develop` at 12:51 UTC. The push-triggered run on the merge commit passed with nine tests and a successful Compose smoke check. [Merge commit `c866a31`](https://github.com/asand7191/git-strategy/commit/c866a31b8dc2e838c020d4820b93684e5307573a), [post-merge run](https://github.com/asand7191/git-strategy/actions/runs/48306070858) |

M4 verified `asand7191` as the authenticated account, confirmed the contributor commit was an ancestor of remote `develop`, and started from a clean working tree. This record covers the observed fork review, merge, and passing checks.
