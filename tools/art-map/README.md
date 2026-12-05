# art-map: 24×24 map sprites

Map sprites drawn as palette-keyed text grids, measured against Shining Force II's real map sprites. Plain Python and PIL. Run every script with `python3 -I` from this folder.

**Approved and wired:** the heroes, the Ishetar townsfolk and every `ch1_*.py` (`export.py` writes `content/ishetar/art/sprites/<id>-map.json`; the approval record is `../art-review/status.json`). **Set aside:** `ch1_treasure_chest.py` (drops, not chests). **Kept, unreviewed:** the `npc_*.py` and `mon_*.py` drafts for later chapters; some are wired as in-game drafts, the rest are not wired at all.

| File | What it does |
|---|---|
| `thump.py` | Thump's 8 frames as keyed grids: set A (on Elric) and set B (squatter, on Kiwi). Writes `out/thump-map.png` (A) and `out/thump-map-B.png`. `python3 -I thump.py --b down_a` prints a B frame. |
| `azrael.py` | Azrael's 8 frames as keyed grids: wingless (approved) and the Wings of Dawn set (`build_winged()`). Writes `out/azrael-map.png` and `out/azrael-winged-map.png`. |
| `vicas.py` | Vicas's 8 frames as keyed grids; the side frames stack the near arm and the satchel as their own outlined layers. Writes `out/vicas-map.png`. |
| `rooker.py` | Rooker's 8 frames as keyed grids. Writes `out/rooker-map.png`. |
| `lyra.py` | Lyra's 8 frames as keyed grids. Writes `out/lyra-map.png` (192×24, SF2 order). `python3 -I lyra.py down_a` prints one frame as ruled ASCII. |
| `grid.py` | Grids to pixels: SF2-style 4-connected outline, drop shadow, mirror, shift, paste, ruled ASCII, upscaled previews. |
| `measure.py` | Colours, edge ink, ink share, cluster size, orphans, contrast and size, each beside the references' range. `--base karna:0` adds the reskin overlap check. `--refs` and `--study` print the reference numbers. |
| `base.py` | Reads an SF2 sheet's frames as keyed text, for study and for this provenance record. It reads the local reference at run time and stores no SEGA pixels. |
| `present.py` | The review sheet, written to `.snaps/art/map/lyra-map-reskin-pass1.png` (outside git). |
| `present_hero.py` | The review sheet for each later hero (`python3 -I present_hero.py rooker` writes `.snaps/art/map/rooker-map-pass1.png`; `azrael-winged` writes the winged sheet; `thump-b` writes Thump B's sheet on Kiwi). |
| `npc_<id>.py` | The characters' 8 frames as keyed grids, one file each (`npc_meris.py`, ...; Chapters 2 and 3 from `npc_sprigg.py` on; the starting town's people from the townsfolk run: `npc_guard.py`, `npc_baker.py`, `npc_young_boy.py`, `npc_young_girl.py`, and pass 2 of `npc_hrothgar.py`, `npc_sombra.py`, `npc_rowena.py`, `npc_gertrude.py`). Each writes `out/npc-<id>-map.png`; add a frame name to print it. |
| `present_npc.py` | Their review sheets (`python3 -I present_npc.py meris` writes `.snaps/art/map/npc-meris-pass1.png`; `--all` writes every one; an entry can name another module, palette or `mon` prefix for a variant): sprite and base at 8x, 4x and 1x, grass, the old portrait where one exists, the canon and dialogue lines it was designed from, and the measure table. Chapter 3's characters drawn from the user's paintings add `painting` (shown in place of the old portrait) and `hero` (the sprite beside an approved hero on the game's own grass tile, at 1x and 3x); their sheets never overwrite, each run writing the next free `-passN`. |
| `present_townsfolk.py` | The townsfolk run's review sheets (D-149): `python3 -I present_townsfolk.py guard` writes `.snaps/art/map/townsfolk-guard.png` (`--all` writes every one): the 8 frames at 4x, 2x and 1x, the SF2 base at 4x, the character beside an approved hero on the game's grass and cobble at 1x and 3x, the user's own art of the character from the original game, the measure table and the base overlap. Bases on the NPC sheet (`npcs/npcs.png`) are cut out by bounding box; the town folk rip's side pairs are swapped (it faces left in f2-f3). An entry can add a before/after strip of the head at 8x. |
| `ch1_<id>.py`, `present_ch1.py` | Q-27: Chapter 1's characters redrawn to the user's own sprites (`ch1_pelor.py`, ...), one file each, writing `out/ch1-<id>-map.png`; `python3 -I present_ch1.py pelor` writes the review sheet `.snaps/art/map/ch1-pelor.png` (base, the 8 frames at 4x, 2x and 1x, beside an approved hero, the user's four views, the measure table and the base overlap); `--ab quetzi quetzi-B` writes two passes side by side. Not wired into the game until the user approves. |
| `mon_<id>.py` | The monsters' 8 frames as keyed grids, one file each. Chapter 1's are original designs; the cursed founders (`mon_cursed_sylvari.py`, `mon_cursed_solara.py`) are reskins on Taya, presented by `present_npc.py` with the base check. Chapter 6's minions (`mon_brimstone_lemure.py`, `mon_pit_imp.py`) stand on the Chapter 1 lemure's and imp's frames; Assam's boss form is `npc_assam.build_devil()`. The Seven Eyes cultists (`mon_seven_eyes.py`, three art ids from one body) are reskins on Slade, presented by `present_npc.py` with the base check. Each writes `out/mon-<id>-map.png`. |
| `present_mon.py` | Their review sheets (`python3 -I present_mon.py hellhound` writes `.snaps/art/map/mon-hellhound-pass1.png`; `--all` writes every one, Chapters 1–6): sprite at 8x, 4x and 1x, grass, design lines, the measure table, and an SF2 enemy's map-size frames beside it for size study only. |
| `mon_training_dummy.py` | The training arena's wooden dummy: one body, three props. The front (down A) was approved in pass 1; pass 2 adds the other 7 frames on it. `export.py` writes `training-dummy-sword`, `-bow` and `-hat` (the bare body is the shared base, not exported); not wired. Writes `out/mon-<art id>-map.png`; `python3 -I mon_training_dummy.py sword right_a` prints a frame as ASCII. |
| `present_dummy.py` | Its review sheets. Default: `.snaps/art/map/mon-training-dummy-map-pass2.png`, each prop's 8 frames at 4x and 1x, the three on the arena's dirt (the game's `path` tile) beside Lyra at 1x and 3x, and measure.py's table. `front`: the pass-1 sheet, `mon-training-dummy-front-pass1.png`. Finds `art-reference/` beside the main checkout when run from a worktree. |
| `mon_kit.py` | Helpers for the Chapter 2–5 monsters (and, from Chapter 5, the characters' layers, B frames and light): layers (`rows`, `sym`, `stack`), edits (`touch`, `cut`, `paste_rows`), the B frames (`legs`, `bob`), the light pass (`light`), texture (`mottle`, `streaks`) and the command line. |
| `ch1_vespa.py` | Q-36 (note 8): Keeper Vespa, a new design (the user has no art of her): grey and violet hooded robes, a lantern held low, a brass key at her sash, on Frayja r0. Writes `out/ch1-vespa-map.png`; approved and wired (D-204). |
| `obj_cave_mouth.py` | The cave-mouth object draft for the Shrine Road's den (48×48, in the tile palette). Writes `out/obj-cave-mouth.png` and `.json` (palette, rows, placement) and `.snaps/art/map/obj-cave-mouth-draft1.png` (before and after on the real map). |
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

## Lyra, set B (the A/B test; a record, not shipped)

**The user picked A.** Set A is the shipped Lyra (`SHIPPED = "A"` in `lyra.py`) and the approved bar for the other heroes, whose faces follow A's ink construction and shared tones. B stays only so the comparison can be rebuilt.

Set A is pass 1, unchanged: `lyra.py` builds it pixel-identical to the pass 1 commit. Set B is A plus exactly two fixes. It's defined in `lyra.py` as patches over A's grids, and `python3 -I lyra.py --b down_a` prints a B frame.

1. **Clean faces.** In the down frames, the ink pillars and brow bars in rows 6–9 are gone, and the parting ink in rows 4–5 becomes dark copper. The face is skin with 1×2 eyes at x=9 and x=13. In the side frames, the one pillar running from the eye into the cheek is cut back to a 1×2 eye (1 px).
2. **A separate skin shade:** `e` = `#E0A070`. Every skin pixel drawn in `o` (cheeks, chin, ear roots, hands) becomes `e`, so `o` is the copper's light only. B has 12 colours.

**102 pixels differ** across the 8 frames:
- down A and down B: 27 each (16 ink out, 6 face pixels redrawn, 5 skin shade)
- side frames: 9 each (1 ink, 8 skin shade)
- up frames: 6 each (skin shade)

## Provenance: Rooker, reskin pass 1 (D-103)

**Base:** Shining Force II, Sir Astral, class row 0 (the old wizard), from `art-reference/sf2/map-sprites/sir-astral.png`.

| Rooker frame | Base frame |
|---|---|
| up A, up B | Sir Astral r0 f0, f1 |
| right A, right B | Sir Astral r0 f2, f3. Right A is built from right B, 1 px lower, with stride legs. |
| left A, left B | Rooker's right frames mirrored |
| down A, down B | Sir Astral r0 f6, f7 |

**Design sources:**
- the player's portrait (`Archive/.../Character Portraits/Rooker Portrait.png`)
- the old game's four sprites (`Archive/.../Character Sprites/Rooker *.png`)
- the first-pass reference (`content/ishetar/art/refs/rooker.ts`)

**Kept from the base:**
- the old-wizard proportions: a wide-brimmed hat over a bearded face, and a robe to the ground
- the walk timing: in the down and up pairs the head holds still, as the base's does, while the raised hand, the hat tip and the hem move. The side pair is a stride (low) and a pass (high).
- a hand raised on the weapon side

**Repainted or redrawn:**
- **Palette:** 10 colours of his own. The hair's grey also shades his skin, and the hair's shadow is also his eye bags and slippers (shared tones, as Lyra A does). The only colour shared with the base is the pure-black outline.
- **Hat:** floppy and light blue, with gold stars. The tip droops the opposite way to the base's (right in the front view, back in the side view), and the brim casts a black shadow band over his brow.
- **Face:** the ink construction kept (the brow run, the striped eye row, ink framing the eyes), now with white staring eyes over grey bags and a pale nose. Under the brim, the locks beside his face go grey so the eyes stand out.
- **Hair and beard:** long and grey. The hair hangs down his back in vertical locks split by ink, and the beard runs to mid-chest.
- **Robe:** navy, strewn with single-pixel gold stars, with SF2-style fold lines.
- **Hands:** bony, with gold nails and a ring. The base's staff is gone, so the hand that held it is raised empty, casting.

**Measured** (`python3 -I measure.py out/rooker-map.png --base sir-astral:0`):
- Rooker against Sir Astral: silhouette IoU 0.76–0.85, inside the range for two different SF2 characters (p10–p90 0.63–0.86).
- Ink-line IoU 0.23–0.30, inside that range's min–max (0.20–0.53). Three frames sit just under its p10 (0.24), which means further from the base, not closer.

## Rooker, set B (the A/B test: skinnier)

**The user picked B.** Set B is the shipped Rooker (`SHIPPED = "B"` in `rooker.py`); A stays only as a record.

The user pictures Rooker gaunt, like the man in his portrait. **Set A** is pass 1, unchanged, and builds pixel-identical. **Set B** changes only his width.

How: `narrow()` in `rooker.py` cuts a few plain robe columns per row band, and the edges close in toward the centre. Because the bands are chosen per row group, the casting hand stays on its sleeve and the feet move in under the hem. The hat style, face, beard, colours, hand and walk are all A's.

| Frames | What's cut |
|---|---|
| down and up | 4 px of robe (2 a side), 2 px of brim |
| side | 2 px off the robe's back, 1 px off the brim's back edge |

| | Mean opaque area | Mean width |
|---|---|---|
| A | 389 px (363–416) | 22.1 |
| B | 347 px (341–353) | 19.5 |
| SF2 references | median 293 (p10–p90 239–353) | median 19 |

`python3 -I rooker.py down_a` prints a shipped (B) frame; add `--a` for the A record.

## Provenance: Azrael, reskin pass 1, no wings (D-103)

**Base:** Shining Force II, Bowie, class row 0 (the young swordsman), from `art-reference/sf2/map-sprites/bowie.png`.

| Azrael frame | Base frame |
|---|---|
| up A, up B | Bowie r0 f0, f1. Up B is up A, 1 px lower, with the legs swapped. |
| right A, right B | Bowie r0 f2, f3. Right A is right B, 1 px lower, with the stride legs. |
| left A, left B | Azrael's right frames mirrored |
| down A, down B | Bowie r0 f6, f7. Down B is down A, 1 px higher, with the other foot forward. |

**Design sources:**
- the player's portrait (`Archive/.../Character Portraits/Azrael Portrait.png`)
- the old game's sprites (`Archive/.../Character Sprites/Azrael *.png`)
- `content/ishetar/art/refs/azrael.ts`

He has no wings: they're a later variant from level 6, drawn on Luke.

**Kept from the base:**
- Bowie's lean build and proportions: the head on rows 1–10, feet on row 22
- the walk timing: a 1 px bob, the legs swapping in the down and up pairs, a stride and a pass from the side
- a cape hanging from the shoulders

**Repainted or redrawn:**
- **Palette:** 12 colours of his own. The blade's cyan is also the hair's light, and the belt's brown is also the boots. The only colour shared with the base is the pure-black outline.
- **Hair:** spiky and bright blue, with tall spikes, swept back in the side view.
- **Face:** Lyra A's construction (the brow run, then the striped eye row and cheek row). His red eyes sit over an ink lower lid, on pale skin.
- **Body:** dark segmented armour (bands of plate split by ink rows), a brown belt with a gold buckle, armoured legs and brown boots, kept lean (a 7 px torso).
- **Cloak:** dark, with the hood bunched at the neck. It hangs behind him with fold lines (the base has a green cape).
- **Weapon:** a cyan psychic blade with a white-hot core, held low in the other hand from Bowie's sword (the viewer's left in the front view), angled down and out.

**Measured** (`python3 -I measure.py out/azrael-map.png --base bowie:0`):
- Azrael against Bowie: silhouette IoU 0.68–0.78, inside the range for two different SF2 characters (p10–p90 0.63–0.86).
- Ink-line IoU 0.23–0.37, inside that range's min–max (0.20–0.53). Two frames sit just under its p10 (0.24).
- Opaque area 296 px on average, against the SF2 median of 293.

## Provenance: Azrael, Wings of Dawn (from level 6), pass 1 (D-103)

**The body is the approved wingless Azrael, untouched.** The wingless set still builds pixel-identical; the winged set only adds a wing layer behind it.

**Wing base:** Shining Force II, Luke, class row 0 (the winged birdman), from `art-reference/sf2/map-sprites/luke.png`. Only the wing poses come from Luke: his walk is a flap.

| Azrael frame | Luke frame | Wings |
|---|---|---|
| up A, right A, down A | f0, f2, f6 | raised, tips in the top corners above the head |
| up B, right B, down B | f1, f3, f7 | swept down and out below the arms |

Azrael's B frames already ride 1 px higher, which is what a downstroke would do. The left frames mirror the right ones.

**Drawn:**
- **Shape:** broad feathered fans in his shared tones (no new colour): `j` (the blade's pale core) for the lit leading edge, `G` (cyan) for the feathers, `H` (the hair's blue) for the feather shadow.
- **Feathers:** a serrated outer edge (a notch every third row marks a feather tip), with ink between the feather rows.
- **Layering:** in the front and side views the wings sit behind the body. In the up (back) view they sprout from his shoulder blades and lie over his cloak and the sides of his hair, roots on the upper back either side of the spine, as Luke's up frames attach at the back (the user's fix). Wings and body are outlined separately and stacked, so a line of ink always parts them, and they read against grass.
- **Size:** everything stays inside 24×24 with its outline.

**Measured** (`python3 -I measure.py out/azrael-winged-map.png --base luke:0`, then `--base bowie:0`):
- Against Luke: silhouette IoU 0.49–0.67, ink IoU 0.10–0.19. Further apart than most pairs of different SF2 characters, as expected, since only the wing poses come from him.
- Against Bowie: silhouette IoU 0.62–0.70, ink IoU 0.20–0.35. Inside the range for different characters.
- Opaque area 365 px on average (327–420) and width 22.5. Wider than the wingless 296 px and 19.2 because of the wingspan, within the references' min–max.

## Provenance: Thump, reskin pass 1 (D-103)

**Base:** Shining Force II, Elric, class row 0 (the small archer), from `art-reference/sf2/map-sprites/elric.png`.

| Thump frame | Base frame |
|---|---|
| up A, up B | Elric r0 f0, f1. Up B is up A, 1 px higher, with the other foot forward. |
| right A, right B | Elric r0 f2 (the pass, high), f3 (the stride, low). Right B is right A, 1 px lower, with stride legs. |
| left A, left B | Thump's right frames mirrored |
| down A, down B | Elric r0 f6, f7. Down B is down A, 1 px higher, with the other foot forward. |

**Design sources:**
- the player's portrait (`Archive/.../Character Portraits/Thump Portrait.png`)
- the old game's sprites (`Archive/.../Character Sprites/Thump *.png`)
- `content/ishetar/art/refs/thump.ts`

**Kept from the base:**
- Elric's small, lean body and its proportions below the head
- the elf-ear position, beside the brow row
- the walk timing: a 1 px bob, the legs swapping front and back, the pass higher than the stride

**Repainted or redrawn:**
- **Palette:** 11 colours of his own. The hair's oranges are also the squirrel, the rosy cheek is also the skin's shade, the leaf darks are also the tunic, and the wood browns are also the belt, wraps and boots. The skin is light enough to be the sprite's highlight (L 215), as every SF2 sprite has one. The only colour shared with the base is the pure-black outline.
- **Head:** a curly orange mop with light curls and dark gaps where Elric's tall hat was. With no hat, Thump stands shorter, which suits a halfling. He has pointed ears.
- **Face:** Lyra A's construction (the brow run, then the striped eye row and cheek row), with rosy cheeks in the cheek row and a grin (an ink mouth) in the chin row.
- **Body:** a layered leaf mantle (lit tips over dark veins) over a green tunic, a brown belt, striped arm wraps, and brown trousers and boots (after the old sprites).
- **Staff:** a leafy branch staff, taller than he is, held in the other hand from Elric's bow (the viewer's left in the front view).
- **Squirrel:** the red squirrel on his shoulder, with a few pixels for its body and a curled tail. In the side views only its tail shows, peeking over his far shoulder.

**Measured** (`python3 -I measure.py out/thump-map.png --base elric:0`):
- Thump against Elric: silhouette IoU 0.60–0.70 and ink-line IoU 0.24–0.32, both inside the range for two different SF2 characters.
- Cluster size 1.8 px, right at SF2's median of 1.7.
- Opaque area 357 px on average, raised by the staff and the squirrel; his body itself is lean.

## Thump, set B (the A/B test: squatter, on Kiwi)

The user called Thump A "very good but a more squat version would be a little better," and suggested Kiwi as a comp. **Set A** is pass 1 on Elric, unchanged, and builds pixel-identical. **Set B** is the same Thump on Kiwi's shorter, rounder body and walk. **The user picked B** ("perfect except that in the Left view his feet are pointing the wrong way"): `SHIPPED = "B"` in `thump.py`, so `build()` and `out/thump-map.png` are B, and A is kept as a record (`out/thump-map-A.png`, `--a`).

**Base:** Shining Force II, Kiwi, class row 0 (the small helmeted turtle), from `art-reference/sf2/map-sprites/kiwi.png`.

| Thump B frame | Base frame |
|---|---|
| up A, up B | Kiwi r0 f0 (low), f1 (high). Up B is up A, 1 px higher, with the other foot forward. |
| right A, right B | Kiwi r0 f3 (the pass, high), f2 (the stride, low). Right B is right A, 1 px lower, with stride legs. |
| left A, left B | Thump B's right frames mirrored |
| down A, down B | Kiwi r0 f6 (high), f7 (low). Down B is down A, 1 px lower, with the other foot forward. |

**Kept from the base:**
- Kiwi's squat proportions: a big head over a short, round body, the figure's top 3 rows lower than Elric's, short legs set wide
- the walk timing: the down and side pairs run high then low (A's down pair runs low then high), the up pair low then high, and the feet step as Kiwi's do

**Kept from Thump A (the design):** the head (mop, ears, face, grin) pixel for pixel, the 11-colour palette, the leaf mantle, the wraps, the staff and the squirrel. In the back view the staff moves one column out, clear of his ear (in A it touches the ear).

**Redrawn for B:**
- **Body:** 3 rows shorter and 2–4 px wider than A's. The round leaf mantle runs over a wide belt and a short tunic. The legs are 2–3 rows tall, set wide apart.
- **Arms:** the staff hand grips at chest height as in A. The other arm hangs at his side under the squirrel, with a line of ink between them.
- **Shadow:** 2 px wider than A's (columns 4–20), under the wider stance.
- **Gone from Kiwi:** the horned helmet, the shell, the red gloves and the turtle face. None of it is in B.

**Measured** (`python3 -I measure.py out/thump-map-B.png --base kiwi:0`):
- Thump B against Kiwi: silhouette IoU 0.59–0.67 and ink IoU 0.20–0.26. The down and up frames sit inside the range for two different SF2 characters. The side frames sit just under its p10 (0.63 and 0.24), which means further from Kiwi, not closer.
- The top of his hair is 18 rows above the frame's bottom on average, against A's 21.
- Opaque area 345 px on average (A: 357), raised by the staff and the squirrel. Cluster size 1.7 px, SF2's median.

**The feet fix (after the pick):** the side frames' boot soles ran back from the leg (right B) or evenly either side (right A), so the toes read backwards, and the mirrored left frames pointed right while his head faced left. Each sole now runs forward of its leg: right A's bottom row moves one column forward, and right B's two soles two columns forward. Only the bottom rows of the four side frames change (4 px in A, 15 in B, mirrored); the up and down frames and set A are pixel-identical. Before and after: `.snaps/art/map/thump-b-feet-fix.png`.

## Provenance: Vicas, reskin pass 1 (D-103)

**Base:** Shining Force II, Gerhalt, class row 0 (the beast-man), from `art-reference/sf2/map-sprites/gerhalt.png`.

| Vicas frame | Base frame |
|---|---|
| up A, up B | Gerhalt r0 f0 (low), f1 (high). Up A is up B, 1 px lower, with the other foot forward. |
| right A, right B | Gerhalt r0 f2 (the pass, high), f3 (the stride, low). Right B is right A, 1 px lower, with stride legs. |
| left A, left B | Vicas's right frames mirrored |
| down A, down B | Gerhalt r0 f6 (high), f7 (low). Down B is down A, 1 px lower, with the other foot forward. |

**Design sources:**
- the player's portrait (`Archive/.../Character Portraits/Vicas Portrait.png`)
- the old game's sprites (`Archive/.../Character Sprites/Vicas *.png`)
- `content/ishetar/art/refs/vicas.ts` and its render (`.snaps/art/ref-vicas.png`)

**Kept from the base:**
- Gerhalt's broad build: wide shoulders, the arms hanging at his sides with the hands out by the hips, a beast head on a martial body
- the head's height (crest included) and the top of the figure at row 0 or 1
- the walk timing: the down and side pairs run high then low, the up pair low then high, a 1 px bob, the feet stepping as Gerhalt's do

**Repainted or redrawn:**
- **Palette:** 11 colours of his own. The pale chest is also the muzzle's lit tip, and the bandage light is also the claws and the rope's light (the sprite's highlight, L 223). The bandage shade is also the rope's shade and the satchel's flap. The only colour shared with the base is the pure-black outline.
- **Head:** a green dragon head, about 9 px wide. The crest has a centre spike, two corner spikes and two cheek spikes. Gerhalt's helmet, plume and fur ruff are gone.
- **Face (front):** Lyra A's construction, adapted. A heavy ink brow runs over 1 px orange eyes, and a lit muzzle has two ink nostrils and a dark jaw. In profile the muzzle runs 6 px forward, with a nostril and a long ink mouth line over a pale jaw. That is where the snout reads best at 24×24, as SF2's lizardmen show.
- **Back of the head:** a smooth dome lit from the upper left, with the crest and cheek spikes. There's no face.
- **Body:** an olive wrap robe with the pale chest in its V and fold lines in the skirt. The strap runs from his right shoulder to the satchel on his left hip, and a twisted rope belt crosses his waist. Bandaged forearms (light and shade bands), bare green clawed hands and bare clawed feet. No weapon.
- **Side view:** the near arm and the satchel are separate layers, each with its own outline, stacked over the body (as the winged Azrael's wings are). The satchel peeks out behind his far hip.
- **No tail:** neither the ref nor the portrait shows one. The old game's side sprites had one.

**Measured** (`python3 -I measure.py out/vicas-map.png --base gerhalt:0`):
- Vicas against Gerhalt: silhouette IoU 0.63–0.70 and ink IoU 0.22–0.31, both inside the range for two different SF2 characters. One up frame sits just under the ink p10 (0.24), which means further from the base.
- Opaque area 303 px on average (Azrael 296, SF2 median 293). His body is the broadest of the five (shoulders 15 px across). The others' widths are raised by staffs and weapons.
- Ink share 44%, under SF2's p10 of 47%, like Thump. His colour areas are a little larger than SF2's (cluster 2.4 px against the median 1.7).

## Chapter 1 characters, pass 1 (D-103)

First drafts for the morning review, drawn the heroes' way: a base body from Shining Force II for pose, proportions and walk, and everything that makes the character repainted. Townsfolk sit on the NPC sheet's rows (`map-sprites/town-folk.png`, the town folk rip, with its own palette). `base.py` keys that sheet's colours as digits by luminance so its frames can be studied. Every sprite uses its own palette and shares only the pure-black outline with its base. Left frames mirror right ones.

**Lesson from the first one, used from then on:** the measure's cluster size caught Meris's first pass at 3.8 px, above SF2's whole range (large flat areas of hair and dress). SF2 breaks every material with strand lines, ink folds and single-pixel dabs. Each later character is drawn with them from the start, and the target is SF2's p10–p90 (1.4–2.6 px).

### Meris (`npc_meris.py`)

**Base:** town folk, row 3 (the young woman). That row doesn't bob front-on: the down and up pairs keep the head still and swap the legs. The side pair is a pass (f2, high) and a stride (f3, low).

| Meris frame | Base frame |
|---|---|
| up A, up B | town folk r3 f0, f1 (legs swapped, same height) |
| right A, right B | r3 f2 (the pass, high), f3 (the stride, low) |
| down A, down B | r3 f6, f7 (legs swapped, same height) |

**Design sources:** the old portrait (`Monster Portraits/Meris Portrait.png`), canon-reference (the Caldrow women and children; Ellie the infant aasimar), `npcs.json`, and the plea in `c1-gate.json` ("Ellie's marks").

**Kept from the base:** the civilian proportions (a 9-row head, a dress to the ankle, small feet), the walk timing.

**Repainted or redrawn:**
- long wavy brown hair in dabbed locks (the base has a short bob)
- Lyra A's face construction
- a teal shawl over both shoulders, its point down her back
- a rust dress with folds
- Ellie swaddled in cream, held at her chest, with one gold pixel for her birthmark. In the back view the swaddling peeks out at Meris's side, her only light tone from behind.
- The base's blue dress, green collar and swinging arms are gone: her arms hold the baby.

**Measured:** silhouette IoU 0.74–0.84 and ink IoU 0.27–0.32 against town folk r3, inside the range for two different SF2 characters. The silhouette sits in its upper half, because a walking woman in a long dress is the base's shape. Cluster 2.3 px. 12 colours.

### Hrothgar (`npc_hrothgar.py`)

**Base:** Randolf, row 0 (the dwarf with the axe). The down pair runs low (f6) then high (f7), the up pair low then high, and the side pair is a pass (f2, high) and a stride (f3, low). The feet step as Randolf's do.

**Design sources:** no portrait exists, so this is a fresh design. Canon-reference: Old Hrothgar, the dwarf who founded Ishetar, a retired general and drillmaster. `npcs.json`: a fixture at Dirty Gerty's who fits gear and runes (D-053 calls him the blacksmith). The storyboard gives his voice as gruff and fair, and `c1-services.json` has his lines.

**Kept from the base:** the dwarf's proportions (a big head and a wide, short body on short legs), the arms out from the body, the walk timing.

**Repainted or redrawn:**
- **Head:** bald with a lit crown and a shine pixel, grey hair at the temples, bushy white brows, Lyra A's eye row and a big nose. Randolf's red-and-white helmet is gone.
- **Beard:** huge and white with grey strands, down to his belt, ending in a brass ring. In profile it's its own layer, jutting forward over the chest.
- **Body:** his old general's coat in faded red with brass buttons, with a smith's leather apron over it, leather bracers and boots.
- **Hammer:** a smith's hammer, hanging head-down in his right hand. Randolf holds his axe up, so the weapon's shape and place both change. In profile the near arm and the hammer hang behind the beard.

**Measured:** silhouette IoU 0.70–0.81 and ink IoU 0.26–0.31 against Randolf r0, inside the range for two different SF2 characters. Cluster 2.5 px. Ink share 42%, and one front frame (36.9%) sits just under SF2's minimum (37.3%): his front is a wide coat and apron. 11 colours.

### Sombra (`npc_sombra.py`)

**Base:** Kazin, row 0 (the hooded mage with an orb staff). The down and up pairs run low (f6, f0) then high (f7, f1). The side pair is a stride (f2, low) and a pass (f3, high), the reverse of the heroes' side order, kept as Kazin has it.

**Design sources:** the old portrait (`Monster Portraits/Sombra Portrait.png`), canon-reference (the tabaxi librarian at the mage academy, Rooker's foil), `npcs.json` and `c1-services.json`.

**Kept from the base:** a small robed caster's proportions, a staff carried upright at the side, the walk timing.

**Repainted or redrawn:**
- **Head:** a black cat's head with pointed ears and a lit crown. Gold eyes with black slit pupils (each eye one gold pixel and one ink pixel, two rows tall), a whisker either side, a short muzzle in profile. Kazin's hood and face are gone, and her hood is down, bunched at her neck.
- **Body:** an umber robe whose gold-trimmed front reads as a Y on her chest, a gold hem, a belt.
- **Staff:** gold, topped with a glowing orb (the sprite's highlight). It's in her right hand, the other side from Kazin's. In profile it's its own layer, upright in front of her.
- **Scroll:** in her left paw.
- **Tail:** a black tail curls out from under the hem in the back and side views. The bust portrait can't show it, but tabaxi have one.

**Measured:** silhouette IoU 0.67–0.77 and ink IoU 0.22–0.28 against Kazin r0, inside the range for two different SF2 characters. The side pass sits just under the ink p10 (0.24), which means further from the base. Cluster 2.6 px. 9 colours (she's mostly black fur and umber).


### Gertrude (`npc_gertrude.py`)

**Base:** town folk, row 0 (the stout matron in a bonnet and long dress). No bob front-on (the legs swap); the side pair is a pass (f2, high) and a stride (f3, low).

**Design sources:** no portrait exists, so this is a fresh design. Canon-reference: Gertrude keeps the tavern, Dirty Gerty's. `npcs.json`: gruff, warm, and knows everyone's tab. Her line in `c1-gate.json`.

**Kept from the base:** the stout, round matron's build in a long dress, the walk timing.

**Repainted or redrawn:**
- **Head:** auburn hair under a mustard kerchief, her bun peeking over it. Lyra A's face with ruddy cheeks (the skin's shade). The base's white bonnet is gone.
- **Body:** a green dress with a laced bodice and sleeves rolled to the elbow, and a stained cream apron from the waist. From behind, the apron strings tie in a bow. The base's red-and-pink dress and brown shawl are gone.
- **Tankard:** a pewter tankard of foam in her right hand. In profile it's its own layer, held out ahead of her.

**Measured:** silhouette IoU 0.75–0.78 and ink IoU 0.20–0.24 against town folk r0, inside the range for two different SF2 characters. The down frames' ink IoU sits at the range's minimum, which means furthest from the base. Cluster 2.7 px and ink share 40%, both a little lighter on ink than SF2's heroes. Two frames' ink share sits under SF2's minimum: large apron and kerchief areas. 12 colours.

### Mickell (`npc_mickell.py`)

**Base:** town folk, row 1 (the young man in green). The down and up pairs run low (f6, f0) then high (f7, f1). The side pair is a pass (f2, high) and a stride (f3, low).

**Design sources:** no portrait exists, so this is a fresh design. Canon-reference: one of the captive Caldrows, who can feel the trees and later finds his own elemental magic. In `c1-quetzi.json` Sombra calls him "a child who hears the forest". His lines in `c1-townfolk.json`.

**Kept from the base:** the walk timing and the arms out at the sides.

**Repainted or redrawn:**
- **Shorter:** his head sits a row lower than the base man's, so he reads as a boy.
- **Head:** shaggy fair hair with a cowlick, his ears showing, Lyra A's face with freckled cheeks. The base's beard and brown hair are gone.
- **Body:** an oatmeal tunic under a green vest, a belt, brown trousers. The vest runs long over the belt at the back.
- **Sprig:** a leafy sprig held upright in his right hand. In profile it's its own layer, held out at chest height clear of his face.
- **Back view:** his first pass sat too close to the base (ink IoU 0.42, above the p90 of 0.39). The cowlick, the wider hair and the long vest back moved it inside the range.

**Measured:** silhouette IoU 0.76–0.82 and ink IoU 0.26–0.37 against town folk r1, inside the range for two different SF2 characters. Cluster 2.5 px, ink share 45%. 11 colours.

### Lady Rowena (`npc_rowena.py`)

**Base:** Lemon, row 0 (the plate knight with a raised sword and a shield). The down pair runs low (f6) then high (f7), and so does the up pair. The side pair is a stride (f2, low) and a pass (f3, high), kept in Lemon's order.

**Design sources:** the old portrait (`Monster Portraits/Rowena Portrait.png`): deep brown skin, long black locs tied up high, pointed ears, silver plate with pauldrons. Canon-reference: paladin of the Lawbearer and Ishetar's representative to the Empire. `npcs.json`: a daughter of the late Emperor. Her briefing in `c1-rowena.json`.

**Kept from the base:** the lean armoured build and the pauldrons' width, a cape behind, the walk timing.

**Repainted or redrawn:**
- **Head:** long black locs tied up high under gold cuffs and falling either side of her face and down her back, pointed ears, Lyra A's face on deep brown skin. Lemon's helmet is gone.
- **Armour:** silver plate in three greys (SF2's grey-white family runs three), with pauldrons and vambraces.
- **Tabard and cape:** a purple imperial tabard with the Lawbearer's gold scales and a gold belt, and a purple cape behind her legs. These are mine: the portrait shows only the armour.
- **Sword:** sheathed at her left hip. Lemon's raised sword and shield are both gone, which changes the silhouette most.

**Measured:** silhouette IoU 0.59–0.75 and ink IoU 0.24–0.28 against Lemon r0, inside the range for two different SF2 characters. The side frames sit under the silhouette p10 (0.63), which means further from the base. Cluster 1.7 px, SF2's median. One back frame's ink share sits just under SF2's minimum. 11 colours.

### Vessan (`npc_vessan.py`)

**Base:** Chaz, row 0 (the robed wizard). The down and up pairs run low (f6, f0) then high (f7, f1). The side pair is a stride (f2, low) and a pass (f3, high), kept in Chaz's order.

**Design sources:** the old portrait (`Monster Portraits/Vessan Portrait.png`): blue-grey skin, white glowing eyes, long dark hair, pointed ears, dark ragged robes, a faint halo, a raised glowing hand. Canon-reference: a celestial champion twisted by centuries alone. `npcs.json`: gaunt, eyes of light, patient and wrong. The storyboard's B3 has him on the cliff-top dais, turning into an elk with healing sparks. His lines in `c1-shrine.json`.

**This is his humanoid form,** the one who stands on the dais. The phase-2 elk would be its own sprite.

**Kept from the base:** a robed caster's proportions, the robe to the feet, the walk timing.

**Repainted or redrawn:**
- **Head:** long dark hair parted in the middle and falling past his shoulders, pointed ears, a gaunt dead-blue face. **His eyes are light, not ink:** two white pixels in shadowed sockets, with hollows under them. This is the one face that breaks the grammar's ink-eye rule, because "eyes of light" is who he is. Chaz's headband and face are gone.
- **Body:** a tattered charcoal robe with a tarnished gold collar, mossy rot stains and a ragged hem. Chaz's blue robe and white collar are gone.
- **Hand:** one hand raised and glowing (a white core in pale blue), as in his portrait. In profile it's its own layer, raised in front of him.
- **Halo:** broken, two tarnished arcs whose middle has rotted away. It's laid behind him with its own ink, at row 1 in every frame: it floats and doesn't bob with the walk.

**Measured:** silhouette IoU 0.72–0.76 and ink IoU 0.22–0.35 against Chaz r0, inside the range for two different SF2 characters. The back frames sit just under the ink p10, which means further from the base. Cluster 2.7 px and ink share 42%, a little under SF2's density. 11 colours.

## Chapter 1 monsters, pass 1 (original designs)

The monsters are drawn from scratch, not reskinned. The enemy sheets' 24×24 frames sit in irregular blocks and have no 8-frame rows for `measure.py --base`. The brief allows either way, and an original needs no overlap check. Each sheet shows the map-size frames of an SF2 enemy of the same kind beside the sprite, found on the sheet by `present_mon.py`, for size and craft only. The measure table's ranges are SF2's heroes', so a beast that's lower or uses fewer colours shows up there as such.

### Hellhound (`mon_hellhound.py`)

- **Design:** from `monsters.json` ("a black hound with a furnace in its throat. Vessan's favourite"; bite and fire breath, immune to burning) and the storyboard (the hounds guard the shrine road, and their hearts become the surgery's divine fire).
- **The drawing:** a black hound in two fur tones, with fire in its open jaws, ember-red eyes, embers smoking off its spine and bone claws.
- **Heads:** one. SF2's Hell Hound has three, and the death dog has two, so each of the three reads apart.
- **Walk:** a quadruped's. The side pair is a stride (legs reaching) and a gather (legs under it, 1 px higher). The front and back pairs bob 1 px and swap legs. The front view's near paws reach a row lower than the far ones, for depth.
- **Measured:** 7 colours (under the heroes' 8–12: a black dog is mostly two fur tones). Height 18–20, lower than a standing hero. Cluster 2.7 px. One frame's ink share sits just under the heroes' minimum. The highlight is the furnace light, L 219.

### Death dog (`mon_death_dog.py`)

- **Design:** from `monsters.json` ("a two-headed hunting hound. Its bite festers"; immune to poison).
- **Body:** the hellhound's walking body and legs (it imports `mon_hellhound.py`), recoloured and given new heads. The den's two hounds read as kin but apart.
- **The drawing:** dun mangy fur in two tones with ragged tufts where the hellhound has embers, red eyes, pink gums, bone fangs and claws, a hint of ribs, festering green drool.
- **Two heads:** in the front view they sit side by side. In the back view, two pairs of ears. In profile the far head rides higher and further forward, laid behind the near one with its own ink.
- **Measured:** 7 colours, height 19–22, cluster 2.8 px, ink share 40%. The size study is SF2's Cerberus.

### Divine wisp (`mon_divine_wisp.py`)

- **Design:** from `monsters.json` (a spark of Vessan's rotten divinity that mends its master and hunts anything that threatens him; it flies) and B3 in the storyboard and `c1-shrine.json` (four sparks drift up to tend the elk: kill the healers first).
- **The drawing:** a white core in pale gold light, tarnished at the edge and mossy with rot (Vessan's own rot and tarnish), his blue glow, two dark eyes so it reads as a hunter, and flickering motes. In profile it streams a comet's tail of light.
- **Flight:** the spark bobs 1 px over a small detached shadow, and the motes move between the A and B frames (a flicker). The back view is the front without its eyes.
- **Measured:** 6 colours. Cluster 1.8 px and ink share 49%, both inside the heroes' p10–p90. Its area (138 px) is far under a hero's, as a small spark's should be.

### Imp (`mon_imp.py`)

- **Design:** from `monsters.json` (a small flying devil that darts in, stings and flits away) and the B1 alarm in `c1-gate.json` ("Imps, a swarm of them!"; Kivan's sting).
- **The drawing:** red skin, bone horns, yellow eyes, a fanged grin, a pot belly, claws, dangling legs, a stinger tail and crimson bat wings.
- **Flight:** the walk is a flap. The wings are raised in each pair's A frame and swept down in its B frame, as Luke's are, and the body rides 1 px lower on the downstroke, over a small detached shadow.
- **Layers:** the body and wings are separately outlined layers, stacked as the winged Azrael is. Wings go behind the body from the front and in profile, and over its back from behind.
- **Measured:** 6 colours. Ink share 50%, inside the heroes' p10–p90. Cluster 2.9 px (the membrane is flat crimson). Area 188 px, a small devil's.

### Lemure (`mon_lemure.py`)

- **Design:** from `monsters.json` ("the lowest of the devils: a slow lump of molten-looking flesh that follows orders and nothing else"; speed 1). It's also what crawls out of a spined devil's husk.
- **The drawing:** one lumpy head-and-body with two eye pits and a sagging mouth, stubby arms, and a base melting into a puddle. Its flesh cools through three tones, with hot cracks of glow.
- **Walk:** it has no legs, so it oozes: tall in each A frame, squashed 2 px lower and wider in each B frame. In profile it leans forward with an arm reaching.
- **Folds:** a `melt()` pass lays sag folds, drip lines and dabs only where a pixel is flesh, so the outline stays intact.
- **Measured:** 6 colours, cluster 3.2 px. Ink share 30%, under even the heroes' minimum: as a solid blob it has few parts for ink to separate.

### Spined devil (`mon_spined_devil.py`)

- **Design:** from `monsters.json` ("a bristling devil that throws its spines. When it goes down it bursts, and lemures crawl out of the husk"; on foot).
- **Body:** the imp's (it imports `mon_imp.py`), recoloured to a bruised red, so B1's devils read as one family. The imp's dangling legs become walking legs that reach the ground: the front and back pairs swap feet, the side pair strides and gathers, and each pair's B frame rides 1 px higher.
- **Quills:** a sawtooth mantle of bone quills, with ink between them, over its shoulders and back where the imp has wings. The quills are their own outlined layer: behind the body from the front and in profile, over its back from behind.
- **Measured:** 6 colours. Ink share 54%, the heroes' median. Cluster 2.8 px.

### Branded ogre (`mon_ogre.py`)

- **Design:** from `monsters.json` ("a hunting-path ogre branded with a celestial and an infernal mark. Hits hard and talks big"; speed 0) and the toll scene in `c1-paths.json` (O1).
- **The drawing:** a hunched brute. Its small head with a topknot, a heavy brow and tusks sits low between huge shoulders.
- **Brands:** a gold celestial brand on its right shoulder and a red infernal brand on its left, so both read from the front and from behind.
- **Gear:** a hide loincloth, and a club dragging from its right hand.
- **Walk:** the front and back pairs swap feet with a 1 px bob, and the side pair is a stride and a gather.
- **Shading:** a `muscle()` pass lays staggered shade dabs on its lit skin and a few ink muscle lines.
- **Measured:** 9 colours, height 24 (the tallest monster). Cluster 3.2 px and ink share 40%, both lighter on ink than SF2's heroes.

## Chapters 2 and 3, pass 1 (D-103)

Drawn the Chapter 1 way: an SF2 base body for pose, proportions and walk, everything that makes the character repainted, only the pure-black outline shared with the base. Left frames mirror right ones. Sheets in `.snaps/art/map/`. None of these characters has a portrait, so each is a fresh design from the lines quoted on its sheet; the assumptions are listed per character.

### Elder Sprigg (`npc_sprigg.py`), Chapter 2's guest hero

**Base:** Jaha, row 0 (the dwarf warrior with a shield and an axe). The down and up pairs run low (f6, f0) then high (f7, f1); the side pair is a pass (f2, high) and a stride (f3, low). The feet step as Jaha's do.

**Design sources:** `heroes/sprigg.json` (Elder: strike, healing word, barkskin; "a sturdy mender who strikes and shields"), `npcs.json`, the village and vale scenes in `c2-village.json` and `c2-vale.json` ("a staff in one hand and murder in his eyes"), canon-reference (the Great Toadstool Circle).

**Assumptions (no portrait):** vegepygmies as the D&D fungus folk, grey-green with leafy fronds; the white lichen beard to say "elder"; bark armour for barkskin; a toadstool-headed staff for the mushroom village. The stand-in palette's grey-green skin, white hair and brown trim are kept as a starting point.

**Kept from the base:** the short, broad build (a big head over a wide body on short legs), the arms out from the body, the walk timing.

**Repainted or redrawn:**
- **Head:** a fan of four fronds with lichen-white tips, split by ink with a centre part, where Jaha's helmet was. A sage face with a heavy ink brow and 1×2 eyes, a lit nose, a white lichen mustache and a long beard with sage strands to mid-chest.
- **Body:** bark pauldrons and bracers, mossy sage skin, a bark belt with a straw buckle, a straw reed kilt split by ink strands, stubby fungal legs and feet.
- **Staff:** a bark staff with a red toadstool head (spotted white, straw gills) in his right hand, the viewer's left in the front view, where Jaha carries his shield. Jaha's axe and shield are both gone; his left hand hangs empty. In profile the near arm and the staff are their own layer, held upright in front of him.

**Measured:** silhouette IoU 0.62–0.74 and ink IoU 0.22–0.33 against Jaha r0, inside the range for two different SF2 characters (the side frames sit just under the silhouette p10, further from the base). Cluster 2.0 px, ink share 47%, 9 colours, highlight L 232. Opaque area 345 px, raised by the staff.

### Kareth Varn (`npc_kareth.py`), the Warden Unyielding

**Base:** Jaha, row 2 (the plate knight holding a long weapon upright), **for proportions only.** Kareth never walks: he hangs from his pike at Pike Field until he lets go and fades. So his frames aren't a walk. Each facing shows him hanging, and each pair's B frame is a sag: the body hangs 1 px lower while the planted pike stays put, so an idle A/B loop reads as a man swaying on the shaft.

**Design sources:** `npcs.json` ("a paladin hung on a pike by an oath no one could break"), `c2-vale.json` ("a man in ruined plate hangs from a pike. His eyes open."), `c2-stream.json` (they bring him the helm, the plate and the spear; "He lets go of the pike").

**Assumptions (no portrait):**
- The pose: he grips the shaft above his head, arms raised in a Y, feet clear of the ground (a detached shadow).
- He hangs without his three relics, since the party finds them elsewhere: no helm (bare head, long grey hair), no breastplate (a faded crimson gambeson shows where it was, with a small gold sigil for the oath), no spear.
- What's left of his plate is battered steel: pauldrons, vambraces, tassets and greaves. His fists are bare.

**Layers:** the pike is its own layer. From the front it stands behind him and shows above his fists and between his feet. From behind it stands between us and his back, so its shaft runs down over his hair and gambeson. In profile it's at his back, and the near arm is its own layer, raised past his hair.

**Measured:** silhouette IoU 0.68–0.73 and ink IoU 0.24–0.31 against Jaha r2, inside the range for two different SF2 characters. 12 colours (the crimson's shade doubles as the rust's), cluster 1.7 px (SF2's median), ink share 48%. Opaque area 247 px and width 14–19: a hanging man is narrower than a standing one, and the side frames sit under the refs' minimum width.

### Pinto Gambino (`npc_pinto.py`)

**Base:** Rohde, row 0 (the short, stout inventor in goggles and a dome cap). All three pairs run high then low (f6/f7, f0/f1, f2/f3); the side pair is a pass (f2) and a stride (f3). The feet step as Rohde's do.

**Design sources:** `npcs.json` (a hapless halfling merchant, the party's punching bag, carrying a box he cannot speak about), `c2-departure.json` ("a small iron box, humming faintly"; "Pinto's lips press shut, as though sewn"), `c2-village.json` (he sets the box down by the fire; "Mm! Mm-mm.").

**Assumptions (no portrait):**
- A floppy felt hat, to set him apart from Thump's bare curly mop.
- His lips pressed shut drawn as one flat ink line. His raised brows over wide eyes say "nervous".
- The box hugged to his chest in both arms, with one pixel of glow for its hum.
- A merchant's pack and bedroll on his back. Big bare halfling feet.

**Kept from the base:** the short, stout build with a big head, the walk timing.

**Repainted or redrawn:**
- **Head:** a mustard felt hat with a dark band and a wide brim, dark curls split into locks by ink, Lyra A's face with the brows a row above the eyes, the flat mouth line. In profile an ink line parts his curls from his face. Rohde's dome cap, goggles and beard are gone.
- **Body:** a brown tweed coat (light and dark dabs) over a red waistcoat with a gold button line, a cream collar. Rohde's blue coat is gone.
- **Box:** grey iron with rivets and one glowing pixel, held at his chest. In front it's its own layer with his hands at its lower corners. In profile it's held out in front of him with the near arm wrapped round it (each its own layer). From behind, the pack and bedroll are their own layer.
- **Feet:** big and bare.

**Measured:** silhouette IoU 0.77–0.84 and ink IoU 0.29–0.37 against Rohde r0, inside the range for two different SF2 characters (the upper half: a short stout man is the base's shape). 8–11 colours per frame (12 in all), cluster 2.6 px (SF2's p90), ink share 45%, a little under SF2's p10.

### Sombra, the guest look (`npc_sombra.py`, `GUEST_PAL`)

Sombra joins as Chapter 3's guest (`heroes/sombra.json`, art id `sombra-guest`; B6 on the Myreshade). Checked as a party member beside Lyra and Azrael on grass at 1x, the Chapter 1 sprite loses her head into the ink outline, the known weakness from the first night. Her silhouette, the gold eyes, the staff and the robe read fine.

**The fix is palette-only.** `GUEST_PAL` lifts her two fur tones, `k` from `#383044` to `#544C6C` and `K` from `#6C6484` to `#9C94BC`: a slate fur with a cool sheen, as SF2 draws its dark characters in greys. The pixels are the Chapter 1 sprite's, untouched, and the Chapter 1 palette and build are unchanged. The sheet is `npc-sombra-guest-pass1.png`.

**Open question, not drawn:** as a guest she "strikes true" with a blade (`heroes/sombra.json`, `c3-river.json`), but the sprite still carries the librarian's orb staff and scroll. Giving her a blade means redrawing her hands and the staff layer.

### Jora (`npc_jora.py`)

**Base:** Sheela, row 0 (the lean monk with a ponytail). The down and up pairs run low (f6, f0) then high (f7, f1). The side pair is a stride (f2, low) and a pass (f3, high), kept in Sheela's order.

**Design sources:** canon-reference (a captive Caldrow who later runs the armory and the quartermaster's store), `npcs.json` (shadows Azrael with a machete), `c1-shrine.json` ("Is that the soul-blade? ... Can you teach me?"), `c3-town.json` (the machete on the smithy wall; "Sign for it, or I will know").

**Assumptions (no portrait):**
- A teal headscarf knotted at the nape. It's practical, it's not Sheela's ponytail, and a bright scarf keeps her near-black hair from sinking into the outline.
- Warm brown skin, after the stand-in palette.
- A leather jerkin over a cream shirt with rolled sleeves.
- The machete always in hand: Azrael's shadow.
- A ledger at her hip: the counter.

**Kept from the base:** the lean build, the arms held out from the body, the walk timing.

**Repainted or redrawn:**
- **Head:** the scarf with folds, its knot and two tails at the back (they trail behind her in profile), dark hair at her temples and nape, and Lyra A's face. In profile an ink line parts her hair from her face. Sheela's ponytail and blonde hair are gone.
- **Body:** a leather jerkin laced up the front over the cream shirt, a belt, teal trousers, leather boots. Sheela's green top and blue trousers are gone.
- **Machete:** hanging blade-down in her right hand (the viewer's left in the front view): a cream edge on grey steel. In profile the near arm and the machete are their own layer.
- **Ledger:** cream pages in a leather cover, held at her left hip.

**Measured:** silhouette IoU 0.72–0.76 and ink IoU 0.27–0.32 against Sheela r0, inside the range for two different SF2 characters. 10 colours, cluster 2.6 px (SF2's p90), ink share 46%, just under SF2's p10.

### The cursed founders: Sylvari and Solara (`mon_cursed_sylvari.py`, `mon_cursed_solara.py`)

The brief lists them with Chapter 3. The storyboard fights them in Chapter 4's B7, the shrine cellar. They're monsters in `monsters.json` (`cursed-sylvari`, `cursed-solara`), so their sheets carry the `mon-` prefix, but both are reskins with a base, so they're presented by `present_npc.py` with the overlap check.

**Base:** Taya, row 0 (the woman with long hair to the floor and a long dress), for both. The down pair runs low (f6) then high (f7), the up pair high (f0) then low (f1), and the side pair low (f2) then high (f3). Sharing a base makes the sisters read as a pair.

**Design sources:** `monsters.json` (Sylvari: "her gaze turns the living to stone, and her hair has a mind of its own"; Solara: "she was kind once, and some of that still shows"), `c4-cellar.json` ("a medusa and a lamia turn their heads"; "scales flake away like old paint"), and the freed founders in `npcs.json` (elves again: Sylvari keeps the shrine and the books).

**Assumptions (no portrait):**
- **Sylvari** is a legged medusa (as in D&D), in her old shrine-keeper's robe, faded. Her eyes glow: the gaze is drawn as light pixels, as Vessan's are.
- **Solara** is a serpent-bodied lamia (the cellar's "scales"), not D&D's lion-bodied one.
- The Lily is a sun-and-moon shrine (the mosaic, R4). So Sylvari carries silver (the moon) and Solara a faded sunset orange (the sun).
- The palettes start from the stand-ins: stone grey with green eyes for the medusa, tarnished gold for the lamia.

**Sylvari, repainted or redrawn:**
- Taya's floor-length hair becomes snakes: two rear from her crown, the rest are locks split by ink that end in two more heads at her shoulders, and from behind, two at her shoulder blades. Each head has a red eye.
- A grey-green stone face with two glowing eyes over ink hollows.
- The faded sea-blue robe with a silver collar and cord, scaled stone arms with claws, a ragged hem, scaled toes. Taya's pink hair and dress and her staff are gone.

**Solara, repainted or redrawn:**
- **Upper body:** copper hair parted in the middle, Lyra A's face with ink eyes (the kindness that still shows), a sunset wrap, and gold-scaled arms.
- **Serpent body (original):** below the waist, tarnished gold with dark diamonds and a cream belly. From the front it comes down, a back loop shows behind her, the coil crosses the ground, and the tail tip curls up. In profile it curves back from her waist and lies in a wave behind her.
- **Slither:** in each B frame her upper body rides 1 px higher and the coil swings to the other side. In the down and up views the coil is mirrored about column 12, so her waist stays put.
- **Overlap fix:** her first front frames sat at 0.86–0.88 silhouette IoU against Taya, at and over the p90: a wide coil on the ground is the long dress's shape. Widening the coil and moving the tail tip out past the dress brought them to 0.80–0.82.

**Measured** (`--base taya:0`):

| | Silhouette IoU | Ink IoU | Colours | Cluster | Ink share |
|---|---|---|---|---|---|
| Sylvari | 0.69–0.84 | 0.24–0.32 | 10 | 1.5 px | 46% |
| Solara | 0.61–0.82 | 0.24–0.34 | 10 | 1.9 px | 48% |

Both sit inside the range for two different SF2 characters. Solara's side frames sit just under the silhouette p10: further from the base.

## Chapters 2 to 4 monsters, pass 1 (original designs)

Drawn the Chapter 1 monsters' way: original designs, no SF2 base and so no overlap check, each sheet showing an SF2 enemy's map-size frames for size only. What's new is `mon_kit.py`, which gathers the helpers the Chapter 1 files each copied (`rows`, `stack`, `touch`, the B-frame `legs`, `finish`, the command line) and adds `mottle()`: a fixed-hash scatter that breaks a flat material into dabs of its shade, its light or ink, only on interior pixels so the outline stays whole. Each monster is textured on its A frames before the B frames are derived, so the texture rides the bob and doesn't shimmer. Left frames mirror right ones.

**Aimed at from the start,** after the Chapter 1 review: more ink (inner lines between every part), heads that stay lighter than the outline, two tones and dabs on every material, and silhouettes that differ within each fight.

### Starspawn grue (`mon_grue.py`)

- **Design:** `monsters.json` ("a small, bloated thing from the skyrock. It darts out of the dark and bites"; skirmisher, Gnash) and `c2-hollow.json` (the farmsteads shake with starspawn under a bruised dusk).
- **The drawing:** a bloated violet ball that is mostly mouth: no eyes, two brow creases over a grin of interlocking teeth, glowing specks on the hide, four stubby clawed legs. The glowing lure on a stalk is mine (a thing that darts from the dark, drawn as an anglerfish). In profile the lure arcs forward over the open jaws.
- **The starspawn family:** the grue, mangler and seer share one palette (violet in three tones, the glow, bone, the maw's reds) and differ in shape: a ball, wide arms on long legs, a tall bulb.
- **Walk:** each B frame rides 1 px higher with the legs under the body (side) or the outer pair lifted (front and back).
- **Measured:** 8 colours. Ink share 42% and cluster 3.5 px, both lighter on ink than SF2's heroes: the round hide has few parts to separate, and the creases, dabs and pores only partly make up for it. Height 21–22.

### Starspawn mangler (`mon_mangler.py`)

- **Design:** `monsters.json` ("four arms on a centipede's legs. It tears whatever it can reach"; brute, Four-Armed Rend).
- **The drawing:** an upright chitin torso, banded with ink, with three glowing eyes and bone mandibles. The upper pair of arms is raised with open claws, the lower pair reaches out to the sides. It rides the front of a centipede's body: from the front and behind, four legs a side fan out from the banded body; in profile the body runs back along the ground in segments on a row of eight legs, and both arms reach forward.
- **Light:** the first monster lit by `mon_kit.light()`, a system rather than hand dabs. Every chitin pixel whose right or lower neighbour is ink or empty takes the shade, every one whose left or upper neighbour is takes the light, and 1 px parts stay mid. So every banded part gets SF2's lit upper-left and dark lower-right.
- **Walk:** the upper body bobs 1 px over the legs, and the legs ripple (the tips a row up in front, the row of legs shifted a column in profile).
- **Measured:** 5–7 colours (it's all chitin). Ink share 51% and cluster 1.7 px, inside the heroes' p10–p90. 24 px wide, arms and legs to the frame's edges.

### Starspawn seer (`mon_star_seer.py`)

- **Design:** `monsters.json` ("a starspawn with too many eyes, watching from the back"; caster, Cold Gaze, a beam of starlight from range 3).
- **The drawing:** a tall bulb of a head, 15 px across, with one great eye in the middle (white, a glowing iris either side of an ink pupil, ink lids above and below) and six small eyes round it, two of them bloodshot. From behind, more eyes and ink veins. Below the bulb hangs a fringe of five tentacles with glowing tips. In profile the great eye sits at the front of the bulb, looking ahead, and the tentacles trail back as it drifts.
- **Hover:** each B frame rides 1 px higher and the tentacles sway to a new shape; the tips still touch the shadow.
- **Measured:** 6–7 colours, ink share 47–55% and cluster 1.9 px, inside the heroes' p10–p90. Height 23–24, the tallest of the three starspawn.

### Ghoul (`mon_ghoul.py`)

- **Design:** `monsters.json` ("one of the banner's dead, still hungry. Its claws numb the limbs"; brute, Numbing Claw) and `c2-vale.json` (the banner's buried dead rise in ranks). The banner is Kareth's, so its dead wear his crimson (`npc_kareth.py`'s gambeson).
- **The drawing:** a gaunt corpse in pallid grave-green, crouched low and wide. From the front its head hangs between hunched shoulders, with glowing yellow eyes and bared teeth, and its long arms arch down to claws on the ground either side. Ribs, a knuckled spine from behind, the rag of a crimson tabard at its waist, bent legs. In profile the back humps, the head juts forward low, and the near arm hangs to the ground in front, its own outlined layer.
- **Walk:** the front and back pairs sink 1 px and shuffle their feet; the side pair is a stride and a gather (1 px higher, legs together, the arm swung back).
- **Light:** `mon_kit.light()` on the skin and the rag.
- **Measured:** 7–8 colours, ink share 53–57% and cluster 2.4 px, inside the heroes' p10–p90. Height 18–19, crouched.

### Ghast (`mon_ghast.py`)

- **Design:** `monsters.json` ("a ghoul that kept more of its mind and all of its stench"; hunter, Stench Claw) and the banner's dead in `c2-vale.json`. "Kept more of its mind" is drawn as a corpse that still dresses as a soldier.
- **The drawing:** upright and tall (23–24 rows), in a rusted mail coif framing a gaunt, bruised violet face with ember eyes and teeth, mail over its shoulders, ribs, a crimson rag at the waist and Kareth's crimson cloak behind its arms, ragged at the hem. One claw is raised beside its head (in profile, reaching forward at head height). Green stench curls float beside it, each its own outlined layer.
- **Apart from the ghoul:** upright where the ghoul crouches, coifed where it is bald, violet with ember eyes where it is green with yellow ones, and the curls. The two fight together at the stream.
- **Mail:** a pass in `mon_ghast.py` lays the mail's shade on a checker over every interior mail pixel, so the coif reads as rings.
- **Walk:** the front and back pairs bob 1 px with the feet swapped; the side pair is a stride and a pass. The curls rise 1 px in every B frame.
- **Measured:** 11–12 colours. Ink share 41–50% (the cloak is a broad area, lighter on ink than SF2's heroes from behind), cluster 2.1 px.

### Kareth's lieutenant (`mon_lieutenant.py`, art id `lieutenant`)

- **Design:** `monsters.json` (`kareths-lieutenant`: "a flaming skeleton who never learned his captain had fallen"; boss; Ember Blade, "a burning sword in a dead hand", and Fireball; immune to burning) and `c2-stream.json` ("a legionnaire's skull rolls from the ash and clacks to attention").
- **The drawing:** a skeleton (bone in three tones, every rib and joint split by ink) in a legionnaire's bronze helm with cheek guards and a crimson transverse crest, ember eyes in the skull's sockets, bronze pauldrons and greaves, and the crimson sash and strips of Kareth's banner. A burning sword is held upright in his right hand (its blade a yellow core between orange edges, a bronze guard) and a fireball burns in his left. Fire licks up behind the helm and flickers between the A and B frames.
- **Layers:** the flames behind, then the body, then the sword arm and the fire hand, each outlined on its own. In profile the sword is held upright in front of his face and the fireball back at his hip.
- **Assumption:** the stream drops his blackened spear (Verity's Edge, Kareth's relic), but his abilities name a sword, so the sprite carries the sword; the spear isn't drawn.
- **Walk:** the front and back pairs bob 1 px with the feet swapped; the side pair is a stride and a pass.
- **Measured:** 10 colours, ink share 44–52%, cluster 2.4 px. Height 24 with the flames.
- `present_mon.py` entries may now set `mod` when the art id differs from the module name (not needed here: the sheet is `mon-lieutenant-pass1.png`, after the art id).

### Giant crocodile (`mon_giant_crocodile.py`)

- **Design:** `monsters.json` ("a river-lurker as long as a cart. It clamps, drags and rolls"; brute, Death Roll) and `c3-river.json` ("breaks the surface like a log that learned to hate"; it clamps onto Thump's leg and drags).
- **The drawing:** river-mud olive in three tones with a cream belly. In profile it fills the frame's width from tail to snout, 10 rows high: scute bumps and ink studs down its back, a yellow eye on its bump, a long jaw of jagged teeth around a red mouth, short splayed legs with bone claws. From the front the snout comes at you down the frame, narrowing to two nostrils, with teeth jutting from both edges, eye bumps on the head and the forelegs splayed out to the sides. From behind, a spine ridge of ink studs runs from the small far head down a broad back to a tail that tapers toward you.
- **Walk:** the legs alternate (the near pair steps a column forward in profile; one foreleg lifts in front, one hind leg from behind) and the tail swings: its tip lifts in profile, and from behind it swings out to one side and back.
- **Measured:** 5–9 colours (the front and back views show no belly or mouth), ink share 46–49%, cluster 2.7 px (a little over SF2's p90: broad olive areas). Height 13–21: the profile is 13 rows, the lowest of anything drawn.

### Giant snake (`mon_giant_snake.py`)

- **Design:** `monsters.json` ("thick as a thigh and quiet in the reeds. Its bite leaves a slow poison"; skirmisher, Venom Bite) and the river in `c3-river.json`.
- **The drawing:** a python lying in two coils, banded in gold with ink either side of every band, its neck rising in an S to a wedge head with red eyes. The throat and the front of the neck show the cream belly; from behind, the crown and neck carry gold marks instead. In profile the coils lie low and the neck rises to a head facing forward, with a forked red tongue.
- **Colour:** teal rather than grass green, so it reads on the grass tile at 1x (a first green pass blended into it). It shares only a coil with Solara the lamia, who has a woman's torso and a gold tail with dark diamonds.
- **Sway:** it doesn't walk; each B frame sways the head and neck a column to the side (and back and up in profile) with the tongue drawn in.
- **Measured:** 6–8 colours, ink share 41–44% (lighter on ink than SF2's heroes: the coils are broad), cluster 2.6 px.

### Greensong (`mon_greensong.py`), boss

- **Design:** `monsters.json` ("the eldest 'sister' and the cook: a night hag in a lovely apron. Morty is her dog"; boss, Hag's Claws and Cruel Whisper), `npcs.json` ("her apron is always clean") and `c4-cellar.json` ("Greensong cooks. Azirsa hosts. Morgana paints"). No portrait exists for her, so this is a fresh design.
- **Assumptions:** a night hag drawn blue-skinned with small horns and red eyes, after the D&D night hag; a wild white mane so her head stays lighter than the outline; the ladle for the cook.
- **The drawing:** stout, in a bell of plum skirt. A long nose between red eyes, a toothy grin, horns through the mane. A white apron with a pink bib edge, band and frill, one fist on her hip, the other raising a steel ladle beside her head. From behind, the mane falls to her waist and the apron's band ties at her back. In profile the hooked nose leads, the apron runs down her front and the ladle is raised forward over her head.
- **Folds:** `mon_kit.streaks()` lays ink fold lines down the skirt, wavy strand lines through the mane (`wave=3` steps each line a column every 3 rows) and scallops along the frill, before the light pass, so each fold gets a lit and a shaded side.
- **Walk:** each B frame bobs 1 px (down from the front and behind, up in profile) and the ladle rides with it.
- **Measured:** 11–12 colours. Ink share 36–48% and cluster 3.1 px: the apron and skirt are broad areas, lighter on ink than SF2's heroes even with the folds.

### Azirsa, hag form (`mon_azirsa_hag.py`)

- **Design:** `monsters.json` ("the sun-saluting host, with a hag's hunger underneath. She mends her sisters with what she drains"; support, Borrowed Beauty and Sun Salutation, "a radiant stretch that drains everyone close") and `c3-lily.json` (guests raise their arms to the morning and pale, while Azirsa glows). Her glamour's portrait (`tools/art-portrait/azirsa.py`) gives the cream sun hat with a rose, the gold hair and robe and the lawn-green eyes.
- **The drawing:** the glamour gone to rot. Tall and thin, both arms stretched up in the salutation past the brim of her sun hat, which is ragged, its rose wilted to a dark red. Lank straw hair, sallow green-grey skin, green eyes over a toothy grin, a faded ochre robe with folds and a ragged hem. From behind the straw hair hangs to her waist; in profile the brim juts forward over a hooked nose and her near arm reaches up and forward.
- **Colour:** a first pass kept the portrait's warm skin and gold robe, and she read as one warm mass at 1x; the skin went green-grey and the robe ochre so the face, hair and robe part.
- **Apart from her sisters:** the raised arms make her the tallest and widest-reaching of the three hags (24 rows, hands at the frame's corners), against Greensong's wide bell and Morgana's small hunch.
- **Walk:** each B frame sinks 1 px with the feet together, the arms riding down with it (the stretch breathing).
- **Measured:** 10–12 colours, ink share 35–50% (the back of the hat and hair is the lightest on ink), cluster 2.7 px.

### Morgana, hag form (`mon_morgana_hag.py`), boss (flees at zero)

- **Design:** `monsters.json` ("the youngest sister and the painter, fond of her own cleverness. She has diplomatic immunity, she says"; caster, boss, flees at zero) and `c4-cellar.json` (everyone sits for Morgana; the youngest and the vainest). Her glamour's portrait (`tools/art-portrait/morgana.py`) gives the rose beret and smock, the plum curls, the gold and the brush.
- **The drawing:** small and hunched. A rose beret cocked to one side over bushy plum curls (lifted a step from the portrait's so her head reads against the ink), a mauve face with gold eyes, a long nose and a toothy grin. A rose smock with folds, spattered with white and gold paint and a few ink drips. A long gold-handled brush raised like a wand, white bristles at its tip, and in the other hand a wooden palette with dabs of paint. In profile the beret cocks forward, the brush is raised forward and the palette is held back behind her.
- **Apart from her sisters:** the smallest body of the three, with the brush's long diagonal for her silhouette, against Greensong's wide bell and Azirsa's raised arms.
- **Walk:** the front and back pairs sink 1 px; the side pair is a stride and a pass. The brush and palette ride with her.
- **Measured:** 12 colours, ink share 35–49% (the back of the curls and smock is the lightest), cluster 2.2 px.

### Morty (`mon_morty.py`), on the hellhound's body

- **Design:** `monsters.json` ("Greensong's hellhound, and a very good boy to anyone she likes"; brute, Morty's Bite, "a good dog, in the worst sense", and Hellhound Breath) and `c4-lily.json` ("Morty growls").
- **Body:** the Chapter 1 hellhound's grids (`mon_hellhound.py`, imported), edited with `touch`, and its B-frame legs; the hellhound itself still builds pixel-identical. He's a hellhound, so the kinship is the point; what sets him apart is what Greensong gave him.
- **What makes him Morty:** a pink frilled collar in Greensong's apron pink, with a gold tag; his tongue lolling pink out of the furnace mouth; a tail held up and wagging with an ember at its tip (from behind it rises over his rump as its own outlined layer, swinging between A and B; in profile it curls up off his rump; from the front it pokes up behind his shoulder); and fur a step lighter than the hellhound's, the Chapter 1 fix for dark heads lost in the outline (as Sombra's guest look).
- **Not wired:** `monsters.json` gives Morty the art id `hellhound`, so the game shows the Chapter 1 hellhound for him. Using this sheet would need his art id changed to `morty` (not done: content is outside this tool's lane).
- **Measured:** 8–10 colours, ink share 40–46% and cluster 2.5 px, close to the hellhound's figures (it was light on ink too).

### Gargoyle (`mon_gargoyle.py`)

- **Design:** `monsters.json` ("a parlor ornament that was never ornamental. It does not move until you do"; guard, Stone Claws; immune to poison) and `c4-lily.json` ("on the mantel, a stone gargoyle opens its eyes").
- **The drawing:** a crouching grotesque in three stone greys. Its wings stay folded up behind its shoulders to two points, an ornament's pose, with ink ribs. Horns, a heavy ink brow over amber eyes (the eyes it opens), fangs, forearms planted in front with pale claws, haunches drawn up either side, clawed feet. Ink cracks and moss dabs on the stone. From behind the folded wings cover its back between the head and a short tail; in profile the head is thrust forward, a horn swept back, the wing rising behind.
- **Apart from the Chapter 1 devils:** grey stone and folded wings, against the imp's red spread wings and the spined devil's quill mantle.
- **Walk:** it creeps in its crouch: each B frame sinks 1 px (rises in profile) and shifts a foot.
- **Measured:** 6–7 colours, ink share 41–51%, cluster 2.3 px.

### Hag-hyena (`mon_hyena.py`)

- **Design:** `monsters.json` ("what a fallen hag becomes when the coven gives out. It is still laughing"; skirmisher, Cackling Bite) and `c4-lily.json` (Greensong's curse-laugh turns into a hyena's; Azirsa drops to all fours and cackles).
- **The drawing:** a spotted hyena in tawny fur. In profile its back slopes from high, maned shoulders down to a low rump, the head forward with its jaws open on a red mouth and teeth, a yellow eye, round ears, long forelegs and short hind legs. From the front the round-eared head laughs between the maned shoulders and forelegs; from behind the back slopes down toward you to the rump and the tail's dark tuft.
- **The hag in it:** yellow hag's eyes, and a rag of Greensong's plum dress caught round its neck.
- **Apart from the hounds:** tawny, spotted and sloped, against the hellhound, the death dog and Morty, which are dark and level-backed.
- **Coat:** a `mottle()` pass adds spots and shade dabs to the lit fur.
- **Walk:** the side pair is a stride and a gather (1 px higher, the legs under it); the front and back pairs sink 1 px with a foot lifted.
- **Measured:** 6–9 colours, ink share 40–45% and cluster 2.7 px, lighter on ink than SF2's heroes (broad tawny areas).

## The cave mouth on the Shrine Road, draft 1 (`obj_cave_mouth.py`)

The tile pass left the den entrance as a brown square beside a grey one: one `c` (cave floor) and one `X` (cave wall) per row at x 19–20, y 20–21, at the east end of the road between two rock outcrops (`.snaps/art/tiles/NIGHT-SUMMARY.md`, item 3).

- **An object, not a tile.** A new tile would need a new terrain id and map char, and the maps are another lane's. So this is an object draft, as the brief allows.
- **Placement (for the coder):** an entity on `shrine-road`, kind `object`, art `cave-mouth`, at `{x: 19, y: 20}`, drawn 48×48 from that cell's top-left over the four cells. The `den-mouth` spot (19, 20) then stands in the opening. The terrain under it stays `c` and `X`, so walking is unchanged. `out/obj-cave-mouth.json` holds the palette, the 48 rows and this placement. It isn't wired in: `objects.ts` and the map aren't this lane's.
- **Drawn in the tile artist's style,** using `tools/art-tiles` read-only: the shared tile palette, their grass and cave-floor tiles for the ground, their `shade_balls` for the rock (the rock ramp `opqrs`, with bigger lumps so it reads as a crag rather than one more boulder), a 1 px ink outline as objects take, moss on the top rim, ink cracks, and a contact shadow on the grass.
- **The drawing:** a rock mass with an arched opening facing west, toward the road. The dark deepens from the cave floor's brown at the lip to black at the back; a dark band runs under the overhang, with a lit lip on its edge. On the threshold, a scorch and a few outlined bones and a skull: the hellhounds' den.
- **Colours:** 18 across the object, 8–14 in each 24×24 cell (the tile rule is at most 15 per tile).
- **Seen:** on the real map with the exported tiles and their edges, before and after, at 2x, in the draft sheet.

## Chapter 5, pass 1 (D-103)

The palace at Emberspost and the Goldwarren. Characters are drawn the Chapter 1 way (an SF2 base body for pose, proportions and walk, everything that makes the character repainted); monsters are original designs on `mon_kit.py`. Left frames mirror right ones. Sheets in `.snaps/art/map/`.

### Lady Rowena, the guest look (`npc_rowena.py`, `GUEST_PAL`; art id `rowena-guest`)

Rowena fights with the party in the palace garden (`heroes/lady-rowena.json`, `encounters/palace-garden.json`). Checked beside Lyra and Azrael on grass at 1x, the Chapter 1 sprite lost her head, the first night's known weakness: near-black locs and dark skin inside black ink, and the locs' checker read as a mail coif. Two drawing faults made it worse, so this is a palette fix plus two shared fixes, not a palette swap alone:

- **The front face was off-centre.** In the down frames the crown, fringe and eye row sat a column left of the body (centred on 12, the chin and body on 13), so a lock covered her right cheek and the face read as a slit. The head's rows 1–7 are redrawn centred on 13 with Lyra A's face (`#S#S#S#` eye row, `#S#s#S#` under it, `#sSs#` chin).
- **The locs hang as strands.** `strands()` gives every locs pixel the lit tone on odd columns and the dark on even ones, after the outline and before the mirror, so the hair runs in vertical ropes instead of a checker.
- **`GUEST_PAL`:** the locs become a deep navy with a blue sheen (`h` `#2A3A6C`, `H` `#5C74B4`), the 16-bit way of drawing black hair; the skin comes up one step (`S` `#C08A5A`, `s` `#7C4A30`) so the face is the lightest thing on her head. The plate, tabard and gold are unchanged.

The two drawing fixes are shared, so the Chapter 1 NPC (`PAL`) changes too: same face fix and strands, its own near-black locs. Its sheet `npc-rowena-pass1.png` was rewritten. **Measured (guest):** silhouette IoU 0.59–0.75 and ink IoU 0.24–0.28 against Lemon r0 (unchanged, inside the range for two different SF2 characters), 11 colours, ink share 44% (the back view 37%, just under SF2's minimum, as before), cluster 2.2 px.

### Duchess Lyla O'Rin (`npc_duchess.py`)

**Base:** Karna, row 1 (the long-robed woman with a staff). The down and up pairs run low then high; the side pair is a stride then a pass, as Karna's do.

**Design sources:** `npcs.json` ("Lyla O'Rin, Duchess of Emberspost, a woman with a poisoned cup and a plan"), canon-reference (Emberspost's rulers, S14), the session digest (heavy metal in her wine; she later fakes her death), `c5-palace.json` ("The truth is in a cup somewhere").

**Assumptions (no portrait):** a court gown in crimson and gold, after the game's placeholder palette for her; dark hair up under a coronet; the cup as her signature, with one green pixel for what is in it.

**Kept from the base:** the long robe to the ground, the build and the walk timing.

**Repainted or redrawn:**
- **Head:** dark plum hair up in a bun, a lit arc on the crown rather than a checker (the lesson from Rowena), a gold coronet with a pearl, a curl at each temple, Lyra A's face. Row 1 is left clear so the B frames' lift keeps an outline above the bun.
- **Gown:** crimson with puffed sleeves, a pearled gold neckline, gold lacing and girdle, gold cuffs, and a skirt belled out at the hem in ink folds. The crimson's three tones come from `mon_kit.light()`, the first character lit by it.
- **The cup:** a gold goblet in her right hand, the viewer's left from the front, its own outlined layer. From behind it moves to the viewer's right (shifted a column, since the mirror turns about 11.5). In profile the near arm is its own layer and holds the cup forward. Karna's staff is gone.

**Measured:** silhouette IoU 0.74–0.84 and ink IoU 0.28–0.34 against Karna r1, inside the range for two different SF2 characters (the first front frames sat at 0.86, the range's p90, so the hem was belled out). 10–11 colours, ink share 47% (the back view 40%), cluster 2.2 px, highlight L 193–241 (the pearls are the only near-white).

### High Priest Hiccup (`npc_hiccup.py`), the palace relearner

**Base:** town folk, row 2 (the short old man with a staff). His height (19 rows from the hood to the shadow) is the base's, which suits a gnome beside the human cast. The down and up pairs run low then high; the side pair is a stride then a pass.

**Design sources:** `npcs.json` ("a gnome, High Priest of the Raven Queen at Emberspost, and the one healer in the palace the party can trust with a bed"; rest, save, relearner), canon-reference (the Duchess's three healers, S15), `c5-palace.json` ("The Raven Queen keeps this temple open to anyone who is tired. Sit down.").

**Assumptions (no portrait):** violet robes, white hair and gold trim, after the game's placeholder palette for him; a raised hood; a raven perched on his staff for the Raven Queen; the big nose and bushy brows for a gnome.

**Kept from the base:** the short, robed build, the long white beard and the staff carried upright, the walk timing.

**Repainted or redrawn:**
- **Head:** a raised violet hood (its light pair: lit and mid), bushy white brows over 1×2 eyes, a three-pixel nose over a white mustache, a long beard to mid-chest with grey strands. The head is the lightest part of him.
- **Robe:** dark violet with a gold stole either side of the beard, wide sleeves, round toes under the hem, ink folds (the back's added with `mon_kit.streaks()`). The robe's lit tone is the hood's middle; both are lit by `mon_kit.light()`.
- **Staff:** gold, in his left hand, the viewer's right from the front (the base carries it on the other side), with the hand closing over the shaft as its own layer. A raven perches on the knob: a gold beak, a white eye, a dark body. In profile he holds it upright in front of him, the near arm its own layer crossing in front of the beard.

**Measured:** silhouette IoU 0.72–0.77 and ink IoU 0.24–0.31 against town folk r2, inside the range for two different SF2 characters. 9–10 colours, ink share 47%, cluster 2.9 px (over SF2's p90: the robe's back and the hood are broad violet areas even with the folds), highlight L 247.

### Foreman Uzoma (`npc_uzoma.py`)

**Base:** Randolf, row 1 (the horned dwarf with a shield). The down and up pairs run low then high with the boots swapping; the side pair is a stride then a pass.

**Design sources:** `npcs.json` ("Foreman of the Goldwarren, a dwarf whose mine has gone wrong. Keeps the camp, and the rest point"), the session digest (he reports a golden scaled creature and a missing keg of mercury; he replaces the diamond).

**Assumptions (no portrait):** a miner's brass helmet with a lit lamp and a pick for the mine; a leather vest over a blue work shirt for a working foreman; deep brown skin (his name) under an iron-grey beard, so the head reads light against the ink.

**Kept from the base:** the short, broad dwarf build and stance, the walk timing.

**Repainted or redrawn:**
- **Head:** a brass helmet with a brim and a lamp burning on its brow (the flame is brass and white), bushy grey brows, 1×2 eyes, a broad nose, a big iron-grey beard over his chest. Randolf's horned helm is gone.
- **Body:** a leather vest over a blue work shirt with rolled cuffs, a brass-buckled belt, blue trousers, boots. Light by `mon_kit.light()`; `tex()` lays `mottle()` scuffs on the leather, strands in the beard and dents in the brass on the A frames before the B frames are derived.
- **Pick:** resting on his left shoulder, the viewer's right from the front, his hand closing over the haft as its own layer; from behind on the viewer's left; in profile its head shows over his shoulder behind him and the near hand holds the haft at his hip. Randolf's shield is gone.

**Measured:** silhouette IoU 0.62–0.72 and ink IoU 0.26–0.33 against Randolf r1, inside the range for two different SF2 characters (the side frames sit just under the p10, further from the base). 11 colours, ink share 47%, cluster 3.1 px (over SF2's p90: the helmet, vest and beard are broad areas, and `mottle()` only reaches pixels with four same-material neighbours, few in 3 px wide parts).

### Vero (`npc_vero.py`), the Goldwarren's bench

**Base:** Kazin, row 1 (the slim robed mage). The down and up pairs run low then high; the side pair is a stride then a pass.

**Design sources:** `npcs.json` ("The mine's accountant and, when asked, its alchemist. Vero's bench fits gear and runes"; the blacksmith service), `c5-goldwarren.json` ("Vero. Accounts. I also solder and brew, if asked nicely."; the ledger that tracks mercury to a Dawnfather cleric), the session digest (the elementals come to seize the ledger and silence Vero; Vero later becomes the party's assistant).

**Assumptions (no portrait):** the sources give no sex or race, so Vero is drawn human and kept neutral: short hair, a work apron, trousers. Flagged for review. The ledger is the signature (the plot turns on it); the leather apron says the bench. Copper hair, so the head reads off the ink.

**Kept from the base:** the slim, upright build and the walk timing.

**Repainted or redrawn:**
- **Head:** short copper hair split into locks (with `mottle()` darks), Lyra A's face. Kazin's hood and hair are gone.
- **Body:** a cream shirt with rolled sleeves under a leather work apron with a stitched pocket; from behind, the apron's straps cross over the shirt and tie at the waist. Dark green trousers, boots. Kazin's robe is gone.
- **The ledger:** green with a dark spine and cream page edges, held against the left hip (the viewer's right from the front, the left from behind), the hand under it; in profile it's tucked under the near arm, which is its own layer. Kazin's staff is gone.

**Measured:** silhouette IoU 0.70–0.79 and ink IoU 0.21–0.31 against Kazin r1, inside the range for two different SF2 characters. 10 colours, ink share 46% (the back 39%), cluster 3.7 px (over SF2's p90: the hair and apron are broad), width 13–18 (the profile is narrower than the refs' minimum: a slim figure with nothing held out).

### Ethereal scorpion (`mon_ethereal_scorpion.py`), original

- **Design:** `monsters.json` ("a scorpion half in another world: it blinks out, and in again at your elbow"; skirmisher, Phase Sting, poisons) and `c5-garden.json` ("pale scorpions blink in and out of the hedges, half in this world and half in another"). Two of the four in `palace-garden` start hidden (until adjacent or damaged); hiding is the engine's, and the sprite is the seen state.
- **The drawing:** pale violet chitin (lit and shade from `mon_kit.light()`, a darker tone at the joints), two pink eyes, open pincers, the tail arched over its back to a pink stinger. In profile the long low body runs on four legs with the claws forward and the tail curling up from the rear to hang the stinger over its head: the classic read, and the view that carries it. From the front the claws reach toward you at the bottom corners, three legs a side, the tail rising over the back; from behind the back is banded in ink and the tail rises from the rear, nearest to you, as its own layer.
- **Half in another world:** `phase()` scatters cyan glints over the chitin with `mottle()`, thicker toward the top of the frame (the tail and rear), so it reads as fading out at one end. The outline stays pure black.
- **Walk:** it scuttles: the body and tail ride 1 px up over the legs and claws (front and back); in profile the body rises and the legs ripple a column.
- **Measured:** 6–7 colours (all one chitin), ink share 49–64% and cluster 1.6 px, inside SF2's range: the legs and joints give the ink plenty to separate. Height 19–23 (low in profile), width 22–23.

### Invisible stalker (`mon_invisible_stalker.py`), original

- **Design:** `monsters.json` ("a hunter of air. Nobody has ever seen one. Nobody has needed to twice"; hunter, flying, Unseen Blow) and `c5-garden.json` ("the leaves bend where it steps"; "the stalker's shimmer goes out like a lamp"). In `palace-garden` it starts hidden until an ability, damage or adjacency shows it, so the sprite is what shows when it's seen: the shimmer.
- **The drawing:** a hunched shape of wind: a small head with pale yellow eyes sunk between broad shoulders, ink swirls winding across its chest and back (wavy `mon_kit.streaks()` lines and hand-drawn arcs, with a deep blue inside them), arms of gust ending in heavy fists (Unseen Blow), and the lower body narrowing into a whirlwind that ends above the ground, over a small detached shadow. In profile it hunches forward with the near fist thrust ahead and the whirl streaming back and down.
- **Colour:** air in three pale tones (lit and shade by `mon_kit.light()`), the deep blue and the eyes: nothing warm, so it reads as the garden showing through, and it's apart from the warm or violet monsters around it (the scorpions are violet and pink).
- **Hover:** each B frame rides 1 px higher and the whirl's tip swings to the other side of the centre line.
- **Measured:** 5–6 colours, ink share 40–49% (under SF2's p10 on average: a body of wind has few parts, and the swirl lines only partly make up for it), cluster 1.9 px, height 22–23.

### Elemental warrior (`mon_elemental_warrior.py`), original

- **Design:** `monsters.json` ("a soldier of flame and slag, called up in the deep to guard what the mine is hiding"; brute, Ember Blade, "a blade of living coals") and `c5-goldwarren.json` ("a figure of slag and flame holds a bound dwarf by the collar"; "the warrior folds into slag").
- **The drawing:** a bulky soldier of black slag plates in three greys (lit by `mon_kit.light()`), split by glowing magma seams and pocked with ink cracks (`mottle()` on the A frames), heavy fists, thick legs. Its head is a fire in three tongues with white-hot eyes and no face. The blade is a broad bar of coals with a white-hot edge, its own layer, held low from its right fist and angled down and out; in profile it's held forward and down in front of its legs.
- **Apart from Kareth's lieutenant,** the other burning swordsman: the lieutenant is a bone skeleton in a bronze helm and crimson, sword held upright; this is dark, bulky and faceless with the blade held low.
- **Walk:** the front and back pairs bob 1 px with the legs swapped; the side pair is a stride and a pass.
- **Measured:** 8 colours, ink share 41–49%, cluster 2.0 px, height 22–24.

### Earth elemental knight (`mon_earth_elemental_knight.py`), original

- **Design:** `monsters.json` ("fitted stone in the shape of a knight. It waited in the wall until the party was past"; guard, Stone Hammer, "a fist of fitted stone"); in `goldwarren-cavern` it's the one enemy that starts asleep.
- **The drawing:** a blocky knight of fitted sandstone in three warm tones (lit by `mon_kit.light()`), every block set off by an ink mortar line, with moss in a few joints. A bucket helm with a vented chin guard and amber eyes in the visor slit, broad block pauldrons, a torso and belt of blocks, block legs. Its right arm ends in a huge stone fist (the viewer's left from the front), and a kite shield with a moss inlay rides its left arm; both are their own layers. From behind the shield's back shows on the viewer's left; in profile its rim shows behind the knight and the near arm swings the fist forward.
- **Apart from the cavern's other elementals and the gargoyle:** warm sandstone and moss, against the elemental warrior's black slag and fire and the gargoyle's grey.
- **Walk:** the front and back pairs bob 1 px with one foot lifted; the side pair is a stride and a pass.
- **Measured:** 5–6 colours (it's all one stone), ink share 40–49%, cluster 2.0 px, height 23–24.

### Auromvax (`mon_auromvax.py`), original

- **Design:** `monsters.json` ("a golden metal-eater, thought extinct. What it eats, it bursts into raw magic"; hunter, Metal-Eater Bite and Raw Magic) and `c5-goldwarren.json` ("something golden and scaled has been eating my tunnels").
- **The drawing:** a golden pangolin: a high arched back of overlapping scales, the head low at the front with a white eye and a long snout open on white teeth, short clawed legs, a heavy tail sweeping down behind. Two feathered antennae (a rust monster's, tasting for metal) curve forward with raw magic sparking at their tips in magenta and cyan. From the front the snout comes at you between the eyes, the antennae up, the round scaled body spreading behind; from behind the scaled dome with the tail coming toward you.
- **Scales as a system:** `scales()` sets an ink point on every other row, every fourth column, staggered by two each course; `mon_kit.light()` then lights the pixel below and right of each point and shades the one above and left, so each point reads as a scale's edge. The face is kept clear of it.
- **Apart from the giant crocodile,** the other low four-legged beast: gold, arched and round-backed with antennae, against the crocodile's flat olive length.
- **Walk:** the body rides 1 px up over the legs (front and back); in profile the legs shuffle a column. The sparks change places between A and B.
- **Measured:** 6–7 colours, ink share 47–55% and cluster 1.9 px, inside SF2's range. Height 18–20, under the heroes' (a low beast), width 23.

### Fire mephit (`mon_fire_mephit.py`), original

- **Design:** `monsters.json` ("a cinder imp with a message to carry, and no wish to stay for the reply"; skirmisher, flying, flees at zero; Cinder Claws) and `c5-goldwarren.json` ("it spits a fistful of cinders and is gone up the shaft"; one is left blinded and spitting).
- **The drawing:** a small imp of fire: a crest of three flame tongues, white-hot eyes and a toothy grin, an ember body (orange, lit to yellow and shaded to red by `mon_kit.light()`) with its arms in and legs tucked, little charcoal bat wings with a lit rib. Its message is a rolled cream scroll with a red seal, clutched in its right hand (the viewer's left from the front); in profile it's held to its chest as it flies forward, the crest flaring back and the legs trailing. It hovers over a small detached shadow.
- **Layers:** the wings are their own layer behind the body, so the B frame can flap them: each B frame rides 1 px higher with the wings raised.
- **Apart from Chapter 1's imp:** smaller, orange and yellow with charcoal wings, against the imp's red body and big crimson spread wings.
- **Measured:** 7 colours, ink share 42–54%, cluster 2.0 px, height 20–21 (a small flyer).

## The suspects and Chapter 6, pass 1 (D-103)

The Duchess's two other healers, who carry from Chapter 5 into Chapter 6, and Chapter 6's monsters. Characters are drawn the Chapter 1 way (an SF2 base body for pose, proportions and walk, everything that makes the character repainted) on `mon_kit.py`'s layers and light. Left frames mirror right ones. Sheets in `.snaps/art/map/`.

### Vicar Xona (`npc_xona.py`)

**Base:** Sarah, row 0 (the robed priestess with a staff). The down and up pairs run low then high; the side pair is a stride then a pass.

**Design sources:** `npcs.json` ("A half-orc Moonweaver, the Duchess's healer of the Moon. Watchful and quiet."), canon-reference (the Duchess's three healers, S15), `c5-palace.json` ("I weave the moon into her sleep, not into her wine."), `c6-canal.json` ("Moonweaver on the robes"; her satchel "tied in moon-grey ribbon"), `c6-palace.json` ("Xona ran past me holding her skirts").

**Assumptions (no portrait):** a woman (the dialogue says "her"); a midnight-blue robe, near-black hair and grey-green skin after the game's placeholder palette for her (its robe is a blue-violet; it's pushed toward blue to keep her apart from Hiccup's violet); a staff with a crescent moon and a circlet for the Moonweaver; small tusks and pointed ears for the half-orc; the hair drawn back into one plait, so the face shows and the back view has a shape.

**Kept from the base:** the long robe to the ground, the staff carried upright on the viewer's right from the front, the walk timing.

**Repainted or redrawn:**
- **Head:** near-black hair with a moonlit grey arc on the crown (no checker), a moon-grey circlet with a white crescent on the brow, pointed ears out at the sides, Lyra A's face, and two white tusks in the chin row. Sarah's long hair and hood are gone; from behind, the hair gathers at the nape into a plait down to the belt, tied off with a moon-grey ribbon (its own layer); in profile the plait hangs behind her.
- **Robe:** midnight blue with a moon-grey collar and a stole down either side of the front, a white crescent at the breast, moon-grey cuffs and a cord belt, the skirt straight to the ground in ink folds. Lit by `mon_kit.light()`.
- **Staff:** a white crescent moon on a moon-grey shaft, its own layer, the hand closing over the shaft as another; from behind it's on the viewer's left; in profile the near arm (its own layer) holds it upright in front of her.

**Measured:** silhouette IoU 0.69–0.77 and ink IoU 0.21–0.28 against Sarah r0, inside the range for two different SF2 characters (the ink sits under the p10 and over the minimum). 10 colours, ink share 49% (44–53), cluster 2.7 px (just over SF2's p90: the robe's broad blue), highlight L 248.

### Father Assam (`npc_assam.py`)

**Base:** Kazin, row 2 (the robed mage with a staff). The down and up pairs run low then high; the side pair is a stride then a pass.

**Design sources:** `npcs.json` ("A priest of the Dawnfather, the Duchess's healer of the Sun. Bitter, and angrier than he should be."), canon-reference (S15), `c5-palace.json` ("The sun heals what the gods have not yet taken. Do not look at me."), `c6-canal.json` ("The censer drops from his hand"; "Horns push through his hood"; "the horns are only a priest's grey hair again"), the gear `assams-censer`.

**Assumptions (no portrait):** a man past middle age; a saffron robe and hood with white trim after the game's placeholder palette for him (its hair is brown; the canal scene's grey hair wins); a short grey beard and heavy brows for the bitterness; the censer as his signature, carried in the hand Kazin leaves empty. The mace he fights with (`dawnfire-mace`) isn't drawn.

**Kept from the base:** the robed build to the ground, the walk timing.

**Repainted or redrawn:**
- **Head:** a raised saffron hood with a white rim over the brow and deep shade inside at the cheeks, grey temples, heavy brows over 1×2 eyes, a short grey beard with a three-pixel mouth line in it. Kazin's bare blond head is gone. From behind the hood falls to a point between the shoulder blades over a white V.
- **Robe:** saffron (lit by `mon_kit.light()`), a white V from the neck to a gold sun clasp at the breast and on below it, white cuffs, a gold rope belt, the hem belled a little in ink folds (belled further at the back to keep the back view clear of the base). Kazin's white collar and blue robe are gone.
- **Censer:** gold, on a short chain from his right hand (the viewer's left from the front, the right from behind), a coal showing in its window; the hand and censer are one layer. In the B frames it swings a column out. In profile the near arm (its own layer) holds it out in front of him. Kazin's staff is gone.

**Measured:** silhouette IoU 0.75–0.85 and ink IoU 0.26–0.31 against Kazin r2, inside the range for two different SF2 characters (the back view, first at 0.86, the range's p90, had its hem belled out; it now sits at 0.85). 8–9 colours, ink share 44% (39–49; under SF2's p10: the robe and hood are broad), cluster 3.1 px (over SF2's p90), highlight L 247.

### Father Assam, boss form (`npc_assam.py`, `build_devil()`; art id `father-assam`)

- **Design:** `monsters.json` ("The Duchess's healer of the Sun, bargained into a devil. He did all of it of his own free will."; boss, Dawnfire Mace and Infernal Pact) and `c6-canal.json` ("Horns push through his hood. His shadow stands up without him"; "The sun is a furnace. I serve a better one!").
- **The drawing:** the priest's own eight frames, so the turn reads as the same man: two dark horns with a lit ridge pushed out through the hood's sides (in profile one curls forward over the brow), their own outlined layers riding the B frames' bob; the upper half of each eye burning yellow (`E`); `DEVIL_PAL` turns the saffron to devil's red, the skin ashen and the white trim to a scorched cream. Red follows the game's placeholder for the boss. The censer stays in his hand.
- **Measured:** 10–12 colours, ink share 45% (40–50), cluster 2.8 px. Same base overlap as the priest (the horns only add pixels).

### Brimstone lemure (`mon_brimstone_lemure.py`), on the Chapter 1 lemure

- **Design:** `monsters.json` ("A lump of the lowest devil, called up and left to burn."; brute, Brimstone Fist); two of the four devils that climb off Assam's shadow at B12 (`canal-shrine`, `c6-canal.json`).
- **The drawing:** `mon_lemure.py`'s frames (the slumped lump, eye pits, drooping mouth, the base melting into a puddle), its keys kept and its palette turned to an ash crust in three tones with burning orange cracks and a sulphur-white hottest crack, after the game's placeholder for it (ash browns and a sulphur glow). `crust()` breaks sulphur crystals over the lit crust with `mon_kit.mottle()`; three small flame tongues lick off its head (pasted before the lemure's 2 px drop, so the B frame's squash carries them).
- **Apart from the Chapter 1 lemure:** ash and sulphur with a flame crown, against its molten orange.
- **Measured:** 7 colours, ink share 30% (the Chapter 1 lemure's weakness: a blob has few parts for ink to separate), cluster 2.7 px.

### Pit imp (`mon_pit_imp.py`), on the Chapter 1 imp

- **Design:** `monsters.json` ("A cinder with wings and a sting. It is the one that laughs."; skirmisher, flying, Pit Sting); the other two of Assam's devils at B12; Rooker's Hideous Laughter curls them up (`c6-canal.json`).
- **The drawing:** `mon_imp.py`'s frames, its keys kept: a charcoal hide in two tones cracked with embers (`mon_kit.mottle()`), the wing membrane a glowing ember red, the horns, claws, teeth and stinger a burning pale, yellow eyes; the front's fanged mouth opens into a full row of teeth for the laugh. The placeholder's crimson is kept only in the wings.
- **Apart from the Chapter 1 imp and the fire mephit:** charcoal body with ember wings, against the imp's red body and crimson wings and the mephit's orange body and charcoal wings.
- **Measured:** 5–7 colours, ink share 50%, cluster 2.6 px.

### The Seven Eyes cultists (`mon_seven_eyes.py`; art ids `seven-eyes-assassin`, `seven-eyes-crossbow`, `seven-eyes-hexer`)

The Majilis cell (B11, `mushin-majilis`). One hooded body with three weapons and three palettes, as the cell is one order with three jobs. Presented by `present_npc.py` (`seven-eyes-assassin`, `seven-eyes-crossbow`, `seven-eyes-hexer`) with the base check.

**Base:** Slade, row 1 (the hooded ninja). The down pair runs high (f6) then low (f7), the up pair low (f0) then high (f1), and the side pair is a stride (f2, low) and a pass (f3, high). The robed hexer keeps the timing; its hem stands in for the legs.

**Design sources:** `monsters.json` ("A cultist in grey, with seven pale eyes stitched on the hood. They strike from the benches."; "A gallery sniper, patient as a moth at a lantern."; "The cell's voice. It prays to something that has no name, and the moon looks away."), `c6-majilis.json` ("Every bench in the chamber unfolds into a grey figure with seven pale eyes stitched on its hood"; "seven moon-phases burned on its wrist"), `c6-palace.json` (the seven-eyed sigil burned on the dock).

**Assumptions (no portrait):** the seven eyes are single pale pixels: from the front they ring the hood's opening, and from behind they make a rosette, one in the middle and six round it, which doubles as the sigil. The face is in the hood's shadow (skin shade with ink eyes, the nose and chin lit). The moon-knife is drawn as a crescent blade, the marksman carries a crossbow (the art id), and the hexer's staff is topped with an eclipse (a black disc in a pale corona) for "the moon looks away". The palettes follow the game's placeholders: grey with a violet cast, teal-grey, indigo.

**Kept from the base:** the small, slight build (a 9-row head on a short body), the crouched stance with the knees out, the walk timing.

**Repainted or redrawn:**
- **Head:** a soft-pointed cowl where Slade's ninja hood and rat ears were; an ink line parts it from the mantle (from behind it falls to a point on the back). The face in shadow inside it, and the seven eyes.
- **Body:** a short mantle over the shoulders with a V hem, a dark tunic, a leather belt with the cell's buckle in the accent colour, dark trousers and small leather boots. The arms are their own layer. Slade's blue gi, sash and grey legs are gone. Lit by `mon_kit.light()`.
- **Assassin:** two crescent moon-knives, pale blades with steel backs, held low in both hands and curving out; in profile the near one is held forward and the far one shows behind the hip.
- **Marksman:** a crossbow held across the chest, a steel prod on a leather stock, the arms drawn in to hold it; in profile it's aimed forward with a pale bolt tip. From behind, a quiver of bolts with gold fletching rides the back over the far shoulder, and the prod's ends show either side.
- **Hexer:** the robe let down to the ground over the legs in ink folds, and the eclipse staff in the hand on the viewer's right (left from behind, in front in profile), taller than the hood.

**Measured** (against Slade r1, inside the range for two different SF2 characters; silhouette p10–p90 0.63–0.86, ink 0.24–0.39, minimum 0.20):

| Kind | Silhouette IoU | Ink IoU | Colours | Ink share | Cluster |
|---|---|---|---|---|---|
| assassin | 0.67–0.74 | 0.26–0.29 | 9–11 | 51% | 2.5 px |
| marksman | 0.69–0.75 | 0.27–0.35 | 9–10 | 53% | 2.9 px (over SF2's p90: the broad teal hood) |
| hexer | 0.65–0.75 | 0.20–0.30 | 8–10 | 47% | 2.6 px |

The hexer's back view sits at the ink minimum (0.20), further from the base: its robe hides Slade's legs.


## Chapter 7, pass 1 (D-103)

The Firewatch island: the guest hero, the sky-ship's triton guards and captain, and Chapter 7's monsters (B13 `courtyard`, B14 `night-siege`). Characters are drawn the Chapter 1 way (an SF2 base body for pose, proportions and walk, everything that makes the character repainted) on `mon_kit.py`'s layers and light. Left frames mirror right ones. Sheets in `.snaps/art/map/`. No portrait exists for anyone here, and `planning/questions.md` P-34 leaves Deft's, Dagas's and Uthe's looks open: every look below is an assumption to confirm or veto.

### Deft (`npc_deft.py`; art ids `deft` and `deft-guest`), Chapter 7's survivor and Chapter 8's guest hero

**Base:** Tyrin, row 0 (SF2's young mage). The down and up pairs run low then high, the stepping foot swapping; the side pair is a pass (high) then a stride (low), as Tyrin's.

**Design sources:** `npcs.json` ("A young sorcerer of the monastery, with shadow magic he does not yet trust. Small, thin and very much alive."), `heroes/deft.json` (Sorcerer, guest; Eldritch Blast, Darkness, Hex), canon-reference (the Firewatch survivors, S23), `c7-cellar.json` ("I am Deft. I can make the dark do small things."; "a blanket of Deft's shadows"), `c7-beach.json` (Ioun's holy symbol, "an eye inside a ring").

**Assumptions (P-34):** a boy, after the content's "he" (`npcs.json` and `heroes/deft.json` now use it; P-34 predates that). Shaggy blue-black hair and an indigo-violet robe with lavender trim after the game's placeholder for him; the hair is lifted a step off black so the head reads at 1x. The robe is a monastery novice's, hood down; the eye of Ioun at the breast and a curl of shadow at his hand are mine. One look for both art ids.

**Kept from the base:** the small, narrow build (16 px wide from the front, the shadow included), the robe to the ankles, the walk timing.

**Repainted or redrawn:**
- **Head:** Tyrin's broad hat is gone. Shaggy hair with three tufts standing up, ink strands splitting the locks, a lit top to each lock, a fringe to the brows; Lyra A's face. From behind the locks end raggedly at the nape; in profile they fall forward over the brow and long behind the ear.
- **Robe:** indigo-violet (lit by `mon_kit.light()`), the hood lying on the shoulders with a lavender rim (the collar from the front, an ink U from behind), a lavender line down the front to the eye of Ioun at the breast (a white pixel in a lavender ring), a lavender sash, ink cuffs, the skirt in two ink folds. The body sits on column 11 (as Sarah's) from the front.
- **The shadow:** a small dark-violet curl with lavender glints and a white spark, its own layer, beside his left hand (the viewer's right from the front, the left from behind); in profile the near arm (its own layer) holds the palm out and the shadow curls up off it. Tyrin's staff is gone.

**Measured:** silhouette IoU 0.69–0.82 and ink IoU 0.25–0.29 against Tyrin r0, inside the range for two different SF2 characters. 10 colours, ink share 43% (39–47; under SF2's p10 of 47%), cluster 2.7 px, highlight L 248.

### Dagas (`npc_dagas.py`), the Tidemark's blade

**Base:** Gerhalt, row 1 (the armoured knight holding a blade upright). The down and up pairs run low then high, the stepping foot swapping; the side pair is a pass (high) then a stride (low).

**Design sources:** `npcs.json` ("A triton guard of Tidemark Janus, sent to sail with the ship. One hand stays on the trident and one on the rail."), canon-reference (S21), `c7-ship.json` ("Dagas. The Tidemark's blade, on loan to a ship that does not belong to him.").

**Assumptions (P-34; no pronouns in the sources, none used here):** a triton drawn as D&D's: sea-teal skin, fin ears and a fin of skin along the crown, dark blue-green hair swept back. The trident is the content's; the scale mail, gold pauldrons and belt, bare legs and webbed feet are mine. The placeholder's sea-blue gear is pushed a step deeper and bluer so the skin reads apart from it. Drawn as an armoured guard, so Dagas and Uthe have different builds.

**Kept from the base:** the upright guard's stance, the weapon held upright on the viewer's left from the front (Gerhalt's blade), the broad shoulders, the walk timing.

**Repainted or redrawn:**
- **Head:** Gerhalt's beast head is gone. A rounded cap of hair lit across the crown, the skin fin standing up through it from brow to nape (from behind it runs down the back of the head), fin ears flaring out at eye level; Lyra A's face in sea-teal.
- **Body:** deep sea-blue scale mail with ink scale lines, lit by `mon_kit.light()`, gold pauldrons parted from the chest by ink, a gold belt with a buckle, a scale tasset split between the legs, bare legs to webbed feet.
- **Trident:** three steel tines on a gold collar and a brass shaft, its own layer, upright in the hand on the viewer's left (the right from behind); in profile the near arm (its own layer) holds it upright in front, the tines above the brow.

**Measured:** silhouette IoU 0.57–0.67 and ink IoU 0.24–0.34 against Gerhalt r1, inside the range for two different SF2 characters (the side frames sit under the silhouette's p10 of 0.63 and over its minimum of 0.54: Gerhalt's side frames carry his blade forward and low). 11 colours, ink share 50% (47–52), cluster 3.4 px (over SF2's p90: the mail and the skin of the legs), highlight L 236.

### Uthe (`npc_uthe.py`), who counts the tides and the dead

**Base:** Zynk, row 0 (the lean upright figure, arms held out from the body). The down and up pairs run low then high, the stepping foot swapping; the side pair is a pass (high) then a stride (low).

**Design sources:** `npcs.json` ("Dagas's partner among the triton guards. Reads the water the way other people read faces."), canon-reference (S21), `c7-ship.json` ("Uthe. I count the tides and the dead. Today I counted both, and the numbers did not agree.").

**Assumptions (P-34; no pronouns in the sources, none used here):** a triton like Dagas (green-teal skin, fin ears), but long-haired and robed rather than armoured, so the pair read apart by build as well as hue. The circlet of shells, the driftwood tally cord with three shell knots (the counting) and the tide staff topped with a nautilus are mine. The placeholder's green-teal skin and dark green hair are kept; its sea-green tunic ran into the skin at 1x, so the tunic is coral.

**Kept from the base:** the lean, upright build with the arms held a little out from the body, the long legs, the walk timing.

**Repainted or redrawn:**
- **Head:** Zynk's crested robot head is gone. Long dark sea-green hair, parted and lit across the crown, falling behind the shoulders (from behind, down the back to the belt in ink strands, tied off with a shell), a cream shell circlet across the brow, fin ears through the hair; Lyra A's face.
- **Body:** a coral tunic to the knee, lit by `mon_kit.light()`, the driftwood tally cord for a belt with three shell knots hanging from it, bare legs to webbed feet.
- **Tide staff:** a tall driftwood staff topped with a cream nautilus (an ink spiral, a white lip), its own layer, in the hand on the viewer's right from the front (opposite Dagas's trident), the left from behind; in profile the near arm (its own layer) holds it upright in front, the shell above the head.

**Measured:** silhouette IoU 0.59–0.64 and ink IoU 0.20–0.30 against Zynk r0, inside the range for two different SF2 characters (mostly under the silhouette's p10 and over its minimum of 0.54; the side frames' ink sits at the minimum, 0.20). 11 colours, ink share 48% (47–49), cluster 3.0 px (over SF2's p90), highlight L 248.

### Captain Alba Skylar (`npc_alba.py`), the Shooting Star

**Base:** Janet, row 0 (the small archer in a peaked hat). The down and up pairs run low then high, the stepping foot swapping; the side pair is a pass (high) then a stride (low).

**Design sources:** `npcs.json` ("Captain of the Shooting Star, a sky-ship with a weathered hull and an impatient schedule."), canon-reference (S20), `c7-ship.json` ("Captain Alba Skylar, the Shooting Star. We leave on the tide, such as it is, in the sky."), `c7-cellar.json` ("Alba has hammocks for twelve and an opinion about every one of them.").

**Assumptions (no portrait):** the sources give no sex and no pronoun for Alba (the one "her" in Chapter 8 is the ship), so the design is kept neutral: hair tied back in a short queue, a long coat. A sky captain: a leather tricorn with brass flying goggles pushed up on it (the goggles say sky-ship), a double-breasted coat, a spyglass. Sky-blue, brown and gold follow the game's placeholder.

**Kept from the base:** the peaked hat's height and spread (here the tricorn's turned-up corners), the slight build, the hand held low on the viewer's left from the front (Janet's bow hand), the walk timing.

**Repainted or redrawn:**
- **Head:** a leather tricorn, its side corners turned up and its front point over the brow, gold along the brim, the goggles (two brass rims, two white glints) on its crown; brown hair at the temples; Lyra A's face. From behind, the hat's back corner and the hair tied at the nape with a gold ribbon; in profile the hat points front and back, the goggles on its front, the queue at the nape.
- **Coat:** sky-blue (lit by `mon_kit.light()`), double-breasted with two rows of gold buttons either side of an ink seam, a white shirt at the collar, a leather belt with a gold buckle, the skirts parted over the boots in ink folds; from behind a seam down to a vent between the tails. Janet's pink dress, bow and quiver are gone.
- **Spyglass:** brass with a leather band, its own layer, held down in the hand on the viewer's left (the right from behind); in profile the near arm (its own layer) holds it forward.

**Measured:** silhouette IoU 0.70–0.75 and ink IoU 0.27–0.33 against Janet r0, inside the range for two different SF2 characters. 10–11 colours, ink share 46% (43–48; just under SF2's p10), cluster 3.3 px (over SF2's p90: the coat), highlight L 247.

### Undead tyrannosaur (`mon_undead_tyrannosaur.py`), original, 48x48

- **Size: 48x48, two cells by two.** At 24x24 it would stand no taller than Thump, and the scene's whole weight is its size: it steps through a wall, lifts Thump in its jaws, and Vicas runs up its back to brace them apart (`c7-fort.json`). So it is drawn as a multi-tile sprite. **The engine needs large-monster support before it can be used:** today every unit draws one 24x24 cell. The least change is to draw a 48x48 sprite anchored at its cell's bottom centre (it overhangs the cells around it, the footprint stays one cell); a true 2x2 footprint is the bigger change. No 24x24 fallback is drawn.
- **Design:** `monsters.json` ("A tyrannosaur, long dead and walking anyway. Wet bone shows at the shoulder. It runs when the holy light bites."; brute, Rex Bite, Rex Tail, flees at zero), `c7-fort.json` ("Something enormous steps through. It has all its teeth and about half its skin."), `c7-siege.json` (the drowned master rides in on it). The rider is drawn as his own unit (`drowned-master`), as the encounter places them on two cells.
- **The drawing:** by code, not typed grids: each part (the tail, both legs, the body, the neck, the head, the mouth, the jaws, the arms) is a filled shape on a 48x48 keyed grid, outlined in SF2's 1 px ink on its own and laid over the parts behind it, then the inner ink, the bone, the teeth, the light pass (upper left, hide and bone in three tones each) and a rot texture (`mon_kit._h`'s hash) go on. Rotted olive hide after the game's placeholder; the hide torn away at the shoulder (a bare shoulder blade), the flank (a cage of bone ribs over the dark inside, the torn edge in gore) and the cheek (bare skull round a yellow eye; from the front, half the face is bone); the jaws hang open on two rows of teeth; tiny arms; the spine's knobs bare down the back and the tail. In profile the head is low and forward and the tail out straight; from the front the open mouth faces the viewer; from behind the tail comes toward the viewer and tapers to the ground between the legs.
- **The walk:** the profile is a pass (high, feet together, the far leg dark behind) and a stride (low, legs wide); the upper body rides a 1 px bob over planted feet. The front and back pairs lift one foot 2 px, then the other.
- **Measured** (at 48x48, so SF2's 24x24 ranges don't apply): 8–9 colours, ink share 34% (29–37), cluster 3.7 px, height 44–47, width 37–47. Big parts at twice the size carry less ink for their area.
- **Review sheet:** `present_mon.py` draws a 48x48 entry its own way (4x, 2x, 1x, a 4x4 grass patch beside Lyra for scale); SF2's White Dragon for size.

### Peryton (`mon_peryton.py`), original

- **Design:** `monsters.json` ("A stag with a bird's wings and a man's shadow. It takes hearts, and it does not care whose."; hunter, flying, Peryton Gore, flees at zero), `c7-siege.json` (it drops out of the dark at B14 and rakes the drowned master; Lyra's mending light sends it off).
- **The drawing:** a stag's head with branching bone antlers, ears out under them, red eyes and a long face narrowing to a buff muzzle with two nostrils; the deer's forelegs hanging to small dark hooves; a great bird's body with a buff chest, tawny feathered wings (a lit leading edge, ink between the coverts and the long primaries), a fan of tail feathers and tucked bone talons (in profile). Tawny, buff and bone after the game's placeholder; the red eyes are mine. The man's shadow isn't drawn: the shadow is SF2's flat lozenge.
- **Flying:** it hovers, its hooves 2 rows clear of its shadow. The walk is a wingbeat: A has the wings up and out, B swept down with the body 1 px higher. Every layer is drawn a row lower than its grid and the wings stop at columns 2 and 22, so the antler tips and wing tips keep their ink inside the frame.
- **Measured:** 7–9 colours, ink share 54% (51–57), cluster 1.9 px, width 19–23; SF2's Griffin for size.

## Townsfolk run: the starting town's people (D-149)

Map sprites for the people of Ishetar's restored town (D-140 to D-142), each sent to the user one at a time and none wired into the game until approved. Sheets: `.snaps/art/map/townsfolk-<id>.png` (`present_townsfolk.py`). The same reskin rule (D-103): an SF2 base gives pose, proportions and walk only, and every pixel that makes the character is repainted. Left frames mirror right ones; feet and face point the way the frame faces.

**The design sources are the user's own sprites from the original game,** in `Archive/Ishetar Web Game/Art Assets/Monster Sprites/` (read only), four views each. The original's town map (`ishetar-game/public/data/maps/ishetar_new.json`) names who each sprite is: `villager_male` is the Baker, `villager_female` is Gertrude, `child_male` the Young Boy, `child_female` the Young Girl, and `guard_*` every gate guard. Rowena and Sombra have their own sprites and portraits. Hrothgar has none: the original stood him in with the villager sprite. Pass 1 of Rowena, Sombra and Gertrude had been drawn without these sprites, so their colours and props were redone to match them.

**Overlap against each base** (silhouette IoU and ink IoU, frame by frame; two different SF2 characters span 0.63-0.86 and 0.24-0.39 at p10-p90, 0.54-0.96 and 0.20-0.53 min-max): every frame of every character sits inside the two-character min-max range.

| Character | File | Base | Why this base | Silhouette / ink IoU | Colours |
|---|---|---|---|---|---|
| Hrothgar | `npc_hrothgar.py` (pass 2) | Randolf row 0 (the dwarf) | SF2's dwarf: a big head on a wide short body | 0.68-0.80 / 0.26-0.29 | 11 |
| Sombra | `npc_sombra.py` (pass 3) | Kazin row 0 (the hooded mage) | A small robed caster with a staff at the side | 0.64-0.77 / 0.21-0.28 | 12 |
| Lady Rowena | `npc_rowena.py` (pass 4) | Lemon row 0 (the plate knight) | A lean armoured build with a cape | 0.62-0.68 / 0.21-0.24 | 13 |
| Town Guard | `npc_guard.py` | NPC sheet, band 3, the spear soldier (x 200-243, y 212-285) | A soldier holding a spear upright at the same side as the user's guard | 0.71-0.84 / 0.22-0.36 | 12 |
| Baker | `npc_baker.py` | town folk row 3 (the young woman) | A slim woman in a dress; Gertrude's stout matron is taken | 0.72-0.83 / 0.21-0.32 | 11 |
| Gertrude | `npc_gertrude.py` (pass 2) | town folk row 0 (the stout matron) | The stout build in a long dress | 0.71-0.79 / 0.20-0.25 | 12 |
| Young Boy | `npc_young_boy.py` | NPC sheet, band 2, the small child (x 759-792, y 68-141) | A child's proportions and walk, a head under the adults | 0.76-0.82 / 0.27-0.36 | 9 |
| Young Girl | `npc_young_girl.py` | NPC sheet, band 2, the little girl with braids (x 797-830, y 68-141) | A child's head and proportions; her floor-length dress becomes a knee skirt | 0.75-0.80 / 0.26-0.31 | 10 |

### Hrothgar, pass 2 (`npc_hrothgar.py`; pass 1 is `0d7684c`)

- **Approved** (D-154).
- **Design:** no art of him exists, so this is the pass 1 design: Old Hrothgar, the dwarf veteran, bald under a lit crown, a huge white beard, bushy brows, his old general's coat in faded red with brass buttons, a smith's leather apron, a hammer.
- **What pass 2 changed:** one row shorter (21 rows), so he stands under the heroes' heads, between Thump and the humans. The front face is rebuilt in Lyra A's construction: brows over two ink eyes and a big nose, the moustache over the mouth. The beard forks into two braids with brass rings (one braid in profile). In profile the beard grows straight from his cheek: the beard layer's top ink, which read as a chin strap, is opened to white. The hammer's head is bigger, and the coat has more folds.

### Sombra, pass 3 (`npc_sombra.py`; pass 1 is `17cd513`)

- **Design source:** her sprite (`Sombra *.png`): a black cat, gold eyes, a charcoal robe trimmed in gold with a deep cowl, a brown satchel on a strap at her left hip with a red book in it, a wooden staff with a gold knob in her right hand, a tail. The portrait adds the glowing orb.
- **Pass 2:** the robe is a warm charcoal (a step browner than the source, so it parts from the black fur at 1x), edged in gold with a gold hem. The hood is down as a cowl. The strap crosses her chest to the satchel with the red book, the staff is wood with a gold orb, and her ears are red inside. Pass 1's umber robe, gold staff and scroll are gone. The orb stays put in the high frames, so it never touches the frame's top.
- **Pass 3, the user's notes:** a cool grey rim light on the lit side of her crown, her cheek and her ear edges, taller upright ears, a pale muzzle with a red nose and a mouth line, and a gold collar under the chin that parts her head from the robe. In profile the satchel rides in front of her hip with the red book showing. `GUEST_PAL` (the Chapter 3 guest look) is kept, with the rim lifted too.

### Lady Rowena, pass 4 (`npc_rowena.py`; pass 1 is `5d02c5c`, its guest look `23fcb45`)

- **Approved with lilac eyes** (D-158).
- **Design source:** her sprite (`Rowena *.png`): deep brown skin, long black locs, pointed ears, silver plate with gold trim and an emblem on the breast, brown leather belts and tassets, a long white cape, and a wooden staff in leaf in the side views.
- **Pass 2, drawn fresh on Lemon:** the plate in three greys, the gold emblem, the brown belt and tassets, plate greaves, and the cape in its own warm white (folded in the plate's mid grey) behind her legs and across her back. The locs are a near-black brown with lit strands. The staff in leaf is carried in every view (the source shows it only in the side views), where Lemon held a sword and shield. Pass 1's purple tabard, purple cape and sheathed sword were the PM's inventions and are gone.
- **Passes 3 and 4, the user's notes on her eyes and locs:** the brows are in the skin's shade instead of ink. The locs' highlights break at varied heights, so the back reads as locs, not a striped dome; the user then locked them. The eyes went from a white catch (pass 2), to amber (pass 3), to lilac (pass 4, approved): three lilac pixels around one dark pupil. `build(eyes=...)` rebuilds any of the three. `GUEST_PAL` is kept.

### Town Guard (`npc_guard.py`)

- **Design source:** the guard sprite (`Guard *.png`): a steel kettle helm with a wide brim, brown hair, a pale blue and cream padded tunic, a brown belt, a spear in his right hand and a round wooden shield with an iron boss on his left arm, boots.
- **Kept from the base:** the soldier's height and stance, the spear upright at his right side, and the walk timing.
- **Repainted or redrawn:** the kettle helm and brim (the base wears a closed helm), Lyra A's face under it, the pale blue gambeson with quilted cream sleeves, the belt and buckle, cream trousers, boots, and the round shield, which is new to the silhouette. In profile the shield is on his far arm behind him and the spear is in front.
- **Measured nearest its base of the eight:** the front frames reach silhouette 0.84 and ink 0.36, inside the range but near its top, because the spear sits where the base's does.

### Baker (`npc_baker.py`; the first, male Baker is `npc_baker_male.py`)

- **A woman, at the user's word** ("that's on me, you never got a reference"). The original's Baker is its male villager sprite. That version was drawn first, on the NPC sheet's working man (band 2, first figure), and is kept as a record at `.snaps/art/map/townsfolk-baker-male.png`. No reference exists for her, so she is a new design for the user's approval.
- **Kept from the male pass:** the floury white apron and the loaf.
- **New:** a red kerchief knotted at the back with two tails, dark hair at her temples, a dusty blue dress, and short white sleeves rolled over bare forearms. She is slim, so she reads apart from Gertrude at 1x (slim against stout, a kerchief against a round bun, blue and red against browns). Single-pixel weave, fold and flour dabs come from `mon_kit.mottle`, and her cluster size (3.2 px) still sits above SF2's p90.

### Gertrude, pass 2 (`npc_gertrude.py`; pass 1 is `0d41bc0`)

- **Design source:** the original's "Gertrude" (`Villager Female *.png`): brown hair in a bun, a cream blouse with puffed sleeves, a brown dress with a bodice, a cream apron tied in a bow at the back, boots.
- **Pass 2:** pass 1's grids re-keyed. The kerchief becomes her hair, the dress's shoulders and sleeves become the cream blouse with a yoke under the chin, and her bare feet become boots. She keeps pass 1's stout build and the tankard; both are mine, not in the source.
- **The user's notes:** two eyes either side of the nose with a skin pixel between (pass 1's ink on the centre column read as one eye), and a round head. The hair is pulled back around a round skull, and the bun is its own round knot with its own ink ring, so the head no longer tapers into a cone. Her before strip is `.snaps/art/map/townsfolk-gertrude-pass1-frames.png`.

### Young Boy (`npc_young_boy.py`) and Young Girl (`npc_young_girl.py`)

- **Design sources:** `Child Male *.png` (messy brown hair, a cream shirt, brown knee breeches, boots) and `Child Female *.png` (light brown hair in two bunches at the sides, a cream shirt, a brown skirt, boots).
- **Both 19 rows tall,** about Thump's height and a head under the adults, on two of the NPC sheet's children.
- **The boy:** a mop of messy hair with tufts, his ears out, Lyra A's face, the short-sleeved shirt, breeches, bare shins and boots.
- **The girl:** a fringe and two bunches tied low at the sides (their own layer, so each reads as a tail), Lyra A's face, the shirt, a knee skirt where the base wears a floor-length dress, bare shins and boots. The girl's file was first written from the boy's as a template; every grid in it is redrawn.

## Q-27: Chapter 1 redrawn to the user's own sprites (D-103)

Pass 1 of Chapter 1's monsters and characters was the PM's guesses, drawn before the user's own sprites were found. These are redrawn to them: `Archive/Ishetar Web Game/Art Assets/Monster Sprites/<name> *.png` (read only), four views each. Same rule as every approved sprite: an SF2 base gives pose, proportions and walk only, and everything that makes the character is drawn by hand from the user's art. New files (`ch1_<id>.py`), so the pass 1 files and what stands on them (Chapter 6's minions on the lemure and imp) are untouched. Sheets: `.snaps/art/map/ch1-<id>.png` (`present_ch1.py`). Nothing here is wired into the game until the user approves.

| Character | File | Base | Why this base | Silhouette / ink IoU | Colours |
|---|---|---|---|---|---|
| Pelor's statue | `ch1_pelor.py` | the golem (`enemies/golem.png`, map-size frames) | SF2's stone man: a stocky body, arms hanging at its sides | 0.79-0.80 / 0.18-0.23 | 9 |
| Lemure | `ch1_lemure.py` | the mud man (`enemies/mud-man.png`, map-size frames) | SF2's mud monster: a lumpy brown body, arms hanging clear of it (the golem's sprite in another palette) | 0.66-0.79 / 0.17-0.23 | 6 |
| Imp | `ch1_imp.py` | the fairy (NPC sheet, band 4, x 195-224, y 350-430) | SF2's small winged flyer: the hover, the dangling legs, wings spread from the back | 0.21-0.30 / 0.10-0.14 | 6-8 |
| Spined devil | `ch1_spined_devil.py` | the lesser demon (`enemies/lesser-demon.png`, map-size frames) | SF2's winged red demon in a crouch, its wings spread behind it | 0.69-0.81 / 0.23-0.26 | 8-9 |
| Ogre (club) | `ch1_ogre_club.py` | the cyclops (`enemies/cyclops.png`, map-size frames) | SF2's bald brute: a big head, broad shoulders, short thick legs | 0.58-0.78 / 0.15-0.30 | 8-9 |
| Ogre (crossbow) | `ch1_ogre_crossbow.py` | the club ogre's body (on the cyclops) | the same ogre in other gear | 0.60-0.83 / 0.16-0.32 | 9-11 |
| Ogre mage | `ch1_ogre_mage.py` | the club ogre's body (on the cyclops) | the same ogre in a mage's colours and gear | 0.55-0.75 / 0.16-0.25 | 12 |
| Divine wisp, and its dark twin | `ch1_divine_wisp.py` (`PAL`, `DARK_PAL`) | the gizmo (`enemies/gizmo.png`, map-size frames) | SF2's floating cloud spirit, its tendrils hanging | 0.43-0.65 / 0.14-0.18 | 7-8 |
| Death dog | `ch1_death_dog.py` | the cerberus (`enemies/cerberus.png`, map-size frames) | SF2's hound on all fours | 0.58-0.65 / 0.17-0.28 | 7-10 |
| Hell hound | `ch1_hell_hound.py` | the hell hound (`enemies/hell-hound.png`), via the death dog's body | the same hound with one head | 0.60-0.66 / 0.25-0.29 | 8-9 |
| Vessan | `ch1_vessan.py` | Chaz row 0 (the robed wizard), as pass 1 | a robed caster's proportions, the robe to the feet | 0.68-0.79 / 0.16-0.30 | 11-12 |
| Meris | `ch1_meris.py` | town folk row 3 (the young woman), as pass 1 | a slim young woman in a long dress | 0.70-0.84 / 0.24-0.28 | 11 |
| Quetzi, passes A and B | `ch1_quetzi.py` (`build(version="A"|"B")`) | the hydra (`enemies/hydra.png`, map-size frames) | SF2's serpent coiled on the ground, its neck raised | A 0.63-0.72 / 0.18-0.28; B 0.65-0.74 / 0.18-0.24 | 9 |
| Treasure chest | `ch1_treasure_chest.py` | none: no SF2 chest is among the references | drawn at the frame's scale, as broad as a hero's shadow | (no base) | 7-8 |

### Pelor's statue (`ch1_pelor.py`)

- **Design source:** `Pelor *.png`: a sandstone figure with no head, a stone brazier on its shoulders full of fire, gold suns on both pauldrons and the breast, a four-point gold star on the back, a tabard down the front, fists at its sides, a square plinth, the stone cracked all over.
- **Kept from the base:** only the stocky standing build and the arms hanging clear of the body. It is narrower than the golem, as the user drew it.
- **Drawn by hand:** the brazier (the fire's mouth, a two-row rim, the basin in shade on a lit neck between the shoulders), one tall flame with a side lick, the domed pauldrons with their suns, the breast's sun, the belt, the tabard, the robe's cracked folds, the back's star, the plinth's lit top and shaded front. Front and back are drawn as a left half mirrored about column 12; the side frame's near pauldron and arm are their own layer.
- **A statue doesn't walk:** frame B of each pair is the fire's second flicker, and the stone holds still. The plinth stands on row 22, with the shadow 1 px past it.
- **The PM's note on the first draft** (taller, one tall flame, the bowl's neck): the fire, brazier and neck now take the top 10 rows, the body 10 and the plinth 4, the user's 40/40/20; the figure is 2 px narrower.
- **Ink IoU sits just under the two-character range (0.18-0.23):** the statue's lines are nothing like the golem's.

### Lemure (`ch1_lemure.py`)

- **Design source:** `Lemure *.png`: a shambling mound of brown flesh, a hump of a head with a melting face (hollow eyes drooping at their outer corners, a moaning open mouth), sloped shoulders, long arms hanging away from the body with clawed hands, a lumpy mass spreading to the ground like a skirt.
- **Kept from the base:** the hunched bulk and the arms hanging clear of the body, the walk's timing.
- **Drawn by hand:** the hump and the face, the lumps (lit tops, dark seams), the skirt of flesh, the arms and the clawed hands (claws split by ink), the back's lumps up over the hump, the side's forward lean with the near hand reaching in front and the far hand in shade past it.
- **The walk:** the mound bobs 1 px and its base, which stays on the ground, ripples 1 px (`shamble()`); the arms ride the bob, and in profile the near hand reaches 1 px further.
- **6 colours and 31% ink, under SF2's range:** the user drew it in one brown with brown seams, so the seams stay brown, not ink.

### Imp (`ch1_imp.py`)

- **Design source:** `Imp *.png`: a small hovering devil with pale blue-teal skin, a big bald head, long pointed ears swept out from its sides, yellow eyes with black pupils, a wide toothy grin, a skinny body, clawed hands, dangling legs, two pairs of insect wings in white with lavender veins, its shadow apart on the ground.
- **Kept from the base:** the hover (no feet on the ground, the shadow apart), the legs dangling, the wings spread from the back in two pairs, and the walk's timing. It is drawn far bigger than the fairy, at the user's proportions (the big head), so the overlap is well under the two-character range: nothing of the fairy's drawing is in it.
- **Drawn by hand:** the bald dome and the ears (ink at their roots so they part from the head), the brows over the yellow eyes with their pupils turned in, the grin's teeth split by ink, the body, the bent arms with their claws, the legs, and the wings with a lavender vein down each (the far pair's tips in a greyer white in profile). The left wings are drawn and the right ones mirrored.
- **The walk:** it bobs 1 px and its wings beat: the upper pair swing down level and the lower pair up.

### Spined devil (`ch1_spined_devil.py`)

- **Design source:** `Spined Devil *.png`: a crouching red devil, big curved horns of bone, glowing yellow eyes, pointed ears, a fanged mouth, dark red bat wings spread behind, spines down its shoulders and back, clawed hands and feet, a long spined tail ending in a barb.
- **Kept from the base:** the crouch, the wings spread high behind the shoulders, the side frame's forward lean, and the walk's timing.
- **Drawn by hand:** the horns, the head (ears, the ink brow over the yellow eyes, the fangs), the chest and arms with their bone claws, the shoulder spines, the spine's row of bone spikes from behind, the legs in a crouch, the wings (bones in shade, trailing edges scalloped, a darker maroon than the skin so they part from it), the tail behind the legs to its barb. Front and back are drawn as a left half mirrored about column 12; the legs are drawn whole, so the stepping foot can differ.
- **The walk:** front and back, the body bobs 1 px and the legs swap (`flip12()`, mirrored about column 12); in profile, a stride and a pass, the pass 1 px higher.

### Ogre with the club (`ch1_ogre_club.py`)

- **Design source:** `Ogre Club *.png`: a hulking olive-green ogre, a big bald head with small pointed ears, a heavy brow over small eyes, a broad nose, an underbite with two tusks; leather pads on both shoulders and a strap across the bare chest; a belt with a buckle, a leather kilt, bracers, bare feet; a great wooden club over its shoulder.
- **Kept from the base:** the bald brute's build (broad shoulders, short thick legs), the side frame's hunch, the walk's timing.
- **Drawn by hand:** the head (the brow as an ink bar over each eye, the eyes under its inner end, the broad nose, the tusks out of the underbite), the pads, the strap, the belt and buckle, the kilt's panels, the legs and toenails, the hanging arm with its bracer and fist, the club arm with its fist at the shoulder, and the club behind the head. The head is a left half mirrored about column 12.
- **The back** mirrors the front's gear about column 12 (`flip12()`), so the club arm and the strap change sides as they would from behind, with the head and the belt repainted from behind; the club crosses the back of the neck in front of the head.
- **The walk:** front and back, the body bobs 1 px, the left foot steps and the hanging arm swings; in profile, a stride and a pass, the pass 1 px higher.
- **The PM's note on the first draft** (it read as a hero-sized goblin): redrawn as a hulk as broad as the frame, 23-24 px wide. The leather pads reach the frame's edges, the head sits sunk between the shoulders, a big chest stands over a bigger gut, the arms are like trunks with 5 px fists, and the legs are short and planted wide. The club now lies across the back of the neck above the head, its big end out past the right shoulder and its handle in the raised fist. The side frame's hunch and forward-thrust head take it under the two-character p10 for silhouette (0.58).
- **This body is shared** by the crossbow ogre and the ogre mage, which import it.

### Ogre with the crossbow (`ch1_ogre_crossbow.py`)

- **Design source:** `Ogre Crossbow *.png`: the same olive-green ogre, a leather pad on one shoulder and a steel pauldron on the other, a strap across the chest, bolt pouches on the belt, a leather kilt, a heavy crossbow held across the body in both hands.
- **Shared with the club ogre:** the head, the body, the strap, the kilt and the legs (imported from `ch1_ogre_club.py`), so the two read as one kind of ogre.
- **Drawn by hand for it:** the steel pauldron (the left pad's own pixels repainted as plate, `steel()`), the bolt pouches with their fletchings, both arms bent to the crossbow, the crossbow (the tiller across its belly, the prod bowed at the front end with steel tips, the string drawn back to the nut), the elbows from behind with the prod and stock past its sides, and in profile the crossbow levelled at its chest with the near fist at the trigger and the far hand under the tiller.
- **The walk:** as the club ogre's; the crossbow rides the bob.

### Ogre mage (`ch1_ogre_mage.py`)

- **Design source:** `Ogre Mage *.png`: a blue-grey ogre with pointed ears and tusks, layered rust leather over its shoulders and chest, a red scarf with a necklace of fangs, a belt with pouches, a long dark grey skirt in tatters with a leather flap, bare feet, a tall wooden staff with a gold claw holding a glowing pale blue orb.
- **Shared with the club ogre:** the head, the body and the build (imported from `ch1_ogre_club.py`), in the mage's own palette: the same keys, other colours.
- **Drawn by hand for it:** the longer ears (their own layer, so they part from the head in ink), the chest's skin repainted as quilted leather over the same pixels (`recolor()`), split down the middle, the scarf with its fangs, the belt with its pouches and gold buckle, the skirt with its flap and tattered hem, the leather sleeves, the staff with its gold claw and orb (on the viewer's left in front, the viewer's right from behind, held out in front in profile).
- **The walk:** the body bobs 1 px and the feet swap under the hem; in profile, the feet come together for the pass.
- **12 colours,** at the top of SF2's p10-p90.

### Divine wisp and its dark twin (`ch1_divine_wisp.py`)

- **Design sources:** `Divine Wisp *.png`: a floating spirit of light, tall: flames curling up from its crown, a glowing core with a small dark-eyed face, long wavy tendrils trailing below, white and gold fading to a pale grey-blue, its shadow apart on the ground. `Divine Wisp Dark *.png`: the same spirit in cold blue and slate, its eyes lit.
- **Kept from the base:** the float (the shadow apart, nothing on the ground), the tendrils hanging from the underside, and the drift's timing.
- **Drawn by hand:** the flame tongues (a tall centre tongue, side tongues curling out), the core's glow inside its cream rim, the two eyes, five wavy tendrils with cream roots fading to blue-grey tips, the profile streaming back as it drifts. Front and back are drawn as a left half mirrored about column 12.
- **The dark twin** is the same pixels in `DARK_PAL` (`present_ch1.py`'s `pal`); its eye key is lit instead of ink.
- **The drift:** it bobs 1 px, its flames flicker and its tendrils sway the other way.
- **The silhouette overlap with the gizmo dips under the two-character range in profile** (a tall flame against the gizmo's squat cloud), which is the drawing being its own.

### Death dog (`ch1_death_dog.py`)

- **Design source:** `Death Dog *.png`: a two-headed hound of charcoal hide cracked with smouldering orange, yellow-green eyes, both mouths open on their fangs and dripping green venom, a gold ornament on its chest, a long thin tail, tan claws.
- **Kept from the base:** the four-legged stance, the deep chest over the front legs, the walk's timing.
- **Drawn by hand:** both heads (ears, lit eyes, the jaws open on upper and lower fangs, venom at the corners and dripping), the chest with its ornament and cracks, the legs and claws, the tail; from behind, the rump and its cracks, the tail raised, the backs of both heads in shade; in profile, the near head low and in front, the far head behind it 2 px up and ahead, a tone darker (`darker()`), the long cracked back, the tail curling up.
- **The hide** is charcoal kept a step lighter than the user's near-black, so the ink still parts it at 1x.
- **The PM's note on the first draft** (it read as two stiff grey cats, a boxy body on stick legs): redrawn as a hulking two-headed wolf as broad as the frame. The shoulders hump high over a deep chest, thick necks thrust the heads low and forward, the long jaws hang wide open on the fangs with bright venom, the belly tucks up to the hips, and the legs are sturdy. From the front, both heads are wolf wedges with their ears laid out wide, set before the shoulders' hump. The heads are stamps (`WOLF_SIDE`, `WOLF_DOWN`) placed by hand.
- **The walk:** front and back, the body bobs 1 px and a forefoot lifts; in profile, a stride and a pass.

### Hell hound (`ch1_hell_hound.py`)

- **Design source:** `Hell Hound *.png`: a black hound with lava glowing through the cracks in its hide, ember eyes, a collar of gold spikes with a glowing pendant at its throat, its tail burning at the tip, fire on its breath.
- **Shared with the death dog:** the hulking body, the legs and the walk (imported from `ch1_death_dog.py`), so the two read as kin. SF2's hell hound and cerberus are one sprite in two palettes, so both bases agree.
- **Drawn by hand for it:** one head (the death dog's wolf head redrawn with ember eyes, no venom, and fire spilling from its jaws in profile), the spiked collar and its pendant, more lava down the chest, forelegs and flank, and the burning tail (raised behind it, up over the rump from behind). The death dog's venom keys are cleared and its eye key becomes the fire (`NO_VENOM`).

### Vessan (`ch1_vessan.py`; pass 1, the PM's guess, is `npc_vessan.py`, kept as a record)

- **Design source:** `Vessan *.png`: a ring of icy thorns floating over his head, long silver-white hair swept back and falling past his shoulders, long pointed ears, dead blue-grey skin, small eyes of white light, a ragged charcoal robe with a deep cowl, a rope belt, bare blue hands and feet.
- **What the user's sprite changed from pass 1:** the hair is silver-white, not dark; the halo is a whole ring of thorns, not two broken arcs; both hands hang at his sides, so there is no raised glowing hand; there's a rope belt instead of a gold collar, and no moss.
- **Kept from the base:** a robed caster's proportions, the robe to the feet, the walk's timing.
- **Drawn by hand:** the halo, the gaunt face with its two white eyes (the grammar's ink-eye rule broken on purpose, as in pass 1), the long ears, the hair at the sides and down his back, the cowl, the robe's folds, the rope belt with its knot and hanging end, the bare hands, the tattered hem. The skin is a step darker than the hair, so the face parts from it at 1x.
- **The PM's note on the first draft** (short and squat, the halo a flat bar): redrawn tall and gaunt over all 24 rows, with a long narrow face, a narrow robe dragging on the ground, and arms hanging thin at its sides. The halo is now an open ring round the top of his head: thorns along its back, its sides out past his crown with the air showing between (a 3-row inside, so the outline leaves the middle row open), and its front passing behind his face. The ears sit below it.
- **The walk:** the body bobs 1 px and the ragged hem, still on the ground, swings; the halo floats and holds still.

### Meris (`ch1_meris.py`; pass 1, the PM's guess, is `npc_meris.py`, kept as a record)

- **Design source:** `Meris *.png`: a young mother with brown hair pinned up in a bun and loose strands at her cheeks, a cream blouse with puffed sleeves, a brown dress and bodice, a white apron tied at the back, brown shoes, the baby in white swaddling cradled in her arms.
- **What the user's sprite changed from pass 1:** her hair is up in a bun, not long and loose; the cream blouse replaces the teal shawl; the dress is brown, not rust; and she wears a white apron.
- **Kept from the base:** the civilian proportions, the long dress, the walk (front and back don't bob; the feet swap under the hem; in profile, a pass and a stride).
- **Drawn by hand:** the head the way Gertrude's approved one is built (a round skull 13 px wide with the cheeks showing, the bun its own small knot with its own ink, the fringe's ink underside and brow pairs, Lyra A's eyes either side of the nose), a loose strand at each cheek, the puffed sleeves, the baby across her chest with its face at her right arm, her hands round it, the bodice, the apron, and from behind the bun, the apron's bow and its ties.

### Quetzi (`ch1_quetzi.py`)

- **Design source:** `Quetzi *.png`: a feathered serpent, teal scales coiled on the ground, a cream belly up the front of its rising body, a slim dragon's head with a crest of small gold horns and yellow eyes, small hands at its chest, and great golden wings of feathers spread behind it, yellow fading to orange and red at the tips. No sprite of it was drawn before this.
- **Kept from the base:** the serpent heaped in coils on the ground with its neck raised, and the sway's timing.
- **Drawn by hand:** the head and its crest, the rising body with its cream belly and small hands, the ridge of its spine from behind, the coils round its base (a lit top, a shaded underside, the belly showing beneath), the tail's tip curling up beside them, and the wings in rows of feathers with a fringe of red-orange tips. The wings are a left half mirrored about column 12; in profile, the near wing spreads back with the far wing's tips above it.
- **The sway:** the body, head and wings rise 1 px while the coils stay on the ground.
- **Two passes, for the user to choose between** (the user liked the first and wants it set against the change): `build(version="A")` is pass A, the first, and the default; `build(version="B")` is pass B. Sheets: `ch1-quetzi.png` (A), `ch1-quetzi-B.png` (B), and both side by side in `ch1-quetzi-AB.png` (`python3 -I present_ch1.py --ab quetzi quetzi-B`). Pass A is restored from `d4b4b5c` with its grids renamed `A_*`, and matches that commit's pixels exactly.
- **Pass B, the PM's note on A** (wide flat coils read as a dish with a small bird on top): redrawn upright. The body rises tall and thick from a compact base of coils and is most of the frame's height, with a broad cream belly in plates up its front and small hands at its chest. The head sits high, and bigger wings spread behind the upper body. The coils are now a 5-row base round its foot with the tail's tip curling up beside it.

### Treasure chest (`ch1_treasure_chest.py`)

- **Design source:** `Treasure Chest *.png`: a wooden chest with a domed lid and grained planks, bound in iron: straps over its corners and lid, a band at the lid's seam and one round its foot, an iron lock plate with a keyhole on the front, hinge plates at the back.
- **No base:** `art-reference/sf2/` holds the hero, enemy and NPC sheets and two tile sheets, and none of them has a chest. It's drawn at the frame's scale instead: 19 px wide, about a hero's shadow, and 17 rows tall, so it sits under a hero's head.
- **Drawn by hand:** the domed lid's planks and grain, the iron straps, the seam band, the lock plate and keyhole, the foot band, the hinge plates from behind, and from the end, the lid's arch framed in iron with the front's edge and the lock at the viewer's right. Front and back are drawn as a left half mirrored about column 12.
- **A chest doesn't walk:** frame B of each pair is the same chest with a 1 px glint on its iron.


## The training dummy, pass 1: the front only (`mon_training_dummy.py`; D-059)

The training arena's wooden dummies (`tools/art-tiles/arena.py`). One body with three props, so four art ids: `training-dummy` (bare), `training-dummy-sword`, `training-dummy-bow` and `training-dummy-hat`. What each one does isn't decided; the names only say what it carries. Only the down A frame is drawn: no other frame until the user approves the front. Not exported, not in `status.json`, not wired. Sheet: `.snaps/art/map/mon-training-dummy-front-pass1.png` (`present_dummy.py`).

**The user's design:** a wooden training dummy "based on the Shining Force crossbow archer bc they have skinny legs and could look like a wooden dummy", then "a combo of Death Archer and Zombie". Repainted in wood and straw, with no face.

**Bases (D-103),** the map-size frames on `art-reference/sf2/enemies/`, the block at the top right of each sheet, whose top row is the down pair:
- **Death Archer** (`death-archer.png`, the down frame at x 115, y 2): the body. Its height (the top outline on row 0, the feet on row 21 over the shadow), the head sitting on a short trunk with no neck, the narrow frame, the skinny legs standing apart, and the flat shadow lozenge on rows 21–23.
- **Zombie** (`zombie.png`, the down frame at x 146, y 2): the arms, held stiffly straight out from the shoulders to the frame's sides, over his span (columns 2 to 21), the open hands at the ends.

**Repainted or redrawn (all of it):**
- **Head:** a burlap sack stuffed round, 7 px across (9 with its outline), tied off at the neck with a cord that makes the neck line; a stitched seam in its shade down the right side. A sack, not a coil of rope: a round tan mass reads as a head at 1x where a rope coil reads as a knot, it gives the hat something to sit on, and the rope still shows as the tie.
- **Trunk:** a bundle of straw a step narrower than the head, bound at the waist with a cord, its stalks splaying out under the binding. Stalk lines in its shade.
- **Arms:** a wooden crossbar through the shoulders, behind the trunk (its own layer, so the trunk's outline crosses it); each hand a tuft of straw at the bar's end, its stalks fanned out like the Zombie's fingers.
- **Legs:** two skinny wooden legs, 1 px of wood each, on little feet.
- **Props:** a plain steel sword held straight up in a straw fist (the viewer's left); a wooden bow held upright in the other fist, the Death Archer's side; a faded violet pointed hat with a wide brim and a tip flopped over, kept apart from Rooker's navy hat.

**Palette:** 15-bit, one for all four: ink; burlap `C c` (its shade is the wood's mid, shared as SF2 shares tones); straw `Y y Z`; wood `W w V`; steel `M E` (E also the bowstring); the hat `H h k`. 9 to 12 colours a kind. Lit by `mon_kit.light()` from the upper left.

**Measured** (the sheet's table): 9–12 colours, ink share 50–54%, cluster 2.0–2.5 px, all inside SF2's heroes' p10–p90; 22–23 px wide. The hat's edge ink is 96% (its top row sits on row 0 with nothing above it to outline), under SF2's p10 of 98.8 but inside its range; the lightest colour of the bare and hat kinds is the straw's lit tone, L 218, a little under SF2's p10 of 222. Base check: silhouette IoU 0.56–0.63 against the Death Archer and 0.61–0.69 against the Zombie, ink IoU 0.23–0.29; two different SF2 characters run 0.63–0.86 and 0.24–0.39, so the dummy is no closer to either base than one SF2 character is to another (the crossbar and the thin trunk replace the Archer's bulk and bow).

### Pass 2: all 8 frames (the user approved the front)

The front (down A) is kept exactly as approved; `export.py` writes the three props to `content/ishetar/art/sprites/training-dummy-<prop>-map.json`, not wired (no catalog entry). Sheet: `.snaps/art/map/mon-training-dummy-map-pass2.png`.

- **Up (from behind):** the same sack and straw from the back, with no seam or knots on the front's side; the sack's other seam down the viewer's left; the crossbar now in front of the trunk (it runs behind it from the front), three knots in its grain; the props in the other hands, as a mirror shows them (the sword on the viewer's right, the bow on the left behind the bar, the hat's tip flopped right).
- **Right (three-quarter, facing right; left mirrors it, as the heroes do):** the sack's seam and the cords' knots turned to the facing side; the trunk a step narrower; the crossbar turned with the body, its near half (the dummy's right arm) out in front of the trunk to the viewer's left, its far half (the left arm) behind the trunk on the right and a row higher; the legs side by side with the feet pointing the way it faces. The sword stays in the near hand, the bow in the far hand behind the body, the hat's tip trailing behind.
- **The walk:** stiff and small, as a dummy's. B is A with everything above the legs one pixel lower (A is the high frame, so the sword's point and the hat's tip never leave the frame), the legs a pixel shorter to meet it, and one foot lifted a pixel off the ground (the viewer's right foot from the front, the left from behind, the front foot in profile). No stride, no arm swing.
- **Measured:** 10–12 colours, ink share 49–56%, inside SF2's heroes' p10–p90. The back view's clusters run 2.9–3.0 px against SF2's p90 of 2.6 (inside its range): the whole crossbar shows from behind as a long lit top and a long shaded underside. The hat's top on row 0 keeps its edge ink at 95–100%, and its lightest colour is the straw's (L 218), as in pass 1.

## Chapter 2's enemies, first drafts (D-364 to D-378; approved by default, D-379)

Drawn from scratch to the locked stat blocks, on `mon_kit.py`'s way (raw layers with hand-drawn inner ink, outlined and stacked, lit from the upper left). The Breached Hollow's and fight 1's soldiers share one body: `mon_skeleton_soldier.py` holds the bones, helm and mail, and the shared review-sheet machinery (`review_sheet()`, crowd shots on the Red Vale's battle tiles, imported from `../art-tiles/redvale_spear.py` and `redvale_pools.py`, never run). Each script's header describes the drawing; `python3 -I <script> --sheet` writes its sheet to `.snaps/art/map/`. `export.py` writes them under the art ids in `CH2_MONSTERS` (exported, not yet wired, except the ghoul, ghast and lieutenant, whose old drafts were already wired).

| Sprite | Art id | The read at 1x | Sheet |
|---|---|---|---|
| Skeleton Soldier (`mon_skeleton_soldier.py`) | `skeleton-soldier` | iron grey: a dented half-helm, rusted mail, sword and a round wooden shield, ember eyes | `mon-skeleton-soldier-pass1.png` |
| Skeleton Archer (`mon_skeleton_archer.py`) | `skeleton-archer` | Kareth's crimson hood, a leather jerkin, a bow | `mon-skeleton-archer-pass1.png` |
| Zombie (`mon_zombie.py`) | `zombie` | dusky mauve flesh in torn mail, a broken spear haft on the shoulder, a lurch | `mon-zombie-pass1.png` |
| Restless Spirit (`mon_restless_spirit.py`) | `restless-spirit` | bright spectral mint, a ghostly half-helm, a spell's spark, wisps for legs; translucency faked | `mon-restless-spirit-pass1.png` |
| Mocking Reflection (`mon_mocking_reflection.py`) | `mocking-reflection` | the Pool's own water palette, a splash crest, a sly grin, a wagging finger, a ripple ring | `mon-mocking-reflection-pass1.png` |
| Wraith (`mon_wraith.py`) | `wraith` | dark violet: a hooded cloak, a void with two cold eyes, claws, a tattered hem | `mon-wraith-pass1.png` |
| Ghoul, pass 2 (`mon_ghoul.py`) | `ghoul` | pass 1's grave green raised from a crouch to a predator on its haunches, claws high, a red tongue | `mon-ghoul-pass2.png` |
| Ghast, pass 2 (`mon_ghast.py`) | `ghast` | pass 1's violet and crimson, the stench curls dropped (they didn't read at 1x), an open maw, both arms hanging | `mon-ghast-pass2.png` |
| Burning Lieutenant, pass 2 (`mon_lieutenant.py`) | `lieutenant` | pass 1, with the fireball made a small flame sphere (D-373) and a glow between the ribs that flickers | `mon-lieutenant-pass2.png` |
| Shieldbearer (`mon_shieldbearer.py`) | `shieldbearer` | the soldier behind a great crimson heater shield, iron-banded and bossed; no sword (Slam is the shield) | `mon-shieldbearer-pass1.png` |
| Torchbearer (`mon_torchbearer.py`) | `torchbearer` | the soldier with a pitch-wrapped torch raised above his helm, its flame flickering between A and B in the Lieutenant's fire colours; the other hand empty | `mon-torchbearer-pass1.png` |
| Erinyes (`mon_erinyes.py`) | `erinyes` | the fight-5 boss: a horned devil in black iron trimmed in gold, a gold circlet on her dark hair, broad grey feathered wings in a V that beat between A and B (flatter on the downbeat), a raised sword in one hand and a gilded bow in the other; a full 24 rows, a step above Chapter 1's devils | `mon-erinyes-pass1.png` |

**Walks:** the soldiers plod (each B frame sinks 1 px with the legs bent or striding); the zombie lurches; the ghoul scuttles (B rises 1 px); the spirit, the reflection and the wraith hover over a small detached shadow (B rides 1 px higher, the wisps, ripples or hem changed).

**Measured** (each sheet's `measure.py` table; the ranges are SF2's heroes'): mostly inside p10–p90, with these honest outliers: the soldier's, shieldbearer's and torchbearer's ink share (36–43%) and the zombie's and wraith's (37%) under p10 (broad areas of mail, flesh or cloak); the spirit's edge ink (67%) and ink share (30%), by design (its tail's outline is softened to fake translucency); the reflection's 5 colours and 3.1 px clusters (water is broad and few-toned); the lieutenant's edge ink (97%, the flames on row 0); the torchbearer's 14 colours, over SF2's 13 (bone, iron, rust, fire and the torch's wood); the Erinyes's 16 colours and 95% edge ink (skin, feathers, iron, gold and steel, and her wings touch row 0, as a boss's should).

## Chapter 3 from the user's paintings, pass 1 (D-103)

Chapter 3's people drawn from the user's own paintings of them (`../art-portrait/paintings/`, one each), one at a time, each sent to the PM before the next is started. Same rule as every approved sprite: an SF2 base gives pose, proportions and walk only, and everything that makes the character is drawn by hand from the painting. New `npc_<id>.py` files; the monster-form drafts from the earlier plan (`mon_greensong.py`, `mon_azirsa_hag.py`, `mon_morgana_hag.py`, `mon_morty.py`, `mon_cursed_sylvari.py`, `mon_cursed_solara.py`) are untouched. Sheets: `.snaps/art/map/npc-<id>-passN.png` (`present_npc.py`), showing the painting, the base, and the sprite beside Lyra on the game's grass. Nothing here is exported or wired until the user approves.

| Character | File | Base | Why this base | Silhouette / ink IoU | Colours |
|---|---|---|---|---|---|
| Greensong (elf guise) | `npc_greensong.py` | Sarah row 1 (the robed priestess with long hair) | A slim woman in a floor-length robe with long hair down her back, her ears out at the sides; row 1 was unused (Xona stands on row 0) | 0.78-0.85 / 0.24-0.28 | 12 |
| Azirssa (elf guise) | `npc_azirssa.py` | Taya row 0 (the slim woman with long hair down both sides and a long dress) | A slim woman in a floor-length dress whose hair falls down both sides of her body, the closest build to a mass of hair past the shoulders; no elf-guise sprite stands on her (the cursed founders' monster drafts do) | 0.78-0.86 / 0.27-0.35 | 11 |
| Morgana (elf guise) | `npc_morgana.py` | Sarah row 0 (the slim robed priestess with long hair) | A slim woman in a floor-length robe with long straight hair down her back and beside her face, the closest build to the painting's sleek black hair; Xona also stands on row 0 and Greensong on row 1 (the same body) | 0.76-0.86 / 0.25-0.28 | 11 |
| Morty (Greensong's dog) | `npc_morty.py` | the cerberus (`enemies/cerberus.png`, map-size frames) | SF2's one dog, on all fours: the four-legged stance and a dog's walk. Its three heads, its size and its drawing are not used; SF2's town cat (NPC sheet) was the size check for a town pet. The death dog and hell hound also stand on it | 0.71-0.79 / 0.21-0.32 | 7 |
| Cyrena (the water nymph) | `npc_cyrena.py` | Taya row 0 (the slim woman with long hair down both sides and a long dress) | A slim woman with the most hair of SF2's women, down both sides of her body to the waist, the closest build to hair that flows like water; a floor-length figure for the water below her waist. Azirssa also stands on row 0 (the same body) | 0.76-0.85 / 0.24-0.32 | 10 |
| Th0l (the drow) | `npc_th0l.py` | Bowie row 1 (the cloaked swordsman) | A man in a long cloak over his shoulders with a sword, the closest SF2 build to the painting's cloaked swordsman; row 1 was unused (Azrael stands on row 0) | 0.65-0.75 / 0.24-0.28 | 12 |
| Sylvarie (the elf) | `npc_sylvarie.py` | Karna row 0 (the woman in a long pale robe with long hair) | A slim woman in a long pale robe with wide sleeves and long hair, the closest SF2 build to the painting's pale robe and long hair; row 0 was unused (Duchess Lyla stands on row 1) | 0.69-0.84 / 0.23-0.30 | 11 |
| Solara (the sun elf) | `npc_solara.py` | Kazin row 1 (the slim robed mage with a high collar) | A slim mage in a floor-length robe with a tall collar standing at the neck, the closest SF2 build to the painting's high collar and robes; Vero also stands on row 1 (the same body) | 0.67-0.75 / 0.19-0.23 | 12 |
| Gorba (the dragon-like smith) | `npc_gorba.py` | Gerhalt row 1 (the armoured beastman) | A burly armoured warrior with a beast's head, its snout out in profile, the closest SF2 build to a dragon-headed man in armour; Dagas also stands on row 1 (the same body) | 0.64-0.72 / 0.22-0.26 | 10 |

### Greensong (`npc_greensong.py`)

**Base:** Sarah, row 1. Frame by frame:

| Greensong frame | Base frame |
|---|---|
| up A, up B | Sarah r1 f0 (low), f1 (high). The left foot steps in A, the right in B. |
| right A, right B | Sarah r1 f2 (the stride, low), f3 (the pass, high) |
| left A, left B | Greensong's right frames mirrored |
| down A, down B | Sarah r1 f6 (low), f7 (high). The right foot steps in A, the left in B. |

**Design source:** the user's painting, `../art-portrait/paintings/greensong.png`: long straight green hair parted in the middle and falling over her shoulders, a long elf ear out through it, a twisted gold circlet dipping at the brow, a sheer white veil over her eyes to the nose, pale skin, a high brown leather collar stitched in gold, an ochre-gold mantle lined with white fur at its front edges, a sage dress with a gold cord, her right hand laid on her chest. The brief: one of three hags posing as the elf sisters who run the Restful Lily; this is her elf guise.

**Kept from the base:** the slim robed build and its proportions (a 10-row head, feet on row 22), the walk timing (each pair low then high, the feet swapping under the hem; the side pair a stride and a pass), the long hair down the back and the ears out at the sides.

**Drawn by hand, from the painting:**
- **Palette:** 12 colours of her own. The white is the veil and the fur; the brown is the collar, the mantle's shade and her shoes; the lit gold is the circlet, the mantle's light and the stitches. The only colour shared with the base is the pure-black outline.
- **Head:** a teal-green crown parted in the middle, long straight locks past her face and down over both shoulders to the chest, long elf ears out through the hair. From behind, the hair falls to her waist in three locks split by ink. In profile the ear points back out of the hair.
- **Face:** the gold circlet across the brow (a lit centre for its dip); the veil over the eye rows, her eyes two grey pixels behind it; a pale chin. In profile the veil covers the eye (one grey pixel), the nose tip just under its edge.
- **Costume:** the high leather collar under the jaw with its gold stitch line; the ochre-gold mantle on the shoulders, white fur down its front edges below the hair; the sage dress with its gold cord and ink folds, to the floor.
- **Hands:** her right hand on her chest (in profile, at the front of her chest); her left hand at her side below the mantle. Sarah's staff is gone.
- **Centre:** drawn on column 12, the grammar's centre and most of our townsfolk's; Sarah stands on 11.

**Guesses** (the painting stops at her chest), for the user to confirm: the dress runs to the floor with brown shoes under the hem; her left hand hangs at her side; the mantle is a short cape and no fur shows from behind; her hair falls to her waist behind; the circlet runs right round her head; her eyes show through the veil.

**Measured** (`python3 -I measure.py out/npc-greensong-map.png --base sarah:1`): silhouette IoU 0.78-0.85 and ink IoU 0.24-0.28 against Sarah r1, inside the range for two different SF2 characters (the up and down frames in its upper part: a slim robed woman with long hair is the base's shape). 10-12 colours a frame (12 in all), cluster 2.8 px, ink share 36%, under SF2's p10 and just under the approved Rowena (37%) and Baker (38%) (the hair and dress are broad areas); the PM found her softer than the approved heroes beside Lyra at 3x. Opaque area 294 px, width 16-19.

### Azirssa (`npc_azirssa.py`)

**Base:** Taya, row 0. Frame by frame:

| Azirssa frame | Base frame |
|---|---|
| up A, up B | Taya r0 f0 (high), f1 (low). Her right foot steps in A, her left in B. |
| right A, right B | Taya r0 f2 (the stride, low), f3 (the pass, high) |
| left A, left B | Azirssa's right frames mirrored |
| down A, down B | Taya r0 f6 (low), f7 (high). Her left foot steps in A, her right in B. |

**Design source:** the user's painting, `../art-portrait/paintings/azirssa.png`: voluminous wavy copper-orange hair parted on her right and falling past her shoulders, a long elf ear out through it pointing sideways and a little up, warm tan skin, dark-lined eyes, a fluffy coral-red feather stole round her shoulders, gold at her shoulder below the stole. The brief: the second of the three hags posing as the elf sisters who run the Restful Lily; this is her elf guise, and she leads the spa's morning sun salutation.

**Kept from the base:** the slim build and its proportions (a 10-row head, feet on row 22), the walk timing (down and side pairs low then high, the up pair high then low; the feet swapping under the hem; the side pair a stride and a pass), which foot steps in each frame, and the hair falling down both sides of the body.

**Drawn by hand, from the painting:**
- **Palette:** 11 colours of her own: three hair tones, two skin tones, three for the stole (coral, dark red, the feathers' light tips), two golds. The hair's dark is also the gold's deepest shadow and her shoes. The only colour shared with the base is the pure-black outline.
- **Head:** a big copper-orange crown parted on her right, strand lines in ink, the hair falling in locks either side of the face to below the stole; long elf ears out through the hair at eye level. From behind, wavy locks split by ink to her waist. In profile the ear points back and up out of the hair, and the hair falls down her back with strand lines.
- **Face:** Lyra A's construction on tan skin (the brow row, two eye rows, the 3 px chin, the ink line under the jaw). In profile, Lyra's side face: a two-pixel eye, the brow and nose at the front.
- **Costume:** the coral feather stole across her shoulders and chest, light tips on top and a dark scalloped lower edge, its ends showing past the hair at both shoulders (from behind too, and wrapping the shoulder in profile); a floor-length gold gown with a lit front panel between two ink folds, brown shoes under the hem.
- **Hands:** at her sides below the stole; in profile, one hand hangs at her side. Taya's staff and her forward-held arm are gone (no prop).
- **Ink:** inner lines placed so the ink share sits with the approved heroes (about 40%) and she stays crisp beside Lyra.
- **Centre:** drawn on column 12, the grammar's centre and most of our townsfolk's; Taya stands on 11.5-12.

**Guesses** (the painting stops at her chest), for the user to confirm: the gold below the stole is a floor-length gold gown with brown shoes under it; both ears show and point back and up in profile; her hands hang at her sides; her hair falls to her waist behind, over the stole; the stole wraps both shoulders and its ends show from behind.

**Measured** (`python3 -I measure.py out/npc-azirssa-map.png --base taya:0`): silhouette IoU 0.78-0.86 and ink IoU 0.27-0.35 against Taya r0, inside the range for two different SF2 characters. The front and back frames sit at its top (0.84-0.86, the p90 is 0.86): a slim woman in a long dress with long hair is the base's shape, and the drawing inside differs (ink IoU mid-range). 11 colours, ink share 40% (38.6-41.9 by frame), cluster 3.2 px, 30 orphans a frame. Opaque area 318 px, width 18-19.

### Morgana (`npc_morgana.py`)

**Base:** Sarah, row 0. Frame by frame:

| Morgana frame | Base frame |
|---|---|
| up A, up B | Sarah r0 f0 (high), f1 (low). Her right foot steps in A, her left in B. |
| right A, right B | Sarah r0 f2 (the stride, low), f3 (the pass, high) |
| left A, left B | Morgana's right frames mirrored |
| down A, down B | Sarah r0 f6 (high), f7 (low). Her right foot steps in A, her left in B. |

**Design source:** the user's painting, `../art-portrait/paintings/morgana.png`: pale blue skin, long straight black hair parted in the middle with a blue sheen, one lock falling in front of her right shoulder and down her chest while the other side goes behind her shoulder, a long elf ear out through the hair, a thin silver circlet across her brow, dark-lined eyes, red lips, a blue gown with silver shoulder pieces and silver at the neckline. The brief: the third of the three hags posing as the elf sisters who run the Restful Lily; this is her elf guise, and she paints portraits.

**Kept from the base:** the slim robed build and its proportions (a 10-row head, feet on row 22), the walk timing (every pair high then low; the feet swapping under the hem; the side pair a stride and a pass), which foot steps in each frame, and the long hair down the back.

**Drawn by hand, from the painting:**
- **Palette:** 11 colours of her own: three for the hair (blue-black, its dark, a blue sheen), two pale blue skin tones, a red for the lips, two silvers, two gown blues. The hair's dark is also her shoes. The only colour shared with the base is the pure-black outline.
- **Head:** straight black hair parted in the middle, the sheen set inside the outer edge and strand lines in ink; the silver circlet across her brow, its centre dipping between the brows; long elf ears out through the hair. From the front, a lock falls in front of her right shoulder down her chest and the other side goes behind her shoulder, as in the painting. From behind, straight locks split by ink to her waist. In profile the ear points back and up out of the hair, and the hair falls straight down her back.
- **Face:** Lyra A's construction on pale blue skin, the chin's centre pixel her red lips. In profile, Lyra's side face with the lips at the front of the mouth.
- **Costume:** silver shoulder pieces; a blue gown with a silver V at the neckline over a little skin, fitted to the hips, then falling to the floor in shaded ink folds; blue sleeves; dark shoes under the hem.
- **Hands:** at her sides; in profile, one hand hangs at her side. Sarah's staff is gone (no prop).
- **Ink:** inner lines placed so the ink share sits with the approved heroes (about 40%) and she stays crisp beside Lyra.
- **Centre:** drawn on column 12, the grammar's centre and most of our townsfolk's; Sarah stands on 11.

**Guesses** (the painting stops at her chest), for the user to confirm: the gown runs to the floor, fitted to the hips, with dark shoes under it; both ears show and point back and up in profile; blue sleeves with her hands at her sides; her hair falls straight to her waist behind; the circlet runs right round her head (a silver band from behind).

**Measured** (`python3 -I measure.py out/npc-morgana-map.png --base sarah:0`): silhouette IoU 0.76-0.86 and ink IoU 0.25-0.28 against Sarah r0, inside the range for two different SF2 characters; up B sits at the top (0.86, the p90), the others 0.76-0.84. 10-11 colours a frame (11 in all; the back has no lips), ink share 40% (38.6-42.8 by frame), cluster 3.8 px, 23 orphans a frame. Opaque area 312 px, width 18-19.

### Morty (`npc_morty.py`)

**Base:** the cerberus (`enemies/cerberus.png`), its map-size frames, on the death dog's frame map (`present_ch1`'s `[2, 3, "4m", "5m", 4, 5, 0, 1]`). Frame by frame:

| Morty frame | Base frame |
|---|---|
| up A, up B | cerberus f2, f3 (from behind). No bob; the left hind paw is lifted a row in A, the right in B. |
| right A, right B | cerberus f4, f5 mirrored (it faces left): A the pass (legs together under him, body a row higher), B the stride (legs spread, body low) |
| left A, left B | Morty's right frames mirrored |
| down A, down B | cerberus f0, f1. No bob; the forepaw on the viewer's left is lifted a row in A, the right in B. |

**Why the cerberus:** it is SF2's one dog (the hell hound is the same sprite in another palette); the other four-legged sprites are a beast, rats and the town cat. It gives a dog's stance and walk. Morty is a town pet, not a monster, so he is drawn smaller than the cerberus (which fills the frame) and a little bigger than SF2's town cat on the NPC sheet (`present_townsfolk.npc_sheet_frames(486, 529, 205, 290)`: head top on row 6, 19 px long): his head top on row 5 from the front, his back on row 10-11 in profile, 21 px nose to tail.

**Design source:** the user's painting, `../art-portrait/paintings/morty.png` (head and chest): a fawn mastiff, a broad fawn skull with a wrinkled brow, dark deep-set eyes, a black mask over the muzzle, a big black nose, heavy black jowls hanging below the jaw, darker tan ears hanging beside the face, a cream throat and chest. The brief: Greensong's dog; draw him as a dog (four legs, a dog's walk).

**Kept from the base:** the four-legged stance (the forelegs under a deep chest, the body behind them), the head forward at the front of the body in profile, and the walk's timing: front and back without a bob, one paw lifted a row; in profile a pass a row high and a stride. Which paw lifts in each frame follows the cerberus.

**Drawn by hand, from the painting:**
- **Palette:** 7 colours of his own, from the painting's own hues pushed a step in contrast for 1x: three fawns (lit, mid, shade; the shade is also the ears), a cream (the chest, the toes, the coat's light), two mask colours (near-black and its lit edge, kept a step off the ink so the ink still draws the nose and mouth). The only colour shared with the base is the pure-black outline.
- **Head, from the front:** a broad fawn skull lit on the viewer's left, a dark furrow over each eye; the eyes ink pixels set deep under the brow; the black mask from below the eyes over the whole muzzle, a lit bridge between the eyes; the big nose in ink with a lit centre; the mouth's line running down from the nose and out to the corners; the jowls hanging past the jaw onto the chest, edged in ink against the cream. The ears hang beside the face in the darker tan, parted from the cheeks by ink.
- **Head, in profile:** the skull lit on top, the eye one ink pixel behind the stop; the short, deep black muzzle with the nose at its tip, the mouth's corner and the jowl hanging under the jaw; the near ear hanging behind the eye, parted from the cheek by ink.
- **From behind:** the back of the head with the ears hanging either side, a shadow under the head, the shoulders lit on the left and a lit spine running to the tail, the tail hanging between the thighs (edged in ink, tapering), the hind legs and paws.
- **Body** (the painting stops at his chest): a heavy mastiff body in the same fawn, lit along the back and shaded under the belly; the cream of the painting's chest running down between the forelegs; thick legs, the far legs a tone darker in profile; the toes picked out in cream with an ink split; a long tail hanging low.
- **Ink:** inner lines (the jowls, the ear edges, the legs, the tail, the toes) placed so the ink share sits with the approved sprites (about 40%) and he stays crisp beside Lyra.
- **Centre:** front and back drawn on column 12; in profile the shadow runs his length.

**Guesses** (the painting stops at his chest), for the user to confirm: a heavy mastiff body in the same fawn with the cream down his chest; thick legs, the paws fawn with the toes lit in cream; a long tail hanging low, plain fawn; no collar (the painting shows none); from behind, the ears hang either side of a plain fawn head; his size (a little bigger than SF2's town cat).

**Measured** (`python3 -I present_npc.py morty`; measure.py's `--base` reads class rows only, so the overlap against the cerberus is `present_townsfolk.overlap_lines`, and `present_npc.py` now takes an enemy base for it): silhouette IoU 0.71-0.79 and ink IoU 0.21-0.32 against the cerberus, inside the range for two different SF2 characters (the profile's ink IoU 0.21-0.23 sits just under its p10). 5-7 colours a frame (7 in all; the back has no mask), ink share 39% (38.4-40.3 by frame), cluster 4.4 px, 21 orphans a frame. Opaque area 286 px; height 18-20 (SF2's people are 22-24; he is a dog), width 15-23.

### Cyrena (`npc_cyrena.py`)

**Base:** Taya, row 0. Frame by frame:

| Cyrena frame | Base frame |
|---|---|
| up A, up B | Taya r0 f0 (high), f1 (low) |
| right A, right B | Taya r0 f2 (the stride, low), f3 (the pass, high) |
| left A, left B | Cyrena's right frames mirrored |
| down A, down B | Taya r0 f6 (low), f7 (high) |

**Design source:** the user's painting, `../art-portrait/paintings/cyrena.png` (head and shoulders, turned to her right): a figure all of water in teal and violet, flecked with white stars; her hair swept back from the brow and streaming behind her in teal, violet and magenta with white crests; a violet face with teal light on the nose; her eyes glowing pink; bare shoulders, teal in the light, violet and indigo in the shade. The brief: a water nymph whose body is translucent water in teal, violet and blue, flecked with stars, her hair flowing like water; the spirit of the spa's springs.

**Kept from the base:** the slim build and its proportions (a 10-row head), the long hair down both sides of the body, the arms at her sides, and the walk timing (the down and side pairs low then high, the up pair high then low; the side pair a stride and a pass). No feet show, so each pair's step is the hem swaying the other way.

**Drawn by hand, from the painting:**
- **Palette:** 10 colours of her own, from the painting's hues: two teals, a foam white (the hair's crests and the stars), a magenta (the streams in her hair), two violets and an indigo (her face, body and shade), a blue (the water below her waist), a pink (her eyes' glow). The only colour shared with the base is the pure-black outline. The colours are split into three regions so she reads at 1x in one family: teal hair, violet face and body, blue water.
- **Head:** the hair swept back from the brow, no fringe: a teal crown with white crests and ink grooves running back from the hairline; from the front it falls beside her face and in front of her shoulders to the waist, in locks split by ink with a magenta stream in each. From behind, the hair falls to her waist in teal streams split by wavy ink lines. In profile it sweeps back from the brow and streams down her back, its ends flowing out behind her.
- **Face:** Lyra A's construction in violet, the eyes a pink glow (the painting's glowing eyes), the cheeks shaded under them. In profile, the forehead under the swept-back hair, the eye's glow, the nose tipped with teal light as in the painting.
- **Body:** bare violet shoulders and arms at her sides, a white star on her lit shoulder (the painting has one on her shoulder); below her waist the water runs down slim in blue with teal light and pools at the ground, stars in it, ink flow lines down it.
- **Ink:** inner lines (the hair's grooves and locks, the arms, the water's flow) placed so the ink share sits with the approved sprites (about 40%) and she stays crisp beside Lyra.
- **Centre:** drawn on column 12, the grammar's centre and most of our townsfolk's; Taya stands on 11.5-12.

**Guesses** (the painting stops at her shoulders), for the user to confirm: from the front her hair falls beside her face and in front of her shoulders to her waist (the painting shows it streaming behind her); her body is violet water, her arms bare at her sides; below her waist the water is blue, runs down slim and pools at the ground, and no feet show; from behind, her hair falls to her waist in the same teal streams; the stars, one on her shoulder or body and a couple in the water in each view.

**Measured** (`python3 -I measure.py out/npc-cyrena-map.png --base taya:0`): silhouette IoU 0.76-0.85 and ink IoU 0.24-0.32 against Taya r0, inside the range for two different SF2 characters. The first draft's front and back sat at 0.87-0.89, over the p90, so the water below her hands was drawn slim, clear of where Taya's dress and arms stand. 9-10 colours a frame (10 in all; the back has no eyes), ink share 40% (39.0-41.2 by frame), cluster 2.4 px, 47 orphans a frame. Opaque area 307 px, width 17-19. Against Azirssa (the same base), silhouette 0.88-0.90 and ink 0.33-0.49: the two share the body, and the colours tell them apart.

### Th0l (`npc_th0l.py`)

**Base:** Bowie, row 1. Frame by frame:

| Th0l frame | Base frame |
|---|---|
| up A, up B | Bowie r1 f0 (low), f1 (high) |
| right A, right B | Bowie r1 f2 (the stride, low), f3 (the pass, high) |
| left A, left B | Th0l's right frames mirrored |
| down A, down B | Bowie r1 f6 (high), f7 (low) |

**Design source:** the user's painting, `../art-portrait/paintings/th0l.png` (head and chest, facing us): grey skin; long straight white hair parted in the middle, falling past his shoulders on both sides; long pointed ears out through the hair; a heavy brow, dark eyes, a stern mouth; a violet-grey cloak over his shoulders, held at the throat by a red gem in a silver setting; a sword blade upright on his right (our left). The brief: a drow man, grey skin, white hair, dark armour with a red gem at the collar, a sword.

**Kept from the base:** the build and its proportions (a 9-row head on a cloaked body), the cloak's fall to the calves, the legs below it, and the walk timing (the down and side pairs high then low, the up pair low then high; the side pair a pass and a stride). Each pair's other frame moves the figure a row down to the cloak's hem and redraws only the legs.

**Drawn by hand, from the painting:**
- **Palette:** 12 colours of his own, from the painting: two whites for the hair, two greys for his skin, two violet-greys for the cloak, a red for the gem, a silver and a white for the setting and the blade, and two dark steel greys for the armour (the brief's). The only colour shared with the base is the pure-black outline. The skin is lighter than the cloak and cooler than the hair, so the face reads at 1x.
- **Head:** the white hair parted in the middle and falling straight down beside his face and in front of his shoulders to the chest, its ends in points; the ears long and pointed, out through the hair to the sides. From behind, the hair falls over the cloak to the middle of his back, split by two ink strands, the ear tips out at the sides. In profile, the ear runs up and back through the hair, ink on both sides of it, its tip past the back of his head.
- **Face:** Lyra A's construction in grey: the brow row in ink for the heavy brow, the eyes under it (ink, then shade), the nose between, a 3 px chin with the mouth in shade, the jaw in ink. In profile, the brow in ink over the eye, the nose and the mouth in shade.
- **Body:** the violet-grey cloak over both shoulders, lit on his left and shaded on his right with a fold down each side; the red gem in its silver setting at his throat; below it the cloak opens on dark armour down to the hem; dark armoured legs and boots. The sword stands upright in his right hand at his side (our left from the front, our right from behind, before him in profile), a silver guard and grip under his grey hand.
- **Ink:** inner lines (the brow and eyes, the cloak's opening, the hair's strands, the ear, the legs) placed so the ink share sits with the approved sprites (about 40%).
- **Centre:** drawn on column 12, the grammar's centre and most of our townsfolk's; Bowie stands on 11.5.

**Guesses** (the painting stops at his chest), for the user to confirm: under the cloak, plain dark armour (the brief's; its form is mine), showing where the cloak opens below the gem; the cloak falls to his calves, with dark armoured legs and boots below; he carries the sword upright in his right hand as he walks, with a plain silver guard and grip (the painting shows only the blade); from behind, his hair falls over the cloak to the middle of his back.

**Measured** (`python3 -I measure.py out/npc-th0l-map.png --base bowie:1`): silhouette IoU 0.65-0.75 and ink IoU 0.24-0.28 against Bowie r1, inside the range for two different SF2 characters (the upright sword and the ears take him off Bowie's outline). 11-12 colours a frame (12 in all; the back has no gem), ink share 39% (35.4-41.7 by frame; the back's hair is the lightest), cluster 4.6 px, 23 orphans a frame. Opaque area 351 px, width 19-20.

### Sylvarie (`npc_sylvarie.py`)

**Base:** Karna, row 0. Frame by frame:

| Sylvarie frame | Base frame |
|---|---|
| up A, up B | Karna r0 f0 (low), f1 (high) |
| right A, right B | Karna r0 f2 (the stride, low), f3 (the pass, high) |
| left A, left B | Sylvarie's right frames mirrored |
| down A, down B | Karna r0 f6 (high), f7 (low) |

**Design source:** the user's painting, `../art-portrait/paintings/sylvarie.png` (head and shoulders, looking up to her left): long silver hair with lavender in its shade, swept back from the brow and falling past her shoulders; pointed ears out through it, pink at the tips; warm skin, dark eyes, pink lips; a pale robe, cream with teal shade, folded high around her throat; on her left shoulder a sleek grey-blue head with a small eye, its neck curving behind her shoulder. The brief: an elf woman with long silver hair and a pale robe.

**Kept from the base:** the slim build and its proportions, the long robe with wide sleeves to the hands, and the walk timing (the down and side pairs high then low, the up pair low then high; the side pair a pass and a stride). No feet show, so each pair's step is the hem swinging the other way. Karna's staff, cap and stole are not used.

**Drawn by hand, from the painting:**
- **Palette:** 11 colours of her own, from the painting: three lavender greys for the silver hair, two warm skin tones, a pink (her ears' tips and her lips), a cream and two teals for the robe, a teal-grey for the head on her shoulder. The only colour shared with the base is the pure-black outline.
- **Head:** the hair swept back from the brow, no fringe, the forehead showing; it falls beside her face and over her shoulders to the chest from the front, to her waist from behind (split by three ink locks), and streams back from the brow in profile with one ink strand following it. The ears out to the sides as on Azirssa, pink at the tips; in profile the ear points out behind her hair.
- **Face:** Lyra A's construction: the lash row, the eyes in ink over two rows, the cheeks shaded under them, a 3 px chin with her pink lips, the jaw in ink. In profile, the lash and eye, the nose, the pink lips, the chin.
- **Body:** the robe folded high around her throat; wide sleeves to her hands, a fold in each; the body to the floor in cream, shaded teal on her left, two folds flaring to the hem. The grey-blue head sits on her left shoulder as a small teal-grey shape with an ink eye (our right from the front, our left from behind; hidden in profile).
- **Ink:** inner lines (the face, the hair's locks and strand, the sleeves, the robe's folds) placed so the ink share sits with the approved sprites (about 40%).
- **Centre:** drawn on column 12, the grammar's centre and most of our townsfolk's; Karna stands on 11.5.

**Guesses** (the painting stops at her shoulders), for the user to confirm: the grey-blue head on her shoulder, drawn as a small teal-grey shape with an eye, on the same shoulder from behind and hidden in profile (what it is, a snake or a clasp, the painting doesn't settle); the robe runs to the floor with wide sleeves to her hands, and no feet show under it; from behind, her hair falls to her waist.

**Measured** (`python3 -I measure.py out/npc-sylvarie-map.png --base karna:0`): silhouette IoU 0.69-0.84 and ink IoU 0.23-0.30 against Karna r0, inside the range for two different SF2 characters. 10-11 colours a frame (11 in all; the side has no head on her shoulder), ink share 39% (37.5-40.0 by frame), cluster 4.5 px (the robe's broad cream), 24 orphans a frame. Opaque area 334 px, width 18-19.

### Solara (`npc_solara.py`)

**Base:** Kazin, row 1. Frame by frame:

| Solara frame | Base frame |
|---|---|
| up A, up B | Kazin r1 f0 (high), f1 (low) |
| right A, right B | Kazin r1 f2 (the stride, high), f3 (the pass, low) |
| left A, left B | Solara's right frames mirrored |
| down A, down B | Kazin r1 f6 (low), f7 (high) |

**Design source:** the user's painting, `../art-portrait/paintings/solara.png` (head and chest, facing us): an old elf woman; a crown of light; white hair to her shoulders with a pale-blue streak on her left; long ears out through it; bronze skin, blue lids, blue lips; a tall pale-blue collar and mantle at her shoulders; red stoles edged in gold over a gold tunic with a round sun medallion; purple below it; her left hand raised in a black fingerless glove, an orb of light above it.

**Kept from the base:** the slim build and its proportions, the floor-length robe and the collar standing at the neck, and the walk timing (the down pair low then high, the up pair high then low, the side pair a high stride and a low pass). No feet show, so each pair's step is the hem swinging the other way. The one change to the base's pose is her raised left hand with the orb, as in the painting.

**Drawn by hand, from the painting:**
- **Palette:** 12 colours of her own, from the painting: a pale gold light and two golds (the crown, the tunic, the stoles' edges, the orb), a white for her hair, two pale blues (the mantle, the collar, the streak in her hair), two bronzes for her skin, a blue (her lids and lips), a red (the stoles), a purple (below the tunic). The only colour shared with the base is the pure-black outline.
- **Head:** the crown of light as three bright points over a gold band; the white hair falling beside her face to her shoulders, the pale-blue streak on her left; the ears out to the sides. From behind, her hair falls to below her shoulders, split by three ink locks; in profile it falls back from the crown, the ear out behind it.
- **Face:** Lyra A's construction in bronze: the lash row in blue (her painted lids), the eyes in ink, the cheeks shaded, a 3 px chin with her blue lips, the jaw in ink. In profile, the blue lid over the eye, the nose, the blue lips.
- **Body:** the gold high neck under her chin, the pale-blue collar standing at the sides of it and the mantle on her shoulders; the red stoles down both sides of the front, edged in gold; the gold tunic with the round medallion (a light ring on gold, ringed in ink); purple below with a fold, to the floor. Her right hand at her side; her left raised in a black glove, the orb of light above it in gold and pale gold (our right from the front, our left from behind, held out before her in profile).
- **Ink:** inner lines (the face, the seams between mantle and stoles, the medallion's ring, the hair's locks, the mantle's folds) placed so the ink share sits near the approved sprites (about 40%).
- **Centre:** drawn on column 12, the grammar's centre and most of our townsfolk's; Kazin stands on 11.5.

**Guesses** (the painting stops at her chest), for the user to confirm: below the medallion the robe is purple to the floor, with the stoles running down to the hem, and no feet show; she walks with the orb raised in her left hand (in profile, held out before her), her right hand at her side; from behind, the pale-blue mantle falls down her back to her calves with purple below it, and her hair to below her shoulders.

**Measured** (`python3 -I measure.py out/npc-solara-map.png --base kazin:1`): silhouette IoU 0.67-0.75 and ink IoU 0.19-0.23 against Kazin r1, inside the range for two different SF2 characters (the raised orb takes her off Kazin's outline). 9-12 colours a frame (12 in all), ink share 38% (35.5-39.9 by frame; the back, with its broad mantle and hair, is the lightest), cluster 4.7 px, 28 orphans a frame. Opaque area 362 px, width 21 (the orb).

### Gorba (`npc_gorba.py`)

**Base:** Gerhalt, row 1. Frame by frame:

| Gorba frame | Base frame |
|---|---|
| up A, up B | Gerhalt r1 f0 (low), f1 (high) |
| right A, right B | Gerhalt r1 f2 (the stride, low), f3 (the pass, high) |
| left A, left B | Gorba's right frames mirrored |
| down A, down B | Gerhalt r1 f6 (low), f7 (high) |

**Design source:** the user's painting, `../art-portrait/paintings/gorba.png` (head and shoulder, in profile facing right): a dragon's head in gold scales, the snout long; a pale eye under a heavy brow; dark horns sweeping back; spikes along the back of the head and under the jaw; a great steel pauldron trimmed in gold on his right shoulder. The brief: a dragon-like guest who works as the Restful Lily's smith (D-411).

**Kept from the base:** the burly armoured build and its proportions, the arms out from the body, the legs, and the walk timing (the down and up pairs low then high, the side pair a high pass and a low stride). Each pair's other frame moves the figure a row and redraws only the boots.

**Drawn by hand, from the painting:**
- **Palette:** 10 colours of his own, from the painting: three golds for the scales (the darkest also his belt and boots), two horn greys, a pale grey for his eye, two steels and a shine for the armour. The only colour shared with the base is the pure-black outline.
- **Head:** in profile, as the painting shows him: the long gold snout to the right, the eye under an ink brow, the nostril at the tip, the mouth in ink, the lower jaw under it; two horns sweeping back from the top of his head; spikes out behind his head and under his jaw. From the front, the horns rise at the top corners, pale eyes under ink brows at the sides of the skull, the snout down the middle to its nostrils, the mouth in ink and spikes under the chin and at the cheeks. From behind, the horns, the spikes at the sides and a crest of darker scales down the back of his skull.
- **Body:** the great steel pauldron trimmed in gold on his right shoulder (our left from the front, our right from behind, the near shoulder in profile), a shine on it; a steel breastplate and backplate; gold scales on his left shoulder and his arms; a dark belt; steel greaves; dark boots.
- **Ink:** inner lines (the brow, nostrils and mouth, the plates' edges, the legs) placed so the ink share sits near the approved sprites (about 40%).
- **Centre:** drawn on column 12, the grammar's centre and most of our townsfolk's; Gerhalt stands on 11.5.

**Guesses** (the painting stops at his shoulder), for the user to confirm: he stands the heroes' height, built like an armoured warrior; under the pauldron, steel armour trimmed in gold, a dark belt, steel greaves and dark boots, with his left shoulder bare gold scales; his arms and hands are gold scales; no tail, and no smith's tools (a hammer or an apron would be my invention).

**Measured** (`python3 -I measure.py out/npc-gorba-map.png --base gerhalt:1`): silhouette IoU 0.64-0.72 and ink IoU 0.22-0.26 against Gerhalt r1, inside the range for two different SF2 characters. 9-10 colours a frame (10 in all), ink share 38% (35.6-39.7 by frame), cluster 3.0 px, 38 orphans a frame. Opaque area 315 px, width 16-20.

## Chapter 3's map objects, pass 1 (D-400, D-411, D-420, D-444)

Objects, not sprites: no SF2 base, nothing walks. Each is drawn by hand as keyed rows with the 1 px ink outline objects take (Pelor's statue, Melora's shrine). Nothing is exported to `content/` or wired.

### Ambrosia's size pitch (`pitch_ambrosia_size.py`)

Three flat block silhouettes (no drawing: a gold canopy and an olive trunk in two flat tones each) on the game's grass beside Lyra, at 3x with faint tile lines and at 1x: A 2 x 3 tiles, B 3 x 4, C 4 x 5. Sheet: `.snaps/art/map/ambrosia-size-pitch.png`. The user picked C (D-444).

### Sehanine's shrine (`obj_sehanine_shrine.py`)

The Restful Lily's save shrine to Sehanine the Moonweaver (D-400, D-411): a 24 x 24 object of the same kind as Pelor's statue and Melora's shrine. There is no art of it from the user, so the sheet pitches three versions for the user to pick, as Melora's pass 3 did (D-331, D-333): **A** the moon altar (a horns-up crescent on a fluted silver column, a star in its bowl, a stepped plinth); **B** the moon basin (a wide shallow silver basin, the full moon reflected in its water, star glints over it); **C** the moongate (two silver pillars under a lintel, a crescent hung glowing in the opening, a step). One shared palette of 8 colours, ink included: moon white, three silver-stone tones, a night blue and two pale blues. Like Melora's, no face, no figure and no text. Sheet: `.snaps/art/map/sehanine-shrine-pass1.png`, each version at 8x and in a lineup beside Lyra, Pelor's statue and Melora's shrine on grass and on the shrine floor, at 3x and 1x (Pelor's and Melora's are read for the sheet only).

**Guesses:** all of it beyond "moon motifs, silver and pale blue" (the brief): the three forms, the star glints, the fluting and the steps. **Doubt:** A can read as a trophy and B as a birdbath at 1x; C reads most surely as the moon.

### Ambrosia, pass 2 (`obj_ambrosia.py`; pass 1 is `obj_ambrosia_pass1.py`, kept as a record)

**Size:** 4 x 5 tiles, 96 x 120 (D-444), anchored like the other objects at its bottom; one still front view. `obj_ambrosia.py` writes `out/obj-ambrosia.png` and `.json` (id, size, palette, rows, as the other object files) and the sheet `.snaps/art/map/ambrosia-pass2.png`: the painting, pass 1 and pass 2 at 3x side by side, pass 2's face at 6x, both at 1x beside Lyra, and pass 2 on the game's grass at 3x. Pass 1's sheet is `ambrosia-pass1.png`; `obj_ambrosia_pass1.py` now writes only `out/obj-ambrosia-pass1.png`.

**Pass 2, to the PM's notes on pass 1** (a round crown on two arms, a smooth face, a trunk like a plank; the user wants him to read as the painting, not cartoony):
- **Crown:** wider than tall (94 x 52) and layered: six masses of the same hand-drawn clumps, three upper ones painted behind the boughs and three lower ones in front, spreading past the trunk on both sides, with gaps between them where the boughs show and motes of light drift.
- **Boughs:** five from the top of the trunk, two out wide and nearly level (moss on their backs and hanging under them), two steep ones up between the masses, one straight up behind the middle mass; each row drawn by hand, lit on its upper side.
- **Face:** aged and gnarled: a heavy brow ridge arched over each eye with deep shadow under it, two broken furrows across the brow and frown lines between the brows, deep-set glowing eyes in dark sockets, crow's feet and bags, cheekbones over hollows, deep furrows down the cheeks, a long nose with a knot on its bridge and a broad tip, deep folds from the nose past a quiet smile, and the bark falling from the chin in strands to a point, like a beard. A fourteenth colour, a bark highlight, catches the brow ridge, the nose and the cheekbones.
- **Trunk:** broader at the base, flaring from 34 px at the face to the full width in five roots (two far out to the sides, three to the front), a mossy bulge on the west and a burl on the east.

**Pass 1** (below, as drawn):

**Design source:** the user's painting, `../art-portrait/paintings/ambrosia.jpeg`: an old tree whose trunk is a face, the eyes half closed and glowing, a long nose, a quiet closed-mouth smile, the bark running down from the chin like a beard; gnarled boughs with moss on them and hanging from them; a crown of golden leaves that glow, sparkles of light in it; golden leaves drifting. The brief (D-420): a giant tree with glowing golden leaves and a face in his trunk.

**Drawn by hand:**
- **Palette:** 13 colours, ink included, read off the painting: a sparkle white and a glow gold; four leaf tones (lit gold, amber, shaded orange, a deep red-brown); four bark tones (the face's lit gold-olive down to the furrows' near-black); two mosses.
- **Crown:** four leaf clumps drawn by hand (22, 16, 12 and 9 px wide, each lit from the top left with leaf notches in it), placed one by one by hand in five tiers from the top down, each tier over the lower half of the one above, as SF2's trees are built; some clumps and the crown's underside in the next tones down (the same drawings, darker keys) so the masses read. Five big four-ray sparkles and ten small ones placed by hand.
- **Face:** on the trunk, 32 px wide (D-444): a heavy lit brow, the eyes as glowing slits between ink lids, a long nose lit on its west side with its nostrils and the shadow under it, the folds from the nose to the mouth, an ink smile turned up at the corners over a lit lower lip, and the bark running down from the chin in furrows like a beard. A glow in the brow.
- **Boughs, moss, roots:** two boughs from his shoulders up into the crown, lit along the top, moss on their backs and ten strands hanging under them; a mossy bulge on his west side and a burl on the east; six roots gripping the lawn.
- **Drifting leaves:** six single gold pixels on the lawn below the crown, outside the outline.

**Guesses** (the painting doesn't show these), for the user: his roots; the crown's whole shape (the painting crops it); two boughs where the painting has more, spreading wider; the light from the top left as on the sprites (the painting lights his face from the glow above); one glowing knot on his west side where the painting has several; the drifting leaves as fixed pixels; no shade on the lawn (the crown's shade, D-420, is the map's to draw). **At 1x** the glowing eyes read, and the nose and smile read only as shading.

**Measured (pass 1):** 13 colours; opaque area 7,124 px of 11,520; ink 561 px (the outline, the eyes' lids and the smile).

**Measured (pass 2):** 14 colours; opaque area 7,108 px of 11,520; ink 661 px.

## Chapter 3's fae creatures, pass 1 (D-431, D-436, D-437, D-438, D-439)

The five new creatures of Chapter 3's five fights (two in the dungeon, three with the hags at the Lily), made the way the Chapter 2 enemies were, with an SF2 enemy as the base for pose, proportions and walk only. There's no painting, so each is drawn from its name and role and the PM's one-line brief, and the whole look is a guess for the user, listed on its sheet. Every pixel is drawn by hand as raw layers (inner ink by hand) and stacked with `mon_kit.stack()`, which outlines each layer; `mon_kit`'s generated shading (`light`, `mottle`, `streaks`) is not used. The sheets come from `present_fae.py` (`python3 -I mon_<id>.py --sheet`, never overwriting): 8x, 4x and 1x, the base's map frames in our order, the sprite beside Lyra and the fae drawn before it on the game's grass, the brief, the guesses, the measure.py table and the overlap with the base frame by frame. Strips: `out/mon-<id>-map.png`. Nothing is exported or wired.

| Creature | File | Base | Why this base | Silhouette / ink IoU | Colours |
|---|---|---|---|---|---|
| Redcap (pass 2) | `mon_redcap.py` | SF2's dark dwarf | Squat and broad, a big blade raised at one side, a heavy plod | 0.63-0.69 / 0.14-0.22 | 13 |
| Sprite | `mon_sprite.py` | SF2's harpy | A small flyer, wings in a V from its shoulders, a wingbeat for a walk | 0.35-0.57 / 0.14-0.18 | 12 |
| Dryad | `mon_dryad.py` | SF2's witch | A slim woman, a long robe flaring at the hem, a weapon in one hand | 0.62-0.77 / 0.19-0.23 | 11 |
| Faerie Dragon (pass 2) | `mon_faerie_dragon.py` | SF2's wyvern | A small flying dragon, wings spread either side of a raised head, a hanging tail, a wingbeat for a walk | 0.14-0.66 / 0.05-0.20 | 10 |
| Quickling (pass 2) | `mon_quickling.py` | SF2's goblin | A small humanoid in a low crouch, knees bent, a weapon ready; a bouncing walk | 0.49-0.58 / 0.22-0.26 | 10 |

### Redcap, pass 2 (`mon_redcap.py`; pass 1 is `mon_redcap_pass1.py`, kept as a record)

**Brief:** melee, heavy, Sword Slash (D-431); four in each witch's fight (D-436, D-437, D-438). The PM: "a squat, wiry old fae in a blood-red cap and iron boots, with a scythe."

**Pass 2, to the PM's notes on pass 1** (the haft at his side and the blade over his head framed him like a doorway, and he read as a garden gnome, not a heavy). Kept: the tall blood-red cap, the ashen skin, the red eyes and the iron boots. Changed:
- **The scythe:** slanted across him in his left fist, which is at his chest. In front, the snath runs from between his boots, across his belly and over his left shoulder, and the blade stands up behind that shoulder, out to one side. In profile it lies on his far shoulder, the blade hanging behind his back, his far fist at his chest and the snath's butt poking out in front. From behind, only the blade shows, behind his left shoulder. Nothing frames him.
- **Heavier:** a new base, SF2's dark dwarf, for a squat, broad build. Broad hunched shoulders rise beside a head sunk between them. He has thick arms with big fists, a barrel chest, short thick legs, and big iron boots with a shine and dark soles. He fills the tile's width (21-24 px) at the heroes' height.
- **Meaner:** glowing red eyes under grey brows that slant down to his nose in ink, and a wide black maw with four white fangs. Pass 1's wisp of beard is gone, so the fangs read at 1x. The sheet's guesses now say red eyes (pass 1's said "ink dots", a slip).

**Kept from the base:** the dark dwarf's squat, broad proportions, a big blade raised at one side, and its frame pairs. The walk is a plod: each B frame sinks 1 px onto spread boots (front, back) or a stride (profile).

**Drawn by hand:**
- The cap's tip flops back in profile, and the band is in shade.
- Grey hair and brows, and pointed ears.
- A ragged leather jerkin with a back seam and a fold over the belly, and a belt with an iron buckle.
- The scythe: a curved iron blade with a bright edge and a light wooden snath.
- The snath and fists that cross his body are laid on last with their own hand-drawn ink, so they don't get a second ring.

He has 13 colours of his own.

**Guesses** (all of the look):
- his ashen grey-green skin;
- the cap's shape;
- "old" shown only as grey hair and bushy brows;
- the pointed ears, the glowing red eyes, the slanting brows and the four-fanged maw;
- the leather jerkin, and his bare fists;
- the scythe in his left fist, slanted across him, with the blade behind his shoulder;
- his size: the heroes' height with the cap, broader than any of them.

**Measured:**
- Silhouette IoU 0.63-0.69 and ink IoU 0.14-0.22 against the dark dwarf.
- 12-13 colours a frame.
- Ink share 37.8% (34.5-39.5). That is under the heroes' p10, and the back view is the lowest: a broad plain jerkin.
- Cluster 4.4 px; opaque 334-407 px.
- Sheet: `.snaps/art/map/mon-redcap-pass2.png`.

**Pass 1 (`mon_redcap_pass1.py`; sheet `mon-redcap-pass1.png`):**
- Its base was SF2's goblin.
- He was wiry and big-headed, with thin legs in iron boots, a wisp of beard and a two-fanged grin.
- He held the scythe upright at his side, its long blade sweeping over his head.
- Measured: silhouette IoU 0.63-0.72 and ink IoU 0.22-0.26 against the goblin; 11-12 colours; ink share 44%.

### Sprite (`mon_sprite.py`)

**Brief:** ranged, a glass cannon, flying, Bow Shot (D-431); five in each of the five fights (D-431, D-432, D-436, D-437, D-438). The PM: "a tiny winged fae archer with a bow."

**Kept from the base:** the harpy's wings in a V rising from its shoulders, and its frame pairs. Its walk is a wingbeat: in A the wings are up, and in B they sweep down and the body rides 1 px higher. It hovers over a small shadow of its own, as Chapter 2's flyers do.

**Drawn by hand:**
- It is smaller than the harpy and the heroes: about two thirds of their height, a big head on a small body.
- Gold hair with a fringe, pointed ears, pale skin and big dark eyes.
- A violet tunic cut like petals, with bare arms and dangling legs.
- Two pairs of clear, pale-blue wings with a lit leading edge and darker veins: in front and behind, the upper pair long and the lower pair short; in profile, both rise up and back.
- A short wooden bow held out in its left hand: the stave bowed out, the string straight.
- From behind, a quiver of arrows across its back, its fletchings over its right shoulder.

12 colours of its own.

**Guesses** (all of the look):
- its size;
- the dragonfly wings, two pairs, clear and pale blue;
- the gold hair, pale skin, pointed ears and big dark eyes; a child-like fae face, not a fierce one;
- the violet petal tunic;
- the bow in its left hand, and the quiver;
- that it never touches the ground.

**Measured:**
- Silhouette IoU 0.35-0.57 and ink IoU 0.14-0.18 against the harpy. It is smaller, so far under 0.86.
- 11-12 colours a frame.
- Ink share 44.5% (42.3-46.1).
- Opaque 223-293 px.
- Sheet: `.snaps/art/map/mon-sprite-pass1.png`.

### Dryad (`mon_dryad.py`)

**Brief:** Shillelagh (Thump's free attack, melee) and Poison Spit (the Death Dog's); three in Greensong's fight (D-436). The PM: "a tree spirit, bark skin and leafy hair, with a wooden cudgel."

**Kept from the base:** the witch's slim build, her long robe flaring at the hem, a weapon held in one hand at her side, and the frame pairs. The walk is the witch's 1 px bob, with the hem changing. Here B sinks rather than rises, so her leaf tips never touch the frame's top, and the roots at the hem draw in.

**Drawn by hand:**
- **Face:** bark in a lighter grain than her body, with glowing sap-green eyes, furrowed cheeks, a grain line down the brow and a small dark mouth.
- **Hair:** clumps of bright leaves, inked between them, with leaf tips at the edge and a few pink blossoms. It falls round her face to below her shoulders, and from behind as a long lock down her back.
- **Body:** bark shoulders and arms. A gown of bark flares from a narrow waist, its grain running down, and ends in mossy roots at the hem.
- **Cudgel:** a knobbed blackthorn club, raised out at her side in her right hand. In profile it is held up in front of her.
- From behind, the leaves and the gown make her a small tree.

11 colours of her own.

**Guesses** (all of the look):
- a woman, slim, the heroes' height;
- the bark face, the glowing eyes and no nose from the front;
- the leaf clumps and the blossoms;
- the bark gown with no legs, flaring into roots;
- the cudgel's shape and how she holds it;
- nothing shows the Poison Spit.

**Measured:**
- Silhouette IoU 0.62-0.77 and ink IoU 0.19-0.23 against the witch.
- 10-11 colours a frame.
- Ink share 43.9% (40.3-46.4).
- Edge ink 100%: the hair starts at row 1, so its tips get their ring.
- Opaque 265-350 px.
- Sheet: `.snaps/art/map/mon-dryad-pass1.png`.

### Faerie Dragon, pass 2 (`mon_faerie_dragon.py`; pass 1 is `mon_faerie_dragon_pass1.py`, kept as a record)

**Pass 2, to the PM's notes on pass 1:** the side frames read as a dragon, but the down frames read as a moth, with big side eyes over a grin on a round teal head between four wings, and the down frame is the one seen most on the battle map. Only the front and back changed:
- **Front:** a dragon's head held high on a thick neck, clear of the wings. It has little horns swept back at the skull's corners, small gold eyes set high on the sides of its head, and a short muzzle pointing at the viewer, with nostrils and a fanged mouth on it.
- **Body:** a plump body with a cream throat and belly, and four short legs with white claws out at its sides.
- **Wings:** the forewings now root lower, behind its shoulders, so their inner edges stay off the head.
- **Back:** the up frames match: the horns, the back of the head, the thick neck, and a plump back with the sheen down its spine.
- **Unchanged:** the colours, the wings' shapes and eye-spots, the size, the tail and the side frames.
- Pass 2 measured: silhouette IoU 0.14-0.66 and ink IoU 0.05-0.20; ink share 41.1% (35.8-44.4); edge ink 100%; opaque 189-344 px.
- Sheet: `.snaps/art/map/mon-faerie-dragon-pass2.png`.

Pass 1, as first written (its front and back are superseded above):


**Brief:** flying, with Bite and Fire Breath (the Hellhound's); three in Azirssa's fight (D-437). The PM: "a small dragon with butterfly wings, iridescent."

**Kept from the base:** the wyvern's flying layout and its frame pairs:
- **Front:** a raised head between wings spread wide on either side, the body and a hanging tail below.
- **Profile:** the head and neck forward, the wings up off the back, the tail trailing.
- **The walk:** a wingbeat. In A the wings are up; in B they sweep down and the body rides 1 px higher. It hovers over a small shadow of its own.

**Drawn by hand:**
- It is smaller than the wyvern, and mostly wing.
- **Scales:** teal, with violet for shade and a pale-green sheen.
- **Head:** big gold eyes at the sides of its head, little white horns, nostrils and a fanged grin.
- **Body:** a cream belly; white claws, tucked; a tail that curls to one side and ends in a spade.
- **Wings:** butterfly wings in two pairs, running pink at the tips through violet to blue at the roots. Each forewing has a gold eye-spot with a white heart, and each hindwing has a small eye-spot and a tail-point.
- "Iridescent" is drawn as hue, not as a light pass.

10 colours of its own.

**Guesses** (all of the look):
- its size;
- what "iridescent" looks like here (the teal-violet-green scales and the pink-violet-blue wings);
- the eye-spots;
- the head (eyes, horns, grin), the cream belly and the spade tail;
- nothing shows the Fire Breath.

**Measured:**
- Silhouette IoU 0.14-0.67 and ink IoU 0.05-0.22 against the wyvern. Profile B is the lowest, because the wyvern's B is a low glide.
- 9-10 colours a frame.
- Ink share 41.7% (36.1-44.4).
- Edge ink 100%: every wing tip is kept a pixel inside the frame.
- Opaque 189-299 px.
- Sheet: `.snaps/art/map/mon-faerie-dragon-pass1.png`.

### Quickling, pass 2 (`mon_quickling.py`; pass 1 is `mon_quickling_pass1.py`, kept as a record)

**Pass 2, to the PM's notes on pass 1:** the side frames worked, but from the front and back the splayed legs and the two blades angled down and out made six thin legs under a round white dome, which read as a spider or a tick. Only the front and back changed:
- **Legs:** under its body in a runner's crouch, knees bent, the feet no wider than its hips. B drops 1 px with the knees bending deeper.
- **Blades:** held close at its sides, points down. They are laid on with their own ink so they don't get a second ring, and they no longer reach out like legs.
- **Hair:** three white spikes over a blue-grey head, so the face, the long ears out to the sides and the wide grin read first. From behind, the three spikes over the back of its head, with the ears out to the sides.
- **Dust:** pass 1's dust puffs in front and back B are gone, because they added to the legs.
- **Unchanged:** the colours, the size, the dashing profile and its unringed streaks.
- Pass 2 measured: silhouette IoU 0.49-0.58 and ink IoU 0.22-0.26; ink share 47.4% (43.8-49.4); edge ink 100% in the front and back, 90% in the profile (the streaks); height 18-20 px.
- Sheet: `.snaps/art/map/mon-quickling-pass2.png`.

Pass 1, as first written (its front and back are superseded above):


**Brief:** fast melee with the skirmisher move type: Scratch (D-438), plus Azrael's Expose Weakness and Steady Hands (D-439). Three in Morgana's fight. The PM: "a tiny, blur-fast fae with little blades."

**Kept from the base:** the goblin's small crouching build (a big head, thin limbs, knees bent) and its frame pairs. The walk is a bounce: each B frame drops 1 px onto knees spread wider (front, back) or onto legs passing under it (profile).

**Drawn by hand:**
- It is smaller than the goblin: about three quarters of the heroes' height, 18-19 px tall.
- **Head:** dusky blue-grey skin, wild white hair in spikes, long pointed ears (laid back when it dashes), yellow eyes and a toothy grin.
- **Clothes:** a ragged red-orange scarf and loincloth.
- **Blades:** a little blade in each hand, held point down and out. In profile, one is thrust out in front.
- **Profile:** a dash, leaning in, mid-stride, the scarf's ends flying out behind.
- **"Blur-fast":** pale speed streaks trailing it in profile, and puffs of dust at its feet in front and back B. Both are laid on raw, with no ring, so the measured edge ink is 90-94% in those frames and 100% elsewhere.

10 colours of its own.

**Guesses** (all of the look):
- its size;
- the skin, hair, ears, eyes and grin;
- the scarf and loincloth;
- the two blades and how it holds them;
- the speed streaks and dust as its "blur";
- nothing shows Expose Weakness or Steady Hands.

**Measured:**
- Silhouette IoU 0.43-0.51 and ink IoU 0.21-0.25 against the goblin.
- 8-10 colours a frame.
- Ink share 47.7% (46.5-48.8).
- Height 18-19 px, under the heroes' range by design (tiny).
- Opaque 204-226 px.
- Sheet: `.snaps/art/map/mon-quickling-pass1.png`.
