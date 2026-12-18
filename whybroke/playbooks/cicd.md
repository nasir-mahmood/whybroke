# CI/CD (GitHub Actions, GitLab CI, Jenkins, Azure Pipelines)
Evidence from 375 analysed GitHub Actions failures: tests 32%, compile errors 14.4%, dependency conflicts 12%, then config, quality gates and workflow errors.
Order of checks:
1. Find the **first** error, not the last line ("exit code 1" is never the cause).
2. Did the same job fail on the default branch recently? Yes → flaky test, upstream break or infra issue, not this change.
3. Classify: test · compile · dependency · workflow config · permissions/secrets/OIDC · runner (disk, timeout, network) · external service/rate limit.
4. Flaky check: passed on re-run or fails intermittently across runs → flaky. Treat as a bug with an owner, not "fixed".
5. "Works locally": compare toolchain versions, lockfiles, env vars, OS/arch, timezone, network access.
Hidden causes: unpinned dependency released today; cache restoring stale artefacts; fork PRs have no secrets and a read-only token; `environment:` jobs change the OIDC subject; action major-version runtime deprecations; Docker Hub anonymous pull limits on shared runners.
Blast radius: is it one PR, every PR, or main? Main red blocks everyone: escalate.
Prevent: lockfiles + Renovate batches, actionlint in pre-commit, `permissions: {}` defaults, per-step timeouts, flaky-test tracking, cache keys that include lockfile hashes.
Read-only commands: `gh run view <id> --log-failed`, `gh run list --workflow <wf> -L 20`, `actionlint`.
