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

    ## Files and places
    - ...

    ## How to verify
    - commands / checks

    ## Gotchas
    - ...

    ## Suggested skills
    - ...

Steps marked haiku must be exact enough for `spec-runner`/`studio-verify` with no other context; anything needing taste or visual judgement is sonnet or main.

Then tell the owner in one line: the path, and to start a fresh session with
`<path> continue`.

## Resume mode
1. Read the handoff fully; read only the files it points to that the next step
   needs.
2. Check reality against it (git status / log, running app, Studio place).
   Report any drift in one line.
3. Put the remaining steps in the task list. Approvals listed in the handoff
   count as given; ask only where the handoff and reality disagree or a
   decision is missing.
4. Work the Next steps, delegating per each step's **Model**: `haiku` steps go
   to `spec-runner` (or `studio-verify` for Studio checks), with a `SPEC:`
   prompt holding only that step's File/Change/Check; `sonnet` steps go to
   general-purpose / cavecrew-builder. The main model does only `main` (or old
   `opus`) steps and reviews subagent results. A step with no model: decide it
   in the task list before starting. Haiku BLOCKED/FAILED: send to Sonnet once.
5. At the end, or when the context guard fires, update the same file (move
   items to Done, rewrite Next steps) instead of writing a new one, unless the
   topic changed.
