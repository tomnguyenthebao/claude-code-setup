"""Tests for the global hooks. Stdlib only; all state goes to a temp folder."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HOOKS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith(("CONTEXT_GUARD_", "SUBAGENT_MAX_",
                                        "CLAUDE_PROJECT_DIR"))}
        self.env["CLAUDE_HOOKS_STATE_DIR"] = self.tmp

    def run_hook(self, script, data, folder=HOOKS):
        raw = data if isinstance(data, str) else json.dumps(data)
        p = subprocess.run([sys.executable, os.path.join(folder, script)], input=raw,
                           capture_output=True, text=True, env=self.env, timeout=30)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(p.stderr, "")
        return json.loads(p.stdout)["hookSpecificOutput"] if p.stdout else None


class ContextGuard(Base):
    def check(self, *records):
        path = os.path.join(self.tmp, "t.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r) + "\n" for r in records)
        out = self.run_hook("context_guard.py", {"prompt": "hi", "transcript_path": path})
        return out and out["additionalContext"]

    @staticmethod
    def usage(n):
        return {"type": "assistant", "message": {"usage": {"input_tokens": n}}}

    boundary = {"type": "system", "subtype": "compact_boundary", "isSidechain": False,
                "compactMetadata": {"preTokens": 185000, "postTokens": 9000}}

    def test_compaction_resets(self):
        self.assertIsNone(self.check(self.usage(185000), self.boundary))
        summary = {"type": "user", "isCompactSummary": True}
        self.assertIsNone(self.check(self.usage(185000), self.boundary, summary))

    def test_usage_after_compaction_counts(self):
        self.assertIn("soft cap", self.check(self.boundary, self.usage(190000)))

    def test_hard_and_soft(self):
        self.assertIn("hard cap", self.check(self.usage(205000)))
        self.assertIn("soft cap", self.check(self.usage(185000)))
        self.assertIsNone(self.check(self.usage(175000)))

    def turn(self, n, tool="TodoWrite", **extra):
        path = os.path.join(self.tmp, "t.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps(self.usage(n)) + "\n")
        out = self.run_hook("guard.py", dict({
            "hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {},
            "session_id": "s", "transcript_path": path}, **extra))
        return (out or {}).get("additionalContext") or ""

    def submit(self, prompt):
        self.run_hook("context_guard.py", {
            "prompt": prompt, "session_id": "s",
            "transcript_path": os.path.join(self.tmp, "t.jsonl")})

    def test_long_turn(self):
        self.assertEqual(self.turn(170000), "")
        self.assertIn("soft cap", self.turn(181000))
        self.assertEqual(self.turn(190000), "")
        self.assertIn("hard cap", self.turn(200500, "Read"))
        self.assertEqual(self.turn(210000), "")
        self.assertIn("hard cap", self.turn(221000))
        self.assertEqual(self.turn(90000), "")
        self.assertEqual(self.turn(250000, agent_type="Explore"), "")

    def test_nocap_lasts_through_app_events(self):
        self.submit("go #nocap")
        self.assertEqual(self.turn(250000), "")
        self.submit("<task-notification>done</task-notification>")
        self.assertEqual(self.turn(250000), "")
        self.submit("next thing")
        self.turn(100000)
        self.assertIn("hard cap", self.turn(290000))

    def test_warning_merges_with_nudge(self):
        outs = [self.turn(100000, "Read") for _ in range(3)] + [self.turn(185000, "Read")]
        self.assertIn("soft cap", outs[-1])
        self.assertIn("delegation_guard", outs[-1])


class Prompt(Base):
    def prompt(self, text, session="s"):
        out = self.run_hook("delegation_guard.py", {
            "hook_event_name": "UserPromptSubmit", "session_id": session, "prompt": text})
        return out["additionalContext"] if out else ""

    def test_no_major(self):
        for text in ("docs/handoffs/x.md continue", "favicon on website broken",
                     "word " * 400, "redesign the homepage #noplan"):
            self.assertNotIn("MAJOR TASK", self.prompt(text, str(hash(text))), text[:40])

    def test_major(self):
        for text in ("redesign the homepage", "build a new website", "I want a new website"):
            self.assertIn("MAJOR TASK", self.prompt(text, str(hash(text))), text)

    def test_app_text_is_not_a_long_prompt(self):
        pad = "word " * 400
        for text in (f"<system-reminder>\n{pad} handoff</system-reminder>\naudit my setup",
                     "<task-notification>" + pad):
            self.assertNotIn("BIG", self.prompt(text, str(hash(text))), text[:20])

    def test_long_prompt_keeps_big_mode(self):
        self.assertIn("BIG TASK MODE", self.prompt("word " * 400))

    def test_handoff_clears_sticky_plan(self):
        self.assertIn("MAJOR TASK", self.prompt("redesign the homepage"))
        self.assertIn("MAJOR TASK", self.prompt("ok"))
        self.assertNotIn("MAJOR TASK", self.prompt("docs/handoffs/x.md continue"))
        self.assertNotIn("MAJOR TASK", self.prompt("ok"))

    def test_inline(self):
        self.assertEqual(self.prompt("redesign the homepage #inline"), "")


class Cleanup(Base):
    def make(self, name, days):
        path = os.path.join(self.tmp, name)
        with open(path, "w") as f:
            f.write("{}")
        t = time.time() - days * 86400
        os.utime(path, (t, t))

    def submit(self):
        self.run_hook("delegation_guard.py", {
            "hook_event_name": "UserPromptSubmit", "session_id": "now", "prompt": "hi"})

    def test_old_state_removed_once_a_day(self):
        for name in ("delegation_old.json", "subagent_old.json", "other_old.json",
                     "delegation_old.txt"):
            self.make(name, 8)
        self.make("delegation_new.json", 6)
        self.make("subagent_new.json", 0)
        self.submit()
        left = set(os.listdir(self.tmp))
        self.assertFalse(left & {"delegation_old.json", "subagent_old.json"})
        self.assertLessEqual({"other_old.json", "delegation_old.txt", "delegation_new.json",
                              "subagent_new.json"}, left)
        self.make("subagent_old2.json", 8)
        self.submit()
        self.assertIn("subagent_old2.json", os.listdir(self.tmp))
        self.make("last_cleanup", 2)
        self.submit()
        self.assertNotIn("subagent_old2.json", os.listdir(self.tmp))


class Guard(Base):
    def call(self, tool="Read", tin=None, **extra):
        data = {"hook_event_name": "PreToolUse", "session_id": "s", "tool_name": tool,
                "tool_input": tin or {}}
        data.update(extra)
        return self.run_hook("guard.py", data)

    def need_plan(self):
        with open(os.path.join(self.tmp, "delegation_s.json"), "w") as f:
            json.dump({"need_plan": True}, f)

    def test_main_thread_goes_to_delegation_guard(self):
        self.need_plan()
        out = self.call("Edit", {"file_path": "C:/x/a.py"})
        self.assertEqual(out["permissionDecision"], "deny")
        out = self.call("Agent", {"subagent_type": "Explore"})
        self.assertEqual(out["updatedInput"]["model"], "haiku")

    def test_agent_id_goes_to_subagent_budget(self):
        self.need_plan()
        self.assertIsNone(self.call("Edit", agent_id="a1"))
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "subagent_a1.json")))
        self.env["SUBAGENT_MAX_CALLS"] = "1"
        self.assertEqual(self.call("Edit", agent_id="a1")["permissionDecision"], "deny")

    def test_video_counts_once_and_stop_is_always_allowed(self):
        vid, play = "mcp__Roblox_Studio__video_capture", "mcp__Roblox_Studio__start_stop_play"
        for _ in range(2):
            self.assertIsNone(self.call(vid, {"is_start": True}, agent_id="v"))
            self.assertIsNone(self.call(vid, {"is_start": False}, agent_id="v"))
        self.assertEqual(self.call(vid, {"is_start": True}, agent_id="v")["permissionDecision"], "deny")
        self.env["SUBAGENT_MAX_CALLS"] = "1"
        self.assertEqual(self.call("Read", agent_id="v")["permissionDecision"], "deny")
        self.assertEqual(self.call(play, {"is_start": True}, agent_id="v")["permissionDecision"], "deny")
        self.assertIsNone(self.call(play, {"is_start": False}, agent_id="v"))
        self.assertIsNone(self.call(vid, {"is_start": "false"}, agent_id="v"))

    def test_new_agents_default_to_sonnet(self):
        for name in ("studio-builder", "kiritsu-sweep"):
            out = self.call("Agent", {"subagent_type": name, "prompt": "SPEC: x"})
            self.assertEqual(out["updatedInput"]["model"], "sonnet")

    def test_agent_type_only_is_skipped(self):
        self.need_plan()
        self.assertIsNone(self.call("Edit", {"file_path": "C:/x/a.py"}, agent_type="x"))

    def test_fails_open(self):
        self.assertIsNone(self.run_hook("guard.py", "not json"))
        self.assertIsNone(self.run_hook("guard.py", "[1]"))
        alone = os.path.join(self.tmp, "alone")
        os.mkdir(alone)
        shutil.copy(os.path.join(HOOKS, "guard.py"), alone)
        for extra in ({}, {"agent_id": "a"}):
            self.assertIsNone(self.run_hook(
                "guard.py", dict({"tool_name": "Read"}, **extra), alone))


class PlanMode(Base):
    def enter(self, atype="kiritsu-sweep", done=False, age=0, **extra):
        tp = os.path.join(self.tmp, "sess.jsonl")
        os.makedirs(os.path.join(self.tmp, "sess", "subagents"), exist_ok=True)
        base = os.path.join(self.tmp, "sess", "subagents", "agent-a1")
        with open(base + ".meta.json", "w") as f:
            json.dump({"agentType": atype, "description": "Sweep vault"}, f)
        with open(base + ".jsonl", "w") as f:
            f.write("{}")
        os.utime(base + ".jsonl", (time.time() - age,) * 2)
        with open(tp, "w") as f:
            f.write(json.dumps({"toolUseResult": {
                "status": "async_launched", "agentId": "a1"}}) + "\n")
            if done:
                f.write(json.dumps({"content": "<task-id>a1</task-id>"}) + "\n")
        return self.run_hook("guard.py", dict({
            "hook_event_name": "PreToolUse", "session_id": "s",
            "tool_name": "EnterPlanMode", "transcript_path": tp}, **extra))

    def test_blocked_while_agent_runs(self):
        out = self.enter()
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertIn("Sweep vault", out["permissionDecisionReason"])

    def test_allowed_otherwise(self):
        self.assertIsNone(self.enter(done=True))
        self.assertIsNone(self.enter(age=3600))
        self.assertIsNone(self.enter(atype="Explore"))
        self.assertIsNone(self.enter(transcript_path=os.path.join(self.tmp, "none.jsonl")))


class Routing(Base):
    def spawn(self, agent, desc, prompt="x", atype="general-purpose", cwd=None):
        root = os.path.join(self.tmp, "proj")
        os.makedirs(os.path.join(root, ".claude", "agents"), exist_ok=True)
        os.makedirs(os.path.join(root, "sub"), exist_ok=True)
        with open(os.path.join(root, ".claude", "agents", agent + ".md"), "w"):
            pass
        return self.run_hook("guard.py", {
            "hook_event_name": "PreToolUse", "session_id": "s", "tool_name": "Agent",
            "cwd": cwd or os.path.join(root, "sub"),
            "tool_input": {"description": desc, "prompt": prompt, "subagent_type": atype}})

    def denied(self, *a, **k):
        out = self.spawn(*a, **k)
        return out["permissionDecisionReason"] if out["permissionDecision"] == "deny" else ""

    def test_studio_work(self):
        studio = "Edit the module in TestLab with execute_luau."
        self.assertIn("studio-builder", self.denied("studio-builder", "Build FX", studio))
        for prompt in (studio + "\nROUTE-OK: mirror sync, files only",
                       "Build it in Blender with bpy, for TestLab later.",
                       "Research animation tools."):
            self.assertEqual(self.denied("studio-builder", "Build FX", prompt), "", prompt)
        self.assertIn("studio-builder", self.denied(
            "studio-builder", "Build FX", studio + "\nROUTE-OK:\nmore text"))
        self.assertEqual(self.denied("studio-builder", "Build FX", studio,
                                     atype="studio-builder"), "")
        self.assertEqual(self.denied("studio-builder", "Build FX", studio, cwd=self.tmp), "")

    def test_kiritsu_sweep(self):
        for desc in ("Bug sweep: vault + MCP", "Rerun sweep scripts on fresh build"):
            self.assertIn("kiritsu-sweep", self.denied("kiritsu-sweep", desc), desc)
        for desc in ("Fix vault sweep findings", "Fix trade form bugs"):
            self.assertEqual(self.denied("kiritsu-sweep", desc, "from the sweep"), "", desc)

    def test_inline_skips(self):
        self.run_hook("delegation_guard.py", {"hook_event_name": "UserPromptSubmit",
                                              "session_id": "s", "prompt": "go #inline"})
        self.assertEqual(self.denied("kiritsu-sweep", "Bug sweep: vault"), "")


if __name__ == "__main__":
    unittest.main()
