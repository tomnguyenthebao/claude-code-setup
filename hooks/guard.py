"""Single PreToolUse entry point (matcher .*).

Calls with agent_id go to subagent_budget, all others to delegation_guard
(which itself ignores calls that carry only agent_type), then to the context_guard
check, whose warning is merged into the output. Fails open: any
error, including a failed import, exits 0 with no output.
"""
import sys


def main():
    import json
    import re

    data = json.load(sys.stdin)
    if data.get("agent_id"):
        import subagent_budget
        subagent_budget.main(data)
        return
    text = ""
    # the tools delegation_guard was registered for before this entry point
    if re.search(r"Read|Grep|Glob|Bash|PowerShell|Edit|Write|NotebookEdit|Agent|Task|"
                   r"EnterPlanMode|ExitPlanMode|mcp__Roblox_Studio__.*", data.get("tool_name") or ""):
        import contextlib
        import io
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                import delegation_guard
                delegation_guard.main(data)
        except SystemExit:
            pass
        except Exception:
            buf = io.StringIO()
        text = buf.getvalue()
    try:
        res = json.loads(text) if text else {}
        hso = res.setdefault("hookSpecificOutput", {"hookEventName": "PreToolUse"})
        if hso.get("permissionDecision") != "deny" and not data.get("agent_type"):
            import context_guard
            msg = context_guard.during_turn(data)
            if msg:
                old = hso.get("additionalContext")
                hso["additionalContext"] = f"{old}\n\n{msg}" if old else msg
                text = json.dumps(res)
    except Exception:
        pass  # keep delegation_guard's own answer
    sys.stdout.write(text)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)
