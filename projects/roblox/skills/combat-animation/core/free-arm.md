# Free arm in weapon swings (Kord F1 combo, 2026-12-22; owner has not judged the fix yet)

Owner: "left arm just be moving so randomly".
- Give the arm without the weapon one job per swing: guard at the ribs, counterweight, or grip.
- At most one direction change per swing. In a chain, each swing starts where the arm ended.
- Check the hand path in the chest frame, not the world frame: body rotation hides or fakes arm motion.
- Example: `GUARD_ARM` / `guard_arm()` in `blender/anims/kord_f1_moves.py` (Club1 guard, Club2 opens left once, Club3 two-hand grip).
