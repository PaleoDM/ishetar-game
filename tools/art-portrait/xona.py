"""Vicar Xona's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I xona.py                 # writes out/xona-portrait.png (neutral, talking, eyes closed)
    python3 -I xona.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Eric (Lady Rowena stands on the same base; the two share
only the construction): a near-frontal head filling the frame, pointed ears out at both sides, a strong jaw and a
collar under a chin near row 55. Everything that makes the character is repainted; see README.md for the record.
Rules: planning/design/portrait-grammar.md.

Xona is the half-orc Moonweaver, the Duchess's healer of the Moon, "watchful and quiet", after her map sprite:
near-black hair drawn back into a plait, a moon-grey circlet with a white crescent, grey-green skin, small tusks,
pointed ears, a midnight-blue robe with a moon-grey collar. The ears and the plait are hand-placed leaves
(pgrid.leaf); the hair is combed back in strands from the parting. Keys x, z and n are hand-placed dither.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Vicar Xona"
KEY = "xona"
SHEET_KEY = "npc-xona"
BASE_SHEET, BASE_MIRROR = "eric", False
REFS = [("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-xona-map.png"), ("k", 4))]
LINES = ["I weave the moon into her", "sleep, not into her wine.", "Ask who carries the cup."]

# 14 colours on the Genesis grid, after the map sprite (grey-green skin, near-black hair, midnight blue, moon-grey,
# white). Shared tones: the hair's mid is the skin's line; the hair's sheen is the moon-grey's shade; the robe's
# shade is the night behind her; white is the crescent, the tusks, the moon, the stars and the catchlights; the
# amber of her eyes is the only warm colour on her.
PAL = {
    "#": 0x000024,  # ink, a blue-black
    "W": 0xFCFCFC,  # the crescent, tusks, the moon, stars, catchlights
    "w": 0xB4B4D8,  # moon-grey: the circlet, the collar; the eye whites
    "S": 0xB4D890,  # skin light, grey-green
    "s": 0x90B46C,  # skin
    "e": 0x6C9048,  # skin shadow
    "h": 0x242448,  # hair, near-black
    "H": 0x48486C,  # hair; the skin's line
    "J": 0x6C6C90,  # hair's sheen; the moon-grey's shade
    "R": 0x2448B4,  # the robe, midnight blue
    "r": 0x24246C,  # the robe's shade; the night
    "Q": 0x486CD8,  # the robe's light
    "Y": 0xD8B448,  # amber irises
    "N": 0x4848B4,  # the night's glow toward the moon
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "n": ("N", "r")}


def night():
    """The night behind her: deep blue grained with a lighter blue, a glow toward the crescent moon in the top-right
    corner, a few stars."""
    out = []
    stars = {(3, 4), (8, 1), (42, 30), (45, 18), (2, 40), (5, 27)}
    for y in range(64):
        row = []
        for x in range(48):
            d = (x - 44) ** 2 + (y - 5) ** 2
            if d <= 9 and (x - 45.5) ** 2 + (y - 4) ** 2 > 7:
                row.append("W")
            elif d < 64:
                row.append("N")
            elif d < 120:
                row.append("n")
            elif (x, y) in stars:
                row.append("W")
            elif (x * 7 + y * 3) % 23 == 0 or (x * 5 + y * 11) % 29 == 0:
                row.append("N")  # the night's grain
            else:
                row.append("r")
        out.append("".join(row))
    return out


BACKDROP = night()


def _xl(y):
    return 10 if y < 46 else [10, 11, 11, 12, 13, 14, 15, 16, 17, 18, 19][min(10, y - 46)]


def _xr(y):
    return 37 if y < 46 else [37, 36, 36, 35, 34, 33, 32, 31, 30, 29, 28][min(10, y - 46)]


SPANS = {y: (_xl(y), _xr(y)) for y in range(14, 57)}
TERM = 24
HAIRLINE = {x: 17 + abs(x - 23) // 5 for x in range(48)}
HAIR = {y: (7 + max(0, 5 - y) , 40 - max(0, 5 - y)) for y in range(0, 31)}


def masses():
    g = [["."] * 48 for _ in range(64)]
    for y, (a, b) in HAIR.items():
        for x in range(a, b + 1):
            g[y][x] = "U"
    for y, (xl, xr) in SPANS.items():
        for x in range(xl, xr + 1):
            if y < HAIRLINE.get(x, 99):
                continue
            if x == xr or (x == xl and y > 45):
                k = "#"
            elif x == xl:
                k = "H"
            elif x == xl + 1:
                k = "s"
            elif y > 52:
                k = "z" if x < xr - 2 else "e"
            elif x < TERM:
                k = "S"
            elif x < TERM + 2:
                k = "x"
            elif x < xr - 5:
                k = "s"
            elif x < xr - 2:
                k = "z"
            else:
                k = "e"
            g[y][x] = k
    # the neck, in shade under the jaw
    for y in range(50, 64):
        for x in range(17, 31):
            if g[y][x] in ".U":
                g[y][x] = "#" if x in (17, 30) else ("e" if y < 55 or x > 26 else "z")
    # the robe at the shoulders, a moon-grey collar standing round the neck, a crescent clasp
    for y in range(55, 64):
        for x in range(48):
            if abs(x - 23.5) < 7 - (y - 55) and y < 59:
                continue
            if g[y][x] in ".U" or y > 58 and g[y][x] in "ez#":
                g[y][x] = "G"
    return ["".join(r) for r in g]


def hair(rows):
    """Combed straight back from a centre parting: strand lines run up and out from the parting, a sheen band of
    short strands across the crown on the near side; the far side darker."""
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch != "U":
                continue
            dx = x - 23.5
            if abs(dx) < 0.6:
                r[x] = "h"  # the parting
                continue
            strand = int(abs(dx) * 1.4 + y * 0.18) % 4
            far = dx > 4
            if strand == 0 or (far and strand == 3):
                r[x] = "h"
            elif 5 <= y <= 11 and not far and strand == 2:
                r[x] = "J"
            else:
                r[x] = "H" if not far or strand == 1 else "h"
    src = [r[:] for r in g]
    for y in range(64):
        for x in range(48):
            if src[y][x] in "hHJ" and any(0 <= x + dx < 48 and 0 <= y + dy < 64 and src[y + dy][x + dx] in "rnNW"
                                          for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                g[y][x] = "h" if x < 20 else "#"
    return ["".join(r) for r in g]


def robe(rows):
    g = [list(r) for r in rows]
    src = [r[:] for r in g]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch != "G":
                continue
            up = src[y - 1][x]
            if up not in "G" or (y < 61 and abs(x - 23.5) < 9 - (y - 55)):
                r[x] = "w" if (x + y) % 4 else "J"  # the moon-grey collar
            elif x > 34 or (x + y // 2) % 6 == 0:
                r[x] = "r"
            elif x < 10 and y < 60:
                r[x] = "Q"
            else:
                r[x] = "R"
    return ["".join(r) for r in g]


EAR_TONES = {"lit": "S", "shade": "s", "rib": "e", "edge": "s", "ink": "#"}
EAR_FAR = {"lit": "s", "shade": "e", "rib": "H", "edge": "s", "ink": "#"}
PLAIT_TONES = {"lit": "H", "shade": "h", "rib": "#", "edge": "J", "ink": "#"}
# the plait over the near shoulder: links placed down from behind the ear, each a short leaf leaning alternately
PLAIT = [((9, 34 + i * 4), (7 + (i % 2) * 3, 38 + i * 4), 2.4) for i in range(8)]

# ---------------------------------------------------------------- stamps ('.' keeps the base)
# the circlet: a moon-grey band across the brow, a white crescent standing on it
CIRCLET = P.stamp("""
.............#WW#............
............#WW#.............
...........#WW#..............
...........#WW#..............
............#WW#.............
#############JWW###########..
#wwwwwwwwwwwwwwwwwwwwwwwwwwJ#
#JJJJJJJJJJJJJJJJJJJJJJJJJJJ#
.###########################.
""")
# level dark brows, a slight lift at the outer ends: watchful
BROW_L = P.stamp("""
.hhhhhhhh.
hhHHHHHHhh
H.........
""")
BROW_R = P.stamp("""
.hhhhhhh.
hhHHHHHhh
........H
""")
# amber eyes under a heavy upper lid, a little narrowed: she is watching you
EYE_L = P.stamp("""
.#########.
#H#######H#
#wY##WYYYw#
.wYYYYYYYw.
..eYYYYYe..
...eeeee...
""")
EYE_R = P.stamp("""
.########.
#H######H#
#wY#WYYYw#
.wYYYYYYw.
..eYYYYe..
...eeee...
""")
EYE_L_CLOSED = P.stamp("""
.HHHHHHHHH.
.sSSSSSSSs.
.sSSSSSSSs.
.#sSSSSSs#.
..#######..
...eeeee...
""")
EYE_R_CLOSED = P.stamp("""
.HHHHHHHH.
.sSSSSSSs.
.sSSSSSSs.
.#sSSSSs#.
..######..
...eeee...
""")
# a broad, flat nose, lit on the near side
NOSE = P.stamp("""
..Sz...
..Sz...
..Ssz..
.SSsz..
.SSssz.
HSWSsze
HSSssee
.HeHHeH
""")
# a firm closed mouth with two small tusks rising from the lower lip
MOUTH = P.stamp("""
.W.......W.
#W#.....#W#
#WH#####HW#
.#eeeeeee#.
...HHHHH...
""")
MOUTH_TALK = P.stamp("""
.W.......W.
#W#.....#W#
#WH#####HW#
.#WWWWWWW#.
.#hrrrrrh#.
..#HeeeH#..
...HHHHH...
""")
SHADE = {21: [(11, "z"), (35, "z")], 22: [(11, "z")], 51: [(17, "zzzzzzzzzzzz")], 52: [(18, "eeeeeeeeee")], 33: [(12, "x.x"), (32, "zz")], 34: [(13, "x.x"), (31, "zzz")],
         35: [(12, "x.x"), (32, "zz")], 42: [(13, "z"), (31, "zz")], 43: [(14, "z"), (30, "zzz")],
         48: [(14, "zz"), (29, "zzz")], 49: [(15, "zzz"), (27, "zzzz")], 50: [(16, "zzzzzzzzzzzzzz")]}

POS = {"circlet": (9, 8), "brow_l": (12, 24), "brow_r": (26, 24), "eye_l": (12, 27), "eye_r": (26, 27),
       "nose": (21, 32), "mouth": (18, 40)}

def pores(rows):
    """Single dabs of the next tone across the skin's planes, so the face isn't one flat field."""
    g = [list(r) for r in rows]
    for y in range(18, 56):
        for x in range(10, 38):
            h = (x * 3 + y * 7) % 17
            if g[y][x] == "S" and h == 0:
                g[y][x] = "s"
            elif g[y][x] == "s" and h == 5:
                g[y][x] = "S" if x < 26 else "e"
            elif g[y][x] == "e" and h == 9:
                g[y][x] = "s"
    return ["".join(r) for r in g]


BASE = pores(robe(hair(masses())))


def compose(expr="neutral"):
    g = P.leaf(BASE, (11, 29), (1, 16), 3.2, EAR_TONES, where=lambda k: k in "rnNW.hHJ#", bulge=0.3)
    g = P.leaf(g, (36, 29), (46, 16), 3.0, EAR_FAR, where=lambda k: k in "rnNW.hHJ#", bulge=0.3)
    for r_, t_, w_ in PLAIT:
        g = P.leaf(g, r_, t_, w_, PLAIT_TONES, where=lambda k: k not in "SsxzeHW", bulge=0.5)
    g = P.paste(g, CIRCLET, *POS["circlet"])
    g = P.patch(g, SHADE)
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
