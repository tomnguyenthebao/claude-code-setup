"""Summarise the Kiritsu app's journal.json: expectancy by setup, level, day type, emotion, mistakes.

Read-only. Usage:
    py review.py [--from YYYY-MM-DD] [--to YYYY-MM-DD] [--file PATH]
Default file: %APPDATA%\\Kiritsu\\journal.json (falls back to the older names Orbital, Trading Journal)
"""
import argparse
import json
import os
import sys
from collections import defaultdict

_CANDIDATES = [os.path.join(os.environ.get("APPDATA", ""), d, "journal.json") for d in ("Kiritsu", "Orbital", "Trading Journal")]
DEFAULT = next((p for p in _CANDIDATES if os.path.exists(p)), _CANDIDATES[0])


def r_of(t):
    if t.get("rMultiple") is not None:
        return t["rMultiple"]
    risk = t.get("riskAmount")
    return t["pnl"] / risk if risk else None


def summarise(trades):
    rs = [r for r in (r_of(t) for t in trades) if r is not None]
    wins = [t for t in trades if t["pnl"] > 0]
    out = {
        "n": len(trades),
        "netPnl": round(sum(t["pnl"] for t in trades), 2),
        "winRate": round(len(wins) / len(trades), 3) if trades else None,
    }
    if rs:
        out["expectancyR"] = round(sum(rs) / len(rs), 3)
        out["totalR"] = round(sum(rs), 2)
    return out


def group(trades, key):
    buckets = defaultdict(list)
    for t in trades:
        k = key(t)
        for v in (k if isinstance(k, list) else [k]):
            buckets[v if v not in (None, "") else "(none)"].append(t)
    return {k: summarise(v) for k, v in sorted(buckets.items(), key=lambda kv: -len(kv[1]))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default=DEFAULT)
    ap.add_argument("--from", dest="start")
    ap.add_argument("--to", dest="end")
    a = ap.parse_args()
    if not os.path.exists(a.file):
        sys.exit(f"No journal at {a.file} (log a trade in the app first).")
    db = json.load(open(a.file, encoding="utf-8"))
    setups = {s["id"]: s["name"] for s in db.get("strategy", {}).get("setups", [])}
    trades = [t for t in db.get("trades", []) if t.get("kind", "trade") == "trade"]
    if a.start:
        trades = [t for t in trades if t["date"] >= a.start]
    if a.end:
        trades = [t for t in trades if t["date"] <= a.end]
    trades.sort(key=lambda t: (t["date"], t.get("entryTime") or ""))

    # Position of each trade within its day, and whether the previous trade that day lost.
    by_day = defaultdict(list)
    for t in trades:
        by_day[t["date"]].append(t)
    after_loss, first_trade = [], []
    for day in by_day.values():
        for i, t in enumerate(day):
            (first_trade if i == 0 else after_loss if day[i - 1]["pnl"] < 0 else []).append(t)

    report = {
        "file": a.file,
        "range": [trades[0]["date"], trades[-1]["date"]] if trades else None,
        "overall": summarise(trades),
        "bySetup": group(trades, lambda t: setups.get(t.get("setupId"), t.get("setupId"))),
        "byInstrument": group(trades, lambda t: t.get("instrument")),
        "byDirection": group(trades, lambda t: t.get("direction")),
        "byLevelType": group(trades, lambda t: t.get("levelType")),
        "byDayType": group(trades, lambda t: t.get("dayType")),
        "byCvdConfirmed": group(trades, lambda t: t.get("cvdTag")),
        "byVwapTag": group(trades, lambda t: t.get("vwapTag")),
        "byEmotion": group(trades, lambda t: t.get("emotion")),
        "byPreEmotion": group(trades, lambda t: t.get("preEmotion")),
        "byGrade": group(trades, lambda t: t.get("grade")),
        "byMistakeTag": group(trades, lambda t: t.get("mistakeTags") or ["(none)"]),
        "byWeekday": group(trades, lambda t: __import__("datetime").date.fromisoformat(t["date"]).strftime("%a")),
        "firstTradeOfDay": summarise(first_trade),
        "tradeAfterALoss": summarise(after_loss),
        "missedTrades": len([t for t in db.get("trades", []) if t.get("kind") == "missed"]),
        "discipline": db.get("settings", {}).get("discipline"),
    }
    print(json.dumps(report, indent=1, default=str))


if __name__ == "__main__":
    main()
