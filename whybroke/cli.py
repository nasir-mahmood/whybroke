"""whybroke CLI. Usage: <cmd> 2>&1 | whybroke · whybroke --pod NAME -n NS · whybroke --ci · whybroke --demo"""
import argparse
import json
import sys
from pathlib import Path

from . import __version__, collect, engine, patterns, render
from .redact import redact

DEMO = Path(__file__).parent / "demo"


def diagnose(raw, area=None, offline=False, model=None):
    ev = redact(raw)
    area = area or patterns.classify(ev)
    hits = patterns.match(ev)
    if hits and hits[0]["area"] != area and area == "unknown":
        area = hits[0]["area"]
    result = None if offline else engine.ask_claude(engine.prompt(area, ev, hits), model=model)
    if result:
        result["_source"] = "claude + playbook" + (f" (pattern hints: {', '.join(h['id'] for h in hits[:3])})" if hits else "")
    elif hits:
        result = engine.from_pattern(hits[0])
        if len(hits) > 1:
            result["causes"] += [{"cause": h["cause"], "status": "unverified", "evidence": h["evidence"]} for h in hits[1:3]]
    else:
        result = {"severity": "unknown", "summary": "No known pattern matched and Claude Code is not available.",
                  "check": ["Install/log in to Claude Code (`claude`) for AI diagnosis", "whybroke --changes"],
                  "_source": "none"}
    return area, result


def main(argv=None):
    ap = argparse.ArgumentParser(prog="whybroke", description="Expert-level, read-only diagnosis for DevOps errors.")
    ap.add_argument("--file", "-f", help="log file to diagnose ('-' for stdin)")
    ap.add_argument("--pod"); ap.add_argument("--deploy"); ap.add_argument("--helm"); ap.add_argument("--argo")
    ap.add_argument("--ci", nargs="?", const="latest", help="GitHub Actions run id (default: latest failed)")
    ap.add_argument("--repo", help="owner/repo for --ci")
    ap.add_argument("--cert", help="host[:port] to inspect"); ap.add_argument("--dns", help="hostname to resolve")
    ap.add_argument("--changes", action="store_true", help="show what changed recently")
    ap.add_argument("-n", "--namespace")
    ap.add_argument("--area", choices=patterns.AREAS)
    ap.add_argument("--offline", action="store_true", help="patterns only, no AI")
    ap.add_argument("--model"); ap.add_argument("--format", choices=["text", "markdown", "json"], default="text")
    ap.add_argument("--demo", nargs="?", const="list", help="run a bundled broken scenario")
    ap.add_argument("--version", action="version", version=f"whybroke {__version__}")
    a = ap.parse_args(argv)

    area = a.area
    if a.demo:
        demos = sorted(p.stem for p in DEMO.glob("*.log"))
        if a.demo == "list":
            print("Demo scenarios:\n  " + "\n  ".join(demos) + "\n\nRun: whybroke --demo <name>  (add --offline for patterns only)")
            return 0
        if a.demo not in demos:
            print(f"Unknown demo '{a.demo}'. Choose one of: " + ", ".join(demos), file=sys.stderr)
            return 2
        raw = (DEMO / f"{a.demo}.log").read_text()
    elif a.pod: raw, area = collect.pod(a.pod, a.namespace) + collect.changes(), area or "kubernetes"
    elif a.deploy: raw, area = collect.deploy(a.deploy, a.namespace) + collect.changes(), area or "kubernetes"
    elif a.helm: raw, area = collect.helm(a.helm, a.namespace), area or "helm-gitops"
    elif a.argo: raw, area = collect.argo(a.argo, a.namespace or "argocd"), area or "helm-gitops"
    elif a.ci: raw, area = collect.ci(None if a.ci == "latest" else a.ci, a.repo), area or "cicd"
    elif a.cert:
        h, _, p = a.cert.partition(":"); raw, area = collect.cert(h, p or "443"), area or "tls"
    elif a.dns: raw, area = collect.dns(a.dns), area or "network-dns"
    elif a.changes:
        print(redact(collect.changes())); return 0
    elif a.file and a.file != "-": raw = Path(a.file).read_text(errors="replace")
    elif not sys.stdin.isatty(): raw = sys.stdin.read()
    else:
        ap.print_help(); return 2
    if "AccessDenied" in raw or "PERMISSION_DENIED" in raw or "AuthorizationFailed" in raw:
        raw += "\n" + collect.identity()
    area, result = diagnose(raw, area, a.offline, a.model)
    print(json.dumps({"area": area, **result}, indent=2) if a.format == "json"
          else render.markdown(result, area) if a.format == "markdown" else render.text(result, area))
    return 0


if __name__ == "__main__":
    sys.exit(main())
