# Swing-driven light hits (owner, 2026-12-11; Kord Club1/2 v3 approved "feels good")

Owner rejected Club1/2 v2 as "not smooth, effects look placed there". The fix that passed:
- Trail = two NON-FaceCamera Trails on the weapon head, attachments along the haft axis (core span ~1.8 studs, life
  ~0.24 s, WidthScale 1 -> 0.15). It is the real swing path. Never build a fixed world arc from the root at swing start.
- Ink outline on a Trail = a thin band at the tip edge only (life shorter than the core). A full-width ink trail reads
  as a black slab.
- Impact direction = the head's FASTEST frame before contact (track RenderStepped from swing start). The hit cue arrives
  in hit-stop/recoil, so "last 2-3 frames" points backwards.
- Star spikes stretched along that direction (long ones within ~25 deg), chips and a smoke-particle dust spurt thrown
  along it, camera nudge along it (0.25 studs, 0.04 s out, 0.12 s back) instead of a random shake.
- Flat Part/sphere puffs with a Highlight outline read as "cookies": use a ParticleEmitter spurt.
- Chain combo swings: each light ends in the next swing's wind-up pose (no return to guard); contact f10 for a brawler light.
- QC capture: a level side cam sees a horizontal ribbon edge-on. Use a raised 3/4 gameplay cam (e.g. 10 right, 4 back,
  5 up, FOV 60) and check viewport overlap numerically before recording.
