---
name: grilling
description: Grill the user relentlessly about a plan, decision, or idea. Use before planning a non-trivial feature, redesign, new skill or architecture change whose decisions are still open, when the user wants to stress-test their thinking, or on any 'grill' trigger phrase. Skip for small or fully specified tasks.
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round, then wait for the user's answers before the next round.

Ask every round with the AskUserQuestion tool, never as numbered text:
- Multiple choice, your recommended option first with "(Recommended)" at the end of its label.
- At most 4 questions per dialog; use several dialogs in one round if the frontier is larger.
- Each question stands on its own: name the thing it is about and any fact it depends on.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent with a fresh context window to find it; don't ask the user for anything you could look up yourself. Don't block on it: a running exploration is an unsettled prerequisite, so only the questions downstream of it wait for the sub-agent to report; ask the rest of the frontier now. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.
