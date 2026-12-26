# Roblox runtime

## Playback

- Load tracks once per character on the `Animator` inside the Humanoid
  (`Animator:LoadAnimation`); keep them in a table keyed by the spec `anim`.
- Priorities: locomotion `Movement`, idle `Idle`, attacks / dodge / block `Action`,
  hit reactions and stagger `Action2`, super / finisher `Action3`.
- `track:Play(fadeTime, weight, speed)`: fade 0.05–0.08 s into attacks (snappy), 0.15–0.2 s
  out of recovery into locomotion.
- `track:GetMarkerReachedSignal(name)` for cosmetic feedback only. Disconnect on stop.
- Clean up tracks and connections when the character is removed.

## Procedural locomotion layer

The current animators (`RookAnimator`, `MobAnimator`) write joint poses in code. Before
layering, read how they write joints. While an `Action` track plays, the procedural layer
must either stand down on the upper-body joints or compose on top of the track; otherwise
it overwrites the attack. Verify the update order with `roblox-docs` before relying on it.

## Hit-stop

On a confirmed hit (server event back to the client), set `AdjustSpeed(0)` on the attacker's
current track and on the victim's reaction track, restore after `hitstop`. Add a tiny
camera kick (0.1–0.3 studs) for heavies. Never pause anything on the server.

## Server timeline (authoritative)

1. Remote arrives: validate type, state (not staggered, not mid-move unless inside
   `comboFrom` / `dodgeCancelFrom`), stamina, cooldown, rate.
2. Spend stamina, mark state, start the move clock.
3. During `startup`: apply `step` and `track` (turn limit).
4. At `startup`: sweep the hitbox each heartbeat for `active` seconds
   (`GetPartBoundsInBox` with `OverlapParams` limited to `workspace.Mobs`); one hit per
   target per move.
5. On hit: damage, poise damage, stagger if poise breaks, tell clients (hit-stop, VFX).
6. After `recovery`: clear state.

The client starts the animation immediately when the player presses (prediction) and never
reports hits. Latency shifts the server window by the player's ping; that's accepted.

## Dodge / block / parry on the server

- Dodge: i-frame interval from the spec; incoming damage inside it is ignored.
- Block: while held, frontal hits deal stamina instead of health; at 0 stamina → guard break
  (stagger the blocker).
- Parry: if a hit lands within the parry window after the press, cancel it, stagger the
  attacker, and open a riposte window.
