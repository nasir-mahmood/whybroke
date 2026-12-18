<p align="center">
  <img src="docs/assets/banner.svg" alt="whybroke: why is it broken? Ask an expert SRE." width="100%">
</p>

<p align="center">
  <a href="https://github.com/nasir-mahmood/whybroke/actions/workflows/ci.yml"><img src="https://github.com/nasir-mahmood/whybroke/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-zero-2ea44f" alt="Zero dependencies">
  <img src="https://img.shields.io/badge/mode-read--only-0aa5a5?logo=shield&logoColor=white" alt="Read-only">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license"></a>
  <br>
  <img src="https://img.shields.io/badge/Claude%20Code-plugin-D97757?logo=anthropic&logoColor=white" alt="Claude Code plugin">
  <img src="https://img.shields.io/badge/kubectl-plugin-326CE5?logo=kubernetes&logoColor=white" alt="kubectl plugin">
  <img src="https://img.shields.io/badge/GitHub%20Action-ready-2088FF?logo=githubactions&logoColor=white" alt="GitHub Action">
  <img src="https://img.shields.io/badge/Kubernetes-326CE5?logo=kubernetes&logoColor=white" alt="Kubernetes">
  <img src="https://img.shields.io/badge/Terraform-844FBA?logo=terraform&logoColor=white" alt="Terraform">
  <img src="https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white" alt="Docker">
  <img src="https://img.shields.io/badge/Helm-0F1689?logo=helm&logoColor=white" alt="Helm">
  <img src="https://img.shields.io/badge/Argo%20CD-EF7B4D?logo=argo&logoColor=white" alt="Argo CD">
  <img src="https://img.shields.io/badge/AWS%20%C2%B7%20Azure%20%C2%B7%20GCP-232F3E?logo=icloud&logoColor=white" alt="AWS, Azure, GCP">
  <a href="https://github.com/nasir-mahmood/whybroke/stargazers"><img src="https://img.shields.io/github/stars/nasir-mahmood/whybroke?style=social" alt="GitHub stars"></a>
</p>

<h3 align="center">Expert-level answers to <i>"why is this broken?"</i> for DevOps and cloud engineers.</h3>

<p align="center">
  <a href="#-quick-start">Quick start</a> ·
  <a href="#-what-you-get">What you get</a> ·
  <a href="#-how-it-works">How it works</a> ·
  <a href="#-what-it-covers">Coverage</a> ·
  <a href="#-safety-by-design">Safety</a> ·
  <a href="#-use-it-everywhere">Plugin &amp; Action</a> ·
  <a href="CONTRIBUTING.md">Contribute</a>
</p>

---

Pipe in an error, a pod, a failed CI run or a `terraform plan`. whybroke works through it **like a staff SRE would**:
it asks *what changed*, tests several causes against the evidence, gives you a safe rollback and the real fix, and
shows you how an expert would have spotted it. **It never changes anything.**

```bash
kubectl why pod/checkout-6f9c -n shop          # as a kubectl plugin
kubectl describe pod checkout-6f9c -n shop | why # or pipe anything in
```

<p align="center">
  <img src="docs/assets/demo.gif" alt="kubectl why: diagnosing an OOMKilled pod in seconds" width="88%">
</p>

## 🚀 Quick start

### 1. Requirements
| Need | Why | Check |
|---|---|---|
| **Python 3.10+** | runs whybroke (standard library only, nothing else to install) | `python3 --version` |
| **pipx** *(recommended)* | installs CLI tools in their own isolated environment | `pipx --version` · install: `brew install pipx` / `sudo apt install pipx` / `pip install --user pipx` |
| **Claude Code** *(optional)* | turns on AI diagnosis; without it whybroke uses its 76 built-in patterns | `claude --version` |
| `kubectl`, `gh`, `helm`, `argocd`, `openssl`, `dig` *(optional)* | only needed for the matching `--pod`, `--ci`, `--helm`, `--argo`, `--cert`, `--dns` collectors | already on most DevOps machines |

### 2. Install
```bash
# Recommended
pipx install git+https://github.com/nasir-mahmood/whybroke

# Or with pip in a virtualenv
python3 -m venv .venv && source .venv/bin/activate
pip install git+https://github.com/nasir-mahmood/whybroke

# Or from source (to contribute)
git clone https://github.com/nasir-mahmood/whybroke && cd whybroke
pip install -e . && python3 -m unittest discover -s tests
```
This gives you three commands: `whybroke`, the short alias `why`, and `kubectl-why`, so **`kubectl why` works as a kubectl plugin** straight away (kubectl picks up any `kubectl-*` command on your PATH).

### 3. Try it in 30 seconds (no cluster or cloud account needed)
```bash
whybroke --version                     # confirm the install
whybroke --demo                        # list the 12 bundled broken scenarios
whybroke --demo k8s-oomkilled          # a pod killed for memory
whybroke --demo tf-replace --offline   # a plan that would destroy a database (patterns only)
whybroke --demo ci-oidc --format markdown > diagnosis.md   # ready to paste into a ticket or PR
```

### 4. Turn on AI diagnosis (optional)
```bash
npm install -g @anthropic-ai/claude-code   # skip if `claude` is already installed
claude                                     # sign in once; whybroke reuses this login
whybroke --demo k8s-oomkilled              # now answered by Claude using the expert playbooks
```
whybroke never asks for or stores an API key. Add `--offline` any time to keep everything on your machine,
or `--model <name>` to choose the Claude model.

### 5. Use it on a real problem
| You have | Run |
|---|---|
| An error in your terminal | `some-command 2>&1 \| why` |
| A broken pod | `kubectl why pod/checkout-6f9c -n shop` or `whybroke --pod checkout-6f9c -n shop` |
| A broken deployment | `kubectl why deploy/checkout -n shop` |
| A failed GitHub Actions run | `whybroke --ci` (latest) or `whybroke --ci 1234567890` |
| A stuck Helm release / Argo CD app | `whybroke --helm checkout -n shop` · `whybroke --argo checkout` |
| A scary `terraform plan` | `terraform plan 2>&1 \| why` |
| A TLS or DNS problem | `whybroke --cert api.example.com` · `whybroke --dns api.example.com` |
| "It worked yesterday" | `kubectl why changes -n shop` or `whybroke --changes` |
| A saved log file | `whybroke -f build.log` |

**Useful flags:** `-n <namespace>` · `--area kubernetes` (skip auto-detect) · `--offline` · `--format text|markdown|json` · `--repo owner/name` (for `--ci`).

**Shell tip:** add `alias wb='whybroke'` and pipe anything into it: `make deploy 2>&1 | wb`.

## 🎯 What you get

Every answer has the same shape, the one experienced on-call engineers use:

| Section | What it tells you |
|---|---|
| **Severity + summary** | How bad it is, in one line |
| **What changed** | The deploy, config edit or credential expiry that most likely triggered it |
| **Causes** | Each one marked ✔ confirmed · ≈ likely · ✗ ruled out · ? unverified, **with the evidence line quoted** |
| **Mitigate now** | The fastest safe way to stop the bleeding, plus how to roll back |
| **Real fix** | What to change so it is actually fixed |
| **Check** | Read-only commands to confirm the diagnosis yourself |
| **Prevent** | The alert, test or guardrail that stops it happening again |
| **How an expert spots this** | The mental shortcut, so next time you don't need the tool |

### Without vs with whybroke

| | Googling the error / plain chatbot | **whybroke** |
|---|---|---|
| Starts with | The error message | **What changed** (~70% of outages follow a change) |
| Causes | One guess | Several hypotheses, each tied to evidence |
| Honesty | Sounds sure even when it's wrong | confirmed / likely / ruled out / unverified |
| Safety | May tell you to `kubectl delete` or `terraform apply` | Read-only; you run every fix yourself |
| Secrets | You paste logs with tokens in them | Redacted before anything reaches a model |
| Works offline | No | Yes, from 76 built-in failure patterns |
| Makes you better | No | Teaches the expert shortcut every time |

## 🧠 How it works

```mermaid
flowchart LR
    A[Error / pod / CI run / plan] --> B[Collect evidence<br/><sub>allowlisted read-only commands</sub>]
    B --> C[Redact secrets]
    C --> D[Classify area<br/><sub>10 areas</sub>]
    D --> E[Match 76 known<br/>failure patterns]
    E --> F{Claude Code<br/>available?}
    F -- yes --> G[AI diagnosis following<br/>expert method + area playbook]
    F -- no --> H[Offline answer<br/>from best pattern]
    G --> I[Structured answer:<br/>cause · evidence · mitigate · fix · prevent]
    H --> I
```

1. **Evidence:** reads what you piped, or runs a short list of allowlisted read-only commands (`kubectl describe`,
   `gh run view --log-failed`, `helm status`, `openssl s_client`, `dig`, `git log`). Every command passes a guard first.
2. **Redaction:** strips keys, tokens, connection strings, SAS signatures, JWTs, private keys and Kubernetes Secret data.
3. **Method:** follows the [Google SRE troubleshooting approach](https://sre.google/sre-book/effective-troubleshooting/)
   plus the USE and RED methods, with a written playbook for each area.
4. **Answer:** uses your existing [Claude Code](https://code.claude.com) login for the AI diagnosis (whybroke never
   touches API keys). Without it, or with `--offline`, it answers from the pattern library.

## 🗺️ What it covers

| Area | Examples |
|---|---|
| 🔍 **What changed?** (always first) | deploys, config edits, `:latest` tags, Terraform runs, expired credentials |
| ⚙️ **CI/CD** | GitHub Actions, GitLab CI, Jenkins, Azure Pipelines: tests, compile, dependency conflicts, OIDC, secrets, runners |
| 🐳 **Containers / Docker** | build context, base images, stale apt layers, platform/arch, permissions, exit codes |
| ☸️ **Kubernetes** | OOMKilled, CrashLoopBackOff, ImagePull, Pending, probes, missing config, RBAC, removed APIs, Services without endpoints |
| ⛵ **Helm / Argo CD** | pending releases, ownership conflicts, render errors, timeouts, OutOfSync loops, sync failures |
| 🏗️ **Terraform** | state locks, provider auth/versions, forced replacement, drift, cycles, API errors |
| 🔐 **Cloud access** | AWS / Azure / GCP permission denied, expired credentials, disabled APIs, quotas, throttling |
| 🌐 **Networking / DNS** | NXDOMAIN, CoreDNS timeouts, refused vs timeout vs reset, 502 / 503 / 504 |
| 🔒 **TLS** | expired certificates, unknown CA / missing chain, name mismatch, handshake failures |
| 📈 **Performance** | CPU throttling, disk full, fd exhaustion, connection-pool exhaustion, latency, GC pauses |

**Try one:** `whybroke --demo tf-replace`, `ci-oidc`, `dns-timeout`, `tls-expired`, `helm-pending`, `az-authz` …
(`whybroke --demo` lists all 12).

## 🛡️ Safety by design

> whybroke is built for the moment you are stressed and production is down, which is exactly when a tool must not make things worse.

- ✅ **Read-only.** Only allowlisted read commands run, and every one passes a guard that blocks `apply`, `delete`,
  `rollout`, `scale`, mutating cloud CLI calls, `rm`, `sudo` and secret reads.
- ✅ **Never fixes for you.** Fixes and rollbacks are printed for you to review and run.
- ✅ **Secrets redacted** before anything reaches a model.
- ✅ **Honest answers.** Every cause is labelled, with quoted evidence. "Unverified" is a valid answer.
- ✅ **No telemetry, no API keys, zero dependencies** (Python standard library only).

## 🔌 Use it everywhere

**kubectl plugin:** installed automatically with whybroke. `kubectl why pod/<name>`, `kubectl why deploy/<name>`, `kubectl why changes`, plus any whybroke flag (`--offline`, `--format markdown`).

**Claude Code plugin:** adds `/why`, the expert diagnosis skill, and a guard that blocks infrastructure changes and
secret reads during your Claude Code sessions.

```
/plugin marketplace add nasir-mahmood/whybroke
/plugin install whybroke@whybroke
```

**GitHub Action:** every failed workflow run gets a diagnosis in the job summary and as a PR comment.

```yaml
on:
  workflow_run: {workflows: ["CI"], types: [completed]}
permissions: {actions: read, contents: read, pull-requests: write}
jobs:
  diagnose:
    if: github.event.workflow_run.conclusion == 'failure'
    runs-on: ubuntu-latest
    steps:
      - uses: nasir-mahmood/whybroke@main
        with:
          anthropic-api-key: ${{ secrets.ANTHROPIC_API_KEY }}   # optional: omit for pattern-only mode
```

Full options: [docs/github-action.md](docs/github-action.md).

## ❓ FAQ

<details><summary><b>Do I need an Anthropic API key?</b></summary>
Not for the CLI: AI diagnosis uses the <code>claude</code> CLI you are already signed in to, and without it whybroke works fully offline from its pattern library. The GitHub Action takes an optional <code>anthropic-api-key</code> secret; leave it out for pattern-only mode.
</details>

<details><summary><b>Will it ever change my cluster, cloud or repo?</b></summary>
No. It only runs allowlisted read commands, each checked by a guard, and it prints fixes instead of running them. See <a href="SECURITY.md">SECURITY.md</a>.
</details>

<details><summary><b>Is my log data sent anywhere?</b></summary>
Only to Claude, through your own Claude Code session, and only after redaction. With <code>--offline</code> nothing leaves your machine.
</details>

<details><summary><b>Who is it for?</b></summary>
Mid-level DevOps, platform and cloud engineers who can read an error but want the judgement of someone who has seen it a hundred times, and seniors who want a fast, safe first pass during an incident.
</details>

## 📏 How we measure it

Pattern self-tests and all demo scenarios run in CI on every push. A real-case benchmark harness lives in
[bench/](bench/README.md), and [PLAN.md](PLAN.md) explains the research behind the scope.

## 🤝 Contributing

Seen a failure whybroke doesn't know yet? Adding a pattern is one JSON entry with a real example.
See [CONTRIBUTING.md](CONTRIBUTING.md). **If whybroke saved you time, give it a ⭐; it helps other engineers find it.**

---

<p align="center">
  MIT © 2026 <a href="https://github.com/nasir-mahmood">Nasir Mahmood</a> ·
  Not affiliated with Anthropic, HashiCorp, the CNCF or any cloud provider. Always review commands before running them.
</p>
