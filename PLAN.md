# whybroke — plan

**Goal:** expert-level diagnosis for mid-level DevOps engineers. One command explains why something
is broken the way a senior SRE would: triage → what changed → ranked causes with evidence →
mitigation + real fix → prevention → how to spot it next time. Read-only, always.

## Scope (10 areas)
1. CI/CD (GitHub Actions, GitLab CI, Jenkins, Azure Pipelines) · 2. Containers/Docker · 3. Kubernetes workloads
4. Helm + GitOps (Argo CD) · 5. Terraform/IaC · 6. Cloud access & limits (AWS/Azure/GCP) · 7. Networking & DNS
8. Certificates & TLS · 9. Performance & capacity (USE/RED) · 10. "What changed?" (cross-cutting, runs first)

Out of scope: security IR, FinOps, database internals, application bugs (tool says who to ask).

## Expert method (every diagnosis)
Triage → What changed → 2–3 hypotheses → test with quoted evidence (confirmed / ruled out / unverified)
→ fix in two layers (safe mitigation + real fix, with rollback) → prevent (alert/test/policy/limit) → teach.

## Evidence base
CI failure taxonomy (375 GHA failures: tests 32%, compile 14.4%, dependency conflicts 12%) · Kubernetes config
defects (719 defects, 15 categories) · ~70% of outages follow a change (Google SRE) · DNS/CPU-limit patterns from
public Kubernetes post-mortems · expired certificates caused outages at ~1/3 of orgs · tool adoption (Docker 71%,
Kubernetes 82% in prod among container users, Helm 75%, GHA 51%).

## How it is proven
Pattern self-tests (every pattern ships an example) · real-case test set · SREGym/ITBench harness (run locally)
· blind review by senior engineers · metrics: correct cause, time to cause, evidence quality, zero mutations.

# Implementation

| Part | Where | Notes |
|---|---|---|
| CLI `whybroke` (alias `why`) | `whybroke/cli.py` | stdlib only; pipe, `--file`, `--pod/--deploy/--ci/--helm/--argo/--cert/--dns`, `--demo` |
| Evidence collection | `whybroke/collect.py` | allowlisted read-only commands, 20 s timeout each |
| Redaction | `whybroke/redact.py` | keys, tokens, connection strings, SAS, JWT, private keys, Secret data |
| Pattern library | `whybroke/patterns/*.json` | instant, offline answers; each pattern has an `example` |
| Expert playbooks | `whybroke/playbooks/*.md` | one per area + `method.md`; shared by CLI, plugin, Action |
| AI diagnosis | `whybroke/engine.py` | `claude -p` (user's Claude Code login), tools disabled, evidence + playbook in prompt |
| Guard | `whybroke/guard.py` + `hooks/` | blocks mutating kubectl/helm/terraform/argocd/cloud/docker/git commands |
| Claude Code plugin | `.claude-plugin/`, `commands/why.md`, `skills/whybroke/` | `/why`, uses the same playbooks + guard hook |
| GitHub Action | `action.yml` | comments a diagnosis on failed runs; patterns-only without an API key |
| Tests | `tests/` | pattern examples, redaction leaks, guard, CLI, demo |
| Benchmarks | `bench/` | SREGym / ITBench runner scripts + results template |

Build order (single release): core engine → patterns + playbooks → plugin + hook → Action → tests → docs → push.
