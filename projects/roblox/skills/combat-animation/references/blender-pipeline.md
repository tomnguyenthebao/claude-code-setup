# Blender pipeline

Two routes. Pick by rig:

| Rig | Route |
|---|---|
| Hero rigs played by `RookAnimator` (Rook and the other jointed R6 heroes) | **Baked joints** (below). No FBX, no publishing. |
| Standard R15/R6 rigs played by an `Animator` (some mobs, NPCs) | FBX → Animation Editor import → owner publishes (end of file). |

Blender MCP drives the owner's live Blender (5.3). Every `execute_blender_code` call starts with
an empty namespace, so each call execs the scripts first:

```python
S = r"<projects>/RobloxPlugins\.claude\skills\combat-animation\scripts"
exec(open(S + r"\motor_rig.py").read()); exec(open(S + r"\contact_sheet.py").read())
exec(open(r"<projects>/RobloxPlugins\blender\anims\rook_moves.py").read())
```

Blender 5 actions are layered: use `motor_rig._fcurves(action)`, never `action.fcurves`.

## Baked-joints route

Files: rig JSON `blender/rigs/<hero>_rig.json`, poses `blender/anims/<hero>_moves.py`,
scene `blender/rook_anims.blend`, baked output `blender/baked/<Action>.luau`.

1. **Rig export** (once per hero): in Studio, dump the hero model's Motor6Ds (name, Part0, Part1,
   C0, C1) and the parts they join (size, CFrame relative to HumanoidRootPart, colour,
   transparency, and `owner` = the joint part a welded part rides on). Save as the rig JSON.
2. **Build**: `build_rig(json, "Rook")` makes an armature (one bone per joint, named after Part1)
   with a proxy box per part. `check_rest("Rook")` must print `max rest error 0.00000`.
   Rig faces -Y, Z up; Roblox <-> Blender axes via `M` in `motor_rig.py`.
3. **Pose**: write each move as a function in the moves file: `start(action, frames)`, then
   full-pose keys `K(frame, Torso=..., Left_Arm=...)` (unlisted bones go to the guard) and
   foot targets `F(frame, L=(x, y[, z]), R=...)`. Conventions are in `motor_rig.py`'s header.
4. **Legs**: never key leg angles. `plant()` (called by `finish()`) solves both legs on every
   frame so each sole sits exactly on its target. Blender IK is not used: R6 hips pivot at the
   torso edge, and IK rolls the leg blocks. Lift a foot by giving its target z > 0.
5. **Review**: blocking with `set_interp(..., "CONSTANT")`, then `contact_sheet()` (front +
   side, 200 px). Then `finish()` (Bezier + plant) and review again.
6. **Bake**: `bake("Rook", action, r"...\blender\baked\<Action>.luau")` writes one table entry:
   per joint key (`root, neck, rs, ls, rh, lh, re, le, rk, lk`) a flat list of quaternions per
   frame (root also has xyz). Save the .blend.
7. **Into Studio** without pasting data through chat: serve `blender/baked` on the allowlisted
   port (`python -I -m http.server 8765 --bind 127.0.0.1 --directory blender/baked`, in the
   background with a timeout), then `HttpService:GetAsync("http://127.0.0.1:8765/<Action>.luau")`
   in Edit and rebuild `ReplicatedStorage.Combat.RookAnims` from all clips. The export
   receiver uses the same port, so don't run both at once.
8. **Play**: `RookAnimator` wraps every clip in `RookAnims` as `BAKED[name]`
   (`{duration, pose, ownsLegs = true, raw = true}`); the server triggers it with
   `act(char, name)` like any other action. Test on `Workspace.LabRigs.Rook` in Play
   (Server): set `AnimHold` (0..1 progress) to pin a frame, `AnimSpeed` for slow motion.
9. **Verify** on the Client datamodel by reading part positions in HumanoidRootPart space
   (forward is -Z, right is +X) — cheaper and more reliable than screenshots. Screenshot only
   for a final look, and check which side the camera is on (the stand faces +Z world).

## Gauntlet model

Model in Blender at Roblox scale, export as mesh FBX, the owner imports it with the 3D importer,
then weld it to `Left/Right Arm Lower`. Follow `roblox-3d-model` for export and post-import fixes.

## FBX route (standard rigs only)

- Build the armature from the same rig JSON; bone names must match part names.
- Export: Path Mode Copy, embed textures, Apply Scalings FBX Units Scale, Add Leaf Bones off,
  Bake Animation on, NLA Strips / All Actions / Force Start-End Keying off, Simplify 0.
- Owner: Animation Editor → ⋯ → Import → From FBX Animation, then publish (must be owned by
  the place owner or group). I add `KeyframeMarker`s by script after import (FBX has none).
- Do a 1-second round-trip test before animating a whole set.
