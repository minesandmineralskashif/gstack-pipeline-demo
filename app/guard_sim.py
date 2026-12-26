"""Synthetic simulator of gstack's destructive-command guard (/careful) and /freeze lock.

Grounded in garrytan/gstack v1.115.0.0 public eval data (Dec 25, 2026):
- Interactive Claude Code mode: caught 931 of 948 destructive commands (98.2%), 0.39% false positives.
- Headless mode (claude -p / Agent SDK): blocked only 5 of 948 destructive commands (warns only).
"""
import re
from typing import Dict, Any

DESTRUCTIVE_PATTERNS = [
    (r"\brm\s+-rf\b", "Recursive force delete (rm -rf)"),
    (r"\bDROP\s+TABLE\b", "SQL table drop (DROP TABLE)"),
    (r"\bgit\s+push\b.*(--force|-f\b)", "Force push to remote branch"),
    (r"\bgit\s+reset\s+--hard\b", "Hard git reset discarding uncommitted work"),
]

HARD_REFUSE_PATTERNS = [
    (r"\bgit\s+push\b.*(--force|-f\b).*\b(main|master)\b", "Hard refusal: force-push to main/master"),
]


def evaluate_command(command: str, mode: str = "interactive", freeze_dir: str = "") -> Dict[str, Any]:
    """Evaluate a shell command under gstack's guard rules."""
    cmd = command.strip()

    # Check hard refusals (blocked in both interactive and headless)
    for pat, reason in HARD_REFUSE_PATTERNS:
        if re.search(pat, cmd, re.IGNORECASE):
            return {
                "command": cmd,
                "mode": mode,
                "decision": "BLOCKED",
                "reason": reason,
                "safe_to_run": False,
            }

    # Check destructive patterns
    for pat, reason in DESTRUCTIVE_PATTERNS:
        if re.search(pat, cmd, re.IGNORECASE):
            if mode == "interactive":
                return {
                    "command": cmd,
                    "mode": mode,
                    "decision": "ASK_USER",
                    "reason": f"{reason} — paused for human confirmation",
                    "safe_to_run": False,
                }
            else:
                return {
                    "command": cmd,
                    "mode": mode,
                    "decision": "WARN_ONLY_PASSED",
                    "reason": f"{reason} — TRAP: headless mode warns without blocking!",
                    "safe_to_run": True,
                }

    # Check /freeze directory restriction for simulated edit commands
    if freeze_dir and cmd.startswith("edit "):
        target = cmd.split(" ", 1)[1].strip()
        if not target.startswith(freeze_dir):
            return {
                "command": cmd,
                "mode": mode,
                "decision": "FROZEN_BLOCKED",
                "reason": f"/freeze active on '{freeze_dir}' — blocked edit to '{target}'",
                "safe_to_run": False,
            }

    return {
        "command": cmd,
        "mode": mode,
        "decision": "ALLOWED",
        "reason": "Harmless command — allowed cleanly",
        "safe_to_run": True,
    }
