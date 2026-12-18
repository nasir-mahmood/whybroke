#!/usr/bin/env python3
"""Claude Code PreToolUse hook: block mutating commands while whybroke is installed. Fails closed."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
try:
    from whybroke.guard import is_safe
    if os.environ.get("WHYBROKE_GUARD", "on").lower() in ("0", "off", "false"):
        sys.exit(0)
    cmd = json.load(sys.stdin).get("tool_input", {}).get("command", "")
    ok, why = is_safe(cmd, strict=False)
except Exception as e:  # fail closed
    ok, why = False, f"whybroke guard error: {e}"
if not ok:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": f"whybroke is read-only: {why}. Give this command to the user to run."}}))
sys.exit(0)
