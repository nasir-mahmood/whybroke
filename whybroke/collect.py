"""Read-only evidence collection. Every command passes guard.is_safe() before it runs."""
import shutil
import subprocess

from .guard import is_safe


def run(cmd: list, timeout: int = 20) -> str:
    ok, why = is_safe(cmd)
    if not ok:
        return f"[whybroke refused to run: {why}]"
    if not shutil.which(cmd[0]):
        return f"[{cmd[0]} not installed]"
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        out = (p.stdout + ("\n" + p.stderr if p.stderr.strip() else "")).strip()
        return out[-20000:] if out else "[no output]"
    except subprocess.TimeoutExpired:
        return f"[timed out after {timeout}s]"


def _section(title, cmd):
    return f"### $ {' '.join(cmd)}\n{run(cmd)}\n"


def _ns(ns):
    return ["-n", ns] if ns else []


def pod(name, ns=None):
    n = _ns(ns)
    cmds = [["kubectl", "get", "pod", name, "-o", "wide", *n], ["kubectl", "describe", "pod", name, *n],
            ["kubectl", "logs", name, "--tail=150", "--all-containers", *n],
            ["kubectl", "logs", name, "--previous", "--tail=150", "--all-containers", *n],
            ["kubectl", "get", "events", *n, "--field-selector", f"involvedObject.name={name}", "--sort-by=.lastTimestamp"],
            ["kubectl", "top", "pod", name, *n]]
    return "".join(_section("", c) for c in cmds)


def deploy(name, ns=None):
    n = _ns(ns)
    cmds = [["kubectl", "describe", "deployment", name, *n], ["kubectl", "rollout", "history", f"deployment/{name}", *n],
            ["kubectl", "get", "rs", *n, "-o", "wide"], ["kubectl", "get", "events", *n, "--sort-by=.lastTimestamp"]]
    return "".join(_section("", c) for c in cmds)


def ci(run_id=None, repo=None):
    r = ["-R", repo] if repo else []
    if not run_id:
        out = run(["gh", "run", "list", *r, "--status", "failure", "-L", "1", "--json", "databaseId", "-q", ".[0].databaseId"])
        run_id = out.strip() if out.strip().isdigit() else None
    if not run_id:
        return "[no failed GitHub Actions run found; is gh authenticated?]"
    return _section("", ["gh", "run", "view", run_id, *r]) + _section("", ["gh", "run", "view", run_id, *r, "--log-failed"])


def helm(release, ns=None):
    n = _ns(ns)
    return _section("", ["helm", "status", release, *n]) + _section("", ["helm", "history", release, "--max", "10", *n])


def argo(app, ns="argocd"):
    return _section("", ["kubectl", "get", "application", app, "-n", ns, "-o", "yaml"])


def cert(host, port="443"):
    return _section("", ["openssl", "s_client", "-connect", f"{host}:{port}", "-servername", host, "-showcerts"])


def dns(host):
    return _section("", ["dig", "+nocmd", "+noall", "+answer", "+comments", host]) if shutil.which("dig") \
        else _section("", ["nslookup", host])


def changes():
    """'What changed?': recent commits plus cluster/release history when available."""
    out = _section("", ["git", "log", "--since=48 hours ago", "-n", "15", "--date=iso", "--pretty=format:%h %ad %an %s"])
    if shutil.which("kubectl"):
        out += _section("", ["kubectl", "get", "events", "-A", "--sort-by=.lastTimestamp", "--field-selector", "type=Warning"])
    return out


def identity():
    out = ""
    for c in (["aws", "sts", "get-caller-identity"], ["gcloud", "config", "list", "--format=value(core.account,core.project)"],
              ["az", "account", "show", "--query", "{user:user.name, sub:name}", "-o", "tsv"]):
        if shutil.which(c[0]):
            out += _section("", c)
    return out
