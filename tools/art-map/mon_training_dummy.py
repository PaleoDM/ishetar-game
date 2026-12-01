"""The training dummy's 24x24 map sprites. Pass 1 drew the front (the down A frame; D-059), which the user approved;
pass 2 adds the other 7 frames on it, the front unchanged. The arena's wooden dummies (tools/art-tiles/arena.py): one
body and three props, so one art id each, as the Seven Eyes cultists are one body with three kinds (mon_seven_eyes.py):

  training-dummy          the bare body, the shared base     (`build("bare")`; not exported, not used in the game)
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
is the shared base of the three; its art id names it in the code only.

Drawn as keyed grids to the map-sprite grammar on mon_kit.py's layers and light: raw layers with their inner ink by
hand, each outlined on its own by stack(), lit from the upper left by mon_kit.light(), the drop shadow last.

    python3 -I mon_training_dummy.py                 # writes out/mon-<art id>-map.png for all four (SF2 order)
    python3 -I mon_training_dummy.py sword right_a   # ASCII of one kind's frames (down_a if none named)

export.py writes the three props (EXPORTED) to content/ishetar/art/sprites/<art id>-map.json.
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
SHAPE = sym(1,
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
BODY = K.touch(SHAPE, {(11, 11): "Z", (13, 10): "Z", (12, 14): "Z", (13, 9): "V", (14, 13): "V",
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


# ================================================================ the other views (pass 2, on the approved front)
# The approved front is down A, drawn exactly as approved (DOWN below). The other frames turn the same object:
#
# up (from behind): the same sack and straw from the back, with no seam and no knots (they are on the front); the bar
#   now in FRONT of the trunk (it runs behind the trunk from the front); the props in the other hands, as a mirror
#   shows them (the sword on the viewer's right, the bow on the left, the hat's tip flopped to the right).
# right (three-quarter, facing right; left is its mirror, as the heroes do it): the sack's seam and the cords' knots
#   turn to the facing side; the crossbar turned with the body, so its near half (the dummy's right arm) reaches
#   out in front of the trunk to the viewer's left and its far half (the left arm) shows behind the trunk on the
#   right, a row higher, the far one; the legs side by side, the feet pointing the way it faces. The sword stays in
#   the near hand, the bow in the far hand behind the body; the hat's tip trails behind.
#
# The walk is a dummy's: stiff and small. B is A with everything above the legs one pixel lower (the 1 px bob; A is
# the high frame, so the sword's point and the hat's tip never leave the frame), the legs one pixel shorter to meet
# it, and one foot lifted a pixel off the ground (a different foot in each view). No stride, no arm swing.

def flip12(layer):
    """A layer mirrored about column 12, the body's axis (G.mirror mirrors about 11.5, the crossbar's axis)."""
    g = G.norm(layer)
    return ["".join(r[24 - x] if 1 <= 24 - x <= 23 else "." for x in range(24)) for r in g]


def keys(layer, y0, y1, table):
    """Rows y0..y1-1 of a layer re-keyed (str.maketrans table)."""
    g = G.norm(layer)
    return g[:y0] + [r.translate(table) for r in g[y0:y1]] + g[y1:]


SWAP_EM = str.maketrans("EM", "ME")

# ---- up: from behind
# the sack's back carries its other seam, dashed down the viewer's left, as the front's runs down the right
BODY_U = K.touch(SHAPE, {(13, 11): "Z", (11, 10): "Z", (12, 14): "Z", (11, 3): "W", (11, 5): "W", (11, 7): "W"})
# the whole bar shows from behind: three dark knots in its grain along the lit top, so it isn't one flat plank
ARMS_U = K.touch(ARMS, {(7, 10): "V", (12, 10): "V", (16, 10): "V"})
# the sword in the right hand, which from behind is on the viewer's right: the front's sword mirrored on the bar's
# axis, its blade and guard re-lit from the upper left
SWORD_U = K.touch(keys(G.mirror(SWORD), 1, 7, SWAP_EM), {(18, 7): "V", (19, 7): "w", (20, 7): "W", (21, 7): "V"})
BOW_U, BOW_FIST_U = G.mirror(BOW), G.mirror(BOW_FIST)
HAT_U = flip12(HAT)

# ---- right: three-quarter, facing right
BODY_R = rows(1,
    "..........CCCCC.........",   # 1   the sack, as from the front
    ".........CCCCCCC........",   # 2
    ".........CCCCCCC........",   # 3
    ".........CCCCCCC........",   # 4
    ".........CCCCCCC........",   # 5
    ".........CCCCCCC........",   # 6
    ".........CCCCCCC........",   # 7
    "..........CCCCC.........",   # 8
    "...........WWW..........",   # 9   the cord at the neck
    "..........YYYYY.........",   # 10  the straw trunk, a step narrower turned
    "..........YYYYYY........",   # 11  the chest bulging toward the facing side
    "..........YYYYY.........",   # 12
    "..........WWWWW.........",   # 13  the cord at the waist
    "..........YYYYY.........",   # 14
    ".........Y.YY.Y.........",   # 15  the stalks splay out
    "........Y...Y..Y........",   # 16
    "...........W..W.........",   # 17  the legs side by side, the near one on the left
    "...........W..W.........",   # 18
    "...........W..W.........",   # 19
    "...........W..W.........",   # 20
    "...........WW.WW........",   # 21  the feet, pointing the way it faces
)
BODY_R = K.touch(BODY_R, {(12, 11): "Z", (14, 10): "Z", (13, 14): "Z", (13, 9): "V", (14, 13): "V",
                          (14, 2): "W", (14, 4): "W", (14, 6): "W"})
# the near arm, in front of the trunk out to the viewer's left (the front's left hand, three pixels in); the far arm,
# behind it, a row higher, out to the right (the front's right hand, two pixels in)
NEAR_R = rows(9,
    ".....y..................",
    ".....YYYWWWW............",
    ".....Y.WWWWW............",
)
FAR_R = rows(8,
    "...................y....",
    ".............WWWWYYY....",
    ".............WWWWW.Y....",
)
SWORD_R = G.shift(SWORD, 3, 0)
BOW_R, BOW_FIST_R = G.shift(BOW, -2, -1), G.shift(BOW_FIST, -2, -1)

# ---- the walk's B frames: the legs one pixel shorter, one foot lifted
LEGS_B = [                       # from behind or the front: the viewer's right foot lifted
    "..........W...W.........",   # 18
    "..........W....W........",   # 19
    ".........W.....WW.......",   # 20  the lifted foot
    "........WW..............",   # 21  the planted foot
]
LEGS_U_B = ["." + r[::-1][:-1] for r in LEGS_B]  # from behind, the other foot: LEGS_B mirrored about column 12
LEGS_R_B = [
    "...........W..W.........",   # 18
    "...........W..W.........",   # 19
    "...........W..WW........",   # 20  the front foot lifted
    "...........WW...........",   # 21  the near foot planted
]


def layers(kind, view):
    """The raw layers of one kind in one view, back to front."""
    if view == "down":
        out = [ARMS, BODY]
        out += {"sword": [SWORD], "bow": [BOW, BOW_FIST], "hat": [HAT]}.get(kind, [])
    elif view == "up":
        out = [BODY_U]
        out += {"sword": [ARMS_U, SWORD_U], "bow": [BOW_U, ARMS_U, BOW_FIST_U], "hat": [ARMS_U, HAT_U]}.get(kind, [ARMS_U])
    else:
        back = {"bow": [BOW_R, FAR_R, BOW_FIST_R]}.get(kind, [FAR_R])
        out = back + [BODY_R, NEAR_R] + {"sword": [SWORD_R], "hat": [HAT]}.get(kind, [])
    return out


def frame(kind, view, b=False):
    """One frame, A or B. B: every layer one pixel lower, the body's legs redrawn shorter with one foot lifted."""
    ls = layers(kind, view)
    if b:
        body = {"down": BODY, "up": BODY_U, "right": BODY_R}[view]
        legs = {"down": LEGS_B, "up": LEGS_U_B, "right": LEGS_R_B}[view]
        ls = [K.legs(l, 17, legs, 1) if l is body else G.shift(l, 0, 1) for l in ls]
    return G.shadow(K.light(stack(*ls), MATS), SHADOW)


def build(kind="bare"):
    """All 8 frames of one kind, SF2 order (mon_kit.ORDER); left mirrors right."""
    fr = {"up_a": frame(kind, "up"), "up_b": frame(kind, "up", True),
          "right_a": frame(kind, "right"), "right_b": frame(kind, "right", True),
          "down_a": frame(kind, "down"), "down_b": frame(kind, "down", True)}
    fr["left_a"], fr["left_b"] = G.mirror(fr["right_a"]), G.mirror(fr["right_b"])
    return {k: fr[k] for k in K.ORDER}


def front():
    """The approved fronts (down A) of all four."""
    return {k: frame(k, "down") for k in KINDS}


# the art ids exported (export.py); the bare body is the shared base and is not used in the game
EXPORTED = ["sword", "bow", "hat"]


if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        kind = a[0]
        fr = build(kind)
        for k in a[1:] or ["down_a"]:
            print(G.ascii(fr[k], "%s %s" % (ART_ID[kind], k)))
        sys.exit()
    os.makedirs(K.OUT, exist_ok=True)
    for kind in KINDS:
        p = os.path.join(K.OUT, "mon-%s-map.png" % ART_ID[kind])
        fr = build(kind)
        G.strip([fr[k] for k in K.ORDER], PAL).save(p)
        print("wrote", p, "(SF2 order: " + ", ".join(K.ORDER) + ")")
