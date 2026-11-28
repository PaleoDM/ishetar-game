# NOT GAME CONTENT

Everything in this folder is a **measurement-only fixture**. It is not a campaign, it is never shipped, and
nothing in `content/` reads it. It exists so the QA power-curve report (`qa/balance/powercurve.mjs`) can ask
"does the guide's math still hold on the real engine?" without waiting for `content/ishetar` to exist.

- `powercurve-tables.json`: numbers copied from `planning/design/power-curve.md` (power scale, cantrip ladder, cost curve,
  monster standard stats and role modifiers, tier compositions) and each hero's AI profile.
- `powercurve.mjs`: builds the measurement campaign: the slice's maps and art, overlaid with **`content/ishetar`'s real rules
  base, five heroes, abilities, conditions and zones** (Q-5), plus generated tier monsters at levels 1 to 10 and 30 encounters.
  Built in memory on every run; nothing is written to `content/`. Only the monsters and the encounters are generated now:
  the heroes are the real data, and their loadouts are hand-picked priority lists over their real learnsets.

Honest limits (also repeated in the report):
- Monster abilities are generated from the guide's formulas (the heroes' real abilities are in `content/ishetar`).
- Terrain abilities, Blink Step, Wings of Dawn, Wild Shape and Aura of Purity are in the real data but not in the hero
  loadouts, so battles do not measure them (their budgets are checked by `qa/balance/abilities.mjs`).
  Hero loadouts are hand-picked priority lists, not player choices.
- Art ids the slice's catalog lacks (hero art, condition icons, zone overlays) are mapped to ones it has: the fixture is never drawn.
- Heroes are played by the engine's AI, so every number is a floor for a human player.
