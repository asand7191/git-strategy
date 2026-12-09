# CI and deployment verification

The [Catalog CI workflow](../.github/workflows/ci.yml) runs on pull requests targeting `develop` and pushes to `develop`. It checks out the submitted code with read-only contents permission and disables persisted checkout credentials. A random password generated on the disposable runner protects the temporary PostgreSQL database. Fork PR jobs use the standard `pull_request` event with no repository or deployment secrets.

```mermaid
flowchart LR
    Event["PR to develop or push to develop"] --> Build["Install dependencies and build storefront"]
    Build --> DB["Start Compose and initialize PostgreSQL"]
    DB --> Test["Run Pytest against PostgreSQL"]
    Test --> Seed["Import 40 synthetic products"]
    Seed --> Smoke["Check health, frontend assets, and database-backed catalog"]
```

Compose tears down the runner's containers and test volume on exit. A failure in setup, build, tests, seed, or smoke fails the check. GitHub may require a maintainer to approve a first-time fork run depending on repository settings.

Continuous integration checks proposed and integrated changes automatically. Continuous delivery keeps verified artifacts ready for an authorized release. Continuous deployment promotes each eligible change automatically. The M2 workflow provides CI and disposable deployment verification.

A later staging job could publish the verified image with its commit and digest, deploy it on a trusted `develop` push, and rerun smoke tests. A production job could promote that same digest from a release tag after authorized environment approval. Record deployment results, compatibility checks, and the previous verified digest for rollback. Keep credentials in protected environments and out of PR jobs. [GitHub deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)
