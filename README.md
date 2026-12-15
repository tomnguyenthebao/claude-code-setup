# claude-code-setup

My daily [Claude Code](https://claude.com/claude-code) setup: the global rules,
hooks, skills and subagent I use to ship a desktop app, Roblox tooling and
trading research. The goal is simple: **the expensive model thinks, cheap
models do the legwork, and no session runs until its context is bloated.**

## Results

Measured with [`tools/claude_metrics.py`](tools/claude_metrics.py) over my own
session transcripts, 7-day windows, before and after the setup settled:

| Metric (7 days) | 2026-11-22 | 2026-12-11 | Change |
|---|---|---|---|
| Median peak context per session | 274k | 202k | **-26%** |
| Largest session | 702k | 270k | -62% |
| Sessions over 150k context | 46 of 54 (85%) | 24 of 33 (73%) | -12 pts |
| Correction rate (prompts like "no, still broken") | 12% | 6% | **halved** |
| Compactions | 8 | 0 | gone |
| Subagent calls (sonnet / haiku / opus) | 33 / 11 / 2 | 217 / 43 / 4 | 5.7x delegation |

Less context per request means lower cost and fewer "the model forgot what we
decided" moments. The correction rate is the number I care most about.

## How it works

```
 prompt ─► context_guard ──(>140k: wrap up, >180k: handoff only)
    │
    ▼
 main model (Opus): interpret · grill · plan · design · decide
    │
    ├─► haiku   (Explore, spec-runner): search, read logs, run tests, exact plan steps
    ├─► sonnet  (general-purpose):      multi-file edits, reviews, git chores
    └─► opus    only with #opus-ok      (subagent_budget blocks it otherwise)
                     │
                     └─ subagent_budget: max 40 calls / 150k context per subagent
```

1. **Precedence and routing rules** ([`CLAUDE.md.template`](CLAUDE.md.template)).
   A routing table says which work goes to which model. Plans written for
   delegation use a strict **File / Change / Check** format, so Haiku can run
   them with no other context.
2. **Hooks enforce what rules only suggest.**
   - [`context_guard.py`](hooks/context_guard.py) (UserPromptSubmit) reads the live
     context size from the transcript. At 140k it tells Claude to finish the step and
     write a handoff; at 180k it allows only the handoff. `#nocap` overrides.
   - [`subagent_budget.py`](hooks/subagent_budget.py) (PreToolUse) blocks Opus
     subagents unless the prompt says `#opus-ok`, and stops any subagent past 40
     tool calls, 150k context or 2 screen captures, forcing a "done / left / next
     steps" report instead of a runaway loop.
   - [delegation-guard](https://github.com/tomnguyenthebao/delegation-guard) (separate
     plugin) counts reads/edits on the main thread and denies them past a budget
     on big tasks until Claude delegates.
3. **Skills for the loops that waste the most turns.**
   - [`bugfix`](skills/bugfix/SKILL.md): evidence before edits. Intake, reproduce,
     ranked hypotheses, one cause per change, prove it. Checks "is the fix even
     running?" first, the most common reason a fix "didn't work".
   - [`redesign`](skills/redesign/SKILL.md): turns taste words ("make it sleek")
     into references and concrete deltas before building; reviews once.
   - [`handoff`](skills/handoff/SKILL.md): writes a resumable handoff when the
     guard fires; resume mode turns it into delegated steps.
   - [`grilling`](skills/grilling/SKILL.md): interviews me as a design tree,
     one frontier of multiple-choice questions per round, before non-trivial work.
4. **[`spec-runner`](agents/spec-runner.md)**: a Haiku agent that executes exact
   steps and returns `BLOCKED` instead of guessing.
5. **Measurement.** [`claude_metrics.py`](tools/claude_metrics.py) and a weekly
   [scheduled task](scheduled-tasks/claude-weekly-metrics/SKILL.md) report
   context, Opus share, delegation and correction rate per project folder, with
   week-over-week change and one fix for next week.

## Install

Needs Python 3 on `PATH`. Back up `~/.claude` first.

```bash
git clone https://github.com/tomnguyenthebao/claude-code-setup
cd claude-code-setup
cp -r hooks skills agents tools ~/.claude/
cp CLAUDE.md.template ~/.claude/CLAUDE.md        # then edit it
```

Merge the `hooks` and `env` blocks from [`settings.example.json`](settings.example.json)
into `~/.claude/settings.json`. On Windows, use full paths to `python.exe` and
the hook files if `~` does not expand in your shell.

Optional:
- `/plugin marketplace add tomnguyenthebao/delegation-guard` for enforced delegation.
- Copy `scheduled-tasks/claude-weekly-metrics` into `~/.claude/scheduled-tasks/`
  for the weekly report.
- Run `python tools/claude_metrics.py --days 7` once now to get your baseline.

All thresholds are environment variables: `CONTEXT_GUARD_SOFT`,
`CONTEXT_GUARD_HARD`, `SUBAGENT_MAX_CALLS`, `SUBAGENT_MAX_CTX`,
`SUBAGENT_MAX_CAPTURES`. Every hook fails open: an error never blocks a prompt.

## Related

- [claude-optimize](https://github.com/tomnguyenthebao/claude-optimize): a skill that
  audits a Claude Code setup for token use and proposes fixes.
- [delegation-guard](https://github.com/tomnguyenthebao/delegation-guard): the
  delegation enforcement plugin.
- [roblox-combat-kit](https://github.com/tomnguyenthebao/roblox-combat-kit): the same
  approach applied to a Blender-to-Roblox animation pipeline.

## Credits

`grilling` is adapted from Matt Pocock's "grill me" skill. The setup also runs
[graphify](https://graphify.com) for code-graph lookups and the
[caveman](https://github.com/JuliusBrussee/caveman) output style; both are other
people's work and are not included here.

## License

MIT
