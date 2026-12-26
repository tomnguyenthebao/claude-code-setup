"""UserPromptSubmit + PreToolUse hook: enforce the session context cap.

Reads the last main-thread assistant usage from the session transcript and
injects an instruction once the context passes SOFT (default 180k tokens) or
HARD (default 200k). During a long turn, guard.py calls during_turn() on every
main-thread tool call; it warns once per level, then again every REPEAT tokens. Add #nocap to a prompt to skip the check for that prompt.
Thresholds can be changed with the CONTEXT_GUARD_SOFT / CONTEXT_GUARD_HARD
environment variables. Never blocks a prompt on its own errors.
"""
import json
import os
import sys

SOFT = int(os.environ.get("CONTEXT_GUARD_SOFT", "180000"))
HARD = int(os.environ.get("CONTEXT_GUARD_HARD", "200000"))
TAIL_BYTES = 4_000_000  # only the end of the transcript is needed
TURN_TAIL_BYTES = 400_000  # smaller tail for the check on every tool call
REPEAT = 20_000  # during a turn, warn again after this much growth


def state_file(data):
    import re
    d = (os.environ.get("CLAUDE_HOOKS_STATE_DIR")
         or os.path.join(os.path.expanduser("~"), ".claude", "hooks", "state"))
    os.makedirs(d, exist_ok=True)
    sid = re.sub(r"[^A-Za-z0-9_-]", "_", data.get("session_id") or "default")
    # the delegation_ prefix lets delegation_guard.cleanup() remove old files
    return os.path.join(d, f"delegation_ctx_{sid}.json")


def load_state(data):
    try:
        with open(state_file(data), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_state(data, st):
    try:
        with open(state_file(data), "w", encoding="utf-8") as f:
            json.dump(st, f)
    except OSError:
        pass


def during_turn(data):
    """Warning text for a main-thread tool call, or None. Never denies."""
    path = data.get("transcript_path") or ""
    st = load_state(data)
    if st.get("nocap") or not os.path.isfile(path):
        return None
    ctx = last_context(path, TURN_TAIL_BYTES)
    last = st.get("warned", 0)
    if not ctx or ctx < SOFT:
        return None
    if ctx < last:
        last = 0  # compacted since the last warning
    if ctx < last + REPEAT and not last < HARD <= ctx:
        return None
    st["warned"] = ctx
    save_state(data, st)
    k = ctx // 1000
    if ctx >= HARD:
        return (f"CONTEXT GUARD: this turn has grown to ~{k}k tokens (hard cap "
                f"{HARD // 1000}k). Start no new work. Leave files in a working state, "
                "write or update the handoff (handoff skill, write mode), then end the "
                "turn and tell the user to start a fresh session with "
                "'<handoff path> continue'.")
    return (f"CONTEXT GUARD: this turn has grown to ~{k}k tokens (soft cap "
            f"{SOFT // 1000}k). Finish the current step only, then write the handoff "
            "(handoff skill, write mode) and tell the user in one line to start a "
            "fresh session with '<handoff path> continue'.")


def last_context(path, tail=TAIL_BYTES):
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        f.seek(max(0, size - tail))
        lines = f.read().decode("utf-8", "ignore").splitlines()
    for line in reversed(lines):
        if "compact_boundary" in line:
            try:
                d = json.loads(line)
            except ValueError:
                d = {}
            if (d.get("type") == "system" and d.get("subtype") == "compact_boundary"
                    and not d.get("isSidechain")):
                return 0  # compacted since the last reply: old usage is stale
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
    prompt = data.get("prompt") or ""
    nocap = "#nocap" in prompt
    if not nocap:
        from delegation_guard import AUTO_PROMPTS
        if prompt.lstrip().startswith(AUTO_PROMPTS):  # app event, not the owner
            nocap = bool(load_state(data).get("nocap"))
    save_state(data, {"nocap": nocap, "warned": 0})
    if nocap:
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
    save_state(data, {"nocap": False, "warned": ctx})
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "UserPromptSubmit",
        "additionalContext": msg,
    }}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # the guard must never break a prompt
