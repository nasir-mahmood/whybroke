"""Decide whether a shell command could change anything. whybroke itself only runs commands that pass."""
import re
import shlex

_MUTATING = {
    "kubectl": r"\b(apply|create|delete|edit|patch|replace|scale|autoscale|annotate|label|taint|cordon|uncordon|drain|"
               r"exec|cp|run|expose|set|rollout\s+(restart|undo|pause|resume)|debug|port-forward|proxy|attach)\b",
    "helm": r"\b(install|upgrade|uninstall|delete|rollback|push|repo\s+(add|remove|update)|plugin\s+install)\b",
    "terraform": r"\b(apply|destroy|import|state|taint|untaint|force-unlock|refresh|workspace\s+(new|delete|select)|login|init\s+-upgrade|console|output)\b",
    "tofu": r"\b(apply|destroy|import|state|taint|untaint|force-unlock|refresh)\b",
    "argocd": r"\b(app\s+(sync|delete|set|create|rollback|terminate-op|patch)|login|repo\s+add|cluster\s+(add|rm))\b",
    "docker": r"\b(rm|rmi|kill|stop|restart|prune|push|run|exec|system\s+prune|volume\s+rm|network\s+rm|login)\b",
    "git": r"\b(push|reset\s+--hard|clean\s+-[a-z]*f|checkout\s+--\s|rebase|commit|merge|tag\s+-d)\b",
    "gh": r"\b(run\s+(rerun|cancel|delete)|pr\s+(merge|close|create|edit)|release\s+(create|delete)|secret|variable\s+(set|delete)|api\s+-X\s*(POST|PUT|PATCH|DELETE))\b",
    "aws": r"\b(create|delete|put|update|modify|terminate|stop|start|reboot|attach|detach|associate|disassociate|run-instances|"
           r"authorize|revoke|tag-resource|untag-resource|deregister|register|set|cp|mv|rm|sync|invoke)",
    "gcloud": r"\b(create|delete|update|patch|deploy|set|unset|add-iam-policy-binding|remove-iam-policy-binding|start|stop|"
              r"reset|resize|import|enable|disable|cp|mv|rm|rsync|ssh|scp)\b",
    "gsutil": r"\b(cp|mv|rm|rsync|rb|mb|setmeta|acl|iam)\b",
    "az": r"\b(create|delete|update|set|add|remove|start|stop|restart|deallocate|purge|assign|deploy|scale|upload|"
          r"import|reset|regenerate|invoke)\b",
}
_ALWAYS_BLOCK = re.compile(r"(^|\s)(rm|mv|dd|mkfs\w*|shutdown|reboot|chmod|chown|sudo|su|kill|pkill|systemctl|truncate)(\s|$)")
_SECRET_READ = re.compile(r"\b(get\s+secrets?\b.*-o\s*(yaml|json)|get-secret-value|secrets\s+versions\s+access|"
                          r"keyvault\s+secret\s+show|print-access-token|get-access-token|keys\s+list)\b")


_INFRA = {"kubectl", "helm", "terraform", "tofu", "argocd", "aws", "gcloud", "gsutil", "az", "docker"}


def is_safe(cmd, strict=True) -> tuple:
    """(True, '') if the command is read-only, else (False, reason). Accepts a string or list.
    strict=True (whybroke's own collection): everything must be read-only.
    strict=False (plugin hook): only infrastructure changes and secret reads are blocked."""
    text = cmd if isinstance(cmd, str) else shlex.join(cmd)
    for part in re.split(r"\|\||&&|;|\|", text):
        part = part.strip()
        if not part:
            continue
        if strict and re.search(r"[`$]\(|>\s*[^&\s]", part) and not re.search(r"2>&1|>\s*/dev/null", part):
            return False, f"shell substitution or file write in: {part}"
        try:
            toks = shlex.split(part)
        except ValueError:
            return False, f"cannot parse: {part}"
        if not toks:
            continue
        prog = toks[0].rsplit("/", 1)[-1]
        rest = " ".join(toks[1:])
        if not strict and prog not in _INFRA:
            continue
        if strict and _ALWAYS_BLOCK.search(" " + prog + " "):
            return False, f"`{prog}` can change the system"
        if _SECRET_READ.search(rest):
            return False, f"`{prog} {rest}` reads secret values"
        rx = _MUTATING.get(prog)
        if rx and re.search(rx, rest):
            return False, f"`{prog} {rest}` can change infrastructure"
    return True, ""
