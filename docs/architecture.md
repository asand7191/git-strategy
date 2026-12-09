# Application architecture

The M2 demo runs one FastAPI application and one PostgreSQL database in Compose. A Node build stage compiles the React storefront, which FastAPI serves at the same origin as the API.

```mermaid
flowchart LR
    UI["React catalog and one-item purchase"] -->|HTTP JSON| API["FastAPI catalog and checkout routes"]
    API -->|Parameterized SQL| DB[("PostgreSQL")]
    Seed["Seed command"] -->|HTTP JSON| Fixture["FastAPI synthetic product route"]
    Seed -->|Validate and transform| Import["Catalog importer"]
    Import -->|Upsert| DB
    API --> Timing["HTTP timing log and response header"]
```

- `GET /synthetic/products` generates a bounded dataset from a seed and count. The seed command fetches it over HTTP with a timeout, validates the entire batch, and transforms upstream fields to names, categories, and exact decimal amounts. Reimporting updates catalog fields by stable product ID and retains stored inventory. Use a fresh database volume for an exact reset or when comparing different fixture sizes.
- `GET /api/products` supports literal case-insensitive search, combined filters, and offset pagination in ID order. `GET /api/categories` populates the filter. The frontend renders loading, empty, and error states.
- `POST /api/checkout` decrements one unit and stores the corresponding order and price snapshot in one database transaction. It uses a fixed synthetic user and a guarded stock update. See the [data model](data-model.md).
- `GET /api/health` checks database connectivity and the catalog table. FastAPI emits request timing without logging filter values or connection settings.

PostgreSQL access uses connections per operation, with the schema initialized by the versioned SQL script on a fresh volume. The design preserves an untuned baseline for later search, filtering, and checkout comparisons. See the [decision records](decisions/README.md) for trade-offs.
