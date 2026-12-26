---
name: studio-mcp
description: Use before any Roblox Studio MCP work in Operation Core — reading or editing scripts, running Luau, building or moving parts, playtesting, or taking screenshots. Covers the safety rules and the token-cheap way to use the tools.
---

# Studio MCP for Operation Core

## Before touching anything
1. `list_roblox_studios`, then confirm `game.PlaceId` is the place the task names: TestLab `114404681346819` (hero, skin and VFX work), TheCore `90891703351810`; story places are in `roblox-map`. The `studio_id` changes on reconnect.
2. `get_studio_state`. Edit-only tools (`multi_edit`, Edit `execute_luau`) fail in Play. If the owner is in Play, say so in one line before stopping it.
3. Read before writing: `script_grep` to find code, then `script_read` with a line range. Read a whole script only when it is short or you need all of it.

## Safety
- No destructive or mass operations without the owner's go-ahead. Never select-all or loop over `workspace:GetDescendants()` to change properties broadly; scope to one model or folder. (A mass unanchor once dropped the whole map.)
- Keep removed things recoverable: move them to `ServerStorage.RookeryRemoved` with a `RemovedFrom` attribute instead of destroying.
- Wrap multi-part edits in `ChangeHistoryService:TryBeginRecording` / `FinishRecording` so one Ctrl+Z undoes them.
- Build big things in chunks (about 1,000 parts, `task.wait()` between). Parent each chunk once; never parent a huge subtree in one go.
- New parts: `Anchored = true` unless they must move. Moving anchored parts by CFrame: do not weld them together (welded anchored parts drag each other).
- `CanQuery = false` only works on parts with `CanCollide = false`. To let projectiles pass something solid, move it out of the shot path instead.
- Never insert Creator Store models with scripts; build parts yourself (mesh ID only if needed).

## Positions
- Use `Rookery.Origin` for everything in the base: `O = workspace.Rookery.Origin.CFrame`, place with `O * CFrame.new(localPos)`, read with `O:PointToObjectSpace`. Mapping right now: world X = 337 + localZ, world Z = -952 - localX.
- Cutscene code (ChapterClient) still uses world coordinates; check them against the real parts when something looks off-centre.

## Playtesting
- `start_stop_play`, wait a few seconds, check with Server/Client `execute_luau`, read `get_console_output`, then stop play.
- In Play, server code can teleport the character and fire remotes; the owner may be moving the character at the same time, so pin positions briefly if a test needs them.
- Studio skips DataStore saves and gives testers extra parts; never treat a Studio session as proof saving works.

## Screenshots
- Capture inside `studio-verify`; the main thread views at most one image per review point, scale 0.5.
- `screen_capture` with camera/look-at points (world coords). Use them to verify visuals, not to explore; prefer reading properties.
- After the last capture of a turn, run `workspace.CurrentCamera.CameraType = Enum.CameraType.Fixed` in Edit (it is left Scriptable, which breaks orbit and the view cube). In Play, set it back to `Custom`.
- To preview a room's lighting preset, set `Lighting` temporarily, capture, then restore the snapshot.

## Token-cheap habits
- One `execute_luau` that returns a compact joined string beats several calls; round numbers; cap list output.
- Report only what changed and what was verified. Don't paste whole scripts back.

## Become a hero in Play (TestLab)
- Start Play, wait for `LocalPlayer.Character`, then from the Client: `game.ReplicatedStorage.Combat.PickHero:FireServer("Kord")` (testers pass in Studio; 1.5 s cooldown; no-op if Hero attr already equals the pick). Wait ~3 s, check `player:GetAttribute("Hero")` on the Server. Verified 2026-12-10.
- Fire moves from the Client: `Combat.Ability:FireServer("Melee", Vector3 offset)` (Kord: aim is a world offset, 24 requests/s cap). Hit targets: models with a Humanoid in `workspace.Mobs` (TrainingDummy exists; no Grunt clone in TestLab).
- `execute_luau` only returns the last `return` value (prints are dropped), and `require` of a ModuleScript there gives a separate instance, so FX debug tables (e.g. KordFxLib `K.stats`) read empty. Measure by observing HeroFx cues, Trail.Enabled and part add/remove instead.

## VFX QC capture (vfx_score)
- Setup: `tools/qc_stage.luau` (SERVER + CLIENT snippets: grey slab at Y=600, QCDummy 4.5 studs ahead, side camera, melee fire line). Play-only, nothing persists in Edit.
- Budget: ONE `video_capture` per agent (second only as a retry). Then `ffmpeg -vf fps=10`, trim 2 frames before the jump vs f001 to ~1.2 s after, renumber from f001, then `python -I tools/vfx_score.py compare <seq> <ref metrics.json>`. Frames come duplicated (~5 fps real); idle motion loops ~1-3% area noise.
