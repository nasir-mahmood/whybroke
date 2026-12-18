"""Expert diagnosis: pattern hints + area playbook + redacted evidence -> Claude (headless, no tools)."""
import json
import re
import shutil
import subprocess
from pathlib import Path

PLAYBOOKS = Path(__file__).parent / "playbooks"

SCHEMA = """Reply with ONLY a JSON object:
{"severity": "critical|high|medium|low", "summary": "one sentence",
 "what_changed": "recent change that likely triggered this, or 'unknown - check: <command>'",
 "causes": [{"cause": "...", "status": "confirmed|likely|ruled_out|unverified", "evidence": "quoted line(s) from the input"}],
 "mitigate": {"steps": ["..."], "rollback": "..."}, "fix": ["..."],
 "check": ["read-only commands that confirm the cause"], "prevent": ["alert/test/policy/limit"],
 "learn": "how an expert would spot this next time, 1-2 sentences", "owner": "who to involve if outside DevOps, else null"}"""


def prompt(area, evidence, hints):
    method = (PLAYBOOKS / "method.md").read_text()
    book = (PLAYBOOKS / f"{area}.md").read_text() if (PLAYBOOKS / f"{area}.md").exists() else ""
    hint_txt = "\n".join(f"- {h['id']}: {h['title']} (evidence: {h['evidence']})" for h in hints[:5]) or "- none"
    return (f"You are a staff-level SRE helping a mid-level engineer. Diagnose read-only; never claim you ran anything.\n"
            f"Follow this method:\n{method}\n\nArea playbook ({area}):\n{book}\n\n"
            f"Known-pattern matches (verify, do not trust blindly):\n{hint_txt}\n\n"
            f"Evidence (secrets redacted):\n<evidence>\n{evidence[-60000:]}\n</evidence>\n\n"
            f"Only quote evidence that appears above. If evidence is insufficient, say which read-only command would settle it.\n{SCHEMA}")


def ask_claude(text, model=None, timeout=180):
    """Call Claude Code headless with every tool disabled. Returns dict or None."""
    if not shutil.which("claude"):
        return None
    cmd = ["claude", "-p", "--output-format", "json", "--max-turns", "1",
           "--disallowedTools", "Bash,Edit,Write,MultiEdit,NotebookEdit,WebFetch,WebSearch,Task"]
    if model:
        cmd += ["--model", model]
    try:
        p = subprocess.run(cmd, input=text, capture_output=True, text=True, timeout=timeout)
        body = json.loads(p.stdout).get("result", "") if p.stdout.strip().startswith("{") else p.stdout
        m = re.search(r"\{[\s\S]*\}", body)
        return json.loads(m.group(0)) if m else {"summary": body.strip()[:2000]}
    except (subprocess.TimeoutExpired, json.JSONDecodeError, ValueError):
        return None


def from_pattern(h):
    """Turn the best pattern hit into the same answer shape (offline mode)."""
    return {"severity": h.get("severity", "medium"), "summary": h["title"],
            "what_changed": h.get("changed", "unknown - run: whybroke --changes"),
            "causes": [{"cause": h["cause"], "status": "likely" if h.get("confidence") != "high" else "confirmed",
                        "evidence": h["evidence"]}],
            "mitigate": {"steps": h.get("mitigate", []), "rollback": h.get("rollback", "")},
            "fix": h.get("fix", []), "check": h.get("check", []), "prevent": h.get("prevent", []),
            "learn": h.get("learn", ""), "owner": h.get("owner"), "_source": f"pattern {h['id']}"}
