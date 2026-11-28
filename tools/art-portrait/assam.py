"""Father Assam's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I assam.py                 # writes out/assam-portrait.png (neutral, talking, eyes closed)
    python3 -I assam.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Frayja: a frontal old man's head filling the frame, the
crown cut by the top edge, hair only at the sides, heavy knit brows over small eyes, a long nose and a hard frown,
a collar at the foot. Everything that makes the character is repainted; see README.md for the record. Rules:
planning/design/portrait-grammar.md.

Assam is the priest of the Dawnfather, the Duchess's healer of the Sun, "bitter, and angrier than he should be",
after his map sprite: a raised saffron hood with a white rim, grey hair at the temples, a short grey beard round a
hard mouth, a gold sun at the breast. The hood is shaded in bands from its opening; the beard and the temple hair
are hand-placed locks (pgrid.leaf). Keys x, z and t are hand-placed dither (pgrid.dither).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Father Assam"
KEY = "assam"
SHEET_KEY = "npc-assam"
BASE_SHEET, BASE_MIRROR = "frayja", False
REFS = [("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-assam-map.png"), ("k", 4)),
        ("boss form at 4x", os.path.join(K.MAP_OUT, "mon-father-assam-map.png"), ("k", 4))]
LINES = ["The sun heals what the gods", "have not yet taken. Do not", "look at me."]

# 15 colours on the Genesis grid, after the map sprite (saffron hood and robe, white rim, grey hair and beard,
# gold). Shared tones: the saffron's shade is the skin's line and his irises; the saffron's light is the sun's
# shade; the beard's darkest is the hood's deepest fold; white is the hood's rim, the V and the catchlights; the
# chapel's cool stone behind him is the only colour he doesn't wear.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "W": 0xFCFCD8,  # the hood's rim, the V, catchlights
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin
    "e": 0xD8906C,  # skin shadow
    "d": 0xD8D8D8,  # grey hair and beard, light
    "D": 0x909090,  # grey
    "k": 0x484848,  # grey, darkest; the hood's deepest fold
    "R": 0xD86C24,  # saffron
    "Q": 0xFCB448,  # saffron light; the sun's shade
    "r": 0x904800,  # saffron shade; the skin's line; irises
    "Y": 0xFCD848,  # gold: the sun
    "B": 0x48486C,  # the chapel's stone
    "b": 0x6C6C90,  # the stone's light
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "t": ("R", "r")}


def stone():
    """The chapel wall behind him: cool stone blocks in a running bond, each lit along its top edge."""
    out = []
    for y in range(64):
        row = []
        for x in range(48):
            off = 6 if (y // 7) % 2 else 0
            if y % 7 == 6 or (x + off) % 12 == 11:
                row.append("k")
            elif y % 7 == 0:
                row.append("b")
            else:
                row.append("B")
        out.append("".join(row))
    return out


BACKDROP = stone()

HOOD = {y: (max(0, 6 - y // 3), min(47, 41 + y // 3)) for y in range(0, 64)}


def _hw(y):
    return min(15.0, 4 + (y - 6) * 1.9)


OPEN = {y: (round(23.5 - _hw(y)), round(23.5 + _hw(y))) for y in range(7, 64)}
TERM = 23


def hood_tone(x, y, a, b):
    """The white rolled rim round the opening, then the saffron in bands following it, lit on the near (left)
    side and the crown, the far side in shade, a fold line every few pixels out from the rim."""
    o = OPEN.get(y)
    d = (o[0] - x if x < o[0] else x - o[1]) if o else 7 - y + abs(x - 24) // 3
    near = x < 24
    if x in (a, b) or d <= 0:
        return "#"
    if d <= 2:
        return "W" if (d == 2 or near) else "Q"
    if d == 3:
        return "r"
    if d % 5 == 0:
        return "r" if near else "k"
    if y > 48:
        return "t" if near else "r"
    if near:
        return "Q" if d % 5 in (1, 2) and y < 34 else "R"
    return "R" if d % 5 == 1 else "t"


def masses():
    g = [["."] * 48 for _ in range(64)]
    for y, (a, b) in HOOD.items():
        o = OPEN.get(y)
        for x in range(a, b + 1):
            if o and o[0] < x < o[1]:
                continue
            g[y][x] = hood_tone(x, y, a, b)
    for y in range(7, 52):
        xl, xr = OPEN[y]
        for x in range(xl + 1, xr):
            if y < 10:
                k = "e" if y < 9 else "z"  # the hood's shadow across the brow
            elif x == xl + 1:
                k = "z"
            elif x < TERM:
                k = "S"
            elif x < TERM + 2:
                k = "x"
            elif x < xr - 6:
                k = "s"
            elif x < xr - 3:
                k = "z"
            else:
                k = "e"
            g[y][x] = k
    # below the beard, inside the opening: the robe with a white V down to the gold sun at the breast
    for y in range(50, 64):
        xl, xr = OPEN[y]
        for x in range(xl + 1, xr):
            v = abs(x - 23.5)
            if abs(v - (63 - y) * 0.9) < 1.0 and y < 60:
                g[y][x] = "W"
            elif v < (63 - y) * 0.9:
                g[y][x] = "e" if y < 54 else "z"
            else:
                g[y][x] = "t" if x > 30 else "R"
    return ["".join(r) for r in g]


GREY = {"lit": "d", "shade": "D", "rib": "k", "edge": "D", "ink": "#"}
# grey hair at the temples under the hood, and the short beard round the jaw and chin: locks placed by hand
TEMPLES = [((11, 16), (12, 34), 2.6), ((36, 16), (35, 34), 2.4), ((12, 20), (14, 38), 1.8),
           ((35, 20), (33, 38), 1.6)]
BEARD = [((12, 36), (16, 52), 2.6), ((35, 36), (31, 52), 2.4), ((15, 41), (20, 56), 3.0),
         ((32, 41), (28, 56), 2.8), ((19, 45), (22, 58), 3.0), ((28, 45), (25, 58), 2.8),
         ((23.5, 47), (23.5, 59), 2.6)]

# ---------------------------------------------------------------- stamps ('.' keeps the base)
# heavy grey brows knit down toward the nose: the anger
BROW_L = P.stamp("""
dD.........
ddDDd......
.dddddDD...
..DDdddddDk
.....kDDddk
.........kk
""")
BROW_R = P.stamp("""
.........Dd
......dDDdd
...DDddddd.
kDdddddDD..
kddDDk.....
kk.........
""")
# small glaring eyes, the lower lid pushed up
EYE_L = P.stamp("""
.########.
#WWrr#rWW#
.#WrWrrW#.
..rrrrrr..
.e......e.
""")
EYE_R = P.stamp("""
.########.
#WWr#rrWW#
.#WrrWrW#.
..rrrrrr..
.e......e.
""")
EYE_L_CLOSED = P.stamp("""
.rrrrrrrr.
#sSSSSSSs#
.#sSSSSs#.
..######..
.e......e.
""")
EYE_R_CLOSED = P.stamp("""
.rrrrrrrr.
#sSSSSSSs#
.#sSSSSs#.
..######..
.e......e.
""")
# a long straight nose with a hard bridge, lit on the near side, and the furrows beside the nostrils
NOSE = P.stamp("""
..Sz...
..Sz...
..Sz...
..Ssz..
..SSz..
.SSsze.
.SWSsze
rSSssee
.rerrer
""")
# a moustache over a hard mouth turned down at the corners
MOUSTACHE = P.stamp("""
...DddddkdddD...
.DddddDk.kDdddD.
DdDDk#......kDDd
DD...........kDD
""")
MOUTH = P.stamp("""
.######.
#......#
""")
MOUTH_TALK = P.stamp("""
.######.
#WWWWWW#
#rrrrrr#
.#rrrr#.
..####..
""")
# the Dawnfather's sun at the breast, where the white V meets
SUN = P.stamp("""
.#.#Y#.#.
..#YYY#..
##YYWYQ##
..#YQQ#..
.#.#Q#.#.
""")
SHADE = {12: [(15, "eeee"), (26, "eeeee")], 13: [(15, "SSSS"), (26, "SSSSS")], 15: [(17, "eeeeee"), (27, "eee")],
         16: [(17, "SSSSSS")], 17: [(22, "e..e")], 18: [(22, "e..e")], 30: [(12, "zz"), (33, "zz")], 31: [(12, "z"), (34, "z")],
         33: [(13, "x.x"), (31, "zz")], 34: [(14, "x"), (30, "zzz")]}

POS = {"brow_l": (11, 20), "brow_r": (25, 20), "eye_l": (12, 25), "eye_r": (26, 25), "nose": (20, 29),
       "moustache": (16, 37), "mouth": (20, 42), "sun": (19, 58)}

BASE = masses()


def compose(expr="neutral"):
    g = P.patch(BASE, SHADE)
    for r_, t_, w_ in TEMPLES + BEARD:
        g = P.leaf(g, r_, t_, w_, GREY, where=lambda k: k in "SsxzeRQrtW", bulge=0.3)
    if expr == "closed":
        g = P.paste(g, EYE_L_CLOSED, *POS["eye_l"])
        g = P.paste(g, EYE_R_CLOSED, *POS["eye_r"])
    else:
        g = P.paste(g, EYE_L, *POS["eye_l"])
        g = P.paste(g, EYE_R, *POS["eye_r"])
    g = P.paste(g, BROW_L, *POS["brow_l"])
    g = P.paste(g, BROW_R, *POS["brow_r"])
    g = P.paste(g, NOSE, *POS["nose"])
    g = P.paste(g, MOUTH_TALK if expr == "talking" else MOUTH, *POS["mouth"])
    g = P.paste(g, MOUSTACHE, *POS["moustache"])
    g = P.paste(g, SUN, *POS["sun"])
    return g


EXPRS = K.EXPRS
frames, images, main = K.bind(globals())

if __name__ == "__main__":
    K.cli(globals())
