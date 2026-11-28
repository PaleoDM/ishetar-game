"""Pinto Gambino's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I pinto.py                 # writes out/pinto-portrait.png (neutral, talking, eyes closed)
    python3 -I pinto.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Janet: a wide hat brim across the top of the
frame over the brow, hair out at the sides beneath it, and the face set low with the chin at row 52.
Everything that makes the character is repainted; see README.md for the record. Rules:
planning/design/portrait-grammar.md.

The hat and face are laid from span tables (lit on the near side) and modelled by hand. The curls are a
mass of small hand-placed curls, each lit on its upper left and dark on its lower right. Pinto cannot open
his mouth (an oath seals it), so his talking frame is the pressed lips working, not an open mouth. Keys x,
z, w, t and c are hand-placed dither (pgrid.dither).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Pinto Gambino"
KEY = "pinto"
SHEET_KEY = "npc-pinto"
BASE_SHEET, BASE_MIRROR = "janet", False
REFS = [("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-pinto-map.png"), ("k", 4))]
LINES = ["That is salt. Special salt.", "I would not look at it."]

# 15 colours on the Genesis grid, after the map sprite (a mustard felt hat, dark curls, a brown tweed
# coat, a red waistcoat, a cream collar, the humming iron box). Shared tones: the curls' dark is the hat's
# band and the coat's shade; the coat is the curls' mid and his irises; the skin's line is the curls'
# sheen; cream is the hat's sheen, the collar, the eye whites and the box's glints; the sky is the sweat
# drop.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "W": 0xFCFCD8,  # cream: the hat's sheen, collar, eye whites, catchlights
    "Y": 0xD8B448,  # the felt hat, mustard
    "y": 0x906C24,  # hat shade, the road behind him
    "K": 0x482400,  # curls dark, the hat band, the coat's shade
    "C": 0x906C48,  # tweed coat, the curls' mid, irises
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin
    "e": 0xD8906C,  # skin shadow
    "k": 0xB46C48,  # skin's line, the curls' sheen
    "R": 0xB42424,  # waistcoat red, the lips
    "I": 0xB4B4B4,  # the iron box, lit
    "i": 0x6C6C6C,  # iron shade
    "E": 0x90FCB4,  # the box's hum
    "B": 0x90B4FC,  # the sky, the sweat drop
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "w": ("e", "k"), "t": ("Y", "y"), "c": ("C", "K")}
BACKDROP = P.backdrop([(0, "B"), (34, "y")])


def brim_top(x):
    return 11 + round(((x - 24) / 24.0) ** 2 * 4) + (1 if x in (6, 7, 8, 40, 41) else 0)


def brim_bot(x):
    return 17 + round(((x - 24) / 24.0) ** 2 * 5) + (1 if x in (5, 6, 7, 8, 9, 39, 40, 41, 42) else 0)


# the face: (xl, xr) per row, round halfling cheeks; the terminator by the nose
SPANS = {y: (11, 38) for y in range(16, 41)}
SPANS.update({41: (12, 38), 42: (12, 37), 43: (13, 37), 44: (13, 36), 45: (14, 36), 46: (15, 35),
              47: (16, 34), 48: (17, 33), 49: (19, 32), 50: (21, 30), 51: (23, 28)})
TERM = 29
CURL_L = {y: (1 if y > 18 else 3, 13) for y in range(14, 46)}
CURL_R = {y: (36, 46 if y > 18 else 44) for y in range(14, 42)}


def masses():
    g = [["."] * 48 for _ in range(64)]
    for side in (CURL_L, CURL_R):
        for y, (a, b) in side.items():
            for x in range(a + max(0, y - 40), b + 1 - max(0, y - 38) * (side is CURL_R)):
                g[y][x] = "U"
    for y, (xl, xr) in SPANS.items():
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                k = "#" if y > 30 or x == xr else "k"
            elif x == xl + 1:
                k = "s"
            elif x < TERM:
                k = "S"
            elif x < TERM + 2:
                k = "x"
            elif x < xr - 4:
                k = "s"
            elif x < xr - 1:
                k = "z"
            else:
                k = "e"
            g[y][x] = k
    # the neck, short, in the chin's shadow
    for y in range(51, 55):
        for x in range(21, 31):
            if g[y][x] == ".":
                g[y][x] = "#" if x in (21, 30) else "w" if y == 51 else "z" if x > 26 else "e"
    # the coat at both shoulders, the cream collar, the waistcoat
    for y in range(50, 64):
        for x in range(48):
            if g[y][x] != ".":
                continue
            reach = 13 + (y - 50)
            if x < 21 - (y - 52) // 2 or x > 30 + (y - 52) // 2:
                g[y][x] = "T" if (x < reach or x > 47 - reach) else g[y][x]
            elif y >= 53:
                g[y][x] = "V"
    # the iron box hugged at his chest
    for y in range(55, 64):
        for x in range(12, 37):
            g[y][x] = "X"
    return ["".join(r) for r in g]


def hat(rows):
    """The floppy felt hat: a crown with a pinch down its middle cut by the top edge, a dark band with a
    cream stitch, and a wide brim drooping at the sides, lit on top from the left, its underside in shade."""
    g = [list(r) for r in rows]
    for y in range(0, 12):
        a, b = (11 - min(3, y // 3), 37 + min(3, y // 3))
        for x in range(a, b + 1):
            if x in (a, b):
                k = "#"
            elif y >= 9:
                k = "#" if y == 11 else "k" if y == 9 and a + 2 < x < 22 else "K"
            elif x == 24 or (x == 25 and y > 3):
                k = "y"  # the pinch
            elif x < 24:
                k = "W" if x == 17 - y // 3 and y < 8 else "t" if x <= a + 1 or x == 23 else "Y"
            else:
                k = "y" if x > b - 3 else "t" if x > 30 else "Y"
            g[y][x] = k
    for x in range(48):
        t, b = brim_top(x), brim_bot(x)
        for y in range(t, b + 1):
            if g[y][x] in "K#W" and y < 12 and 12 - 3 <= x <= 39:
                continue
            if y == t:
                k = "#" if x < 3 or x > 44 or y > 12 else "y"
            elif y == b:
                k = "#"
            elif y == b - 1:
                k = "y"
            elif y == b - 2:
                k = "t"
            else:
                k = "W" if (y == t + 1 and x % 4 == 1 and x < 22) else "Y" if x < 34 else "t"
            g[y][x] = k
    return ["".join(r) for r in g]


# Curls: centres placed by hand on a loose staggered pattern; each pixel takes its nearest curl and is lit
# on that curl's upper left (the sheen), mid in the body and dark on the lower right and between curls.
CURLS = [(2, 19), (6, 18), (10, 19), (4, 23), (8, 22), (12, 23), (2, 27), (6, 26), (10, 27), (3, 31),
         (7, 30), (11, 31), (2, 35), (6, 34), (10, 35), (4, 39), (8, 38), (12, 39), (6, 43), (10, 43),
         (38, 19), (42, 18), (46, 19), (40, 23), (44, 22), (38, 27), (42, 26), (46, 27), (39, 31),
         (43, 30), (47, 32), (40, 35), (44, 34), (41, 39), (14, 18), (18, 19), (22, 18), (26, 19),
         (30, 18), (34, 19)]


def curls(rows):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch != "U" and not (ch in "Ssxzek" and 16 <= y <= 20):
                continue
            cx, cy = min(CURLS, key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2)
            dx, dy = x - cx, y - cy
            d2 = dx * dx + dy * dy
            if ch != "U" and (d2 > 3 or y > 18 + (abs(x - 24) < 8)):
                continue  # the fringe: only the curls' bodies dip onto the brow
            far = x > 30
            if d2 > 4:
                k = "#" if far else "K"
            elif dx + dy <= -1 and d2 <= 2:
                k = "C" if far else "k"
            elif dx + dy >= 2:
                k = "K"
            else:
                k = "c" if far else "C"
            r[x] = k
    return ["".join(r) for r in g]


def cloth(rows):
    """Tweed (T) in brown with dark and light flecks; the waistcoat (V) red with gold buttons; the box (X)
    grey iron with a dark rim, rivets and a seam that hums."""
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == "T":
                far = x > 24
                f = (x * 7 + y * 3) % 9
                r[x] = "K" if f == 0 or (far and f < 3) else "k" if f == 4 and not far else "C"
            elif ch == "V":
                r[x] = "Y" if x == 26 and y % 3 == 0 else "K" if x in (21, 30) else "R"
            elif ch == "X":
                if y == 55 or x in (12, 36):
                    r[x] = "#"
                elif y == 56:
                    r[x] = "W" if x % 6 == 2 else "I"
                elif y == 59:
                    r[x] = "E" if 16 < x < 33 and x % 2 == 0 else "i"
                elif x in (13, 35) or y == 63:
                    r[x] = "i"
                else:
                    r[x] = "W" if (x - 14) % 7 == 0 and y in (57, 61) else "I" if x < 30 else "i"
    # his fingers round the box's upper corners
    for y, segs in {54: [(11, "#e#"), (35, "#e#")], 55: [(10, "#sse#"), (34, "#sse#")],
                    56: [(10, "#Ssk#"), (34, "#ssk#")], 57: [(10, "#sk#"), (35, "#sk#")],
                    58: [(10, "#se#"), (35, "#se#")], 59: [(11, "##"), (35, "##")]}.items():
        for x, s_ in segs:
            for i, ch in enumerate(s_):
                g[y][x + i] = ch
    # the collar points, cream, either side of the neck
    for y, segs in {50: [(17, "#WW#"), (29, "#WW#")], 51: [(16, "#WWW#"), (29, "#WWW#")],
                    52: [(15, "#WWWe#"), (29, "#eWWW#")], 53: [(14, "#WWWe#"), (30, "#eWWW#")],
                    54: [(13, "##WWe#"), (31, "#eW##")]}.items():
        for x, s in segs:
            for i, ch in enumerate(s):
                g[y][x + i] = ch
    return ["".join(r) for r in g]


# ---------------------------------------------------------------- stamps ('.' keeps the base)
# raised brows, worried: the inner ends lifted
BROW_L = P.stamp("""
.....KKK
..KKK..K
KKK.....
""")
BROW_R = P.stamp("""
KKK....
K..KK..
.....KK
""")
# wide nervous eyes: white all round a brown iris, the catchlight on its upper left
EYE_L = P.stamp("""
..#####..
.#WWWWW#.
#WWKKKWW#
#WKWKCKW#
#WKCCCKW#
.#WKKKW#.
..ek#ke..
""")
EYE_R = P.stamp("""
.#####.
#WWWWW#
#WKKKW#
#KWKCK#
#WCCCK#
.#WKW#.
..ek#e.
""")
EYE_L_CLOSED = P.stamp("""
..eeeee..
.essSsse.
esSSSSSse
sSSSSSSSs
k#sSSSs#k
.e##s##e.
..eeeee..
""")
EYE_R_CLOSED = P.stamp("""
.eeeee.
essSsse
sSSSSSs
sSSSSSs
#sSSSs#
.##s##.
.eeeee.
""")
# a round button nose with a sheen
NOSE = P.stamp("""
..Se..
..Se..
.SSse.
SWSSse
SSSsek
eSseek
.kkkk.
""")
# lips pressed shut as though sewn: a flat line, the cheeks puffed either side
MOUTH = P.stamp("""
.e.......e.
ek#######ke
..eRRRRRe..
...eeeee...
""")
# talking: "Mm! Mm-mm." The pressed line wobbles and bunches to one side, the cheek puffs
MOUTH_TALK = P.stamp("""
.e....eee..
ek##..#k#e.
.eR####RRke
..eRRRRe...
...eeee....
""")
# a nervous sweat drop at the far temple
DROP = P.stamp("""
..#..
.#B#.
#BWB#
#BBB#
.###.
""")
# the halfling ears, small and pointed, out of the curls
EAR_L = P.stamp("""
#.....
k#....
Sk##..
sSSe#.
sSse#.
.sSe#.
.ese#.
..##..
""")
EAR_R = P.stamp("""
....#
...#e
.##ek
#esek
#eek.
.##..
""")
# the face's planes by hand: the brim's shadow across the brow, rosy cheeks puffed, the jowl's shade
SHADE = {19: [(12, "eeezzzzzzzzzzzzzzzzzzeee")], 20: [(12, "ezzzzzzzzzzzzzzzzzzzzzze")],
         21: [(12, "zxxxxxxxxxxxxxxxxxx"), (33, "zzz")], 22: [(12, "s"), (34, "zz")], 23: [(12, "sx"), (34, "zz")],
         24: [(12, "sx"), (34, "zz")], 25: [(12, "sx"), (34, "zz")], 34: [(12, "sx"), (33, "zzz")],
         35: [(12, "sx"), (33, "zzz")], 41: [(13, "sx"), (29, "x"), (32, "zz")], 42: [(13, "sxx"), (31, "zzz")],
         43: [(14, "sx"), (31, "zzz")], 36: [(13, "zz"), (34, "ee")], 37: [(14, "z"), (33, "ze")],
         38: [(14, "zz"), (32, "zze")], 39: [(15, "zz"), (32, "ze")], 40: [(16, "z"), (31, "zze")],
         44: [(20, "z"), (30, "z")], 45: [(17, "zz"), (31, "zz")], 46: [(18, "zzzz"), (28, "zzzz")],
         47: [(19, "zzzzzzzzzzzzz")], 48: [(21, "eezzzzzee")]}
BLUSH = {35: [(16, "zxzx")], 36: [(15, "xzxzx"), (32, "zz")], 37: [(16, "zxz"), (32, "z")]}

POS = {"brow_l": (14, 24), "brow_r": (29, 24), "eye_l": (14, 26), "eye_r": (29, 26), "nose": (23, 31),
       "mouth": (19, 40), "drop": (35, 21), "ear_l": (6, 25), "ear_r": (37, 26)}

BASE = cloth(curls(hat(masses())))


def compose(expr="neutral"):
    g = P.patch(P.patch(BASE, SHADE), BLUSH)
    g = P.paste(g, EAR_L, *POS["ear_l"])
    g = P.paste(g, EAR_R, *POS["ear_r"])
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
    g = P.paste(g, DROP, *POS["drop"])
    return g


EXPRS = K.EXPRS
frames, images, main = K.bind(globals())

if __name__ == "__main__":
    K.cli(globals())
