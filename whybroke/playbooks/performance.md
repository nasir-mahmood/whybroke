# Performance and capacity
Method: **RED** for services (Rate, Errors, Duration as distributions) to find *which* service is slow, then **USE** for resources (Utilisation, Saturation, Errors for CPU, memory, disk, network, connection pools, file descriptors, threads) to find *what* is constrained. Then: what changed?
Order of checks: is it all endpoints or one? all users or a segment? started at a change or a traffic shift? → saturation signals (CPU throttling, run queue, memory pressure/OOMs, disk full/IO wait, pool waits, fd exhaustion, GC time) → dependency latency (DB, cache, external APIs).
Hidden causes: CPU limits throttling while utilisation looks low; per-pod connection pools multiplied by replicas exceeding DB max_connections (scaling out makes it worse); GC pauses from heap not sized to the container; noisy neighbours on shared nodes; retries amplifying load (retry storms); N+1 queries after a release; cold caches after restarts; disk filling from logs.
Correlation trap: during incidents many metrics spike together. The cause usually moves first; confirm ordering by timestamp before naming a cause.
Mitigate: roll back the recent change, shed or rate-limit load, scale the saturated resource (not everything).
Prevent: SLOs with burn-rate alerts, throttling and saturation alerts, pool sizing rule (replicas x pool <= DB max), load tests in CI for hot paths.
Read-only commands: `kubectl top`, metrics queries (Prometheus/Grafana/CloudWatch/Azure Monitor/Cloud Monitoring), `df -h`, `ls /proc/<pid>/fd | wc -l`.
