# Contributing

## Add a failure pattern (5 minutes)
Edit `whybroke/patterns/<area>.json` and add an object:
```json
{"id": "k8s-example", "title": "...", "match": ["regex"], "cause": "...", "confidence": "high|medium|low",
 "severity": "critical|high|medium|low", "check": ["read-only command"], "fix": ["..."], "prevent": ["..."],
 "learn": "how an expert spots it", "example": "a real (redacted) log line that must match"}
```
The test suite checks that every pattern matches its own `example`. Run `python3 -m unittest discover -s tests`.

## Improve a playbook
`whybroke/playbooks/<area>.md`: order of checks, hidden causes, blast radius, prevention, read-only commands.
Cite real post-mortems or docs in your PR. Keep it expert and concise.

## Add a real benchmark case
`bench/cases/<name>/input.log` + `expected.json` with a known root cause (redact everything).

Rules: read-only commands only in `check`; never include real secrets; MIT licence.
