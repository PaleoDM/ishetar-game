"""The training dummy's 24x24 map sprite, pass 1, FRONT VIEW ONLY (the down A frame; D-059: no other frame until the
user approves the front). The arena's wooden dummies (tools/art-tiles/arena.py): one body and three props, so one
art id each, as the Seven Eyes cultists are one body with three kinds (mon_seven_eyes.py):

  training-dummy          the bare body                      (`build("bare")`)
  training-dummy-sword    a sword held up in its right hand  (`build("sword")`)
  training-dummy-bow      a bow held in its left hand        (`build("bow")`)
  training-dummy-hat      a pointed mage hat on its head     (`build("hat")`)

What each dummy does isn't decided; the names only say what it carries.

The user's design: a wooden training dummy "based on the Shining Force crossbow archer bc they have skinny legs and
could look like a wooden dummy", then "a combo of Death Archer and Zombie". Two SF2 bases (D-103), read from
art-reference/sf2/enemies/ (their map-size frames, the block at the top right of each sheet):
- the body on the Death Archer's down frame: its height and narrow frame, the head on top of a short trunk with no
  neck, the skinny legs standing apart on the shadow;
- the arms on the Zombie's down frame: stiff, held straight out from the shoulders to the frame's sides with the
  hands at the ends, the Zombie's span (columns 2 to 21).
Everything is repainted in wood and straw, with no face. The head is a burlap SACK stuffed with straw and tied off with
a cord at the neck (not a coil of rope): a round tan mass reads as a head at 1x where a rope coil reads as a knot, it
gives the mage hat something to sit on, and the rope still shows, as the tie that makes the neck line. The bare body
is the shared base of the three; it has an art id of its own only in case a bare dummy is wanted.

Drawn as keyed grids to the map-sprite grammar on mon_kit.py's layers and light: raw layers with their inner ink by
hand, each outlined on its own by stack(), lit from the upper left by mon_kit.light(), the drop shadow last.

    python3 -I mon_training_dummy.py                 # writes out/mon-training-dummy-front.png (the four, down A)
    python3 -I mon_training_dummy.py sword           # ASCII of one kind's down A
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym  # noqa: E402
G = K.G

KINDS = ["bare", "sword", "bow", "hat"]
ART_ID = {"bare": "training-dummy", "sword": "training-dummy-sword", "bow": "training-dummy-bow", "hat": "training-dummy-hat"}

# One palette for all four (15-bit: every channel a multiple of 8). Each material is a mid tone with a lit and a shade
# from mon_kit.light(), black its third tone (the grammar's rule 3):
#   C c     burlap: the sack head (mid, lit); its shade is the wood's mid W (materials share tones, rule 3)
#   Y y Z   straw: the bound trunk, the hands, the stuffing under the hem (mid, lit, shade)
#   W w V   wood: the arms, the legs, the bow, the cords that bind the straw (mid, lit, shade)
#   M E     steel: the sword's blade (mid, and its lit edge; E is also the bowstring)
#   H h k   the hat: a faded violet, kept apart from Rooker's navy hat (mid, lit, shade)
PAL = {
    "#": 0x000000,
    "C": 0xC0A070, "c": 0xE8D0A0,
    "Y": 0xD8A830, "y": 0xF8E070, "Z": 0xA07018,
    "W": 0x986028, "w": 0xC88848, "V": 0x603818,
    "M": 0x9098A8, "E": 0xF0F0F8,
    "H": 0x7050A8, "h": 0xA080D0, "k": 0x483070,
}
MATS = [("C", "c", "W"), ("Y", "y", "Z"), ("W", "w", "V"), ("H", "h", "k")]
SHADOW = {21: (6, 18), 22: (6, 18), 23: (7, 17)}  # the Death Archer's flat lozenge, centred on column 12

# ---------------------------------------------------------------- the body (base: the Death Archer's down frame)
# The head: a burlap sack stuffed round, 7 px across (9 with its outline) and 8 rows tall, tied off at the neck with a
# cord: the neck line. The trunk: a bundle of straw a step narrower than the head, bulging at the chest, bound with a
# cord at the waist, its stalks splaying out under the binding in tufts. Two skinny wooden legs, 1 px of wood each,
# stand apart on little feet, as the Death Archer's do. No face.
BODY = sym(1,
    "..........CCC",   # 1   the sack, round on top
    ".........CCCC",   # 2
    ".........CCCC",   # 3   7 across
    ".........CCCC",   # 4
    ".........CCCC",   # 5
    ".........CCCC",   # 6
    ".........CCCC",   # 7
    "..........CCC",   # 8   gathered under the chin
    "...........WW",   # 9   the cord at the neck
    ".........YYYY",   # 10  the straw trunk, the chest
    ".........YYYY",   # 11
    "..........YYY",   # 12
    "..........WWW",   # 13  the cord at the waist
    "..........YYY",   # 14
    ".........Y.YY",   # 15  the stalks splay out
    "........Y...Y",   # 16
    "..........W..",   # 17  the legs
    "..........W..",   # 18
    "..........W..",   # 19
    ".........W...",   # 20
    "........WW...",   # 21  the feet
)
# inner marks by hand: stalk lines down the straw (its shade, between the lit left and the shaded right that
# mon_kit.light() gives), the cords' knots on the viewer's right, and the sack's stitched seam, a dashed line of its
# shade down its right side (off the middle, so nothing on the sack reads as a face)
BODY = K.touch(BODY, {(11, 11): "Z", (13, 10): "Z", (12, 14): "Z", (13, 9): "V", (14, 13): "V",
                      (15, 16): ".", (16, 16): "Y", (13, 2): "W", (13, 4): "W", (13, 6): "W"})

# ---------------------------------------------------------------- the arms (base: the Zombie's down frame)
# A wooden crossbar through the shoulders, held straight out to both sides like the Zombie's stiff arms, over his
# span (columns 2 to 21); each hand is a tuft of straw bound to the bar's end, its stalks fanning out like his open
# fingers (one up, one out, one down, ink between them). Its own layer, behind the trunk, so the trunk's outline cuts
# across it at the shoulders.
ARMS = rows(9,
    "..y..................y..",   # 9   the upper stalks
    "..YYYWWWWWWWWWWWWWWYYY..",   # 10  the bar, the hands at its ends
    "..Y.WWWWWWWWWWWWWWWW.Y..",   # 11  the lower stalks
)

# ---------------------------------------------------------------- the three props
# The sword: a plain steel blade held straight up from the right hand (the viewer's left), its lit edge on the left,
# a wooden crossguard, the grip closed in a straw fist that sits on the end of the bar (its own layer, so an ink line
# parts the fist from the bar as the grammar parts a hand from its sleeve).
SWORD = rows(0,
    "...E....................",   # 0   the point
    "...EM...................",
    "...EM...................",
    "...EM...................",
    "...EM...................",
    "...EM...................",
    "...EM...................",
    "..VwWV..................",   # 7   the guard
    "..yWVy..................",   # 8   the grip between two stalks of the fist
    "..YyyY..................",   # 9   the fist
    "..YYY...................",   # 10
)
# The bow: a wooden bow held upright in the left hand (the viewer's right), the Death Archer's side: its back curves
# out past the fist, the string a pale line on its inner side; the fist is drawn over the grip.
BOW = rows(3,
    "...................Ew...",   # 3   the upper tip
    "...................E.W..",
    "...................E.W..",
    "...................E..W.",
    "...................E..W.",
    "......................W.",   # 8   the grip, behind the fist
    "......................W.",
    "......................W.",
    "......................W.",
    "...................E..W.",
    "...................E..W.",
    "...................E.W..",
    "...................E.W..",
    "...................EV...",   # 16  the lower tip
)
BOW_FIST = rows(8, "...................y.y..", "...................YyY..", "...................YYY..")
# The hat: a violet cone pulled down over the sack to a wide brim, its tip flopped over to the viewer's left. The
# cone covers the sack's whole top (the outline does the last pixel), so only the sack's lower half shows under it.
HAT = rows(0,
    "........HHHH............",   # 0   the flopped tip
    "..........HHHH..........",   # 1
    "..........HHHHH.........",   # 2
    ".........HHHHHHH........",   # 3
    ".......HHHHHHHHHHH......",   # 4   the brim
)


def build(kind="bare"):
    """The down A frame of one kind."""
    layers = [ARMS, BODY]
    if kind == "sword":
        layers += [SWORD]
    elif kind == "bow":
        layers += [BOW, BOW_FIST]
    elif kind == "hat":
        layers.append(HAT)
    f = K.light(stack(*layers), MATS)
    return G.shadow(f, SHADOW)


def front():
    return {k: build(k) for k in KINDS}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        for k in a:
            print(G.ascii(build(k), ART_ID[k] + " down A"))
        sys.exit()
    os.makedirs(K.OUT, exist_ok=True)
    p = os.path.join(K.OUT, "mon-training-dummy-front.png")
    G.strip([build(k) for k in KINDS], PAL).save(p)
    print("wrote", p, "(down A: " + ", ".join(ART_ID[k] for k in KINDS) + ")")
