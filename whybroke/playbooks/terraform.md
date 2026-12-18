# Terraform / IaC
Evidence: configuration data defects (wrong values) are consistently the most common IaC defect class.
Order of checks: which phase failed (init / validate / plan / apply)? → init: providers, backend, credentials · validate: references, types · plan: diffs, replacements, drift · apply: cloud API errors, quotas, permissions, eventual consistency.
Read the plan like an expert: look for `must be replaced` / `forces replacement` on stateful resources (data loss), unexpected deletes, `changed outside of Terraform` (drift), and counts that differ from what the PR intended.
Hidden causes: state on a laptop or an old state file restored (resources look 'new' → duplicates or destroy of real infra); lock left by a crashed run; module pinning an old provider major; renamed resources without `moved {}`; `count` → `for_each` index churn; data sources reading eventually consistent APIs; plan succeeds but apply hits API validation/quotas; credentials of the wrong account/project/subscription.
Blast radius: one state per environment; never run destroy/apply from an agent; prod changes via reviewed PR + CI apply.
Prevent: remote state with locking, `prevent_destroy`/deletion protection on stateful resources, policy-as-code blocking replace of databases, `moved {}`/`import {}` blocks reviewed in plans, nightly drift detection, tflint + checkov in CI.
Read-only commands: `terraform validate`, `terraform plan -out=tfplan` (in CI), `terraform show -json tfplan` piped to a redacting summariser, `terraform providers`, `terraform version`.
