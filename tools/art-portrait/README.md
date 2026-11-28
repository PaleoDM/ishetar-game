# art-portrait: 48×64 dialogue portraits

Portraits drawn as palette-keyed text grids, measured against Shining Force II's real portraits. The tools use plain Python and PIL. Run every script with `python3 -I` from this folder. The rules are in `planning/design/portrait-grammar.md`.

| File | What it does |
|---|---|
| `lyra.py` (one per character) | The portrait: a palette, `BASE` (hair, face, ears, neck, clothes as a 64-row grid) and feature stamps (brows, eyes, nose, mouth, freckles) pasted per expression. Writes `out/<key>-portrait.png` (neutral, talking, eyes closed). `python3 -I lyra.py neutral` prints one expression as ruled ASCII. |
| `pgrid.py` | Grids to pixels: parse, stamps, patches, the banded backdrop with dithered seams, previews, ruled ASCII, and `fill_cols`: hair and beard strands drawn one column at a time into a placeholder mass. |
| `sheet.py` | Finds and reads the three portraits on a full SF2 sheet (`art-reference/sf2/full/`), as keyed grids or images. It reads the local reference at run time and stores no SEGA pixels. |
| `study.py` | The measurements behind the grammar doc. `study.py masks` draws the hand labels for checking. |
| `measure.py` | Colours, contrast, dark share, cluster size, single-pixel count and the expression diffs, each beside the range of SF2's 23 faces. `--base sarah:m` adds the dark-line overlap with the base (`:m` = mirrored), beside the overlap of two different SF2 faces. |
| `kit.py` | A fast kit, tried on the first Rooker and set aside: its cel-shaded polygons came out far below SF2's detail. Not used for heroes. Its parts are polygons and ellipses, one cel-shading rule (light from the top-left), outlines against whatever is behind, and a shared stamp library (eyes in six kinds, closed eyes). |
| `draft.py` | Lays out Lyra's large masses (hair, face, ears) as a first grid. It's the starting block that was pasted into `lyra.py` and then edited by hand. |
| `snes.py` | A stand-in dialogue box for review sheets. It uses the real layout from `src/ui/dialogue.ts`, the window frame and fill rules, and the game font parsed from `src/art/font.ts`, all read at run time. |
| `present.py` | The review sheet: `python3 -I present.py lyra` writes `.snaps/art/portrait/lyra-portrait-pass1.png` (outside git), with the measure table and the base-overlap check. |
| `cmp.py` | Scratch check while drawing: the base beside ours at 8x and 2x. |

## Provenance: Lyra, pass 1 (D-103)

**Base:** Shining Force II, Sarah, the three portraits on `art-reference/sf2/full/sarah.png` (x 2, 52, 102; y 2), **mirrored**. The mirror turns her face toward the text box, as in the player's portrait, and puts the light on the top-left, the game's rule.

**Kept from the base (construction only):**
- the head's size and place: the crown cut by the top edge, the cheeks about 32 px wide
- the eye line (rows 27–34)
- the slight turn of the face
- the ears set at the sides at eye level

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of her own on the Genesis grid. No colour is shared with the base. The tones are shared between materials as SF2 does: the copper's dark is the skin's line tone, the copper's light is the skin's deep shadow, the skin mid is the copper's sheen, the mail's light is the eye-white's shade, and the iris greens are the backdrop's.
- **Face shape:** a rounder, shorter face. The chin moves up from row 60 to 56, with a new jaw line, and armour fills the rows below.
- **Hair:** a copper jaw-length bob, parted in the centre, that curls under at the jaw. It has a sheen band on the crown and strand lines. It replaces Sarah's long blue hair and her fringe; Lyra's forehead is open.
- **Ears:** long, pointing up and out, their tips against the backdrop. Sarah's are short and horizontal.
- **Eyes:** calm green almond eyes with a lid crease, a heavy two-row lash and a catchlight on the upper-left of both irises. Sarah's are huge round red eyes.
- **Brows, nose, mouth, freckles:** new stamps. Sarah's brows are hidden under her fringe, and she has no freckles.
- **Expressions:** the talking mouth (teeth, interior, tongue) and the closed eyes (lid, crease, a downward lash arc) are new drawings, not Sarah's.
- **Below the jaw:** slim gold pauldrons at the corners, grey mail at the shoulders and a gold gorget, replacing Sarah's red collar and hair.
- **Backdrop:** a two-green greenhouse light with dithered seams, after the player's portrait. Sarah's is a red-to-skin gradient.

**How different, measured** (`python3 -I measure.py out/lyra-portrait.png --base sarah:m`):
- **Dark lines (L < 70):** Lyra's overlap with mirrored Sarah is 0.25–0.26. For two different SF2 faces it is 0.13–0.29 (p10–p90; median 0.18).
- **Ink only (L < 30):** Lyra is at 0.09–0.11, against 0.02–0.15 (median 0.10) for two different faces.
- Lyra sits in the upper half of the first range, as expected when the face's construction is shared, but she is no closer to Sarah than one SF2 character is to another.

## Provenance: Rooker, pass 1 (D-103, by hand)

The first Rooker came from `kit.py` and fell far below SF2's detail (clusters of 20.6 px). This one replaces it, built by hand as Lyra was. The kit stays in the folder but isn't used for heroes.

**Base:** Shining Force II, Tyrin, `art-reference/sf2/full/tyrin.png`, **mirrored** so the face turns toward the text box.

**Kept from the base (construction only):**
- a brim across the brow, with the eye line just under it (rows 27-33)
- a long nose down the middle
- a beard filling the lower half, the head filling the frame

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of his own. The hair greys are also the skin's cool shadows, the eye bags and the irises; the hat's darkest blue is the robe's fold and the backdrop's lower band. Warm pale skin, violet-grey shadows.
- **Hat:** a floppy blue wizard's hat with two creases across the crown, its tip folding over to the right, a wide brim that droops at the sides, and gold stars. Tyrin has a twisted brown hood.
- **Hair and beard:** long, stringy grey hair hanging to the frame's foot, drawn as strands one column at a time (`pgrid.fill_cols`), lit on the left and in shadow on the far side; a long grey beard in six locks with a parting, and a drooping moustache. Tyrin's beard is short and green-brown.
- **Face:** narrow and gaunt, with sunken temples, cheekbones and hollow cheeks. Round, staring eyes, white all round a small grey iris, sunk in shadowed sockets, with heavy bags. Bushy grey brows, raised at the inner ends. A long thin nose. Tyrin's eyes are narrowed and yellow under a scowl.
- **Expressions:** the talking mouth (crooked teeth under the moustache) and the closed eyes (a heavy lid, the lash a downward arc, the bags kept) are new drawings.
- **Shoulders:** a navy robe with gold stars at the corners.
- **Backdrop:** violet over navy.

**Measured** (`python3 -I measure.py out/rooker-portrait.png --base tyrin:m`):
- **Ink only (L < 30):** 0.07 in all three expressions, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.27-0.28, against 0.13-0.29. High in the range, as expected with the brim and beard construction shared, and inflated by the navy hat and robe falling under the cut.
