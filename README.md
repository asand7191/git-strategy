# Git Strategy for Better Collaboration While Developing Apps

> Git makes changes visible. GitHub helps people discuss them. Continuous integration checks whether the pieces still work together.

Software development is rarely about one person writing an entire application. It is about people working on different pieces, communicating their intentions, and collectively taking responsibility for the result.

This repository explores that idea through a small, working product catalog built with Python, FastAPI, React, TypeScript, PostgreSQL, and Docker Compose. The application is a vehicle for learning how to collaborate, not the central purpose of the project.

## Coding is a team effort

Imagine one developer working on retrieving data, another transforming it, and another presenting it to the user. Each component may work independently, but that does not guarantee that the application works as a whole. Shared interfaces, data contracts, and automated tests help connect those contributions.

```mermaid
flowchart LR
    A[Data retrieval] --> B[Validation and transformation]
    B --> C[Shared data model]
    C --> D[Application API]
    D <--> E[User interface]
```

## A strategy for Git

A branch gives a contributor room to experiment without disturbing the shared version of the application. A pull request makes the proposed change visible to others.

| Branch | Responsibility |
| --- | --- |
| `main` | Stable, integrated release |
| `develop` | Integration of reviewed contributions |
| `feature/*` | Short-lived, focused changes |
| `hotfix/*` | Proposed strategy for urgent fixes to main, subsequently integrated into develop |

Small commits, frequent synchronization, and clearly defined responsibilities reduce the cost of resolving conflicts. When conflicts occur, resolve them deliberately and rerun the relevant tests.

### Our development history

```mermaid
flowchart TD
    M[main: initial foundation] --> D[develop: integration branch]
    D --> F1[Application and CI]
    F1 -->|PR 1| D1[Application integrated]
    D1 --> F2[Fork: search validation]
    F2 -->|PR 2| D2[Validation integrated]
    D2 --> F3[Performance investigation]
    F3 -->|PR 3| D3[Baseline integrated]
    D3 -->|PR 4| R[main: release a6903b5]
    M --> R
```

This is a simplified representation of the actual integration history, not a literal commit graph. The develop branch remains available for future work.

## Bringing the pieces together

The application retrieves a controlled synthetic HTTP fixture, validates and transforms the data, stores it in PostgreSQL, and exposes a catalog through FastAPI. React provides search, filtering, pagination, and simulated checkout.

```mermaid
flowchart LR
    S[Synthetic HTTP fixture] --> I[Python import and validation]
    I --> DB[(PostgreSQL)]
    U[User] <--> UI[React and TypeScript]
    UI <-->|HTTP and JSON| API[FastAPI]
    API <--> DB
```

Docker Compose provides a reproducible environment for these components. Contributors can focus on a particular part of the application while using the same interfaces and verification process.

See the [architecture](docs/architecture.md) and [data model](docs/data-model.md) for details.

## Automate where possible

Why ask every contributor to remember the same sequence of verification steps? GitHub Actions can execute those steps consistently whenever changes are proposed or integrated.

```mermaid
flowchart TD
    A[Pull request to develop or push to develop] --> B[Build with Docker Compose]
    B --> C[Backend and PostgreSQL integration tests]
    C --> D[Import synthetic products]
    D --> E[Application smoke verification]
    E --> F[Report result and clean up]
    F -.-> G[Proposed staging and production delivery]
```

The [Catalog CI workflow](.github/workflows/ci.yml) builds the frontend, runs automated tests, initializes a disposable environment, and verifies that the application can serve imported data. A failed check gives contributors evidence to investigate before integration.

Continuous integration verifies changes together. Continuous delivery prepares verified changes for release. Continuous deployment automatically promotes eligible changes into production. This project demonstrates CI and disposable deployment verification, not production deployment.

## Collaborate or else go crazy

Two GitHub accounts were used to explore both sides of collaboration: `asand7191` and `andasand`. Both accounts are controlled by the same person; this is simulated team collaboration using real GitHub operations, not independent human review.

| Contribution | Author | Review and integration |
| --- | --- | --- |
| [PR #1: Application and CI](https://github.com/asand7191/git-strategy/pull/1) | asand7191 | Integrated by asand7191 |
| [PR #2: Search validation](https://github.com/asand7191/git-strategy/pull/2) | andasand | Reviewed and merged by asand7191 |
| [PR #3: Performance investigation](https://github.com/asand7191/git-strategy/pull/3) | asand7191 | Approved by andasand; merged by asand7191 |
| [PR #4: Release](https://github.com/asand7191/git-strategy/pull/4) | asand7191 | Approved by andasand; merged by asand7191 |

```mermaid
sequenceDiagram
    participant A as asand7191
    participant B as andasand
    participant G as GitHub
    participant C as GitHub Actions
    A->>G: Establish application and develop branch
    B->>G: Fork and submit PR 2 with regression test
    G->>C: Run automated checks after authorization
    C-->>G: Checks pass
    A->>G: Review, approve and merge PR 2
    A->>G: Submit PR 3 with performance evidence
    G->>C: Run checks
    C-->>G: Checks pass
    B->>G: Approve PR 3
    A->>G: Merge PR 3 into develop
    A->>G: Open release PR 4
    B->>G: Approve release
    A->>G: Merge develop into main
```

The search validation contribution is deliberately small: reject whitespace-only search queries and add a regression test while preserving existing behavior for omitted and empty queries. It illustrates how a focused contribution can improve the shared application without requiring everyone to understand or rewrite every component.

## Find, grab, and fix issues

A useful engineering conversation begins with evidence rather than blame. A slow screen might be caused by an upstream API, backend processing, database queries, or browser rendering. Measure the components before deciding where to change the code.

```mermaid
flowchart LR
    A[Identify] --> B[Reproduce]
    B --> C[Measure]
    C --> D[Propose a change]
    D --> E[Test and review]
    E --> F[Integrate]
    E -->|Needs revision| D
```

Our [performance investigation](docs/evidence/m4/README.md) used 10,000 synthetic products and three measured repetitions per condition. Substring search examined 10,000 products to find 11 matches. Combined filtering examined 4,144 products to return 12 API results. Median checkout HTTP latency increased from 23.827 ms with one client to 159.617 ms with ten concurrent clients purchasing the same product; lock waits were observed, and inventory remained consistent.

These measurements provide a starting point for discussing trigram indexes, composite indexes, and shorter transactions. Those optimizations are proposals, not implemented or measured improvements. The small synthetic experiment does not establish production capacity.

## From development to release

The completed contributions were integrated into `develop`, then merged into `main` through [PR #4](https://github.com/asand7191/git-strategy/pull/4). The [release merge commit](https://github.com/asand7191/git-strategy/commit/a6903b596f28839c8a222b97fe940823fb8aa2f3) preserves the development history.

The integration-branch CI [run #7](https://github.com/asand7191/git-strategy/actions/runs/48309164899) passed. A separate release-specific CI run was not verified. The release is a repository integration milestone, not a verified version tag or production deployment.

## Try it yourself

Use Docker with Compose v2 or newer in a local terminal or GitHub Codespaces. From the repository root:

```bash
export POSTGRES_PASSWORD="$(openssl rand -hex 24)"
docker compose up --build --detach --wait app
docker compose exec app python -m backend.seed --seed 5250 --count 10000
```

Open http://localhost:8000 for the storefront or http://localhost:8000/docs for API documentation. In Codespaces, use the forwarded port 8000 and keep it private. Set `APP_PORT` before startup if port 8000 is occupied.

Try search, filters, pagination, and the **Buy one** action using the built-in synthetic user.

### Test the integrated application

With the seeded application running and the same password set:

```bash
docker compose run --build --rm tests
docker compose exec app python scripts/smoke.py
```

### Stop or reset

```bash
docker compose down
```

This preserves the database volume. Reuse the same password when restarting with that volume. Keep the password in your environment or an ignored local `.env` file.

To deliberately delete this project's local synthetic catalog and orders, use `docker compose down --volumes`, then repeat the startup commands. The database initialization script runs automatically for an empty volume. Repeating the seed with the same settings refreshes the catalog while retaining recorded inventory changes.

## Explore further

- [Git strategy](docs/git-strategy.md)
- [CI design](docs/ci-cd-design.md)
- [Architecture](docs/architecture.md)
- [Data model](docs/data-model.md)
- [Experimental methodology](docs/experimental-methodology.md)
- [Evidence register](docs/evidence/README.md)
- [Git documentation](https://git-scm.com/doc)
- [GitHub Actions documentation](https://docs.github.com/en/actions)

## Lessons learned

The application is more than a collection of working components. It is a collection of agreements between people. Git makes those agreements and changes visible; GitHub provides a place to discuss them; continuous integration checks whether the parts still work together.

**Git is not merely a tool for managing code. It is a tool that helps people work together.**
