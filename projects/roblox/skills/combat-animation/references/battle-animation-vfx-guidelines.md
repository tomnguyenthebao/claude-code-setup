# Roblox battle animation and VFX guidelines (owner's standard, 2026-11-18)

Mandatory for every combat animation, ability and effect in Operation Core. The goal is not motion that is merely
correct: every action must feel powerful, readable, intentional and exciting from the normal gameplay camera.
This sits on top of the standard in SKILL.md; where the two differ, the stricter rule wins.

## Non-negotiable quality bar

An animation or effect is not done until all of these pass:

- The action is readable in a single frozen frame.
- The player can tell who is attacking, where the attack is going, and when it lands.
- The body visibly commits to the action.
- It has anticipation, acceleration, impact, follow-through and recovery.
- The silhouette is clear and asymmetric in the most important pose.
- It does not look like a default Roblox pose with one arm moved.
- The effect supports the action instead of covering it.
- The impact is the visual peak, not the start or the end of the effect.
- The effect fades quickly once its job is done.
- It stays readable at the intended gameplay camera distance.

If any check fails, revise before presenting the result.

## Animation hierarchy (centre outward)

1. Root motion, hips, pelvis, centre of mass.
2. Spine, chest, shoulders, torso rotation.
3. Legs, feet, contacts, balance, weight transfer.
4. Arms, elbows, wrists, hands, weapons, tools.
5. Head, neck, eyes, look direction.
6. Secondary motion: cloth, hair, weapon recoil, accessories, particles, settle.

An attack is a whole-body event, never "the arm moves": hips rotate or shift first; the torso coils, leans,
compresses or extends; the legs set balance, push off, plant or recover; the arm or weapon arrives after the body
has made the force; the head follows or counter-rotates; secondary elements settle after the primary action.

## Required motion stages

Every attack, cast, dash, block, landing or ability has all five:

1. **Anticipation**: show something is coming (pull back, coil the torso, crouch, lean back, gather energy, shift
   weight to the rear foot). It communicates intent and power.
2. **Acceleration**: fast, direct, readable. No constant speed, no even key spacing; accelerate sharply; arcs for
   hands, feet, weapons and projectiles; the most important part leads.
3. **Impact**: unmistakable. Hold the strongest silhouette 2-4 frames; brief hit-stop or timing accent; impact pose
   larger than the preparation pose; recoil, compression or a visible reaction; VFX, sound, camera shake and contact
   on the same moment.
4. **Follow-through**: momentum continues; slight overshoot; recoil or rebound; secondary elements keep moving after
   the primary body stops; never stop every part on the same frame.
5. **Recovery**: back to a usable combat, idle or movement pose; balanced; no snap to neutral; settle naturally;
   never block the next action.

## Timing (starting ranges, adjust for weapon size, scale, rarity, pacing, camera distance)

| Action type | Anticipation | Impact hold | Follow-through / recovery |
|---|---:|---:|---:|
| Light jab / quick slash | 60-120 ms | 1-2 frames | 150-300 ms |
| Medium attack | 120-200 ms | 2-3 frames | 250-500 ms |
| Heavy attack / slam | 200-450 ms | 3-5 frames | 500-900 ms |
| Ability cast | 250-800 ms | 2-5 frames | 500-1200 ms |
| Projectile launch | 100-600 ms charge | 1-3 frames | 200-600 ms |
| Projectile impact | 0-100 ms pre-impact | 2-5 frames | 300-800 ms |

## Pose rules

Every major pose has a clear silhouette, asymmetry, weight distribution, a readable line of action, intentional
negative space, clear contact points, and no stiff or symmetric "T-pose" energy.

Avoid: both arms moving identically; a perfectly vertical spine during action; feet sliding without reason; all
joints starting and ending together; equal spacing between keys; linear interpolation for final primary motion;
a weapon or limb moving in a straight line where an arc reads better.

## Easing

Primary motion is never linear by default: slow-in before a major action, fast acceleration into the strike or
release, a brief hold or overshoot at impact, settle and decay in recovery, and offset curves between body parts.
For Roblox animation easing, CubicV2 is the default for polished body motion and Constant only for deliberate snappy
accents ("In" = slow start, fast end; "Out" = fast start, slow end). Elastic and Bounce only when the style truly
calls for springiness.

In this project: baked Blender clips use Bezier keys (`finish()` in the moves file), and procedural motion
(projectile paths, VFX tweens, the aim layer) uses explicit easing curves or time-warps, never plain lerps.

## VFX layering (never one emitter)

- **Core**: the main readable shape, one of the hero's own effect shapes (`design/identity-sheet.md`). Clear silhouette, readable from gameplay distance.
- **Accent**: small, fast, high-contrast details (sparks, embers, shards, glints, debris, small flashes). They add
  energy and never replace the main shape.
- **Atmosphere**: larger, softer support (smoke, dust, glow, heat haze, fog, ambient particles). Mood and scale,
  never hiding the core action.
- **Ground**: only when the action touches the ground (crater, scorch, cracks, dust ring, rock debris, ground
  shockwave). Kept separate from terrain editing and damage logic.

## Effect timing (staged, not simultaneous)

- **Launch / cast**: a charge or anticipation effect first, building inward or upward; a short directional burst at
  release; visible recoil or caster reaction; the launch is never brighter than the impact unless the launch is the
  payoff.
- **Projectile flight**: tapered trail; directional and readable; bright core plus softer outer trail; occasional
  detached particles, not a constant wall; the trail shows direction and speed and never implies a bigger hitbox.
- **Impact**: the brightest, largest, most saturated moment; main flash exactly at contact; debris, sparks, smoke and
  ground effects a few frames later; fades fast; short hit-stop, camera shake, sound transient and recoil.
- **Dissipation**: clear the noise quickly; smoke, embers and light fade; nothing large lingers; the next action is
  immediately visible.

## Particle rules

Set ParticleEmitter properties on purpose: `Lifetime` (seconds visible), `Speed` (studs/s), `SpreadAngle` (X/Y cone),
`Drag` (lose speed fast), `Acceleration` (rising smoke, falling debris), `Rate` for continuous effects and `:Emit()`
bursts for impacts. No very long lifetimes on combat impacts.

- Punchy impact: short lifetime, high initial speed, strong drag, directional spread, limited burst count, fast fade.
- Atmosphere: longer lifetime, lower speed, softer spread, lower opacity, gradual fade.

## Camera and game feel

For every major hit or ability, check: camera shake, hit-stop, screen flash, sound, damage-number timing, the target's
hit reaction, the attacker's recoil, particle direction, screen-space readability, and whether the player can still
read the next action. Good feel rescues a weak animation; a strong animation feels weak without sound, reaction,
shake or visual punctuation.

## Battlegrounds-grade feel (owner's reference, 2026-11-18)

Reference: `refs/instagram/4137495474_DeNQy0gPHIo.mp4` (Roblox battlegrounds PvP, R6, top-down camera). Frame-by-frame
study showed three things our clips lacked. All three are now mandatory for every hero and enemy move.

### Fix 1 - the target sells every hit

A hit is half the attacker's animation and half the victim's. The victim must react visibly, from the hit's direction,
within one frame of contact.

- **Shared hit-stop**: freeze the victim's pose for the same window as the attacker's (light 0.05 s, heavy 0.09 s,
  finisher 0.15 s). Set `HitStop` on both characters; both animators honour it.
- **Directional reaction clip**, never one generic flinch: at least `HitFront`, `HitLeft`, `HitRight` (light, 8-10 f)
  and `HitHeavy` (12-16 f). Pick by the hit direction in the victim's root space.
  - Frame 0-2: snap. Head whips 25-45 deg away from the hit, chest caves 15-25 deg, the arm on the struck side flies
    out, the hips push back. The snap is faster than anything else in the clip (1-2 frames, Constant or steep Out).
  - Frame 3-6: overshoot back past neutral by ~20 %, head lags the chest by 2-3 frames.
  - Frame 7+: settle on a damped curve into a guarded stance. Never snap back to idle.
- **Push per hit**: every connected hit moves the victim 1.0-2.5 studs along the hit direction over 0.10-0.15 s
  (eased Out), and the attacker's code step follows so the pair travel together through a combo. Push stays on the
  server; it is velocity, not an animation root offset.
- **Finisher / heavy**: launch (up + away), the body tumbles (angular velocity or a `Tumble` clip), then a ground
  slide of 4-10 studs with a dust trail and 3-6 rock chunks, then a get-up clip. Stunned until get-up ends.
- **Contact flash on the victim**: white fill ~0.06 s, with the attacker's effect at the exact contact point (not the
  root). Damage number pops on the hit-stop release, not on contact.
- **Poise still rules**: unbroken poise = shared hit-stop + light reaction layered over the current action (weight
  0.5-0.7) + small push. Broken poise = full reaction clip + full push. Never skip the reaction entirely.

### Fix 2 - the head is alive

The head is the most watched part of the character. It never moves as a rigid part of the torso.

- **Lead into attacks**: the head turns to the target 2-4 frames before the hips start the strike (anticipation of
  the eyes). During windup the head stays locked on the target while the torso coils away (counter-rotation 10-30 deg).
- **Lag on impacts and turns**: after the torso's fastest frame, the head arrives 2-3 frames later and overshoots
  5-12 deg, then settles in 4-8 frames. Peak neck velocity must not share a frame with peak torso velocity.
- **Whip on being hit**: see Fix 1; the head is the first and largest part of the reaction.
- **Idles and holds breathe**: no neck curve flat for more than ~8 frames. Add 1-3 deg drift, a small look-around, or
  a tracking turn toward the nearest enemy.
- **Runtime look layer**: after the clip pose, a client layer adds a look-at toward the current target (yaw up to
  60 deg, pitch up to 30 deg), weighted down to 0.2 during the active frames of a strike so the clip's own snap wins,
  and driven through a critically damped spring (half-life 0.06-0.08 s) so it lags and overshoots naturally.
- **Measured check** (baked data, head orientation in root space = root x neck, not the local neck joint): on
  attacks the head's fastest frame is 1-4 frames *before* the torso's (lead); on hit reactions it is 1-3 frames
  *after* (whip lag) and the head settles 2+ frames after the torso. `head_follow()` in `motor_rig.py` does this
  pass for every clip; `finish()` calls it.

### Fix 3 - effects flow, they don't pop

Effects follow the motion path for its whole life, not only the impact frame. There is no shared layer recipe: each
hero uses **3 effect shapes of their own** from `design/identity-sheet.md`, and no other hero may use them. Which of
the three a move uses, and how many, is a design choice for that move.

- **Wind-up**: the effect starts in late anticipation and grows out of the body or weapon.
- **Hit**: the peak is exactly on the contact frame.
- **Hold**: it follows the swing through the end of follow-through; a heavy may leave it in the world 0.3-0.5 s,
  drifting slightly along the swing direction.
- **Fade**: ramp opacity/size in over 1-3 frames and out over 4-12 frames (NumberSequence keys, never 0-to-1 steps).
  Nothing appears or disappears in a single frame except the contact flash.
- The character stays visible through every effect.

### Showcase tier - heavy hits, finishers, supers (owner, 2026-11-18)

Quality bar: the flashiest top Roblox anime action games. Homage only: our own shapes and colours, no copied effects,
names or icons. Light hits never use this tier. The main shape is a painted flipbook, trail or ribbon texture built on
the hero's own shapes; plain parts only as debris.

Timing from the contact frame f0:

| When | What |
|---|---|
| f0 | Main shape at its brightest and largest; camera shake >= 0.5 and an FOV punch-in of 4-8 deg easing back over ~0.25 s |
| f0-f15 | The shape expands or travels, then breaks up |
| f2-f6 | Ground response and debris, only if the action touches the ground (stay ~1 s, fade 0.6 s) |
| f5+ | Residue (dust, steam, embers as fits the hero), gone by ~1.2 s |
| f0-1.6 s | Victim launches up and away, tumbles, lands, skids 4-10 studs, get-up |

At most one showcase impact per attacker every 0.1 s (a slam that hits five mobs plays one big set plus small
per-target hits). The hero must stay readable through the flash: flash <= 0.12 s, nothing opaque covers the body for
more than 2 frames.

## Review process (before calling anything finished)

1. Inspect from front, side, 3/4 and the gameplay camera (contact sheets in Blender; numbers or one capture in Studio).
2. Freeze the most important pose: is the action readable in one frame?
3. Do the hips and torso lead?
4. Do arms, hands, feet and head overlap rather than move together?
5. Does the impact have a clear hold, recoil or overshoot?
6. Does the VFX peak exactly on the contact frame?
7. Do the effects fade quickly without hiding gameplay?
8. Is the character balanced and controllable?
9. Does it fit the game's style, pacing and camera distance?
10. Does the target react from the hit direction, share the hit-stop and get pushed (Fix 1)?
11. Does the head lead into the strike, lag and overshoot after it, and pass the measured neck check (Fix 2)?
12. Does the effect follow the whole swing, use only this hero's shapes, and fade in and out (Fix 3)?
13. Look review (owner, 2026-12-16): the main model judges a 12-frame strip beside the reference and Ember Cast3, per
    `.claude/skills/vfx/core/look-rules.md`. `tools/vfx_score.py` only warns.
14. List concrete flaws and revise them before calling it complete.

## Revision prompts

- **Too small and weak**: rotate hips and torso more; clearer weight shift; bigger action silhouette; stronger
  anticipation pose; hold the impact 2-3 frames; add recoil and follow-through; offset head, arms and hands behind
  the torso; fast acceleration into the impact instead of even spacing.
- **Looks like an old Roblox animation**: don't add random keys; fix body hierarchy, weight transfer, asymmetry,
  arcs, silhouette readability, timing contrast, secondary motion and impact staging.
- **Projectile feels insignificant**: rebuild in stages: visible charge-up; directional launch burst; tapered core
  trail plus a soft outer trail; impact flash much larger than the projectile but quick to fade; sparks, debris, smoke
  and ground effects after the flash; hit-stop, shake and sound at contact; test at the real camera distance.
- **Noisy but not impactful**: fewer particles, shorter lifetimes; one dominant core shape; a few high-contrast
  accents; one large short-lived flash or shockwave; a clean fade; no layer hides the character or target.

## Final delivery format (report this for every animation or effect)

1. Action intent
2. Target game feel
3. Anticipation timing
4. Main action timing
5. Impact timing
6. Follow-through timing
7. Recovery timing
8. Primary silhouette
9. Weight-transfer plan
10. VFX layers (core / accent / atmosphere / ground) and which of the hero's own shapes are used
11. VFX peak frame
12. Camera readability test result (including the target reaction and the measured neck check)
13. Remaining weaknesses
14. Recommended next revision

Never present an animation or effect as finished until it passes the readability, weight, timing, silhouette and
impact checks above.
