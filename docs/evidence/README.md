# Evidence register

Record experiment evidence with source SHAs, environment, seed, workload, and reproduction commands. Store small sanitized artifacts here and link larger GitHub artifacts with retention information.

| ID | Evidence | Status |
| --- | --- | --- |
| EV-01 | E1 upstream timings and comparison | Optional after M2 |
| EV-02 | E2 browser performance traces | Optional after M2 |
| EV-03 | E3 search query plans and paired results | [M4 baseline](m4/README.md#results) captured. M5 comparison pending. |
| EV-04 | E4 filter plans and paging comparisons | [M4 baseline](m4/README.md#results) captured. M5 comparison pending. |
| EV-05 | E5 checkout latency, lock observations, and integrity assertions | [M4 baseline](m4/README.md#results) captured. M5 comparison pending. |
| EV-06 | E6 fork PR, maintainer approval, merge, and CI | [M3 collaboration evidence](m3/README.md) |
| EV-07 | E7 passing and failing Actions checks and deployment smoke | [M2](m2/README.md) and [M3](m3/README.md) passing runs. Deliberate failure pending. |
| EV-08 | Functional regression tests | [M4 regression suite and smoke](m4/README.md) passed. |
| EV-09 | Experimental dataset manifests and reproduction commands | [M4 environment, commands, and raw data](m4/README.md#environment-and-reproduction) |
| EV-10 | Required GitHub account/environment screenshot and final figure caption | Pending capture or confirmation |
| EV-11 | M1 documentation and branch strategy | Available in M1 Git history |
| EV-12 | M2 tests, build, browser and smoke checks, and maintainer PR | [M2 evidence](m2/README.md) |

Use only synthetic fixtures and disclose that the M3 maintainer and contributor accounts have the same owner.
