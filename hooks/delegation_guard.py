"""Delegation guard (global Claude Code hook).

Main model stays Opus (interpretation, grilling, planning, design). This hook
pushes grunt work to cheap subagents.

UserPromptSubmit : inject the routing table as the owner's standing request.
                   Detect BIG mode: handoff/plan file mentioned, prompt longer
                   than BIG_CHARS, or #delegate in the prompt.
PreToolUse Agent : if no model given, pick it from the subagent type
                   (haiku for read-only types, sonnet for the rest).
                   An explicit model is never overridden. Resets budgets.
                   Denies general-purpose for work a project agent owns
                   (wrong_agent), unless the prompt has "ROUTE-OK: <reason>".
PreToolUse EnterPlanMode : denied while working subagents run, because plan
                   mode turns them read-only and cuts them short.
PreToolUse other : normal mode - one reminder after NUDGE_AT reads. Never blocks.
                   BIG mode - ENFORCED: after EXPLORE_BUDGET reads/commands or
                   EDIT_BUDGET edits on the main thread without an Agent
                   spawn, every further call is denied until it delegates.
                   Planning/grilling tools (AskUserQuestion, plan, Skill) are
                   never counted.

Opt out per prompt with #inline or #nodelegate.
Any error -> exit 0 silently, so tools never break.
Old version: delegation_guard.py.bak
"""
import json
import os
import re
import sys
import time

CLEAN_DAYS = 7       # age at which per-session state files are deleted
NUDGE_AT = 4         # normal mode: one reminder after this many reads
BIG_CHARS = 1200     # prompt length that switches on BIG mode
EXPLORE_BUDGET = 12  # BIG mode: reads/commands allowed between spawns
EDIT_BUDGET = 4      # BIG mode: edits allowed between spawns

AGENT_STALE_S = 660  # silent longer than the 10 min command limit = dead agent
STUDIO_BUDGET = 12   # BIG mode: Studio run/edit calls allowed between spawns
STUDIO_NUDGE_AT = 8  # normal mode: one reminder after this many Studio run calls

EXPLORE_TOOLS = {"Read", "Grep", "Glob", "Bash", "PowerShell",
                 # Studio MCP lookups count like Read/Grep
                 "mcp__Roblox_Studio__script_read", "mcp__Roblox_Studio__script_grep",
                 "mcp__Roblox_Studio__script_search", "mcp__Roblox_Studio__search_game_tree",
                 "mcp__Roblox_Studio__inspect_instance", "mcp__Roblox_Studio__get_console_output",
                 "mcp__studio-context__query", "mcp__studio-context__read"}
EDIT_TOOLS = {"Edit", "Write", "NotebookEdit"}
# Studio run/edit calls: Play tests need long runs, so they get their own bigger budget
STUDIO_TOOLS = {"mcp__Roblox_Studio__execute_luau", "mcp__Roblox_Studio__multi_edit",
                "mcp__Roblox_Studio__start_stop_play", "mcp__Roblox_Studio__screen_capture",
                "mcp__studio-context__edit_batch"}

HANDOFF_RE = re.compile(
    r"(handoff|hand-off|-plan\.md|docs[/\\]handoffs|#delegate)", re.I)

# Subagent type -> default model when the call gives none.
HAIKU_TYPES = {
    "Explore",
    "web-fetch",
    "claude-code-guide",
}
ALWAYS_HAIKU = {"spec-runner", "studio-verify"}
KEEP_TYPES = {"fork", "Plan"}  # fork must inherit; Plan is design work
# Every other type defaults to sonnet.

POLICY = "Delegation policy: route work per the 'Delegation routing' table in ~/.claude/CLAUDE.md (haiku/sonnet subagents; main thread for judgement). Opt out: #inline."

BIG_POLICY = f"""

BIG TASK MODE IS ON FOR THIS TURN (handoff, plan or long prompt). You are the orchestrator.
1. Interpret the request yourself. Grill/ask the owner if anything is unclear. Plan.
2. Write the task list with a model per step (haiku / sonnet / main).
3. Every haiku or sonnet step goes to an Agent call with that model. You do only
   the main steps (design, judgement, hard debugging) and review subagent results.
ENFORCED: more than {EXPLORE_BUDGET} reads/commands or {EDIT_BUDGET} edits on the main
thread without an Agent spawn are denied until you delegate. AskUserQuestion,
planning and skills are never counted."""


# Plan enforcement: major work must go through plan mode (opusplan -> Opus).
MAJOR_RE = re.compile(
    r"(redesign|rebuild|overhaul|new feature|new site|new website|architecture|"
    r"migrat|refactor|from scratch|\bbuild (a|an|the|me)\b)", re.I)
AUTO_PROMPTS = ("<task-notification", "<side-sessions-event", "<ci-monitor-event",
                "Another Claude session sent a message")
READ_ONLY_TYPES = HAIKU_TYPES | {"Plan", "claude"} - {"claude"}
PLAN_DENY = ("delegation_guard: this is a MAJOR task. Call EnterPlanMode first "
             "(load it with ToolSearch if deferred), get the plan approved, then "
             "edit. Only the owner can skip this, with #noplan.")


def plan_exempt(file_path):
    p = (file_path or "").replace("\\", "/").lower()
    return (any(s in p for s in ("/.claude/plans/", "/memory/", "/scratchpad/"))
            or (p.endswith(".md") and ("handoff" in p.rsplit("/", 1)[-1]
                                       or "docs/handoffs/" in p)))


# Work that belongs to a project agent. Tuned on 344 past RobloxPlugins runs.
GENERIC_TYPES = {"general-purpose", "claude"}
STUDIO_RE = re.compile(
    r"roblox[ _]studio|testlab|execute_luau|studio[- _]mcp|studio_id|start_stop_play|"
    r"serverstorage|serverscriptservice|replicatedstorage|starterplayer|in studio\b", re.I)
BLENDER_RE = re.compile(r"\bblender\b|\bbpy\b|\.blend\b", re.I)
SWEEP_RE = re.compile(r"\bsweeps?\b", re.I)
FIX_RE = re.compile(r"\s*(fix|apply|repair)", re.I)
ROUTE_OK_RE = re.compile(r"ROUTE-OK:[ \t]*\S")


def has_agent(name, data):
    """True if the project (or a parent folder) defines this agent."""
    for d in (os.environ.get("CLAUDE_PROJECT_DIR"), data.get("cwd")):
        while d:
            if os.path.isfile(os.path.join(d, ".claude", "agents", name + ".md")):
                return True
            parent = os.path.dirname(d)
            if parent == d:
                break
            d = parent
    return False


def wrong_agent(atype, tin, data):
    """Deny reason when a generic agent gets a project agent's work, else None."""
    desc, prompt = tin.get("description") or "", tin.get("prompt") or ""
    if atype not in GENERIC_TYPES or ROUTE_OK_RE.search(prompt):
        return None
    text = desc + "\n" + prompt
    if (len(STUDIO_RE.findall(text)) > len(BLENDER_RE.findall(text))
            and has_agent("studio-builder", data)):
        use = ("Roblox Studio work. Use subagent_type studio-builder for builds, "
               "wiring and fixes, or studio-verify for captures and Play checks")
    elif (SWEEP_RE.search(desc) and not FIX_RE.match(desc)
            and has_agent("kiritsu-sweep", data)):
        use = "a Kiritsu bug sweep. Use subagent_type kiritsu-sweep"
    else:
        return None
    return (f"delegation_guard: this looks like {use}, not {atype}. If it really is "
            "other work (Blender, files, research), resend it with a line "
            "'ROUTE-OK: <reason>' in the prompt.")


def running_agents(data):
    """Descriptions of this session's background agents that plan mode would cut."""
    tp = data.get("transcript_path") or ""
    launched, done = [], set()
    with open(tp, encoding="utf-8", errors="ignore") as f:
        for line in f:
            if '"async_launched"' in line:
                try:
                    r = json.loads(line).get("toolUseResult")
                except ValueError:
                    continue
                if isinstance(r, dict) and r.get("status") == "async_launched":
                    launched.append(r.get("agentId") or "")
            if "<task-id>" in line:
                done.update(re.findall(r"<task-id>([^<]+)</task-id>", line))
    names = []
    for aid in launched:
        base = os.path.join(os.path.splitext(tp)[0], "subagents", f"agent-{aid}")
        try:
            if aid in done or time.time() - os.path.getmtime(base + ".jsonl") > AGENT_STALE_S:
                continue
            with open(base + ".meta.json", encoding="utf-8") as f:
                meta = json.load(f)
        except (OSError, ValueError):
            continue
        if meta.get("agentType") not in READ_ONLY_TYPES:
            names.append(meta.get("description") or meta.get("agentType") or aid)
    return names


def state_dir():
    return (os.environ.get("CLAUDE_HOOKS_STATE_DIR")
            or os.path.join(os.path.expanduser("~"), ".claude", "hooks", "state"))


def cleanup():
    """Delete old per-session state files, at most once a day."""
    try:
        d = state_dir()
        stamp = os.path.join(d, "last_cleanup")
        now = time.time()
        if os.path.exists(stamp) and now - os.path.getmtime(stamp) < 86400:
            return
        with open(stamp, "w"):
            pass
        for e in os.scandir(d):
            if (e.name.startswith(("delegation_", "subagent_"))
                    and e.name.endswith(".json")):
                try:
                    if now - e.stat().st_mtime > CLEAN_DAYS * 86400:
                        os.remove(e.path)
                except OSError:
                    pass
    except Exception:
        pass


def state_path(session_id):
    d = state_dir()
    os.makedirs(d, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", session_id or "default")
    return os.path.join(d, f"delegation_{safe}.json")


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save(path, st):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(st, f)
    except Exception:
        pass


def out(obj):
    sys.stdout.write(json.dumps(obj))
    sys.exit(0)


def deny(reason):
    out({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                "permissionDecision": "deny",
                                "permissionDecisionReason": reason}})


def main(data):
    event = data.get("hook_event_name", "")
    path = state_path(data.get("session_id"))

    if event == "UserPromptSubmit":
        # the app puts reminders in front of a prompt; they are not the owner's words
        raw = re.sub(r"<system-reminder[^>]*>.*?</system-reminder[^>]*>", "",
                     data.get("prompt") or "", flags=re.S).strip()
        auto = raw.startswith(AUTO_PROMPTS)
        prompt = raw.lower()
        optout = "#inline" in prompt or "#nodelegate" in prompt
        big = (not optout) and (not auto) and (len(raw) > BIG_CHARS or bool(HANDOFF_RE.search(raw)))
        need = bool(load(path).get("need_plan"))
        if not auto:
            if HANDOFF_RE.search(raw):
                need = False  # the plan was approved when the handoff was written
            else:
                need = need or bool(MAJOR_RE.search(raw))
        if optout or "#noplan" in prompt or data.get("permission_mode") == "plan":
            need = False
        save(path, {"explore": 0, "edits": 0, "studio": 0, "optout": optout,
                    "big": big, "need_plan": need})
        cleanup()
        if optout:
            sys.exit(0)
        extra = BIG_POLICY if big else ""
        if need:
            extra += "\n\nMAJOR TASK: call EnterPlanMode before any edit."
        out({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                    "additionalContext": POLICY + extra}})

    if event != "PreToolUse":
        sys.exit(0)
    if data.get("agent_id") or data.get("agent_type"):
        sys.exit(0)  # inside a subagent: leave it alone

    tool = data.get("tool_name", "")
    tin = data.get("tool_input") or {}
    st = load(path)

    if tool == "EnterPlanMode":
        names = running_agents(data)
        if names:
            deny("delegation_guard: plan mode would make these running subagents "
                 f"read-only and cut them short: {', '.join(names)}. Wait for them "
                 "to report (end your turn if nothing else is left), then plan. "
                 "Do not stop them just to plan.")
        sys.exit(0)

    if tool == "ExitPlanMode":
        st["need_plan"] = False
        save(path, st)
        sys.exit(0)
    if st.get("need_plan") and data.get("permission_mode") != "plan":
        if tool in EDIT_TOOLS and not plan_exempt(
                tin.get("file_path") or tin.get("notebook_path")):
            deny(PLAN_DENY)
        if (tool in ("Agent", "Task")
                and (tin.get("subagent_type") or "general-purpose") not in READ_ONLY_TYPES):
            deny(PLAN_DENY)

    if tool in ("Agent", "Task"):
        reason = None if st.get("optout") else wrong_agent(
            tin.get("subagent_type") or "general-purpose", tin, data)
        if reason:
            deny(reason)
        st["explore"] = 0
        st["edits"] = 0
        st["studio"] = 0
        save(path, st)
        atype = tin.get("subagent_type") or "general-purpose"
        if tin.get("model") or atype in KEEP_TYPES:
            sys.exit(0)
        spec = (tin.get("prompt") or "").lstrip().startswith("SPEC:")
        if atype in HAIKU_TYPES or atype in ALWAYS_HAIKU or (
                atype == "general-purpose" and spec):
            model = "haiku"
        else:
            model = "sonnet"
        out({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "allow",
            "permissionDecisionReason": f"delegation_guard: {atype} -> {model}",
            "updatedInput": dict(tin, model=model)}})

    if st.get("optout"):
        sys.exit(0)

    if st.get("big"):
        if tool in EXPLORE_TOOLS:
            st["explore"] = st.get("explore", 0) + 1
            save(path, st)
            if st["explore"] > EXPLORE_BUDGET:
                deny(f"delegation_guard BIG mode: {EXPLORE_BUDGET} reads/commands "
                     "used on the main thread since the last subagent. Delegate "
                     "the next step. If a handoff code map covers the files, "
                     "pass its path:line entries to the subagent that does the "
                     "work; do not map code again. Use Explore (haiku) only for "
                     "areas the map misses. Budget resets after the spawn.")
        elif tool in EDIT_TOOLS:
            st["edits"] = st.get("edits", 0) + 1
            save(path, st)
            if st["edits"] > EDIT_BUDGET:
                deny(f"delegation_guard BIG mode: {EDIT_BUDGET} edits on the main "
                     "thread since the last subagent. Hand the remaining "
                     "mechanical edits to Agent subagent_type "
                     "general-purpose (sonnet), studio-builder (Roblox "
                     "Studio) or spec-runner with "
                     "an exact spec. Budget resets after the spawn.")
        elif tool in STUDIO_TOOLS:
            st["studio"] = st.get("studio", 0) + 1
            save(path, st)
            if st["studio"] > STUDIO_BUDGET:
                deny(f"delegation_guard BIG mode: {STUDIO_BUDGET} Studio run/edit "
                     "calls on the main thread since the last subagent. Hand "
                     "Studio edits to studio-builder (sonnet) and Play "
                     "verification to studio-verify (haiku), with an exact spec, or lookups "
                     "to Explore (haiku). Budget resets after the spawn.")
        sys.exit(0)

    if tool in STUDIO_TOOLS:
        st["studio"] = st.get("studio", 0) + 1
        save(path, st)
        if st["studio"] == STUDIO_NUDGE_AT:
            out({"hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "additionalContext": (
                    f"delegation_guard: {STUDIO_NUDGE_AT} Studio run/edit calls "
                    "inline this turn. Studio edits left? Hand them to "
                    "studio-builder. Play checks left? studio-verify.")}})
        sys.exit(0)

    if tool not in EXPLORE_TOOLS:
        sys.exit(0)
    st["explore"] = st.get("explore", 0) + 1
    save(path, st)
    if st["explore"] == NUDGE_AT:
        out({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "additionalContext": (
                f"delegation_guard: {NUDGE_AT} search/read calls inline this "
                "turn. If more remain, hand them to an Explore subagent with "
                "model haiku now. If 1-2 calls from done, carry on.")}})
    sys.exit(0)


if __name__ == "__main__":
    try:
        main(json.load(sys.stdin))
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)
