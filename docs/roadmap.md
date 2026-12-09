# Milestone roadmap

| Milestone | Work | Exit evidence |
| --- | --- | --- |
| M0 — Repository initialization | Initialize the repository and capture the account screenshot. | Repository URL and approved screenshot. Screenshot confirmation remains pending. |
| M1 — Design baseline | Define requirements, architecture, traceability, experiments, and Git strategy. | The original M1 commit and branch history. |
| M2 — Minimum viable academic demonstration | Import a reproducible synthetic catalog into PostgreSQL, render it on one page, simulate one-item checkout, and verify the app in CI. Open the maintainer PR to `develop`. | Seeded local demo, automated tests, build, smoke check, PR review record, and an observed Actions run. |
| M3 — Collaboration and QA | Use the owner-controlled contributor fork for one search validation change and regression test. Record maintainer review and CI checks. Use a controlled conflict or deliberate failing check where needed for assignment evidence. | Cross-repository PR with separate account activity, observed checks, review records, and conflict evidence if exercised. |
| M4 — Performance investigation | Measure baseline search, filters, and checkout using synthetic workloads and diagnose slow operations. | Query plans, request timings, inventory checks, resource limits, and candidate hypotheses. |
| M5 — Performance optimization | Compare targeted SQL or transaction changes against the same workloads and correctness assertions. | Paired results, limitations, and trade-offs. |
| M6 — Academic report | Consolidate verified evidence in the 500–1,200-word APA-cited report, double-spaced in Times New Roman at no more than 12 points, with the GitHub screenshot. | Report and supporting evidence for all six questions. |

The [M2 scope decision](decisions/0005-minimal-academic-scope.md) records the changes from M1. See the [M3 two-account workflow](git-strategy.md#m3-two-account-workflow).
