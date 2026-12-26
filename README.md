# claude-code-setup

My daily [Claude Code](https://claude.com/claude-code) setup: the global rules,
hooks, skills and subagents I use to ship a desktop app, Roblox tooling and
trading research. It runs AI like a small team. The goal is simple: **the expensive model thinks, cheap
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

These are two different weeks of real work, not a controlled test, and they were
measured before the later changes in this repo (for example the higher context limits).

Less context per request means lower cost and fewer "the model forgot what we
decided" moments. The correction rate is the number I care most about.

## How it works

AI coding agents forget, guess and burn money. Each part here targets one of those.

```
 prompt ─► context_guard ──(180k: wrap up, 200k: handoff only)
    │
    ├────► delegation_guard ──(adds the routing rules, spots big tasks)
    ▼
 main model (Opus): interpret · grill · plan · design · decide
    │
    ├─► haiku   (Explore, spec-runner): search, read logs, run tests, exact plan steps
    ├─► sonnet  (general-purpose):      multi-file edits, reviews, git chores
    └─► project agents:                 studio-builder, studio-verify, kiritsu-sweep

 every tool call ─► guard.py ─► main thread: delegation budgets, plan first, context size
                             └► subagent:    max 40 calls / 150k context / 2 captures
```

One job, start to finish: **grill → plan → delegate → check → hand off.**

### Rules

[`CLAUDE.md.template`](CLAUDE.md.template) says which work goes to which model and
when Claude must ask first. Plans written for delegation use a strict
**File / Change / Check** format, so Haiku can run them with no other context.

### Hooks: enforce what rules only suggest

| Hook | What it does |
|---|---|
| [`context_guard.py`](hooks/context_guard.py) | Reads the live context size, also during long turns. At 180k: finish the step and write a handoff. At 200k: handoff only. `#nocap` overrides. |
| [`delegation_guard.py`](hooks/delegation_guard.py) | Picks a cheap model for subagents, limits main-thread work on big tasks, and blocks edits on major work until a plan is approved. `#inline` and `#noplan` override. |
| [`subagent_budget.py`](hooks/subagent_budget.py) | Stops a subagent past 40 tool calls, 150k context or 2 captures, so it reports instead of looping. |
| [`guard.py`](hooks/guard.py) | One entry point that runs the right checks before each tool call. |

`python hooks/tests/test_guards.py` runs the hook tests.

### Workflows (skills)

| Skill | What it does |
|---|---|
| [`grilling`](skills/grilling/SKILL.md) | Interviews me in rounds of multiple-choice questions before non-trivial work. |
| [`bugfix`](skills/bugfix/SKILL.md) | Evidence before edits, one cause per change, then proof. |
| [`redesign`](skills/redesign/SKILL.md) | Shows 3 different directions, builds the pick, and saves my taste per project. |
| [`handoff`](skills/handoff/SKILL.md) | Writes a resumable handoff with a code map; resume mode turns it into delegated steps. |
| [`release`](skills/release/SKILL.md) | Preview, checks, commit, deploy, then confirm it is really live. |

### Agent and measurement

- [`spec-runner`](agents/spec-runner.md): a Haiku agent that executes exact steps and
  returns `BLOCKED` instead of guessing.
- [`claude_metrics.py`](tools/claude_metrics.py) and a weekly
  [scheduled task](scheduled-tasks/claude-weekly-metrics/SKILL.md) report context, Opus
  share, delegation and correction rate per project folder.

## Project tools

Real examples from my own projects, published as they are. They name my games, apps
and folders, so treat them as patterns to adapt, not drop-in installs.

| Folder | What is in it |
|---|---|
| [`projects/roblox`](projects/roblox) | `studio-builder` and `studio-verify` agents; skills for combat animation, VFX, 3D models, maps, security, Studio MCP and a full hero pipeline |
| [`projects/kiritsu`](projects/kiritsu) | `kiritsu-sweep`: an agent that hunts bugs in my desktop app on demo data and reports only what it reproduced twice |
| [`projects/trading`](projects/trading) | Strategy research loop, order-flow assistant, journal review and psychology coach. Education only, not financial advice |
| [`projects/ninjatrader-mcp`](projects/ninjatrader-mcp) | A hook that blocks destructive commands and protected folders, and an audit log of tool calls |

## Install

Needs Python 3 on `PATH`. Back up `~/.claude` first: the copy overwrites files with
the same name.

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
- Copy a folder from `projects/` into that project's `.claude/`.
- Copy `scheduled-tasks/claude-weekly-metrics` into `~/.claude/scheduled-tasks/`
  for the weekly report.
- Run `python tools/claude_metrics.py --days 7` once now to get your baseline.

The context and subagent limits are environment variables: `CONTEXT_GUARD_SOFT`,
`CONTEXT_GUARD_HARD`, `SUBAGENT_MAX_CALLS`, `SUBAGENT_MAX_CTX`,
`SUBAGENT_MAX_CAPTURES`. The global hooks fail open: an error never blocks a prompt.
The NinjaTrader command guard fails closed on purpose.

## Related

- [claude-optimize](https://github.com/tomnguyenthebao/claude-optimize): a skill that
  audits a Claude Code setup for token use and proposes fixes.
- [delegation-guard](https://github.com/tomnguyenthebao/delegation-guard): a standalone
  plugin version of the delegation hook. Use it or `hooks/delegation_guard.py`, not both.
- [roblox-combat-kit](https://github.com/tomnguyenthebao/roblox-combat-kit): the same
  approach applied to a Blender-to-Roblox animation pipeline.

## Credits

`grilling` is adapted from Matt Pocock's "grill me" skill.

I also use these, which are other people's work and are not included here:
[graphify](https://graphify.com) (code graphs),
[caveman](https://github.com/JuliusBrussee/caveman) (output style),
[anki-claude-code-skill](https://github.com/loftiskg/anki-claude-code-skill) (flashcards),
[roblox-docs](https://github.com/zilibobi/roblox-skills) (Roblox API lookups), and the
`design-taste-frontend` and `emil-design-eng` design skills.

## License

MIT
