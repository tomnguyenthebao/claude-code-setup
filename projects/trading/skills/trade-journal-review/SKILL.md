---
name: trade-journal-review
description: Review the user's own trades from their Kiritsu trading journal desktop app (journal.json in %APPDATA%\Kiritsu; the app was formerly called Orbital, then Trading Journal before that). Use when the user asks how their trading is going, for a weekly/monthly review, which setups or levels make or lose money, their expectancy in R, win rate, whether CVD confirmation or VWAP helps them, how emotions or mistakes affect results, or what to change next.
---

# Trade journal review

The user's Kiritsu app (repo `<projects>/TradingJournal`) stores everything in `%APPDATA%\Kiritsu\journal.json`. The `Orbital` and `Trading Journal` folders beside it are old copies; the script uses them only if Kiritsu is missing. Types are in that repo's `src/types.ts` (`JournalDb`, `Trade`, `Discipline`, `SessionPlan`).

**Read-only.** Never write to journal.json — the running app owns it and overwrites external edits. Changes go through the app UI.

## Run the summary

```bash
py "<projects>/Trading/.claude/skills/trade-journal-review/scripts/review.py" --from 2026-10-01
```

Options: `--from`, `--to` (YYYY-MM-DD), `--file` (another journal, e.g. demo data). Output is JSON: overall stats and expectancy (R) grouped by setup, instrument, direction, level type (VAH/VAL/POC/LVN…), day type, CVD tag, VWAP tag, emotion, pre-trade emotion rating, grade, mistake tag, weekday, plus first-trade-of-day vs trade-after-a-loss, missed-trade count and the user's discipline settings. Missed trades (`kind: "missed"`) are excluded from P/L.

For questions the script doesn't cover, load the JSON in a short inline Python snippet (stdlib only) and compute it.

## How to report

1. Lead with sample size. Under ~30 trades in a bucket, call it a hint, not a finding.
2. Expectancy in R first, P/L second. E = win% × avg win R − loss% × avg loss R.
3. Give 3 findings max, each tied to a playbook setup or rule, e.g. "LVN trades: +0.6R over 24; VAH fades: −0.4R over 18 — mostly on trend days (dayType=trend)."
4. End with ONE concrete change for next week (a rule to add, a setup to pause, a size change). Suggest they set it as the weekly focus rule in the app's weekly review.
5. If the data shows emotional patterns (losses clustered after a loss, high `preEmotion`, revenge/FOMO tags), hand off to the `trading-psychology-coach` skill. For setup mechanics, use `orderflow-trade-assistant`.
6. Use the `dataviz` skill if the user wants charts.

This is process review, not financial advice.
