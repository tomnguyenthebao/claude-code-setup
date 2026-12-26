"""PreToolUse guard. Exit 2 + stderr reason blocks the tool call.

Blocks:
- destructive shell commands (Bash / PowerShell tools)
- ACL / ownership changes (icacls, takeown, Set-Acl, cacls)
- any write-type tool or shell command that targets a protected directory
- Edit/Write of .env files (except .env.example)

Fails closed: unparseable input is blocked.
"""

from __future__ import annotations

import json
import os
import re
import sys

PROTECTED_DIRS = [
    r"C:\ProgramData\NT8AgentProtected",
    "/etc/nt8-agent-protected",
    "/tmp/nt8_protected_dev",
]

SHELL_TOOLS = {"Bash", "PowerShell"}
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}

DESTRUCTIVE = [
    (r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r)\b", "rm -rf"),
    (r"\brm\s+-r\b.*\s-f\b|\brm\s+-f\b.*\s-r\b", "rm -r -f"),
    (r"\bgit\s+push\b.*(--force\b|--force-with-lease\b|\s-f\b)", "git push --force"),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard"),
    (r"\bgit\s+clean\s+-[a-zA-Z]*f", "git clean -f"),
    (r"\b(del|erase)\b.*\s/s\b", "del /s"),
    (r"\b(rd|rmdir)\b.*\s/s\b", "rmdir /s"),
    (r"(^|[;&|]\s*)format(\.com)?\s+[a-zA-Z]:", "format <drive>"),
    (r"\bdrop\s+(table|database)\b", "DROP TABLE/DATABASE"),
    (r"\bRemove-Item\b(?=.*-Recurse)(?=.*-Force)", "Remove-Item -Recurse -Force"),
    (r"\b(icacls|cacls|takeown|Set-Acl)\b", "ACL/ownership change"),
    (r"\bmkfs(\.\w+)?\b", "mkfs"),
]


def _norm(path: str) -> str:
    p = path.strip().strip("\"'").replace("\\", "/").lower()
    # git-bash /c/... -> c:/... anywhere in the text (paths inside commands too)
    p = re.sub(r"(^|[\s'\"=;:|&<>(])/([a-z])/", r"\1\2:/", p)
    return p.rstrip("/")


def protected_dirs() -> list[str]:
    dirs = list(PROTECTED_DIRS)
    extra = os.environ.get("NT8_PROTECTED_DIR")
    if extra:
        dirs.append(extra)
    return [_norm(d) for d in dirs]


def targets_protected(text: str) -> bool:
    t = _norm(text)
    return any(d in t for d in protected_dirs())


def is_env_file(path: str) -> bool:
    name = _norm(path).rsplit("/", 1)[-1]
    return (name == ".env" or name.startswith(".env.")) and name != ".env.example"


def check(payload: dict) -> str | None:
    tool = payload.get("tool_name", "")
    tin = payload.get("tool_input") or {}

    if tool in SHELL_TOOLS:
        cmd = str(tin.get("command", ""))
        for pattern, label in DESTRUCTIVE:
            if re.search(pattern, cmd, re.IGNORECASE):
                return f"blocked destructive command ({label}). Ask the user to run it manually."
        if targets_protected(cmd):
            return "blocked: shell command references the protected guardrails directory."
        return None

    if tool in WRITE_TOOLS:
        path = str(tin.get("file_path") or tin.get("notebook_path") or "")
        if targets_protected(path):
            return "blocked: protected guardrails directory is read-only to agents (ADR 0005)."
        if is_env_file(path):
            return "blocked: .env files hold secrets and are not agent-editable."
    return None


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        print("pre_tool_guard: unparseable hook input; failing closed.", file=sys.stderr)
        return 2
    reason = check(payload)
    if reason:
        print(f"pre_tool_guard: {reason}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
