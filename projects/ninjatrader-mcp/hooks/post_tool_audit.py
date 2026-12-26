"""PostToolUse audit. Appends one compact JSON line per tool call.

Never blocks: always exits 0, even if logging fails.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path


def _status(resp: object) -> str:
    if isinstance(resp, dict) and (resp.get("is_error") or resp.get("isError") or resp.get("error")):
        return "error"
    return "ok"


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or ".")
        log = root / "logs" / "claude_audit.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "timestamp": datetime.now(UTC).isoformat(timespec="milliseconds"),
            "session_id": payload.get("session_id"),
            "tool_name": payload.get("tool_name"),
            "status": _status(payload.get("tool_response")),
        }
        with log.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, separators=(",", ":")) + "\n")
    except Exception as exc:  # noqa: BLE001 - audit must never break the session
        print(f"post_tool_audit: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
