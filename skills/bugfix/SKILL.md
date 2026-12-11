---
name: bugfix
description: Use when the owner reports something broken or not working in any project - "it doesn't work", "it still shows the same", "X is broken", "not working", "nothing happens", "doesn't load", "error when ...", a pasted error, log or stack trace, or a fix that did not take. Gets evidence before editing, fixes one cause at a time, and proves the fix.
---

# Bugfix

Goal: fix the real cause in as few rounds as possible. Most wasted rounds come
from editing before knowing what the owner did and saw.

## 1. Intake (before any edit)
Four facts: **did** (steps), **saw** (exact error, output or screen),
**expected**, **where** (page, file, place, build, branch).
- Get what you can yourself first: run it, read console and server logs, the
  network tab, emulator output, `git status` / `git log -5`, the last change
  that touched the area.
- Still missing a fact no command can give you? Ask once with AskUserQuestion,
  max 3 questions, likely answers as options.
- "It still doesn't work" after a fix: first prove the fix is actually running
  (rebuilt? redeployed? server or emulator restarted? cache cleared? right
  branch pulled? right place/window open?). This is the most common cause.

## 2. Reproduce
Reproduce the failure, or find the log line that proves it. No repro and no
evidence: say so and gather more. Never guess-edit.

## 3. Hypotheses
Up to 3 causes, ranked by evidence. Test the top one with the cheapest check
(a log line, a print, a query, a breakpoint) before editing.

## 4. Fix
- Smallest change at the layer that owns the bug; keep unrelated behaviour.
- One cause per change. If a fix fails, the hypothesis was wrong: go back to
  step 3 with the new evidence. Never retry the same fix.

## 5. Verify
- Re-run the repro; it must pass. Run the project's tests for the touched area.
- Check one neighbouring behaviour the change could break.
- Visual bug: one screenshot at the end, not during.

## 6. Learn
If the cause was a project fact Claude got wrong or did not know (platform,
data source, deploy step, path), add it to the project's CLAUDE.md now.

## Report
- **Cause:** one line, with the evidence.
- **Changed:** files and what.
- **Verified:** what ran and the result.
- **Not verified:** what still needs the owner (real device, live payment, ...).
