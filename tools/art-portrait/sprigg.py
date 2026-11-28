"""Elder Sprigg's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I sprigg.py                 # writes out/sprigg-portrait.png (neutral, talking, eyes closed)
    python3 -I sprigg.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Higins: a long face already turned toward the
text box, spiky hair standing up from the crown and big ears out at both sides, a heavy brow, a moustache
and a long jaw. Everything that makes the character is repainted; see README.md for the record. Rules:
planning/design/portrait-grammar.md.

The face is laid from a contour table (one outline span per row, lit on the near side, the terminator by
the nose) and modelled by hand with patches and stamps. The fronds are hand-placed leaves (pgrid.leaf: a
root, a tip and a width each, painted back to front); the lichen beard is
hand-placed locks the same way, tapering to their tips. Keys x, z and w are hand-placed dither (pgrid.dither).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Elder Sprigg"
KEY = "sprigg"
SHEET_KEY = "npc-sprigg"
BASE_SHEET, BASE_MIRROR = "higins", False
REFS = [("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-sprigg-map.png"), ("k", 4))]
LINES = ["Salted meat, every cold season.", "In return, our winter crops,", "and a place behind your walls."]

# 15 colours on the Genesis grid, after the map sprite (sage skin and fronds, a lichen-white beard, bark,
# straw, the red toadstool). Shared tones: the sage is the skin and the beard's strand lines; the moss is
# the skin's line and the fronds' veins; the straw is his irises, the toadstool's gills, the bark's glint
# and the backdrop's lower band; the lichen white is the frond tips, the cap's spots and the catchlights.
PAL = {
    "#": 0x002400,  # ink, a green-black
    "W": 0xFCFCD8,  # lichen white: beard, frond tips, the cap's spots, catchlights
    "L": 0xD8D8B4,  # lichen shade
    "S": 0xB4D890,  # skin light
    "G": 0x90B46C,  # skin, sage (the beard's shade)
    "g": 0x6C9048,  # skin shadow
    "m": 0x486C24,  # moss: the skin's line, strand lines, veins
    "F": 0xD8FC6C,  # a frond's young light
    "Y": 0xD8B448,  # straw: irises, gills, the bark's glint, the backdrop low
    "B": 0xB46C48,  # bark, lit
    "b": 0x6C4824,  # bark shade
    "k": 0x482400,  # bark's darkest
    "R": 0xD84824,  # the toadstool's cap
    "r": 0x902424,  # cap shade
    "O": 0xFCB448,  # firelight behind him
}
DITHER = {"x": ("S", "G"), "z": ("G", "g"), "w": ("g", "m")}
BACKDROP = P.backdrop([(0, "O"), (36, "Y")])

# ---- the head: the outline span per row (xl, xr) and the terminator (where the lit plane meets the
# shade), the near side lit; the scalp under the fronds in shade.
SPANS = {12: (17, 33), 13: (15, 35), 14: (13, 36), 15: (12, 37), 16: (11, 38)}
SPANS.update({y: (10, 39) for y in range(17, 31)})
SPANS.update({31: (11, 39), 32: (12, 38), 33: (13, 38), 34: (14, 37), 35: (15, 36), 36: (17, 34)})
TERM = {y: 29 if y < 21 else 27 for y in range(12, 37)}


def head():
    g = [["."] * 48 for _ in range(64)]
    for y, (xl, xr) in SPANS.items():
        t = TERM[y]
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                k = "#"
            elif y <= 14:
                k = "w" if y == 12 else "g" if y == 13 else "z"
            elif x == xl + 1:
                k = "G"
            elif x < t:
                k = "S"
            elif x < t + 2:
                k = "x"
            elif x < t + 4:
                k = "G"
            elif x < xr - 2:
                k = "z"
            else:
                k = "g"
            g[y][x] = k
    # the lichen beard's gaps under the moustache (the locks are painted over them in compose)
    BEARD_SPAN = {37: (15, 35), 38: (13, 37), 39: (12, 38), 40: (11, 39), 41: (11, 39)}
    BEARD_SPAN.update({y: (11, 39) for y in range(42, 52)})
    BEARD_SPAN.update({y: (13, 37) for y in range(52, 58)})
    # bark pauldrons at the corners, rounded, and the bark breastplate under the beard
    for y in range(45, 64):
        for x in range(0, min(12, [3, 5, 7, 8, 9, 10][min(5, y - 45)] + max(0, y - 50) // 3)):
            g[y][x] = "P"
        for x in range(48 - min(10, [2, 4, 6, 7, 8][min(4, y - 45)] + max(0, y - 50) // 3), 48):
            g[y][x] = "P"
    for y in range(54, 64):
        for x in range(10, 39):
            g[y][x] = "P"
    for y, (xl, xr) in BEARD_SPAN.items():
        for x in range(xl, xr + 1):
            g[y][x] = "g" if (x + y) % 5 else "m"
    return ["".join(r) for r in g]


def bark(rows):
    """The pauldrons and breastplate: bark with a dark rim and vertical ridged grain that wanders a pixel as
    it runs, a straw glint on the ridges' lit edges, the far side darker."""
    g = [list(r) for r in rows]
    mask = {(x, y) for y, r in enumerate(g) for x, ch in enumerate(r) if ch == "P"}
    plate = lambda x, y: 0 if x < 10 + (y < 54) * 2 else 2 if x > 38 - (y < 54) * 2 else 1  # noqa: E731
    wave = [0, 0, 1, 1, 1, 0, 0, -1, -1, -1]
    for (x, y) in mask:
        rim = any(((x + dx, y + dy) not in mask or plate(x + dx, y + dy) != plate(x, y)) and
                  0 <= x + dx < 48 and 0 <= y + dy < 64 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        r = (x + wave[(y + x // 4) % 10]) % 4
        far = plate(x, y) == 2
        if rim:
            k = "k"
        elif r == 0:
            k = "k" if far else "b"
        elif r == 1 and not far:
            k = "Y" if y % 3 == 0 else "B"
        else:
            k = "b" if far and r == 3 else "B"
        g[y][x] = k
    return ["".join(r) for r in g]


# The lichen beard as locks placed by hand back to front: (root, tip, half-width), widest near the root,
# tapering to tips that hang over the breastplate; lit on the near side, the shade side's rim in sage.
LOCK_TONES = {"lit": "W", "shade": "L", "rib": "G", "edge": "L", "ink": "g"}
LOCKS = [((13, 35), (8, 56), 3.2), ((37, 35), (42, 55), 2.8), ((16, 37), (12, 60), 3.4),
         ((34, 37), (38, 60), 3.0), ((19, 37), (16, 64), 3.5), ((31, 37), (33, 64), 3.2),
         ((23, 38), (21, 67), 3.8), ((27, 38), (28, 66), 3.5), ((25, 40), (25, 62), 2.0)]


def beard(g):
    for r_, t_, w_ in LOCKS:
        g = P.leaf(g, r_, t_, w_, LOCK_TONES, bulge=0.2)
    return g


# The fronds, placed by hand back to front: (root, tip, half-width). The back ones stand behind the head;
# the side fronds sweep out where Higins's ears were; the front ones grow from the scalp over the crown.
LEAF_TONES = {"lit": "G", "shade": "g", "rib": "m", "edge": "F", "ink": "#"}
BACK_TONES = {"lit": "g", "shade": "m", "rib": "#", "edge": "G", "ink": "#"}
FRONDS_BACK = [((21, 14), (11, -9), 5.5), ((28, 14), (39, -9), 5.0)]
FRONDS_SIDE = [((15, 19), (-4, 13), 5.5), ((14, 25), (-2, 33), 4.0), ((35, 19), (51, 12), 4.5),
               ((36, 25), (50, 31), 3.5)]
FRONDS_FRONT = [((18, 15), (0, 2), 5.5), ((31, 15), (48, 3), 5.0), ((24, 14), (21, -10), 5.5),
                ((28, 14), (33, -9), 4.0)]


def fronds(g):
    behind = lambda k: k == "."  # noqa: E731
    for r_, t_, w_ in FRONDS_BACK:
        g = P.leaf(g, r_, t_, w_, BACK_TONES, where=behind, serrate=3, tip_key="L")
    for r_, t_, w_ in FRONDS_SIDE:
        g = P.leaf(g, r_, t_, w_, LEAF_TONES, where=lambda k: k in ".OrRYWkB", serrate=3, tip_key="W")
    for r_, t_, w_ in FRONDS_FRONT:
        g = P.leaf(g, r_, t_, w_, LEAF_TONES, where=lambda k: k not in "SGx", serrate=3, tip_key="W",
                   tip_from=0.78)
    return P.paste(g, TOADSTOOL, 0, 0)


# ---------------------------------------------------------------- stamps ('.' keeps the base)
# the toadstool head of his staff, up in the top-left corner: a red cap with lichen spots, straw gills
TOADSTOOL = P.stamp("""
RRRWRRR#...
RRWWRRRr#..
RRRRRRWrr#.
WRRRRRrrr#.
RRRWRrrrrr#
rRRrrrrWrr#
#rrrrrrrrr#
.#YYYYYYY#.
...#BBk#...
...#Bbk#...
...#Bbk#...
""")
# a heavy brow ridge in moss, the inner ends pulled low, a lichen tuft at each outer end
BROW_L = P.stamp("""
WLL..........
LWWmmmm......
.LmmmmmmmmG..
..GgmmmmmmmmS
.......Ggmmm.
""")
BROW_R = P.stamp("""
........LLW
....mmmmWWL
.Gmmmmmmmm.
mmmmmmmgG..
.mmmgG.....
""")
# amber eyes, narrowed under the ridge: a heavy lash sloping down to the inner corner, a straw iris with
# a black pupil and the catchlight on its upper left, a moss lower lid
EYE_L = P.stamp("""
#m........
.###mmmm..
.########m
.#WBW#B###
.WWYB#YYW#
.gWYYYYWm.
..mmmmmm..
""")
EYE_R = P.stamp("""
.......#
..mmmm##
m######.
##BW#BW.
#YB#YYW.
.mYYYWg.
..mmmm..
""")
EYE_L_CLOSED = P.stamp("""
#m........
.mmmmmmm..
.gSSSSSGmm
.SSSWSSSGm
.#mSSSSm#.
..m####m..
..........
""")
EYE_R_CLOSED = P.stamp("""
.......#
..mmmmmm
mGSSSSGm
mSSWSSG.
#mSSSm#.
.m###m..
........
""")
# a broad fungal nose: the bridge lit on the near side, a bulbous tip with a sheen, nostrils
NOSE = P.stamp("""
.Sg.....
.Sg.....
.SGg....
.SGg....
.SSGg...
.SSGg...
SSSGGg..
SSSSGgg.
SWSSGGg.
SWWSSGgm
GSSSGgm#
mG#GG#m.
.mmmmm..
""")
# the lichen moustache: two wings drooping out over the beard, a gap at the middle for the mouth
MOUSTACHE = P.stamp("""
............LWWLLWWL............
.........mLWWWLLLLWWWLLm........
......mLWWLLWWLmmLLWWLLWLLm.....
....mLWWLGLWWLm###mLWLGLWWLLm...
..mLWLGmLWLGm#.....#mLWLGmLWLm..
.mLWLGm.mLGm.........mGLm.mGLLm.
mLWLm...mGm...........mmm..mGLm.
mLLm.....m..................mGm.
.mm..........................m..
""")
MOUTH = P.stamp("""
.#####.
.mrrrm.
""")
MOUTH_TALK = P.stamp("""
.#######.
#WWmWWmW#
#kkrrrkk#
.#krrrk#.
..#####..
""")
# fungal speckles on the skin: moss dots on the lit plane, light dots in the shade
SPECKS = [(14, 19, "g"), (16, 17, "g"), (21, 16, "m"), (24, 18, "g"), (13, 28, "g"), (17, 31, "m"),
          (12, 25, "g"), (20, 29, "g"), (34, 17, "S"), (36, 21, "S"), (33, 29, "S"), (36, 30, "x"),
          (31, 16, "S"), (19, 18, "g"), (15, 32, "g"), (22, 32, "m"), (11, 21, "m"), (37, 26, "S")]
# the face's planes by hand: the sockets under the ridge, the cheekbone lit with the hollow beneath, the
# far cheek in shade, the temple, the furrows between the brows
SHADE = {15: [(13, "zzzzzzzzzzzzzzzzzzzzzzz")], 16: [(12, "zz"), (17, "z"), (22, "z"), (30, "z"), (35, "zz")],
         17: [(11, "G"), (36, "zg")], 18: [(11, "G"), (36, "zg")], 19: [(11, "Gz"), (35, "zgg")],
         20: [(11, "Gz"), (35, "zgg")], 21: [(11, "z"), (36, "gg")], 22: [(11, "z"), (37, "g")],
         23: [(11, "z")], 24: [(11, "z")], 25: [(11, "z")],
         28: [(13, "xSSSx"), (30, "zz")], 29: [(12, "xSSSSx"), (30, "zzg")], 30: [(12, "zxxSxz"), (30, "zgg")],
         31: [(12, "zzzzxz"), (29, "zzgg"), (22, "m")], 32: [(12, "gzzz"), (21, "m"), (29, "zgg")],
         33: [(13, "ggz"), (20, "m"), (30, "gg")], 34: [(14, "gz"), (19, "m")],
         16 + 0: [(12, "zz"), (17, "z"), (22, "z"), (30, "z"), (35, "zz")]}
# the elder's brow: two furrows across the forehead, each lit below, bark-like
WRINKLES = {16: [(15, "gmgg"), (24, "gmmg")], 17: [(15, "SS"), (25, "SS")], 18: [(17, "gg"), (24, "gmg")]}

POS = {"brow_l": (9, 18), "brow_r": (28, 18), "eye_l": (11, 21), "eye_r": (30, 21), "nose": (23, 21),
       "moustache": (9, 33), "mouth": (22, 38), "mouth_talk": (21, 38)}


BASE = bark(head())


def compose(expr="neutral"):
    g = BASE
    for x, y, k in SPECKS:
        g = P.patch(g, {y: [(x, k)]})
    g = P.patch(P.patch(g, SHADE), WRINKLES)
    g = beard(fronds(g))
    if expr == "closed":
        g = P.paste(g, EYE_L_CLOSED, *POS["eye_l"])
        g = P.paste(g, EYE_R_CLOSED, *POS["eye_r"])
    else:
        g = P.paste(g, EYE_L, *POS["eye_l"])
        g = P.paste(g, EYE_R, *POS["eye_r"])
    g = P.paste(g, BROW_L, *POS["brow_l"])
    g = P.paste(g, BROW_R, *POS["brow_r"])
    g = P.paste(g, NOSE, *POS["nose"])
    g = P.paste(g, MOUSTACHE, *POS["moustache"])
    if expr == "talking":
        g = P.paste(g, MOUTH_TALK, *POS["mouth_talk"])
    else:
        g = P.paste(g, MOUTH, *POS["mouth"])
    return g


EXPRS = K.EXPRS
frames, images, main = K.bind(globals())

if __name__ == "__main__":
    K.cli(globals())
