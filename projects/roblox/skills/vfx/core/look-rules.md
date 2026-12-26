# VFX look rules (newest owner verdict wins)

A correction about one character goes in `design/product-log/<character>.md`. It becomes a rule here only after it
holds on two heroes.

## Look (owner, 2026-12-16)
- Anime cel: painted shapes, dark outline, 2 to 4 colours.
- The main shape of every showcase effect is a painted flipbook, trail or ribbon texture (or a painted mesh). Plain
  parts are only for debris. `FxTextures` load in TestLab (all 23, 2026-12-16).
- Each hero uses their own 3 effect shapes from `design/identity-sheet.md`.
- Cores take the hero's hot colour, not white. White only as a small highlight.
- Shapes have body: tapered, with a readable thick middle. Neither chunky white blocks nor bare sticks.
- Ink is a thin edge or rim, never a full-width black slab.
- Stages overlap and ease in and out; small particles and a soft short light support the main shape.
- Ice is opaque glacier teal to frost white (#0B4F63, #1F7F96, #D9ECF2), Transparency 0-0.1, never Material Glass, Ice
  or Glacier, never pale glassy blue. Use SmoothPlastic or painted textures; glow only on edges and impacts.
- Every input of a skinned hero (dash and dodge too) plays the skin's effect; no base colour leaks through.
- Mesh effects: `PreloadAsync` alone is not enough, the first draw is still ~0.35 s late. Draw tiny copies early (in front of
  the camera at load, inside the weapon during the wind-up; `warmSet` in `KordMoltenFx`). Test the FIRST use in a session.

## Order of work
1. 3 rough concepts (effects: one painted key frame at the impact).
2. The owner picks one or mixes.
3. Finish one sample move completely, check it against the picked concept.
4. Only then the rest.

## Review before the owner sees it
- Haiku (`studio-verify`) only records. A capture where the hero, the target or the effect is not visible is rejected.
- The main model judges a 12-frame strip beside the reference and Ember Cast3.
- Pass: can you tell which hero it is, does it grow out of the body or weapon, is it at least as good as Ember Cast3?
- `python -I tools/vfx_score.py compare <our seq> <ref metrics.json>` only warns. Never change the look to raise a score.

## Capture and references
- Library: `design/vfx-refs/<pack>/<effect>/` (`strip.jpg` to look at, `metrics.json` for the score); pack notes in
  `<pack>/README.md`. Benchmark only: never trace, copy or upload reference frames or textures.
- Our frames: `design/vfx-refs/ours/<hero>_<move>/seq/`, 10 fps, starting just before the cast, plain background,
  effect filling about half the frame. Stage: `tools/qc_stage.luau`; recipe in the studio-mcp skill.
- Swing hits need a raised 3/4 camera (see `swing-driven-light-hits.md`). Flashes under 0.15 s can be missed at 10 fps.

- **Big hero, gameplay camera:** his back hides contact effects sized on paper. Move them to the weapon side and up, enlarge, and check on the camera behind him. Escalate a combo by shape count; the finisher stays clearly largest. (Kord Club1/2, Horn1-3, 2026-12-22)

- A held effect (block, stance) needs a small Neon core (Kord Block: 0.16 studs), or it vanishes in the dark. Test held effects in the dark.
- Judge full frames: `tools/strip.sh` cuts the top 60 px by default. Pass `CROP=W:H:0:0`.

- Beam textures (2026-12-24): a Roblox Beam draws the picture's x ACROSS its width and y ALONG it. Paint or rotate rope, chain and cable strips standing (128x512); in Stretch mode TextureLength = number of repeats.
- Flat sheets seen edge-on look like spikes: fade them out below about 0.18 facing (not floor sheets).
