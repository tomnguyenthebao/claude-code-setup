"""UserPromptSubmit hook: enforce the session context cap.

Reads the last main-thread assistant usage from the session transcript and
injects an instruction once the context passes SOFT (default 140k tokens) or
HARD (default 180k). Add #nocap to a prompt to skip the check for that prompt.
Thresholds can be changed with the CONTEXT_GUARD_SOFT / CONTEXT_GUARD_HARD
environment variables. Never blocks a prompt on its own errors.
"""
import json
import os
import sys

SOFT = int(os.environ.get("CONTEXT_GUARD_SOFT", "140000"))
HARD = int(os.environ.get("CONTEXT_GUARD_HARD", "180000"))
TAIL_BYTES = 4_000_000  # only the end of the transcript is needed


def last_context(path):
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        f.seek(max(0, size - TAIL_BYTES))
        lines = f.read().decode("utf-8", "ignore").splitlines()
    for line in reversed(lines):
        if '"usage"' not in line:
            continue
        try:
            d = json.loads(line)
        except ValueError:
            continue  # partial first line of the tail, or junk
        if d.get("type") != "assistant" or d.get("isSidechain"):
            continue
        u = (d.get("message") or {}).get("usage") or {}
        ctx = (u.get("input_tokens", 0)
               + u.get("cache_read_input_tokens", 0)
               + u.get("cache_creation_input_tokens", 0))
        if ctx:
            return ctx
    return 0


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    if "#nocap" in (data.get("prompt") or ""):
        return
    path = data.get("transcript_path") or ""
    if not os.path.isfile(path):
        return
    ctx = last_context(path)
    k = ctx // 1000
    if ctx >= HARD:
        msg = (f"CONTEXT GUARD: this session's context is ~{k}k tokens "
               f"(hard cap {HARD // 1000}k). Do not start new work. If the prompt is "
               "a pure question, answer it briefly. Otherwise only write or update the "
               "handoff (handoff skill, write mode), then tell the user in one line to "
               "start a fresh session with '<handoff path> continue'. The user can add "
               "#nocap to a prompt to override.")
    elif ctx >= SOFT:
        msg = (f"CONTEXT GUARD: this session's context is ~{k}k tokens "
               f"(soft cap {SOFT // 1000}k). Finish the current step only, then write "
               "the handoff (handoff skill, write mode) and tell the user in one line "
               "to start a fresh session with '<handoff path> continue'.")
    else:
        return
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "UserPromptSubmit",
        "additionalContext": msg,
    }}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # the guard must never break a prompt
