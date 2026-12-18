# What changed? (runs first for every area)
Check in this order, within the incident window (start time minus ~1 h):
1. Deploys/rollouts: `kubectl rollout history`, ReplicaSet ages, Argo CD/Helm history, CI deploy jobs.
2. Config: ConfigMaps/Secrets updated, feature flags, env vars, Helm values.
3. Infrastructure: Terraform applies, autoscaling events, node pool upgrades, Kubernetes version upgrades.
4. Dependencies: new image digests behind a mutable tag, base image updates, library releases (unpinned), provider upgrades.
5. External: certificate rotation, DNS record changes, cloud provider incidents, traffic spikes or new clients.
Hidden causes: `:latest` tags (code changed without a deploy record), cron jobs, expired credentials (time is a change), a cert or token that expired overnight.
Expert move: line up the first error timestamp with the change timeline. A change minutes before the first error is the prime suspect; roll it back if impact continues.
