---
name: redesign
description: Use when the owner wants something to look or feel better in any project (web app, desktop app, game UI, animation, VFX) - "looks unprofessional", "make it clean / modern / sleek", "redesign", "polish the UI", "looks too roblox", "make it smoother", "make it look like <game/app>", a new screen or visual style. Turns taste words into references and concrete changes before building, then reviews once.
---

# Redesign

Adjectives ("clean", "sleek", "less roblox") do not converge. References and
concrete deltas do.

## 1. Intake
Need: **reference** (2-3 screenshots, URLs, apps or games), **deltas** (3
concrete changes), **keep** (what is already right), **scope** (which screens,
states or moves).
- Missing references or deltas: ask once with AskUserQuestion. Offer options
  derived from the current screen (e.g. "denser tables", "one accent colour",
  "bigger type scale", "snappier 150 ms transitions"), recommended first.
- Big or vague redesign: offer 3 short directions (or quick mockups) and let the
  owner pick before building.

## 2. Load the project's standard
- Web/desktop UI: `design-taste-frontend` for art direction and
  `emil-design-eng` for motion, when the project has them.
- Roblox combat, animation or VFX: the project's `combat-animation` skill and
  its guidelines file.
- Otherwise follow the project's existing theme/tokens. No new design system
  unless asked.

## 3. Build
- Order: tokens/theme (colour, type, spacing, radius) -> components -> motion.
- Keep behaviour and data identical unless the owner asked otherwise.
- Web: check at 375 px and desktop width; no horizontal scroll.

## 4. Review once
- One scaled screenshot per changed screen at the end; before/after if cheap.
- Check each requested delta: done, or say why not.

## Report
- **Deltas:** each requested change - done / partly / not, one line each.
- **Changed:** files.
- **Verified:** widths, screens and states checked.
- **Not verified:** states you could not reach (logged out, empty data, device).
