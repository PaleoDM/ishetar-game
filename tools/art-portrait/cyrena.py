"""Cyrena's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I cyrena.py                 # writes out/cyrena-portrait.png (neutral, talking, eyes closed)
    python3 -I cyrena.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Sarah, mirrored so she turns toward the text
box: a young woman's head filling the frame, long hair falling down both sides to the frame's foot, a
fringe across the brow and big eyes. Everything that makes the character is repainted; see README.md for
the record. Rules: planning/design/portrait-grammar.md.

Cyrena is the spring nymph who keeps the Lily's waters and warns anyone who will listen. The hair is
locks from a hand-typed profile shifted by a wave as they fall, so the strand lines ripple like running
water; the face is laid from a contour table and modelled by hand. Keys x, z, w and c are hand-placed
dither (pgrid.dither).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Cyrena"
KEY = "cyrena"
SHEET_KEY = "npc-cyrena"
BASE_SHEET, BASE_MIRROR = "sarah", True
REFS = []
LINES = ["Listen closely. The three who", "greet you are no sisters.", "They are hags."]

# 14 colours on the Genesis grid, after the stand-in palette (pale aqua skin, sea-green hair, a teal robe,
# white trim) and the spring. Shared tones: the robe's blue is her irises and the water's depth; the
# hair's dark is the skin's line; the water's light is the skin's cool shade; white is the hair's sheen,
# the eye whites, the lily's petals and the ripples; the lily's heart is the only gold.
PAL = {
    "#": 0x002424,  # ink, a deep teal-black
    "W": 0xFCFCFC,  # hair sheen, eye whites, the lily, ripples
    "S": 0xD8FCFC,  # skin light
    "s": 0xB4D8D8,  # skin, pale aqua
    "e": 0x90B4B4,  # skin shade
    "H": 0x90D8B4,  # hair, light sea-green
    "h": 0x48B490,  # hair
    "j": 0x246C48,  # hair's darkest: strand lines, brows; the skin's line
    "B": 0x2490B4,  # the robe, irises, the water
    "b": 0x24486C,  # robe shade, deep water
    "C": 0x90D8FC,  # the water's light
    "r": 0xD89090,  # lips
    "Y": 0xFCD848,  # the lily's heart
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "c": ("B", "b"), "v": ("H", "W")}


def water():
    """The spring behind her: blue water with ripple arcs of light, deeper below."""
    out = []
    for y in range(64):
        row = ""
        for x in range(48):
            r = math.hypot(x - 8, (y - 6) * 1.6)
            ring = int(r) % 7 == 0 and r < 40
            row += "W" if ring and (x + y) % 3 == 0 else "C" if ring else "B" if y < 30 else "c" if y < 34 else "b"
        out.append(row)
    return out


BACKDROP = water()

SPANS = {16: (17, 33), 17: (15, 35), 18: (14, 36)}
SPANS.update({y: (13, 37) for y in range(19, 41)})
SPANS.update({41: (13, 36), 42: (14, 36), 43: (14, 35), 44: (15, 35), 45: (15, 34), 46: (16, 34),
              47: (17, 33), 48: (18, 32), 49: (19, 31), 50: (20, 30), 51: (21, 29), 52: (23, 27)})
TERM = 28
WAVE = [0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0, -1, -1, -2, -2, -2, -1, -1]
PROFILE = "HhjHHWHhjhHHhjHvHhhjHHhjjHWHHhjhHhjHHvhjHhHhjHWHhjhHH"
DARKER = {"W": "H", "v": "H", "H": "h", "h": "j", "j": "j"}


def masses():
    g = [["."] * 48 for _ in range(64)]
    for y in range(64):
        r_ = math.sqrt(max(0.0, 27.0 ** 2 - max(0, 24 - y) ** 2))
        a, b = max(0, int(25 - r_)), min(47, int(25 + r_))
        if y > 50:
            a, b = 0 + (y - 50) // 2, 47 - (y - 50) // 2
        for x in range(a, b + 1):
            g[y][x] = "A"
    for y, (xl, xr) in SPANS.items():
        for x in range(xl, xr + 1):
            if x < xl + 2 and 20 <= y <= 40:
                continue  # the near locks fall in front of the cheek's edge
            if x == xl:
                k = "j"
            elif x == xr:
                k = "#" if y > 38 else "j"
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
    for y in range(51, 58):
        for x in range(20, 30):
            if g[y][x] == "A" and 14 < x < 36:
                g[y][x] = "#" if x in (20, 29) else "e" if y < 53 or x > 26 else "s"
    for y in range(56, 64):
        for x in range(48):
            d = abs(x - 24.5)
            if d < 3.5 and y < 59:
                continue
            if d < 7 + (y - 56) * 2.5:
                g[y][x] = "O"
    return ["".join(r) for r in g]


def hair(rows):
    """Locks that ripple as they fall; over the crown they part a little left of centre; the fringe dips
    onto the brow in wavy points; darker toward the face, on the far side and toward the ends."""
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch != "A":
                continue
            if y < 14:
                u = (x - 22) * 16.0 / (y + 6) + 22
            else:
                u = x + WAVE[(y + (x < 24) * 9) % len(WAVE)]
            t = PROFILE[int(round(u)) % len(PROFILE)]
            lvl = 0
            if y in SPANS:
                xl, xr = SPANS[y]
                dface = xl - x if x < xl else x - xr
                lvl += 2 if 0 <= dface <= 1 else 1 if 0 <= dface <= 3 else 0
            if x > 38:
                lvl += 1
            if y > 52:
                lvl += 1
            for _ in range(lvl):
                t = DARKER[t]
            if x == 22 and y < 12:
                t = "e"
            r[x] = t
    return ["".join(r) for r in g]


def robe(rows):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == "O":
                trim = y < 63 and abs(abs(x - 24.5) - (3.5 + max(0, y - 58) * 1.0)) < 1 and y < 61
                f = (x * 3 + y * 5) % 7
                r[x] = "W" if trim else "b" if x > 34 or f == 0 else "c" if x > 30 or f == 4 else "B"
    return ["".join(r) for r in g]


# ---------------------------------------------------------------- stamps ('.' keeps the base)
# the water lily in her hair at the near side: white petals, a gold heart, a leaf
LILY = P.stamp("""
...#W#....
.#.#WW#.#.
#W#WYW#W#.
#WWYYYWW#.
.#WWYWW#jj
..#WWW#jhj
...###jhj.
""")
# brows drawn up at the inner ends: she is worried for you
BROW_L = P.stamp("""
.....jjj
...jj...
jjj.....
""")
BROW_R = P.stamp("""
jjj....
...jj..
.....jj
""")
# big earnest eyes, deep blue irises lit from below, the catchlight upper left, a long lash
EYE_L = P.stamp("""
#.........
.########.
#WWbbbbWW#
#WbWbBBbW#
#WbBBBBbW.
.eWBCCBWe.
..eejjee..
""")
EYE_R = P.stamp("""
.......
#######
#WbbbW#
#bWbBb#
#bBBBbW
.WBCBWe
.eejee.
""")
EYE_L_CLOSED = P.stamp("""
#.........
.esssssse.
esSSSSSSSe
sSSSSSSSSs
j#sSSSSs#j
.e##ss##e.
..eeeeee..
""")
EYE_R_CLOSED = P.stamp("""
.......
essssse
sSSSSSs
sSSSSSs
#sSSSs#
.##s##.
.eeeee.
""")
NOSE = P.stamp("""
.Se..
.Se..
.Sse.
SSse.
SWSse
eSSej
.jjj.
""")
# a small firm mouth: she means it
MOUTH = P.stamp("""
.jjjjj.
..rrr..
""")
MOUTH_TALK = P.stamp("""
.j####j.
#WWWWWW#
#bbbbbb#
.#rrrr#.
..eeee..
""")
SHADE = {19: [(14, "zzzzzzzzzzzzzzzzzzzzzzz")], 20: [(15, "z"), (35, "z")],
         36: [(15, "x"), (33, "zz")], 37: [(15, "xx"), (33, "zz")], 38: [(16, "x"), (32, "zzz")],
         43: [(31, "zz")], 44: [(30, "zzz")], 45: [(17, "z"), (29, "zzzz")], 46: [(18, "z"), (28, "zzzz")],
         47: [(19, "zzzzzzzzzzzzz")], 48: [(20, "zzzzzzzzzz")], 49: [(21, "zzzzzzzz")]}
# wavy fringe points dipping onto the brow
FRINGE = {16: [(17, "Hhj"), (25, "hHj"), (31, "jh")], 17: [(16, "hj"), (21, "Hj"), (26, "hj"), (32, "j")],
          18: [(16, "j"), (21, "h"), (27, "j")], 19: [(22, "j")]}

POS = {"lily": (4, 13), "brow_l": (15, 25), "brow_r": (30, 25), "eye_l": (14, 27), "eye_r": (30, 27),
       "nose": (24, 33), "mouth": (21, 42), "mouth_talk": (20, 41)}

BASE = robe(hair(masses()))


def compose(expr="neutral"):
    g = P.patch(P.patch(BASE, SHADE), FRINGE)
    g = P.paste(g, LILY, *POS["lily"])
    if expr == "closed":
        g = P.paste(g, EYE_L_CLOSED, *POS["eye_l"])
        g = P.paste(g, EYE_R_CLOSED, *POS["eye_r"])
    else:
        g = P.paste(g, EYE_L, *POS["eye_l"])
        g = P.paste(g, EYE_R, *POS["eye_r"])
    g = P.paste(g, BROW_L, *POS["brow_l"])
    g = P.paste(g, BROW_R, *POS["brow_r"])
    g = P.paste(g, NOSE, *POS["nose"])
    if expr == "talking":
        g = P.paste(g, MOUTH_TALK, *POS["mouth_talk"])
    else:
        g = P.paste(g, MOUTH, *POS["mouth"])
    return g


EXPRS = K.EXPRS
frames, images, main = K.bind(globals())

if __name__ == "__main__":
    K.cli(globals())
