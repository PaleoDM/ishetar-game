# art-portrait: 48×64 dialogue portraits

**How portraits are made now (D-242, D-247):** the user's own painting, cut 3:4 around the head (the user picks the width) and shrunk straight to 48×64 with every colour kept. One still frame, no talking or blinking. `python3 -I shrink.py` writes every shipped portrait to `content/ishetar/art/sprites/<id>-portrait.json` from its painting and cut in `CUTS`. Paintings the user generated live in `paintings/`; the rest are read from `Archive/Ishetar Web Game/Art Assets/`. A character with no painting gets an image prompt from the PM, in chat. Townsfolk get no portrait (D-193).

**Shipped:** all thirteen Chapter 1 portraits: the five heroes, Miss Tibbets, Lady Rowena, Sombra, Meris, Vessan, Hrothgar, Quetzi and Keeper Vespa. The approval record is `../art-review/status.json`.

**Everything below is a record** of the hand-drawn method that came before, kept for reference. Nothing ships from it: `export.py` exports nothing. The tools use plain Python and PIL, run with `python3 -I` from this folder, and their rules are in `planning/design/portrait-grammar.md`.

| File | What it does |
|---|---|
| `lyra.py` (one per character) | The portrait: a palette, `BASE` (hair, face, ears, neck, clothes as a 64-row grid) and feature stamps (brows, eyes, nose, mouth, freckles) pasted per expression. Writes `out/<key>-portrait.png` (neutral, talking, eyes closed). `python3 -I lyra.py neutral` prints one expression as ruled ASCII. |
| `pgrid.py` | Grids to pixels: parse, stamps, patches, the banded backdrop with dithered seams, previews, ruled ASCII, and `fill_cols`: hair and beard strands drawn one column at a time into a placeholder mass. `grid` reads rows typed in groups of eight (spaces dropped); `dither` turns hand-placed dither keys into a 50% checker of two palette tones; `leaf` paints one hand-placed leaf, frond, plait, ear or lock (a root, a tip and a width, lit from the top-left), placed back to front. |
| `harness.py` | The run harness for the Chapter 1 portraits (`meris.py` on): frames, images, the strip and the ASCII view. It draws nothing. |
| `sheet.py` | Finds and reads the three portraits on a full SF2 sheet (`art-reference/sf2/full/`), as keyed grids or images. It reads the local reference at run time and stores no SEGA pixels. `EXTRA` names bases that sit on another reference sheet (Mitula, on `npcs/npcs.png`); they can be a base but are not among the 23 reference faces. |
| `study.py` | The measurements behind the grammar doc. `study.py masks` draws the hand labels for checking. |
| `measure.py` | Colours, contrast, dark share, cluster size, single-pixel count and the expression diffs, each beside the range of SF2's 23 faces. `--base sarah:m` adds the dark-line overlap with the base (`:m` = mirrored), beside the overlap of two different SF2 faces. |
| `snes.py` | A stand-in dialogue box for review sheets. It uses the real layout from `src/ui/dialogue.ts`, the window frame and fill rules, and the game font parsed from `src/art/font.ts`, all read at run time. |
| `present.py` | The review sheet: `python3 -I present.py lyra` writes `.snaps/art/portrait/lyra-portrait-pass1.png` (outside git), with the measure table and the base-overlap check. A module's `SHEET_KEY` renames the sheet (the Chapter 2-4 cast: `npc-<id>`). |
| `cmp.py` | Scratch check while drawing: `python3 -I cmp.py meris` puts the base beside ours at 6x and 2x and prints the measure rows and the base overlap. |
| `miss_tibbets.py` (shipped) | Names Miss Tibbets's shipped version and writes it under her own key (`out/miss-tibbets-portrait.png`): D, approved for now. Her A is `miss_tibbets_a.py`, a record; `ab.py` takes `<key>_a` as A when it exists. |
| `vicas_e.py` (shipped) | Vicas: A's layout (on Lemon) with D's scales and a sterner, calmer face (below). `KEY` is `vicas-e`; `E_NOTE` labels the sheet. |
| `miss_tibbets_d.py` (version D) | Miss Tibbets's shipped drawing: a style-A reskin on SF2's Mitula (below). `KEY` is `<name>-d`. Vicas's D (on SF2's adult Kiwi) was removed after E replaced it; E's provenance (below) keeps its record. |
| `standin_sheet.py` | The side-by-side for the two Chapter 1 stand-ins (Hrothgar, Quetzi; 2026-11-29): `python3 -I standin_sheet.py` writes `.snaps/art/portrait-standins-hrothgar-quetzi.png` (outside git): each at 4x beside its base, the user's art or map sprite and two approved portraits, then at 1x and in the dialogue box. |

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


**Shipped:** the user approved D for now ("definitely best so far"). `miss_tibbets.py` now ships D under her key; Her turned-down A and C were removed; git keeps them. The game still shows the 64×96 bust on the save screen (`content/ishetar/art/portraits.ts`); wiring the 48×64 portrait in is the art pack's change, outside this folder.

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

The first Rooker came from `kit.py` and fell far below SF2's detail (clusters of 20.6 px). This one replaces it, built by hand as Lyra was. The kit was removed; git keeps it.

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

*Version A (the reskin on Jaro) was turned down and removed; git keeps it. Her shipped portrait is D (below the Version D heading).*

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
