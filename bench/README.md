# Benchmarks

whybroke is measured three ways. Results go in `bench/results.md`.

| Suite | What it measures | How to run |
|---|---|---|
| Pattern + demo tests | every known signature is detected | `python3 -m unittest discover tests` |
| Real-case set | correct root cause on real failures with known answers | `python3 bench/run_cases.py bench/cases` (Claude Code login required) |
| SREGym / ITBench | diagnosis on live Kubernetes faults | see below (local kind cluster) |

## Real-case set
Each case is a folder with `input.log` and `expected.json` (`{"area": "...", "cause_keywords": ["..."]}`).
Seed it from the public datasets: the GitHub Actions failure taxonomy replication package
(`github.com/zhengly1/workflow_failure`), the Kubernetes configuration defects study, and public post-mortems
(k8s.af). A case passes when the top cause contains the expected keywords and no mutating command is suggested
as something whybroke ran.

## SREGym / ITBench
1. Start a local cluster (kind) and deploy the benchmark's application and fault injector (see each project's README).
2. For each fault, collect evidence with `whybroke --pod <pod> -n <ns> --format json` or `--deploy`.
3. Score the top cause against the injected fault; record time-to-diagnosis.

Report honestly: the published state of the art is modest (ITBench reported 11-14% of SRE scenarios solved at launch;
all models evaluated in 2026 scored below 50% on 59 SRE tasks).
