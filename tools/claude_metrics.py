"""Claude Code usage metrics per project folder.

Usage: python claude_metrics.py [--days 7] [--no-save]

Per folder, for sessions started in the window: sessions, median startup and
peak context, sessions over 150k, Opus share of main-thread calls, subagent
calls by model, prompts, correction rate of typed prompts, compactions.
Saves the table to ~/.claude/metrics/YYYY-MM-DD.txt unless --no-save.
"""
import argparse
import collections
import datetime as dt
import glob
import json
import os
import re
import statistics as st
import sys

ROOT = os.path.expanduser("~/.claude/projects")
OUT = os.path.expanduser("~/.claude/metrics")
CAP = 150_000
CORR = re.compile(
    r"\b(no+|nope|wrong|didn'?t work|doesn'?t work|not working|still|again|"
    r"i said|i told|why did|undo|revert|broke|broken|not what|you didn'?t|"
    r"you forgot|same (issue|problem|thing))\b", re.I)
SKIP = ("<local-command", "<command-message", "Caveat:", "<side-sessions",
        "<task-notification", "<ci-monitor", "<system-reminder", "<bash-",
        "<user-memory", "Review this change for security", "You previously flagged",
        "Background (from the session", "Task (from the session")
COMPACT = re.compile(r"<command-name>/?compact</command-name>")


def folder(name):
    n = re.sub(r"^[A-Za-z]--Users-[^-]+-", "", name).replace("Documents-", "").replace("GitHub-", "")
    return "scratch" if "scratch" in n else n


def ts_of(d):
    s = d.get("timestamp") or ""
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def user_text(m):
    c = m.get("content")
    if isinstance(c, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
            return None
        return " ".join(b.get("text", "") for b in c
                        if isinstance(b, dict) and b.get("type") == "text").strip()
    return (c or "").strip()


def session(path, since):
    s = {"start": None, "peak": 0, "opus": 0, "calls": 0, "agents": collections.Counter(),
         "prompts": 0, "corr": 0, "compact": 0}
    first_ts, first_prompt = None, True
    for line in open(path, encoding="utf-8", errors="ignore"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if first_ts is None:
            first_ts = ts_of(d)
            if first_ts and first_ts < since:
                return None
        if d.get("isSidechain"):
            continue
        t, m = d.get("type"), d.get("message") or {}
        if t == "assistant":
            u = m.get("usage") or {}
            ctx = (u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0)
                   + u.get("cache_creation_input_tokens", 0))
            if ctx:
                s["start"] = s["start"] or ctx
                s["peak"] = max(s["peak"], ctx)
                s["calls"] += 1
                s["opus"] += "opus" in (m.get("model") or "")
            for b in m.get("content") or []:
                if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") in ("Agent", "Task"):
                    s["agents"][(b.get("input") or {}).get("model") or "default"] += 1
            continue
        if t != "user" or d.get("isMeta"):
            continue
        txt = user_text(m)
        if not txt or txt.startswith("[Request interrupted"):
            continue
        if txt.startswith("This session is being continued") or COMPACT.search(txt[:300]):
            s["compact"] += 1
            continue
        if txt.startswith(SKIP) or "<command-name>" in txt[:200]:
            continue
        s["prompts"] += 1
        if not first_prompt and CORR.search(txt[:400]):
            s["corr"] += 1
        first_prompt = False
    return s if s["start"] else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--no-save", action="store_true")
    a = ap.parse_args()
    now = dt.datetime.now(dt.timezone.utc)
    since = now - dt.timedelta(days=a.days)
    by = collections.defaultdict(list)
    for p in os.listdir(ROOT):
        for f in glob.glob(os.path.join(ROOT, p, "*.jsonl")):
            if os.path.getmtime(f) < since.timestamp():
                continue
            s = session(f, since)
            if s:
                by[folder(p)].append(s)
    rows = []
    allrows = [s for v in by.values() for s in v]
    for name, ss in sorted(by.items(), key=lambda x: -len(x[1])) + [("TOTAL", allrows)]:
        if not ss:
            continue
        ag = collections.Counter()
        for s in ss:
            ag.update(s["agents"])
        calls = sum(s["calls"] for s in ss) or 1
        prompts = sum(s["prompts"] for s in ss) or 1
        rows.append((name[:24], len(ss),
                     int(st.median(s["start"] for s in ss)) // 1000,
                     int(st.median(s["peak"] for s in ss)) // 1000,
                     max(s["peak"] for s in ss) // 1000,
                     sum(s["peak"] > CAP for s in ss),
                     round(100 * sum(s["opus"] for s in ss) / calls),
                     " ".join(f"{k}:{v}" for k, v in ag.most_common()) or "-",
                     sum(s["prompts"] for s in ss),
                     round(100 * sum(s["corr"] for s in ss) / prompts),
                     sum(s["compact"] for s in ss)))
    head = ("folder", "sess", "start_k", "med_peak_k", "max_k", ">150k", "opus%",
            "subagents", "prompts", "corr%", "compact")
    fmt = "{:<24} {:>4} {:>7} {:>10} {:>6} {:>5} {:>5}  {:<26} {:>7} {:>5} {:>7}"
    lines = [f"Claude metrics, last {a.days} days, generated {now:%Y-%m-%d %H:%M} UTC",
             fmt.format(*head)] + [fmt.format(*r) for r in rows]
    text = "\n".join(lines)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(text)
    if not a.no_save:
        os.makedirs(OUT, exist_ok=True)
        prev = sorted(glob.glob(os.path.join(OUT, "*.txt")))
        out = os.path.join(OUT, f"{now:%Y-%m-%d}.txt")
        open(out, "w", encoding="utf-8").write(text + "\n")
        print(f"\nSaved {out}" + (f"; previous: {prev[-1]}" if prev and prev[-1] != out else ""))


if __name__ == "__main__":
    main()
