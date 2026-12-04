# Ability effects

Chapter 2's new ability effects, first drafts (the art conveyor's item 5; approved by default, D-379), and Spirit Guardians' battle-map overlay (D-289).

- `python3 -I ch2_fx.py [id ...]` writes the review sheet to `.snaps/art/fx/`. It shows each effect's four frames at 3x on dark and on the vale's olive, then each frame played over a fighter at 2x, then the overlay tiled over the twelve squares round Lyra.
- `python3 -I export.py [id ...]` writes `content/ishetar/art/sprites/<id>-fx.json`, plus `spirit-guardians-overlay.json`. They're exported, not wired: `fx.ts` and `overlays.ts` draw their own, so the build wires these in.

**The method** is the game's own effects' (`src/art/fx.ts`):
- Four frames, played in order over the target, centred on its body.
- Drawn with geometry, coloured in hard bands of the master palette (read from `src/art/palette.ts`). No blending and no glow.
- The engine doesn't flip effects, so an effect that comes from a side is drawn from its user's side: the ghoul's tongue comes from the right, where the monsters stand, and Thump's whip and Sprigg's pellet come from the left, where the heroes stand.

| Id | Ability | Size | The effect |
|---|---|---|---|
| `spirit-guardians` | Lyra's Spirit Guardians (D-289) | 48 | Gold-white spirits circle the enemy and close in, a radiant flash, then motes rise |
| `spirit-guardians` (overlay) | The same, on the battle map | 24 | Two small spirits circling on each of the twelve squares, sparse so the ground reads. Two frames; the zone draws the first. |
| `flame-sphere` | The Burning Lieutenant's Flame Sphere (D-373) | 48 | A dark crimson sphere of hellfire swells, then bursts into a ring of tongues, embers and smoke |
| `paralyzing-tongue` | The ghoul's Paralyzing Tongue (D-370) | 48 | A pink tongue lashes in from the right and hooks round the target, then yellow-green sparks of paralysis |
| `spore-shot` | Sprigg's Spore Shot (D-358) | 32 | A brown pellet flies in from the left and bursts into a pale spore cloud and green motes |
| `thorn-whip` | Thump's Thorn Whip (D-297) | 48 | A thorned vine lashes in from the left, then coils round the target and pulls tight |
| `fear` | Rooker's Fear (D-294) | 48 | Dark violet dread wells up into a hooded shade with pale eyes and a gaping mouth, looms larger, then thins to wisps |
