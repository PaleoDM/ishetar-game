# Condition icons

Chapter 2's six new condition icons, first drafts (the art conveyor's item 4; approved by default, D-379). 8x8, drawn the way the game's current icons are (`content/ishetar/art/icons.ts`): a keyed grid in ICON_PAL's letters, an ink ring (`o`) round every shape, lit up and left, shaded down and right. The colours are read from the game's own files, so they stay the game's.

- `python3 -I conditions.py` writes the review sheet, `.snaps/art/icons/ch2-conditions.png`: the six at 8x, 3x and 1x on dark and light, then beside the current icons.
- `python3 -I export.py` writes `content/ishetar/art/sprites/<id>-icon.json`. They're exported, not wired: `icons.ts` draws its icons itself, so the build wires these in.

| Id | Condition | The icon |
|---|---|---|
| `spored` | Spore Shot (D-358) | A toadstool puffing green spores. Its own icon, so it reads apart from Poisoned's droplet. |
| `mending` | Healing over time: Regrowth and Rekindle (D-358, D-373) | A green cross. |
| `snared` | Thorn Whip (D-297) | A bramble loop, green-leaved, with pale thorns. Rooted keeps its sprout. |
| `fear` | Fear (D-294) | A pale face screaming. |
| `shielded` | Shield Ally's buff (D-374) | Two shields, gold before ice-blue. Guarded and Barkskin keep theirs. |
| `uncanny-dodge` | Azrael's Uncanny Dodge (D-298) | A hooked arrow swerving up and over, in ice. Blinking keeps the hood. |

The ids are the build's condition ids on the `chapter-2` branch.
