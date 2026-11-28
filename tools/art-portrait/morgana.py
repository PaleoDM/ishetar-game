"""Morgana's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I morgana.py                 # writes out/morgana-portrait.png (neutral, talking, eyes closed)
    python3 -I morgana.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's May: a young woman's face set low in the frame
under a great mass of curls that fills the top and both sides, the eyes low (rows 29-35), the chin at row
51. Everything that makes the character is repainted; see README.md for the record. Rules:
planning/design/portrait-grammar.md.

Morgana is the coven's youngest hag in her glamour as the Lily's portraitist: lovely, smug and a little
wrong. The curls are hand-placed ringlets (each pixel takes its nearest curl, lit on the curl's upper
left); the beret, the brush behind her ear and the face are laid by hand. Keys x, z, w, m and c are
hand-placed dither (pgrid.dither).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Morgana"
KEY = "morgana"
SHEET_KEY = "npc-morgana"
BASE_SHEET, BASE_MIRROR = "may", False
REFS = []
LINES = ["A sitter! The tall one, yes.", "Chin up. Perfect."]

# 15 colours on the Genesis grid, after the stand-in palette (plum-black curls, a rose smock, gold trim)
# and her trade (a painter's beret and brush). Shared tones: the hair's mid is the skin's line and her
# eyeshadow's depth; the hair's sheen is the eyeshadow; the skin's cool mauve shadow is the glamour's one
# wrong note; the rose is the beret, the smock, the lips and the paint on her brush and cheek; the gold is
# her eyes, the trim and the brush's handle; the wallpaper's dark is the smock's deepest fold.
PAL = {
    "#": 0x240024,  # ink, a plum-black
    "W": 0xFCFCD8,  # eye whites, catchlights, teeth, the ferrule
    "h": 0x482448,  # curls, dark
    "H": 0x6C486C,  # curls; the skin's line
    "J": 0x906C90,  # curls' sheen, eyeshadow
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin
    "e": 0xB49090,  # skin shadow, a cool mauve
    "P": 0xB44890,  # rose: the beret, smock, lips, paint
    "p": 0x6C2448,  # rose shade
    "Q": 0xFCB4D8,  # rose light
    "Y": 0xD8B448,  # gold: eyes, trim, the brush's handle
    "y": 0x906C24,  # gold shade
    "G": 0x244848,  # the parlor's wallpaper, dark
    "g": 0x486C6C,  # the wallpaper's pattern
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "w": ("e", "H"), "m": ("Q", "s"), "c": ("P", "p")}


def wallpaper():
    """The Lily's parlor behind her: dark green paper with a small diamond pattern."""
    out = []
    for y in range(64):
        out.append("".join("g" if (x + y) % 6 == 0 and (x - y) % 6 == 0 or (x + y) % 6 == 3 and (x - y) % 6 == 3
                           else "G" for x in range(48)))
    return out


BACKDROP = wallpaper()

SPANS = {16: (16, 32), 17: (14, 34), 18: (13, 35)}
SPANS.update({y: (12, 37) for y in range(19, 41)})
SPANS.update({41: (12, 36), 42: (13, 36), 43: (13, 35), 44: (14, 35), 45: (15, 34), 46: (16, 33),
              47: (17, 33), 48: (18, 32), 49: (19, 31), 50: (21, 30), 51: (23, 28)})
TERM = 29
# the curls' outline: (left, right) of the hair per row, the face cut out of it
HAIR = {y: (0, 47) for y in range(0, 40)}
HAIR.update({y: (2 * (y - 39), 47 - 2 * (y - 39)) for y in range(40, 52)})


def masses():
    g = [["."] * 48 for _ in range(64)]
    for y, (a, b) in HAIR.items():
        for x in range(a, b + 1):
            g[y][x] = "U"
    for y, (xl, xr) in SPANS.items():
        for x in range(xl, xr + 1):
            if x == xl:
                k = "H"
            elif x == xr:
                k = "#" if y > 38 else "H"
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
    for y in range(50, 57):
        for x in range(20, 31):
            if g[y][x] in ".U":
                g[y][x] = "#" if x in (20, 30) else "w" if y < 52 else "e" if x > 26 else "s"
    # the smock: a scooped neckline with gold trim, rose cloth to the frame's foot
    for y in range(53, 64):
        for x in range(48):
            d = abs(x - 25)
            if g[y][x] not in ".U" and not (g[y][x] in "se#w" and y > 55):
                continue
            if d > 13 - (y - 53) * 2 or y > 57:
                g[y][x] = "R"
    return ["".join(r) for r in g]


# Ringlets: centres on a loose staggered lattice, each nudged by a fixed jitter, kept inside the hair's
# outline; the hair is the union of the ringlets' discs, so its edge is bumpy. Each pixel takes its
# nearest ringlet: a sheen crescent on the upper left, the body, a dark crescent on the lower right and
# ink in the deepest gaps; the far side a step darker. FRINGE ringlets dip onto the brow over the face.
JIT = [(0, 0), (1, -1), (-1, 1), (1, 1), (-1, 0), (0, 1), (1, 0), (0, -1), (-1, -1)]


def _centres():
    out = []
    for j in range(-1, 14):
        for i in range(-1, 11):
            x = i * 5 + (2.5 if j % 2 else 0) + JIT[(i * 7 + j * 3) % 9][0]
            y = j * 4.2 + JIT[(i * 5 + j * 11) % 9][1]
            a, b = HAIR.get(int(max(0, min(63, y))), (99, -99))
            if a - 1 <= x <= b + 1 and y < 52:
                out.append((x, y))
    return out


CURLS = _centres()
FRINGE = [(16, 18), (21, 16.5), (26, 16), (31, 16.5), (36, 18), (13, 21), (38, 22)]


def curl_tone(x, y, centres, far):
    cx, cy = min(centres, key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2)
    dx, dy = x - cx, y - cy
    r = (dx * dx + dy * dy) ** 0.5
    if r > 3.6:
        return None
    if r > 2.8:
        k = "#" if far or dx + dy > 0 else "h"
    elif dx + dy < -1.4 and r > 0.9:
        k = "H" if far else "J"
    elif dx + dy > 1.4:
        k = "h"
    else:
        k = "h" if far and (x + y) % 2 else "H"
    return k


def curls(rows):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            far = x > 33
            if ch == "U":
                k = curl_tone(x, y, CURLS, far)
                r[x] = k if k else "."
            elif ch in "SsxzeH" and 15 <= y <= 25:
                k = curl_tone(x, y, FRINGE, far)
                if k and ((x - min(FRINGE, key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2)[0]) ** 2 +
                          (y - min(FRINGE, key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2)[1]) ** 2) < 7.5:
                    r[x] = k
    return ["".join(r) for r in g]


def smock(rows):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == "R":
                trim = 0 < y < 63 and any(g[y - 1][xx] not in "RYyp#cPQ" for xx in (x,)) and y < 62
                spat = (x * 11 + y * 7) % 23
                if trim:
                    r[x] = "Y"
                elif y < 63 and g[y - 1][x] == "Y" and r[x] == "R":
                    r[x] = "y"
                elif spat == 0:
                    r[x] = "Q" if x < 24 else "g"
                elif spat == 5:
                    r[x] = "Y"
                else:
                    r[x] = "p" if x > 34 or (x + y) % 5 == 0 else "c" if x > 28 else "P"
    return ["".join(r) for r in g]


# ---------------------------------------------------------------- stamps ('.' keeps the base)
# the painter's beret, tilted over the far side of the crown, a stem nub on top
BERET = P.stamp("""
.........#p#..............
.......##PPp##............
...####QQPPPPp####........
.##QQQQQPPPPPPPPpp###.....
#QQQPPPPPPPPPPPPPPPpp##...
#QPPPPPPPPPPPPPPPPPPPpp##.
#PPPPPPPPPPPPPPPPPPPPPppp#
.#pPPPPPPPPPPPPPPPPPpppp#.
..##ppppppppppppppppp###..
....#################.....
""")
# thin arched brows, the far one raised higher (vanity, and a little scorn)
BROW_L = P.stamp("""
...HHHH.
.HH....H
H.......
""")
BROW_R = P.stamp("""
..HHH..
.H...H.
H.....H
""")
# gold eyes with slit pupils under heavy, long lashes and lilac eyeshadow, half-lidded and smug
EYE_L = P.stamp("""
#.JJJJJ...
.##JJJJJJ.
.#########
##WYW#YW##
.WYYY#YYW.
..eYYYYe..
...eeee...
""")
EYE_R = P.stamp("""
.JJJJ..#
JJJJJ##.
#######.
#WY#YW##
WYY#YYW.
.eYYYe..
..eee...
""")
EYE_L_CLOSED = P.stamp("""
#.JJJJJ...
.JJJJJJJJ.
.JJJsJJJJe
.sSSSSSSs.
##sSSSSs##
..##ss##..
...eeee...
""")
EYE_R_CLOSED = P.stamp("""
.JJJJ..#
JJJJJJJ.
JJsJJJs.
sSSSSSs.
#sSSSs##
.##s##..
..eee...
""")
NOSE = P.stamp("""
.Se..
.Se..
.Sse.
.SSe.
SWSse
eSSeH
.HHH.
""")
# a sly smile, the far corner lifted, rose lips
MOUTH = P.stamp("""
.......H
H#####H.
.pPQPPp.
..ePPe..
""")
# talking: the smile opens, and the teeth are a little too pointed
MOUTH_TALK = P.stamp("""
.......H
H######H
#WWWWWW#
#Wp#Wp#.
.ePPPe..
""")
# the brush tucked behind her ear: a gold handle, a pale ferrule and a wet rose tip
BRUSH_TIP = P.stamp("""
.#..
#Q#.
#PP#
#Pp#
.##.
#WW#
#WW#
""")
BRUSH_TONES = {"lit": "Y", "shade": "y", "rib": "Y", "edge": "Y", "ink": "#"}
SHADE = {21: [(13, "z")], 22: [(13, "z")], 23: [(13, "z")], 38: [(14, "xmmx"), (32, "zz")],
         39: [(14, "mmmm"), (32, "zz")], 40: [(15, "mm"), (31, "zzz")], 41: [(15, "x"), (32, "zz")],
         36: [(32, "z")], 37: [(32, "zz")], 44: [(30, "zz")], 45: [(29, "zzz")], 46: [(18, "z"), (28, "zzzz")],
         47: [(19, "zz"), (27, "zzzz")], 48: [(20, "zzzzzzzzz")], 49: [(21, "zzzzzzz")]}
# a dab of rose paint on the near cheek, and a beauty mark
MARKS = {40: [(17, "PQ")], 41: [(17, "P")], 42: [(32, "#")]}

POS = {"beret": (21, 0), "brow_l": (15, 26), "brow_r": (29, 25), "eye_l": (14, 28), "eye_r": (29, 28),
       "nose": (24, 33), "mouth": (21, 42), "brush": (2, 14)}

BASE = smock(curls(masses()))


def compose(expr="neutral"):
    g = P.leaf(BASE, (13, 40), (4, 20), 1.4, BRUSH_TONES, where=lambda k: k in "hHJ#U.", bulge=0.5)
    g = P.paste(g, BRUSH_TIP, *POS["brush"])
    g = P.paste(g, BERET, *POS["beret"])
    g = P.patch(P.patch(g, SHADE), MARKS)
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
    return g


EXPRS = K.EXPRS
frames, images, main = K.bind(globals())

if __name__ == "__main__":
    K.cli(globals())
