---
name: combat-animation
description: Use in Operation Core whenever designing, animating, retiming or reviewing hero or enemy combat — attacks, combos, dodges, blocks, parries, hit reactions, stagger, abilities, supers, locomotion — or changing combat feel (hit-stop, windups, recovery, cancel windows, stamina costs). Covers the soulslike combat standard, the per-move timing spec that lives in <Hero>Kit, the Blender animation pipeline (pose, plant feet, bake to Motor6D transforms), Roblox playback and server timing, and the review loop. For a whole new hero or skin start with hero-pipeline. Load it even when the request only says "make Rook's punches look better" or "the dodge feels floaty".
---

# Combat animation (Operation Core)

Goal: combat that reads and feels like a weighty action RPG, not a default Roblox game.
Every move is a contract between four parties that must agree on the same moments:
the **animation**, the **server hit window**, the **client feedback** (hit-stop, VFX, sound,
camera), and the **player's input rules** (cancels, buffering, stamina). Most "feels like
Roblox" problems are one of these drifting from the others, so the spec below is the
single source of truth and everything else is derived from it.

Owner decisions (Rook pass, 2026-11-17) live in project memory `rook-combat-redesign`;
read it before changing Rook.

**Always read `references/battle-animation-vfx-guidelines.md` before designing, posing, timing or reviewing any
animation or effect.** It is the owner's mandatory quality bar: the five motion stages, impact holds, VFX layers
(core / accent / atmosphere / ground), staged effect timing, particle rules, the review process, and the 14-point
report every animation or effect must end with.

Living lessons: new ones go to `core/` (unproven), proven ones in `package/`, dated in `CHANGELOG.md`. Read `core/` too.

## 1. The standard

What the player must always be able to read from the body alone (no VFX, no sound):
who is attacking, what the attack is, **when** it lands, how hard, and when they can act again.

Design rules, in priority order (fix the higher one first when they conflict):
1. **Readability** — distinct silhouette per move; the strongest silhouette is the impact frame.
2. **Weight and timing contrast** — slow, visible windup; very fast strike (2–4 frames);
   controlled recovery. Hips lead, then spine, shoulder, arm, fist/gauntlet; secondary
   pieces (pistons, straps, coat) settle last.
3. **Anticipation and overshoot** — counter-move before every strike; pass the target and settle after.
4. **Grounded feet** — planted foot never slides; weight shifts are visible in the pelvis.
5. **Arcs** — wrists and fists travel on curves; no linear joint motion except deliberate jabs.
6. **Polish and VFX** — only after 1–5 pass. Effects amplify motion; they never rescue it.

No pose held unchanged for more than ~8 frames unless it is a deliberate freeze (add a
tiny breathing/settle drift instead).

## 2. Soulslike feel rules

- **Commitment**: once the windup starts, the attack plays out. Cancels only in the
  windows the spec names (usually dodge-cancel late in recovery, combo-continue in a buffer window).
- **Input buffer**: accept the next input ~0.2 s before the cancel window opens so mashing
  still feels responsive.
- **Stamina gates everything** that is an action (light, heavy, dodge, block hits, sprint).
  At 0 the action is refused, not half-played.
- **Poise / stagger**: every hit deals poise damage; enemies flinch only when poise breaks.
  Light hits on a fresh grunt get hit-stop and a small flinch layer, not a full knockback.
- **Hit-stop** sells contact: 0.04–0.06 s light, 0.08–0.12 s heavy, ~0.15 s parry/finisher.
  Freeze both attacker and victim tracks; it is client-only feedback.
- **Enemy telegraphs** are longer and exaggerated (windup ≥ 0.45 s) so players learn to dodge.
- **Rotation lock**: the attacker can turn freely before windup, only slightly during
  windup (tracking), not at all during active/recovery. This alone removes most "Roblox spin-punch" feel.
- **Movement during attacks** comes from code (a short forward step on the server's
  timeline), never from root motion in the animation.

Timing starting points (30 fps; seconds = frames / 30):
| Move | Startup | Active | Recovery | Notes |
|---|---|---|---|---|
| Light (combo hit) | 7–10 f | 2–4 f | 12–18 f | combo buffer opens near end of recovery |
| Heavy | 16–24 f | 3–5 f | 20–28 f | hold-to-charge extends startup |
| Dodge roll | — | i-frames f3–f13 | total 16–20 f | dodge-cancel from attacks late in recovery |
| Parry | — | window 5–6 f | whiff recovery 18 f | success → enemy stagger + riposte window |
| Enemy attack | ≥ 14 f | 3–5 f | 15–25 f | punish window after recovery |

## 3. The move spec (source of truth)

Every move is a table entry in `ReplicatedStorage.Combat.<Hero>Kit`. The server uses the
timing to run hit windows; the client uses the same entry plus `markers` for feedback.
Never hard-code these numbers in handlers. Full schema, a worked example and how each
field is consumed: `references/move-spec.md`.

Write the spec **before** animating. For a normal move the deliverable is the spec entry plus
a 6–8 row key-pose table (frame, beat, body intent, silhouette note). Write a full director
plan (beat sheet, camera, VFX sync sheet, failure modes) only for signature moves — supers,
finishers, boss attacks. Long prose for every jab burns tokens and adds nothing.

## 4. Animation pipeline

Blender is the animation tool for every keyframed move; locomotion stays procedural in the
client animator. Hero moves are posed in Blender on a rig built from the Studio Motor6Ds,
legs solved onto the floor, then baked joint-by-joint into `ReplicatedStorage.Combat.RookAnims`
and played by `RookAnimator` — no FBX import, no publishing. Read
`references/blender-pipeline.md` before touching Blender (scripts: `motor_rig.py`,
`contact_sheet.py`; Rook's poses: `blender/anims/rook_moves.py`).

Order of work per move: spec → key poses (blocking) → review contact sheet → breakdowns
and arcs → polish curves → export. Animate in layers: pelvis/root first, spine/chest,
arms and gauntlets, head, secondary last.

### Redesign pipeline (one hero at a time)

1. **Grill** owner (feel, inputs, stamina, defence, abilities), save answers to memory, write `design/<hero>-combat-spec.md` with frame timings. Get approved before animating.
2. **Rig**: dump hero's Motor6Ds from Studio to `blender/rigs/<hero>_rig.json`, `build_rig` + `check_rest` (must be 0.00000).
3. **Pose** every move in `blender/anims/<hero>_moves.py` (full-pose keys + foot targets), all moves in one Blender call; `finish()` plants feet (error must be ~0.000); contact sheets only for moves that look wrong or are new.
4. **Bake** to `blender/baked/*.luau`, serve folder on 127.0.0.1:8765 (`python -I -m http.server`, with timeout), pull into `ReplicatedStorage.Combat.<Hero>Anims` from Studio. Never paste baked data through chat.
5. **Wire**: timings in `<Hero>Kit` (frames / 30, divided by any clip `speed`), server handlers in CombatServer, input in HeroController, playback in RookAnimator. Edit Studio scripts with one `execute_luau` per batch: exact-anchor replace, `loadstring` syntax check, ChangeHistory recording.
6. **Verify by numbers** in Play: fire real remotes from Client datamodel, read health/stamina/attributes on Server, read part positions in HumanoidRootPart space for poses. Screenshots only for final look. Stop Play before editing (owner may be playing too: their inputs show in test logs).
Gotchas: Blender 5 layered actions (`_fcurves`), arm yaw is Z after X swing (Y only twists), double-biceps needs `"o": "ZYX"`, R6 hips break Blender IK (use `plant`), locals in CombatServer must be defined above first use.

## 5. Roblox runtime

Playback, priorities, markers, hit-stop implementation, layering with procedural
locomotion, and the server/client split: `references/roblox-runtime.md`.

Non-negotiable split (security): the server decides hits from Kit timing and server-side
positions; it never trusts client animation markers or client-reported hits. Markers drive
only cosmetic feedback.

## 6. Review loop

I cannot watch motion, so verification has three layers:
1. **Numbers** (cheap, reliable): a script compares each published animation's marker
   times and length against its Kit spec. Mismatch = bug.
2. **Key poses** (moderate): contact-sheet render from Blender, two angles, small size.
   Check silhouette, line of action, foot plants, gauntlet clipping.
3. **Feel** (owner): playtest in TestLab. Ask the owner for one line per move.

Checklist and the scored report format: `references/review-checklist.md`.

Always finish a design or review with the 14-point report from
`references/battle-animation-vfx-guidelines.md`.

### Effect and look approval (owner, 2026-12-16)

Follow "Order of work" and "Review before the owner sees it" in `../vfx/core/look-rules.md`; they apply to animation looks too.

## 7. Cost discipline

- One move per Blender script run; reuse helpers already defined in the Blender session.
- `look`/renders at small `max_size`; contact sheets instead of one image per frame.
- Spec tables, not essays. Signature moves are the only place for long plans.
- Heavy visual judgment (posing, timing feel) is Opus work; wiring Kit numbers into
  handlers is Sonnet work if delegated; locating code is graphify first, then Haiku.
- Build subagents (skin FX, VFX, Blender skin builds): one effect each, Sonnet, ~40-call stop,
  numeric Play checks, no capture loops, restart near 150k context. See `../vfx/core/subagent-budget.md`.
