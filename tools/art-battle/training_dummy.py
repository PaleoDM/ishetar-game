"""The training dummies' attack-scene sprite (96x96), pass 1: THE FRONT-FACING DESIGN ONLY (D-059). One standing frame
per prop, the wooden body straight on, as the approved map sprite's down A (tools/art-map/mon_training_dummy.py) is.
No attack or rigged frames until the user approves the design; those will turn it to face the heroes as the ogres do.

  training-dummy-sword   a sword held straight up in its right hand (Sword Slash)
  training-dummy-bow     a bow held upright in its left hand (Bow Shot)
  training-dummy-hat     a pointed mage hat (the Ogre Shaman's spells: Arcane Bolt, Hold, Shatter)
  (bare)                 the shared body, not used in the game

The design is the approved map sprite's: a burlap sack for a head, stuffed round and tied off at the neck with a cord,
no face; a trunk of straw bound at the waist, its stalks splaying out under the cord; a wooden crossbar for arms,
behind the trunk, with a tuft of straw bound to each end for a hand; two skinny wooden legs on little feet. Its 14
colours are the map sprite's, unchanged. The user has no concept art for the dummy, so the map sprite leads.

Shining Force II's battle sprites give only the scale and the stance (D-172): the Death Archer (enemies/death-archer.png,
battle frame 0: a slim figure about 53 px tall on skinny legs) for the body's height, its narrow frame and its legs,
and the Zombie (enemies/zombie.png, battle frame 0: about 56 px tall, its arms held stiffly out to both sides) for the
arms.

Method: ch1_kit.py, as the ogres (ch1_ogre_club.py): every mass is a polygon whose points are chosen by hand, filled
flat in one tone; the lit and shaded masses are hand-placed shapes; the creases, stalks, grain and seams are hand-drawn
lines; the hands, the knot and the knee pegs are keyed patches typed by hand; each part is laid over the ones behind
it with its own ink ring (ch1_imp.over), and the silhouette gets SF2's 1 px outline and the drop shadow at the end.
Nothing is shaded by formula or filled with texture.

    python3 -I training_dummy.py                  # writes out/ch1-training-dummy-front-battle.png (bare, sword, bow, hat)
    python3 -I training_dummy.py sword 30 10 70 60   # ruled ASCII of a box of one design
    python3 -I training_dummy.py attack           # writes out/ch1-training-dummy-attack-battle.png (sword, bow, hat)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch1_kit as C  # noqa: E402
from ch1_imp import over, polyline  # noqa: E402

# The approved map sprite's palette, unchanged (tools/art-map/mon_training_dummy.py): ink; burlap C c (its shade is
# the wood's mid W); straw Y y Z; wood W w V (also the cords); steel M E (E is the shared white: the blade's edge,
# the bowstring); the hat H h k.
PAL = {
    "#": 0x000000,
    "C": 0xC0A070, "c": 0xE8D0A0,
    "Y": 0xD8A830, "y": 0xF8E070, "Z": 0xA07018,
    "W": 0x986028, "w": 0xC88848, "V": 0x603818,
    "M": 0x9098A8, "E": 0xF0F0F8,
    "H": 0x7050A8, "h": 0xA080D0, "k": 0x483070,
}
# the size and stance references, shown beside ours (an original design on the approved map sprite, not a reskin)
REF_FRAMES = {k: (C.ENEMIES + "death-archer", 0) for k in ("bare", "sword", "bow", "hat")}
KINDS = ["bare", "sword", "bow", "hat"]
ART_ID = {"bare": "training-dummy", "sword": "training-dummy-sword", "bow": "training-dummy-bow", "hat": "training-dummy-hat"}


def part(pts, tone, shapes=(), lines=()):
    """One part on its own grid: its outline's points chosen by hand, filled flat; then hand-placed shapes, each
    (key, points), filled inside it, and hand-drawn lines, each (key, points), kept inside it."""
    g = B.new()
    body = B.poly_pts(pts)
    B.fill(g, body, tone)
    for k, p in shapes:
        B.fill(g, B.poly_pts(p) & body, k)
    keys = set(PAL) - {"#"}
    for k, ln in lines:
        polyline(g, ln, k, where=keys | {"#"})
    return g


def mirror_x(pts):
    """Points mirrored about the body's axis (x 47.5), for the second of a pair."""
    return [(95 - x, y) for x, y in pts]


# ================================================================ the body (straight on; the axis is x 47.5)
# The head: a burlap sack stuffed round, 15 across and 14 tall, lit on its upper left, shaded down its right side and
# under its swell; a stitched seam down its right side, as on the map sprite; the cloth gathered into creases where
# the cord pulls it in at the neck.
HEAD = [(44, 34), (51, 34), (54, 36), (56, 39), (56, 44), (54, 46), (52, 48), (43, 48), (41, 46), (39, 44), (39, 39),
        (41, 36)]
HEAD_SHAPES = [("c", [(44, 34), (49, 34), (46, 36), (43, 38), (41, 42), (40, 45), (39, 44), (39, 39), (41, 36)]),
               ("W", [(55, 38), (56, 44), (54, 46), (52, 48), (47, 48), (51, 46), (53, 43), (54, 40)]),
               ("W", [(42, 46), (52, 45), (52, 48), (43, 48)])]   # the gathered neck, in the swell's shadow
HEAD_LINES = [("W", [(51, 35), (52, 37), (53, 40), (53, 43), (52, 45)]),                           # the seam's fold
              ("#", [(52, 36), (53, 36)]), ("#", [(53, 39), (54, 39)]), ("#", [(53, 42), (54, 42)]),  # its stitches
              ("C", [(44, 46), (45, 47)]), ("V", [(45, 46), (46, 47)]),                              # the gathers,
              ("C", [(48, 45), (48, 47)]), ("V", [(49, 45), (49, 47)]),                              # pulled in to
              ("V", [(51, 46), (50, 47)])]                                                           # the cord
# The cord at the neck: a band tied off in a knot on the viewer's right, two short ends hanging from it.
CORD = [(42, 48), (53, 48), (53, 51), (42, 51)]
CORD_SHAPES = [("w", [(42, 48), (53, 48), (53, 49), (42, 49)]), ("V", [(42, 50), (53, 50), (53, 51), (42, 51)])]
KNOT = """
.WWw.
WwwWV
VWWVV
.V.V.
.W.W.
.V.V.
"""
KNOT_AT = (51, 48)
# The trunk: a bundle of straw, broad at the chest, drawn in at the waist by a cord, its stalks splaying out below.
TRUNK = [(42, 52), (53, 52), (57, 54), (58, 59), (56, 63), (54, 65), (41, 65), (39, 63), (37, 59), (38, 54)]
TRUNK_SHAPES = [("y", [(42, 52), (46, 52), (42, 55), (40, 59), (40, 63), (39, 63), (37, 59), (38, 54)]),
                ("Z", [(56, 54), (58, 59), (56, 63), (54, 65), (52, 65), (55, 61), (55, 57)])]
# the stalks in bundles, following the chest's swell: an ink parting between bundles, each bundle lit along its left
# (the crest) and shaded along its right
TRUNK_LINES = [("#", [(43, 54), (42, 58), (43, 63)]), ("#", [(47, 53), (47, 63)]), ("#", [(51, 53), (52, 58), (51, 63)]),
               ("#", [(55, 55), (56, 58), (55, 62)]),
               ("y", [(44, 54), (43, 58), (44, 63)]), ("y", [(48, 53), (48, 63)]), ("y", [(52, 53), (53, 58), (52, 63)]),
               ("Z", [(42, 54), (41, 58), (42, 63)]), ("Z", [(46, 53), (46, 63)]), ("Z", [(50, 53), (51, 58), (50, 63)]),
               ("Z", [(54, 54), (55, 58), (54, 62)]), ("#", [(45, 56), (45, 57)]), ("#", [(49, 59), (49, 60)])]
WAIST = [(40, 64), (55, 64), (55, 67), (40, 67)]
WAIST_SHAPES = [("w", [(40, 64), (55, 64), (55, 65), (40, 65)]), ("V", [(40, 66), (55, 66), (55, 67), (40, 67)])]
WAIST_KNOT = """
WwW
VWV
.V.
"""
WAIST_KNOT_AT = (51, 64)
# Under the waist cord the stalks fan out, their ends ragged: each stalk a hand-drawn line, lit or in shade.
SPLAY = [(41, 67), (54, 67), (57, 70), (59, 74), (55, 73), (52, 75), (49, 73), (46, 75), (43, 73), (40, 75), (36, 74),
         (38, 70)]
SPLAY_SHAPES = [("Z", [(52, 70), (57, 70), (59, 74), (55, 73), (52, 75)])]
SPLAY_LINES = [("y", [(42, 68), (38, 73)]), ("Z", [(44, 68), (42, 73)]), ("y", [(46, 68), (45, 74)]),
               ("Z", [(48, 68), (48, 72)]), ("y", [(50, 68), (51, 73)]), ("Z", [(52, 68), (54, 72)]),
               ("#", [(47, 69), (47, 73)]), ("#", [(43, 69), (41, 72)]), ("#", [(51, 69), (53, 73)])]

# The legs: two skinny wooden poles, splayed a little, lit down their left edge and shaded down their right, a
# wooden peg through each knee, little wooden feet turned out.
LEG_L = [(43, 72), (46, 72), (44, 86), (41, 86)]
LEG_L_SHAPES = [("w", [(43, 72), (44, 72), (42, 86), (41, 86)]), ("V", [(45, 72), (46, 72), (44, 86), (43, 86)])]
PEG = """
.VV.
VwWV
VWWV
.VV.
"""
FOOT_L = """
..WWWW
.wwWWV
wWWWVV
"""
FOOT_L_AT = (36, 85)
FOOT_R = """
WWWW..
wWWWW.
wWWWVV
"""
FOOT_R_AT = (54, 85)

# The arms: a wooden crossbar through the shoulders, behind the trunk, held straight out as the Zombie's arms are,
# lit along its top, shaded along its underside, its grain drawn in; a cord binds a tuft of straw to each end, the
# stalks fanning out like open fingers (lit tips, shaded roots, ink between them).
BAR = [(21, 53), (74, 53), (74, 57), (21, 57)]
BAR_SHAPES = [("w", [(21, 53), (74, 53), (74, 54), (21, 54)]), ("V", [(21, 57), (74, 57), (74, 58), (21, 58)])]
BAR_LINES = [("V", [(25, 55), (31, 55)]), ("V", [(64, 55), (70, 56)]), ("w", [(28, 56), (33, 56)]),
             ("w", [(62, 55), (66, 55)]), ("V", [(35, 54), (36, 54)])]
HAND_L = """
y.....y....
Yy...yY....
.YZ.yYZ.WW.
..YyYZYWwWW
yYYYYZZWWWV
ZZYYZZZWWVV
..ZYZZZWVVV
.ZZ.ZZ..VV.
Z.....Z....
"""
HAND_L_AT = (12, 50)


def hand_r():
    """The right hand: the left one mirrored, its light kept on the upper left."""
    rows = [r[::-1] for r in HAND_L.strip("\n").split("\n")]
    swap = {"w": "W", "W": "w"}
    rows = ["".join(swap.get(c, c) if i < 4 else c for i, c in enumerate(r)) for r in rows]
    return "\n" + "\n".join(rows) + "\n"


HAND_R_AT = (95 - 12 - 10, 50)


# ---- the hand-placed marks that break the flat masses (SF2 has no large flat areas): each a short stroke placed by
# hand, drawn a step darker than what it lies on (lit -> mid -> shade), so it reads on every part of a volume.
DARKER = {"c": "C", "C": "W", "W": "V", "w": "W", "y": "Y", "Y": "Z", "h": "H", "H": "k"}
# the sack's burlap: the weave's threads as short dashes in staggered courses, bending down at the sides with its
# roundness; kept off any pair that could read as eyes (no two dashes side by side in the middle of the face)
WEAVE = [((45, 35), (46, 35)),
         ((42, 37), (43, 37)), ((51, 37), (52, 37)),
         ((40, 40), (40, 41)), ((47, 39), (48, 39)), ((55, 40), (55, 41)),
         ((43, 43), (44, 43))]
# the folds the cord pulls into the sack: rising from the gathered neck and fading out up its swell
FOLDS = [((43, 46), (41, 42)), ((46, 46), (45, 41)), ((49, 46), (50, 41)), ((51, 45), (53, 43))]
# the wood's grain: along the bar, down the legs
GRAIN = [((23, 55), (28, 55)), ((32, 56), (37, 56)), ((25, 56), (27, 56)), ((58, 55), (62, 55)), ((66, 56), (71, 56)),
         ((63, 56), (64, 56)), ((69, 54), (71, 54)), ((24, 54), (26, 54)), ((30, 54), (31, 54)), ((60, 54), (61, 54)),
         ((65, 54), (66, 54)), ((33, 55), (35, 55)), ((68, 55), (69, 55)), ((59, 56), (61, 56)),
         ((44, 73), (44, 76)), ((42, 81), (42, 84)), ((51, 73), (51, 76)), ((53, 81), (53, 84))]
# the straw: a few short stalks crossing the bundles and the splay
STALKS = [((44, 57), (44, 59)), ((53, 55), (53, 56)), ((40, 60), (41, 61)), ((49, 61), (50, 62)),
          ((39, 55), (39, 58)), ((41, 53), (41, 55)), ((38, 59), (39, 61)), ((45, 53), (45, 54)), ((49, 54), (49, 55)),
          ((39, 70), (39, 71)), ((44, 70), (44, 71)), ((49, 70), (49, 71)), ((55, 70), (56, 71))]
# the shared white (the grammar's specular, white the top of every ramp): a glint on the straw's lit crests, the bar's
# top and the sack's lit cap, placed one by one
GLINTS = [(40, 55), (44, 53), (48, 54), (52, 54), (41, 69), (46, 69), (29, 53), (64, 53), (42, 35)]


def marks(g, segs, table=DARKER):
    for (a, b) in segs:
        for x, y in B.line_pts(a[0], a[1], b[0], b[1]):
            if B.inside(x, y) and g[y][x] in table:
                g[y][x] = table[g[y][x]]
    return g


def legs(g, lifted=None):
    over(g, part(LEG_L, "W", LEG_L_SHAPES))
    right = mirror_x(LEG_L)
    over(g, part(right, "W", [("w", mirror_x([(46, 72), (45, 72), (43, 86), (44, 86)])),
                              ("V", mirror_x([(43, 72), (42, 72), (41, 86), (42, 86)]))]))
    C.patch(g, 41, 77, PEG)
    C.patch(g, 51, 77, PEG)
    C.patch(g, FOOT_L_AT[0], FOOT_L_AT[1], FOOT_L)
    C.patch(g, FOOT_R_AT[0], FOOT_R_AT[1], FOOT_R)
    return g


def arms(g):
    over(g, part(BAR, "W", BAR_SHAPES, BAR_LINES))
    C.patch(g, HAND_L_AT[0], HAND_L_AT[1], HAND_L)
    C.patch(g, HAND_R_AT[0], HAND_R_AT[1], hand_r())
    return g


def body(arms_fn=None, grain=None):
    """The bare dummy: the bar and the legs behind, the straw trunk, the splay, the waist cord, the head, the cord.
    An attack pose passes its own arms (a bar placed anew) and the grain that goes with them."""
    g = B.new()
    (arms_fn or arms)(g)
    legs(g)
    over(g, part(SPLAY, "Y", SPLAY_SHAPES, SPLAY_LINES))
    over(g, part(TRUNK, "Y", TRUNK_SHAPES, TRUNK_LINES))
    over(g, part(WAIST, "W", WAIST_SHAPES))
    C.patch(g, WAIST_KNOT_AT[0], WAIST_KNOT_AT[1], WAIST_KNOT)
    over(g, part(HEAD, "C", HEAD_SHAPES, HEAD_LINES))
    over(g, part(CORD, "W", CORD_SHAPES))
    C.patch(g, KNOT_AT[0], KNOT_AT[1], KNOT)
    marks(g, WEAVE + FOLDS + (GRAIN if grain is None else grain) + STALKS)
    for x, y in GLINTS:
        if g[y][x] in "cyw":
            g[y][x] = "E"
    return g


# ================================================================ the three props
# A fist: the straw hand closed around a grip (the sword's, the bow's), bound to the bar's end by the same cord; the
# stalks wrap the grip, their ends sticking out above and below it. The grip runs up and down through column 4.
FIST_L = """
.yY.Yy.....
yYYZYYyWW..
YyYZYyYWwWW
YYYZYYZWWWV
yYY.YYZWWVV
ZYZ.ZZZWVVV
.ZZ.ZZ.VVV.
Z.Z...Z....
"""
FIST_L_AT = (12, 50)


def fist_r():
    """The left hand's fist: the right one mirrored, its cord's light kept on the upper left."""
    rows = [r[::-1] for r in FIST_L.strip("\n").split("\n")]
    swap = {"w": "W", "W": "w"}
    rows = ["".join(swap.get(c, c) if i < 4 else c for i, c in enumerate(r)) for r in rows]
    return "\n" + "\n".join(rows) + "\n"


FIST_R_AT = HAND_R_AT

# The sword: a plain steel blade held straight up, its lit half on the left of a fuller, a wooden crossguard over the fist,
# the wooden grip through the straw, a round wooden pommel under it.
BLADE = [(14, 18), (16, 12), (17, 12), (19, 18), (19, 48), (14, 48)]
BLADE_SHAPES = [("E", [(14, 18), (16, 12), (16, 48), (14, 48)])]
BLADE_LINES = [("#", [(16, 19), (16, 45)])]   # a fuller down the middle
POINT = """
__E__
__EM_
_EEM_
_EEM_
EEEMM
EEEMM
EEMMM
"""
GUARD = [(10, 48), (23, 48), (23, 51), (10, 51)]
GUARD_SHAPES = [("w", [(10, 48), (23, 48), (23, 49), (10, 49)]), ("V", [(10, 50), (23, 50), (23, 51), (10, 51)])]
POMMEL = """
.wW.
wWWV
.VV.
"""
POMMEL_AT = (14, 58)


def sword(g):
    blade = part(BLADE, "M", BLADE_SHAPES, BLADE_LINES)
    C.patch(blade, 14, 12, POINT)
    over(g, blade)
    over(g, part(GUARD, "W", GUARD_SHAPES))
    over(g, part([(15, 51), (18, 51), (18, 58), (15, 58)], "W", [("V", [(17, 51), (18, 51), (18, 58), (17, 58)])]))
    C.patch(g, POMMEL_AT[0], POMMEL_AT[1], POMMEL)
    C.patch(g, FIST_L_AT[0], FIST_L_AT[1], FIST_L)
    return g


# The bow: a wooden bow held upright, its back bowing out away from the body, its limbs lit along their left edge;
# the string a straight pale line on the inner side; little nocks at the tips. The fist closes over the grip.
BOW_BACK = [(77, 26), (80, 28), (82, 32), (83, 38), (83, 44), (82, 50), (82, 57), (83, 63), (83, 69), (82, 75),
            (80, 79), (77, 81)]


def bow(g):
    lay = B.new()
    polyline(lay, BOW_BACK, "W")
    polyline(lay, [(x - 1, y) for x, y in BOW_BACK[1:-1]], "w")
    polyline(lay, [(x + 1, y) for x, y in BOW_BACK[2:-2]], "V")
    B.line(lay, 76, 27, 76, 80, "E")
    C.patch(lay, 75, 25, "VW\n")
    C.patch(lay, 75, 81, "VW\n")
    over(g, lay)
    C.patch(g, FIST_R_AT[0], FIST_R_AT[1], fist_r())
    return g


# The hat: a tall violet cone pulled down on the sack to a broad brim, the cone's upper third bent over and drooping
# to the viewer's left, as the map sprite's tip flops; lit down its left, shaded down its right; a crease at the bend.
BRIM = [(36, 37), (59, 37), (62, 38), (62, 40), (58, 41), (37, 41), (33, 40), (33, 38)]
BRIM_SHAPES = [("h", [(36, 37), (59, 37), (60, 38), (35, 38)]), ("k", [(33, 40), (62, 40), (58, 41), (37, 41)])]
CONE = [(40, 38), (55, 38), (53, 32), (51, 26), (49, 22), (46, 19), (42, 18), (38, 19), (35, 21), (33, 24), (34, 25),
        (37, 23), (41, 22), (43, 24), (42, 30)]
CONE_SHAPES = [("h", [(40, 38), (44, 38), (45, 30), (44, 25), (42, 22), (41, 22), (43, 24), (42, 30)]),
               ("k", [(51, 38), (55, 38), (53, 32), (51, 26), (49, 22), (49, 27), (51, 33)]),
               ("h", [(42, 18), (46, 19), (40, 20), (36, 22), (35, 21), (38, 19)])]
CONE_LINES = [("#", [(41, 22), (44, 21), (47, 22)]), ("k", [(36, 23), (40, 22)])]


# the cloth's creases, by hand: down the cone from the bend, and the brim's soft ripples along its front
HAT_FOLDS = [((46, 37), (47, 28)), ((49, 37), (50, 31)), ((44, 33), (44, 28)), ((39, 21), (42, 20)),
             ((37, 39), (39, 39)), ((43, 39), (45, 39)), ((49, 39), (51, 39)), ((55, 39), (57, 39)),
             ((41, 38), (42, 38)), ((53, 38), (54, 38))]


def hat(g):
    over(g, part(CONE, "H", CONE_SHAPES, CONE_LINES))
    over(g, part(BRIM, "H", BRIM_SHAPES))
    marks(g, HAT_FOLDS)
    for x, y in [(41, 37), (38, 20), (42, 27)]:
        if g[y][x] == "h":
            g[y][x] = "E"
    return g


def finish(g):
    B.outline(g, colour_only=True)
    B.shadow(g, 88, [(33, 62), (31, 64), (31, 64), (34, 61)])
    return g


def design(kind):
    """The approved straight-on front of one kind: its idle in the attack scene."""
    g = body()
    if kind == "sword":
        sword(g)
    elif kind == "bow":
        bow(g)
    elif kind == "hat":
        hat(g)
    return finish(g)


# ================================================================ the attack poses (one per prop)
# A dummy's motion: stiff and springy. The body never bends: it tips from its feet as one piece (bgrid.lean, the
# house's way of changing a lean: every row above the feet slides sideways, more toward the top), and its crossbar is
# laid anew as one straight bar at the pose's tilt. Drawn facing right, toward the heroes, as the ogres are (the
# export mirrors every frame). Feet on the line, inside 96x96.
LEG_GRAIN = [m for m in GRAIN if m[0][1] >= 70]


def tilted_bar(y_left, y_right, hand_l=None, hand_r=True, sag=0):
    """The crossbar laid from its left end at row y_left to its right end at row y_right (its top edge), 4 px
    thick, lit along its top and shaded along its underside, its grain drawn along it; `sag` bows its middle down
    (negative: up), as the wood flexes. The hands as patches at its ends."""
    def at(x):
        t = (x - 21) / (74 - 21)
        return y_left + (y_right - y_left) * t + sag * 4 * t * (1 - t)
    xs = list(range(21, 75, 4)) + [74]
    top = [(x, at(x)) for x in xs]
    bot = [(x, at(x) + 4) for x in reversed(xs)]
    lit = top + [(x, at(x) + 1) for x in reversed(xs)]
    shd = [(x, at(x) + 3) for x in xs] + bot
    grain = [((24, round(at(24) + 2)), (29, round(at(29) + 2))), ((62, round(at(62) + 2)), (67, round(at(67) + 2))),
             ((33, round(at(33) + 1)), (35, round(at(35) + 1)))]

    def fn(g):
        over(g, part(top + bot, "W", [("w", lit), ("V", shd)]))
        marks(g, grain)
        if hand_l:
            C.patch(g, 12, round(at(21)) - 3, hand_l)
        if hand_r:
            C.patch(g, HAND_R_AT[0], round(at(74)) - 3, hand_r if isinstance(hand_r, str) else globals()["hand_r"]())
    return fn


# ---- sword: Sword Slash (pass 3; the user on pass 2's stab: "The sword like...goes the wrong direction? it should be
# super easy to copy the basic pattern from Bowie or Lemon"). Bowie's sword row (art-reference/sf2/full/bowie.png,
# sprites 5-10) faces left, as the game draws monsters, so his swing applies as it stands: the sword goes up and back,
# then the blade comes down and forward toward the enemy, ending low in front. Two poses, drawn facing LEFT (the heroes'
# side) and exported unmirrored (FACES_LEFT):
#   attack0, the wind-up: the dummy rocks back on its feet and its sword arm swings round behind it on its post, the
#     sword raised up and back over its shoulder; the other end of the bar comes round in front, low.
#   attack1 and attack2, the slash: it tips toward the heroes and the sword arm swings round in front, the blade down
#     and forward at them, ending low in front; the other end of the bar goes round behind.
# The body stays one stiff piece (bgrid.lean from the feet); the crossbar is laid anew as straight halves.
FIST_H = """
.yYy.yY.WW.
yYYZyYYZWwW
YyYZYYZZWWV
YYZZYZZZWVV
yYZZYZZZWVV
.ZZ.ZZ.ZVV.
"""
# the wind-up's sword, behind the body: raised from the fist at the bar's far end, pointing up and back
WIND_BLADE = [(65, 36), (78, 11), (83, 7), (82, 13), (69, 38)]
WIND_SHAPES = [("E", [(65, 36), (78, 11), (82, 8), (67, 37)])]
WIND_LINES = [("#", [(68, 35), (80, 13)])]
WIND_GUARD = [(62, 36), (63, 35), (71, 40), (70, 42)]
# the slash's sword, in front: down and forward from the fist, the point low in front, toward the heroes
SLASH_BLADE = [(32, 61), (9, 79), (5, 85), (11, 83), (34, 65)]
SLASH_SHAPES = [("E", [(32, 61), (9, 79), (6, 83), (33, 63)])]
SLASH_LINES = [("#", [(31, 64), (12, 79)])]
SLASH_GUARD = [(32, 58), (34, 57), (40, 65), (38, 66)]


def half_bar(pts):
    """One straight half of the crossbar, its outline's four points chosen by hand, lit along its top edge and shaded
    along its bottom one."""
    (a, b, c, d) = pts
    return part(pts, "W", [("w", [a, b, (b[0], b[1] + 1), (a[0], a[1] + 1)]), ("V", [(d[0], d[1] - 1), (c[0], c[1] - 1), c, d])])


def wind_back(g):
    """The wind-up's far side, laid behind the body: the sword half of the bar swung round behind the trunk and up, the
    fist at its end, the sword raised up and back."""
    over(g, half_bar([(48, 49), (64, 41), (64, 45), (48, 53)]))
    over(g, part(WIND_BLADE, "M", WIND_SHAPES, WIND_LINES))
    over(g, part(WIND_GUARD, "W", [("w", [(62, 36), (63, 35), (66, 37), (65, 38)])]))
    fist = B.new()
    C.patch(fist, 60, 37, fist_r())
    over(g, fist)
    return g


def far_arm(g):
    """The slash's far side: the other half of the crossbar swung back behind the trunk, a row higher, its straw hand
    peeking out past it."""
    over(g, half_bar([(48, 51), (63, 49), (63, 53), (48, 55)]))
    C.patch(g, 60, 46, globals()["hand_r"]())
    return g


def windup_sword():
    g = body(wind_back, LEG_GRAIN)
    g = B.lean(g, 87, 34, 6)
    # the other half of the bar, come round in front, low, its straw hand out to the left
    over(g, half_bar([(36, 58), (50, 56), (50, 60), (36, 62)]))
    C.patch(g, 26, 55, HAND_L)
    return finish(g)


def slash_sword():
    g = body(far_arm, LEG_GRAIN)
    g = B.lean(g, 87, 34, -8)
    # the sword half of the bar, come round in front, foreshortened, down to the fist
    over(g, half_bar([(40, 57), (47, 56), (47, 61), (40, 62)]))
    over(g, part(SLASH_BLADE, "M", SLASH_SHAPES, SLASH_LINES))
    over(g, part(SLASH_GUARD, "W", [("w", [(32, 58), (34, 57), (37, 61), (35, 62)])]))
    fist = B.new()
    C.patch(fist, 34, 56, FIST_H)
    over(g, fist)
    return finish(g)


def attack_sword():
    """The strike's key frame (the slash), for the sheets that show one attack pose."""
    return slash_sword()


# the kinds drawn facing left (toward the heroes, as the game draws monsters): export.py leaves them unmirrored
FACES_LEFT = {"sword"}


# ---- bow: Bow Shot. The dummy rocks back on its feet and raises the bow, the bar tipping up toward it; the string is
# drawn back into a V and an arrow lies on it, its head past the bow, pointing at the heroes.
def bow_drawn(g, y0):
    """The drawn bow, its grip at row y0 + 4 in the near fist: the back bent deeper than at rest, the string pulled
    back to the nock, the arrow on it."""
    lay = B.new()
    back = [(79, y0 - 25), (82, y0 - 22), (85, y0 - 16), (86, y0 - 9), (86, y0 - 2), (85, y0 + 5), (85, y0 + 9),
            (86, y0 + 15), (86, y0 + 21), (84, y0 + 27), (81, y0 + 31), (78, y0 + 33)]
    polyline(lay, back, "W")
    polyline(lay, [(x - 1, y) for x, y in back[1:-1]], "w")
    polyline(lay, [(x + 1, y) for x, y in back[2:-2]], "V")
    nock = (64, y0 + 4)
    B.line(lay, 78, y0 - 24, nock[0], nock[1], "E")
    B.line(lay, nock[0], nock[1], 77, y0 + 32, "E")
    C.patch(lay, 77, y0 - 26, "VW\n")
    C.patch(lay, 76, y0 + 33, "VW\n")
    over(g, lay)
    arrow = B.new()
    B.line(arrow, nock[0] + 1, nock[1], 90, nock[1], "w")
    B.line(arrow, nock[0] + 1, nock[1] + 1, 88, nock[1] + 1, "W")
    C.patch(arrow, nock[0] - 1, nock[1] - 2, "E.E\nEWW\nE.E\n")      # the fletching
    C.patch(arrow, 89, nock[1] - 2, "M..\nEEM\nMMM\nM..\n")       # the steel head
    over(g, arrow)
    return g


def attack_bow():
    g = body(tilted_bar(58, 48, hand_l=HAND_L, hand_r=False), LEG_GRAIN)
    g = B.lean(g, 87, 34, -4)
    bow_drawn(g, 44)
    C.patch(g, FIST_R_AT[0] - 1, 44, fist_r())
    return finish(g)


# ---- hat: the Shaman's spells (cast). The dummy rocks back, the bar flexing up at both ends so the straw hands
# rise, their stalks flared open; the hat's tip flung back; sparks of the spell at the hands.
HAND_UP_L = """
y..y..y....
Y..Y.yY....
.Y.YyY..WW.
.YyYYZ.WwWW
..YYZZZWWWV
..ZZZZZWWVV
...ZZ.ZWVVV
........VV.
"""


def hand_up_r():
    rows = [r[::-1] for r in HAND_UP_L.strip("\n").split("\n")]
    swap = {"w": "W", "W": "w"}
    rows = ["".join(swap.get(c, c) if i < 4 else c for i, c in enumerate(r)) for r in rows]
    return "\n" + "\n".join(rows) + "\n"


HAT_A_CONE = [(40, 38), (55, 38), (53, 32), (51, 26), (48, 22), (44, 18), (39, 14), (33, 11), (29, 11), (31, 13),
              (36, 16), (40, 21), (42, 27), (42, 32)]
HAT_A_SHAPES = [("h", [(40, 38), (44, 38), (45, 30), (43, 24), (40, 20), (36, 16), (40, 21), (42, 27), (42, 32)]),
                ("k", [(51, 38), (55, 38), (53, 32), (51, 26), (48, 22), (49, 28), (51, 33)]),
                ("h", [(29, 11), (33, 11), (37, 13), (33, 13)])]
HAT_A_LINES = [("#", [(41, 21), (45, 20), (48, 22)]), ("k", [(35, 14), (39, 16)])]
SPARK = """
..E..
.EhE.
EhEhE
.EhE.
..E..
"""


def attack_hat():
    g = body(tilted_bar(53, 53, hand_l=HAND_UP_L, hand_r=hand_up_r(), sag=-5), LEG_GRAIN)
    over(g, part(HAT_A_CONE, "H", HAT_A_SHAPES, HAT_A_LINES))
    over(g, part(BRIM, "H", BRIM_SHAPES))
    marks(g, [m for m in HAT_FOLDS if m[0][1] >= 37])
    g = B.lean(g, 87, 34, -6)
    for x, y in ((6, 38), (84, 36)):
        C.patch(g, x, y, SPARK)
    for x, y in ((12, 46), (88, 44), (4, 47), (91, 30)):
        if B.inside(x, y) and g[y][x] == ".":
            g[y][x] = "h"
    return finish(g)


ATTACKS = {"sword": attack_sword, "bow": attack_bow, "hat": attack_hat}
# the art ids exported (export.py); the bare body is the shared base and is not exported
EXPORTED = ["sword", "bow", "hat"]


def poses(kind):
    """The poses export.py reads for one kind: the approved front as the idle, and its attack. The sword also draws
    its wind-up, which export.py shows as attack0 (a pose named for an engine frame is used for that frame)."""
    out = {"idle": design(kind), "attack": ATTACKS[kind]()}
    if kind == "sword":
        out = {"idle": out["idle"], "attack0": windup_sword(), "attack": out["attack"]}
    return out


def frames():
    return {k: design(k) for k in KINDS}


def attack_frames():
    return {"sword-windup": windup_sword(), **{k: ATTACKS[k]() for k in EXPORTED}}


if __name__ == "__main__":
    if sys.argv[1:2] == ["attack"]:   # the attack poses: `attack`, or `attack sword 10 30 72 70` for a ruled box
        sys.argv = sys.argv[1:]
        C.run("training-dummy-attack", attack_frames, PAL)
    else:
        C.run("training-dummy-front", frames, PAL)
