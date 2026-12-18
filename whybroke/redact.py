"""Strip secrets before anything leaves the machine or reaches a model."""
import re

_RULES = [
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----", "[REDACTED PRIVATE KEY]"),
    (r'"private_key"\s*:\s*"[^"]+"', '"private_key": "[REDACTED]"'),
    (r"\b(AKIA|ASIA)[0-9A-Z]{16}\b", "[REDACTED AWS KEY ID]"),
    (r"(?i)(aws_secret_access_key|secretaccesskey)\s*[=:]\s*\S+", r"\1=[REDACTED]"),
    (r"DefaultEndpointsProtocol=[^;\s]+;AccountName=[^;\s]+;AccountKey=[^;\s]+(;[^\s\"']*)?", "[REDACTED AZURE CONNECTION STRING]"),
    (r"([?&]sig=)[A-Za-z0-9%+/=]{10,}", r"\1[REDACTED]"),
    (r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b", "[REDACTED JWT]"),
    (r"(?i)(authorization\s*:\s*(bearer|basic)\s+)\S+", r"\1[REDACTED]"),
    (r"\b(ghp|gho|ghu|ghs|ghr|github_pat)_[A-Za-z0-9_]{20,}\b", "[REDACTED GITHUB TOKEN]"),
    (r"\bglpat-[A-Za-z0-9_-]{20,}\b", "[REDACTED GITLAB TOKEN]"),
    (r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b", "[REDACTED SLACK TOKEN]"),
    (r"\bAIza[0-9A-Za-z_-]{35}\b", "[REDACTED GOOGLE API KEY]"),
    (r"\bsk-(ant-)?[A-Za-z0-9_-]{20,}\b", "[REDACTED API KEY]"),
    (r"(?i)\b([a-z][a-z0-9+.-]*://[^:/\s@]+:)[^@\s/]+@", r"\1[REDACTED]@"),
    (r"(?i)\b(password|passwd|pwd|secret|token|api[_-]?key|client[_-]?secret)(\"?\s*[=:]\s*\"?)[^\s\"',;]{4,}", r"\1\2[REDACTED]"),
]
_COMPILED = [(re.compile(p), r) for p, r in _RULES]
_SECRET_DATA = re.compile(r"(?m)^(\s*)(data|stringData):\s*\n((?:\1\s+[\w.-]+:\s*.*\n?)+)")


def redact(text: str) -> str:
    """Return text with secret values replaced. Kubernetes Secret data blocks are emptied."""
    text = _SECRET_DATA.sub(lambda m: f"{m.group(1)}{m.group(2)}: [REDACTED SECRET DATA]\n", text) \
        if re.search(r"(?m)^kind:\s*Secret\b", text) else text
    for rx, rep in _COMPILED:
        text = rx.sub(rep, text)
    return text
