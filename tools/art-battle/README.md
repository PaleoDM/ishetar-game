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
| `mkit.py` | The monsters' toolkit (original designs, no base): shaded volumes lit from above on their own crests, lumps creased where they meet, tapered limbs, bat wings, lit spikes, sparkles, parts laid with their own ink ring; `peek` writes a 3x scratch view beside the SF2 enemy. |
| `lemure.py`, `imp.py`, ... | Each monster's frames (idle, attack, and cast for the casters), facing right. Same command line as the heroes. |
| `hound.py` | The hounds' shared quadruped (legs with clawed paws, torso volumes, neck, tufts) and `scale_pose`, which shrinks a pose's body toward the feet line while the heads keep their size. |
| `present_mon.py` | A monster's review sheet: `python3 -I present_mon.py imp` writes `.snaps/art/battle/mon-imp-battle-pass1.png` (outside git), the frames beside an SF2 enemy for size, the approved map sprite, and the measure table. |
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

## Provenance: Sombra, guest look, pass 1 (D-103)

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


## The monsters (Chapter 1): original designs (D-103)

**Frame:** 96×96, **facing right** toward the heroes, front three-quarters, as Shining Force II's enemies stand (`art-reference/sf2/enemies/`). The feet, or a flier's detached shadow, end on row 91. The engine's comment in `src/art/keys.ts` says monsters face left; these face right as SF2's do, the mirror of the heroes (a mirror is one line).

**The method:** no base sprite. Each monster is built after its approved 24×24 map sprite (its colours, shapes and identity) from shaded volumes in `mkit.py`: each volume is rounded by its distance to its own edge and lit from above on its own crest, banded on a 4–6 tone ramp that starts at the ink, dithered at the band edges, and laid as its own part with a 1 px ink ring. Faces, claws, creases and effects are drawn by hand on top. Each palette is on the Mega Drive's 8 levels.

**The check:** `measure.py` compares each frame with the SF2 enemy shown beside it for size (`REF_FRAMES`). That enemy is a size reference, not a base: nothing is laid in from it.

### Lemure, pass 1

**Map sprite:** `tools/art-map/mon_lemure.py`. **Size reference:** SF2's mud man (idle 0, attack 3), the nearest heap.

- **Palette:** 9 colours: flesh in five steps from a lit orange crest to a cooling dark red, the glow and its orange edge, and the hottest flesh as the highlight.
- **Body:** one bell of flesh, head and body in one, widening as it melts into a wide puddle with a bumpy rim. On it: the head's dome sagging toward the heroes, a fold slumping at the back, the gut, rolls settling at the base, each lit on its own crest and creased where it meets the mass. Pocks (a pit with its lit lip), drips, and jagged cracks of glow with white-hot cores.
- **Face:** a lit brow over two eye pits (the far one narrower), a hot glint deep in each, and a drooping mouth.
- **Arms:** stubs: the near one hangs over the gut, the far one pokes out at the front.
- **Attack (lemure-fist):** the upper mass slumps 12 px toward the heroes while the base stays put; the near stub is thrown forward as a fist with creased knuckles and a drip hanging under it; the far stub trails behind.

**Measured** (`python3 -I measure.py lemure`): against the mud man, silhouette 0.66 and 0.65, ink 0.09 and 0.07: the shape of a heap is shared, the drawing isn't. Ink share 19%, under SF2's p10 (28%), and the cluster 4.7 px, over its p90 (3.0): broad flesh with few inner lines.

### Imp, pass 1

**Map sprite:** `tools/art-map/mon_imp.py`. **Size reference:** SF2's lesser demon (idle 0, attack 2), a winged devil.

- **Palette:** 12 colours: devil red in four steps, the membrane in two, yellow eyes, bone in three, and the fire's orange. The eyes' yellow is the fire's body and the bone's highlight is its core.
- **Body:** small: a round red head with a pointed ear and two swept-back bone horns, a scowl over two yellow eyes (the far one at the face's front edge), a snub snout and a fanged grin; a narrow chest over a pot belly; thin clawed arms and dangling legs; a tail with a barbed bone stinger. It hovers over a small detached shadow.
- **Wings:** bat wings (`mkit.bat_wing`): an arm bone to the wrist, finger bones fanning to the tips, the membrane scalloped between them with stretch folds, the near wing larger.
- **Attack (imp-sting):** a dive: the body pitched forward, the claws out, the legs trailing, the wings swept back, the tail whipped up over its back to drive the stinger down at the heroes.
- **Cast (fire spit):** reared on raised wings, the head thrust forward with the jaws wide (fangs and the glow inside), a ball of fire with tongues trailing back, and sparks.

**Measured** (`python3 -I measure.py imp`): against the lesser demon, silhouette 0.21–0.30, ink 0.08–0.09. Cluster 3.8–4.3 px, over SF2's p90: the membranes are broad.

### Spined devil, pass 1

**Map sprite:** `tools/art-map/mon_spined_devil.py`. **Size reference:** SF2's gargoyle (sprite 3).

- **Kept apart from the imp:** the imp flies, small, on wide bat wings over a detached shadow, its horns swept back. The spined devil stands on the ground, hunched and long-armed on digitigrade legs, a fan of quills rising behind it into a spiked crown, its horns hooked forward, in a bruised purple-red.
- **Palette:** 9 colours: the hide in four steps, yellow eyes, bone in three (the quills, horns, fangs and claws).
- **Quills:** eleven bone quills radiating from a root on its back, the longest in the middle, each lit on its upper edge with a dark band near the root and its own ink ring; more on the forearms and a tuft on the tail's tip.
- **Head:** a heavy brow, a long jutting jaw with a row of fangs, yellow eyes, a frill of short spines at the jowl.
- **Attack (spined-devil-volley):** a lunge, the near arm flung forward at the heroes, the mantle flared upright, the jaws open, three quills in flight with streaks behind them. One frame serves the claw too.

**Measured** (`python3 -I measure.py spined_devil`): against the gargoyle, silhouette 0.51 and 0.47, ink 0.13 and 0.12. Ink share 45–49%, at SF2's top: every quill has its own ring.

### Death dog, pass 1

**Map sprite:** `tools/art-map/mon_death_dog.py` (on the hellhound's walking body). **Size reference:** SF2's hell hound (idle 0, attack 2).

- **The shared body:** `hound.py`, as the two map sprites share one. The pose tables are drawn at 0.8 (`SCALE`) toward the feet line with the heads at full size, so the heads stay large on the body as SF2's beasts' are.
- **Palette:** 10 colours: dun fur in four steps, red eyes, pink gums, green drool in two, bone for the fangs, claws and the ribs' light.
- **Body:** lean and rangy: a deep chest with the ribs showing (curved ink lines with a bone light above each), a tucked waist, the haunch, sores, ragged tufts standing off the back, the neck and the tail.
- **Heads:** two on one thick neck, the second higher and further back (as on the map sprite): a long lupine skull and upper jaw, the lower jaw dropped on pink gums and a dark throat, fangs top and bottom, a torn ear laid back, a red eye under a brow, green drool hanging from the jaw. The far head is a step darker.
- **Attack (death-dog-bite):** the pounce: the forelegs reaching, the hind legs thrown back, both heads lunging with the jaws wide.

### Hellhound, pass 1

**Map sprite:** `tools/art-map/mon_hellhound.py`. **Size reference:** SF2's hell hound (idle 0, attack 2).

- **Kept apart from the death dog:** one big blunt head, a heavier build, black fur with a cool sheen, and a crest of fire along the spine where the death dog has mange and a second head.
- **Palette:** 10 colours: the fur in four steps from near black to a blue-grey sheen, the fire in three (red rim, orange, the furnace light), a dark ember, and bone.
- **Head:** a broad skull and heavy muzzle, the jaw dropped on the furnace in its throat (orange, the gold light deep in it), fangs, short ears laid back, a heavy brow over a red eye with a hot pupil.
- **Fire:** tongues of flame standing off the spine, leaning back, each a gold core in an orange body with a red rim at its base and its own ink ring; a burning tail tip; embers floating off its back.
- **Attack (hellhound-bite and hellhound-breath in one key frame):** braced and crouched, the head thrust low at the heroes, the jaws wide and a cone of fire let out toward them.

### Divine wisp, pass 1

**Map sprite:** `tools/art-map/mon_divine_wisp.py`. **Size reference:** SF2's soulsower (sprites 0 and 3), a small floating thing.

- **Palette:** 8 colours: the light in five steps (Vessan's blue deep and pale, tarnished gold, pale gold, the white core) and the rot in two mossy tones.
- **Body:** a shape of light, an orb with tongues of flame off its rim, banded inward by each pixel's depth from its own edge (`light`), so every tongue has a blue rim and a gold heart; checkered between the bands, the white core flickering with gold. Two dark eyes in the core, turned toward the heroes. The rot clings to its lower edge as mossy crust and three uneven drips. Motes round it; a small detached shadow.
- **Attack (divine-wisp-touch):** stretched into a comet darting at the heroes, its light streaming back in tongues, the eyes narrowed to slits.
- **Cast (divine-wisp-mend):** it flares, eight spokes of light round it (long and short in turn), motes rising, the eyes closed.

### Branded ogre, pass 1

**Map sprite:** `tools/art-map/mon_ogre.py`. **Size reference:** SF2's cyclops (idle 0, attack 4), the nearest brute.

- **Palette:** 12 colours: the skin in four steps, the topknot's black, bone, the hide and wood in two (sharing the skin's deep step), the celestial gold, and the infernal red with its dark burn.
- **Body:** a gut under a broad chest and huge shoulders, each lit on its crest, the hide pitted with warts (a dark dab with its lit side above); thick arms with big fists (the fingers parted in ink, bone nails), short thick legs, broad bare feet with nails.
- **Head:** small, thrust forward low on the shoulders: a heavy brow lit on its ridge with ink under it, small hard eyes in dark sockets, a broad nose, the jutting lower jaw with two tusks past the lip, a small ear, the topknot tied up on the crown.
- **Brands:** the celestial brand, a gold sunburst with a pale scar ring, on its right shoulder (the near one); the infernal brand, a red horned sigil with its burn, on its left (the far one), as on the map sprite.
- **Loincloth:** hide, a ragged hem, folds from the belt, a rope belt.
- **Club:** a tapered, knotted log lit along its top. At idle it hangs from the near fist with its head on the ground behind.
- **Attack (ogre-club):** the two-handed swing brought down at the heroes, the body twisted into it, the near foot thrown back and the far one planted forward.

### Vessan (the B3 boss), pass 1

**Map sprite:** `tools/art-map/npc_vessan.py`; his old portrait (`Archive/.../Monster Portraits/Vessan Portrait.png`) for the face, the hair and the raised hand. **Size reference:** SF2's necromancer (idle 0, attack 3), a robed caster. His humanoid form only, as on the map sprite; the elk of his second phase isn't drawn.

- **Palette:** 12 colours: the skin in three steps (a dead pale blue), the hair in two (the robe's dark steps), the robe in two more, the glow and its white core (also his eyes), the tarnished gold and the rot.
- **Head:** long and narrow, a step darker than the hands: hollow cheeks, a narrow chin, the pointed ear out through the hair, eyes of light (a white pixel in a shadowed socket, with blue glare in the attack and cast).
- **Hair:** long and dark, in locks parted by ink and lit on their crests: a sheet falling down his back and locks hanging in front of the near shoulder.
- **Halo:** a tarnished gold ring behind his head with a piece broken out of it; it blazes white and blue in the cast, with rays of light round it.
- **Robe:** tattered charcoal on sloping shoulders, hanging open at the front over a darker robe (the cloak's edge lit), its hood down and bunched behind the neck, gold trim down the front in a V, folds falling from the shoulders, the hem torn into strips, rot stains.
- **Hands:** gaunt arms and long-fingered hands; the near one raised with the glow in it (a ring of blue round a white core, motes), the far one hanging open at his side.
- **Attack (vessan-strike):** a lunge: the robe leaning 4 px into it and streaming back, the hair streaming, the far hand thrust at the heroes in three claws of light, the near hand swept back with the glow trailing.
- **Cast (vessan-judgment and vessan-nova):** both arms raised in a V with the sleeves fallen back, light gathering in both hands, the halo blazing with rays round it, the eyes glaring.

**Measured** (`python3 -I measure.py vessan`): against the necromancer, silhouette 0.43–0.53, ink 0.09–0.10. 87 px tall with the halo, over SF2's p90 for heroes (81): he's the boss.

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

The pass 1 monsters above were original designs made with `mkit.py`'s generated shading (volumes rounded by their distance to their own edge), the method `portrait-grammar.md` section 10 now rules out. These are redrawn to the user's own sprites from the original game (`Archive/Ishetar Web Game/Art Assets/Monster Sprites/<name> *.png`, read only), facing right as SF2's enemies stand, on an SF2 enemy's own battle frames for pose and proportion. New files (`ch1_<id>.py`); the pass 1 files and the exported `*-battle.json` are untouched, and nothing is wired in until the user approves.

**The method** (`ch1_kit.py`): every mass is a polygon or an ellipse whose points are chosen by hand, filled flat in one tone; every lump is placed one by one (its lit cap, the shade band over its lower rim, an ink seam along that rim; a later lump cuts an earlier one); faces, hands and claws are keyed patches drawn by hand; parts in front are their own layer with their own ink ring; the silhouette gets SF2's 1 px outline and the drop shadow. Nothing is shaded by formula or filled with texture.

**Sheets:** `.snaps/art/battle/ch1-<id>-battle.png` (`python3 -I ch1_present.py <id>`): our idle and attack at 3x and 1x, the SF2 base's battle frames, the user's four views, and `measure.py`'s table with the base overlap (`BASE_FRAMES`). A redraw's passes go side by side on `ch1-<id>-battle-<pass>.png` (`python3 -I ch1_present.py lemure-B`, the passes listed in `PASSES`).

**The user's concept art leads; the SF2 base gives only the scale and the stance** (`battle-sprite-grammar.md`, Method).

| Monster | File | Base (SF2 battle frames) | Silhouette / ink IoU | Colours |
|---|---|---|---|---|
| Lemure, pass B | `ch1_lemure.py` | the mud man, idle 0 and attack 4 (scale and stance only) | 0.53 / 0.05, 0.66 / 0.08 | 7 |
| Lemure, pass 1 | `ch1_lemure_pass1.py` | the mud man, idle 0 and attack 4 | 0.54 / 0.09, 0.64 / 0.09 | 7 |

### Lemure, pass B (`ch1_lemure.py`)

The user on pass 1: "it's over indexing on the golem and not going after the concept art enough. That's what's making it lose the hands." Pass B is drawn from the user's East view; the mud man gives only the height and the stance (heaped low at idle, lunging in the attack).

- **Design source:** `Lemure East.png`: a melting mound of muted tan-brown flesh (the palette sampled from it), no neck, a tall sagging dome of a head, a sad face (hollow eyes slanting down at their outer corners, a frowning crescent of a mouth whose horns hang, sagging jowls), a hump of a shoulder, and the big hands.
- **Drawn by hand:** the silhouette's points (the dome, the notch at the hump, the sagging back, the base pooling out in lobes); the lit and shaded masses as hand-placed shapes; twelve flat, uneven lumps seamed in shade, drooping folds and drips; the face patch (19 x 25); the hands as keyed patches in their own layers. **Idle:** the near arm grows out of the shoulder without a seam (its ink ring starts below it, `inked()`) and its hand hangs heavy in front of the belly, four parted fingers hooked into claws; the far hand reaches forward, hooked. **Attack:** the idle's own shapes moved by hand (`lean()`); the frown falls open, its horns still hanging; the near arm swings across the chest and its hand opens in a fan of four clawed fingers toward the heroes; the far hand reaches beneath it.
- **Measured:** 7 colours, 13% ink, 17-18 px clusters: broader and flatter than SF2 (28-44%, 1.6-3.0) and than the user's own cobbled texture. Width 86 / 88 px, at the references' top. The attack's silhouette overlap with mud man 4 is 0.66, under the 0.67 maximum between two different SF2 characters, so near the edge.

### Lemure, pass 1 (`ch1_lemure_pass1.py`, kept for reference)

- **Design source:** `Lemure *.png`, the three-quarter view: a mound of brown flesh, a hump of a head with a melting face (big hollow eyes, a moaning open mouth), sloped shoulders, long arms hanging at its sides with clawed hands, cobbled lumps with dark seams, the mass spreading to the ground.
- **From the base:** the mud man's heaped bulk and its attack's thrown arm. The lemure stands taller than the mud man's crouch, at the user's proportions.
- **Drawn by hand:** the silhouette's points; about forty lumps packed from the crown down (lit caps, shaded rims, ink seams); the face (24 x 22: the hollows with their dark depths, the open mouth and throat); both arms as their own layers, with the near hand's four clawed fingers and the far hand behind. **The attack:** the same points and lumps moved by hand (`slump()`: the upper body toward the heroes and down, the base put). The near arm swings out level with its claws spread at the end of the reach, and the far arm trails.
- **Measured:** 7 colours, 22% ink and 7.5 px clusters, all short of SF2's density (12-15, 28-44%, 1.6-3.0). The lumps are broad, with few inner lines. Its 87 px width sits near the references' top, a wide mound.

