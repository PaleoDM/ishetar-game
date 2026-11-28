# Provenance: the townsfolk run's portraits (D-149)

Lady Rowena's and Sombra's 48×64 dialogue portraits, in the approved style A (D-125, D-129): a reskin on an SF2 face's construction (D-103), three expressions (neutral, talking, eyes closed), at most 15 colours on the Genesis grid. Neither is wired into the game: wiring is the coder's, after approval.

**Sheets** are in `.snaps/art/portrait/`, outside git:
- `townsfolk-rowena-portrait-pass1.png`: Rowena's approved pass. It's present.py's sheet with her beside the six approved portraits, written by `present_townsfolk_portrait.py rowena`.
- `townsfolk-rowena-portrait.png`: the Mitula pass, which was turned down.
- `townsfolk-sombra-portrait-pass1.png`: Sombra's first, front-facing pass.
- `townsfolk-sombra-portrait-AB.png`: Sombra's A/B, written by `present_townsfolk_portrait.py sombra-ab`.

**Design sources** (read only):
- **The user's portraits:** `Archive/Ishetar Web Game/Art Assets/Monster Portraits/Rowena Portrait.png` and `Sombra Portrait.png`.
- **The user's sprites:** `Art Assets/Monster Sprites/Rowena *.png` and `Sombra *.png`.
- **The map sprites:** Rowena's, approved with lilac eyes (D-158), and Sombra's pass 3.

## Lady Rowena: `rowena.py`, shipped (approved as pass A, D-165)

- **Base:** Shining Force II's Eric, not mirrored. It's a near-frontal head filling the frame, with pointed ears out at both sides at eye level and an armoured collar under a chin at row 54: a knight's head with room for locs at the sides.
- **From the night run's draft (pass 1):** the layout, the face, nose and mouth, the closed eyes, the up-do and its gold tie (her portrait wears her locs tied up high), and the stained-glass window behind her (from her portrait).
- **This run (pass 2):**
  - **Locs:** re-keyed to her map sprite's: a near-black brown, the body in the skin's line, lit strands in the skin's shadow, and a sheen dab in the skin's mid. Pass 1's blue-grey ropes read as a mail coif.
  - **Eyes:** lilac (a darker violet above, lit below), with the pupil and a catchlight, and white only at the corners.
  - **Brows:** soft, in the skin's line and shadow instead of ink.
  - **Collar:** silver plate with the gold emblem where pass 1 had a purple tabard.
  - **The window:** lilac panes.
- **Palette:** 14 colours.
- **Measured:** the dark-line overlap with Eric is 0.26 (two different SF2 faces: p10-p90 0.13-0.29). The darkest tone (the warm-black ink, L 10.8) sits just outside SF2's range.

**`rowena_mitula.py`, turned down and unused.** A pass on Mitula's construction, at the user's word. The user: "horrendous". It took the face's row spans from Miss Tibbets D's grid instead of working from Mitula herself. It drew a level, round face where Mitula's is long and tilted down, so the eyes ran out to the sides of the head. Kept as a record only.

## Sombra: an A/B, not yet chosen

The first pass, kept as `sombra_pass1.py`, was turned down as "awful". It was a flat, front-facing cat face that didn't follow its stated base. The user asked for her to be built on Slade, and then named promoted Gerhalt as a second comp.

- **A, `sombra.py`, on Slade (not mirrored):** SF2's furred beast head, turned toward the text box. It has a big near ear at the upper left, the eye high, and the long muzzle forward and down, with a collar below. SF2 has no cat.
- **B, `sombra_b.py`, on Gerhalt's promoted portrait (`art-reference/sf2/full/gerhalt.png`, the second portrait row), mirrored:** a beast head in profile with a fur muzzle, turned toward the text box. The wolf's long snout is cut back to a cat's.
- **How both were made:**
  - **The layout:** a scratch script took the base's silhouette, as regions only (ear, head, muzzle, collar, and for B the mane). For A, the ear is carved to a cat's point, and a far ear is added on the crown. For B, the wolf's mane spikes are taken off the crown, and the mane behind and below the head becomes her hood.
  - **The fill is ours:** the near-black fur in five tones ranked from a lit form, with a warm rim on the edges that face her staff's glow. The muzzle is a pale warm grey, the inner ears dusky red. A big gold eye has a slit pupil and a catchlight. The whiskers, the nose and a mouth that opens when she talks are added. The umber robe has its hood down as a cowl, a gold edge and the satchel's strap. The library behind her is lit warm.
  - **The result** was pasted into each module as its BASE grid, with the features as stamps.
- **Palette:** 15 colours each.
- **Measured:**

| Version | Dark-line IoU with base | Ink only | Talking | Eyes closed | Luminance spread |
|---|---|---|---|---|---|
| A, Slade | 0.17-0.18 | 0.20-0.21 | 35 px | 49 px | 51.9 |
| B, Gerhalt promoted | 0.30-0.32 | 0.15 | 35 px | 47 px | 54.8 |

  Two different SF2 faces span p10-p90 0.13-0.29 and min-max 0.10-0.44 for dark lines, and 0.02-0.15 and 0.00-0.23 for ink only. A sits inside the p10-p90 for dark lines and inside the min-max for ink. B's dark lines are just above the p90 (its black fur fills where Gerhalt's dark mane is). SF2's luminance spread starts at 53.8, so A is just under SF2's minimum and B is inside the range.
- **Weak, honestly:** both are layout-level drafts, not yet at the approved heroes' standard. Their shading is soft dithered masses rather than hand-placed form, the robes are plain blocks, and neither looks much like the user's art (a front three-quarter cat with big round gold eyes). At 1x, A reads as a black cat with a gold eye. B reads more like a wolf.
