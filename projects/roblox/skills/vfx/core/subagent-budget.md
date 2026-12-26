# Subagent budget for VFX / skin builds

Put these in every build-subagent brief:
1. One effect (one move) per subagent, `studio-builder` (Sonnet). Brief ends with a stop condition: stop at ~40 calls or when the numeric checks pass, then report.
2. The builder verifies by numbers in Play: emitter/particle counts, part positions in HumanoidRootPart space, timings, console errors. No video_capture/screen_capture loops during the build. At the final review `studio-verify` (Haiku) only records and rejects a capture where hero, target or effect is not visible; main judges a 12-frame strip beside the reference and Ember Cast3 (`look-rules.md`). vfx_score only warns.
3. If the subagent's context nears 150k, stop it and start a fresh one with a short brief (what is done, what is left).

Proved by: Fenn Oni Hunter, 2026-12-01. One Opus VFX agent: 179 calls, context 66k to 328k, 22 Play cycles, 28 video captures, 45M cached tokens read (~65% of the skin's cost).

Enforced by the global hook `~/.claude/hooks/subagent_budget.py`: a subagent is cut off at 40 calls, 150k context or a 3rd capture (a video counts once) and must report; stopping Play or a recording always works. Brief agents so a cut-off leaves clean next steps.
