"""Review sheet for a Chapter 1 monster's map sprite (pass 1). The monsters are original drawings, not reskins,
so there is no base row: beside the sprite sit the map-size frames of an SF2 enemy of the same kind, for size
and craft only. The sheet shows the sprite at 8x, 4x and 1x, on the grass patch, the design lines it was drawn
from, and the measure.py table (its ranges are the heroes'; a beast that is lower or simpler shows up there).

    python3 -I present_mon.py hellhound    ->  ishetar/.snaps/art/map/mon-hellhound-pass1.png
    (an entry may set "mod" when the art id differs from the module name)

The SF2 frames are read from the local enemy sheet at run time and only shown; the sheet lives in .snaps/.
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

import grid as G  # noqa: E402
import measure as M  # noqa: E402
from present import BG, DIM, F, FM, FS, INK, LABELS, grass_tile, mono, patch, strip_of  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(GAME, ".."))
ENEMIES = os.path.join(ROOT, "art-reference", "sf2", "enemies")

MONSTERS = {
    "hellhound": {
        "name": "Hellhound", "study": "hell-hound",
        "note": "An original black hound with a furnace in its throat: fire in its open jaws, ember-red eyes, embers smoking off its spine, bone claws. Walks as a quadruped: a stride and a gather.",
        "sources": [
            "monsters.json: a black hound with a furnace in its throat. Vessan's",
            "  favourite. Bite and fire breath; immune to burning.",
            "storyboard: Vessan's hellhounds guard the shrine road (B2, the den); their",
            "  hearts become the divine fire for Quetzi's soul surgery.",
            "SF2's Hell Hound (right) is three-headed; this one has one head, so it can",
            "  stand apart from the death dog's two.",
        ],
    },
    "death-dog": {
        "name": "Death Dog", "study": "cerberus",
        "note": "An original two-headed hunting hound on the hellhound's walking body: dun mangy fur, red eyes, gums and fangs, festering green drool. In profile the far head rides higher and further forward.",
        "sources": [
            "monsters.json: a two-headed hunting hound. Its bite festers. Immune to",
            "  poison.",
            "It shares the hellhound's body and walk (mon_hellhound.py): same build,",
            "  new heads and colours, so the den's two hounds read as kin but apart.",
            "SF2's Cerberus (right) is shown for size only.",
        ],
    },
    "divine-wisp": {
        "name": "Divine Wisp", "study": "dark-smoke",
        "note": "An original floating spark: a white core in pale gold light, tarnished at the edge and mossy with rot, Vessan's blue glow, two dark eyes; motes flicker around it. It bobs over a small detached shadow.",
        "sources": [
            "monsters.json: a spark of Vessan's rotten divinity. It mends its master, and",
            "  hunts anything that threatens him. Flying; touch and mend.",
            "storyboard B3: four sparks drift up to tend the elk; \"kill the healers first\".",
            "c1-shrine: \"Four sparks of light drift up to tend it.\"",
            "The rot and tarnish tie it to Vessan's palette; the eyes make it a hunter.",
        ],
    },
    "imp": {
        "name": "Imp", "study": "lesser-demon",
        "note": "An original small flying devil: red skin, bone horns, yellow eyes, a fanged grin, a pot belly, claws, a stinger tail, crimson bat wings. Its walk is a flap over a detached shadow.",
        "sources": [
            "monsters.json: a small flying devil. Darts in, stings, and flits away.",
            "  Skirmisher; flying.",
            "c1-gate: \"Alarm! Devils at the South Gate! Imps, a swarm of them!\"",
            "  Kivan: \"It stung me. It only stung a little.\"",
            "The flap follows Luke's (wings up in A, down in B), as the winged Azrael does.",
        ],
    },
    "lemure": {
        "name": "Lemure", "study": "mud-man",
        "note": "An original lump of molten-looking flesh: one lumpy head-and-body, two eye pits and a sagging mouth, stubby arms, a base melting into a puddle, hot cracks of glow. Its walk is an ooze: tall, then squashed.",
        "sources": [
            "monsters.json: the lowest of the devils: a slow lump of molten-looking",
            "  flesh that follows orders and nothing else. Brute; speed 1.",
            "monsters.json, spined devil: when it goes down it bursts, and lemures crawl",
            "  out of the husk.",
            "B1 at the South Gate: devils chasing Meris.",
        ],
    },
    "spined-devil": {
        "name": "Spined Devil", "study": "devil-soldier",
        "note": "An original bristling devil on the imp's body: a bruised red hide, yellow eyes, horns and fangs, a sawtooth mantle of bone quills over its shoulders and back. It walks on foot, bobbing 1 px.",
        "sources": [
            "monsters.json: a bristling devil that throws its spines. When it goes down",
            "  it bursts, and lemures crawl out of the husk. Hunter; on foot.",
            "It shares the imp's body (mon_imp.py), so B1's devils read as one family;",
            "  the quills replace the wings, since it walks.",
        ],
    },
    "ogre": {
        "name": "Branded Ogre", "study": "orc",
        "note": "An original hunched brute: a small head low between huge shoulders, a topknot, a heavy brow, tusks; a gold celestial brand on one shoulder and a red infernal brand on the other; a hide loincloth; a club dragging from one hand.",
        "sources": [
            "monsters.json: a hunting-path ogre branded with a celestial and an infernal",
            "  mark. Hits hard and talks big. Brute; speed 0.",
            "c1-paths: the toll's challenge before O1, and its question.",
            "The two brands sit one on each shoulder, so both read from front and back.",
        ],
    },
    "grue": {
        "name": "Starspawn Grue", "study": "ooze",
        "note": "An original bloated starspawn that is mostly mouth: no eyes, brow creases over a grin of teeth, a glowing lure on a stalk, glowing specks on a violet hide, four stubby clawed legs. In profile the lure arcs forward over the open jaws.",
        "sources": [
            "monsters.json: a small, bloated thing from the skyrock. It darts out of the",
            "  dark and bites. Skirmisher; Gnash (a frantic bite).",
            "c2-hollow: the farmsteads shake with starspawn, under a bruised dusk.",
            "The lure is mine: a thing that darts from the dark, drawn as an anglerfish.",
            "The three starspawn share one violet-and-glow palette and differ in shape:",
            "  the grue a ball, the mangler wide arms on long legs, the seer a tall bulb.",
        ],
    },
    "mangler": {
        "name": "Starspawn Mangler", "study": "worm",
        "note": "An original four-armed starspawn: the upper pair of claws raised, the lower pair reaching out, a banded chitin torso with glowing eyes and bone mandibles, riding the front of a centipede's body. From the front its legs fan out on both sides; in profile the body runs back along the ground on a row of legs.",
        "sources": [
            "monsters.json: four arms on a centipede's legs. It tears whatever it can",
            "  reach. Brute; Four-Armed Rend (four arms, four chances to tear).",
            "c2-hollow: the farmsteads shake with starspawn.",
            "It shares the grue's palette and the light pass (mon_kit.light), and is the",
            "  widest of the three: 24 px, arms and legs to the frame's edges.",
        ],
    },
    "star-seer": {
        "name": "Starspawn Seer", "study": "odd-eye",
        "note": "An original starspawn caster: a tall bulb of a head covered in small eyes, one great glowing eye in the middle, veins between more eyes on its back, over a fringe of drifting tentacles with glowing tips. It hovers: each B frame rides 1 px higher and the tentacles sway.",
        "sources": [
            "monsters.json: a starspawn with too many eyes, watching from the back.",
            "  Caster; Cold Gaze (a beam of starlight from range 3).",
            "c2-hollow: the farmsteads shake with starspawn.",
            "The great eye's glow is the grue's lure colour: the starlight it shoots.",
            "  The tallest of the three starspawn and the narrowest at the foot.",
        ],
    },
    "ghoul": {
        "name": "Ghoul", "study": "zombie",
        "note": "An original ghoul, one of Kareth's banner dead: a gaunt, pallid corpse crouched low, its head hung between hunched shoulders, long arms dragging their claws, ribs and spine showing, glowing eyes and bared teeth, the rag of a crimson tabard at its waist.",
        "sources": [
            "monsters.json: one of the banner's dead, still hungry. Its claws numb the",
            "  limbs. Brute; Numbing Claw (may Hold for 1 turn); immune to poison.",
            "c2-vale: the banner's buried dead slump back into the earth, one rank at a",
            "  time. The crimson rag is Kareth's colour (his gambeson, npc_kareth.py).",
            "It crouches low and wide; the ghast beside it stands upright and tall.",
        ],
    },
    "ghast": {
        "name": "Ghast", "study": "zombie",
        "note": "An original ghast: a ghoul that kept more of its mind, standing upright in its rusted mail coif and the tattered crimson cloak of Kareth's banner, one claw raised, ember eyes in a gaunt bruised face, its stench rising off it in green curls.",
        "sources": [
            "monsters.json: a ghoul that kept more of its mind and all of its stench.",
            "  Hunter; Stench Claw (a claw and a reek that locks the limbs).",
            "c2-vale: the banner's buried dead. The coif and cloak are what 'kept more",
            "  of its mind' looks like here: it still dresses as a soldier.",
            "Upright, coifed, violet and ember-eyed, where the ghoul crouches bald and green.",
        ],
    },
    "lieutenant": {
        "name": "Kareth's Lieutenant", "study": "skeleton",
        "note": "An original flaming skeleton, the boss at the ford: a legionnaire's bronze helm with a crimson transverse crest, ember eyes in the skull, bronze pauldrons and greaves, the crimson sash and strips of Kareth's banner, a burning sword held upright in one hand and a fireball in the other, fire licking up behind the helm.",
        "sources": [
            "monsters.json: a flaming skeleton who never learned his captain had fallen.",
            "  He knits himself back together every round until doused with holy water.",
            "  Ember Blade (a burning sword in a dead hand); Fireball; immune to burning.",
            "c2-stream: a legionnaire's skull rolls from the ash and clacks to attention.",
            "  After: his blackened spear lies bright on the stones (Verity's Edge).",
            "The spear isn't drawn: the sprite carries the sword his abilities name.",
        ],
    },
    "giant-crocodile": {
        "name": "Giant Crocodile", "study": "lizardman",
        "note": "An original river-lurker, long and low: in profile it fills the frame from tail to snout, ink-studded scutes down its back, a yellow eye on a bump, a cream belly, jagged teeth along a long jaw, short splayed legs. From the front the snout comes at you down the frame; from behind, a spine ridge down to a swinging tail.",
        "sources": [
            "monsters.json: a river-lurker as long as a cart. It clamps, drags and",
            "  rolls; whatever it holds goes under. Brute; Death Roll (may Root).",
            "c3-river: the first crocodile breaks the surface like a log that learned",
            "  to hate. A crocodile clamps onto Thump's leg and drags.",
            "Mud olive and cream, where the giant snake beside it is green and gold.",
        ],
    },
    "giant-snake": {
        "name": "Giant Snake", "study": "hydra",
        "note": "An original teal-and-gold banded python lying in two coils, its neck rising in an S to a wedge head with red eyes and a cream throat, its forked tongue flicking out. It sways between the A and B frames, the tongue in and out.",
        "sources": [
            "monsters.json: thick as a thigh and quiet in the reeds. Its bite leaves a",
            "  slow poison. Skirmisher; Venom Bite (may Poison for 2 turns).",
            "c3-river: the Myreshade, with the crocodiles.",
            "Teal rather than grass green so it reads on grass at 1x; gold bands, not",
            "  Solara's dark diamonds, and no torso: only a coil is shared with her.",
        ],
    },
    "greensong": {
        "name": "Greensong", "study": "witch",
        "note": "An original stout night hag, the coven's eldest and cook: blue skin, small horns through a wild white mane, red eyes either side of a long nose, a grin, a plum dress under a lovely white apron with pink frills, one fist on her hip and a ladle raised. The widest of the three hags.",
        "sources": [
            "monsters.json: the eldest 'sister' and the cook: a night hag in a lovely",
            "  apron. Morty is her dog. Boss; Hag's Claws, Cruel Whisper.",
            "npcs.json: the Lily's cook, and a hag. Her apron is always clean.",
            "c4-cellar: Greensong cooks. Azirsa hosts. Morgana paints.",
            "Three hags, three shapes: Greensong a wide bell with a ladle, Azirsa tall",
            "  with her arms raised to the sun, Morgana small and hunched with a brush.",
        ],
    },
    "azirsa-hag": {
        "name": "Azirsa, Hag", "study": "dark-madam",
        "note": "An original hag form for the sun-saluting host: tall and thin, both arms stretched up in the salutation past the brim of her cream sun hat (gone ragged, its rose wilted), lank straw hair, sallow green-grey skin, green eyes over a hungry grin, a faded ochre robe with a ragged hem.",
        "sources": [
            "monsters.json: the sun-saluting host, with a hag's hunger underneath. She",
            "  mends her sisters with what she drains. Support; Borrowed Beauty; Sun",
            "  Salutation (a radiant stretch that drains everyone close).",
            "c3-lily: guests raise their arms to the morning; with every breath they",
            "  pale a shade, and Azirsa glows a shade brighter.",
            "From her portrait (art-portrait/azirsa.py): the cream sun hat and its rose,",
            "  the gold hair and robe, the lawn-green eyes, all gone to rot.",
        ],
    },
    "morgana-hag": {
        "name": "Morgana, Hag", "study": "witch",
        "note": "An original hag form for the youngest sister and painter: small and hunched, a rose beret cocked over bushy plum curls, mauve skin, a long nose, gold eyes and a smug grin, a paint-spattered rose smock, a long brush raised like a wand and her palette in the other hand.",
        "sources": [
            "monsters.json: the youngest sister and the painter, fond of her own",
            "  cleverness. She has diplomatic immunity, she says. Caster; boss; flees at",
            "  zero. Hag's Claws, Cruel Whisper.",
            "c4-cellar: Morgana paints, and everyone sits for Morgana; the youngest and",
            "  the vainest. Her easel on the Lily's lawn.",
            "From her portrait (art-portrait/morgana.py): the rose beret and smock, the",
            "  plum curls, the gold, the brush.",
        ],
    },
    "morty": {
        "name": "Morty", "study": "hell-hound",
        "note": "Greensong's hellhound, on the Chapter 1 hellhound's body: a pink frilled collar in her apron pink with a gold tag, his tongue lolling out of the furnace, a tail held up and wagging with an ember at its tip, and fur a step lighter so his head reads against the outline.",
        "sources": [
            "monsters.json: Greensong's hellhound, and a very good boy to anyone she",
            "  likes. Brute; Morty's Bite (a good dog, in the worst sense); Hellhound",
            "  Breath; immune to burning. Its art id is 'hellhound': this sheet needs 'morty'.",
            "c4-lily: Morty growls. On the mantel, a stone gargoyle opens its eyes.",
            "The body and walk are mon_hellhound.py's, which still builds unchanged.",
        ],
    },
    "gargoyle": {
        "name": "Gargoyle", "study": "gargoyle",
        "note": "An original crouching stone grotesque: wings folded up behind its shoulders to two points, horns, a heavy brow over amber eyes, fangs, forearms planted with claws, haunches drawn up, cracks and moss on the stone. It creeps in its crouch.",
        "sources": [
            "monsters.json: a parlor ornament that was never ornamental. It does not",
            "  move until you do. Guard; Stone Claws (granite talons); immune to poison.",
            "c4-lily: on the mantel, a stone gargoyle opens its eyes.",
            "The wings stay folded (an ornament's pose), apart from the imp's spread",
            "  wings and the spined devil's quills; SF2's Gargoyle (right) spreads its.",
        ],
    },
    "hyena": {
        "name": "Hag-Hyena", "study": "evil-beast",
        "note": "An original spotted hyena, what a fallen hag becomes: its back sloping from high, maned shoulders to a low rump, round ears, yellow hag's eyes, jaws thrown open in a laugh, a rag of plum dress still caught round its neck.",
        "sources": [
            "monsters.json: what a fallen hag becomes when the coven gives out. It is",
            "  still laughing. Skirmisher; Cackling Bite (the laugh is the worse part).",
            "c4-lily: Greensong crumples, and her curse-laugh turns into a hyena's.",
            "  Azirsa's glow gutters. She drops to all fours and cackles.",
            "The plum rag is Greensong's dress. Tawny, spotted and sloped, apart from",
            "  the dark, level-backed hounds (hellhound, death dog, Morty).",
        ],
    },
    # Chapter 5 (pass 1)
    "ethereal-scorpion": {
        "name": "Ethereal Scorpion", "study": "huge-rat",
        "note": "An original pale violet scorpion, half in another world: claws forward with the jaws open, two pink eyes, the tail arched over its back to a pink stinger, cyan glints scattered over the chitin (thicker toward the tail). Two start hidden; this is the seen state.",
        "sources": [
            "monsters.json: a scorpion half in another world: it blinks out, and in",
            "  again at your elbow. Skirmisher; Phase Sting (poisons).",
            "c5-garden: pale scorpions blink in and out of the hedges, half in this",
            "  world and half in another.",
            "palace-garden: four, two of them hidden until adjacent or damaged.",
            "SF2 has no scorpion; its Huge Rat (right) is shown for size only.",
        ],
    },
    "invisible-stalker": {
        "name": "Invisible Stalker", "study": "dark-smoke",
        "note": "An original air hunter as the shimmer that shows when it is seen: a small head with pale eyes sunk into broad shoulders of wind, ink swirls winding across it, arms of gust ending in heavy fists, the lower body a whirlwind that never touches the ground. It starts hidden.",
        "sources": [
            "monsters.json: a hunter of air. Nobody has ever seen one. Nobody has",
            "  needed to twice. Hunter, flying; Unseen Blow (a blow from empty air).",
            "c5-garden: something larger moves through the topiary, and the leaves",
            "  bend where it steps. / The stalker's shimmer goes out like a lamp.",
            "palace-garden: hidden until an ability, damage or adjacency shows it.",
            "Pale, cool and swirled so it reads as the garden showing through; SF2's",
            "  Dark Smoke (right) for size.",
        ],
    },
    "elemental-warrior": {
        "name": "Elemental Warrior", "study": "golem",
        "note": "An original soldier of flame and slag: a head of fire with white-hot eyes and no face, broad black slag plates split by glowing magma seams, heavy fists, thick legs, a broad blade of coals held low and angled out from its right fist.",
        "sources": [
            "monsters.json: a soldier of flame and slag, called up in the deep to",
            "  guard what the mine is hiding. Brute; Ember Blade (living coals, burns).",
            "c5-goldwarren: a figure of slag and flame holds a bound dwarf by the",
            "  collar. / The warrior folds into slag, and the cavern is darker for it.",
            "Apart from Kareth's lieutenant (bone, bronze, a sword held upright): dark,",
            "  bulky and faceless, the blade held low. SF2's Golem (right) for size.",
        ],
    },
    "earth-elemental-knight": {
        "name": "Earth Elemental Knight", "study": "golem",
        "note": "An original knight of fitted sandstone, every block set off by an ink mortar line: a bucket helm with amber eyes in the visor slit, broad block pauldrons, a huge stone fist, a kite shield inlaid with moss.",
        "sources": [
            "monsters.json: fitted stone in the shape of a knight. It waited in the",
            "  wall until the party was past. Guard; Stone Hammer (a fist of fitted",
            "  stone).",
            "goldwarren-cavern: one knight, asleep until the party comes near.",
            "Warm sandstone, apart from the gargoyle's grey and the elemental",
            "  warrior's black slag. SF2's Golem (right) for size.",
        ],
    },
    "auromvax": {
        "name": "Auromvax", "study": "evil-beast",
        "note": "An original golden metal-eater: a pangolin of overlapping gold scales with a high arched back, a long toothed snout, a white eye, two feathered antennae that taste for metal with raw magic sparking at their tips, short legs and a heavy tail.",
        "sources": [
            "monsters.json: a golden metal-eater, thought extinct. What it eats, it",
            "  bursts into raw magic. Hunter; Metal-Eater Bite (teeth that have eaten",
            "  a mine) and Raw Magic (the metal it ate, let out as light).",
            "c5-goldwarren: something golden and scaled has been eating my tunnels.",
            "The feathered antennae are a rust monster's; the sparks are the raw magic.",
            "  SF2's Evil Beast (right) for size.",
        ],
    },
    "fire-mephit": {
        "name": "Fire Mephit", "study": "lesser-demon",
        "note": "An original cinder imp: a crest of three flame tongues, white-hot eyes and a toothy grin, a small ember body with its legs tucked, little charcoal bat wings, and its message, a rolled scroll with a red seal, clutched in one hand. It hovers over a small shadow.",
        "sources": [
            "monsters.json: a cinder imp with a message to carry, and no wish to stay",
            "  for the reply. Skirmisher, flying, flees at zero; Cinder Claws.",
            "c5-goldwarren: it spits a fistful of cinders and is gone up the shaft. /",
            "  One mephit is still in the cavern, blinded, backed against a wall.",
            "The scroll is the message. Small, orange and charcoal-winged, apart from",
            "  Chapter 1's imp (red, big crimson wings). SF2's Lesser Demon for size.",
        ],
    },
    "brimstone-lemure": {
        "name": "Brimstone Lemure", "study": "mud-man",
        "note": "An original design on Chapter 1's lemure: the same slumped lump, its flesh turned to an ash-and-sulphur crust with burning orange cracks, sulphur crystals broken over the crust, and three small flames licking off its head.",
        "sources": [
            "monsters.json: a lump of the lowest devil, called up and left to burn.",
            "  Brute; Brimstone Fist. Two of Assam's four devils at B12 (canal-shrine).",
            "c6-canal: his shadow stands up without him, and four devils climb off",
            "  its edges.",
            "On mon_lemure.py's frames: ash and sulphur after the game's placeholder,",
            "  so it reads apart from Chapter 1's orange lemure. SF2's Mud Man for size.",
        ],
    },
    "pit-imp": {
        "name": "Pit Imp", "study": "lesser-demon",
        "note": "An original design on Chapter 1's imp: a charcoal hide cracked with embers, bat wings of glowing ember membrane, horns, claws and stinger burning pale, and the fanged mouth opened into a full row of teeth: the one that laughs.",
        "sources": [
            "monsters.json: a cinder with wings and a sting. It is the one that laughs.",
            "  Skirmisher, flying; Pit Sting. Two of Assam's four devils at B12.",
            "c6-canal: Rooker's Hideous Laughter curls the minions up in fits.",
            "On mon_imp.py's frames: charcoal and ember, apart from Chapter 1's imp (red",
            "  body, crimson wings) and the mephit (orange body, charcoal wings).",
            "  The placeholder's crimson is left for the wings. SF2's Lesser Demon for size.",
        ],
    },
    # Chapter 7, the Firewatch island (B13 courtyard, B14 night-siege)
    "undead-tyrannosaur": {
        "name": "Undead Tyrannosaur", "study": "white-dragon",
        "note": "An original design, 48x48 (two cells by two): a dead tyrannosaur in rotted olive hide, torn away at the shoulder (bare blade), the flank (a cage of ribs) and half the face (bare skull round a yellow eye), jaws hanging open on all its teeth, tiny arms.",
        "sources": [
            "monsters.json: a tyrannosaur, long dead and walking anyway. Wet bone shows",
            "  at the shoulder. It runs when the holy light bites. Brute; Rex Bite, Rex",
            "  Tail. B13 courtyard (round 3, through the wall) and B14 night-siege.",
            "c7-fort: \"Something enormous steps through. It has all its teeth and about",
            "  half its skin.\" / \"The jaws close on Thump and lift.\"",
            "Drawn 48x48: at 24x24 it would stand no taller than Thump. The engine needs",
            "  large-monster support to use it. SF2's White Dragon for size.",
        ],
    },
    "peryton": {
        "name": "Peryton", "study": "griffin",
        "note": "An original design: a stag's head and antlers, red eyes, a buff muzzle and chest, the deer's forelegs and hooves, on a great bird's body with tawny feathered wings, a tail fan and tucked talons. It hovers over its shadow; the walk is a wingbeat.",
        "sources": [
            "monsters.json: a stag with a bird's wings and a man's shadow. It takes",
            "  hearts, and it does not care whose. Hunter, flying; Peryton Gore. Flees.",
            "c7-siege: \"The peryton drops out of the dark, and it is not looking at the",
            "  party. It rakes the master across the back.\"",
            "Tawny, buff and bone after the game's placeholder; the red eyes are mine.",
            "  The man's shadow isn't drawn (the shadow is SF2's flat lozenge). SF2's",
            "  Griffin for size.",
        ],
    },
}


def enemy_frames(name):
    """The small (map-size) sprites on an SF2 enemy sheet: 8-connected blobs, not the sheet's background
    colour, whose box fits 26x26; each pasted bottom-centred into a 24x24 cell (oversized ones cropped)."""
    im = Image.open(os.path.join(ENEMIES, name + ".png")).convert("RGB")
    W, H = im.size
    px = im.load()
    bg = px[0, 0]
    seen, boxes = set(), []
    for y in range(H):
        for x in range(W):
            if (x, y) in seen or px[x, y] == bg:
                continue
            st, pts = [(x, y)], []
            seen.add((x, y))
            while st:
                a, b = st.pop()
                pts.append((a, b))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        p = (a + dx, b + dy)
                        if 0 <= p[0] < W and 0 <= p[1] < H and p not in seen and px[p] != bg:
                            seen.add(p)
                            st.append(p)
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            w, h = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
            if 8 <= w <= 26 and 8 <= h <= 26 and len(pts) > 60:
                boxes.append((min(ys), min(xs), w, h))
    out = []
    for y, x, w, h in sorted(boxes):
        cell = Image.new("RGBA", (24, 24))
        src = im.crop((x, y, x + w, y + h)).convert("RGBA")
        sp = src.load()
        for j in range(src.height):
            for i in range(src.width):
                if sp[i, j][:3] == bg:
                    sp[i, j] = (0, 0, 0, 0)
        cell.alpha_composite(src.crop((0, 0, min(24, w), min(24, h))), (max(0, (24 - w) // 2), max(0, 24 - h)))
        out.append(cell)
    return out


def big_metrics(mod, fr):
    """measure.py's per-frame numbers for a sprite larger than 24x24 (its frames are read at their own size)."""
    n = mod.SIZE
    old = M.N
    M.N = n
    try:
        ms = []
        for k in mod.ORDER:
            im = mod.image(fr[k])
            px = im.load()
            f = [[px[x, y][:3] if px[x, y][3] else None for x in range(n)] for y in range(n)]
            ms.append(M.metrics(f))
    finally:
        M.N = old
    lines = ["%s (%d frames of %dx%d; the ranges in the 24x24 sheets are SF2's heroes')" % (mod.__name__, len(ms), n, n),
             "%-12s %18s" % ("metric", "ours (mean, min-max)"), "-" * 34]
    for key in M.KEYS:
        v = [m[key] for m in ms]
        lines.append("%-12s %5.1f (%s-%s)" % (key, sum(v) / len(v), M.fmt(min(v)).strip(), M.fmt(max(v)).strip()))
    return lines


def main_big(mon, h, mod):
    """The review sheet for a multi-tile monster (48x48): 4x, 2x and 1x, a 4x4 grass patch beside Lyra for scale,
    an SF2 enemy's map-size frames for size, the design lines and the numbers."""
    n = mod.SIZE
    fr = mod.build()
    hs = mod.strip(fr)
    frames = [hs.crop((i * n, 0, i * n + n, n)) for i in range(8)]
    tmp = os.path.join(HERE, "out", "mon-%s-map.png" % mon)
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    hs.save(tmp)
    study = enemy_frames(h["study"])
    ss = strip_of(study) if study else Image.new("RGBA", (24, 24))
    W, H = 1660, 1400
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    x0 = 32
    d.text((x0, 14), "%s map sprite, pass 1 (%dx%d, two cells by two; SF2 order). An original design: no SF2 base" % (h["name"], n, n), fill=INK, font=F)
    d.text((x0, 38), h["note"], fill=DIM, font=FS)
    y = 66
    d.text((x0, y), "%s, pass 1: 4x" % h["name"], fill=INK, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(hs, 4, grid=False), (x0, y))
    for i, lab in enumerate(LABELS):
        d.text((x0 + i * n * 4 + 4, y + n * 4 + 2), lab, fill=DIM, font=FM)
    y += n * 4 + 22
    d.text((x0, y), "2x and 1x", fill=INK, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(hs, 2, grid=False), (x0, y))
    sheet.alpha_composite(G.preview(hs, 1, grid=False), (x0 + n * 16 + 24, y + 24))
    y += n * 2 + 16
    d.text((x0, y), "Size and craft study only (SEGA, not a base, not shipped): SF2's %s, its map-size frames at 4x and 1x" % h["study"], fill=DIM, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(ss, 4, grid=False), (x0, y))
    sheet.alpha_composite(G.preview(ss, 1, grid=False), (x0 + ss.width * 4 + 24, y + 36))
    y += 96 + 16
    top = y
    d.text((x0, y), "On 4x4 grass beside Lyra: 1x, and 3x", fill=INK, font=FS)
    import lyra
    ly = G.to_image(lyra.build("A")["down_a"], lyra.PAL)
    pt = Image.new("RGBA", (96, 96))
    t = grass_tile()
    for j in range(4):
        for i in range(4):
            pt.alpha_composite(t, (i * 24, j * 24))
    p1, p2 = pt.copy(), pt.copy()
    for p, f in ((p1, frames[6]), (p2, frames[2])):
        p.alpha_composite(f, (24, 24))
        p.alpha_composite(ly, (72, 48))
    sheet.alpha_composite(p1, (x0, y + 22))
    sheet.alpha_composite(p2, (x0, y + 126))
    sheet.alpha_composite(p1.resize((288, 288), Image.NEAREST), (x0 + 110, y + 22))
    dx = x0 + 470
    d.text((dx, y), "Design sources", fill=INK, font=FS)
    mf = mono()
    for i, line in enumerate(h["sources"]):
        d.text((dx, y + 22 + i * 15), line, fill=INK, font=mf)
    ty = y + 22 + len(h["sources"]) * 15 + 20
    d.text((dx, ty), "measure.py's numbers (a check, not a score; no SF2 hero range applies at 48x48)", fill=INK, font=FS)
    lines = big_metrics(mod, fr)
    for i, line in enumerate(lines):
        d.text((dx, ty + 20 + i * 15), line, fill=INK, font=mf)
    bottom = max(top + 330, ty + 20 + len(lines) * 15 + 20)
    sheet = sheet.crop((0, 0, W, min(H, bottom)))
    out = os.path.join(GAME, ".snaps", "art", "map", "mon-%s-pass1.png" % mon)
    sheet.save(out)
    print("wrote", out, sheet.size)


def main(mon):
    h = MONSTERS[mon]
    mod = importlib.import_module("mon_" + h.get("mod", mon).replace("-", "_"))
    if getattr(mod, "SIZE", 24) != 24:
        return main_big(mon, h, mod)
    fr = mod.build()
    frames = [G.to_image(fr[k], mod.PAL) for k in mod.ORDER]
    hs = strip_of(frames)
    study = enemy_frames(h["study"])
    ss = strip_of(study) if study else Image.new("RGBA", (24, 24))
    tmp = os.path.join(HERE, "out", "mon-%s-map.png" % mon)
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    hs.save(tmp)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        M.report([tmp])
    table = buf.getvalue().rstrip().split("\n")

    W, H = 1660, 1300
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    x0 = 32
    d.text((x0, 14), "%s map sprite, pass 1 (24x24, SF2 order). An original design: no SF2 base" % h["name"], fill=INK, font=F)
    d.text((x0, 38), h["note"], fill=DIM, font=FS)
    y = 66
    d.text((x0, y), "%s, pass 1: 8x" % h["name"], fill=INK, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(hs, 8), (x0, y))
    for i, lab in enumerate(LABELS):
        d.text((x0 + i * 192 + 4, y + 194), lab, fill=DIM, font=FM)
    y += 192 + 22
    d.text((x0, y), "4x and 1x", fill=INK, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(hs, 4, grid=False), (x0, y))
    sheet.alpha_composite(G.preview(hs, 1, grid=False), (x0 + 768 + 24, y + 36))
    y += 96 + 16
    d.text((x0, y), "Size and craft study only (SEGA, not a base, not shipped): SF2's %s, its map-size frames at 4x and 1x" % h["study"], fill=DIM, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(ss, 4, grid=False), (x0, y))
    sheet.alpha_composite(G.preview(ss, 1, grid=False), (x0 + ss.width * 4 + 24, y + 36))
    y += 96 + 16

    top = y
    d.text((x0, y), "On 3x3 grass: down A at 1x and 4x, right A at 1x", fill=INK, font=FS)
    p = patch(frames[6])
    sheet.alpha_composite(p, (x0, y + 22))
    sheet.alpha_composite(p.resize((288, 288), Image.NEAREST), (x0 + 90, y + 22))
    sheet.alpha_composite(patch(frames[2]), (x0, y + 102))
    dx = x0 + 420
    d.text((dx, y), "Design sources", fill=INK, font=FS)
    mf = mono()
    for i, line in enumerate(h["sources"]):
        d.text((dx, y + 22 + i * 15), line, fill=INK, font=mf)
    ty = y + 22 + len(h["sources"]) * 15 + 20
    d.text((dx, ty), "measure.py (a check, not a score; the ranges are SF2's heroes)", fill=INK, font=FS)
    lines = table[2:]
    for i, line in enumerate(lines):
        d.text((dx, ty + 20 + i * 15), line, fill=INK, font=mf)
    bottom = max(top + 330, ty + 20 + len(lines) * 15 + 20)
    sheet = sheet.crop((0, 0, W, min(H, bottom)))
    out = os.path.join(GAME, ".snaps", "art", "map", "mon-%s-pass1.png" % mon)
    sheet.save(out)
    print("wrote", out, sheet.size)


if __name__ == "__main__":
    args = sys.argv[1:] or ["hellhound"]
    for mon in (list(MONSTERS) if args == ["--all"] else args):
        main(mon)
