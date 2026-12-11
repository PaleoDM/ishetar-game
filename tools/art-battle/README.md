# art-battle: 96×96 attack-scene sprites

Attack-scene sprites drawn as palette-keyed grids, reskinned from Shining Force II's battle sprites (D-103) and measured against them. Plain Python and PIL. Run every script with `python3 -I` from this folder. The rules are in `planning/design/battle-sprite-grammar.md`.

**Approved and wired** (`export.py` writes the Chapter 1 monsters to `content/ishetar/art/sprites/<id>-battle.json`): the `ch1_*.py` scripts (lemure, imp, spined devil, death dog, hell hound, divine wisp and its dark palette, the three ogres, Vessan). The heroes (`lyra.py`, `rooker.py`, `azrael.py`, `azrael_winged.py`, `thump.py`) are approved; `vicas.py` is set aside, and `sprigg.py`, `sombra.py` and `rowena.py` are guest drafts under review (`../art-review/status.json`). The older generic monster drafts (`lemure.py`, `imp.py`, `hound.py` and the rest) were removed; git keeps them.

| File | What it does |
|---|---|
| `sheets.py` | Finds the battle sprites on the local SF2 sheets (`art-reference/sf2/full/`) and reads them as data. Stores no SEGA pixels. `--catalog` numbers them on each sheet. |
| `study.py` | The grammar's numbers: per-sprite metrics, idle against attack, light. |
| `board.py`, `ruler.py`, `zoom.py` | Scratch views: sprites side by side, ruled sprites, a ruled crop of one of our frames. Write to `out/`. |
| `bgrid.py` | The grid toolkit: the base underpainting (`from_base`, every base colour mapped to a key or refused), patches, strokes and fills, flat fills, layered parts with their own ink ring, mail rings, the SF2 outline, previews. |
| `lyra.py`, `rooker.py`, ... | Each hero's frames (idle, attack, and cast for the casters). `python3 -I lyra.py idle 40 20 70 60` prints a ruled box of a frame. |
| `measure.py` | Colours, edge ink, ink share, clusters, dabs, size beside the SF2 references' ranges, and the base-overlap check. `python3 -I measure.py lyra`. |
| `mkit.py` | The monsters' toolkit (original designs, no base): shaded volumes lit from above on their own crests, lumps creased where they meet, tapered limbs, bat wings, lit spikes, sparkles, parts laid with their own ink ring; `peek` writes a 3x scratch view beside the SF2 enemy. |
| `training_dummy.py`, `present_dummy.py` | **Pass 1, the front-facing design only (D-059), not exported or wired.** The training arena's wooden dummies, one standing frame per prop (`training-dummy-sword`, `-bow`, `-hat`, and the bare shared body). `present_dummy.py` writes `.snaps/art/battle/training-dummy-front-battle-pass1.png`: ours at 3x and 1x, beside Lyra and the club ogre, the approved map sprites, the Death Archer and Zombie for scale, and measure.py's table. Finds `art-reference/` beside the main checkout from a worktree. |
| `present.py` | The review sheet: `python3 -I present.py lyra` writes `.snaps/art/battle/lyra-battle-pass1.png` (outside git). The guest heroes (`sprigg`, `sombra`, `rowena`) show their character map sprites (the guest look) and old portraits. |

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
- **Cast:** the raised arm, redrawn after the user's review (it read as a second blade): a mail upper arm, a mail elbow cop where it bends, a gold vambrace on the forearm and a skin fist, each outlined apart. The morningstar leaves the fist at another angle, so it's the only weapon. A few sparkles of light.

**Measured** (`python3 -I measure.py lyra`, feet together, best horizontal shift):

| Frame | Silhouette IoU vs base | Ink IoU vs base |
|---|---|---|
| idle (Sarah 8) | 0.65 | 0.21 |
| attack (Sarah 12) | 0.51 | 0.13 |
| cast (Sarah 8) | 0.61 | 0.21 |

- **Two different SF2 characters:** idle frames sit at silhouette p10–p90 0.33–0.67 and ink 0.10–0.19. Each idle frame's closest other character is at 0.59–0.84 and 0.15–0.27.
- **Attack frames:** pairs sit at 0.30–0.54 and 0.08–0.14. The closest other character is at 0.46–0.64 (max 0.67) and ink 0.11–0.16 (max 0.18).
- **Reading:** Lyra is as close to Sarah as an SF2 character is to another character in a similar pose. The kept pose accounts for that, and the line work inside is new.
- **The attack's own pose (the D-103 overlap fix):** a longer lunge (the trailing leg swung 5 px further back), the upper body leaning 5 px further into the blow, the frame moved 5 px left to fit the stride, and a new shadow. It was 0.58 and 0.18, at the range's limit. It's now inside the pairs' range for two different characters.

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
| attack (Kazin 3) | 0.61 | 0.15 |
| cast (Kazin 2) | 0.60 | 0.15 |

- **Idle:** inside the range for an SF2 character's closest other character in a similar pose (silhouette 0.59–0.84, ink 0.15–0.27).
- **Attack, after the D-103 overlap fix:** inside that range. The gaunt robe loses 4 more columns, its forward flare is cut so it hangs straight, and he leans 5 px further into the spell. It was 0.70 and 0.20.
- **Cast, after the same fix:** inside that range. The robe loses 4 more columns, its forward flare is cut, and he leans 5 px toward the enemy as he calls the spell. It was 0.65 and 0.20.

## Provenance: Azrael, pass 1, no wings (D-103)

**Base:** Shining Force II, Bowie, the swordsman row (`art-reference/sf2/full/bowie.png`). These are the frames without a weapon; SF2 lays its swords over them as separate sprites.

| Azrael frame | Base sprite |
|---|---|
| idle | Bowie 0 (crouched guard, both fists forward) |
| attack (key) | Bowie 3 (the low lunge, the strike Bowie's sword frames carry forward) |

**Why the swordsman row, not the hero row:** the hero row's huge billowing cape is the most recognisable thing about promoted Bowie. The swordsman's small cape leaves room for Azrael's own cloak.

**Kept from the base:** the crouched stance and the lunge, the proportions, the torso's and the back leg's outline.

**Repainted or drawn new:**
- **Palette:** 15 colours after his approved map sprite, on the Mega Drive's 8 levels. The blade's cyan is the hair's light, the blade's core lights the wings, and the armour's dark is the cloak. Only the ink is shared with the base.
- **Hair:** spiky bright blue from behind, the spikes up and swept back, with an ear and a pale cheek sliver at the front. It replaces Bowie's blond hair.
- **Armour:** dark segmented plate (the base's inner lines removed). It's lit on the left, banded with ink rows, each band's top row catching the light.
- **The idle's front leg and boots:** an armoured greave with a knee cop standing proud of the line, a flared cuff and plain brown boots, drawn new. The gauntlets close on the blade's hilt in a new two-handed grip.
- **Cloak:** at idle, a new dark cloak drapes from the far shoulder over his back to the calves, with a ragged hem. Bowie's green cape is erased. In the attack the flying cape is repainted dark, with new folds and its trailing edge torn into points.
- **Belt:** brown, with a gold buckle.
- **Daggers (pass 2, the user: he's a soulknife, a blade in each hand):** two short cyan psychic daggers, code-drawn with the blade's glow (a white-hot core, the cyan glow, flickers off its edge) and a dark guard, each in a dark gauntleted fist on its own armoured forearm.
  - **Idle:** the near dagger is held ready, point forward and low; the far one is reversed, point down.
  - **Attack:** a dual strike. The near dagger thrusts forward at the enemy; the far one is raised back over the shoulder to slash.
- **Attack, pass 2:** Bowie's flying cape is erased, its floating outline too. A new dark cloak streams back level from the shoulders, torn at the trailing edge. The lower legs are new armoured greaves with knee cops and brown boots. He leans 5 px deeper into the thrust, the back leg swings 4 px further back, and the shadow is new and short.

**Measured** (`python3 -I measure.py azrael`):
- idle against Bowie 0: silhouette 0.56, ink 0.19 (pass 2)
- attack against Bowie 3: silhouette 0.52, ink 0.15 (pass 2). Without the long blade the attack had climbed to 0.87 and 0.49, which is why it was redrawn.

Both sit inside the range for an SF2 character's closest other character in a similar pose.

## Provenance: Azrael, Wings of Dawn (from level 6), pass 1 (D-103)

**The body is Azrael pass 1, untouched.** The winged frames are the wingless ones with a wing layer behind (`azrael_winged.py` wraps them for the checks).

**Wing pose reference:** Shining Force II's Luke, row 0 (sprite 0: wings raised and spread; sprite 1: swept out). Peter's spread was studied for the fan of the primaries. Only the poses are used: the wings are code-drawn.

**Drawn:**
- **The leading edge:** runs from the shoulder blade through the wrist to the tip.
- **Flight feathers:** 12–14 per wing, fanning from short and pointing down near the body to long and pointing out at the tip. Each is tapered, lit on its upper edge, and drawn with its own ink ring (outer ones first), over a backing so no daylight shows between them.
- **Coverts:** two rows of scalloped coverts over the feathers' bases.
- **Colour:** his shared tones only. The lit edge is the blade's core `j`, the feathers are the cyan `G`, and the shadow is the hair's dark blue `h`.
- **Poses:** raised and spread at idle, swept out behind him in the lunge. Pass 2 keeps the wings as they were; the body under them carries the two daggers.

**Measured** (`python3 -I measure.py azrael_winged`, against Luke):
- idle: silhouette 0.55, ink 0.14
- attack: 0.35 and 0.09

Further from Luke than most pairs of different characters, as expected, since only the wing poses come from him.

## Provenance: Thump, pass 1 (D-103)

**Base:** Shining Force II, Jaha, the warrior row (`art-reference/sf2/full/jaha.png`). It follows Thump B, the squatter Thump.

| Thump frame | Base sprite |
|---|---|
| idle | Jaha 0 (the dwarf's wide stance) |
| attack (key) | Jaha 4 (the twisting swing, the leading fist low and forward) |
| cast | Jaha 0's body, with the front arm redrawn raised and holding the staff up |

**Why Jaha over Elric:** Elric is a tall elf archer (71 px). Jaha is 52 px tall and as wide as a human, the squat ratio a halfling needs, and the closest battle body to Thump B on Kiwi.

**Kept from the base:** the squat proportions, the stance and the swing, the legs' outline.

**Repainted or drawn new:**
- **Palette:** 12 colours after his map sprite, on the Mega Drive's 8 levels. The hair's oranges are the squirrel, the leaf darks are the tunic, and the wood browns are the staff, belt, wraps, trousers and boots. Only the ink is shared with the base.
- **Head:** a curly orange mop, code-drawn. It's a round mass with a bumpy edge of curls, each lit upper-left and shaded under. It replaces Jaha's winged helmet, and the beard is gone. A pointed ear, drawn new, sits at the front.
- **Squirrel:** the red squirrel sits on his far shoulder, its tail curled up, drawn new.
- **Leaf mantle:** rows of overlapping leaves, code-drawn, each pointing down with a lit tip, a leaf green and a dark vein, jittered. It's wider and lower than the dwarf's shoulders, so its leafy fringe stands outside the base's outline.
- **Clothes:** a green tunic, re-lit (lit left, dithered shadow). Striped arm wraps replace the blue sleeves, with the base's inner lines removed. Brown trousers and boots: each leg flat-filled and re-lit, with a boot under an ink cuff line.
- **Shadow:** new.
- **Staff:** the leafy branch staff, a code-drawn part: a knotted, lit wood shaft with sprigs of leaves at the top. It's held upright at idle, swung down toward the enemy in the attack, and raised overhead with green sparks in the cast.

**Measured** (`python3 -I measure.py thump`):

| Frame | Silhouette IoU vs base | Ink IoU vs base |
|---|---|---|
| idle (Jaha 0) | 0.66 | 0.21 |
| attack (Jaha 4) | 0.58 | 0.15 |
| cast (Jaha 0) | 0.62 | 0.20 |

- **Idle and cast:** inside the range for an SF2 character's closest other character in a similar pose.
- **Attack, after the D-103 overlap fix:** inside that range. The stride is wider (the front foot 3 px forward, the back foot 5 px back), the body leans 5 px further into the swing, and there's a new shadow. It was 0.67 and 0.23.

## Provenance: Vicas, pass 1 (D-103)

**Base:** Shining Force II, Gerhalt, the wolfman row (`art-reference/sf2/full/gerhalt.png`).

| Vicas frame | Base sprite |
|---|---|
| idle | Gerhalt 0 (the unarmed fighting stance) |
| attack (key) | Gerhalt 3 (the leaping punch, the back leg kicked out) |

**Why Gerhalt over Sheela:** Sheela's monk is the same body as Sarah's monk row, which is already Lyra's base. Gerhalt is an unarmed beast-man fighter with a muzzle, the closest body to a dragonborn monk.

**Kept from the base:** the stance and the leaping punch, the legs' and the punching arm's outline.

**Repainted or drawn new:**
- **Palette:** 12 colours after his map-sprite draft, on the Mega Drive's 8 levels. The pale throat is also the snout tip and the claws, and the bandage tones are the rope. Only the ink is shared with the base.
- **Head:** a dragon head, drawn new: the scaled skull lit on the left, the snout reaching well past it with a nostril, a mouth line and the pale jaw, and the orange eye under a brow ridge. The ivory horns swept back and the spiked neck crest are code-drawn parts. They replace Gerhalt's bandana and wolf ears.
- **Robe:** an olive wrap robe, flat-filled with the base's inner lines removed and grown 3 px past the wolfman's outline (Vicas is the broadest of the five). It's lit left with a dithered shadow and has my own diagonal wrap folds. A twisted rope belt and the satchel on its leather strap across the back sit on it.
- **Limbs:** bandaged forearms (slanting light and shade bands) and bare green clawed hands. The olive trousers are loosened 2 px. The shins and clawed feet are scaled, with each scale a lit dab over a shadow dab.
- **Shadow:** new.

**Measured** (`python3 -I measure.py vicas`):
- idle against Gerhalt 0: silhouette 0.67, ink 0.23, inside the range for an SF2 character's closest other character in a similar pose.
- attack against Gerhalt 3, after the D-103 overlap fix: silhouette 0.64, ink 0.13, inside that range. The body leans 7 px further into the punch, the kicked leg swings 5 px further back, and there's a new shadow. It was 0.71 and 0.24. Before the robe was loosened, both frames sat at 0.86–0.90 and 0.49–0.50.

## Provenance: Elder Sprigg, guest hero, pass 1 (D-103)

**Base:** Shining Force II, Jaha, the gladiator row (`art-reference/sf2/full/jaha.png`). His map sprite stands on Jaha's warrior row (r0), so the battle body is the same short, broad dwarf.

| Sprigg frame | Base sprite |
|---|---|
| idle | Jaha 5 (the gladiator's wide stance, fists forward) |
| attack (key) | Jaha 8 (the windup, both fists raised behind the far shoulder) |
| cast | Jaha 5's body, the front arm redrawn raised with the staff |

**Why the gladiator row, not the warrior row:** Thump already stands on the warrior row (idle 0, swing 4). The gladiator is the same squat build in a different stance and armour, and the windup lets Sprigg's staff go up over his head, where Thump's attack swings his staff down. Both are short staff-bearers, so the two attacks are kept apart.

**Kept from the base:** the squat proportions, the stance and the windup, the torso's and the legs' outline.

**Repainted or drawn new:**
- **Palette:** 12 colours after his map sprite, on the Mega Drive's 8 levels. The straw's shade is the bark's light, the sage shade is the legs' shade, and lichen white lights the fronds, the beard, the cap's spots and the shins. Only the ink is shared with the base.
- **Head:** a mossy sage dome from behind, lit on the crown, with a nose bump at the front, and a crest of four fronds fanning up from the crown (code-drawn: long leaves with an ink midrib, a lit edge and lichen-white tips). They replace the plumed helmet, so the top of the silhouette is new. White lichen beard strands hang past his cheek at the front.
- **Bark armour:** where the black back plates and the teal scales were. It's flat-filled with the base's inner lines removed, and re-grained (ridges every 4 columns, broken ink cracks, the grain stepping every 8 rows), lit on the left. Two bark pauldrons in two lames are drawn new, the near one standing on his shoulder. A bark bracer sits on his forearm at idle.
- **Kilt:** the teal tassets become a straw reed kilt: reeds parted by ink, shaded toward a ragged hem. The tassets' back flare is cut.
- **Arms:** sage skin, re-lit, with the base's lines inside removed; fists drawn new on the staff.
- **Legs:** stubby fungal legs where the gladiator's boots were, flat-filled with the base's lines removed and redrawn: cream flesh lit on the left, ringed by broken gill lines, a sage foot.
- **Staff:** the bark staff with the red toadstool cap (code-drawn: a dome lit on its upper left with white spots, straw gills under it). It's planted upright at idle, raised over his head toward the enemy in the attack, and held high in the cast with motes of light round the cap (healing word).
- **Shadow:** new.

**Measured** (`python3 -I measure.py sprigg`):

| Frame | Silhouette IoU vs base | Ink IoU vs base |
|---|---|---|
| idle (Jaha 5) | 0.64 | 0.24 |
| attack (Jaha 8) | 0.50 | 0.14 |
| cast (Jaha 5) | 0.61 | 0.24 |

- **All three:** inside the range for an SF2 character's closest other character in a similar pose (idle: silhouette 0.59–0.84, ink 0.15–0.27; attack: 0.46–0.64, 0.11–0.16).
- **The attack's own pose (the D-103 overlap fix, built in from the start):** the front foot 4 px forward, the back foot 5 px back, the body leaning 8 px toward the enemy, and a new shadow. Before it, the attack sat at 0.59 and 0.22.
- **Cluster:** 3.0–3.8 px, over SF2's p90 (3.0): the fronds, the dome and the cream legs are broad.

## Provenance: Sombra, guest look, pass 1 (D-103; sent back, D-501)

*Sent back by the user (D-501): "Why does she have a dagger? She's a spell caster." Kept as a record in `sombra_pass1.py` (`python3 -I sombra_pass1.py` writes `out/sombra-battle-pass1.png`). Pass 2 is below.*

**Base:** Shining Force II, Slade, the thief row (`art-reference/sf2/full/slade.png`). These are the bare-handed frames; SF2 lays its knives over the thief as separate sprites.

| Sombra frame | Base sprite |
|---|---|
| idle | Slade 0 (the thief's crouched stance, both hands up and clawed) |
| attack (key) | Slade 3 (the lunge, the far arm thrust forward) |
| cast | Slade 0's body, the far paw loosing the spell |

**Why Slade:** her guest file makes her "quick on her feet and quicker with a blade", and P-19 recommends giving the guest a blade. The thief is SF2's lithe bladesman, crouched and quick; the robed mages (Kazin, Tyrin) stand still and Kazin is already Rooker's base. The rat's long ears and tail also give a cat's head and tail somewhere to sit.

**Kept from the base:** the crouched stance and the lunge, the slim proportions, the arms' poses.

**Repainted or drawn new:**
- **Palette:** 12 colours after her guest map sprite (the slate fur, the umber robe, gold), on the Mega Drive's 8 levels. The fur's middle is also the trousers and the blade's shade; the gold shade is the belt and the guard's dark. Only the ink is shared with the base.
- **Head:** a cat's head from behind, drawn new: a round slate skull lit on the crown, two pointed ears (the far one pink inside), the cheek's sliver at the front with a gold eye corner and a pink nose tip, two white whiskers. It replaces the rat's head and round ears.
- **Robe:** the green tunic becomes her umber robe, flat-filled with the base's inner lines removed, lengthened to the knee over the trousers, lit on the left with a dithered shadow side, my own folds and a gold hem. Her hood is down, bunched at the neck in a roll of umber.
- **Arms:** slate fur, flat-filled and re-lit with new creases; the blue gloves become bare paws. The sleeves are the robe's umber.
- **Trousers and feet:** dark slate trousers re-lit with new folds; bare slate paws.
- **Tail:** a slate tail curling up behind her, code-drawn.
- **Blade:** a slim straight sword, code-drawn: a white edge, the steel's shade on the other side, a gold crossguard and grip, held up in her near paw at idle and thrust at the enemy in the attack.
- **Cast (magic missile):** three darts of gold light from her open far paw.
- **Shadow:** new (2 rows in the attack).

**Measured** (`python3 -I measure.py sombra`):

| Frame | Silhouette IoU vs base | Ink IoU vs base |
|---|---|---|
| idle (Slade 0) | 0.64 | 0.17 |
| attack (Slade 3) | 0.62 | 0.16 |
| cast (Slade 0) | 0.62 | 0.16 |

- **All three:** inside the range for an SF2 character's closest other character in a similar pose.
- **The attack's own pose (the D-103 overlap fix):** the body leaning 7 px further into the thrust, the front foot 3 px forward, the arms and feet re-lined, and a shallow new shadow. It was 0.66 and 0.27; most of the shared ink was the base's deep shadow under the stride.
- **Cluster:** 3.6–4.4 px, over SF2's p90 (3.0): the robe, the skull and the fur arms are broad.

## Provenance: Sombra, guest look, pass 2: a spell caster (D-103, D-461, D-501)

`sombra.py`. Its sheet: `python3 -I sombra.py sheet` writes `.snaps/art/battle/sombra-battle-pass2.png` (the three poses at 4x, labelled; her approved guest map sprite and portrait and the user's own art beside them; 2x and 1x on three grounds; the base small; measure.py's table; pass 1 small in the corner, marked as sent back).

**Base:** Shining Force II, Tyrin, the sorcerer row (`art-reference/sf2/full/tyrin.png`, sprites 4–7: a hooded robe to the floor under a mantle), for the scale and the stance only (D-172).

| Sombra frame | Base sprite | Why |
|---|---|---|
| idle | Tyrin 4 (standing square in the robe, the arms under the mantle) | A caster standing still. Her near arm is drawn new, holding the staff. |
| attack (key): Magic Missile | Tyrin 7 (leaning in, both arms thrust forward, the cloak swept back) | The two-handed forward thrust carries the staff pointed at the enemy, the darts loosed from its orb. No lunge, no blade. |
| cast: Protective Ward, Lightning Storm, Aegis | Tyrin 6 (both arms raised) | A spell raised: the near arm lifts the staff high, the far arm is up with the paw open. |

**Why Tyrin's sorcerer row:** she's a traditional evocation and abjuration caster (D-461), so she needs a robed spellcaster's body, not the thief's. Kazin's mage row is Rooker's base, and Tyrin's mage row is the same body under another palette, so neither is used. The sorcerer row is a different body (hooded, a mantle on the shoulders, the robe to the floor) that no hero stands on. Kazin's sheet carries the same row, also unused. Its mantle becomes her gold-trimmed mantle and its long robe her robe, which is her silhouette in the user's art. The other choice, Taya, is a slender priestess in long sleeves and a sash, with four frames and no forward cast for Magic Missile.

**Kept from the base:** the stance (standing square, the lean into the forward thrust, the arms raised), the robe's length, the mantle on the shoulders, and the proportions.

**Drawn from the user's art** (the painting and the four map views in `Archive/.../Art Assets/`) **and her approved map sprites** (`../art-map/npc_sombra.py`, D-155):
- **Palette:** 14 colours on the Mega Drive's 8 levels. The fur is a cool slate-black in three tones plus a pale crest: the grey highlights and the pale muzzle. The robe is a neutral charcoal lit warm, in three tones. Gold in two tones is her eyes, every trim and the orb. White is the orb's light, the whiskers and the darts' heads. Leather in two tones is the satchel, its strap and the staff's wood. The red is the book and her ears' insides. Only the ink is shared with the base.
- **Head:** a black cat's head from behind, a hand-drawn patch. Two upright ears, the near one with a sliver of its red inside, an ink line where they meet the skull. The crown and the front of the skull catch the grey light, and the fur deepens toward the nape. At the front, the cheek's sliver: the gold corner of her eye, the pale muzzle and white whiskers. It replaces Tyrin's hood.
- **Cowl:** her hood down, a hand-drawn patch. A roll of charcoal on her upper back, its gold rim dipping behind the nape (her map sprite's gold collar).
- **Mantle:** the base's cloth is flat-filled and its trim and inner lines are removed. It's lit along its top, with creases fanning from the neck. My own edge has a gold trim and an ink line under it: a V dipping at the centre of her back at idle and in the cast, and sweeping back in the attack.
- **Robe:** charcoal, flat-filled with the base's lines removed. It's lit on the left, with the gold front trim down its leading edge (the robe's opening seen at the turn, as on her map sprite) and the far side in shadow, dithered over a narrow band. It has my own folds and a gold hem. Her black paws peek out where Tyrin's shoes were.
- **Satchel and strap (idle):** the satchel at her far hip, with the red book's top showing and a gold buckle. The leather strap runs across her back from under the mantle.
- **Tail:** black fur lit on its upper edge, curling up from under the hem behind her (laid behind the robe).
- **Staff:** the wooden shaft (the leather tones, 2 px, lit on one side), a gold ferrule and band, and the gold orb glowing in its gold socket (white light in its upper left). It's as tall as she is, the orb at her head's height when planted, as in the painting.
- **Idle:** the staff planted upright in her near paw, the sleeve with its gold cuff. The game mirrors the frame, so this is her right hand, as in the user's art.
- **Attack (Magic Missile):** she leans into the thrust, the staff held forward in both paws with the orb leading. The near arm is a hand-drawn patch: the sleeve lit along its top, an elbow crease, the gold cuff with its cloth hanging below the wrist. Three darts of force fly from the orb at the enemy, each with a white-hot head, a gold body and a fading tail.
- **Cast (Ward, Lightning Storm, Aegis):** the near arm lifts the staff high, the sleeve slipped back to the cuff and her black-furred forearm bare. The orb blazes with short rays and sparks. The far arm is raised straight up, the paw open, with motes of light.
- **Shadow:** new.

**Where it departs from the user's art:**
- The fur is a dark slate-black, not pure black. That's her guest look's lift (`GUEST_PAL`), so her head parts from the ink outline at 1x.
- The robe is the approved map sprite's lighter charcoal (a neutral grey lit warm), not the painting's near-black, so the cat and the robe part.
- The darts are gold and white, the orb's own light. The user's art doesn't show the spell.
- From behind, only a sliver of her face shows (grammar §7).
- The scroll in the painting isn't drawn. The approved map sprite has none either.

**Measured** (`python3 -I measure.py sombra`):

| Frame | Silhouette IoU vs base | Ink IoU vs base |
|---|---|---|
| idle (Tyrin 4) | 0.63 | 0.14 |
| attack (Tyrin 7) | 0.64 | 0.12 |
| cast (Tyrin 6) | 0.64 | 0.13 |

- **All three** are inside the range for an SF2 character's closest other character in a similar pose (attack frames: silhouette 0.46–0.64, max 0.67; ink 0.11–0.16, max 0.18). `study.py` lists Kazin's sorcerer row but not Tyrin's (the same body), so measure.py reads the idle against the attack range too. It's also inside the idle range (0.59–0.84, 0.15–0.27).
- **Her own robe (the D-103 overlap fix, built in):**
  - **Idle:** an A-line, the back flaring 3 px and the front 2 px toward the hem, with my own mantle edge where the base's trim was. It was 0.65 and 0.27.
  - **Cast:** the robe 3 columns slimmer below the mantle, its back flare cut so it falls straight, the front flaring 3 px, and the body leaning 4 px toward the enemy. It was 0.67 and 0.27.
  - **Attack:** the cloak's sweep is cut (hers is a mantle, not a cape), and her back slopes from the nape to the hip.
- **Edge ink:** 94.7–98.3%, under SF2's 99.4%. The whiskers, the darts' tails and the cast's sparks are unringed light on the edge.
- **Ink share:** 25.5–30%, near SF2's p10: broad cloth.
- **Cluster:** 4.8–5.2 px, over SF2's p90 (3.0) and inside its maximum (5.8): the robe and the fur are broad.
- **Height:** 64–87; the cast's is with the orb overhead.

## Provenance: Lady Rowena, guest look, pass 1 (D-103)

**Base:** Shining Force II, Lemon (`art-reference/sf2/full/lemon.png`, the red knight; Jaha's baron row is the same body). Her map sprite stands on Lemon too (r0).

| Rowena frame | Base sprite |
|---|---|
| idle | Lemon 0 (the knight's stance, the shield held forward) |
| attack (key) | Lemon 3 (the windup, the near arm swung back behind her) |
| cast | Lemon 0's body, the far arm redrawn raised |

**Why Lemon:** it's her map sprite's base, a lean armoured knight with a long panel behind (her cape). Bowie is Azrael's base, and Jaha's baron is the same body as Lemon.

**Kept from the base:** the stance and the windup, the lean armoured build, the long panel behind her (now her cape) and the panel hanging between the legs in the windup (now her tabard).

**Repainted or drawn new:**
- **Palette:** 14 colours after her guest map sprite, on the Mega Drive's 8 levels: four plate greys, three purples, two golds, two skins, two navies. Only the ink is shared with the base.
- **Head:** drawn new. Navy locs drawn as strands running up to a tie at the crown (each lit on its crest, parted by ink), gathered in two gold cuffs into a high tail that rises and falls back over her near shoulder. Her nape shows in deep brown skin under the hairline, with a pointed ear and a cheek sliver at the front. It replaces Lemon's red hood and helmet.
- **The shield is gone,** which changes the front of the silhouette most. At idle her far arm (a code-drawn plate arm with a couter) brings both hands to the hilt before her, the blade's point raised toward the enemy. In the attack that arm reaches forward with the gauntlet open to ward.
- **Plate:** the red armour and the leather limbs become silver plate, flat-filled with the base's inner lines removed and redrawn in lames (an ink line every 6–7 rows, the row under it catching the light, a ridge seam on alternate lames), lit on the left.
- **Cape and tabard:** imperial purple, flat-filled, with folds falling from the shoulders and bending outward as they fall, and a gold hem. The Lawbearer's gold scales sit on the cape's back at idle.
- **Sword:** a longsword, code-drawn: a broad blade with a white edge and a fuller line, a gold crossguard and grip. On guard at idle, raised high behind her in the attack, lowered at her side in the cast.
- **Cast (cure wounds):** the far hand raised and open with the Lawbearer's gold light in it.
- **Shadow:** new (2 rows in the attack).

**Measured** (`python3 -I measure.py rowena`):

| Frame | Silhouette IoU vs base | Ink IoU vs base |
|---|---|---|
| idle (Lemon 0) | 0.65 | 0.24 |
| attack (Lemon 3) | 0.58 | 0.14 |
| cast (Lemon 0) | 0.55 | 0.19 |

- **Idle and cast:** inside the range for an SF2 character's closest other character in a similar pose (the cast's silhouette sits under it, further from the base: the raised arm).
- **The attack's own pose (the D-103 overlap fix, built in from the start):** the front foot 3 px forward, the back foot 4 px back, the body leaning 7 px into the cut, and a shallow new shadow. Before it, the attack sat at 0.62 and 0.22.
- **Ink share:** 28–32%, near SF2's p10: broad plate. **Cluster:** 3.3–3.4 px, over SF2's p90.


## Vicas, pass 2 (the user: "the hands come out of the wrong direction of the shoulders")

Pass 1's arms had no shoulder-elbow-fist line: the punch fist sat at the snout's tip, the rear fist read as part of the crest, and the idle guard was swallowed by the robe. Pass 2 draws the whole upper body new, on joints that follow Gerhalt's arm layout. Only the legs keep the base's outline.

- **Arms:** each is a robe sleeve from the shoulder to the elbow (its own shape, with a rolled cuff), a bandaged forearm, and a clawed fist with a bandaged wrist. Each is laid with its own ink ring.
  - **Idle:** the raised two-fist monk guard. Both forearms rise out of the sleeves to fists at chin height. The far forearm crosses in front.
  - **Attack:** the punching arm runs from the near shoulder under the snout, and its fist is the furthest point forward. The rear fist is cocked high behind the head, right of the horns, and its arm's root is covered by the torso.
- **Head:** a shorter, defined snout (brow ridge, nostril, mouth line, pale jaw) and a 2×2 orange eye that reads at 1x.
- **Robe:** the wrap robe drawn over a broad frame, its shoulders lit on their top rows. My own folds, the rope belt, and the satchel on its strap. The sleeves are separate shapes.
- **Frames:** idle and attack only. Melee heroes have no cast.

**Joints** (`python3 -I joints.py vicas`): every arm and leg is connected, 100% of each line on the figure.

| Frame | Near arm: shoulder, elbow, fist | Far arm: shoulder, elbow, fist |
|---|---|---|
| idle | (51,40), (49,53), (43,42) | (73,40), (73,53), (59,43) |
| attack | (44,47), (33,49), (19,50) | (61,44), (69,40), (72,28) |

**Measured:**
- idle against Gerhalt 0: silhouette 0.66, ink 0.21
- attack against Gerhalt 3: silhouette 0.54, ink 0.14

Both are inside the range for an SF2 character's closest other character in a similar pose.

## Vicas, pass 3, on Zynk (the user: "it's based off of gerhalt. but its backwards. it shows his arms on his back, and he punches with the wrong hand", then "Zynk might be a better/easyer comp")

**Base:** Shining Force II's Zynk (`art-reference/sf2/full/zynk.png`): the idle on his standing frame (sprite 0), the attack on his punch (sprite 4, row 3's second frame). Gerhalt is set aside.

**Handedness:** drawn facing left like Zynk and mirrored by `export.py`, so the game shows Vicas facing right, turned toward us. Zynk punches with the arm nearest us, his left; mirrored, the arm nearest us is Vicas's right, so the exported attack punches with his **right** hand (the arm laid in front of the torso, thrown out to the right) and keeps his left back at the hip. Checked on the exported frame.

**Kept from Zynk:** the stance, the arms' layout (idle: one fist raised beside the head, the other ready in front; attack: one arm out at full stretch, the other back), the legs' outline, and the ragged cloak's fall, recoloured as Vicas's olive robe. **One change:** Zynk's fist flies out on a cable; Vicas's punch is a normal arm at full stretch with a bandaged fist.

**Drawn new on it:** the dragon head (`head2`, unchanged), the olive sleeves, bandaged forearms and clawed fists, the rope belt with its knot in front, the satchel and its strap, the pale throat in the collar's V, and the legs and feet flat-filled and repainted as green scales with pale claws (Zynk's wraps and metal gone). Palette unchanged. The design has no tail; none is drawn.

**Sheet:** `python3 -I present_vicas.py` writes `.snaps/art/battle/vicas-battle-pass3.png`: Vicas as exported, Zynk mirrored, Lyra, at 3x and 1x. `export.py` reads the SF2 sheets for every hero's underpainting, so from a worktree set `sheets.REF` to the main checkout's `art-reference/sf2/full` first.

## Lyra, pass 2 (the user: "She carries a mace. It should look like a sword in her hand but with a circular bit.")

The sun morningstar on a long pole read as a staff, and her hands read as squares. Pass 2 redraws her weapon, hands and weapon arm in all three frames. Everything else is unchanged: the bob, ear, pauldron, mail, surcoat, sun and boots.

- **The mace,** a code-drawn part, held like a sword:
  - a 2×2 gold pommel below the fist, the wrapped grip inside it, and a 4 px gold collar just above it
  - a straight haft 2 px wide (brown with a lit gold edge), vertical or at a clean 1:2 slope, drawn after any pose change so it never bends
  - a round gold head 9 px across, lit top-left and shaded bottom-right, with a small sun at its centre and no spikes
- **Length:** 24 px from the collar to the head's far edge, about 33 px for the whole weapon. Bowie's sword (hilt and blade) in his attack frames measures about 32 (`sheets.py`: Bowie 9 minus Bowie 3).
- **The sword hand,** built the way SF2 builds one (studied on Bowie's sword frames, construction only): the back of the hand toward us, the thumb over the grip, knuckle highlights with the finger lines running in from the knuckle side, and the gold cuff at the wrist. The grip shows above and below. There's an upright version (idle, cast) and a level one (attack).
- **The arm:** a mail upper arm, a mail elbow cop at the bend and a gold vambrace on the forearm, each outlined apart.
- **The frames:**
  - **Idle:** in guard, the fist at the waist, the head up and forward of her.
  - **Attack:** the arm extends from the shoulder and the mace continues its line like a blade, the round head leading. Also, a leftover scrap of the base's boot under the back thigh is removed.
  - **Cast:** raised high like a sword to the sky, in one line from the shoulder, with a soft dotted halo round the head (no rays).

**Joints** (`python3 -I joints.py lyra`): every arm and leg is connected (91–100% of each line on the figure). The far arm is hidden behind her body in all three frames, as in the base.

| Frame | Near arm: shoulder, elbow, fist |
|---|---|
| idle | (53,43), (50,52), (42,54) |
| attack | (46,45), (38,49), (28,53) |
| cast | (53,43), (50,37), (46,30) |

**Measured:**
- idle against Sarah 8: silhouette 0.65, ink 0.22
- attack against Sarah 12: silhouette 0.47, ink 0.12
- cast against Sarah 8: silhouette 0.65, ink 0.23

All are inside the range for an SF2 character's closest other character in a similar pose. `measure.py` now compares each frame with the range for its base frame's kind, so a cast drawn on an idle body is checked against idle frames.

## Q-30: Chapter 1's monsters redrawn to the user's own designs (D-103)

The earlier pass 1 monsters (removed; git keeps them) were original designs made with `mkit.py`'s generated shading (volumes rounded by their distance to their own edge), the method `portrait-grammar.md` section 10 now rules out. These are redrawn to the user's own sprites from the original game (`Archive/Ishetar Web Game/Art Assets/Monster Sprites/<name> *.png`, read only), facing right as SF2's enemies stand, on an SF2 enemy's own battle frames for pose and proportion. New files (`ch1_<id>.py`); the pass 1 files and the exported `*-battle.json` are untouched, and nothing is wired in until the user approves.

**The method** (`ch1_kit.py`): every mass is a polygon or an ellipse whose points are chosen by hand, filled flat in one tone; every lump is placed one by one (its lit cap, the shade band over its lower rim, an ink seam along that rim; a later lump cuts an earlier one); faces, hands and claws are keyed patches drawn by hand; parts in front are their own layer with their own ink ring; the silhouette gets SF2's 1 px outline and the drop shadow. Nothing is shaded by formula or filled with texture.

**Sheets:** `.snaps/art/battle/ch1-<id>-battle.png` (`python3 -I ch1_present.py <id>`): our idle and attack at 3x and 1x, the SF2 base's battle frames, the user's four views, and `measure.py`'s table with the base overlap (`BASE_FRAMES`). A redraw's passes go side by side on `ch1-<id>-battle-<pass>.png` (`python3 -I ch1_present.py lemure-B`, the passes listed in `PASSES`).

**The user's concept art leads; the SF2 base gives only the scale and the stance** (`battle-sprite-grammar.md`, Method).

| Monster | File | Base (SF2 battle frames) | Silhouette / ink IoU | Colours |
|---|---|---|---|---|
| Lemure, pass B | `ch1_lemure.py` | the mud man, idle 0 and attack 4 (scale and stance only) | 0.53 / 0.05, 0.66 / 0.08 | 7 |

### Lemure, pass B (`ch1_lemure.py`)

The user on pass 1: "it's over indexing on the golem and not going after the concept art enough. That's what's making it lose the hands." Pass B is drawn from the user's East view; the mud man gives only the height and the stance (heaped low at idle, lunging in the attack).

- **Design source:** `Lemure East.png`: a melting mound of muted tan-brown flesh (the palette sampled from it), no neck, a tall sagging dome of a head, a sad face (hollow eyes slanting down at their outer corners, a frowning crescent of a mouth whose horns hang, sagging jowls), a hump of a shoulder, and the big hands.
- **Drawn by hand:** the silhouette's points (the dome, the notch at the hump, the sagging back, the base pooling out in lobes); the lit and shaded masses as hand-placed shapes; twelve flat, uneven lumps seamed in shade, drooping folds and drips; the face patch (19 x 25); the hands as keyed patches in their own layers. **Idle:** the near arm grows out of the shoulder without a seam (its ink ring starts below it, `inked()`) and its hand hangs heavy in front of the belly, four parted fingers hooked into claws; the far hand reaches forward, hooked. **Attack:** the idle's own shapes moved by hand (`lean()`); the frown falls open, its horns still hanging; the near arm swings across the chest and its hand opens in a fan of four clawed fingers toward the heroes; the far hand reaches beneath it.
- **Measured:** 7 colours, 13% ink, 17-18 px clusters: broader and flatter than SF2 (28-44%, 1.6-3.0) and than the user's own cobbled texture. Width 86 / 88 px, at the references' top. The attack's silhouette overlap with mud man 4 is 0.66, under the 0.67 maximum between two different SF2 characters, so near the edge.

## The training dummies, pass 1: the front-facing design only (`training_dummy.py`; D-059)

The training arena's wooden dummies: one body, three props (`training-dummy-sword` swings its sword, `-bow` shoots, `-hat` casts the Ogre Shaman's spells). One standing frame per prop, straight on, as the approved map sprite's down A is; the attack-scene frames will turn it to face the heroes once the user approves the design. Not exported, not wired. Sheet: `.snaps/art/battle/training-dummy-front-battle-pass1.png`.

- **Design source:** the approved map sprite (`tools/art-map/mon_training_dummy.py`). The user has no concept art for the dummy. Its 14 colours are used unchanged.
- **Scale and stance only (D-172):** SF2's Death Archer (battle frame 0: a slim figure about 53 px tall on skinny legs) for the body's height, its narrow frame and its legs; the Zombie (battle frame 0, about 56 px, its arms held stiffly out) for the arms. The body stands 55 px from the sack's top to the soles, about 80% of Lyra's 68.
- **Drawn by hand** (`ch1_kit.py`'s method, as the ogres): the burlap sack lit on its upper left, its stitched seam down the right, folds rising from the gathered neck and a few threads of weave; the cord and its knot with two hanging ends; the straw trunk in bundles parted by ink, each lit on its crest, bound at the waist, its stalks splaying below; the crossbar behind the trunk with its grain, a tuft of straw bound to each end; the skinny legs with a peg through each knee and little feet. Props: a steel sword with a fuller held straight up in a straw fist, a wooden crossguard and pommel; a wooden bow bowing out with a pale string, its grip in the other fist; the violet hat's cone bent over and drooping to the viewer's left over a broad brim, with creases. The shared white glints on the straw's crests, the bar and the hat.
- **Measured:** 10–13 colours (SF2's p10 is 12: this is the map sprite's palette), ink 32–36%, clusters 3.9–4.6 px (over SF2's p90 of 3.0, inside its range: the sack, the bar and the blade are long smooth materials), height 55–77 with the props, width 74–76 with the arms out (at SF2's p90). Overlap with the Death Archer 0.34–0.42 / ink 0.15–0.18 and the Zombie 0.39–0.49 / 0.13–0.15: an original design, as far from either as two different SF2 characters.

### Pass 2: the attack poses (the user approved the design)

The idle is the approved straight-on front, unchanged (a dummy on a post doesn't turn; it's symmetric, so the export's mirror is fine). One attack pose per prop, drawn facing right as the ogres are: the body tips from its feet as one piece (`bgrid.lean`) and its crossbar is laid anew as one straight bar at the pose's tilt, so the motion stays stiff and springy. **Sword (the swing, on Bowie's pattern; the user rejected the backward swing, then the single stab: "it should be super easy to copy the basic pattern from Bowie or Lemon"):** drawn facing left and exported unmirrored (`FACES_LEFT`), so the approved front's sword hand is on the heroes' side. Bowie's sword row (sprites 5–10) faces left as the game's monsters do, so his swing applies as it stands. Two poses: `attack0`, the wind-up (it rocks back, the sword arm swings round behind it on its post, the sword raised up and back over its shoulder, the other end of the bar coming round in front), and `attack1`/`attack2`, the slash (it tips toward the heroes, the sword arm swings round in front, the blade down and forward at them, ending low in front). `export.py` uses a pose named for an engine frame for that frame (`attack0`); every other file is unchanged. Sheet: `python3 -I present_dummy.py sword` (beside Bowie's row). **Bow:** rocks back, the bow raised on the tipped bar, the string drawn into a V with an arrow on it. **Hat:** rocks back, the bar flexing up so the straw hands rise and flare, the hat's tip flung back, sparks at the hands (the export uses this pose for cast too). `export.py` writes `training-dummy-sword-battle.json`, `-bow` and `-hat` (the bare body isn't exported); every other battle file is unchanged. Sheet: `python3 -I present_dummy.py poses` writes `.snaps/art/battle/training-dummy-battle-pass2.png`. `export.py` reads the SF2 sheets for the heroes' underpainting, so from a worktree set `sheets.REF` to the main checkout's `art-reference/sf2/full` first.

## Chapter 2's enemies, first drafts (D-364 to D-378; approved by default, D-379)

No concept art of the user's exists for these twelve (`Archive/.../Monster Sprites/` holds Chapter 1's only), so each is drawn from its own **approved map sprite** (`../art-map/mon_<id>.py`: the same build, colours, gear and silhouette, snapped to the Mega Drive's 8 levels), and an SF2 enemy's battle frames give only the scale and the stance (D-172). The method is `ch1_kit.py`'s, with `ch2_kit.py`'s helpers: hand-placed polygons filled flat, hand-placed lumps and keyed patches, bones as hand-drawn strokes between joints chosen by hand, each part laid with its own ink ring, SF2's outline and the drop shadow. Idle and attack only, as Chapter 1's monsters (the export shows the attack for the cast). `export.py` writes them from `CH2_MONSTERS`.

**Sheets:** `python3 -I ch2_kit.py <id>` writes `.snaps/art/battle/ch2-<id>-battle.png`: ours at 3x, at 1x and mirrored as the game shows it, the map sprite it's drawn from, the SF2 base's frames, and `measure.py`'s table with the base overlap.

| Enemy | File | Base (scale and stance) | Silhouette / ink IoU (idle, attack) | Colours |
|---|---|---|---|---|
| Skeleton Soldier | `ch2_skeleton_soldier.py` | the skeleton, 0 and 4 | 0.42 / 0.11, 0.38 / 0.10 | 14 |
| Skeleton Archer | `ch2_skeleton_archer.py` | the death archer, 0 and 3 | 0.25 / 0.10, 0.26 / 0.09 | 14 |
| Zombie | `ch2_zombie.py` | the zombie, 0 and 3 | 0.34 / 0.11, 0.37 / 0.15 | 14 |
| Restless Spirit | `ch2_restless_spirit.py` | the dark smoke, 0 and 4 (as Chapter 1's divine wisp) | 0.37 / 0.00, 0.31 / 0.00 | 7 |
| Mocking Reflection | `ch2_mocking_reflection.py` | the witch, 0 and 1 | 0.36 / 0.10, 0.35 / 0.07 | 7 |
| Wraith | `ch2_wraith.py` | the reaper, 0 and 4 (no scythe) | 0.45 / 0.08, 0.48 / 0.07 | 9 |
| Ghoul | `ch2_ghoul.py` | the zombie, 0 and 3 | 0.32 / 0.10, 0.38 / 0.16 | 11 |
| Ghast | `ch2_ghast.py` | the zombie, 0 and 3 | 0.30 / 0.10, 0.29 / 0.16 | 13 |
| Burning Lieutenant (`lieutenant`) | `ch2_lieutenant.py` | the skeleton, 0 and 4 | 0.29 / 0.10, 0.31 / 0.10 | 12 |
| Shieldbearer | `ch2_shieldbearer.py` | the skeleton, 0 and 4 | 0.48 / 0.12, 0.37 / 0.12 | 15 |
| Torchbearer | `ch2_torchbearer.py` | the skeleton, 0 and 4 | 0.43 / 0.11, 0.34 / 0.12 | 14 |
| Erinyes | `ch2_erinyes.py` | the harpy queen, 0 and 3 | 0.34 / 0.09, 0.40 / 0.09 | 14 |

- **Skeleton Soldier:** the dented kettle helm, the ember eyes, rusted mail to mid-thigh (rows of rings, rust blooms), the plank shield and the sword. Idle square, the sword up and the shield forward; the attack lunges into a forward cut, the blade driven down at the heroes, the shield swung back, the jaw dropped. Its `helm()`, `skull()`, `torso()`, `leg()` and `arm()` are the shared body for the archer, shieldbearer, torchbearer and Lieutenant. Measured: ink share 28–30% (near SF2's p10) and clusters 3.8–4.7 px (over p90), broad like Chapter 1's monsters.
- **Skeleton Archer:** on the soldier's skull, arms and legs (imported): the peaked crimson hood, the ragged mantle, the leather jerkin open on the ribs (the spine and ribs drawn by hand), the quiver with crimson fletching behind the near shoulder, the longbow. Idle with the bow lowered in the far hand and an arrow ready in the near; the attack braces wide, the far arm straight at the heroes and the string drawn to the jaw. Ink share 33–34%; clusters 3.7–4.7 px.
- **Zombie:** the hulk in dusky mauve flesh with rot, the soldier's helm (imported) and his mail torn open on the belly, ember eyes under the brim, bared teeth, the broken haft and the great fist. Idle hunched with the haft on its shoulder; the attack lurches in, the head thrust out with the jaw gaping, both fists bringing the haft down at the heroes. Creases and muscle breaks in ink. Clusters 7–8 px (broad flesh), ink share 27%.
- **Restless Spirit:** the soldier's ghost in spectral mint: the helm's silhouette (the soldier's DOME and BRIM points in the ghost's tones), a gaunt wailing face with pinpoint eyes, a glow at the heart, faint ghost-mail, no legs but wisps. Idle hovering with the spark held up; the attack surges forward, the hand thrust at the heroes and a bolt bursting from the palm, the wisps streaming back. Translucency faked as on the map sprite: the tail's outline softened to deep teal from row 64 down (edge ink 74–77%, by design) and checkered tips. 7 colours (SF2's smokes have 5–6).
- **Mocking Reflection:** a person in silvered water in the Pool's tones: a wave breaking back off the crown for hair, a sly face (slanted brows, eyes slid toward the heroes, a lopsided grin), wavy sheen across the torso, a column of water twisting down into a ripple ring. Idle in the mocking pose, a hand on its hip and a finger wagging; the attack flings both arms up to cast, laughing, drops flying off it. 7 colours (the water is broad and few-toned, as on the map); clusters 8–9 px.
- **Wraith:** a hooded cloak in dusk violet, a void in the hood with two cold eyes, pale clawed hands with white claw tips, the hem torn into long tatters that hang clear of the ground; folds drawn the SF2 way (an ink crease between the mid and the shade). Idle looming with the claws spread at its sides; the attack sweeps in low, the near claw raking at the heroes, the cloak dragged back, the eyes flaring. Ink share 23%, clusters 9–12 px (a broad cloak).
- **Ghoul:** the gaunt grave-green corpse of the map sprite's pass 2: up on its haunches, the ribs and creases in ink, a heavy brow over yellow eyes, the mouth gaping on two rows of teeth, the long pink tongue, Kareth's crimson rag in tatters, long white talons. Idle crouched to spring, the claws raised either side of its head and the tongue lolling down its chest; the attack lunges low, the back leg driving, and the tongue lashes straight out at the heroes (Paralyzing Tongue), the near claw reaching under it. It can still read as cheering at idle, like the map sprite. Clusters 7 px.
- **Ghast:** the map sprite's pass 2 upright: a rusted mail coif over the head and shoulders (rows of rings, a rust bloom), the face's opening with ember eyes and an open maw of fangs, bruised violet skin, Kareth's crimson cloak torn at the knees, the soldiers' mail under it (`ch2_skeleton_soldier.torso`, imported), clawed hands and feet. Idle standing heavy, both claws hanging at its knees; the attack lunges, the coifed head driven forward with the jaws gaping wide (Bite), both claws reaching to seize, the cloak dragged back. The coif reads as a broad grey mass at 1x.
- **Burning Lieutenant:** on the soldier's bones (imported), from the map sprite's pass 2: the bronze legionnaire's helm (bowl, neck guard, cheek guard, brow band) with the crimson transverse crest, fire licking up behind it, the ribcage with the fire glowing between the ribs (Rekindle), bronze pauldrons, the crimson sash and skirt of strips, bronze greaves, the burning sword (a yellow blade with a white-hot edge, flames off its back) and the small flame sphere. Idle with the sword up and the sphere held out on the far hand; the attack is the soldier's lunging cut, the sphere swung back trailing fire. 85–89 px tall with the flames (SF2's tallest reach 92).
- **Shieldbearer:** the soldier (helm, skull, mail, arms and legs imported) behind the great heater shield in Kareth's crimson, laid in inked parts as SF2 parts its pieces: the iron rim, the crimson field (lit upper left, dark low right, gouged), the iron cross of bands and the boss; a nick in the rim. Idle square behind it, the skull peering over its top and the near fist on its rim; the attack is the soldier's lunge with the shield turned on its edge (its thickness showing) and driven into the heroes (Slam). No sword. 15 colours, SF2's most.
- **Torchbearer:** the soldier (imported) with a pitch-wrapped torch of the rust's wood, its flame in the Lieutenant's fire colours (a red edge, the ember, the yellow core, placed by hand as tongues); the other hand empty. Idle with the torch raised high above the brim; the attack is the soldier's lunge with the torch thrust level at the heroes, its flame blown ahead and a gout of fire spat beyond it (Fire Spit). No sword, no shield.
- **Erinyes:** fight 5's boss, from the map sprite: crimson skin and yellow eyes, dark hair falling behind the face under the gold circlet, horns swept back from the brow, black iron armour (a ridged cuirass trimmed in gold, gold pauldrons and belt, tassets edged in gold, greaves with gold knees), broad grey feathered wings (a lit leading edge, coverts, the long feathers parted in ink), the sword and the gilded bow. Idle hovering with the wings spread in a V, the sword raised and the bow upright at her side; the attack dives in with the wings swept up and back, the sword cutting down at the heroes, the bow drawn back, the legs trailing, the eyes flaring. 84–88 px tall and 78–87 wide with the wings (SF2's winged sprites reach 93), the largest of the twelve, as a boss.
