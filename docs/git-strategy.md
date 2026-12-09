# Git branching strategy

Use simplified Gitflow to give experiments a common integration point and preserve a stable release line. M1 bootstraps `main` and `develop` at the same documentation commit. The following PR and release procedures apply to subsequent work.

```mermaid
flowchart LR
    MainBase["main release baseline"] --> Develop["develop integration"]
    Develop --> Feature["feature/catalog-filters"]
    Develop --> Experiment["feature/e3-trigram-search"]
    Feature -->|PR| Integrated["develop after integration"]
    Experiment -->|PR| Integrated
    Integrated --> Release["release/v0.1.0"]
    Release -->|Release PR and tag| MainRelease["main v0.1.0"]
    Release -->|Return release fixes| NextDevelop["develop next iteration"]
    MainRelease --> Hotfix["hotfix/checkout-correction"]
    Hotfix -->|Fix PR and patch tag| MainFixed["main v0.1.1"]
    MainFixed -->|Forward-port PR| NextDevelop
```

| Branch | Start from | Merge destination and purpose |
| --- | --- | --- |
| `main` | Repository default | Stable release history with version tags. |
| `develop` | `main` at bootstrap | Integration branch and staging source. |
| `feature/<topic>` | Current `develop` | PR to `develop` for a focused feature, fix, or controlled experiment. |
| `release/vX.Y.Z` | Verified `develop` SHA | PR to `main` and merge release fixes back into `develop`. |
| `hotfix/<topic>` | Current `main` | Fix PR to `main`, patch tag, then forward-port into `develop` and any affected active release. |

## Working agreements

- Synchronize the base branch with a fast-forward, then create branches with `git switch -c` using lowercase kebab-case topics. Use conventional commit prefixes such as `docs:`, `feat:`, `fix:`, `test:`, `perf:`, and `ci:`. Keep each commit focused and link requirement or experiment IDs where relevant.
- A PR records its purpose, requirement IDs, validation commands and results, and any migration or performance implications. For experiments, include the baseline SHA, candidate SHA, fixture or seed, and evidence links.
- Keep branches short-lived, coordinate overlapping edits in draft PRs, and merge the target branch into a shared topic branch when needed. Resolve conflicts by reviewing both intents, preserving intended behavior, and rerunning the relevant tests before requesting another review. Record the conflicting files and resolution in E6.
- Prefer squash merges for feature PRs. Use merge commits for release and hotfix PRs and their integration back to develop or an active release, preserving the shared history for later merges. Use forward fixes or revert commits for shared branches.
- When collaborators are available, request one independent review, resolve review conversations, and require checks on the current PR head. In solo exercises, record self-review and role-play separately from actual reviewer activity.
- Recommend PR-only changes, required checks once implemented, resolved conversations, and restricted force pushes and deletion on `main` and `develop`, where supported. Require independent approvals when staffing and repository settings permit. Record which settings actually reject changes during M3. [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

## Release, rollback, and hotfix

Verify the release candidate on staging, review migrations and rollback notes, merge to `main`, and tag the checked release SHA. Publish the verified artifact with its digest, migration version, and smoke results. Merge the release branch into `develop` to return release fixes. For an urgent correction, branch from `main`, run the same verification, tag a patch release, and forward-port the merged fix as shown above.

For a failed deployment, redeploy the last verified artifact if the schema is compatible and rerun smoke checks. For incompatible migrations, use the tested forward fix or approved backup recovery procedure. Record the release, impact, and recovery, and revert faulty source changes through a PR where appropriate.

## Trade-offs

Gitflow gives staged integration and clear places for experiments, release stabilization, and hotfixes. It adds synchronization work and allows divergence when releases or features stay open too long. GitHub Flow uses short-lived PRs to a single default branch and would simplify a solo project. Trunk-based development favors frequent small integrations and feature flags, reducing divergence while requiring fast, reliable checks and disciplined rollout controls. This lab uses Gitflow to exercise the integration and hotfix paths explicitly. [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow)

## M3 two-account workflow

This is a simulated two-developer workflow. The project owner controls both accounts. `asand7191` maintains the upstream repository and authored M2 on `feature/m2-minimal-application`. `andasand` is reserved for a later cross-repository contribution.

After the M2 PR is integrated into `develop`, `andasand` will fork the repository, sync its fork to upstream `develop`, and create a feature branch there. The contribution will reject explicitly supplied whitespace-only `q` values with a 422 response and add a PostgreSQL regression test. Keep absent or empty queries valid and continue trimming useful search terms. The M2 frontend already omits blank input when it builds its query string.

`andasand` will open a cross-repository PR against upstream `develop`. `asand7191` will inspect the diff and Actions results, request corrections if necessary, and merge the verified contribution. Capture the actual review and checks and identify both accounts in the evidence. Fork PRs run the ordinary read-only CI workflow without deployment secrets.
