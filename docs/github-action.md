# GitHub Action

Add `.github/workflows/whybroke.yml` to diagnose every failed CI run:

```yaml
name: whybroke
on:
  workflow_run:
    workflows: ["CI"]          # your workflow names
    types: [completed]
permissions:
  actions: read
  contents: read
  pull-requests: write
jobs:
  diagnose:
    if: github.event.workflow_run.conclusion == 'failure'
    runs-on: ubuntu-latest
    steps:
      - uses: nasir-mahmood/whybroke@main
        with:
          anthropic-api-key: ${{ secrets.ANTHROPIC_API_KEY }}   # optional: omit for pattern-only mode
```
The diagnosis goes to the job summary and, for PRs, a comment. Logs are redacted before analysis.
