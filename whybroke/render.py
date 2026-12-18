"""Terminal and Markdown output in one fixed expert format."""
import os
import sys

_C = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
def _c(code, s): return f"\033[{code}m{s}\033[0m" if _C else s

ICON = {"confirmed": "✔ confirmed", "likely": "≈ likely", "ruled_out": "✘ ruled out", "unverified": "? unverified"}


def text(d, area):
    out = [_c("1", f"whybroke · {area} · severity {d.get('severity', '?').upper()}"), f"  {d.get('summary', '')}", ""]
    def sec(t, items):
        if items:
            out.append(_c("36;1", t))
            out.extend(f"  {i}" for i in (items if isinstance(items, list) else [items]))
            out.append("")
    sec("WHAT CHANGED", d.get("what_changed"))
    if d.get("causes"):
        out.append(_c("36;1", "CAUSES"))
        for c in d["causes"]:
            out.append(f"  {ICON.get(c.get('status'), c.get('status', ''))}  {c.get('cause')}")
            if c.get("evidence"):
                out.append(_c("2", f"      evidence: {c['evidence']}"))
        out.append("")
    m = d.get("mitigate") or {}
    sec("MITIGATE NOW (you run)", m.get("steps"))
    sec("ROLLBACK", m.get("rollback"))
    sec("REAL FIX (you run)", d.get("fix"))
    sec("CHECK (read-only)", d.get("check"))
    sec("PREVENT", d.get("prevent"))
    sec("HOW AN EXPERT SPOTS THIS", d.get("learn"))
    sec("ALSO INVOLVE", d.get("owner"))
    if d.get("_source"):
        out.append(_c("2", f"source: {d['_source']}"))
    return "\n".join(out)


def markdown(d, area):
    md = [f"### whybroke · {area} · severity **{d.get('severity', '?')}**", d.get("summary", ""), ""]
    if d.get("what_changed"):
        md += ["**What changed:** " + str(d["what_changed"]), ""]
    if d.get("causes"):
        md += ["| Status | Cause | Evidence |", "|---|---|---|"]
        md += [f"| {ICON.get(c.get('status'), '')} | {c.get('cause')} | `{str(c.get('evidence', ''))[:160]}` |" for c in d["causes"]]
        md.append("")
    for t, k in (("Mitigate now", None), ("Real fix", "fix"), ("Check (read-only)", "check"), ("Prevent", "prevent")):
        items = (d.get("mitigate") or {}).get("steps") if k is None else d.get(k)
        if items:
            md += [f"**{t}**"] + [f"- {i}" for i in items] + [""]
    if d.get("learn"):
        md += [f"> **How an expert spots this:** {d['learn']}"]
    return "\n".join(md)
