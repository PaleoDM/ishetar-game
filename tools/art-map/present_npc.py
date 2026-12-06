"""Review sheet for a Chapter 1 character's map sprite (pass 1): the sprite and its SF2 base at 8x, 4x and 1x,
the sprite on the grass patch, its design sources (the old portrait where one exists, and the canon and
dialogue lines it was designed from), and the measure.py table with the base-overlap check.

    python3 -I present_npc.py meris        ->  ishetar/.snaps/art/map/npc-meris-pass1.png
    python3 -I present_npc.py --all        ->  every entry in NPCS

Each character is one entry in NPCS. Optional keys: "module", "build" and "pal" (a variant drawn in another
file or palette, such as Sombra's guest look) and "prefix" ("mon" for the cursed founders, who are monsters). The base frames and the portraits are read at run time and only shown
for comparison; the sheet lives in .snaps/ (outside git).

Chapter 3's characters drawn from the user's paintings add two keys: "painting" (the user's painting in
tools/art-portrait/paintings/, shown in place of the old portrait) and "hero" (an approved hero the sprite
stands beside on the game's own grass tile, at 1x and 3x). Their sheets never overwrite: each run writes the
next free pass number (-pass1, -pass2, ...). A "base" of ("enemy", name, frame map) stands the sprite on an SF2
enemy's map-size frames instead of a class row (present_ch1's spec; Morty on the cerberus).
"""
import contextlib
import importlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import base as B  # noqa: E402
import grid as G  # noqa: E402
import measure as M  # noqa: E402
from present import BG, DIM, F, FM, FS, INK, LABELS, mono, patch, strip_of  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(GAME, ".."))
PORTRAITS = os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets", "Monster Portraits")
PAINTINGS = os.path.join(GAME, "tools", "art-portrait", "paintings")
SHEETS = os.path.join(GAME, ".snaps", "art", "map")

NPCS = {
    "meris": {
        "name": "Meris", "base": ("town-folk", 3), "base_name": "town folk (the young woman)",
        "portrait": os.path.join(PORTRAITS, "Meris Portrait.png"),
        "note": "A young Caldrow mother carrying her infant aasimar, Ellie: long wavy brown hair, a teal shawl, a rust dress, the swaddled baby in her arms with one gold pixel for Ellie's birthmark.",
        "sources": [
            "canon-reference: the Caldrow women and children (S1); Ellie is the infant aasimar.",
            "npcs.json: a Caldrow mother and a quick, curious mind. Her family went north",
            "  for a cure and did not come back. She later learns magic from Rooker.",
            "c1-gate: \"My husband's kin went north, to a shrine. A hooded stranger swore it",
            "  could cure Ellie's marks.\"",
            "The old portrait (Monster Portraits/Meris Portrait.png): brown wavy hair, a teal",
            "  shawl, a rust dress, a sling, the baby held at her chest.",
        ],
    },
    "hrothgar": {
        "name": "Hrothgar", "base": ("randolf", 0), "base_name": "Randolf (the dwarf)",
        "note": "Old Hrothgar, the dwarf who founded Ishetar: bald, a huge white beard with a brass ring, bushy brows, his old general's coat in faded red with brass buttons, a smith's leather apron, a hammer for fitting gear and runes.",
        "sources": [
            "canon-reference: Old Hrothgar, dwarf founder of Ishetar, a retired general;",
            "  drillmaster at the barracks, and the hero of the pit trap (S9).",
            "npcs.json: a retired dwarf general, founder of Ishetar, a fixture at Dirty",
            "  Gerty's. He fits gear and runes (D-053 calls him the blacksmith).",
            "storyboard: gear and runes at Dirty Gerty's in Ch1-2, the barracks armory",
            "  from Ch3. Voice: gruff and fair.",
            "c1-services: \"I fit gear and runes. No coin, just a fair hand. Don't thank",
            "  me, thank the metal.\"",
            "No portrait exists: a fresh design. The general's coat says the soldier,",
            "  the apron and hammer say the gear service.",
        ],
    },
    "sombra": {
        "name": "Sombra", "base": ("kazin", 0), "base_name": "Kazin (the hooded mage)",
        "portrait": os.path.join(PORTRAITS, "Sombra Portrait.png"),
        "note": "Sombra, the tabaxi librarian: a black cat's head with gold slit eyes and whiskers, an umber robe with gold trim and its hood down, a gold staff with a glowing orb in her right hand, a scroll in her left, a tail.",
        "sources": [
            "canon-reference: tabaxi librarian and assistant at the mage academy,",
            "  Rooker's foil. Later Headmistress (S1).",
            "npcs.json: precise, amused, and always counting overdue books. The",
            "  relearner: she helps heroes recall what they have learned.",
            "c1-services: \"Back so soon? Choose carefully. Books are cheaper than regret.\"",
            "The old portrait: a black cat, gold eyes, a dark robe with gold trim and the",
            "  hood down, a gold staff with a glowing orb, a scroll.",
            "The tail is mine: tabaxi have one, and the bust portrait can't show it.",
        ],
    },
    "vespa": {
        "name": "Keeper Vespa", "base": ("frayja", 0), "base_name": "Frayja (the priest)",
        "note": "Keeper Vespa of the lighthouse temple of Pelor: silver hair in a bun, a gold circlet with the sun at her brow, a sea-blue capelet mantle over a white robe, a gold sun stole, a lit lantern held low at arm's length.",
        "sources": [
            "canon-reference: Keeper Vespa and Brother Tobias, the temple of Pelor at the",
            "  lighthouse (S5). Pelor is the sun god.",
            "npcs.json: keeper of the lighthouse and its temple of Pelor. The shrine where",
            "  the party rests and saves.",
            "c1-services: \"Welcome to the lighthouse. The light is low, but the temple is",
            "  warm.\" / \"Rest here. Pelor keeps watch when the rest of us can't.\"",
            "No portrait exists: a fresh design. The sun gold says Pelor, the sea blue",
            "  and the lantern say the lighthouse. Vespa is drawn as a woman; the",
            "  sources don't say, so that's flagged for review.",
        ],
    },
    "gertrude": {
        "name": "Gertrude", "base": ("town-folk", 0), "base_name": "town folk (the stout matron)",
        "note": "Gertrude of Dirty Gerty's: stout, auburn hair under a mustard kerchief, ruddy cheeks, a green dress with a laced bodice and rolled sleeves, a stained cream apron, a pewter tankard of foam.",
        "sources": [
            "canon-reference: Gertrude (\"Dirty Gerty's\") keeps the tavern (S1, named S9).",
            "npcs.json: keeps Dirty Gerty's, the tavern by the South Gate. Gruff, warm,",
            "  and knows everyone's tab.",
            "c1-gate: \"Sit, all of you. Not one of you pays tonight.\"",
            "No portrait exists: a fresh design. The tankard and the stained apron",
            "  say the tavern; the kerchief and rolled sleeves say a working keeper.",
        ],
    },
    "mickell": {
        "name": "Mickell", "base": ("town-folk", 1), "base_name": "town folk (the young man)",
        "note": "Mickell, the Caldrow boy who hears the trees: shaggy fair hair, freckles, an oatmeal tunic under a green vest, a leafy sprig in his hand. Drawn a row shorter than the base, as a child.",
        "sources": [
            "canon-reference: Dalrick, Bran, Jora, Mickell, the captive Caldrows (S2).",
            "  Mickell can feel the trees and later finds his own elemental magic.",
            "npcs.json: a young Caldrow who can feel the trees.",
            "c1-quetzi: \"I felt them coming. The trees whispered.\" Sombra: \"A child",
            "  who hears the forest.\"",
            "c1-townfolk: \"I told the trees you'd win. They said they knew.\"",
            "No portrait exists: a fresh design. The green vest and the sprig carry",
            "  the trees; the plain tunic says a farm family on the road.",
        ],
    },
    "rowena": {
        "name": "Lady Rowena", "base": ("lemon", 0), "base_name": "Lemon (the plate knight)",
        "portrait": os.path.join(PORTRAITS, "Rowena Portrait.png"),
        "note": "Lady Rowena, paladin of the Lawbearer and the Empire's envoy: long black locs tied up high, pointed ears, silver plate, a purple imperial tabard with the Lawbearer's gold scales, a sheathed sword, a purple cape.",
        "sources": [
            "canon-reference: paladin of the Lawbearer and Ishetar's representative to",
            "  the Empire (S4). She fights and heals beside the party in B9 and B11.",
            "npcs.json: a daughter of the late Emperor, and Ishetar's voice to the Empire.",
            "c1-rowena: \"The Empire is at war. My brothers have every ship and every sail.\"",
            "The old portrait: long black locs tied up, pointed ears, deep brown skin,",
            "  silver plate with pauldrons.",
            "The purple tabard and cape (the imperial house) and the gold scales (the",
            "  Lawbearer) are mine; the portrait shows only the armour.",
        ],
    },
    "vessan": {
        "name": "Vessan", "base": ("chaz", 0), "base_name": "Chaz (the robed wizard)",
        "portrait": os.path.join(PORTRAITS, "Vessan Portrait.png"),
        "note": "Vessan, the rotted celestial (B3's boss): a dead-blue gaunt face with eyes of light, long dark hair, pointed ears, a tattered charcoal robe with tarnished gold and rot, a broken halo, one hand raised and glowing.",
        "sources": [
            "canon-reference: a celestial champion twisted by centuries alone (S2).",
            "npcs.json: left alone so long it rotted. Gaunt, eyes of light, patient and",
            "  wrong.",
            "storyboard B3: the cliff-top dais; Vessan becomes an elk plus healing sparks.",
            "c1-shrine: \"I was a champion before your grandmothers were born.\"",
            "The old portrait: blue-grey skin, white glowing eyes, long dark hair, pointed",
            "  ears, dark ragged robes, a faint halo, a raised glowing hand.",
            "The halo is drawn broken (its middle rotted away) and floats without bobbing.",
            "  This is his humanoid form; the phase-2 elk would be its own sprite.",
        ],
    },
    # Chapters 2 and 3 (pass 1)
    "sprigg": {
        "name": "Elder Sprigg", "base": ("jaha", 0), "base_name": "Jaha (the dwarf warrior)",
        "note": "Elder Sprigg, the vegepygmy guest hero: sage fungal skin, a crest of lichen-tipped fronds, a heavy brow, a long white lichen beard, bark pauldrons and bracers, a straw reed kilt, a toadstool-headed staff.",
        "sources": [
            "heroes/sprigg.json: Elder, guest. \"A sturdy mender who strikes and shields\"",
            "  (strike, healing word, barkskin).",
            "npcs.json: a vegepygmy elder who wants his people made citizens of Ishetar.",
            "c2-village: grey-green figures under glass lanterns; \"The mushrooms keep",
            "  watch.\" The Great Toadstool Circle (canon-reference).",
            "c2-vale: \"Elder Sprigg bursts out, a staff in one hand and murder in his eyes.\"",
            "No portrait exists: a fresh design. The fronds and moss say vegepygmy, the",
            "  lichen beard says elder, the bark says barkskin, the toadstool his village.",
        ],
    },
    "kareth": {
        "name": "Kareth Varn", "base": ("jaha", 2), "base_name": "Jaha (the plate knight), proportions only",
        "note": "Kareth Varn, the Warden Unyielding, hanging from his pike: bare fists on the shaft above his head, arms raised in a Y, battered pauldrons, long grey hair, a gaunt face, a faded crimson gambeson with the oath's gold sigil where his breastplate was, feet clear of the ground. B frames sag 1 px; the pike stays planted.",
        "sources": [
            "npcs.json: the Warden Unyielding. A paladin hung on a pike by an oath no one",
            "  could break.",
            "c2-vale: \"Beyond the field, a man in ruined plate hangs from a pike. His eyes",
            "  open.\" \"I swore an oath that no one could break. Not even a queen of devils.\"",
            "c2-stream: they bring him the helm, the plate and the spear; \"He lets go of the",
            "  pike.\" So he hangs without all three: no helm, no breastplate, no spear.",
            "No portrait exists: a fresh design. He never walks, so the frames are an idle",
            "  sway on the pike in four facings; the base gives proportions only.",
        ],
    },
    "pinto": {
        "name": "Pinto Gambino", "base": ("rohde", 0), "base_name": "Rohde (the stout inventor)",
        "note": "Pinto Gambino, the hapless halfling merchant: a floppy mustard felt hat, dark curls, brows raised over wide eyes, lips pressed shut (the oath), a brown tweed coat over a red waistcoat, the humming iron box hugged to his chest, a pack and bedroll on his back, big bare feet.",
        "sources": [
            "npcs.json: a hapless halfling merchant and the party's punching bag. He carries",
            "  a box he cannot speak about, and stays with the vegepygmies.",
            "c2-departure: \"a small iron box, humming faintly.\" \"That is salt. Special salt.\"",
            "  \"Pinto's lips press shut, as though sewn.\"",
            "c2-village: \"Pinto sets his iron box down beside the fire.\" / \"Mm! Mm-mm.\"",
            "No portrait exists: a fresh design. The hat sets him apart from Thump's bare",
            "  mop; the mouth is one flat ink line; the box's hum is one pixel of glow.",
        ],
    },
    "jora": {
        "name": "Jora", "base": ("sheela", 0), "base_name": "Sheela (the monk)",
        "note": "Jora, the Caldrow quartermaster who shadows Azrael: a teal headscarf knotted at the nape over dark hair, a leather jerkin laced over a cream shirt with rolled sleeves, a machete hanging blade-down in her right hand, the ledger at her left hip, teal trousers, leather boots.",
        "sources": [
            "canon-reference: a captive Caldrow (S2) who later runs the armory and the",
            "  quartermaster's store.",
            "npcs.json: later shadows Azrael with a machete and runs the quartermaster's store.",
            "c1-shrine: \"Is that the soul-blade? The one who struck first? ...Can you teach me?\"",
            "c3-town: \"Jora has already hung a machete on the wall.\" / \"Sign for it, or I",
            "  will know. I always know.\"",
            "No portrait exists: a fresh design. The machete says Azrael's shadow, the ledger",
            "  the counter; the bright scarf keeps her dark hair from sinking into the ink.",
        ],
    },
    "cursed-sylvari": {
        "name": "Sylvari, cursed", "module": "mon_cursed_sylvari", "prefix": "mon",
        "base": ("taya", 0), "base_name": "Taya (the long-haired woman)",
        "note": "Sylvari, a founder of the Restful Lily, twisted into a medusa (B7, the shrine cellar): snakes for hair, two rearing from her crown and two curling at her shoulders, a grey-green stone face with glowing eyes, her old shrine-keeper's robe faded to sea-blue with a silver collar and cord, scaled stone arms with claws.",
        "sources": [
            "monsters.json: a founder of the Restful Lily, twisted into a medusa. Her gaze",
            "  turns the living to stone, and her hair has a mind of its own.",
            "c4-cellar: \"a medusa and a lamia turn their heads.\" B7: a petrifying gaze.",
            "npcs.json (freed): a founder, a medusa for years and an elf again. Keeps the",
            "  shrine, and the books.",
            "No portrait exists: a fresh design. Her eyes are light, not ink (the gaze);",
            "  the silver is the Lily's moon, her sister's orange its sun.",
        ],
    },
    "cursed-solara": {
        "name": "Solara, cursed", "module": "mon_cursed_solara", "prefix": "mon",
        "base": ("taya", 0), "base_name": "Taya (upper body only)",
        "note": "Solara, a founder of the Restful Lily, twisted into a lamia (B7): copper hair, an elf's face with ink eyes still, a faded sunset wrap, gold-scaled arms; below the waist a tarnished gold serpent with dark diamonds and a cream belly, coiled, the tail tip curling. Her walk is a slither: the coil swings side to side.",
        "sources": [
            "monsters.json: a founder of the Restful Lily, twisted into a lamia. She was",
            "  kind once, and some of that still shows.",
            "c4-cellar: \"The medusa folds, and the lamia with her. Scales flake away like",
            "  old paint.\" Solara: \"...Is it morning?\"",
            "npcs.json (freed): a lamia for years and an elf again. Kind, and sharper than",
            "  she lets on.",
            "No portrait exists: a fresh design. The serpent body is original (no SF2 hero",
            "  has one); her upper body shares her sister's base so the two read as a pair.",
        ],
    },
    # Chapter 5 (pass 1)
    "rowena-guest": {
        "name": "Lady Rowena (guest)", "module": "npc_rowena", "pal": "GUEST_PAL",
        "base": ("lemon", 0), "base_name": "Lemon (the plate knight)",
        "portrait": os.path.join(PORTRAITS, "Rowena Portrait.png"),
        "note": "Rowena as Chapter 5's guest hero ('rowena-guest'): the Chapter 1 sprite with its locs redrawn as hanging strands in a deep navy with a blue sheen, her skin a step lighter, and the front face recentred on the body, so her head reads apart from the ink beside the heroes at 1x.",
        "sources": [
            "heroes/lady-rowena.json: a paladin of the Lawbearer and Ishetar's voice to the",
            "  Empire. The palace garden's guest: she wards, she heals, and she stands",
            "  where her cousins are. Art id rowena-guest.",
            "encounters/palace-garden: Rowena fights with the party, level 5.",
            "The first pass's weakness (NIGHT-SUMMARY): dark skin and near-black locs in",
            "  black ink; the head read as a dark mass. The locs' checker read as mail.",
            "Fix: palette (GUEST_PAL) and two drawing fixes shared with the NPC: the",
            "  locs as strands, and the down face recentred (its top half sat a column",
            "  left of the body, so hair covered one cheek).",
        ],
    },
    "duchess": {
        "name": "Duchess Lyla", "base": ("karna", 1), "base_name": "Karna (the long-robed woman)",
        "note": "Duchess Lyla O'Rin of Emberspost: dark hair up in a bun under a gold coronet with a pearl, a crimson gown with puffed sleeves, a pearled gold neckline, gold lacing and girdle, the skirt to the ground in folds, and a gold cup with something green in it hanging from her right hand.",
        "sources": [
            "canon-reference: Duchess Lyla O'Rin and Dukes Simbon and Kirin, Emberspost's",
            "  rulers (S14).",
            "npcs.json: Lyla O'Rin, Duchess of Emberspost, a woman with a poisoned cup",
            "  and a plan.",
            "session digest: she is poisoned with heavy metal in her wine; Vicas purges",
            "  it. She later fakes her death.",
            "c5-palace: \"Walk the palace. The truth is in a cup somewhere.\"",
            "No portrait exists: a fresh design. The cup is the signature; the green",
            "  in it is the poison. Crimson and gold follow the game's placeholder.",
        ],
    },
    "hiccup": {
        "name": "High Priest Hiccup", "base": ("town-folk", 2), "base_name": "town folk (the short old man with a staff)",
        "note": "High Priest Hiccup, the gnome priest of the Raven Queen: a raised violet hood, bushy white brows, a big nose, a long white beard, a dark violet robe with a gold stole, a gold staff in his left hand with a raven perched on its knob.",
        "sources": [
            "canon-reference: Vicar Xona, Father Assam, High Priest Hiccup, the Duchess's",
            "  three healers (S15). Hiccup's temple is the rest point in Ch5-6.",
            "npcs.json: a gnome, High Priest of the Raven Queen at Emberspost, and the one",
            "  healer in the palace the party can trust with a bed. Rest, save, relearn.",
            "c5-palace: \"The Raven Queen keeps this temple open to anyone who is tired.",
            "  Sit down.\"",
            "No portrait exists: a fresh design. The raven on the staff says the Raven",
            "  Queen; the violets, white hair and gold follow the game's placeholder.",
        ],
    },
    "uzoma": {
        "name": "Foreman Uzoma", "base": ("randolf", 1), "base_name": "Randolf (the horned dwarf with a shield)",
        "note": "Foreman Uzoma of the Goldwarren, a dwarf: a brass miner's helmet with a lit lamp, bushy grey brows, a broad nose, a big iron-grey beard, a leather vest over a blue work shirt, a brass-buckled belt, boots, a pick resting on his shoulder.",
        "sources": [
            "npcs.json: Foreman of the Goldwarren, a dwarf whose mine has gone wrong.",
            "  Keeps the camp, and the rest point.",
            "session digest: Uzoma reports a golden scaled creature and a missing keg",
            "  of mercury; he later replaces the diamond.",
            "No portrait exists: a fresh design. The lamp helmet and the pick say the",
            "  mine; the vest and rolled cuffs say a working foreman.",
        ],
    },
    "vero": {
        "name": "Vero", "base": ("kazin", 1), "base_name": "Kazin (the slim robed mage)",
        "note": "Vero, the Goldwarren's accountant and alchemist: short copper hair, a cream shirt with rolled sleeves under a leather work apron with a stitched pocket, the green ledger held at the hip, dark green trousers, boots.",
        "sources": [
            "npcs.json: the mine's accountant and, when asked, its alchemist. Vero's",
            "  bench fits gear and runes (the blacksmith service).",
            "c5-goldwarren: \"Vero. Accounts. I also solder and brew, if asked nicely.\"",
            "  / \"The ledger says mercury leaves the mine for a cleric of the Dawnfather.\"",
            "No portrait exists, and the sources give no sex or race: a fresh design,",
            "  drawn human and kept neutral (short hair, apron). The ledger is the",
            "  signature; the apron says the bench.",
        ],
    },
    "xona": {
        "name": "Vicar Xona", "base": ("sarah", 0), "base_name": "Sarah (the robed priestess with a staff)",
        "note": "Vicar Xona, the half-orc Moonweaver: near-black hair drawn back into a plait under a moon-grey circlet with a white crescent, pointed ears, grey-green skin, two small tusks, a midnight-blue robe with a moon-grey stole and cord, a crescent at the breast, and a staff topped with a white crescent moon.",
        "sources": [
            "canon-reference: Vicar Xona, Father Assam, High Priest Hiccup, the Duchess's",
            "  three healers (S15).",
            "npcs.json: a half-orc Moonweaver, the Duchess's healer of the Moon.",
            "  Watchful and quiet.",
            "c5-palace: \"I weave the moon into her sleep, not into her wine.\"",
            "c6-canal: \"Moonweaver on the robes.\" A satchel tied in moon-grey ribbon.",
            "No portrait exists: a fresh design. The crescent staff and circlet say the",
            "  Moon; blue, near-black and grey-green follow the game's placeholder.",
        ],
    },
    "assam": {
        "name": "Father Assam", "base": ("kazin", 2), "base_name": "Kazin (the robed mage with a staff)",
        "note": "Father Assam, priest of the Dawnfather: a raised saffron hood with a white rim, grey temples and a short grey beard round a hard mouth, a gold sun clasp at the breast over a white V, white cuffs, a gold rope belt, and a censer swinging on its chain from his right hand.",
        "sources": [
            "canon-reference: the Duchess's three healers (S15).",
            "npcs.json: a priest of the Dawnfather, the Duchess's healer of the Sun.",
            "  Bitter, and angrier than he should be.",
            "c5-palace: \"The sun heals what the gods have not yet taken.\"",
            "c6-canal: \"The censer drops from his hand.\" / \"Horns push through his",
            "  hood.\" / \"the horns are only a priest's grey hair again.\"",
            "No portrait exists: a fresh design. The hood, grey hair and censer come from",
            "  the canal scene; saffron and white follow the game's placeholder.",
        ],
    },
    "father-assam": {
        "name": "Father Assam (boss)", "module": "npc_assam", "build": "build_devil", "pal": "DEVIL_PAL", "prefix": "mon",
        "base": ("kazin", 2), "base_name": "Kazin (the robed mage with a staff)",
        "note": "Chapter 6's boss form (art id father-assam): the priest's own sprite with two horns pushed out through the hood, the eyes burning yellow, the saffron gone to devil's red and the skin ashen. The censer is still in his hand; it drops when he turns.",
        "sources": [
            "monsters.json (father-assam): the Duchess's healer of the Sun, bargained into a",
            "  devil. He did all of it of his own free will. Boss; Dawnfire Mace, Infernal",
            "  Pact.",
            "c6-canal: \"Horns push through his hood. His shadow stands up without him,",
            "  and four devils climb off its edges.\" / \"The sun is a furnace. I serve",
            "  a better one!\"",
            "Drawn on the NPC's frames (npc_assam.build_devil), so the turn reads as the",
            "  same man; red after the game's placeholder for the boss.",
        ],
    },
    "sombra-guest": {
        "name": "Sombra (guest)", "module": "npc_sombra", "pal": "GUEST_PAL",
        "base": ("kazin", 0), "base_name": "Kazin (the hooded mage)",
        "portrait": os.path.join(PORTRAITS, "Sombra Portrait.png"),
        "note": "Sombra as Chapter 3's guest hero ('sombra-guest'): the Chapter 1 sprite pixel for pixel, with the fur lifted two steps (a slate fur with a cool sheen) so her head reads apart from the ink outline beside the heroes at 1x.",
        "sources": [
            "heroes/sombra.json: Archivist, guest; \"quick on her feet and quicker with a",
            "  blade.\" The Myreshade's guest (storyboard: B6, Sombra).",
            "c3-river: \"Sombra's blade finds the hinge of its jaw, and it lets go.\"",
            "Known weakness of the Chapter 1 pass: black fur on black ink, the head lost",
            "  into the outline at 1x. Only the two fur tones change here.",
            "Open question: as a guest she fights with a blade, but she still carries the",
            "  librarian's orb staff and scroll. A blade would be a redraw of the hands.",
        ],
    },
    # Chapter 6, the Seven Eyes cell at the Majilis (B11): one hooded body, three weapons and palettes
    "seven-eyes-assassin": {
        "name": "Seven Eyes assassin", "module": "mon_seven_eyes", "build": "build_assassin", "pal": "PAL_ASSASSIN", "prefix": "mon",
        "base": ("slade", 1), "base_name": "Slade (the hooded ninja)",
        "note": "A Seven Eyes cultist (art id seven-eyes-assassin): a grey hood with seven pale eyes stitched round its opening, the face in shadow, a short mantle, a dark tunic and trousers, leather boots; two crescent moon-knives held low, one in each hand.",
        "sources": [
            "monsters.json: a cultist in grey, with seven pale eyes stitched on the hood.",
            "  They strike from the benches. Skirmisher; Moon Knife.",
            "c6-majilis: \"Every bench in the chamber unfolds into a grey figure with",
            "  seven pale eyes stitched on its hood.\"",
            "One hooded body for the cell; the weapon and palette tell the three apart.",
            "  The seven eyes ring the hood's opening (a rosette on its back: the sigil).",
            "  Grey with a violet cast after the game's placeholder.",
        ],
    },
    "seven-eyes-crossbow": {
        "name": "Seven Eyes marksman", "module": "mon_seven_eyes", "build": "build_marksman", "pal": "PAL_MARKSMAN", "prefix": "mon",
        "base": ("slade", 1), "base_name": "Slade (the hooded ninja)",
        "note": "A Seven Eyes cultist (art id seven-eyes-crossbow): the cell's hooded body in teal-grey, a crossbow held across the chest (a steel prod on a leather stock), a quiver of bolts with gold fletching on the back.",
        "sources": [
            "monsters.json: a gallery sniper, patient as a moth at a lantern. Hunter;",
            "  Moon Bolt.",
            "c6-majilis: \"Seven Eyes assassins come off the benches and the galleries",
            "  all at once.\"",
            "The crossbow says the gallery sniper (the art id is seven-eyes-crossbow).",
            "  Teal-grey after the game's placeholder.",
        ],
    },
    "seven-eyes-hexer": {
        "name": "Seven Eyes hexer", "module": "mon_seven_eyes", "build": "build_hexer", "pal": "PAL_HEXER", "prefix": "mon",
        "base": ("slade", 1), "base_name": "Slade (the hooded ninja)",
        "note": "A Seven Eyes cultist (art id seven-eyes-hexer): the cell's hooded body in indigo, its robe let down to the ground over the legs, and a staff topped with an eclipse (a black disc in a pale corona) taller than its head.",
        "sources": [
            "monsters.json: the cell's voice. It prays to something that has no name, and",
            "  the moon looks away. Caster; Eclipse Hex, Hexer Staff.",
            "c6-majilis: \"The last hexer falls with an order in its sleeve and seven",
            "  moon-phases burned on its wrist.\"",
            "The eclipse staff says the moon looking away; the long robe sets the voice",
            "  apart from the two fighters. Indigo after the game's placeholder.",
        ],
    },
    # Chapter 7, the Firewatch island
    "deft": {
        "name": "Deft", "base": ("tyrin", 0), "base_name": "Tyrin (the young mage)",
        "note": "Deft, the young sorcerer of the monastery (art ids deft and deft-guest, one look): shaggy blue-black hair, an indigo-violet robe with the hood down, a lavender sash and the eye of Ioun at the breast, and a curl of shadow at one hand. Smaller than the heroes.",
        "sources": [
            "canon-reference: Deft, Tallos, Janore, Archais, the Firewatch survivors (S23).",
            "npcs.json: a young sorcerer of the monastery, with shadow magic he does not",
            "  yet trust. Small, thin and very much alive.",
            "heroes/deft.json: Sorcerer, guest (Chapter 8's B15 with Rooker).",
            "c7-cellar: \"I am Deft. I can make the dark do small things.\" / \"a blanket",
            "  of Deft's shadows\". c7-beach: the holy symbol of Ioun, an eye in a ring.",
            "No portrait exists: a fresh design (P-34). Violet and blue-black follow the",
            "  game's placeholder; the eye of Ioun and the shadow in the hand are mine.",
        ],
    },
    "dagas": {
        "name": "Dagas", "base": ("gerhalt", 1), "base_name": "Gerhalt (the armoured knight, blade upright)",
        "note": "Dagas, triton guard of Tidemark Janus: sea-teal skin, a fin of skin along the crown and fin ears, dark blue-green hair swept back, deep sea-blue scale mail with gold pauldrons and belt, bare legs to webbed feet, a steel-tined trident upright in one hand.",
        "sources": [
            "canon-reference: Dagas, Uthe, triton guards serving Tidemark Janus (S21).",
            "npcs.json: a triton guard of Tidemark Janus, sent to sail with the ship. One",
            "  hand stays on the trident and one on the rail.",
            "c7-ship: \"Dagas. The Tidemark's blade, on loan to a ship that does not",
            "  belong to him.\"",
            "No portrait exists: a fresh design (P-34: sex and look open, no pronouns).",
            "  The trident is from npcs.json; blue gear, teal skin and gold follow the",
            "  game's placeholder. Drawn as an armoured guard, apart from Uthe's robe.",
        ],
    },
    "uthe": {
        "name": "Uthe", "base": ("zynk", 0), "base_name": "Zynk (the lean upright figure)",
        "note": "Uthe, Dagas's partner among the triton guards: green-teal skin and fin ears, long dark sea-green hair under a circlet of shells, a coral tunic, a driftwood tally cord with three shell knots (the tides counted), and a tall staff topped with a nautilus shell.",
        "sources": [
            "canon-reference: Dagas, Uthe, triton guards serving Tidemark Janus (S21).",
            "npcs.json: Dagas's partner among the triton guards. Reads the water the way",
            "  other people read faces.",
            "c7-ship: \"Uthe. I count the tides and the dead. Today I counted both, and",
            "  the numbers did not agree.\"",
            "No portrait exists: a fresh design (P-34: sex and look open, no pronouns).",
            "  The tally knots and the tide staff are mine, for the counting. Skin and hair",
            "  follow the placeholder; the tunic is pushed to coral to read apart at 1x.",
        ],
    },
    "alba": {
        "name": "Captain Alba Skylar", "base": ("janet", 0), "base_name": "Janet (the small archer in a peaked hat)",
        "note": "Captain Alba Skylar of the Shooting Star: a leather tricorn edged in gold with brass flying goggles pushed up on it, brown hair tied in a short queue, a long double-breasted sky-blue coat with gold buttons, a leather belt and boots, a brass spyglass in hand.",
        "sources": [
            "canon-reference: Captain Alba Skylar, captain of the Shooting Star (S20).",
            "npcs.json: captain of the Shooting Star, a sky-ship with a weathered hull and",
            "  an impatient schedule.",
            "c7-ship: \"Captain Alba Skylar, the Shooting Star. We leave on the tide, such",
            "  as it is, in the sky.\" c7-cellar: hammocks for twelve and an opinion about",
            "  every one of them.",
            "No portrait exists, and the sources give no sex: a fresh design kept neutral.",
            "  The goggles say sky-ship; blue, brown and gold follow the placeholder.",
        ],
    },
    # Chapter 3, drawn from the user's own paintings (tools/art-portrait/paintings/)
    "greensong": {
        "name": "Greensong", "base": ("sarah", 1), "base_name": "Sarah (the robed priestess with long hair)",
        "painting": os.path.join(PAINTINGS, "greensong.png"), "hero": "lyra",
        "note": "Greensong in her elf guise, from the user's painting: long straight green hair, long elf ears, a gold circlet, a sheer white veil over her eyes, a high leather collar, an ochre-gold mantle trimmed with white fur, a sage dress, her hand on her chest.",
        "sources": [
            "The user's painting: long straight green hair parted in the middle and falling",
            "  over her shoulders, a long elf ear out through it, a twisted gold circlet",
            "  dipping at the brow, a sheer white veil over her eyes to the nose, pale skin,",
            "  a high brown leather collar stitched in gold, an ochre-gold mantle lined with",
            "  white fur at its front edges, a sage dress with a gold cord, her right hand",
            "  laid on her chest.",
            "The brief: one of three hags posing as the elf sisters who run the Restful Lily;",
            "  this is her elf guise, the person the party meets and talks to.",
            "Guesses (the painting stops at her chest), for the user to confirm:",
            "  - the dress runs to the floor, brown shoes under the hem;",
            "  - her left hand hangs at her side below the mantle;",
            "  - the mantle is a short cape; no fur shows from behind;",
            "  - her hair falls to her waist behind;",
            "  - the circlet runs right round her head (a gold band from behind);",
            "  - her eyes show through the veil as two grey pixels.",
        ],
    },
    "azirssa": {
        "name": "Azirssa", "base": ("taya", 0),
        "base_name": "Taya (the slim woman with long hair down both sides and a long dress)",
        "painting": os.path.join(PAINTINGS, "azirssa.png"), "hero": "lyra",
        "note": "Azirssa in her elf guise, from the user's painting: a mass of wavy copper-orange hair parted on her right, long elf ears out through it, warm tan skin, a coral-red feather stole round her shoulders, gold below it.",
        "sources": [
            "The user's painting: voluminous wavy copper-orange hair parted on her right",
            "  and falling past her shoulders, a long elf ear out through it pointing",
            "  sideways and a little up, warm tan skin, dark-lined eyes, a fluffy coral-red",
            "  feather stole round her shoulders, gold at her shoulder below the stole.",
            "The brief: the second of the three hags posing as the elf sisters who run the",
            "  Restful Lily; this is her elf guise. She leads the spa's morning sun salutation.",
            "Guesses (the painting stops at her chest), for the user to confirm:",
            "  - the gold below the stole is a floor-length gold gown, brown shoes under it;",
            "  - both ears show (the painting shows one); they point back and up in profile;",
            "  - her hands hang at her sides below the stole;",
            "  - her hair falls to her waist behind, over the stole;",
            "  - the stole wraps both shoulders, its ends showing from behind.",
        ],
    },
    "morgana": {
        "name": "Morgana", "base": ("sarah", 0), "base_name": "Sarah (the slim robed priestess with long hair)",
        "painting": os.path.join(PAINTINGS, "morgana.png"), "hero": "lyra",
        "note": "Morgana in her elf guise, from the user's painting: pale blue skin, long straight black hair, long elf ears, a silver circlet, red lips, a blue gown with silver at the shoulders and neckline.",
        "sources": [
            "The user's painting: pale blue skin, long straight black hair parted in the",
            "  middle with a blue sheen, one lock falling in front of her right shoulder and",
            "  down her chest, the other side behind her shoulder; a long elf ear out",
            "  through it; a thin silver circlet across her brow; dark-lined eyes, red lips;",
            "  a blue gown with silver shoulder pieces and silver at the neckline.",
            "The brief: the third of the three hags posing as the elf sisters who run the",
            "  Restful Lily; this is her elf guise. She paints portraits.",
            "Guesses (the painting stops at her chest), for the user to confirm:",
            "  - the gown runs to the floor, fitted to the hips, dark shoes under it;",
            "  - both ears show (the painting shows one); they point back and up in profile;",
            "  - blue sleeves, her hands at her sides;",
            "  - her hair falls straight to her waist behind;",
            "  - the circlet runs right round her head (a silver band from behind).",
        ],
    },
    "morty": {
        "name": "Morty", "base": ("enemy", "cerberus", [2, 3, "4m", "5m", 4, 5, 0, 1]),
        "base_name": "cerberus (enemies/cerberus.png, map-size frames: the hound on all fours)",
        "painting": os.path.join(PAINTINGS, "morty.png"), "hero": "lyra",
        "note": "Morty, Greensong's dog, from the user's painting: a fawn mastiff with a wrinkled brow, a black mask over the muzzle, dark deep-set eyes, heavy black jowls, darker hanging ears and a cream chest. Four legs and a dog's walk.",
        "sources": [
            "The user's painting (head and chest): a fawn mastiff. A broad fawn skull",
            "  with a wrinkled brow, dark deep-set eyes, a black mask over the muzzle,",
            "  a big black nose, heavy black jowls hanging below the jaw, darker tan",
            "  ears hanging beside the face, a cream throat and chest.",
            "The brief: Greensong's dog. Draw him as a dog (four legs, a dog's walk).",
            "Size: a town pet, bigger than SF2's town cat (NPC sheet): head top on",
            "  row 5 from the front, his back on row 10-11 in profile, 21 px long.",
            "Guesses (the painting stops at his chest), for the user to confirm:",
            "  - a heavy mastiff body in the same fawn, the cream down his chest;",
            "  - thick legs, the paws fawn with the toes lit in cream;",
            "  - a long tail hanging low, plain fawn;",
            "  - no collar (the painting shows none);",
            "  - from behind, the ears hang either side of a plain fawn head.",
        ],
    },
    "cyrena": {
        "name": "Cyrena", "base": ("taya", 0), "base_name": "Taya (the slim woman with long hair down both sides and a long dress)",
        "painting": os.path.join(PAINTINGS, "cyrena.png"), "hero": "lyra",
        "note": "Cyrena, the water nymph, from the user's painting: all of water in teal and violet, flecked with stars, her hair swept back and flowing like water in teal, violet and magenta, a violet face, her eyes glowing pink.",
        "sources": [
            "The user's painting (head and shoulders, turned to her right): a figure all",
            "  of water in teal and violet, flecked with white stars; her hair swept back",
            "  from the brow and streaming behind her in teal, violet and magenta with",
            "  white crests; a violet face with teal light on the nose; her eyes glowing",
            "  pink; bare shoulders, teal in the light, violet and indigo in the shade.",
            "The brief: a water nymph whose body is translucent water in teal, violet",
            "  and blue, flecked with stars, her hair flowing like water; the spirit of",
            "  the spa's springs.",
            "Guesses (the painting stops at her shoulders), for the user to confirm:",
            "  - from the front, her hair falls beside her face and in front of her",
            "    shoulders to her waist (the painting shows it streaming behind her);",
            "  - her body is violet water, her arms bare at her sides;",
            "  - below her waist the water is blue, runs down slim and pools at the",
            "    ground; no feet show;",
            "  - from behind, her hair falls to her waist in the same teal streams;",
            "  - the stars: one on her shoulder or body, a couple in the water.",
        ],
    },
    "th0l": {
        "name": "Th0l", "base": ("bowie", 1), "base_name": "Bowie (the cloaked swordsman)",
        "painting": os.path.join(PAINTINGS, "th0l.png"), "hero": "lyra",
        "note": "Th0l, the drow, from the user's painting: grey skin, long white hair parted in the middle, long pointed ears, a heavy brow, a violet-grey cloak held by a red gem in silver at his throat, a sword upright at his side.",
        "sources": [
            "The user's painting (head and chest, facing us): grey skin; long straight",
            "  white hair parted in the middle, falling past his shoulders on both sides;",
            "  long pointed ears out through the hair; a heavy brow, dark eyes, a stern",
            "  mouth; a violet-grey cloak over his shoulders, held at the throat by a red",
            "  gem in a silver setting; a sword blade upright on his right (our left).",
            "The brief: a drow man, grey skin, white hair, dark armour with a red gem",
            "  at the collar, a sword.",
            "Guesses (the painting stops at his chest), for the user to confirm:",
            "  - under the cloak, plain dark armour (from the brief; its form is mine),",
            "    showing where the cloak opens below the gem;",
            "  - the cloak falls to his calves; dark armoured legs and boots below it;",
            "  - he carries the sword upright in his right hand as he walks, a plain",
            "    silver guard and grip (the painting shows only the blade);",
            "  - from behind, his hair falls over the cloak to the middle of his back.",
        ],
    },
    "sylvarie": {
        "name": "Sylvarie", "base": ("karna", 0), "base_name": "Karna (the woman in a long pale robe with long hair)",
        "painting": os.path.join(PAINTINGS, "sylvarie.png"), "hero": "lyra",
        "note": "Sylvarie, the elf, from the user's painting: long silver hair swept back from her brow, pointed ears pink at the tips, a warm face with pink lips, a pale robe, and a grey-blue head on her left shoulder.",
        "sources": [
            "The user's painting (head and shoulders, looking up to her left): long",
            "  silver hair with lavender in its shade, swept back from the brow and",
            "  falling past her shoulders; pointed ears out through it, pink at the",
            "  tips; warm skin, dark eyes, pink lips; a pale robe, cream with teal",
            "  shade, folded high around her throat; on her left shoulder a sleek",
            "  grey-blue head with a small eye, its neck curving behind her shoulder.",
            "The brief: an elf woman with long silver hair and a pale robe.",
            "Guesses (the painting stops at her shoulders), for the user to confirm:",
            "  - the grey-blue head on her shoulder: drawn as a small teal-grey shape",
            "    with an eye, on the same shoulder from behind, hidden in profile;",
            "    what it is (a snake? a clasp?) I can't tell from the painting;",
            "  - the robe runs to the floor with wide sleeves to her hands; no feet",
            "    show under it;",
            "  - from behind, her hair falls to her waist.",
        ],
    },
    "solara": {
        "name": "Solara", "base": ("kazin", 1), "base_name": "Kazin (the slim robed mage with a high collar)",
        "painting": os.path.join(PAINTINGS, "solara.png"), "hero": "lyra",
        "note": "Solara, the old sun elf, from the user's painting: a crown of light, white hair, bronze skin, blue lids and lips, a pale-blue mantle and high collar, red stoles on a gold tunic with a sun medallion, an orb of light raised in her gloved hand.",
        "sources": [
            "The user's painting (head and chest, facing us): an old elf woman; a",
            "  crown of light; white hair to her shoulders with a pale-blue streak on",
            "  her left; long ears out through it; bronze skin, blue lids, blue lips;",
            "  a tall pale-blue collar and mantle at her shoulders; red stoles edged",
            "  in gold over a gold tunic with a round sun medallion; purple below it;",
            "  her left hand raised in a black fingerless glove, an orb of light above.",
            "Guesses (the painting stops at her chest), for the user to confirm:",
            "  - below the medallion the robe is purple to the floor, the stoles",
            "    running down to the hem; no feet show;",
            "  - she walks with the orb raised in her left hand (in profile, held out",
            "    before her); her right hand at her side;",
            "  - from behind, the pale-blue mantle falls down her back to her calves,",
            "    purple below it, and her hair to below her shoulders.",
        ],
    },
    "gorba": {
        "name": "Gorba", "base": ("gerhalt", 1), "base_name": "Gerhalt (the armoured beastman)",
        "painting": os.path.join(PAINTINGS, "gorba.png"), "hero": "lyra",
        "note": "Gorba, the dragon-like guest who works as the Lily's smith (D-411), from the user's painting: a dragon's head in gold scales, dark horns sweeping back, spikes at the back of his head and under his jaw, a pale eye, a great steel pauldron trimmed in gold.",
        "sources": [
            "The user's painting (head and shoulder, in profile facing right): a",
            "  dragon's head in gold scales, the snout long; a pale eye under a heavy",
            "  brow; dark horns sweeping back; spikes along the back of the head and",
            "  under the jaw; a great steel pauldron trimmed in gold on his right",
            "  shoulder.",
            "The brief: a dragon-like guest who works as the Restful Lily's smith",
            "  (D-411).",
            "Guesses (the painting stops at his shoulder), for the user to confirm:",
            "  - he stands the heroes' height, built like an armoured warrior;",
            "  - under the pauldron, steel armour trimmed in gold, a dark belt, steel",
            "    greaves and dark boots; his left shoulder bare gold scales;",
            "  - his arms and hands are gold scales;",
            "  - no tail, and no smith's tools (a hammer or an apron would be mine).",
        ],
    },
}


def grass_scene(me, hero_id):
    """The game's own grass tile, 8 x 3 tiles, with the character beside an approved hero on the middle row."""
    from present_townsfolk import hero, tile
    hr = hero(hero_id)
    im = Image.new("RGBA", (24 * 8, 24 * 3))
    for j in range(3):
        for i in range(8):
            im.alpha_composite(tile("grass", (i + j) % 2), (i * 24, j * 24))
    for i, spr in enumerate([hr["down_a"], me["down_a"], me["right_a"], me["up_a"], me["left_a"], hr["left_a"],
                             me["down_b"], hr["right_a"]]):
        im.alpha_composite(spr, (i * 24, 24))
    return im


def sheet_path(pre, npc, h):
    """Painting-run sheets never overwrite: the next free pass number. The older entries keep pass 1."""
    n = 1
    while h.get("painting") and os.path.exists(os.path.join(SHEETS, "%s-%s-pass%d.png" % (pre, npc, n))):
        n += 1
    return os.path.join(SHEETS, "%s-%s-pass%d.png" % (pre, npc, n)), n


def main(npc):
    h = NPCS[npc]
    mod = importlib.import_module(h.get("module", "npc_" + npc.replace("-", "_")))
    fr = getattr(mod, h.get("build", "build"))()
    pal = getattr(mod, h.get("pal", "PAL"))
    frames = [G.to_image(fr[k], pal) for k in mod.ORDER]
    pre = h.get("prefix", "npc")
    if h["base"][0] == "enemy":
        # An SF2 enemy's map-size frames as the base (present_ch1's spec: name and frame map), e.g. Morty on the
        # cerberus: no class row, and the overlap check runs on the images (present_townsfolk.overlap_lines).
        import present_ch1 as PC
        base = PC.base_images(h["base"])
        name, row = h["base"][1], None
        where = h["base_name"]
    else:
        name, row = h["base"]
        base = [B.base_image(name, row, f) for f in range(8)]
        where = "%s, row %d" % (h["base_name"], row)
    hs, bs = strip_of(frames), strip_of(base)
    tmp = os.path.join(HERE, "out", "%s-%s-map.png" % (pre, npc))
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    hs.save(tmp)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        M.report([tmp])
        if row is None:
            from present_townsfolk import overlap_lines
            print("Base overlap: %s against the %s's map frames (enemies/%s.png)" % (os.path.basename(tmp), name, name))
            print("\n".join(overlap_lines(frames, base)))
        else:
            M.base_overlap(tmp, name, row)
    table = buf.getvalue().rstrip().split("\n")
    out, n = sheet_path(pre, npc, h)

    W, H = 1660, 1700
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    x0 = 32
    d.text((x0, 14), "%s map sprite, pass %d (24x24, SF2 order). Base body: Shining Force II %s (pose, proportions, walk timing only)"
           % (h["name"], n, where), fill=INK, font=F)
    d.text((x0, 38), h["note"], fill=DIM, font=FS)
    y = 66
    for title, im in (("%s, pass %d: 8x" % (h["name"], n), hs),
                      ("Base: %s (SEGA, reference only, not shipped): 8x" % (name if row is None else "%s r%d" % (name, row)), bs)):
        d.text((x0, y), title, fill=INK, font=FS)
        y += 18
        sheet.alpha_composite(G.preview(im, 8), (x0, y))
        for i, lab in enumerate(LABELS):
            d.text((x0 + i * 192 + 4, y + 194), lab, fill=DIM, font=FM)
        y += 192 + 22
    d.text((x0, y), "4x: %s (left), base (right)" % h["name"], fill=INK, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(hs, 4, grid=False), (x0, y))
    sheet.alpha_composite(G.preview(bs, 4, grid=False), (x0 + 768 + 32, y))
    y += 96 + 16

    top = y
    d.text((x0, y), "1x: %s, base" % h["name"], fill=INK, font=FS)
    sheet.alpha_composite(G.preview(hs, 1, grid=False), (x0, y + 22))
    sheet.alpha_composite(G.preview(bs, 1, grid=False), (x0 + 200, y + 22))
    if h.get("hero"):
        sc = grass_scene(dict(zip(mod.ORDER, frames)), h["hero"])
        d.text((x0, y + 60), "Beside %s (approved) on the game's grass tile: 1x, and 3x (about the phone's 2.6x)"
               % h["hero"].capitalize(), fill=INK, font=FS)
        sheet.alpha_composite(sc, (x0, y + 82))
        d.text((x0 + sc.width + 12, y + 90), "hero, then: down A, right A, up A,", fill=DIM, font=FM)
        d.text((x0 + sc.width + 12, y + 106), "left A, hero, down B, hero", fill=DIM, font=FM)
        sheet.alpha_composite(sc.resize((sc.width * 3, sc.height * 3), Image.NEAREST), (x0, y + 82 + sc.height + 10))
        dx = x0 + 620
    else:
        d.text((x0, y + 60), "On 3x3 grass (an original stand-in tile): 1x and 4x", fill=INK, font=FS)
        p = patch(frames[6])
        sheet.alpha_composite(p, (x0, y + 82))
        sheet.alpha_composite(p.resize((288, 288), Image.NEAREST), (x0 + 90, y + 82))
        sheet.alpha_composite(patch(frames[3]), (x0, y + 162))
        d.text((x0, y + 238), "right B, 1x", fill=DIM, font=FM)
        dx = x0 + 420
    d.text((dx, y), "Design sources", fill=INK, font=FS)
    sy = y + 22
    if h.get("painting"):
        por = Image.open(h["painting"]).convert("RGBA")
        if max(por.size) > 300:
            k = 300 / max(por.size)
            por = por.resize((round(por.width * k), round(por.height * k)), Image.LANCZOS)
        sheet.alpha_composite(por, (dx, sy))
        d.text((dx, sy + por.height + 4), "the user's painting (art-portrait/paintings/)", fill=DIM, font=FM)
        tx = dx + 320
    elif h.get("portrait"):
        por = Image.open(h["portrait"]).convert("RGBA").resize((300, 300), Image.LANCZOS)
        sheet.alpha_composite(por, (dx, sy))
        d.text((dx, sy + 304), "the old game's portrait (Archive, read-only)", fill=DIM, font=FM)
        tx = dx + 320
    else:
        tx = dx
    sheet.alpha_composite(G.preview(frames[6], 4, grid=False), (tx, sy))
    sheet.alpha_composite(G.preview(frames[2], 4, grid=False), (tx + 104, sy))
    sheet.alpha_composite(G.preview(frames[0], 4, grid=False), (tx + 208, sy))
    d.text((tx, sy + 100), "%s down A, right A, up A at 4x" % h["name"], fill=DIM, font=FM)
    mf = mono()
    for i, line in enumerate(h["sources"]):
        d.text((tx, sy + 126 + i * 15), line, fill=INK, font=mf)

    ty = top + 400
    d.text((x0, ty), "measure.py (a check, not a score)", fill=INK, font=FS)
    lines = table[2:]
    for i, line in enumerate(lines):
        d.text((x0, ty + 20 + i * 15), line, fill=INK, font=mf)
    bottom = max(ty + 20 + len(lines) * 15 + 20, sy + 330, sy + 126 + len(h["sources"]) * 15 + 20)
    sheet = sheet.crop((0, 0, W, min(H, bottom)))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    print("wrote", out, sheet.size)


if __name__ == "__main__":
    args = sys.argv[1:] or ["meris"]
    for npc in (list(NPCS) if args == ["--all"] else args):
        main(npc)
