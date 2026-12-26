---
name: redesign
description: Use when the owner wants something to look or feel better in any project (web app, desktop app, game UI, animation, VFX) - "looks unprofessional", "make it clean / modern / sleek", "redesign", "polish the UI", "looks too roblox", "make it smoother", "make it look like <game/app>", a new screen or visual style. Shows 3 different directions to pick from, builds the pick, reviews once, and saves the owner's taste per project.
---

# Redesign

Adjectives ("clean", "sleek", "less roblox") do not converge. References and
concrete deltas do.

The owner reacts to visuals; they do not specify them. Never ask them to describe
a style or supply references. Finding references and proposing a look is your job.

## 1. Intake
- Read `docs/taste.md` in the project if it exists. Do not re-ask what it answers.
- Need facts, not style: **audience**, **main action** (what a user should do),
  **feeling** (how it should come across), **keep** (what is already right),
  **scope** (which screens, states or moves).
- Infer these from the project first. Ask once with AskUserQuestion only for what
  is still unknown, with concrete options, recommended first.
- Use any reference or change the owner does give.

## 1b. Directions
- Small or exact request ("less rounded", "make it 150 ms"): skip this step.
- Otherwise show **3 directions** on one real screen, state or move, with real
  content, before building the rest. Visible mockups, not descriptions; for
  animation/VFX, 3 short variants of one move.
- They must differ in at least two of: layout, type, density, imagery, motion,
  mood. The same layout in three colours is one direction.
- Base each on a real reference you found, and name it. All three respect
  `docs/taste.md`; if it already settles the look, show 1 and say why.
- Each must already pass the baseline in step 3.
- Say which you would pick and why, tied to the audience. Then stop and wait for
  the pick. Mixes ("2 with the top of 1") are normal; do not ask for reasons.
- None fit: ask which is least wrong, then do one new round from that.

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
- Baseline, never a taste question: readable contrast and text size, consistent
  spacing, one clear main action, smooth motion, complete states.
- Web: check at 375 px and desktop width; no horizontal scroll.

## 4. Review once
- One scaled screenshot per changed screen at the end; before/after if cheap.
- Check the build against the picked direction and each requested delta: done, or
  say why not.

## 5. Save taste
After a pick or a visual correction, update `docs/taste.md` (standing approval;
create it if missing). Under 40 lines, no personal data. Sections: **Audience and
feeling**, **Picked**, **Rejected**, **Rules**. One dated line each, in concrete
terms ("rejected: heavy drop shadows, looked cheap"). Replace lines the owner
reverses. Only record what they actually said or picked, not your guesses.

## Report
- **Deltas:** each requested change - done / partly / not, one line each.
- **Changed:** files, including `docs/taste.md`.
- **Verified:** widths, screens and states checked.
- **Not verified:** states you could not reach (logged out, empty data, device).
