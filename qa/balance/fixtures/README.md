# NOT GAME CONTENT

Everything in this folder is a **measurement-only fixture**. It is not a campaign, it is never shipped, and
nothing in `content/` reads it. It exists so the QA power-curve report (`qa/balance/powercurve.mjs`) can ask
"does the guide's math still hold on the real engine?" without waiting for `content/ishetar` to exist.

- `powercurve-tables.json`: every number copied from `planning/design/power-curve.md` and `planning/design/heroes.md`
  (power scale, cantrip ladder, cost curve, monster standard stats and role modifiers, hero growth shapes).
- `powercurve.mjs`: turns the tables into a campaign (five heroes, tier monsters at levels 1 to 10, 30 encounters)
  by adding to a copy of the slice campaign's files. Built in memory on every run; nothing is written to `content/`.

Honest limits (also repeated in the report):
- Ability numbers are generated from the guide's formulas, not authored. Same shape, cost and roll type as the
  named abilities, not the named abilities themselves (the guide's own simulation did the same).
- Abilities with no engine building block yet (Blink Step, Wings of Dawn, Wild Shape, Darkness, Aura of Purity,
  Dawn, Hunger of Hadar, Black Tentacles) are left out. Two-stage riders (attack roll, then a save) are
  approximated by a rider on a hit. Hero loadouts are hand-picked priority lists, not player choices.
- Heroes are played by the engine's AI, so every number is a floor for a human player.
