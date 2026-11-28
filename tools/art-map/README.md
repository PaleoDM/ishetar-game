# art-map: 24×24 map sprites

Map sprites drawn as palette-keyed text grids, measured against Shining Force II's real map sprites. Plain Python and PIL. Run every script with `python3 -I` from this folder.

| File | What it does |
|---|---|
| `lyra.py` | Lyra's 8 frames as keyed grids. Writes `out/lyra-map.png` (192×24, SF2 order). `python3 -I lyra.py down_a` prints one frame as ruled ASCII. |
| `grid.py` | Grids to pixels: SF2-style 4-connected outline, drop shadow, mirror, shift, paste, ruled ASCII, upscaled previews. |
| `measure.py` | Colours, edge ink, ink share, cluster size, orphans, contrast and size, each beside the references' range. `--base karna:0` adds the reskin overlap check. `--refs` and `--study` print the reference numbers. |
| `base.py` | Reads an SF2 sheet's frames as keyed text, for study and for this provenance record. It reads the local reference at run time and stores no SEGA pixels. |
| `present.py` | The review sheet, written to `.snaps/art/map/lyra-map-reskin-pass1.png` (outside git). |
| `present_ab.py` | The A/B sheet (`.snaps/art/map/lyra-map-AB.png`): set A against set B at 8x, 4x and 1x, on grass, with an exact pixel-change count. |
| `cmp.py` | Scratch check while drawing: base and Lyra frames side by side at 8x, 3x and 1x. |

The rules these follow are in `planning/design/map-sprite-grammar.md`.

## Provenance: Lyra, reskin pass 1 (D-103)

**Base:** Shining Force II, Karna, class row 0 (the priest), from `art-reference/sf2/map-sprites/karna.png`. Frame by frame:

| Lyra frame | Base frame |
|---|---|
| up A, up B | Karna r0 f0, f1 |
| right A, right B | Karna r0 f2, f3 |
| left A, left B | Lyra's right frames mirrored (as SF2 does); not Karna's f4–f5 |
| down A, down B | Karna r0 f6, f7 |

**Kept from the base:**
- the body's proportions: a 10-row head, chin on row 9 or 10, feet on row 22
- which frame is high and which is low in each pair (the 1 px bob)
- which foot steps in each frame
- a long weapon carried at the side and in front

**Repainted or redrawn (all of it):**
- **Palette:** Lyra's own 11 colours, lit from the upper left. The only colour shared with the base is the pure-black outline (grammar rule 3). Karna's pinks, greens and robe greys are gone.
- **Hair:** a copper jaw-length bob, parted in the centre, curling under at the jaw, with sheen dabs and strand lines. It replaces Karna's pink-and-brown dome.
- **Ears:** long elf ears. They stick out 2–3 px at eye level in the front and back views, and point back and up in the side view.
- **Face:** the SF2 construction kept (1 px eyes, the fringe's brow, the striped cheek row, the 3 px chin), but redrawn. The eyes are 1×2 columns instead of Karna's wide lash runs, and the shading follows the light.
- **Costume:**
  - slim gold pauldrons, and a gold gorget under the chin
  - grey mail arms
  - a white surcoat with a gold sun on the chest (front view), a brown belt with a gold buckle, and the surcoat split at the knee
  - mail legs and brown boots with gold tops
  - Karna's green scarf, robe and sleeves are gone
- **Silhouette:** recentred on column 11 in the front view. The robe's lower half is replaced by legs and boots, and the side view's back is trimmed to the surcoat.
- **Weapon:** the tall sun-headed morningstar. The haft stands upright, and the sun head rises above her head and ear, as in the approved battle reference. It replaces Karna's shoulder-height orb.

**How different it is, measured** (`python3 -I measure.py out/lyra-map.png --base karna:0`):
- Lyra against Karna: silhouette IoU 0.69–0.77, ink-line IoU 0.25–0.36.
- Two *different* SF2 characters (45 pairs × 8 frames): p10–p90 of 0.63–0.86 and 0.24–0.39.
- So Lyra is no closer to Karna than one SF2 character is to another.

## Lyra, set B (the A/B test)

Set A is pass 1, unchanged: `lyra.py` builds it pixel-identical to the pass 1 commit. Set B is A plus exactly two fixes. It's defined in `lyra.py` as patches over A's grids, and `python3 -I lyra.py --b down_a` prints a B frame.

1. **Clean faces.** In the down frames, the ink pillars and brow bars in rows 6–9 are gone, and the parting ink in rows 4–5 becomes dark copper. The face is skin with 1×2 eyes at x=9 and x=13. In the side frames, the one pillar running from the eye into the cheek is cut back to a 1×2 eye (1 px).
2. **A separate skin shade:** `e` = `#E0A070`. Every skin pixel drawn in `o` (cheeks, chin, ear roots, hands) becomes `e`, so `o` is the copper's light only. B has 12 colours.

**102 pixels differ** across the 8 frames:
- down A and down B: 27 each (16 ink out, 6 face pixels redrawn, 5 skin shade)
- side frames: 9 each (1 ink, 8 skin shade)
- up frames: 6 each (skin shade)
