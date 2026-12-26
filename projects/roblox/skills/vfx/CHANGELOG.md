# vfx changelog

## 2026-11-25
- Created skill with `core/`, `package/`, changelog.
- core/ice.md: opaque glacier ice palette + opacity rule. Proved by: Zaan grill.
- core/ice.md: Zaan-only exception, layered translucent teal beam sleeve (owner chose "Zaan beam only", not a beam-wide rule).

## 2026-11-25
- core/ice.md: no Glacier material server-side either; trail length = speed x Lifetime (Zaan Barrage plank).
- core/ice.md: owner correction - VFX read as "shapes put together"; meshes + textured particles must lead, parts only accent.

## 2026-11-25
- core/ice.md: owner wants smooth phase transitions, more ambient particles, light glow, shinier opaque ice (Zaan Zero).

## 2026-11-26
- core/reference-qc.md: every effect is compared against a pro reference clip (`design/vfx-refs/`, `tools/vfx_score.py`) and must pass before the owner sees it. Proved by: owner request after Cosmic pack clip (owner can't picture effects up front; brief -> 3 options still took several tries).

## 2026-12-01
- core/subagent-budget.md: build subagents get one effect, Sonnet, ~40-call stop, numeric checks, no capture loops, restart near 150k. Proved by: Fenn Oni Hunter token audit (one Opus VFX agent = 45M cached tokens).

## 2026-12-02
- core/slim-colour-cores.md: owner said Oni FX too chonky + too white; RMB dash leaked base blue. Thin shapes, coloured cores, every input routed to the skin.
- core/subagent-budget.md: limits now enforced by global hook subagent_budget.py (2026-12-02).
- 2026-12-02: slim-colour-cores balance correction (owner: too skinny, no flair/lights/particles on Adamant Fang).

## 2026-12-10
- core/reference-qc.md: light/heavy QC split (owner). Light hits: look review + peak_edge/peak_tones; heavies: full compare. Capture via tools/qc_stage.luau.

## 2026-12-10
- core/reference-qc.md: "Heavy noise rule" - heavies pass on look if each metric passed once and misses are within ~0.01; never whiten the core for peak_core; stop after ~3 rounds near the line and ask; star/flash < 0.15 s is missed by capture, hold >= 0.16 s. Proved by: Kord Club3 (8 capture rounds, owner decision).

## 2026-12-11
- core/swing-driven-light-hits.md: path-ribbon trails, peak-velocity impact direction, thin ink edge, particle dust spurt, gameplay-cam QC (Kord Club1/2 v3 approved).

## 2026-12-16
- core/look-rules.md replaces slim-colour-cores.md, ice.md, reference-qc.md; vfx_score only warns; painted textures default. Proved by: owner quality overhaul.

## 2026-12-22
- core/look-rules.md: draw mesh effects tiny before first use; PreloadAsync alone still showed them ~0.35 s late. Proved by: Kord Club3, first combo of a Play session before (day.mp4) and after (tuned.mp4), one run each.

## 2026-12-22
- Lesson (Kord Club1/2, Horn1-3): on the gameplay camera a big hero's back hides contact effects sized on paper. Move them to the weapon side and up, and enlarge (~35% for Horn1-3); escalate a combo by shape count (3, 5, ring, full crest) and keep the finisher clearly largest. Proved by: owner "Horn1-3 pass".

## 2026-12-23
- core/look-rules.md: a held effect (block, stance) needs a small Neon core, or it vanishes in the dark. Proved by: Kord Block.
- core/look-rules.md: judge full frames; the default crop of `tools/strip.sh` cuts the top 60 px. Proved by: Kord Roar's head.

2026-12-24: look-rules: Beam texture direction, edge-on fade (Kord + Boone skins).
