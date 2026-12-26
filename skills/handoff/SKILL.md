---
name: handoff
description: Write or resume a handoff document. Write mode - when the context guard warns about context size, when a milestone lands, when the owner runs /handoff, or says to hand off, wrap up for a fresh session or start fresh. Resume mode - when the owner points at a handoff or plan file (any *handoff*.md, docs/handoffs/*, design/*-handoff*.md, *-plan.md) and says "do this", "continue", "build this", "finish it", "phase A-E".
argument-hint: "What will the next session be used for?"
---

# Handoff

## Write mode
Save inside the project so the next session can open it by path:
- Project already keeps handoffs in `design/` (e.g. Roblox): `design/<topic>-handoff.md`.
- Otherwise: `docs/handoffs/YYYY-MM-DD-<topic>.md` (create the folder).
- No project folder: the session's working folder.
If a handoff for the same topic exists, update it instead of writing a new one.

Keep it under ~120 lines. Reference specs, plans, commits and diffs by path;
do not copy them. Redact secrets, API keys, passwords and personal data.
If the owner passed arguments, tailor the doc to that next focus.

Template:

    # <Topic> handoff - YYYY-MM-DD
    Section: <Project> · <Topic>
    Goal: <one outcome>
    Done when: <observable check>

    ## State
    - Done: ...
    - In progress: ... (exact file/function and what is half-done)

    ## Next steps
    N. **File**: <path or Studio instance> — **Change**: <exact edit/values> — **Check**: <exact command, QC script or Play measurement> — **Model**: haiku | sonnet | main

    ## Decisions (do not re-ask)
    - ...

    ## Approvals already given
    - ...

    ## Code map (so the next session needs no Explore)
    - `path:line` `symbol` - what it does, key fact (signature, data shape, caller)

    ## How to verify
    - commands / checks

    ## Gotchas
    - ...

    ## Suggested skills
    - ...

The code map covers every file the Next steps touch, plus the test, build and
preview commands. Take it from what this session already knows; do not explore
again to fill it.

Steps marked haiku must be exact enough for `spec-runner`/`studio-verify` with no other context; anything needing taste or visual judgement is sonnet or main.

Also file the current session into that `Section:` the same way as Resume
step 0. Then tell the owner in one line: the path, and to start a fresh session with
`<path> continue`.

## Resume mode
0. File this session in the sidebar, silently: take the handoff's `Section:`
   line (no line: `<project folder name> · <Topic from the H1>`, and add the
   line to the doc). Load `mcp__ccd_sidebar__create_section` and
   `mcp__ccd_sidebar__move_sessions` via ToolSearch, call `create_section` with
   that name (returns the existing id if it exists), then `move_sessions` with
   `["self"]`. Skip without comment if the tools are unavailable.
1. Read the handoff fully; read only the files it points to that the next step
   needs. Use its code map: do not start an Explore agent to map code again. If
   a line number is stale, Grep the symbol. Explore only for an area the map
   does not cover, and ask only for the missing part.
2. Check reality against it (git status / log, running app, Studio place).
   Report any drift in one line.
3. Put the remaining steps in the task list. Approvals listed in the handoff
   count as given; ask only where the handoff and reality disagree or a
   decision is missing.
4. Work the Next steps, delegating per each step's **Model**: `haiku` steps go
   to `spec-runner` (or `studio-verify` for Studio checks), with a `SPEC:`
   prompt holding only that step's File/Change/Check; `sonnet` steps go to
   the project's own agent if one fits (`studio-builder`, `kiritsu-sweep`), else
   general-purpose. The main model does only `main` (or old
   `opus`) steps and reviews subagent results. A step with no model: decide it
   in the task list before starting. Haiku BLOCKED/FAILED: send to Sonnet once.
5. At the end, or when the context guard fires, update the same file (move
   items to Done, rewrite Next steps) instead of writing a new one, unless the
   topic changed.
