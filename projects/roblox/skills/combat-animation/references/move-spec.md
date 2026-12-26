# Move spec

One entry per move in `ReplicatedStorage.Combat.<Hero>Kit`. Times are **seconds from the
moment the move starts** (frame / 30). The server uses the timing to run hit windows;
the client uses the same entry plus `markers` for feedback. Keep the existing Kit fields
(`label`, `keyLabel`, `cost`, `cooldown`) so the HUD keeps working.

## Fields

| Field | Used by | Meaning |
|---|---|---|
| `anim` | client | Key into the hero's `Anims` table (asset id filled after publish) |
| `startup` | server + client | Time until the first active frame (impact) |
| `active` | server | Length of the hit window after `startup` |
| `recovery` | server + client | Time after the active window until the move ends |
| `cost` | server | Stamina spent at start; refused if not enough |
| `damage`, `poise` | server | Health and poise damage per hit |
| `hitbox` | server | `{ size = Vector3, offset = CFrame }` relative to HumanoidRootPart |
| `step` | server | Forward studs moved during startup (code-driven, not root motion) |
| `track` | server + client | Max turn rate (deg/s) during startup; 0 after |
| `buffer` | client | How early the next input is accepted before a cancel window |
| `comboFrom` | server + client | Earliest time the next chain hit may start |
| `dodgeCancelFrom` | server + client | Earliest time a dodge may interrupt |
| `hitstop` | client | Freeze length on confirmed hit (attacker + victim tracks) |
| `markers` | client | `{ Name = time }`; must exist in the animation at the same times |
| `charge` | server + client | Hold moves only: `{ min, max, damageMul, poiseMul }` |

Total length = `startup + active + recovery`. The published animation must be the same
length (±1 frame); the review script checks this.

## Worked example (Rook light chain, starting values)

```lua
Light = {
	label = "Gauntlet String", keyLabel = "LMB", cost = 12, cooldown = 0,
	chain = {
		{ anim = "Light1", startup = 0.27, active = 0.10, recovery = 0.43,
		  damage = 10, poise = 12, step = 1.5, track = 360, hitstop = 0.05,
		  buffer = 0.20, comboFrom = 0.55, dodgeCancelFrom = 0.45,
		  hitbox = { size = Vector3.new(5, 5, 5), offset = CFrame.new(0, 0, -3) },
		  markers = { Windup = 0.0, Swing = 0.17, Impact = 0.27, Settle = 0.50 } },
		-- Light2: mirrored hook, slightly slower; Light3: overhead hammer-fist finisher,
		-- longer startup (0.40), bigger poise (30), hitstop 0.09, no comboFrom.
	},
},
```

## Key-pose table (deliverable for a normal move)

| Frame | Beat | Body intent | Silhouette / check |
|---|---|---|---|
| 0 | Ready | Guard up, weight 50/50 | Gauntlets frame the face |
| 4 | Anticipation | Pelvis turns back 25°, right shoulder loads | Elbow behind torso line |
| 6 | Load peak | Weight on back foot, knee bent | Clear negative space between arm and body |
| 8 | Strike | Hips snap forward, front foot plants | Arm still bent; motion blur arc |
| 8–11 | Impact | Full extension, shoulder over front knee | Strongest outline of the move |
| 13 | Overshoot | Fist passes target 10–15°, torso follows | No gauntlet through head |
| 18 | Recover | Weight back to centre, guard returning | Feet unchanged since f8 |
| 24 | Ready | Back to guard (or chain pose) | Matches Light2 start pose |

## Signature moves only

Supers, finishers and boss moves get a full plan: beat sheet with intent, frame table
with camera / VFX / sound columns, VFX sync sheet, failure modes and fixes.
