# Review and test (Kord, 2026-12-23)
- The owner reviews moves from recorded films sent in chat, not by playing TestLab. Film every move from the game camera and the side, with its name on screen, plus a dark take.
- Look at a contact sheet for framing before sending: the whole effect must stay on screen.
- Cloned dummies start in `FallingDown` with floor = Air, and moves that skip airborne targets then do no damage. Call `Humanoid:ChangeState(GettingUp)` and wait for a real floor before testing.

- Skin with bigger pads, helmet or horns than the base hero: its carried weapon needs its own rest point. Before review, test weapon parts against torso, head and upper arm (`GetPartsInPart`, clones with PreciseConvexDecomposition) in idle, walk, run and air, with the head turned 43 degrees left and right.
