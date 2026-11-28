# art-battle: 96×96 attack-scene sprites

Attack-scene sprites drawn as palette-keyed grids, reskinned from Shining Force II's battle sprites (D-103) and measured against them. Plain Python and PIL. Run every script with `python3 -I` from this folder. The rules are in `planning/design/battle-sprite-grammar.md`.

| File | What it does |
|---|---|
| `sheets.py` | Finds the battle sprites on the local SF2 sheets (`art-reference/sf2/full/`) and reads them as data. Stores no SEGA pixels. `--catalog` numbers them on each sheet. |
| `study.py` | The grammar's numbers: per-sprite metrics, idle against attack, light. |
| `board.py`, `ruler.py`, `zoom.py` | Scratch views: sprites side by side, ruled sprites, a ruled crop of one of our frames. Write to `out/`. |
| `bgrid.py` | The grid toolkit: the base underpainting (`from_base`, every base colour mapped to a key or refused), patches, strokes and fills, flat fills, layered parts with their own ink ring, mail rings, the SF2 outline, previews. |
| `lyra.py`, `rooker.py`, ... | Each hero's frames (idle, attack, and cast for the casters). `python3 -I lyra.py idle 40 20 70 60` prints a ruled box of a frame. |
| `measure.py` | Colours, edge ink, ink share, clusters, dabs, size beside the SF2 references' ranges, and the base-overlap check. `python3 -I measure.py lyra`. |
| `present.py` | The review sheet: `python3 -I present.py lyra` writes `.snaps/art/battle/lyra-battle-pass1.png` (outside git). |

**Frame:** 96×96, facing left, three-quarters from behind; the lowest opaque row is 91, so the figure stands on `BATTLE_FEET_Y` (92). The engine's comment says heroes face right; the art is drawn facing left as SF2 does, and a mirror is one line.

**The method:** the base sprite is laid in as an underpainting, every one of its colours read as a material and none kept. Each costume region is then flat-filled and repainted (new folds, mail rings, trims), the base's inner lines inside repainted regions are removed, and the head, weapon, armour pieces, hands and boots are drawn new as keyed patches or code-drawn parts with their own ink ring.

## Provenance: Lyra, pass 1 (D-103)

**Base:** Shining Force II, Sarah, the monk row (`art-reference/sf2/full/sarah.png`, sprites numbered by `sheets.py`).

| Lyra frame | Base sprite | Why |
|---|---|---|
| idle | Sarah 8 (monk idle) | An armoured fighter-cleric needs legs and a battle stance. The priest and vicar robes hide the legs and have no stance. |
| attack (key) | Sarah 12 (monk lunge) | The lunge carries a forward morningstar strike, the arm straight toward the enemy. |
| cast | Sarah 8's body | The near arm is redrawn raised, holding the morningstar up to the sun. No base for the arm. |

Sarah over Karna and Frayja: Karna's monk row is the same body under another palette, and Frayja has only the vicar. Sarah's sheet is also the one D-098 named the gold standard.

**Kept from the base:** the stance and the lunge (pose), the body's proportions, the legs' and the torso's outline.

**Repainted or drawn new:**
- **Palette:** 14 colours of her own, every channel on the Mega Drive's 8 levels. The surcoat's shade is the mail's light, and the leather is the gold's shadow. Only the pure-black ink is shared with the base.
- **Head:** a copper bob in locks, curling under at the jaw, lit on the crown; the long elf ear up and out; a cheek sliver. It replaces Sarah's blue twin tails, so the silhouette's top changes.
- **Armour:** a slim gold pauldron in two lames on the near shoulder, the far pauldron's edge, grey mail on the arms and legs (ring texture over the form's tones; the base's inner leg lines are removed).
- **Surcoat:** white, with the gold sun on its back, a brown belt, my own folds fanning from the belt, a dithered shadow down the far side, and a gold trim at the hem. It's cut at the knee: the base's ankle-length dress panel is removed, which opens the gap between the legs.
- **Boots:** brown with gold cuffs, drawn new (the attack's trailing boot on its toe).
- **Weapon:** the sun morningstar, a code-drawn part (a lit gold disc with eight rays, a two-tone haft) layered with its own ink ring, held in a new fist.
- **Cast:** the raised mail arm and fist, a few sparkles of light.

**Measured** (`python3 -I measure.py lyra`, feet together, best horizontal shift):

| Frame | Silhouette IoU vs base | Ink IoU vs base |
|---|---|---|
| idle (Sarah 8) | 0.65 | 0.21 |
| attack (Sarah 12) | 0.58 | 0.18 |
| cast (Sarah 8) | 0.61 | 0.21 |

- **Two different SF2 characters:** idle frames sit at silhouette p10–p90 0.33–0.67 and ink 0.10–0.19. Each idle frame's closest other character is at 0.59–0.84 and 0.15–0.27.
- **Attack frames:** pairs sit at 0.30–0.54 and 0.08–0.14. The closest other character is at 0.46–0.64 (max 0.67) and ink 0.11–0.16 (max 0.18).
- **Reading:** Lyra is as close to Sarah as an SF2 character is to another character in a similar pose. The kept pose accounts for that, and the line work inside is new.

## Provenance: Rooker, pass 1 (D-103)

**Base:** Shining Force II, Kazin, the mage row (`art-reference/sf2/full/kazin.png`).

| Rooker frame | Base sprite |
|---|---|
| idle | Kazin 0 (mage idle, one hand raised) |
| attack (key) | Kazin 3 (leaning in, both hands thrust forward) |
| cast | Kazin 2 (both arms raised). The arms are redrawn in a wider V, clear of the hat. |

**Why Kazin over Tyrin:** Tyrin's mage row is the same body under another palette. Either works; Kazin's slim mage has no staff, and casts from the hands, which is Rooker.

**Kept from the base:** the pose (the stance, the forward lean, the raised arms), the robe's length and the hand positions.

**Repainted or drawn new:**
- **Palette:** 11 colours after his approved map sprite (Rooker B), on the Mega Drive's 8 levels. The hat's mid is the robe's light, and the hair's grey shades his skin. Only the ink is shared with the base.
- **Hat:** the floppy light-blue star hat, a code-drawn part. It has a wide brim, the cone leaning back, and the tip flopping over to the back and drooping. Gold stars and two five-pixel stars, a crease where the cone meets the brim. It replaces Kazin's hood and brown hair, so the top of the silhouette is new.
- **Hair and beard:** long grey hair in locks hanging from under the brim, each its own length, tapering and darker at the tips. The beard's edge pokes out under the brim at the front.
- **Robe:** navy, flat-filled with the base's inner lines removed. It has a lit left edge, a dithered shadow side, my own sleeve lines and folds (dark creases turning to ink low down), a dark hem and strewn gold stars. Kazin's satchel and strap are gone. The robe is narrowed by 3–4 columns below the waist (Rooker B is gaunt).
- **Hands:** bony, with gold nails, drawn new. In the attack they're palms out, with spell sparks. In the cast they're open, on bare forearms, the sleeves slipping back.

**Measured** (`python3 -I measure.py rooker`):

| Frame | Silhouette IoU vs base | Ink IoU vs base |
|---|---|---|
| idle (Kazin 0) | 0.72 | 0.19 |
| attack (Kazin 3) | 0.70 | 0.20 |
| cast (Kazin 2) | 0.65 | 0.20 |

- **Idle:** inside the range for an SF2 character's closest other character in a similar pose (silhouette 0.59–0.84, ink 0.15–0.27).
- **Attack:** slightly closer than that range's maximum (0.67 and 0.18). The robe's outline follows Kazin's forward lean and its flared hem; that's the weakest point of the reskin.
