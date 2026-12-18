# Kubernetes workloads
Evidence: in 719 real configuration defects the top categories were broken references between objects, unmet dependencies, security/access control and invalid data fields; their usual effects were wrong behaviour, outages and crashes.
Order of checks:
1. `kubectl get pod -o wide` → phase/status/restarts/node. Then `describe` → **Events** and **Last State** (exit code, reason).
2. Map status → playbook: Pending (scheduling: requests, taints/affinity, PVC zone, quota) · ImagePullBackOff (not found / auth / network) · CreateContainerConfigError (missing ConfigMap/Secret/key) · CrashLoopBackOff (`logs --previous`, exit code) · Running but not Ready (readiness probe, dependencies) · Running and Ready but broken (Service selector/endpoints, NetworkPolicy, config values).
3. Exit codes: 1 app error · 137 SIGKILL (OOMKilled if reason says so, else liveness/eviction) · 139 segfault · 143 SIGTERM (graceful stop, slow shutdown).
4. Is it one pod, one node, or all replicas? One node → node problem (pressure, CNI, disk). All replicas after a rollout → the change.
Hidden causes: liveness probes that check dependencies (restart storms); requests far above usage blocking scheduling; CPU limits throttling latency-sensitive apps; Service selector/label typos (no endpoints); cross-namespace references; removed API versions after upgrades; `:latest` with `IfNotPresent` running different code per node; PDBs blocking drains; HPA fighting manual replica counts.
Blast radius: shared namespace quotas, cluster-scoped objects (CRDs, webhooks: a failing admission webhook blocks all deploys).
Prevent: kubeconform + policy (Kyverno/Gatekeeper) in CI, pluto before upgrades, requests from VPA data, alerts on pending pods/restarts/OOMKills, startupProbes for slow apps.
Read-only commands: `kubectl describe pod`, `kubectl logs --previous`, `kubectl get events --sort-by=.lastTimestamp`, `kubectl auth can-i ... --as`, `kubectl get endpoints`, `kubectl top`.
