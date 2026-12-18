"""Instant, offline diagnosis from a library of known failure signatures."""
import json
import re
from pathlib import Path

DIR = Path(__file__).parent / "patterns"
AREAS = ["changes", "cicd", "docker", "kubernetes", "helm-gitops", "terraform", "cloud-access", "network-dns", "tls", "performance"]


def load():
    pats = []
    for f in sorted(DIR.glob("*.json")):
        for p in json.loads(f.read_text()):
            p["area"] = f.stem
            p["_rx"] = [re.compile(r, re.I | re.M) for r in p["match"]]
            pats.append(p)
    return pats


_KEYWORDS = {
    "kubernetes": r"\bpod\b|kubelet|CrashLoopBackOff|OOMKilled|ImagePull|kubectl|namespace|deployment|replicaset|FailedScheduling",
    "helm-gitops": r"\bhelm\b|chart|release|argocd|Argo CD|OutOfSync|sync",
    "terraform": r"terraform|\.tf\b|tfstate|provider \"|Error: .*resource",
    "docker": r"docker|Dockerfile|buildkit|\bFROM\b|layer|failed to solve",
    "cicd": r"GitHub Actions|##\[error\]|workflow|runner|gitlab|Jenkins|pipeline|job failed|Process completed with exit code",
    "cloud-access": r"AccessDenied|UnauthorizedOperation|PERMISSION_DENIED|AuthorizationFailed|forbidden|quota|credentials",
    "network-dns": r"no such host|NXDOMAIN|SERVFAIL|connection refused|timed out|i/o timeout|ECONNRESET|dial tcp",
    "tls": r"x509|certificate|tls|ssl|handshake",
    "performance": r"latency|throttl|p99|slow|saturation|load average|disk.*full|no space left",
}


def classify(text):
    scores = {a: len(re.findall(rx, text, re.I)) for a, rx in _KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else "unknown"


def match(text, pats=None):
    """Return matching patterns, best first, each with the evidence line that matched."""
    hits = []
    for p in pats or load():
        for rx in p["_rx"]:
            m = rx.search(text)
            if m:
                line = text[text.rfind("\n", 0, m.start()) + 1: (text.find("\n", m.end()) + 1 or len(text) + 1) - 1]
                hits.append({**{k: v for k, v in p.items() if k != "_rx"}, "evidence": line.strip()[:300]})
                break
    rank = {"high": 0, "medium": 1, "low": 2}
    return sorted(hits, key=lambda h: rank.get(h.get("confidence", "medium"), 1))
