---
name: strategy-research
description: Research, backtest and build loop for TradingBot NinjaScript strategies. Use for "backtest", "new strategy" or "new sleeve", "why no trades", "38 trades in 5 years", "start date shows 2026", "will this pass evals / give me payouts", "improve win rate", "shorts get broken even", "trailing stop", "optimize", "results look wrong", "losing streaks", or any change to the LucidFlex prop strategy. Enforces hypothesis, data rules, sanity checks, eval-rule check, NinjaScript compile and a fixed report. Education and research only, not financial advice.
---

# strategy-research

Education and research only, not financial advice. No strategy guarantees passing an evaluation.

The deliverable is a NinjaScript strategy running on the owner's NinjaTrader 8, not a Python result.
Read `CLAUDE.md` first, then `reports/prop_lucidflex_25k.md` (every version, run and bug so far).
Run `graphify query "<question>"` before grepping the repo.

## Loop

1. **Hypothesis.** One sentence: what edge, why it should exist, which session. Check the report first:
   it may already be tested and rejected (Asia noise, London modules, 60-min IB, last half hour, ML meta-label,
   long-only NY, 5-min ORB add-back, MES, staggered accounts, trailing/breakeven/giveback exits).
2. **Data rules.** Use NQ 1-minute NT data via `tradingbot.ncd`, full Globex session. Cost $2 per micro round trip, stress $3.
   Selection on the earliest period only, ranking by the worse of in-sample and validation, holdout opened once.
   Do not tune on the holdout. Test a parameter plateau, not a single best value.
3. **Backtest sanity checks.** Do all before showing any result:
   - print first and last date actually used, and number of sessions
   - trade count per year and total. Compare to the previous version. A sudden drop is a bug until explained
   - sample size: trades, winners, evaluations. State the uncertainty (overlapping windows, about +-15 points on pass rate)
   - costs and slippage included at $2 and $3
   - out-of-sample result next to in-sample
   - longest flat or idle stretch (idle months mean skipped signals)
   - compare against a random-direction baseline with the same mechanics
4. **Eval-rule check.** Run `prop.py` (`simulate_eval`, `sequential_attempts`, `simulate_funded`) with LucidFlex rules
   and `BotRules`. Report pass rate, median days to pass, worst run of failed evaluations, payout rate, EV per $60 evaluation.
5. **Build in NinjaScript.** Edit `ninjascript/Strategies/`. Use a new class name if defaults change (NT remembers old
   saved settings). Print the settings in use at start. Compile check with the scratch csproj (see `CLAUDE.md`), copy to the NT
   Strategies folder, keep the repo copy identical.
6. **Confirm in NT.** Ask the owner to press F5 in the NinjaScript Editor, rerun Strategy Analyzer (MNQ 1-min, ETH template,
   Dec 2019 to now) and paste the Output window summary. Compare trade count and PF with Python. Expect NT to earn less per
   trade (next-bar fills, bar-close exits, commission on top of slippage) and a pass rate about 10 points lower.
7. **Report** in the fixed format below. Add the run to `reports/prop_lucidflex_25k.md`.

## Gotchas found in this repo

- Backtest shows start date 2026 and no trades: the strategy threw on bar -1 (an instrument had no history that early),
  and NT disabled it. Read the NT log and guard every data access. Not a setup error.
- Very few trades (38 in 5 years): every signal was skipped as "size 0" after the account got near the trailing floor,
  stale saved settings, or an entry-pending flag never cleared. Look for skipped-signal counts and the Output settings line.
- Do not size down to the room left near the floor: it creates idle zombie accounts. v5.3 trades normal size (`CapSizeToRoom` off).
- A daily profit cap is mandatory under the consistency rule. Without it only 2-10% of evaluations pass.
- One position at a time, no hedging (Lucid prohibits it). Skip entries whose stop is on the wrong side of price.
- Sessions must come from real bars. Forward-filled weekend minutes created fake sessions and inflated pass rates.
- Python stop fills: a stop the bar opens through fills at the open, not the stop. Otherwise Python looks too good.
- Shorts and giveback: 53% of NY shorts that reach +1R end near break-even, but exits that cut it lowered profit (PF 1.32 to
  1.09-1.27). The v5.4 fix was a stricter short entry (1.25x band), which lifted shorts PF in NT from 1.02 to 1.38.
- Losing streaks of 20+ trades happen at about 25-27% win rate. Accounts will be lost. The edge is per attempt.
- Never call work compiled in NT when only the scratch build passed. Say what NT has loaded.
- Owner expects deep, finished research before building, graphify used throughout, and every combination tested before a
  final recommendation. Do not ask the owner how to do the research.

## Report format (always)

**Hypothesis:** one line.
**Result with numbers:** date range, sessions, trades (total and per year), PF, net, pass/fail counts, pass rate, median days to pass, worst fail run, EV per $60 evaluation. Python vs NT side by side when both exist.
**Sanity checks:** list each of the checks above as passed or failed.
**Eval rules impact:** target, trailing floor, consistency, daily cap, max trades per day, effect on pass and payout odds.
**Changed:** files and settings changed, deployed or not, NT loaded or not.
**Not verified:** anything not run, not confirmed in NT, or based on one period.
