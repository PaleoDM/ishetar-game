# The user's original game, as reference (read-only copies)

These are copied from `Archive/Ishetar Web Game/ishetar-game`, the user's original game. They're the yardstick for Chapter 1 (D-197, D-202, D-208). Never edit them. If the original ever changes, re-copy them.

- **`grids/`:** the five Chapter 1 battles' terrain grids, starting positions and props, from `public/data/battles/`.
- **`data/`:** `heroes.json`, `abilities.json`, `enemies.json` and `items.json`, from `public/data/`. These are the source of D-208's combat numbers and abilities, and of D-211's item weights.
- **`code/`:** the original's combat, dice, XP, save, loot and AI code and its unit rules (`src/systems/*`, `src/entities/Unit.ts`). This is how those numbers behave: hits, saves, conditions, level-ups and Azrael's double action.
- **`*.png`:** staging frames captured from the original (the turn-order panel, the Meris line-up after the gate battle, and the shrine rescue).
