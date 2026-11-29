# art-portrait: 48×64 dialogue portraits

Portraits drawn as palette-keyed text grids, measured against Shining Force II's real portraits. The tools use plain Python and PIL. Run every script with `python3 -I` from this folder. The rules are in `planning/design/portrait-grammar.md`. **Read its §10 first: how a portrait is made.** Every approved portrait was drawn by hand on the base's own drawing, never generated.

| File | What it does |
|---|---|
| `lyra.py` (one per character) | The portrait: a palette, `BASE` (hair, face, ears, neck, clothes as a 64-row grid) and feature stamps (brows, eyes, nose, mouth, freckles) pasted per expression. Writes `out/<key>-portrait.png` (neutral, talking, eyes closed). `python3 -I lyra.py neutral` prints one expression as ruled ASCII. |
| `pgrid.py` | Grids to pixels: parse, stamps, patches, the banded backdrop with dithered seams, previews, ruled ASCII, and `fill_cols`: hair and beard strands drawn one column at a time into a placeholder mass. `grid` reads rows typed in groups of eight (spaces dropped); `dither` turns hand-placed dither keys into a 50% checker of two palette tones; `leaf` paints one hand-placed leaf, frond, plait, ear or lock (a root, a tip and a width, lit from the top-left), placed back to front. |
| `harness.py` | The run harness for the Chapter 1 portraits (`meris.py` on): frames, images, the strip and the ASCII view. It draws nothing. |
| `sheet.py` | Finds and reads the three portraits on a full SF2 sheet (`art-reference/sf2/full/`), as keyed grids or images. It reads the local reference at run time and stores no SEGA pixels. `EXTRA` names bases that sit on another reference sheet (Mitula, on `npcs/npcs.png`); they can be a base but are not among the 23 reference faces. |
| `study.py` | The measurements behind the grammar doc. `study.py masks` draws the hand labels for checking. |
| `measure.py` | Colours, contrast, dark share, cluster size, single-pixel count and the expression diffs, each beside the range of SF2's 23 faces. `--base sarah:m` adds the dark-line overlap with the base (`:m` = mirrored), beside the overlap of two different SF2 faces. |
| `kit.py` | A fast kit, tried on the first Rooker and set aside: its cel-shaded polygons came out far below SF2's detail. Not used for heroes. Its parts are polygons and ellipses, one cel-shading rule (light from the top-left), outlines against whatever is behind, and a shared stamp library (eyes in six kinds, closed eyes). |
| `draft.py` | Lays out Lyra's large masses (hair, face, ears) as a first grid. It's the starting block that was pasted into `lyra.py` and then edited by hand. |
| `snes.py` | A stand-in dialogue box for review sheets. It uses the real layout from `src/ui/dialogue.ts`, the window frame and fill rules, and the game font parsed from `src/art/font.ts`, all read at run time. |
| `present.py` | The review sheet: `python3 -I present.py lyra` writes `.snaps/art/portrait/lyra-portrait-pass1.png` (outside git), with the measure table and the base-overlap check. A module's `SHEET_KEY` renames the sheet (the Chapter 2-4 cast: `npc-<id>`). |
| `cmp.py` | Scratch check while drawing: `python3 -I cmp.py meris` puts the base beside ours at 6x and 2x and prints the measure rows and the base overlap. |
| `lyra_b.py`, `azrael_b.py` (version B) | The same three expressions drawn by the version-B method (below). `KEY` is `<name>-b`; `GUIDE` names the underlay's crop, `A_NOTE` and `B_NOTE` label the A/B sheet, `HEAD_CROP` picks a head detail when the head is small in the player's portrait. |
| `guide.py` | The version-B underlay: `python3 -I guide.py lyra_b` downscales the player's portrait to the module's 48×64 crop and writes it at 1x and ruled at 9x to `out/`. It is checked against, never pasted. |
| `lyra_c.py`, `azrael_c.py`, `miss_tibbets_c.py` (version C) | The middle ground (below). The heroes' C is A's grid and stamps changed by hand; Miss Tibbets's C is drawn in that style from her source portrait. `KEY` is `<name>-c`; `C_NOTE` labels the sheet. |
| `miss_tibbets.py` (shipped) | Names Miss Tibbets's shipped version and writes it under her own key (`out/miss-tibbets-portrait.png`): D, approved for now. Her A is `miss_tibbets_a.py`, a record; `ab.py` takes `<key>_a` as A when it exists. |
| `vicas_e.py` (version E) | Vicas: A's layout (on Lemon) with D's scales and a sterner, calmer face (below). `KEY` is `vicas-e`; `E_NOTE` labels the sheet. |
| `miss_tibbets_d.py`, `vicas_d.py` (version D) | A style-A reskin on a new base (below): Miss Tibbets on SF2's Mitula, Vicas on SF2's adult Kiwi. `KEY` is `<name>-d`; `D_NOTE` (and Vicas's `A_NOTE`) label the sheet. |
| `standin_sheet.py` | The side-by-side for the two Chapter 1 stand-ins (Hrothgar, Quetzi; 2026-11-29): `python3 -I standin_sheet.py` writes `.snaps/art/portrait-standins-hrothgar-quetzi.png` (outside git): each at 4x beside its base, the user's art or map sprite and two approved portraits, then at 1x and in the dialogue box. |
| `ab.py` | The comparison sheet: `python3 -I ab.py lyra` writes `.snaps/art/portrait/lyra-portrait-AB.png` (outside git), `ab.py lyra abc` adds C (`-ABC.png`), `ab.py miss_tibbets ac` shows A and C only, `ab.py miss_tibbets acd` adds D, `ab.py vicas ad` shows A and D, and `ab.py vicas ade` adds E. When a D on its own base is on the sheet, that base's three portraits sit under the player's portrait. Each version's three expressions at 4x and 1x, the player's portrait, each dialogue mock (2x, cropped to the box) and a line of measure numbers. |

## Version B: drawn from the player's portrait (the method change)

Version A of each portrait is a reskin on an SF2 face (D-103). The user's review of the heroes: the faces copied SF2's long, narrow, youthful construction and came out too skinny and flat next to the players' own portraits (D-067). Version B tests another split: **Shining Force II for the size and the craft, the player's portrait for the likeness.**

- **Same frame and expressions:** 48×64, neutral, talking (mouth only) and eyes closed (eyes only), so A and B swap in dialogue.
- **No SF2 base.** There is no `BASE_SHEET`; the face's construction comes from the player's portrait instead.
- **The guide:** `guide.py` downscales the player's portrait to the 48×64 crop as an underlay for the face's width, the jaw, the age, the build, the pose, the head turn and the light. It is never shipped, pasted or quantized: every pixel of a B grid is keyed by hand, under the grammar's craft rules (15 colours on the Genesis grid, coloured outlines, SF2-sized clusters).
- **Against the flatness:** one key light from the side the player's portrait is lit from, a real shadow side with a terminator that follows the form, form shadows under the brow, nose, cheekbone, jaw and hair, a 4–5 tone skin ramp, hand-placed 50% checkers at the tone edges (`DITHER`), and a rim light where the portrait has one.
- **A tighter crop:** the face fills more of the frame, with the shoulders and armour below.
- **The light rule:** B follows each player's portrait, so a B portrait may be lit from the right where the portrait is (Lyra), against the game's top-left rule (style guide §6). That is part of what the A/B tests.

### Provenance: Lyra B

- **Source of the likeness:** `Archive/Ishetar Web Game/Art Assets/Character Portraits/Lyra Portrait.png` (read-only), guide crop x 296, y 62, width 320 (`GUIDE`).
- **Taken from the portrait:** the full, round face (about 31 px across the cheeks, against A's narrower V jaw), the soft wide jaw and the chin at row 53, the three-quarter turn toward the text box, the long near ear sweeping up and out, the freckles, the arched copper brows, the full lips and the grey-green collar over a gold gorget and pauldrons. Her eyes are open in the neutral frame (the portrait's are closed over her tea; the closed frame keeps that look).
- **The light:** the portrait's own, a soft key from the upper right, the side she turns to (measured on the guide: the near cheek at L 115–135, the lit plane at 170–190). The near cheek, the ear and the near hair are the shadow side; the nose throws its shadow onto the near cheek.
- **Kept from the approved design, not the portrait:** the jaw-length copper bob parted near the centre (the map sprite's hair, D-107), not the portrait's long hair; the copper ramp of version A's palette.
- **Palette:** 15 colours. The copper's dark is the skin's line tone; the copper's light is the skin's deep shadow and the lips; the skin's mid is the copper's sheen; the greens are the greenhouse, the irises and the collar.
- **How it was drawn:** the grid typed by hand row by row, the face's tones then re-keyed as hand-written runs per row (shadow, mid band, lit plane, the far contour), the terminator and the far contour's turning edge then broken with hand-placed checkers, and strand ends and sheen dabs placed one by one in the hair.

### Provenance: Azrael B

- **Source of the likeness:** `Archive/Ishetar Web Game/Art Assets/Character Portraits/Azrael Portrait.png` (read-only), guide crop x 420, y 214, width 72 (`GUIDE`); the head is about 50 px wide in the source, so the guide is an enlargement and only its proportions are used.
- **Taken from the portrait:** a broad, square-jawed adult face (about 30 px across, the jaw's corner at row 45, the chin flat at row 54), heavy low brows angled into a scowl, the head turned a quarter toward the viewer's left, the visible near ear, warm skin, a black high collar rising to the jaw and dark plate at the shoulders.
- **The light:** the portrait's: a key from the upper left with the near (right) cheek, the ear and the jaw's underside in shadow (short lighting), and the wings' cyan glow as a rim on the hair behind the ear, the armour's edge and a few feather glints beyond.
- **Kept from the approved design:** the bright blue spiked hair and the red eyes (the map sprite's colours).
- **The turn:** he faces away from the text box, as in the portrait. Mirroring him would also mirror the light to the right; B keeps the portrait's pose and light together.
- **Palette:** 15 colours. The hair's pale sheen is the eye white, the catchlight and the rim's hottest tone; the armour's dark is the cowl and the backdrop's lower band.
- **How it was drawn:** a scratch draft laid out the masses (the face and armour keyed as hand-written runs per row, the ear row by row) and the hair as 21 spikes placed by hand with `pgrid.leaf`, back to front; the grid was pasted into `azrael_b.py` and finished by hand: the locks and rim behind the ear, the eye sockets, a t/u checker along the jaw's core shadow, the cheekbone's checkers, the cowl's folds.

## Version C: the middle ground

The user's verdict on the A/B: B's faces were too wide and too shaded, and B fell into the uncanny valley, while A looked deliberately in style. C keeps A's look and takes from B only what helped, lightly.

- **Start from A:** A's grid, palette and stamps (crisp clusters, readable eyes, no speckled skin), so C is A edited by hand, not a redraw. A's provenance (the SF2 base, the reskin record) still holds for C.
- **Width between A and B:** the jaw fuller and the chin a row higher, the cheeks a pixel further out on each side.
- **Modest form shading:** one shadow side of two tones down the far cheek and jaw, in clean shapes; no terminator band across the face and no dither.
- **The game's light and facing:** light from the top-left, and both face the text box, as A does.
- **Likeness, lightly:** Lyra's age and fullness, and Azrael as an adult rather than gaunt.

### Provenance: Lyra C

- **From A:** everything above row 37, the ears, the hair, the eyes, the nose, the freckles, the armour.
- **Changed by hand:** rows 37–55. The cheek runs 2 px wider (the hair curtains lose a pixel each side), and the jaw is rounder and 2–3 px wider, curving to the chin at row 53 instead of A's long V to row 55. The far cheek and jaw carry a two-tone shadow (A's skin mid, then shadow) that widens under the cheekbone, the chin's underside is in the mid tone, and the neck sits in the jaw's shadow. The brows are a row heavier and the lower lip is in the lip tone, after the player's portrait.

### Provenance: Azrael C

- **From A:** the hair, the eyes, the brows, the nose, the mouth, the collar and armour, and A's palette (his skin is not warmed).
- **Changed by hand:** rows 35–54. The cheeks run out to the hair, straight down to a jaw corner at row 44, then a diagonal to a flat chin at row 51 (A's chin was at row 52 at the end of a long V), so the face is 2–7 px wider than A's through rows 40–50 (the most at the cheeks, where A showed the backdrop between face and hair) but narrower and softer-cornered than B's square face. A's half-face split into mid and shadow becomes a clean band down the far cheek and jaw, with a small wedge under the cheekbone; A's two ticks from the nose's wing toward the mouth are kept; the neck sits in the jaw's shadow.

### Provenance: Miss Tibbets C

- **Why not from A:** her A (the reskin on SF2's Jaro) was turned down, so there is no A grid worth keeping. C is drawn in the style the heroes' C set: A's clean SF2 look, light from the top-left, a slight turn toward the text box, one clean two-tone shadow side, no dither.
- **Source of the likeness:** `Archive/Ishetar Web Game/Art Assets/Monster Portraits/Miss Tibbets.png` (read-only), guide crop x 66, y 39, width 282 (`GUIDE`). No SF2 base.
- **Taken from the portrait:** an old elf woman's near-frontal face about 31 px across, the hair pulled back to a topknot with a pale blue band (the topknot cut by the top edge), long ears out at both sides, strong dark brows, pale blue smiling eyes, a broad nose, a wide closed smile, the purple robe crossed at the neck with its lit edge, the orange flower at the far shoulder and the starry night behind her.
- **Her age, in clean lines:** two broken lines across the brow, crow's feet, a line under each eye, the smile's fold on the near side and a few lines on the neck, each in the skin's shadow or line tone; no texture.
- **Palette:** 15 colours. The topknot's band is her irises and a star; the skin's line tone is the flower's heart; white is the eye white, the catchlight, the band's glint and the stars; the robe's shadow is the backdrop's lower band.
- **How it was drawn:** a scratch draft keyed every row by hand as runs or literal strings (the face, the ears, the robe, the flower). The hair's strands were then laid as continuous lines, diagonals one every 6 px toward the topknot across the crown and vertical streaks down the side locks, in place of the single-pixel dabs of the first try, which read as speckle. The grid was pasted into `miss_tibbets_c.py`; the features are stamps.
- **The sheet:** `python3 -I ab.py miss_tibbets ac` writes `miss-tibbets-portrait-AC.png`, A above C.

## Version D: style A on a new base

The user's verdict on Miss Tibbets: A (on Jaro) "doesn't look like a person at all", and C wasn't liked either. Portraits stay in style A (D-125), so D is a style-A reskin (D-103) again, on a base chosen for the person in it.

### Provenance: Miss Tibbets D (D-103, by hand)

**Base:** Shining Force II, Mitula, `art-reference/sf2/npcs/npcs.png`, the third portrait row at the far left (boxes at x 2, 52, 102, y 289; `sheet.EXTRA`), not mirrored: her face already turns a little toward the text box and is lit from the top-left.

**Why this base:** SF2's goddess is its warmest front three-quarter woman's face: big expressive eyes looking out at the viewer, a long nose drawn as one shadow line, a small smiling mouth, a soft V jaw. It is the construction that reads as a person, which A (Jaro's hard profile) and C (drawn with no base) did not.

**Kept from the base (construction only):**
- the face's width at every row, from the temples (x 10-38) and the eye line (x 9-38) to the chin, and the jaw's curve
- the features' placement relative to one another: the eyes (x 12-21 and 30-38), the brows above them, the nose's line on the far side of the bridge, the mouth
- the eye's build: a heavy upper lash with a flick at the outer corner, the eye white shaded under the lid, the iris on the inner side with its pupil and a catchlight on the lit side, the lower lid line
- the slight turn toward the text box and the top-left light
- **Moved:** the whole face sits 5 rows higher than Mitula's (eye line at row 33, chin at row 55), so the robe, the lapels and the flower fit under the chin. Mitula's chin is at row 60 with almost nothing below it.

**Repainted or redrawn (all of it), from her source portrait** (`Archive/Ishetar Web Game/Art Assets/Monster Portraits/Miss Tibbets.png`, read-only):
- **Palette:** 15 colours of her own. The hair's mid is also the night, the irises' rim and the band's shadow; the hair's sheen is the eye white's shade, the lapels' shade and the faint stars; the pale blue is the irises, the band and a few stars; white is the eye whites, the catchlights, the hair's glints and the bright stars; the skin's deep shadow is the flower's shade.
- **Hair:** near-black, swept back from a smooth hairline in mid-tone streaks to a topknot (cut by the top edge) with a pale blue band; a broken sheen halo across the crown with white glints; a few loose strands from the temples down both sides past the jaw, crossing the face's edge. Mitula's is a tall blue coiffure under a tiara.
- **Ears:** long and pointed, sweeping up and out to the frame's top corners, the near one lit with its inner fold. Mitula's are hidden under her hair, with earrings.
- **Face:** an older woman's, peach skin in four tones and a line tone, with clean age lines and no texture: two broken lines across the brow, crow's feet, the hooded lids' crease, lines and soft bags under the eyes, the smile's folds from the nose's wings and the lines below the mouth's corners. Strong dark brows, pale blue eyes, a broader nose with a rounded tip, and a knowing, warm closed smile, the far corner a little higher. Mitula is young, with thin blue brows, amber eyes and a dithered blush.
- **Expressions:** the talking frame opens the smile on the teeth; the closed eyes bring the lid down, the lash a line curving down. Both are new drawings.
- **Below the jaw:** the neck in the jaw's shadow, and a violet robe crossed at the neck with pale lapels, a few folds and the red-orange flower pin on the far side. Mitula's collar is white and gold.
- **Backdrop:** a slate night with stars and two bright crosses. Mitula's is a pale sky.
- **How it was drawn:** a scratch draft placed the hair's streaks and halo, the knot, the ears and the face's spans after Mitula's (measured from her grid), then the form shading as hand-placed runs, the loose strands, the robe and the flower; the grid was pasted into `miss_tibbets_d.py`, and the features and age lines are stamps and hand-placed runs.

**Measured** (`python3 -I measure.py out/miss-tibbets-d-portrait.png --base mitula`):
- **Ink only (L < 30):** 0.05 in all three (0.04-0.05 against Mitula moved up the same 5 rows), against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.20 (0.19-0.20 against Mitula moved up 5 rows), against 0.13-0.29.
- **Detail:** mean cluster 7.6 px with 202 one-pixel details (the approved Lyra A: 5.5 and 312). The face's lit planes are left whole, as in A, rather than broken up.

**The sheet:** `python3 -I ab.py miss_tibbets acd` writes `miss-tibbets-portrait-ACD.png`: A, C and D, each at 4x and 1x, her source, Mitula's three portraits and the three dialogue mocks.

**Shipped:** the user approved D for now ("definitely best so far"). `miss_tibbets.py` now ships D under her key; A (`miss_tibbets_a.py`) and C (`miss_tibbets_c.py`) are kept as records. The game still shows the 64×96 bust on the save screen (`content/ishetar/art/portraits.ts`); wiring the 48×64 portrait in is the art pack's change, outside this folder.

### Provenance: Vicas D (D-103, by hand)

**Why:** the user, on Vicas A (on Lemon): "I'd love if we could make it read more like scales". A reads as a friendly cartoon lizard.

**Base:** Shining Force II, Kiwi, `art-reference/sf2/full/kiwi.png`, the top row of portraits (the adult, promoted form; `sheet.locate` finds it at x 288, 338, 388, y 72), **not mirrored**: his head already turns three-quarters toward the text box, the frill behind the eye on the far left and the face running right under the helmet's brim.

**Kept from the base (construction only):**
- a big snouted head turned three-quarters toward the text box, filling the frame
- a heavy diagonal mass across the top and the far side, from the upper left down to the right edge at row 46 (Kiwi's horned helmet): here the scaled skull, the crest and the heavy brow running into the snout's bridge
- one eye under that mass on the near side (x 9-22), a frill behind it at the left edge (here the cheek frills), the mouth's line across the lower face, and a pale lower jaw at the frame's foot

**Repainted or redrawn (all of it),** after his player portrait (`Archive/Ishetar Web Game/Art Assets/Character Portraits/Vicas Portrait.png`, read-only) and his approved map sprite (`tools/art-map/vicas.py`):
- **Palette:** 15 colours: the map sprite's greens, pale chest, orange eyes and olive robe on the Genesis grid, a five-step scale ramp (deep, shadow, mid, lit, highlight) and a steel-blue backdrop with a pale band. The pale shade is also the throat plates' lines and the robe's lit edge; the scales' highlight is also the spikes' lit edge.
- **Scales, so they read as scales:** imbricate plates, rows offset by half a scale, each lit on its upper left with a highlight and its lower rim in the darker tone, the tones stepped by the light on each plane (top-left light): the skull's crown and the snout's top plane lit, the snout's side and the cheek in the mid tones, the lower snout, the back of the head and the jaw in shadow. Bigger plates (4×4) on the skull and the snout, small scales (4×3) on the cheek and the jaw. Kiwi's skin is smooth.
- **Crest and frills:** five spikes swept back over the skull and three cheek frills behind the jaw, each placed by hand (`pgrid.leaf`), lit on the upper edge, against a pale band in the backdrop. Kiwi wears a horned gold helmet.
- **Face:** a heavy brow overhanging a narrow, level orange eye with a slit pupil, set in the socket's shadow: stern and calm. A long dragon snout running to the frame's edge, with a lit ridge, the far brow over the bridge and a nostril near the tip. A straight mouth down the snout with two fangs. Kiwi has a big round blue eye and an open grin.
- **Below:** the pale jaw and the throat in plates, and the olive robe wrapped at the collar, left over right, with a lit inner edge.
- **Expressions:** the talking frame drops the jaw a little on two rows of teeth; the closed eye brings the scaled lid down. Both are new drawings.
- **How it was drawn:** a scratch draft laid out the masses as hand-placed polygons (skull, snout, cheek, jaw, neck, brow, socket, robe), filled them with the scale tiles toned per plane, and placed the spikes; the grid was pasted into `vicas_d.py` and the eye and mouth are stamps.

**Measured** (`python3 -I measure.py out/vicas-d-portrait.png --base kiwi`):
- **Ink only (L < 30):** 0.06-0.07, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.17-0.18, against 0.13-0.29.
- **Detail:** mean cluster 4.4 px (A: 7.7) with 195 one-pixel details; contrast (L spread) 57.6, inside SF2's range but under its p10 (the head is mostly mid greens).

**The sheet:** `python3 -I ab.py vicas ad` writes `vicas-portrait-AD.png`: A and D at 4x and 1x, his player portrait, adult Kiwi's three portraits and both dialogue mocks.

**Verdict:** turned down by the user: "The face is awkwardly turned and doesn't even fit in frame." Kept as a record; E follows.

### Provenance: Vicas E (A's layout, D's scales)

**Why:** the user, on D: keep A's layout (frontal, fits the frame, faces the viewer) and repaint the head with D's scales so they clearly read as scales; a sterner, calmer face, with a heavier brow and a closed mouth, and a less goofy talking frame.

**Base:** A's grid (`vicas.py`), so A's record holds: SF2's Lemon, not mirrored, construction only. Overlap against Lemon (`python3 -I measure.py out/vicas-e-portrait.png --base lemon`): **ink only 0.06-0.07** (pairs of SF2 faces: 0.02-0.15), **dark lines 0.31** (A: 0.30-0.32, just above the pairs' p90 of 0.29 and inside their range; the number measures dark areas, as A's record says).

**Kept from A:** the whole layout and silhouette: the outline and rims, the crest and cheek-frill spikes, the muzzle's pale tip and nostrils, the jaw, the throat, the robe and strap, the backdrop.

**Changed:**
- **Scales, D's manner:** every scale pixel of the head inside A's rims was repainted as imbricate plates (4×4 on the head, 4×3 on the lower jaw), rows offset by half a plate, each lit on its upper left with a pale highlight and its lower rim dark. The tones step with a light from the top left: bright on the crown, the near side and the muzzle's top, falling off across the far cheek, darker on the lower jaw, nudged by A's own shading. A's scales were dabs on a flat field.
- **Palette:** A's, less the mouth's red and the white (the teeth and catchlights take the pale throat tone), plus D's two extra scale tones (a mid green and a pale highlight). 15 colours.
- **Sterner and calmer:** heavier brows (five rows, lit on top, a dark underside over the eyes, the inner ends low), narrower eyes under them, and a closed, level mouth whose corners turn a pixel down. A's corners rose into a grin and showed two fangs.
- **Talking:** the jaws part on one row of teeth over a dark line (39 px). A's opened a red grin (79 px). The closed eyes bring the scaled lid down with a straight lid line.
- **How it was drawn:** a scratch draft took A's grid, repainted the scale pixels inside A's rims as plate tiles toned by the light, and redrew the mouth's corners; the grid was pasted into `vicas_e.py`, and the brows, eyes, nostrils and talking mouth are stamps.

**Measured:** mean cluster 4.9 px (A: 7.7) with 241 one-pixel details; contrast (L spread) 50, under SF2's range, as A's (48.6) is: the layout is mostly mid greens on a steel-blue field.

**The sheet:** `python3 -I ab.py vicas ade` writes `vicas-portrait-ADE.png`: A, D and E at 4x and 1x, his player portrait, adult Kiwi's three portraits (D's base) and the three dialogue mocks.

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

## Provenance: Azrael, pass 1 (D-103, by hand)

**Base:** Shining Force II, Bowie, `art-reference/sf2/full/bowie.png`, **mirrored** so the face turns toward the text box. Bowie is also the base of Azrael's approved map sprite. Jaro was considered and dropped: his long elf ears and narrow profile don't fit, and the player's portrait shows human ears.

**Kept from the base (construction only):**
- the head filling the frame, the crown cut by the top edge
- a spiky fringe crossing the brow, with hair out to both side edges
- the eye line (rows 29-34) and a chin low in the frame (row 56)

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of his own. The hair's pale sheen is also the eye whites; the armour's darkest is the cloak.
- **Hair:** bright blue spikes swept back and up to the left, placed by hand as 16 spikes (a tip and two roots each, drawn back to front over the hair's dark) in a scratch draft, then pasted and finished here: lit upper edges with sheen dabs, a broken strand line down each spike, lit strands in the depth between them. Three fringe spikes hang over the brow. Bowie's hair is blond and swept the other way, with a headband.
- **Face:** narrower and longer, pale, with a stern set: level red eyes under a heavy lash, straight low brows angled down to the centre, a long jaw, a small hard mouth. Bowie's eyes are big and round, blue, and he smiles.
- **Ears:** a near ear and a small far ear, set behind the side hair.
- **Expressions:** the talking mouth (teeth, a dark interior, the tongue) and the closed eyes (a lid in skin, the lash a downward arc) are new drawings.
- **Below the jaw:** a high armoured collar in two plates beside the neck, a gorget, and a dark cloak over both shoulders. Bowie wears a white collar and a blue tunic.
- **Backdrop:** a flat night blue. Bowie's is a banded sky.
- His wings don't appear in the portrait, so it has one form.

**Measured** (`python3 -I measure.py out/azrael-portrait.png --base bowie:m`):
- **Ink only (L < 30):** 0.04-0.06, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.14-0.15, against 0.13-0.29.

## Provenance: Thump, pass 1 (D-103, by hand)

**Base:** Shining Force II, Jaha, `art-reference/sf2/full/jaha.png`, not mirrored (his face already turns toward the text box).

**Kept from the base (construction only):**
- a round face with wide cheeks filling the frame
- ears out at the sides at eye level
- the eye line and the low chin

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of his own. The copper hair is also the squirrel; the leaf greens are also his irises.
- **Hair:** a curly copper mop, built from curls placed by hand (small stamps, lit on the upper left with a sheen dab, dark underneath), round at the top corners, with curls dipping onto the forehead. Jaha wears a white head-cloth.
- **Ears:** long and pointed, up and out (halfling), the near one large and the far one small, set behind the cheeks. Jaha's are round.
- **Face:** round and full, rosy cheeks dithered into the skin, freckles, merry green eyes with the lower lid pushed up, raised copper brows, a button nose with a sheen, and a broad grin with teeth. Jaha has a big red nose and a closed smile.
- **Expressions:** the talking frame opens the grin to a laugh (teeth, tongue); the closed eyes are happy arcs, curving up like the grin (Bowie's closed frame smiles too). Both are new drawings.
- **Below the jaw:** a mantle of layered leaves, and his squirrel on his shoulder, nose to his cheek, tail curling up behind. Jaha wears a yellow collar.
- **Backdrop:** garden greens, light over darker, with a dithered seam.

**Measured** (`python3 -I measure.py out/thump-portrait.png --base jaha`):
- **Ink only (L < 30):** 0.07 in all three, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.16, against 0.13-0.29.

**The cheeks (the user's note after the beard trial):** the beard was tried and turned down ("better without"), so it is gone and pass 1's grid is back. The cheeks are a step less rosy: the same blush (shape and checker unchanged) in a softer pink, `#FC9090` for `#FC6C6C`; the tongue shares the tone. `python3 -I thump.py sheet` writes `thump-portrait-cheeks.png`, before above after, with the player's portrait and both dialogue mocks.

## Provenance: Vicas, pass 1 (D-103, by hand)

**Base:** Shining Force II, Lemon, `art-reference/sf2/full/lemon.png`, not mirrored (he faces the viewer). Kiwi and Slade, the two SF2 snouts, were considered and dropped: both are profiles, and Vicas faces the viewer with his muzzle toward us.

**Kept from the base (construction only):**
- a frontal head filling the frame, symmetrical
- the outline of the hood around the head, which here becomes the crest and the cheek frills
- the eye line under a heavy brow, and a strong jaw over the collar

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of his own. The pale throat is also the muzzle's tip and the chest; the scales' darkest is their lit edge; the robe's tan edge is also the strap's light.
- **Head:** a dragonborn's, built from planes in a scratch draft and pasted here: a scaled skull dome, wide cheeks, a lit snout bridge that widens to a pale tip with nostrils, a long mouth line that runs back along the jaw and rises toward the cheeks, a lower jaw pale beneath, and a plated throat. Scales are marked sparsely (small dark arcs on the mid tone, light dabs on the lit side). Lemon is a man in a red hood.
- **Crest and frills:** spikes placed by hand (a tip and two roots each, lit on the upper edge, with a lit ridge down the middle): a crest sweeping back and out like horns, three frills at each cheek.
- **Eyes and brows:** deep-set orange eyes with slit pupils under heavy scaled brow ridges.
- **Expressions:** the talking frame opens the jaws (two rows of teeth, the red inside); the closed eyes bring the scaled lid down with the lid line in a downward arc. Both are new drawings.
- **Below the jaw:** an olive monk's robe with a crossed collar and folds, the satchel's leather strap across it. Lemon wears red with a white collar.
- **Backdrop:** steel blue, a lighter band at the top, after the player's portrait.

**Measured** (`python3 -I measure.py out/vicas-portrait.png --base lemon`):
- **Ink only (L < 30):** 0.04-0.05, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.30-0.32, just above the pairs' p90 (0.29) and inside their range (up to 0.44). The number measures dark areas, not drawing: Vicas's scale shadow (L 57) and Lemon's dark hood both fall under the cut over the same frontal head. The ink-only number speaks to tracing.

## Provenance: Miss Tibbets, pass 1 (D-103, by hand; the save screen)

*Version A, now `miss_tibbets_a.py` (key `miss-tibbets-a`), kept as a record: the user turned it down. Her shipped portrait is D (below the Version D heading).*

**Base:** Shining Force II, Jaro, `art-reference/sf2/full/jaro.png`, **mirrored** so she turns toward the text box. Jaro is SF2's strongest three-quarter head with side light and a long pointed ear, which is what the save screen asked for. It replaces the 64×96 busts, which were frontal and flat.

**Kept from the base (construction only):**
- a three-quarter head turned well to one side, the far contour in near profile
- a long pointed ear sweeping out on the near side
- the light from the side, with a terminator down the far cheek

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of her own. The topknot's band is also her irises and a star; white is the eye white, the catchlight, the band's glint and the stars.
- **Hair:** near-black, pulled back from the brow in strands swept to a topknot with a pale blue band, and a long tail hanging in strands behind the near shoulder. Jaro's hair is long, loose and blond.
- **Face:** an old elf woman's: warm skin with lines across the brow, crow's feet, the smile's fold and soft bags; kind pale-blue eyes, the near one larger; thin brows; a long nose on the far contour; a gentle smile. Jaro is a young man with a hard, narrow face.
- **Ears:** the near ear long and lit, the far ear a tip behind the head.
- **Expressions:** the talking mouth (teeth, the tongue) and the closed eyes (lids down, the lash a downward arc) are new drawings.
- **Below the jaw:** a purple robe with a crossed collar, a lit edge, and an orange flower at the far side, after the source portrait.
- **Backdrop:** night with a few stars, after the source's starfield.

**Measured** (`python3 -I measure.py out/miss-tibbets-a-portrait.png --base jaro:m`):
- **Ink only (L < 30):** 0.00, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.20, against 0.13-0.29.

## Provenance: Meris, pass 1 (D-103, by hand; Chapter 1)

**Base:** Shining Force II, Sheela, `art-reference/sf2/full/sheela.png`, not mirrored (her face already turns toward the text box).

**Kept from the base (construction only):**
- a three-quarter head turned toward the text box, the crown cut by the top edge
- hair out to the near edge, the near ear at the side, the chin low (row 57)

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of her own, after the map sprite: brown hair, teal shawl, rust dress, cream swaddling. The hair's light is the skin's deep shadow and the dress; the hair's mid is the skin's line; the shawl's light is the backdrop's lower band.
- **Hair:** long, wavy and brown, parted near the middle with the scalp showing, the forehead open with two loose strands across it. The crown's locks are typed by hand; the long locks are hand-typed lock profiles shifted by a wave as they fall, so the strand lines ripple, ending in tips over the shawl. Sheela has heavy straight bangs and short hair.
- **Face:** a tired young mother's: worried brows raised and pinched at the inner ends, dark brown eyes with a tired line under them, wind-burn dithered on the cheeks, a down-turned mouth. Sheela is a confident fighter with narrowed eyes.
- **Expressions:** the talking mouth (teeth, a dark interior, the lower lip) and the closed eyes (lids, a crease, the lash a downward arc) are new drawings.
- **Below the jaw:** the teal shawl over both shoulders, the rust dress's neckline, and Ellie's swaddling at the lower right corner, from the character art and the map sprite.
- **Backdrop:** a pale storm sky over the shawl's teal, after the character art's hills.

**Measured** (`python3 -I measure.py out/meris-portrait.png --base sheela`):
- **Ink only (L < 30):** 0.02-0.03, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.14-0.15, against 0.13-0.29.
- **Density:** mean cluster 3.7 px, 467 one-pixel clusters (SF2: 2.3-5.3 px, 296-667).

## Provenance: Lady Rowena, pass 1 (D-103, by hand; Chapter 1)

**Base:** Shining Force II, Eric, `art-reference/sf2/full/eric.png`, not mirrored.

**Kept from the base (construction only):**
- a near-frontal head filling the frame, the crown cut by the top edge
- pointed ears out at both sides at eye level
- the chin at row 54 over an armoured collar

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of her own, after the map sprite: deep brown skin, black locs, silver plate, the purple imperial tabard, gold. The locs' lit tone is the plate's darkest and their sheen the plate's mid; the skin's mid is the gold's shade; the skin's line is the window's leading.
- **Hair:** long black locs tied up high with a gold binding across the crown, falling down both sides past the jaw, one loc in front of the far temple, gold cuffs on a few. Each loc is a hand-placed four-pixel rope that twists in four-row beads. Eric has short brown hair with a swept fringe.
- **Face:** a woman's, deep brown, with a stern level gaze: straight brows lowered at the inner ends, dark brown almond eyes under a heavy lash, a broad nose, full closed lips, a gold earring on each ear. Eric is a fair young man with round blue eyes.
- **Ears:** long and pointed, the near one lit, the far one in shadow; redrawn as leaves with the inner ear marked.
- **Expressions:** the talking mouth (teeth, a dark interior, the tongue) and the closed eyes (lids, a crease, the lash a downward arc) are new drawings.
- **Below the jaw:** silver pauldrons in lames at both corners, a plate gorget, and the purple tabard with a gold neckline and the Lawbearer's scales. Eric wears a dark collar with gold trim.
- **Backdrop:** a leaded stained-glass window in diamond panes, after the character art. Eric's is a flat green.

**Measured** (`python3 -I measure.py out/rowena-portrait.png --base eric`):
- **Ink only (L < 30):** 0.10, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.21, against 0.13-0.29. The dark locs fall under the cut where Eric's hair and collar do.
- **Density:** mean cluster 3.9 px, 420 one-pixel clusters. **Contrast:** the luminance spread is 51, under SF2's 65-81, as the palette is dark by design (deep skin, black locs).

## Provenance: Sombra, pass 1 (D-103, by hand; Chapter 1)

**Base:** Shining Force II, Slade, `art-reference/sf2/full/slade.png`, not mirrored. SF2 has no cat; Slade is its furred beast head with tall ears and a collar.

**Kept from the base (construction only):**
- a furred beast head filling the frame, a tall ear at the upper left cut by the top edge and a second ear at the upper right
- the eyes high in the head (rows 17-27), the muzzle below them, turned a little toward the text box
- the chin at row 48 over a collar that fills the lower rows

**Repainted or redrawn (all of it):**
- **Palette:** 14 colours of her own, after the map sprite: a black cat's fur with a cool sheen, gold eyes and trim, the umber robe. The gold is her eyes and the robe's trim; the robe's lit tone is the lamplight in the backdrop.
- **Head:** a black cat's (a tabaxi), rounder and nearer frontal than Slade's long rat profile: upright ears with grey inner ears and light tufts, a round crown with a sheen band, fur strokes placed by hand along the fur's growth (up and out on the brow, out and down on the cheeks), tufted cheeks, a short muzzle with whisker pads, a small nose and a split upper lip, three whiskers a side in the lightest grey.
- **Eyes:** big and gold with black slit pupils, the iris shaded under the lid, the catchlight on the upper left, light fur tufts for brows. Slade has one large orange eye in profile.
- **Expressions:** the talking mouth (fangs, the pink inside) and the closed eyes (furred lids, the lid line a downward arc) are new drawings.
- **Below the jaw:** her hood bunched at the neck in a roll with gold trim, and the umber robe with gold-trimmed fronts meeting in a V, a gold clasp, and hand-drawn folds. Slade wears a green collar.
- **Backdrop:** the library's book spines between shelf boards with gilt bands, after the character art. Slade's is a red-to-yellow gradient.

**Measured** (`python3 -I measure.py out/sombra-portrait.png --base slade`):
- **Ink only (L < 30):** 0.06, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.12, against 0.13-0.29.
- **Density:** mean cluster 4.7 px, 450 one-pixel clusters. **Contrast:** the luminance spread is 46, under SF2's 65-81: a black cat in a dark robe.

## Provenance: Vessan, pass 1 (D-103, by hand; Chapter 1)

**Base:** Shining Force II, Kazin, `art-reference/sf2/full/kazin.png`, not mirrored (frontal).

**Kept from the base (construction only):**
- a frontal head with long hair parted in the middle, falling straight down both sides of the face to the frame's foot
- a narrow face between the two curtains of hair, the eye line at rows 24-30

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of his own, after the map sprite: dead pale-blue skin, blue-black hair, eyes of light, a charcoal robe, tarnished gold. The hair's dark is the robe's deepest fold; the glow is the eyes' rim and the light in his mouth.
- **Hair:** blue-black, the crown typed by hand from a parting that runs to the top edge, the long curtains as hand-typed lock profiles that sway a pixel as they fall, lit on the near side. Kazin's hair is blond with a fringe across the brow.
- **Face:** gaunt and ancient: hollow temples, lit cheekbones over sunken cheeks, lines from the nose to the mouth, a crack on the far cheek, thin arched brows, a long thin nose, a thin mouth with its corners lifted a pixel. His eyes are light: white almonds with a pale-blue rim and no pupils, in deep sockets. Kazin has green eyes and a young face.
- **Ears:** long and pointed, poking out through the hair at both sides.
- **Expressions:** the talking mouth shows teeth and the same light inside as in his eyes; the closed eyes have lids in skin and the light leaking through the lash line. Both are new drawings.
- **Below the jaw:** a tarnished gold collar with a ragged edge over a tattered charcoal robe with rot stains.
- **Backdrop:** the shrine's murk, with two arcs of his broken halo in the top corners, the gap where it cracked between them.

**Measured** (`python3 -I measure.py out/vessan-portrait.png --base kazin`):
- **Ink only (L < 30):** 0.00, against 0.00-0.23 (p10-p90 0.02-0.15) for two different SF2 faces: his outline is the hair's own dark, not ink.
- **Dark lines (L < 70):** 0.14, against 0.13-0.29.
- **Density:** mean cluster 4.4 px, 319 one-pixel clusters. **Contrast:** the luminance spread is 51, under SF2's 65-81.

## Provenance: Old Hrothgar, pass 1 (D-103, by hand; Chapter 1; a night draft, never shown, unused)

*Now `hrothgar_pass1.py` (`out/hrothgar-pass1-portrait.png`). The shipped Hrothgar is the hand pass below.*

**Base:** Shining Force II, Gyan, `art-reference/sf2/full/gyan.png`, **mirrored** so he turns toward the text box. No character art exists; the design follows the map sprite and the canon (a retired dwarf general, gruff and fair).

**Kept from the base (construction only):**
- a dwarf's broad head filling the frame, the crown cut by the top edge
- small eyes under a heavy brow, a big nose in the middle
- a wide beard filling the lower half to the frame's foot, the shoulders at the corners

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of his own, after the map sprite: ruddy skin, a white beard, the faded red coat, leather, brass. The skin's line is the leather and the tavern's firelit wood behind him; the coat's shadow is the backdrop's lower band.
- **Head:** bald, the crown lit with a sheen on the upper left, age spots, an old scar in a pale line and three wrinkles across the forehead; a grey fringe at the temples, drawn as strands. Gyan wears a horned gold helmet.
- **Face:** bushy white brows overhanging small, narrowed grey-blue eyes, the inner ends pulled low; a big ruddy bulbous nose; ruddy cheeks dithered in. Gyan's eyes are wide under a brown brow.
- **Ears:** round dwarf ears half under the fringe, the far one in shadow.
- **Beard and moustache:** white, in hand-typed locks (lit on the near side, greyer toward the foot) with a slow crimp, a bushy moustache sweeping out over it, and a brass ring round a braid at the foot. Gyan's beard is red-brown and tangled.
- **Expressions:** the talking mouth (teeth under the moustache) and the closed eyes (lids under the brows, the lash a downward line) are new drawings.
- **Below:** the faded red coat at both shoulders with brass buttons and the leather apron's straps.
- **Backdrop:** firelit wood over the coat's dark red. Gyan's is a sky.

**Measured** (`python3 -I measure.py out/hrothgar-portrait.png --base gyan:m`):
- **Ink only (L < 30):** 0.06-0.07, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.08-0.09, against 0.13-0.29 (min 0.10): further from Gyan than any two SF2 faces are from each other, since his beard is white where Gyan's is dark.
- **Density:** mean cluster 4.2 px, 308 one-pixel clusters.

## Provenance: Old Hrothgar, the hand pass (stand-in, PM-approved per the user, 2026-11-29; Chapter 1)

**Why:** the user asked for Hrothgar and Quetzi "decent", approved as stand-ins so that Chapter 1's art is done: the one exception to D-198.

**Base:** Shining Force II, Gyan, `art-reference/sf2/full/gyan.png`, **mirrored** so he turns toward the text box (section 9). The user has no art of him, in the Art Assets or the original game's `public/assets/`.

**Kept from the base (construction only):**
- a dwarf's broad head filling the frame, the crown cut by the top edge, in a strong three-quarter turn
- the near eye large left of the centre (x 14-22), the far eye small by the far contour (x 32-37), both under a heavy brow
- the big nose between them, its bulb at rows 28-33; the far ear at the right edge, the near ear at the left edge behind the sideburn
- the beard filling the lower half from the moustache (row 34) to the frame's foot

**Repainted or redrawn (all of it),** after his approved map sprite (`content/ishetar/art/sprites/hrothgar-map.json`):
- **Palette:** 15 colours of his own: ruddy skin, white hair in five greys, grey-blue irises, the faded red coat, leather, brass. The skin's line is the leather, the brass's dark and the firelit wood behind him; the flush is the coat's lit folds; the coat's shadow is the backdrop's lower band.
- **Head:** bald, the dome lit from the top-left with an arc of sheen, age spots and three arched lines across the brow, each with its lit ridge. Gyan wears a horned gold helmet.
- **Hair:** grey tufts at both temples over the ears, two tuft ends standing out past the skull; bushy white brows, the inner ends low (gruff). Every lock of the hair is placed with `pgrid.leaf` on a back mass, back to front: the far cheek's locks, the near sideburn, five front locks of the beard, two sweeps of the moustache each side.
- **Face:** small grey-blue eyes with the irises turned toward the text box; a big ruddy nose with its sheen; ruddy cheeks, the fold from the nose's wing. Gyan's eyes are wide and blue under a red-brown brow.
- **Beard:** white, forked into two plaited braids with brass rings (the map sprite's), the leather apron and its buckle between them, the coat at both shoulders with its lit near shoulder. Gyan's beard is red-brown and tangled.
- **Expressions:** talking shows the teeth under the moustache; the closed eyes bring the lids down, the lash a line curving down. Both are new drawings.
- **Backdrop:** firelit wood over the coat's dark red. Gyan's is a sky.

**Measured** (`python3 -I measure.py out/hrothgar-portrait.png --base gyan:m`):
- **Base overlap (dark lines):** 0.07-0.08, ink only 0.03-0.04, against 0.10-0.44 (median 0.18) for two different SF2 faces: his beard is white where Gyan's is dark.
- **Density:** mean cluster 4.7 px, 344 one-pixel clusters (SF2: 2.3-5.3 px, 296-667). Talking changes 25 px, eyes closed 60.

## Provenance: Quetzi (stand-in, PM-approved per the user, 2026-11-29; Chapter 1)

**Why:** as Hrothgar's, above.

**Bases (the user's choice: "quetzi i would use a mix of pyrohydra and wyvern as a base"):** two Shining Force II enemy sprites, `art-reference/sf2/enemies/wyvern.png` and `pyrohydra.png`, read-only; no SEGA pixels are stored here. SF2 has no portrait of a small dragon, so its portraits give only the frame, the crop and the expression rules (section 1). Construction only:
- **The Wyvern, for the head and face:** a frontal dragon's head, the skull broad under two horns sweeping up and out at its top corners, heavy brow ridges with the eyes under them on the front plane either side of the snout's bridge, the cheeks widest at the eye line, then a short foreshortened muzzle with the nostrils at its end and the mouth across it. Frontal, as Vicas E (approved), not turned as Vicas D (rejected for not fitting the frame).
- **The Pyrohydra, for the serpent:** the long neck under the jaw with its belly in segmented plates (each a lit top row, a shade and a seam), the scales' checkers where the tones meet, the barbels at the mouth's corners and the slit-pupilled eyes.

**Repainted or redrawn (all of it),** after the user's art of her (`Archive/Ishetar Web Game/Art Assets/Monster Sprites/Quetzi {North,South,East,West}.png`) and her approved map sprite (`tools/art-map/ch1_quetzi.py`, pass A):
- **Palette:** 15 colours of her own: five teals, three creams, gold, orange, red-orange, white for the catchlights and the sea's two blues behind her. The gold is the horns, the spines, the irises and the upper feathers; the orange is the horns' and the irises' shade and the middle feathers; the cream is the throat, the plates, the feathers' lit rims, the barbels and the fangs.
- **Head:** teal scales lit from the top-left, small hand-placed plates on the crown, the cheeks and the far side (lit on top, rimmed below, in each plane's tones), her lighter spots, the brow ridges arched (gentle), the snout's lit bridge and the muzzle. The Wyvern is blue-black with red eyes; the Pyrohydra is orange-brown.
- **Horns and spines:** two gold horns rising against the sky to the top edge, three short gold spines down each side of the head, each placed with `pgrid.leaf`.
- **Eyes:** big gold almonds, open, a lash flicking up at the outer corner, a slit pupil, the catchlight on the iris's upper left ("a little dragon. She's so pretty!").
- **Below:** the cream throat and belly in the Pyrohydra's plates, the pale barbels from the mouth's corners, and her golden wings spread behind her, each feather placed with `pgrid.leaf` back to front: yellow at the top through orange to red-orange tips.
- **Expressions:** talking parts the jaw on two small fangs and the tongue; the closed eyes bring the scaled lid down, the lash a line curving down. Both are new drawings.
- **Backdrop:** the sea's slate blue under a lighter sky band (her shrine stands by the sea).

**Measured** (`python3 -I measure.py out/quetzi-portrait.png`; there is no SF2 portrait to measure the overlap against):
- **Density:** mean cluster 5.9 px, 252 one-pixel clusters, above SF2's 5.3 px: the long wing feathers and the belly plates are big shapes (Miss Tibbets D, approved, is 7.6 px). Talking changes 40 px, eyes closed 89.
- **Contrast:** the luminance spread is 57, inside SF2's range, under its p10.

## Provenance: Keeper Vespa, pass 1 (D-103, by hand; Chapter 1)

**Base:** Shining Force II, Karna, `art-reference/sf2/full/karna.png`, not mirrored (frontal). No character art exists; the design follows the map sprite (a woman, silver hair in a bun, a gold sun circlet, the sea-blue mantle over a white robe, a gold stole).

**Kept from the base (construction only):**
- a frontal woman's head, a band across the crown with hair framing the face down to the ears
- big eyes low in the frame (rows 28-34) and a chin low (row 52)

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of her own, after the map sprite. The mantle's blues are her irises and the stone behind her; the hair's darkest is the mortar; white is the hair's sheen, the robe and the eye whites.
- **Hair:** silver, swept up off the face into a bun with a gold pin. Each strand's line fans up toward the bun, with a ripple and sheen dither, the far side in shade. Karna's hair is long, loose and purple under a jester's headdress.
- **Face:** an older woman's, kind: a gold circlet with Pelor's sun at the brow, soft arched brows, blue eyes under a full lid, crow's feet, the smile's folds, a warm dither on the cheeks, a soft smile. Karna is a girl with round red eyes and blush spots.
- **Ears:** human, half under the hair.
- **Expressions:** the talking mouth (teeth, a dark interior, the tongue) and the closed eyes (lids, a crease, the lash a downward arc) are new drawings.
- **Below the jaw:** the sea-blue capelet mantle with a lit fold, a white robe with a V neck, the gold stole down both sides of it and a sun disc where they meet. Karna wears a green collar.
- **Backdrop:** the lighthouse temple's dark stone courses in grey mortar. Karna's is a lilac field.

**Measured** (`python3 -I measure.py out/vespa-portrait.png --base karna`):
- **Ink only (L < 30):** 0.03-0.04, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.25-0.26, against 0.13-0.29: high in the range, as the frontal head and chin row are shared and the dark wall falls under the cut where Karna's hair outline does.
- **Density:** mean cluster 5.1 px, 343 one-pixel clusters (SF2: 2.3-5.3 px, 296-667).

## Provenance: Gertrude, pass 1 (D-103, by hand; Chapter 1)

**Base:** Shining Force II, Randolf, `art-reference/sf2/full/randolf.png`, **mirrored** so she turns toward the text box. No character art exists; the design follows the map sprite (auburn hair under a mustard kerchief, ruddy cheeks, a green dress, a cream chemise) and her one line of welcome.

**Kept from the base (construction only):**
- a broad, full face filling the frame, the chin low (row 54)
- a head-wrap over the crown, down to the brow and over the ears, knotted at the back

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of her own, after the map sprite. The skin's line and shadow are the tavern's planks and the hair's dark their seams; the dress's green is her irises; the cream is the eye whites and the kerchief's print.
- **Kerchief:** mustard with a cream polka-dot print, folds drawn by hand radiating from the knot at the back of her head, a rolled hem, its two tails hanging behind the ear. Randolf wears a red bandana over a purple hood.
- **Hair:** an auburn fringe of curls under the hem, dipping onto the brow, auburn at the temples, the bun peeking over the top.
- **Face:** round and hearty, the jowls and a soft double chin, ruddy cheeks dithered in, freckles, merry green eyes with the lower lid pushed up, auburn brows, a round button nose, a wide warm smile with dimples. Randolf scowls, with a hooked nose and a heavy frown.
- **Expressions:** the talking frame opens the smile to a laugh (teeth, tongue); the closed eyes are happy arcs, curving up like the smile. Both are new drawings.
- **Below the jaw:** the green dress's shoulders, a cream chemise at the square neckline, and the bodice's lacing. Randolf wears a white scarf.
- **Backdrop:** the tavern's plank wall with dark seams and nail heads.

**Measured** (`python3 -I measure.py out/gertrude-portrait.png --base randolf:m`):
- **Ink only (L < 30):** 0.06-0.07, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.12, against 0.13-0.29.
- **Density:** mean cluster 5.3 px, 370 one-pixel clusters.

## Provenance: Mickell, pass 1 (D-103, by hand; Chapter 1)

**Base:** Shining Force II, Chester, `art-reference/sf2/full/chester.png`, not mirrored (he already turns toward the text box). No character art exists; the design follows the map sprite (a boy: shaggy dark-blond hair, freckles, an oatmeal tunic under a green vest, a leafy sprig) and the canon (he can feel the trees).

**Kept from the base (construction only):**
- a youth's round face turned toward the text box, big eyes (rows 26-33)
- hair falling over the brow and out to both edges, the near ear at the side

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of his own, after the map sprite. The vest's greens are his irises, the sprig's leaves and the maple behind him; the hair's shadow is the sprig's twig.
- **Hair:** shaggy and dark blond, its strands radiating from a whorl on the near side of the crown with a ripple, the far side in shade, the fringe falling in ragged tips over the brow. Chester's hair is green and swept back under a headband.
- **Face:** a younger boy's: light brows raised at the inner ends, big green eyes, freckles across the nose and cheeks, a small nose, a small gentle smile. Chester has long elf ears and a grin.
- **Ear:** a small human ear, half under the hair. Chester's is long and pointed.
- **Expressions:** the talking mouth (teeth, a dark interior) and the closed eyes (lids, a crease, the lash a downward arc) are new drawings.
- **Below the jaw:** the green vest at both shoulders over the oatmeal tunic's V neck, and the leafy sprig held up in his right hand at the lower left. Chester wears armour.
- **Backdrop:** the maple's leaves, sunlit above, dark green below. Chester's is blue sky.

**Measured** (`python3 -I measure.py out/mickell-portrait.png --base chester`):
- **Ink only (L < 30):** 0.03-0.05, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.11, against 0.13-0.29.
- **Density:** mean cluster 4.6 px, 423 one-pixel clusters.

## Provenance: Elder Sprigg, pass 1 (D-103, by hand; Chapter 2)

**Base:** Shining Force II, Higins, `art-reference/sf2/full/higins.png`, not mirrored (his face already turns toward the text box). No character art exists; the design follows the map sprite (sage skin, a fan of fronds with lichen-white tips, a white lichen beard, bark armour, a red toadstool staff) and the canon (a vegepygmy elder, a host by the fire, "murder in his eyes" when his fields are raided).

**Kept from the base (construction only):**
- a long face filling the frame, turned toward the text box, the eye line high (rows 21-27) under a heavy brow
- spiky growth standing up from the crown and cut by the top edge, with something out at both sides at eye level (Higins's big ears; here the side fronds)
- a moustache over a long lower face

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of his own, after the map sprite. The sage is the skin and the beard's strand lines; the moss is the skin's line and the fronds' veins; the straw is his irises, the toadstool's gills, the bark's glint and the backdrop's lower band; the lichen white is the frond tips, the cap's spots and the catchlights. The ink is a green-black.
- **Fronds:** fern fronds placed by hand as leaves (`pgrid.leaf`: a root, a tip and a width each, back to front): two dark ones behind the head, four fanning up from the scalp, two at each side where Higins's ears were. Each has a moss midrib, notched edges (pinnae), a lit rim on the upper-left side and lichen-white tips. Higins has green swept hair and long human ears.
- **Face:** a vegepygmy's: sage skin laid from a contour table (lit on the near side, the terminator by the nose, the far side dithered into shade), furrows across the brow, fungal speckles, a heavy moss brow ridge with lichen tufts at the outer ends, narrowed amber eyes under a lash that slopes to the inner corner, a broad fungal nose. Higins has orange skin, blue eyes and a big hooked nose.
- **Beard and moustache:** a lichen beard of nine hand-placed tapering locks over dark gaps, lit on the near side, the tips hanging over the breastplate; a drooping lichen moustache over it. Higins has a curled green moustache and no beard.
- **Expressions:** the talking mouth (teeth, a dark interior) and the closed eyes (lids in skin, the lash a downward arc) are new drawings.
- **Below:** bark pauldrons and a bark breastplate with ridged grain; the red toadstool head of his staff in the top-left corner. Higins wears a white collar and armour.
- **Backdrop:** village firelight, orange over straw. Higins's is a sky.

**Measured** (`python3 -I measure.py out/sprigg-portrait.png --base higins`):
- **Ink only (L < 30):** 0.07-0.08, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.10-0.12, against 0.13-0.29 (min 0.10).
- **Density:** mean cluster 4.6 px, 316 one-pixel clusters. **Contrast:** the luminance spread is 61.5, under SF2's p10 (64.8) and inside its range.

## Provenance: Kareth Varn, pass 1 (D-103, by hand; Chapter 2)

**Base:** Shining Force II, Chaz, `art-reference/sf2/full/chaz.png`, not mirrored (his face already turns toward the text box). No character art exists; the design follows the map sprite (long grey hair gone straw-pale, weathered skin, battered steel pauldrons, the faded crimson gambeson where his breastplate was, a small gold sigil for the oath; no helm) and his lines in the Vale (an old paladin, tired, still bound).

**Kept from the base (construction only):**
- a long, narrow face turned toward the text box, between two curtains of long hair parted in the middle and falling to the frame's foot
- the eye line (rows 22-28), a long nose, a moustache over the chin, the chin at row 46 over a neck

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of his own, after the map sprite. The hair's sheen is the eye whites, the steel's glint and the scar; the steel's mid is his irises; the skin's shadow is the Red Vale's dusk behind him; the gambeson's shade is the backdrop's lower band and his mouth.
- **Hair:** lank straw-grey, every pixel's strand set by where it leaves the parting (radiating over the skull, then falling straight with a sway), its tone from a hand-typed strand profile; the locks darken toward the face, at the back of the head and behind the neck, the far side greyer, a sheen dithered across the crown, a few strands across the brow, the ends thinning at the frame's edges. Chaz's hair is dark green-brown and curly under a gold headband.
- **Face:** an old soldier's, gaunt: deep sockets, heavy level brows, weary steel-blue eyes under a heavy lid with bags beneath, a lit cheekbone over a hollow cheek, lines from the nose to the mouth, an old scar in a pale line on the far cheek, a long straight nose, a grizzled jaw (dithered grey stubble) and a drooping grey moustache. Chaz is younger, with round blue eyes and a dark moustache.
- **Expressions:** the talking mouth (teeth, a dark interior) and the closed eyes (lids in skin, the lash a downward arc, the bags kept) are new drawings.
- **Below:** a sinewy neck in the jaw's shadow, the crimson gambeson quilted in diamonds with the oath's gold sigil, and battered steel pauldrons in lames at the corners. Chaz wears a gold-trimmed collar.
- **Backdrop:** the Red Vale's dusk over dark crimson. Chaz's is a green field.

**Measured** (`python3 -I measure.py out/kareth-portrait.png --base chaz`):
- **Ink only (L < 30):** 0.04-0.05, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.11-0.12, against 0.13-0.29 (min 0.10).
- **Density:** mean cluster 3.8 px, 484 one-pixel clusters. **Contrast:** the luminance spread is 62.8, under SF2's p10 (64.8) and inside its range.

## Provenance: Pinto Gambino, pass 1 (D-103, by hand; Chapter 2)

**Base:** Shining Force II, Janet, `art-reference/sf2/full/janet.png`, not mirrored. No character art exists; the design follows the map sprite (a mustard felt hat with a dark band, dark curls, a brown tweed coat over a red waistcoat, a cream collar, the humming iron box held at his chest) and the canon (a hapless halfling merchant sworn to silence about the box: "his lips press shut, as though sewn").

**Kept from the base (construction only):**
- a wide hat brim across the top of the frame, over the brow
- hair out at both sides beneath the brim, the face set low, the chin at row 51

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of his own, after the map sprite. The curls' dark is the hat's band and the coat's shade; the coat is the curls' mid and his irises; the skin's line is the curls' sheen; cream is the hat's sheen, the collar, the eye whites and the box's glints; the sky is the sweat drop.
- **Hat:** a floppy mustard felt hat: a crown pinched down its middle with a sheen streak, a dark band, and a wide brim drooping at the sides, lit on top from the left, its underside in shade, its shadow across his brow. Janet's is a pink witch's hat with a turned-up brim.
- **Curls:** dark brown, a mass of small curls placed by hand on a loose staggered pattern, each lit on its upper left; a few dip onto the brow under the brim. Janet's hair is long, straight and teal.
- **Face:** a halfling's, round and soft: small pointed ears out of the curls, worried brows raised at the inner ends, wide eyes white all round a brown iris, a round button nose, puffed cheeks, the lips pressed into a flat line, and a nervous sweat drop at the far temple. Janet has big green almond eyes and a smile.
- **Expressions:** he can't open his mouth, so the talking frame is the pressed lips working ("Mm! Mm-mm."), the line wobbling and bunching to one side; the closed eyes (lids in skin, the lash a downward arc) are for his relief. Both are new drawings.
- **Below:** the cream collar points, the tweed coat at both shoulders, the red waistcoat with gold buttons, and the grey iron box hugged at his chest with his fingers round its corners, rivets and a seam that hums green. Janet wears a pink collar.
- **Backdrop:** the road out of Ishetar: sky over dust. Janet's is a teal gradient.

**Measured** (`python3 -I measure.py out/pinto-portrait.png --base janet`):
- **Ink only (L < 30):** 0.08-0.09, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.13-0.14, against 0.13-0.29.
- **Density:** mean cluster 4.3 px, 467 one-pixel clusters. **Contrast:** the luminance spread is 67.6.

## Provenance: Jora, pass 1 (D-103, by hand; Chapter 3)

**Base:** Shining Force II, Rick, `art-reference/sf2/full/rick.png`, not mirrored (his face already turns toward the text box). No character art exists; the design follows the map sprite (warm brown skin, near-black hair, a teal headscarf knotted at the nape, a leather jerkin over a cream shirt, the machete) and the canon (a Caldrow captive who shadows Azrael and runs the quartermaster's counter: "Sign for it, or I will know").

**Kept from the base (construction only):**
- a young, lean face turned toward the text box, the crown filling the top of the frame
- the near ear at the side at eye level, hair falling on the far side past the jaw, the chin at row 51

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of her own, after the map sprite. The leather is the skin's line; the leather's shade is her irises and the backdrop's lower band; cream is the shirt, the eye whites, the machete's edge and the earring; the steel is the hair's sheen.
- **Headscarf:** teal, over a rounded crown, its folds radiating from the knot at the nape (a hand-typed fold profile read by the angle round the knot), broken by sheen dabs and creases, the far side a step darker, a rolled hem across the brow; the knot bunched behind the ear and two tails hanging down to the shoulder. Rick's hair is long, light brown and swept.
- **Hair:** near-black, at the near temple under the scarf and in a lock falling on the far side past the jaw, in strands with a steel sheen.
- **Face:** a young woman's, warm brown: level dark brows with the far one cocked a pixel higher, sharp brown eyes under a heavy lash, a straight nose, a knowing half-smile lifted at the far corner, the jaw modelled by hand. Rick is a boy with round blue eyes, freckles and an elf ear.
- **Ear:** a small human ear with a cream hoop. Rick's is long and pointed.
- **Expressions:** the talking mouth (teeth, a dark interior) and the closed eyes (lids in skin, the lash a downward arc) are new drawings.
- **Below:** a slender neck, the cream shirt open at the throat, the leather jerkin at both shoulders, and the machete's blade resting up against the far shoulder, a cream edge on grey steel. Rick wears red armour.
- **Backdrop:** the smithy's forge glow with drifting sparks, over the dark of the shop. Rick's is a flat green.

**Measured** (`python3 -I measure.py out/jora-portrait.png --base rick`):
- **Ink only (L < 30):** 0.06-0.07, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.14-0.15, against 0.13-0.29.
- **Density:** mean cluster 5.1 px, 378 one-pixel clusters. **Contrast:** the luminance spread is 61.8, under SF2's p10 (64.8) and inside its range.

## Provenance: Morgana, pass 1 (D-103, by hand; Chapter 4)

**Base:** Shining Force II, May, `art-reference/sf2/full/may.png`, not mirrored. No character art and no map sprite exist; the design follows the stand-in palette (`morgana-npc`: plum-black hair, a rose smock, gold trim) and the canon: the coven's youngest hag in her glamour as the Lily's portraitist, vain and clever ("A sitter! The tall one, yes. Chin up. Perfect."; "I have diplomatic immunity!").

**Kept from the base (construction only):**
- a young woman's face set low in the frame under a great mass of curls that fills the top and both sides
- the eyes low (rows 28-35), the chin at row 51 over a short neck

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of her own, after the stand-in. The hair's mid is the skin's line; the hair's sheen is her eyeshadow; the rose is the beret, the smock, the lips and the paint on her brush and cheek; the gold is her eyes, the trim and the brush's handle. The skin's shadow is a cool mauve: the glamour's one wrong note.
- **Hair:** plum-black ringlets, centres on a loose staggered lattice with a fixed jitter, the hair the union of their discs so its edge is bumpy; each ringlet has a lilac sheen crescent on its upper left and a dark crescent on its lower right, the far side a step darker; a fringe of ringlets dips onto the brow. May's hair is a blonde mane in big waves.
- **Face:** lovely, smug and a little wrong: thin arched brows with the far one raised, half-lidded gold eyes with slit pupils under long lashes and lilac eyeshadow, a small nose, a sly smile lifted at the far corner in rose lips, a beauty mark, a dab of rose paint on the near cheek. May has round green eyes, blush spots and an open grin.
- **Expressions:** the talking mouth shows teeth a little too pointed; the closed eyes keep the eyeshadow over lids in skin, the lash a downward arc. Both are new drawings.
- **Painter's things:** a rose beret tilted over the far side of the crown, and a brush tucked behind her ear (a gold handle, a pale ferrule, a wet rose tip).
- **Below:** a rose smock with a scooped gold-trimmed neckline, spattered with paint. May wears a brown collar.
- **Backdrop:** the Lily's parlor wallpaper, dark green with a small diamond pattern. May's is a flat coral.

**Measured** (`python3 -I measure.py out/morgana-portrait.png --base may`):
- **Ink only (L < 30):** 0.01, against 0.00-0.23 (p10-p90 0.02-0.15) for two different SF2 faces: her outline is mostly the hair's own dark.
- **Dark lines (L < 70):** 0.17-0.18, against 0.13-0.29.
- **Density:** mean cluster 4.2 px, 462 one-pixel clusters. **Contrast:** the luminance spread is 61.9, under SF2's p10 (64.8) and inside its range.

## Provenance: Azirsa, pass 1 (D-103, by hand; Chapters 3-4)

**Base:** Shining Force II, Taya, `art-reference/sf2/full/taya.png`, not mirrored. No character art and no map sprite exist; the design follows the stand-in palette (`azirsa`: sun-gold robe and hair, warm skin, cream trim) and the canon: the coven's host in her glamour, leading the sun salutation on the Lily's lawn ("Join us! Face the sun."), glowing brighter as her guests pale. The dialogue speaker is the host, so the portrait is the glamour; the hag shows only in the hints.

**Kept from the base (construction only):**
- a wide hat whose brim sweeps across the top of the frame
- long hair falling down both sides to the frame's foot, the face set low under the brim, the chin at row 55

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of her own, after the stand-in. The hair's gold is the robe, the hat's band and the sun brooch; the hair's dark is the skin's line and the robe's folds; the cream is the hat, the eye whites and the sun's rays; the lawn's green is her irises; the rose is her lips and the hat's flower.
- **Hat:** a wide cream sun hat on a tilted elliptical brim, its top surface lit with straw-weave dabs, its far side and lower edge in shade, a low crown with a gold band, a rose and a sun brooch at the near side, and the brim's shadow across her brow. Taya's is a huge yellow witch's hat.
- **Hair:** long and gold, in waved strands from a hand-typed profile with a sway, darkening toward the face, under the brim and on the far side, with glow dabs on the near side. Taya's hair is pale blonde and straight.
- **Face:** radiant and warm, a shade wrong: soft lifted brows, bright wide eyes with green irises (the hag shows there first), a soft dither of colour on the cheeks, a small nose and a host's smile a little too wide. Taya has big brown eyes and a small smile.
- **Expressions:** the talking mouth opens the smile over a row of teeth; the closed eyes are serene happy arcs ("Breathe in, breathe out"). Both are new drawings.
- **Below:** the sun-gold robe at the shoulders with a cream collar round a scooped neckline and a sun pendant. Taya wears a pink dress with a high collar.
- **Backdrop:** the morning sun behind her in the top-left, its rays in wedges of white and warm glow over the sky. Taya's is a yellow sunburst; this one is drawn as rays from the corner.

**Measured** (`python3 -I measure.py out/azirsa-portrait.png --base taya`):
- **Ink only (L < 30):** 0.04, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.04, against 0.13-0.29 (min 0.10): further from Taya than any two SF2 faces are from each other, as her palette is light and her outline mostly the hair's and hat's own tones.
- **Density:** mean cluster 4.2 px, 449 one-pixel clusters. **Contrast:** the luminance spread is 61.5, under SF2's p10 (64.8) and inside its range.

## Provenance: Sylvari, pass 1 (D-103, by hand; Chapter 4, restored)

**Base:** Shining Force II, Elric, `art-reference/sf2/full/elric.png`, not mirrored. No character art exists. The story frees her (`c4-cellar.json`; `npcs.json`: "a medusa for years and an elf again. Keeps the shrine, and the books"), and every line she speaks comes after, so the portrait is the restored elf. The design follows the stand-in palette (`sylvari`: silver hair, tan skin, a sea-blue robe, silver trim), her cursed map sprite's faded sea-blue robe and silver collar (the moon's half of the sun-and-moon shrine), and her keeping of the books.

**Kept from the base (construction only):**
- a mass across the crown at the top of the frame (Elric's hat; here her braid), long silver hair down the near side to the frame's foot
- the face set below it and turned toward the text box, the chin at row 53, long ears at the sides

**Repainted or redrawn (all of it):**
- **Palette:** 14 colours of her own, after the stand-in. The robe's blue is her irises; the robe's shade is the night behind her; the hair's light is the collar and the moon; the skin's line is the spectacles' frame; white is the hair's sheen, the eye whites and the stars.
- **Hair:** silver, swept back from the brow in strands over the skull, a thick braid coiled round the crown (hand-placed plaits along an arc, `pgrid.leaf`, leaning one way and then the other), a long lock down the near side in front of the shoulder, wisps across the brow, and one stray lock curling up out of the braid on the far side: a hair that still has a mind of its own. Elric wears a big green hat over loose silver hair.
- **Ears:** long elf ears out at both sides, placed as leaves with the inner ear marked.
- **Face:** an older elf woman's, kind and tired: soft silver brows, blue eyes under a soft lid, round bronze reading spectacles with a glint on each lens, a small nose, a grateful smile, a warm dither on the cheeks. Elric is a young man with big red eyes.
- **Expressions:** the talking mouth (teeth, a dark interior) and the closed eyes (lids in skin, the lash a downward arc, behind the spectacles) are new drawings.
- **Below:** the sea-blue robe with a silver collar and a crescent moon clasp. Elric wears a green cloak.
- **Backdrop:** night over the shrine, a few stars. Elric's is a light field.

**Measured** (`python3 -I measure.py out/sylvari-portrait.png --base elric`):
- **Ink only (L < 30):** 0.06, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.22, against 0.13-0.29: the dark night falls under the cut where Elric's dark hat does.
- **Density:** mean cluster 4.9 px, 352 one-pixel clusters. **Contrast:** the luminance spread is 75.4.

## Provenance: Solara, pass 1 (D-103, by hand; Chapter 4, restored)

**Base:** Shining Force II, Kazin, `art-reference/sf2/full/kazin.png`, not mirrored (frontal). No character art exists. The story frees her (`c4-cellar.json`; `npcs.json`: "a lamia for years and an elf again. Kind, and sharper than she lets on"), and every line she speaks comes after, so the portrait is the restored elf. The design follows her cursed map sprite (copper hair parted in the middle, a faded sunset wrap: the sun's half of the sun-and-moon shrine) and the stand-in palette (`solara`).

**Kept from the base (construction only):**
- a frontal head with long hair parted in the middle and falling down both sides of the face to the frame's foot
- long ears out through the hair at the sides, the eye line at rows 28-33

**Repainted or redrawn (all of it):**
- **Palette:** 13 colours of her own, after the cursed sprite. The copper is her irises; the hair's sheen is the dawn's horizon and the sun earring; the skin's line is her freckles; the wrap's shade is the hair's deepest; cream is the eye whites and catchlights.
- **Hair:** copper, every pixel's strand set by where it leaves the parting (radiating over a rounded crown, then falling straight with a sway), its tone from a hand-typed profile; the locks darken toward the face, on the far side and behind the neck; the scalp shows along the parting, and a few strands escape across the brow. Kazin's hair is blond with a fringe across the brow.
- **Ears:** long elf ears placed as leaves, out through the hair at both sides, a small gold sun hanging from the near one.
- **Face:** an elf woman's, warm and keen: copper brows with the far one more sharply arched, almond amber eyes with the lower lid pushed up a little (a smile in the eyes), sun-kissed freckles across the nose and cheeks, a warm smile. Kazin has green eyes and a level, closed mouth.
- **Expressions:** the talking mouth (teeth, a dark interior) and the closed eyes (lids in skin, the lash a downward arc) are new drawings.
- **Below:** the sunset wrap round her shoulders in sweeping folds, crossing at the breast.
- **Backdrop:** dawn ("...Is it morning?"): morning blue over rose over gold, with dithered seams.

**Measured** (`python3 -I measure.py out/solara-portrait.png --base kazin`):
- **Ink only (L < 30):** 0.00-0.05, against 0.00-0.23 (p10-p90 0.02-0.15) for two different SF2 faces.
- **Dark lines (L < 70):** 0.14-0.15, against 0.13-0.29.
- **Density:** mean cluster 3.8 px, 497 one-pixel clusters. **Contrast:** the luminance spread is 64.9.

## Provenance: Th0l, pass 1 (D-103, by hand; Chapters 3-4)

**Base:** Shining Force II, Jaro, `art-reference/sf2/full/jaro.png`, **mirrored** so he turns toward the text box (Miss Tibbets stands on the same base and mirror; the two share only the construction). No character art and no map sprite exist; the design follows the stand-in palette (`th0l`: slate-violet skin, white hair, violet and red trim) and the canon: a drow agent of the Peregrine Society, Azrael's friend, met soaking in the Lily's baths with the steam eating his memory ("Do I know you?").

**Kept from the base (construction only):**
- a three-quarter head turned well to one side, the far contour near profile, the light from the side
- a long pointed ear sweeping out, long hair falling behind the head to the frame's foot

**Repainted or redrawn (all of it):**
- **Palette:** 14 colours of his own, after the stand-in. The hair's shade is the skin's light and the hair's darkest the skin's mid, as SF2 shares hair and skin; white is the hair's sheen, the eye whites, the towel and the steam; the red is his irises and the towel's stripe.
- **Hair:** white and wet, combed back from the brow in strands that run toward the back of the head (an index read by the angle round a point behind it) and fall there with a slow sway, the ends darkening, a few strands stuck to the brow. Jaro's hair is long, loose and blond.
- **Face:** a drow's, slate-violet with a lit cheekbone and a tapered jaw to a pointed chin: white brows with the far one raised (he is trying to place you), red eyes a little unfocused, a long straight nose, a puzzled half smile in violet lips. Jaro has a fair, hard face with narrowed blue eyes.
- **Ears:** long drow ears placed as leaves, the near one sweeping out to the edge, the far one a tip behind the head.
- **Expressions:** the talking mouth (teeth, a dark interior) and the closed eyes (lids in skin, the lash a downward arc) are new drawings.
- **Below:** bare slate shoulders and a bath towel round his neck and over the near shoulder, cream with a red stripe.
- **Backdrop:** the baths: glazed teal tiles in a running bond with soft puffs of steam. Jaro's is a light green.

**Measured** (`python3 -I measure.py out/th0l-portrait.png --base jaro:m`):
- **Ink only (L < 30):** 0.02-0.03, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.06-0.07, against 0.13-0.29 (min 0.10): further from Jaro than any two SF2 faces.
- **Density:** mean cluster 3.3 px, 544 one-pixel clusters. **Contrast:** the luminance spread is 62.2, under SF2's p10 (64.8) and inside its range: dark skin kept apart from the white hair.

## Provenance: Cyrena, pass 1 (D-103, by hand; Chapters 3-4)

**Base:** Shining Force II, Sarah, `art-reference/sf2/full/sarah.png`, **mirrored** so she turns toward the text box (Lyra stands on the same base and mirror; the two share only the construction). No character art and no map sprite exist; the design follows the stand-in palette (`cyrena`: pale aqua skin, sea-green hair, a teal robe, white trim) and the canon: the spring nymph who keeps the Lily's waters and warns the party ("Listen closely. The three who greet you are no sisters.").

**Kept from the base (construction only):**
- a young woman's head filling the frame, the crown cut by the top edge
- long hair falling down both sides to the frame's foot, a fringe across the brow, big eyes (rows 27-33)

**Repainted or redrawn (all of it):**
- **Palette:** 13 colours of her own, after the stand-in. The robe's blue is her irises and the water's depth; the hair's dark is the skin's line; white is the hair's sheen, the eye whites, the lily's petals and the ripples; the lily's heart is the only gold. The ink is a deep teal-black.
- **Hair:** sea-green, locks from a hand-typed profile shifted by a wave as they fall so the strand lines ripple like running water, parted a little left of centre, a wavy fringe dipping onto the brow, darker toward the face, on the far side and toward the ends. A white water lily with a gold heart sits in it at the near side. Sarah's hair is straight and blue.
- **Face:** a nymph's, pale aqua: brows drawn up at the inner ends (she is worried for you), big earnest eyes with deep blue irises lit from below and a long lash, a small nose, a small firm mouth. Sarah has huge round red eyes and a smile.
- **Expressions:** the talking mouth (teeth, a dark interior) and the closed eyes (lids in skin, the lash a downward arc) are new drawings.
- **Below:** a slender neck and a teal robe with a white trim at the neckline.
- **Backdrop:** the spring: blue water with ripple rings of light, deeper below. Sarah's is a red-to-skin gradient.

**Measured** (`python3 -I measure.py out/cyrena-portrait.png --base sarah:m`):
- **Ink only (L < 30):** 0.00-0.01, against 0.00-0.23 (p10-p90 0.02-0.15) for two different SF2 faces: her outline is the hair's own dark.
- **Dark lines (L < 70):** 0.08-0.09, against 0.13-0.29 (min 0.10).
- **Density:** mean cluster 3.7 px, 431 one-pixel clusters. **Contrast:** the luminance spread is 61.4, under SF2's p10 (64.8) and inside its range.

## Provenance: Ambrosia, pass 1 (D-103, by hand; Chapters 3-4)

**Base:** Shining Force II, Karna, `art-reference/sf2/full/karna.png`, not mirrored (frontal; Keeper Vespa stands on the same base, and the two share only the construction). No character art and no map sprite exist; the design follows the stand-in palette (`ambrosia`: leaf greens, bark-brown skin, gold) and the canon: the Sun Tree's spirit, rooted in the grove, who sets three trials ("The first is stillness") and later holds the road to the maple.

**Kept from the base (construction only):**
- a frontal woman's head, a band across the crown with a mass framing the face down to the jaw
- big eyes low in the frame (rows 27-31), the chin at row 50

**Repainted or redrawn (all of it):**
- **Palette:** 13 colours of her own, after the stand-in. The leaves' darkest is the robe's shade; the bark's line is the twigs; the gold is her eyes, the blossoms and the robe's trim; the sunlight through the canopy is the backdrop and the leaves' young light.
- **Mane:** leaves placed by hand back to front (`pgrid.leaf`): nine dark ones fanning behind the head, eight falling past the jaw to the shoulders, six standing up from the crown, each with a vein, a lit rim and a young tip; gold blossoms scattered through it, and a knotted band of twigs across the brow. Karna wears a purple jester's headdress over purple hair.
- **Face:** a tree spirit's, in bark: light-brown skin grained with broken lines running down it, serene arched brows, calm gold eyes under a heavy lid, a small nose, a serene, knowing smile. Karna is a girl with round red eyes and blush spots.
- **Expressions:** the talking mouth (teeth, a dark interior) and the closed eyes (lids in bark, the lash a downward arc: stillness) are new drawings.
- **Below:** a slender neck and a robe of leaves at the shoulders with a gold trim at the neckline.
- **Backdrop:** sunlight through the canopy over the grove's green. Karna's is a lilac field.

**Measured** (`python3 -I measure.py out/ambrosia-portrait.png --base karna`):
- **Ink only (L < 30):** 0.02, against 0.02-0.15 (median 0.10) for two different SF2 faces.
- **Dark lines (L < 70):** 0.13-0.14, against 0.13-0.29.
- **Density:** mean cluster 4.7 px, 376 one-pixel clusters. **Contrast:** the luminance spread is 68.9.

## Provenance: Duchess Lyla, pass 1 (D-103, by hand; Chapters 5-6)

**Base:** Shining Force II, Sheela, `art-reference/sf2/full/sheela.png`, not mirrored (Meris stands on the same base; the two share only the construction). No character art exists; the design follows her map sprite (`npc_duchess.py`: plum-black hair up in a bun, a gold coronet with a pearl, a curl at each temple, a crimson gown with a pearled gold neckline, the cup) and the canon: "a woman with a poisoned cup and a plan" (`npcs.json`), poisoned by a slow cup and later feigning her death.

**Kept from the base (construction only):**
- a three-quarter head turned toward the text box, filling the frame, the hair gathered up off the face into a mass at the crown
- the near ear at the side, the eyes at rows 31-38, the chin low (row 58) over a short neck

**Repainted or redrawn (all of it):**
- **Palette:** 14 colours of her own, after the map sprite. The hair's mid is the skin's line; the hair's sheen is her eyeshadow; the crimson's light is her lips; the green is her irises and the poison; the gold is the coronet, the neckline, the cup and the gilt wall behind her; white is the pearls, the eye whites and the catchlights. The ink is a warm maroon-black.
- **Hair:** plum-black, swept up from the hairline to a bun at the back of the crown (cut by the top edge): every pixel's strand is its angle round the bun's centre, so the strand lines radiate from it; a sheen band of short strands rides across the crown on the near side; the bun's locks wind round its own centre. A ringlet hangs at each temple (`pgrid.leaf`). Sheela's hair is a brown fringe and a high tail.
- **Coronet:** gold, three points, a pearl on the centre one, across the crown above the brow.
- **Face:** composed, knowing: arched plum brows, the far one higher, green almond eyes under plum eyeshadow and a heavy lash, a straight nose, a small closed smile, a dither of colour on the near cheek, the shade under the far cheekbone and along the jaw. A pearl drop hangs at the near ear. Sheela has narrowed brown eyes and a frown.
- **Expressions:** the talking mouth (teeth, a dark interior) and the closed eyes (lids in skin under the eyeshadow, the lash a downward arc) are new drawings.
- **The cup:** a gold goblet raised in her hand at the corner nearest the text box, its bowl lit on the left, the poison's green glinting at the rim.
- **Below:** the crimson gown at the shoulders with a pearled gold neckline.
- **Backdrop:** the palace's gilt wall with a small lozenge damask. Sheela's is a blue field.

**Measured** (`python3 -I measure.py out/duchess-portrait.png --base sheela`):
- **Ink only (L < 30):** 0.04-0.05, against 0.00-0.23 (p10-p90 0.02-0.15) for two different SF2 faces.
- **Dark lines (L < 70):** 0.16, against 0.13-0.29.
- **Density:** mean cluster 4.8 px (just over SF2's p90, 4.7), 429 one-pixel clusters. **Contrast:** the luminance spread is 69.6.

## Provenance: High Priest Hiccup, pass 1 (D-103, by hand; Chapters 5-6)

**Base:** Shining Force II, Rohde, `art-reference/sf2/full/rohde.png`, not mirrored. No character art exists; the design follows his map sprite (`npc_hiccup.py`: a raised violet hood, bushy white brows, a big nose, a long white beard, a gold stole, a raven on his staff) and the canon: the gnome High Priest of the Raven Queen, the one healer in the palace the party can trust with a bed ("The Raven Queen keeps this temple open to anyone who is tired. Sit down.").

**Kept from the base (construction only):**
- an old man's head filling the frame under a cap cut by the top edge that comes down to the brow (here the hood)
- small eyes under heavy brows (rows 23-26), a big nose at the centre, a great moustache and beard filling the lower half

**Repainted or redrawn (all of it):**
- **Palette:** 15 colours of his own, after the map sprite. The beard's shade is the skin's line; the robe's deepest violet is the raven and his irises; the hood's lit violet is the raven's sheen; the skin's shadow is the ruddy nose; white is the beard, the brows, the raven's eye and the catchlights. The ink is a violet-black.
- **Hood:** violet, cut by the top edge and falling to the shoulders, its opening a rounded arch; a rolled rim lit on the near side, then the cloth in bands following the opening with a fold line every few pixels, lit on the near side and the crown, the far side in shade, single dabs breaking the bands (`weave()`), and its shadow across the brow. Rohde wears a white cap and goggles.
- **Face:** a gnome's, kind and tired: bushy white brows tufted at the outer ends, small dark eyes crinkled at the corners, a big round ruddy nose lit on the near side, furrows across the brow, a warm dither on the cheeks.
- **Beard and moustache:** white, the moustache two drooping wings, the beard locks placed by hand back to front (`pgrid.leaf`), fanning to the frame's foot with varied widths and lengths, the far side and the foot a step darker, strand ends breaking the locks. Rohde's is a dark green moustache and beard.
- **Expressions:** the talking mouth (teeth, a dark interior, under the moustache) and the closed eyes (lids in skin, the lash a line) are new drawings.
- **The raven:** from his staff, on his far shoulder: a black bird with a violet sheen, a white eye and a gold beak, looking toward the text box.
- **Below:** the violet robe under the beard and the gold stole down both sides.
- **Backdrop:** the temple at dusk, slate with a band of candle-smoke light. Rohde's is a light field.

**Measured** (`python3 -I measure.py out/hiccup-portrait.png --base rohde`):
- **Ink only (L < 30):** 0.08-0.10, against 0.00-0.23 (p10-p90 0.02-0.15) for two different SF2 faces.
- **Dark lines (L < 70):** 0.16-0.18, against 0.13-0.29.
- **Density:** mean cluster 5.3 px and 302 one-pixel clusters, both outside SF2's p10-p90 (smooth: the hood's bands and the beard's locks are broad). **Contrast:** the luminance spread is 72.1.

## Provenance: Vicar Xona, pass 1 (D-103, by hand; Chapters 5-6)

**Base:** Shining Force II, Eric, `art-reference/sf2/full/eric.png`, not mirrored (Lady Rowena stands on the same base; the two share only the construction). No character art exists; the design follows her map sprite (`npc_xona.py`: near-black hair drawn back into a plait, a moon-grey circlet with a white crescent, grey-green skin, small tusks, pointed ears, a midnight-blue robe with a moon-grey collar) and the canon: the half-orc Moonweaver, the Duchess's healer of the Moon, "watchful and quiet" (`npcs.json`); "I weave the moon into her sleep, not into her wine" (`c5-palace.json`).

**Kept from the base (construction only):**
- a near-frontal head filling the frame, pointed ears out at both sides at eye level
- a strong jaw tapering to the chin at row 56, a collar under it

**Repainted or redrawn (all of it):**
- **Palette:** 14 colours of her own, after the map sprite. The hair's mid is the skin's line; the hair's sheen is the moon-grey's shade; the robe's shade is the night; white is the crescent, the tusks, the moon, the stars and the catchlights; the amber of her eyes is her one warm colour. The ink is a blue-black.
- **Hair:** near-black, combed straight back from a centre parting, strand lines running up and out from it and a sheen band of short strands across the crown on the near side; drawn back into a plait that comes over the near shoulder (hand-placed links, `pgrid.leaf`, leaning one way and the other). Eric's hair is brown and loose.
- **Ears:** long half-orc ears placed as leaves, out through the hair at both sides, the far one a step darker.
- **Circlet:** a moon-grey band across the brow with a white crescent standing on it.
- **Face:** a half-orc's, grey-green, watchful: level dark brows lifting a little at the outer ends, amber eyes narrowed under a heavy upper lid, a broad flat nose, a firm closed mouth with two small white tusks rising from the lower lip; single dabs of the next tone across the skin's planes (`pores()`), the shade along the far side and under the jaw. Eric has round blue eyes and a smile.
- **Expressions:** the talking mouth (teeth between the tusks, a dark interior) and the closed eyes (lids in skin, the lash a line) are new drawings.
- **Below:** the midnight-blue robe at the shoulders with a moon-grey collar standing round the neck.
- **Backdrop:** night, grained with a lighter blue, a few stars and a crescent moon glowing in the top-right corner. Eric's is a green field.

**Measured** (`python3 -I measure.py out/xona-portrait.png --base eric`):
- **Ink only (L < 30):** 0.06, against 0.00-0.23 (p10-p90 0.02-0.15) for two different SF2 faces.
- **Dark lines (L < 70):** 0.23, against 0.13-0.29 (the night's blue falls under the cut where Eric's outline does).
- **Density:** mean cluster 5.6 px (over SF2's p90: the face is a broad plane), 356 one-pixel clusters. **Contrast:** the luminance spread is 61.7, under SF2's p10 (64.8) and inside its range.

## Provenance: Father Assam, pass 1 (D-103, by hand; Chapters 5-6)

**Base:** Shining Force II, Frayja, `art-reference/sf2/full/frayja.png`, not mirrored (frontal). No character art exists; the design follows his map sprite (`npc_assam.py`: a raised saffron hood with a white rim, grey temples, a short grey beard round a hard mouth, a gold sun at the breast) and the canon: the priest of the Dawnfather, the Duchess's healer of the Sun, "bitter, and angrier than he should be" (`npcs.json`); "Do not look at me. Look at the cup-bearer." (`c5-palace.json`); "the horns are only a priest's grey hair again" (`c6-canal.json`). The dialogue speaker is the priest, so the portrait is the man, not the boss form.

**Kept from the base (construction only):**
- a frontal old man's head filling the frame, the crown cut by the top edge and hair only at the sides
- heavy brows knit over small eyes (rows 25-28), a long nose and a hard frown, a collar at the foot

**Repainted or redrawn (all of it):**
- **Palette:** 14 colours of his own, after the map sprite. The saffron's shade is the skin's line and his irises; the saffron's light is the sun's shade; the beard's darkest is the hood's deepest fold; white is the hood's rim, the V and the catchlights.
- **Hood:** saffron, cut by the top edge and falling to the shoulders, its opening a tall arch with a white rolled rim; the cloth in bands following the opening with a fold line every few pixels, lit on the near side and the crown, dithered into shade on the far side; its shadow across the brow. Frayja is bald with green side hair.
- **Face:** a stern, bitter man's: grey brows knit hard down toward the nose, small brown eyes glaring under them with the lower lid pushed up, a long straight nose with furrows beside the nostrils, lines across the brow and between the brows, a grey moustache over a hard mouth turned down at the corners. Frayja has a round red nose and a pout.
- **Hair and beard:** grey, hand-placed locks (`pgrid.leaf`): at the temples under the hood, and a short beard round the jaw coming to a point at the chin.
- **Expressions:** the talking mouth (teeth, a dark interior) and the closed eyes (lids in skin, the lash a line) are new drawings.
- **Below:** the saffron robe with a white V meeting at the Dawnfather's gold sun on his breast. Frayja wears a white ruff.
- **Backdrop:** the chapel's cool stone in a running bond, each block lit along its top edge. Frayja's is a gold field.

**Measured** (`python3 -I measure.py out/assam-portrait.png --base frayja`):
- **Ink only (L < 30):** 0.08, against 0.00-0.23 (p10-p90 0.02-0.15) for two different SF2 faces.
- **Dark lines (L < 70):** 0.10, against 0.13-0.29 (min 0.10): as far from Frayja as the furthest two SF2 faces.
- **Density:** mean cluster 4.5 px, 416 one-pixel clusters, inside SF2's p10-p90. **Contrast:** the luminance spread is 72.1.
