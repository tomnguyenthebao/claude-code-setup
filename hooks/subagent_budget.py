"""PreToolUse hook: hard budget for subagents.

Main thread: blocks Agent/Task calls that would run on Opus (model "opus" or
subagent_type "fork", which inherits the main model) unless the prompt has
#opus-ok (use it for look judgement only).

Inside a subagent (hook input has agent_id): counts that agent's tool calls and
captures and reads its context size from its transcript. Past a limit, every
further tool call is denied so the agent must stop and report.

Limits (env): SUBAGENT_MAX_CALLS=40, SUBAGENT_MAX_CTX=150000,
SUBAGENT_MAX_CAPTURES=2. Prints nothing when a call is allowed. Fails open.
"""
import json, os, sys

MAX_CALLS = int(os.environ.get("SUBAGENT_MAX_CALLS", "40"))
MAX_CTX = int(os.environ.get("SUBAGENT_MAX_CTX", "150000"))
MAX_CAPS = int(os.environ.get("SUBAGENT_MAX_CAPTURES", "2"))
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state")
CAPTURE_TOOLS = ("video_capture", "screen_capture")


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason}}))
    sys.exit(0)


def agent_transcript(data, agent_id):
    tp = data.get("transcript_path") or ""
    if agent_id in os.path.basename(tp):
        return tp
    sid = data.get("session_id") or os.path.splitext(os.path.basename(tp))[0]
    return os.path.join(os.path.dirname(tp), sid, "subagents", f"agent-{agent_id}.jsonl")


def last_context(path):
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 400_000))
            lines = f.read().decode("utf-8", "ignore").splitlines()
    except OSError:
        return 0
    for line in reversed(lines):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        u = (d.get("message") or {}).get("usage") if d.get("type") == "assistant" else None
        if u:
            return sum(u.get(k, 0) or 0 for k in
                       ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    return 0


def main():
    data = json.load(sys.stdin)
    tool = data.get("tool_name") or ""
    tin = data.get("tool_input") or {}
    agent_id = data.get("agent_id")

    if not agent_id:
        if tool in ("Agent", "Task"):
            model = str(tin.get("model") or "").lower()
            fork = tin.get("subagent_type") == "fork"
            if ("opus" in model or fork) and "#opus-ok" not in str(tin.get("prompt") or ""):
                deny("subagent_budget: Opus subagents (model opus or a fork) are blocked. "
                     "Builds go to Sonnet. For look judgement only, add #opus-ok to the prompt.")
        return

    if "Handback" in tool:
        return
    os.makedirs(STATE, exist_ok=True)
    sp = os.path.join(STATE, f"subagent_{agent_id}.json")
    try:
        st = json.load(open(sp))
    except (OSError, ValueError):
        st = {"calls": 0, "caps": 0, "stopped": ""}

    reason = st.get("stopped") or ""
    if not reason:
        if st["calls"] >= MAX_CALLS:
            reason = f"{MAX_CALLS} tool calls used"
        else:
            ctx = last_context(agent_transcript(data, agent_id))
            if ctx >= MAX_CTX:
                reason = f"context {ctx // 1000}k >= {MAX_CTX // 1000}k"
            elif tool.split("__")[-1] in CAPTURE_TOOLS and st["caps"] >= MAX_CAPS:
                reason = f"{MAX_CAPS} captures used (verify by numbers; final look is judged by main)"
                st["calls"] += 1  # capture limit blocks only this call
                json.dump(st, open(sp, "w"))
                deny(f"subagent_budget: {reason}. Do not capture again; use numeric checks.")
    if reason:
        st["stopped"] = reason
        json.dump(st, open(sp, "w"))
        deny(f"subagent_budget: {reason}. Stop now, make no more tool calls. "
             "Reply with: what is done, what is left, exact next steps for a fresh agent.")

    st["calls"] += 1
    if tool.split("__")[-1] in CAPTURE_TOOLS:
        st["caps"] += 1
    json.dump(st, open(sp, "w"))


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        pass
