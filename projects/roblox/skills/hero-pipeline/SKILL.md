---
name: hero-pipeline
description: Runs a whole Operation Core hero, boss or skin from idea to every place, stage by stage with an owner approval at each gate. Use when the owner says "new hero", "make a hero", "new skin", "next skin", "continue <hero>", "what's left on <hero>", "finish <hero>", "redo <hero>'s kit", or "port <hero> to all places". For one part of one move (a single animation, effect, model or bug) use combat-animation, vfx, roblox-3d-model or bugfix directly.
---

# Hero pipeline (Operation Core)

This skill holds the order, the gates and the done checks. How to do each stage
lives in the skill named in the table; load that skill when the stage starts, not before.

## Start
1. Find the stage: read the newest of `design/<hero>-handoff*.md`, `design/<hero>-combat-spec.md` and
   `design/product-log/<hero>.md` (skins: `design/skins/skins-handoff.md`, top section only; it is long and the
   newest NEXT wins). Never redo a gate the log shows as approved.
2. Tell the owner in one line: stage, last approval, next gate.
3. Work happens in **TestLab** (placeId 114404681346819). Other places are touched only in stage 7.
4. One hero and one stage per session. Another session may own a hero's handoff: check before editing it.

## Stages

| # | Stage | How | Gate (owner says yes to) | Done check |
|---|---|---|---|---|
| 1 | Concept and spec | `grilling`; `design/identity-sheet.md`, `design/art-direction.md` | One of 3 rough concepts, then the written spec | `design/<hero>-combat-spec.md` has frame timings for every move; silhouette, colours and 3 effect shapes are not taken in the identity sheet |
| 2 | Model | `roblox-3d-model` | Blender preview, Standard view transform | FBX and name-to-material JSON in `blender/`; script saved beside them |
| 3 | Import and assemble | `roblox-3d-model`, `studio-mcp`; the owner does the import | Look in Studio | Part count matches the JSON; front faces the right way; hero spawns in Play with a clean console |
| 4 | Rig and animation | `combat-animation`, "Redesign pipeline" | Feel in TestLab, one line per move | Rest error 0.00000; plant error ~0.000; marker times match `<Hero>Kit` |
| 5 | VFX | `vfx`, `core/look-rules.md` | One finished sample move, then the rest | Every input fires its effect, dash and dodge too; first use in a session is not late; no leftover parts |
| 6 | Skins | Below | Per skin: preview, then look in Play | Attributes set; base colour leaks nowhere; wardrobe lists the hero |
| 7 | Port to all places | Below | Go-ahead to port | `tools/port_check.py` clean, and a Play test in each place |

Remotes, DataStores or purchases touched at any stage: also load `roblox-security`.

## Gate rules
- Show one finished thing per gate and ask one question. No next stage until the answer is in the product log.
- Before replacing a look the owner has seen, back it up to `ServerStorage.RookeryRemoved` with the date. Owners do ask for the old one.
- A numeric pass is not a look pass: Kord's Club1/2 passed QC and the owner still rejected it.
- A correction goes into `design/product-log/<hero>.md` the same session. It becomes a rule in a skill's `core/` only after it holds on a second hero.
- "Looks good" on one part does not approve the parts the owner did not mention. List those as pending.

## Core mechanic first (stage 1)
Ask which input is the hero's core mechanic before proposing a key layout. Zaan's default layout was rejected because
his main attack is a held beam, not a spammable click.

## Skins (stage 6)
Order per skin: spec (name, rarity, palette, animation variants) -> Blender model and painted textures -> preview gate
-> FBX -> owner imports and uploads the `*_emit.png` maps -> `design/skins/assemble_<skin>.luau` -> emissive masks
-> FX theme -> Play check -> look gate -> product log.
- Names, palettes and variants for Fenn and Zaan are decided in `design/skins/fenn-zaan-skins-plan.md`. Do not re-ask.
- Epic and Legendary skins get their own FX module and must match the Dawn and Ember Legendary effects.
- New hero: add it to `HERO_ORDER` in HeroSpawner, and check the hero lists in SkinSpinClient and ForgeData.

## Port (stage 7)
1. Ask which places, unless the hero's handoff already lists them. Some content stays in one place (Fenn's quest is FrostZone only).
2. Back up every script to be replaced, in each place.
3. Merge with `tools/port_merge.py`, then run `tools/port_check.py` before pushing. A merge can drop place-only lines and still report 0 conflicts. Both tools hard-code the November 2026 port (file list, places, merge anchor): update those first, or the check passes without checking the new files.
4. Play-test each place with `studio-verify`: spawn, every input, damage, console.
5. Never save or publish. List each unsaved place for the owner.

## Who does what
- Main: concepts, specs, posing, judging looks. `studio-builder` (Sonnet): one build or effect per agent (`vfx/core/subagent-budget.md`).
  `studio-verify` (Haiku): every capture and Play check.
- The owner: Blender and Studio imports, texture uploads, saving places, every gate.

## End of a stage
Update the hero's handoff and product log, then report:
- **Stage:** number, passed or pending, and the owner's words if they approved.
- **Verified / Not verified:** checks that ran, and what still needs the owner.
- **Unsaved places:** names.
- **Next gate:** one line.
