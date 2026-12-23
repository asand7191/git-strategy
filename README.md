# Product catalog performance laboratory

**MSIT 5250 · Unit 4**

This academic demo supports a Git collaboration case study and a PostgreSQL performance case study. A controlled synthetic API supplies a React catalog with search, filters, pagination, and one-item checkout. FastAPI serves the storefront and API, and PostgreSQL stores products and simulated orders.

## Run the demo

Use Docker with Compose v2 or newer in GitHub Codespaces or a local terminal. From the repository root, set a local database password and start the two services.

```bash
export POSTGRES_PASSWORD="$(openssl rand -hex 24)"
docker compose up --build --detach --wait app
docker compose exec app python -m backend.seed --seed 5250 --count 10000
```

Open **http://localhost:8000**. In Codespaces, use the forwarded port 8000 in the Ports panel. Keep the port private. FastAPI's API documentation is at **http://localhost:8000/docs**. Set `APP_PORT` before startup if port 8000 is in use.

Apply filters on the catalog page, use Previous or Next to move between pages, and choose **Buy one** to place a simulated order. The purchase uses a built-in synthetic user.

## Initialize or reset the database

Compose runs [001_init.sql](database/001_init.sql) automatically when it first creates an empty database volume. The seed command fetches the app's synthetic HTTP fixture, validates and transforms its JSON, and writes the result to PostgreSQL. The default seed is 5250 and default count is 10,000.

Repeat the seed with the same settings to refresh the catalog and retain recorded inventory changes. Run `docker compose down` to stop and keep the data. To rerun from a fresh dataset, `docker compose down --volumes` deletes this project's local catalog and orders. Then run the startup commands again. A retained database volume requires the same password. Keep it in your environment or an ignored local `.env`.

## Run tests and smoke verification

With `POSTGRES_PASSWORD` set and the seeded app running:

```bash
docker compose run --build --rm tests
docker compose exec app python scripts/smoke.py
```

Pytest creates and removes an isolated PostgreSQL schema for each integration case. The Compose build installs locked frontend dependencies, runs TypeScript checking, and compiles the Vite bundle. The smoke check verifies database health, serves the compiled JavaScript, and reads an imported product.

[Catalog CI](.github/workflows/ci.yml) runs on PRs targeting `develop` and pushes to `develop`. It starts a fresh Compose environment, runs Pytest, imports a 40-product fixture, and performs the deployment smoke check. Fork PRs run with read-only repository permission and a runner-generated disposable database password. See the [CI design](docs/ci-cd-design.md) for a future gated deployment path.

## Assignment and evidence

- [Assignment requirements](docs/assignment-requirements.md), [project requirements](docs/project-requirements.md), and [traceability](docs/requirements-traceability.md)
- [Architecture](docs/architecture.md), [data model](docs/data-model.md), and [decision records](docs/decisions/README.md)
- [Git strategy and M3 account plan](docs/git-strategy.md), [roadmap](docs/roadmap.md), and [engineering instructions](AGENTS.md)
- [Experiment protocols](docs/experimental-methodology.md), [evidence register](docs/evidence/README.md), and [M2 verification](docs/evidence/m2/README.md)

## Capstone-style project documentation

See the [capstone dossier](docs/capstone/README.md) for the project question, requirements, architecture, ethics, evaluation plan and reflection. Documentation only; existing assessed work and milestone requirements remain authoritative.
