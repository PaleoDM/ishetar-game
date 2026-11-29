# Provenance: the townsfolk run's portraits (D-149)

Lady Rowena's and Sombra's 48×64 dialogue portraits, in the approved style A (D-125, D-129): a reskin on an SF2 face's construction (D-103), three expressions (neutral, talking, eyes closed), at most 15 colours on the Genesis grid. Both are wired into the game (`export.py`).

**Sheets** are in `.snaps/art/portrait/`, outside git:
- `townsfolk-rowena-portrait-pass1.png`: Rowena's approved pass. It's present.py's sheet with her beside the six approved portraits, written by `present.py rowena`.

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

The Mitula pass (`rowena_mitula.py`) was turned down ("horrendous") and removed; git keeps it.

## Sombra

Sombra (`sombra.py`, the hand pass on SF2's Slade) is documented in README.md ("Provenance: Sombra"). Her first front-facing pass and the Gerhalt B were turned down and removed; git keeps them.
