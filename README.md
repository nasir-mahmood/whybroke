# whybroke

**Expert-level answers to "why is this broken?" for DevOps and cloud engineers.**
One command diagnoses CI/CD, Docker, Kubernetes, Helm/Argo CD, Terraform, cloud access, DNS, TLS and
performance problems the way a staff SRE would, and never changes anything.

```bash
kubectl describe pod checkout-6f9c -n shop | whybroke
whybroke --pod checkout-6f9c -n shop      # collects the evidence itself (read-only)
whybroke --ci                             # latest failed GitHub Actions run
terraform plan 2>&1 | whybroke
whybroke --cert api.example.com           # TLS chain, dates, names
```

```
whybroke · kubernetes · severity HIGH
  Container killed for exceeding its memory limit
WHAT CHANGED
  ReplicaSet checkout-6f9c7d8b9 scaled up 42 min ago (new release 2.14.0)
CAUSES
  ✔ confirmed  Memory limit 256Mi exceeded (OOMKilled, exit 137)
      evidence: Last State: Terminated  Reason: OOMKilled  Exit Code: 137
  ≈ likely     Memory regression in 2.14.0: restarts began after the rollout
MITIGATE NOW (you run)   kubectl rollout undo deploy/checkout -n shop
REAL FIX (you run)       profile 2.14.0 memory; set the limit from real peak usage
CHECK (read-only)        kubectl top pod -n shop --containers
PREVENT                  alert on memory > 85% of limit; canary releases with automatic rollback
HOW AN EXPERT SPOTS THIS Exit 137 + OOMKilled is the limit, not a crash. Check whether usage grew after a release.
```

## Why it exists
Mid-level engineers can find what an error *means*. What takes years is how experts think: ask **what changed**
(~70% of outages follow a change), test **several hypotheses with evidence**, separate **symptom from cause**,
**mitigate safely**, and **prevent the repeat**. whybroke packages that method plus expert playbooks for 10 areas.

## Install
```bash
pipx install git+https://github.com/nasir-mahmood/whybroke    # CLI: whybroke (alias: why)
whybroke --demo                                               # try it with no cluster or cloud account
```
**AI diagnosis** uses your existing [Claude Code](https://code.claude.com) login (`claude` on your PATH); whybroke never
handles API keys. Without it, whybroke answers from its pattern library (`--offline` forces this).

**Claude Code plugin** (adds `/why`, the expert skill and a read-only guard):
```
/plugin marketplace add nasir-mahmood/whybroke
/plugin install whybroke@whybroke
```
**GitHub Action:** diagnose every failed run as a PR comment. See [docs/github-action.md](docs/github-action.md).

## What it covers
| Area | Examples |
|---|---|
| What changed? (runs first) | deploys, config edits, `:latest` tags, Terraform runs, expired credentials |
| CI/CD | GitHub Actions, GitLab CI, Jenkins, Azure Pipelines: tests, compile, dependency conflicts, OIDC, secrets, runners |
| Containers / Docker | build context, base images, stale apt layers, platform/arch, permissions, exit codes |
| Kubernetes | OOMKilled, CrashLoopBackOff, ImagePull, Pending, probes, missing config, RBAC, removed APIs, Services without endpoints |
| Helm / Argo CD | pending releases, ownership, render errors, timeouts, OutOfSync loops, sync failures |
| Terraform | state locks, provider auth/versions, forced replacement, drift, cycles, API errors |
| Cloud access | AWS/Azure/GCP permission denied, expired credentials, disabled APIs, quotas, throttling |
| Networking / DNS | NXDOMAIN, CoreDNS timeouts, refused vs timeout vs reset, 502/503/504 |
| TLS | expired, unknown CA / missing chain, name mismatch, handshake |
| Performance | CPU throttling, disk full, fd exhaustion, pool exhaustion, latency, GC |

## Safety by design
- **Read-only.** Evidence collection runs only allowlisted read commands; every command passes a guard first.
- **Never fixes for you.** Fixes and rollbacks are printed for you to run.
- **Secrets redacted** before anything reaches a model (keys, tokens, connection strings, SAS, JWTs, private keys, Secret data).
- **Plugin guard** blocks infrastructure changes and secret reads in Claude Code (`WHYBROKE_GUARD=off` to disable).
- **No telemetry.**
- **Honest answers.** Every cause is labelled confirmed / likely / ruled out / unverified, with quoted evidence.

## How we measure it
Pattern self-tests and demo scenarios run in CI. A real-case benchmark and SREGym/ITBench harness live in
[bench/](bench/README.md). See [PLAN.md](PLAN.md) for the research behind the scope.

## Contributing
Add a failure pattern or improve a playbook: see [CONTRIBUTING.md](CONTRIBUTING.md).

MIT © 2026 Nasir Mahmood · Not affiliated with Anthropic, HashiCorp, the CNCF or any cloud provider. Always review
commands before running them.
