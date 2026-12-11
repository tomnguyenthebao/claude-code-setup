---
name: claude-weekly-metrics
description: Run claude_metrics.py for the last 7 days and summarise week-over-week changes.
---

Run this command and report the result: `python -I ~/.claude/tools/claude_metrics.py --days 7`. It prints a per-folder table of Claude Code usage for the last 7 days (sessions, median startup and peak context in k tokens, sessions over 150k, Opus share, subagent calls by model, prompts, correction rate, compactions) and saves it in ~/.claude/metrics/; when an earlier file exists it prints that file's path. Read that previous file if one exists.

Reply in at most 8 short lines, terse:
1. TOTAL median peak context, Opus share %, correction rate %, sessions over 150k, each with the change vs the previous week (or "baseline" if there is no previous file).
2. The worst folder and the number that makes it worst.
3. One concrete fix for next week.

Do not edit, move or delete any files and do not change any settings.
