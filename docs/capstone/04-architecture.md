# Architecture and system design

[Back to capstone dossier](README.md)

Conceptual map based on the develop README; consult the [architecture](../architecture.md) for detail.

```mermaid
flowchart TD
    Fixture["Synthetic fixture"] --> API["FastAPI"]
    UI["React catalog"] --> API
    API --> DB["PostgreSQL"]
    DB --> API
    API --> UI
    CI["Test and smoke evidence"] -. verifies .-> API
```
