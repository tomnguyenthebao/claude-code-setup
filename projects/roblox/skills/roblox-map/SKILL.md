---
name: roblox-map
description: Use in Operation Core when building, moving or fixing map geometry in Studio — terrain, parts, ported builder scripts, story-place rooms, spawns and checkpoints. Holds each place's layout facts and the build habits that avoid freezes and lost work. Load studio-mcp too.
---

# Map building for Operation Core

## Places and their layout
- **TheCore** `90891703351810`: the Rookery. Everything in the base goes through `Rookery.Origin` (see studio-mcp).
- **FrostZone** `104487651751525`: Chapter 2 open map, 1600 studs, centred on (0,0). Terrain comes from `ServerStorage.FrostGen` (zones are angular sectors; plateau r 128, top ~y 54).
  - The Rinneforge is the cathedral from `FrozenCathedral.lua`, built at `CFrame.new(0,53,0) * CFrame.Angles(0, rad(36), 0)`; its portal (+Z local) faces the outpost and station (angle 54°).
  - Gate quest props live in `Workspace.Gate`; the door is `Rinneforge.Door` (LookVector points into the building). Parts that swing with it carry the `GateDoor` attribute.
  - `RinneforgeStairs` (4) climb the mesa; their tops were joined to the plateau with terrain fills.
- **FrostZone-Story** `119000189996449`: the castle `Workspace.FrostStory_Castle` (imported FBX), running along +Z.
  - Rooms: nave z 0–160, warden hall 160–260, vent 260–290, lever room 290–380, floes 380–520, climb 520–535, corridor 535–655 at y 70, boss arena centred (0, 69.85, 711.9) r 55.
  - Lower floors' tops are y 19.85; the corridor and arena are at y 69.85.
  - Respawn points per story step are in `Story.Config.Checkpoints`.

## Build habits
- Big builds (ported builders, thousands of parts): run them inside `task.spawn` from `execute_luau`, `task.wait()` every ~1500 parts, set a workspace attribute for progress, then poll it in a second call. One long blocking call times out or freezes Studio.
- Transform a ported builder at creation: apply the placement CFrame inside its part factory (`p.CFrame = X * cf`). Strip what the place already has: Lighting, spawns, ground discs, snowfall.
- Don't move welded anchored assemblies part by part. Use `PivotTo`; to tween a model, tween a `CFrameValue` and `PivotTo` on change.
- Terrain: use `FillBlock`, `FillCylinder` or `FillWedge`, then add an Air block above to keep the walking surface level. Raycasts in the same frame still see the old terrain, so `task.wait()` before you check.
- Decor (crystals, icicles, trims, glow) is `CanCollide = false`, `CanQuery = false`, `CastShadow = false`. Walking surfaces stay solid. Check doorways with a raycast down the path.
- Replacing blockout pieces: hide them (`Transparency 1`, collide/query off) and mark them `Replaced`, rather than deleting. Only delete when the owner says so.
- Hittable props (levers, machines, bosses) are models in `workspace.Mobs` with a Humanoid and a HumanoidRootPart, anchored, with `NoKnock` (and `NoCore` for props).

## Look
- Rookery: low rusty light, Neon at 55%, Metal (not CorrodedMetal), no flags or banners. The Proving Ground and the Pit are bright.
- Frost places: Ice, Glacier and Slate surfaces; glow in cyan `110,225,255`; Ember's energy in orange `255,120,40`. Use `ServerStorage.IceKit` (`spike`, `aura`, `frost`, `dressWarden`) for icy characters and props.

## Verify
- Screenshot with explicit camera and look-at points, then set the Edit camera back to `Fixed`.
- Walk-test in Play: pivot the character room to room and raycast down for the floor under it; read the console.
