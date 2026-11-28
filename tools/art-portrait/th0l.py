"""Th0l's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I th0l.py                 # writes out/th0l-portrait.png (neutral, talking, eyes closed)
    python3 -I th0l.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Jaro, mirrored so he turns toward the text box:
a three-quarter head turned well to one side with the far contour near profile, a long pointed ear
sweeping out, long hair falling behind to the frame's foot, side light. Everything that makes the
character is repainted; see README.md for the record. Rules: planning/design/portrait-grammar.md.

Th0l is a drow agent of the Peregrine Society, met soaking in the Lily's baths with the steam eating his
memory. The wet hair is strands combed back from the brow toward the back of the head and falling there
(a hand-typed profile read by angle); the ears and the steam are hand-placed leaves (pgrid.leaf); the face
is laid from a contour table and modelled by hand. Keys x, z, q and c are hand-placed dither.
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
NAME = "Th0l"
KEY = "th0l"
SHEET_KEY = "npc-th0l"
BASE_SHEET, BASE_MIRROR = "jaro", True
REFS = []
LINES = ["Ah, the tired travelers.", "Do I know you?"]

# 14 colours on the Genesis grid, after the stand-in palette (slate-violet skin, white hair, red eyes,
# violet and red trim) and the baths. Shared tones: the hair's shade is the skin's light and the hair's
# darkest the skin's mid, as SF2 shares hair and skin; white is the hair's sheen, the eye whites, the
# towel and the steam; the red is his irises and the towel's stripe (the Peregrine Society's colour).
PAL = {
    "#": 0x000024,  # ink, a navy black
    "W": 0xFCFCFC,  # hair sheen, eye whites, the towel, steam
    "H": 0xD8D8FC,  # white hair
    "h": 0x9090B4,  # hair shade; the skin's light
    "j": 0x6C6C90,  # hair's darkest; the skin, slate
    "e": 0x48486C,  # skin shadow
    "k": 0x242448,  # the skin's line, the deep hollows
    "R": 0xD84848,  # red: irises, the towel's stripe
    "r": 0x902424,  # iris shade, lips' depth
    "w": 0xD8D8B4,  # towel shade
    "V": 0x6C4890,  # violet: the lips, the hair's wet shadow
    "T": 0x489090,  # the bath's tiles
    "t": 0x246C6C,  # grout, tile shade
    "C": 0x90D8D8,  # steam over the tiles, tile glaze
}
DITHER = {"x": ("h", "j"), "z": ("j", "e"), "q": ("e", "k"), "c": ("C", "T")}


def tiles():
    """The bath's wall: glazed teal tiles in a running bond, four rows high and six wide, with grout and a
    glint at each tile's upper left."""
    out = []
    for y in range(64):
        c, r = divmod(y, 4)
        row = ""
        for x in range(48):
            u = (x + 3 * (c % 2)) % 6
            row += "t" if r == 3 or u == 5 else "C" if r == 0 and u == 0 else "T"
        out.append(row)
    return out


BACKDROP = tiles()

SPANS = {12: (20, 33), 13: (18, 35), 14: (17, 36)}
SPANS.update({y: (16, 37) for y in range(15, 21)})
SPANS.update({y: (15, 37) for y in range(21, 36)})
SPANS.update({36: (16, 37), 37: (16, 36), 38: (17, 36), 39: (17, 35), 40: (18, 35), 41: (18, 34), 42: (19, 34),
              43: (19, 33), 44: (20, 33), 45: (20, 32), 46: (21, 32), 47: (22, 31), 48: (23, 31), 49: (24, 30),
              50: (25, 29)})
TERM = 30


def masses():
    g = [["."] * 48 for _ in range(64)]
    # the hair: a crown combed back over the skull, falling at the back of the head to the shoulders
    for y in range(0, 64):
        r_ = math.sqrt(max(0.0, 24.0 ** 2 - max(0, 20 - y) ** 2))
        a, b = max(0, int(24 - r_)), min(47, int(24 + r_ * 0.75))
        if y > 20:
            a, b = 0, 15 - max(0, (y - 48) // 2)
        for x in range(a, b + 1):
            g[y][x] = "A"
    for y, (xl, xr) in SPANS.items():
        for x in range(xl, xr + 1):
            if x == xl:
                k = "k"
            elif x == xr:
                k = "#"
            elif x == xl + 1:
                k = "j"
            elif x < TERM:
                k = "h"
            elif x < TERM + 2:
                k = "x"
            elif x < xr - 3:
                k = "j"
            elif x < xr - 1:
                k = "z"
            else:
                k = "e"
            g[y][x] = k
    for y in range(48, 58):
        for x in range(22, 31):
            if g[y][x] in ".A" and x > 15:
                g[y][x] = "#" if x in (22, 30) else "q" if y < 51 else "e" if x > 27 else "j"
    # bare shoulders, and the towel round his neck and over the near shoulder
    for y in range(55, 64):
        for x in range(48):
            d = abs(x - 26)
            if d <= 11 + (y - 55) * 3 and g[y][x] in ".A" or (y > 57 and d < 26):
                g[y][x] = "B"
    for y in range(54, 64):
        for x in range(48):
            if g[y][x] in "B.Aqej#" and (abs(x - (14 + (y - 54))) <= 4 + (y - 54) // 3 or
                                          (y <= 57 and 16 <= x <= 36 and y >= 54 + abs(x - 26) // 5)):
                g[y][x] = "U"
    return ["".join(r) for r in g]


PROFILE = "HhWHHhjHWHhhHWjHhHWHhjhHWHHhjHWh"
DARKER = {"W": "H", "H": "h", "h": "j", "j": "V", "V": "V"}


def hair(rows):
    """Wet strands: over the skull they run from the brow back toward the back of the head (an index read
    by the angle round a point behind it), then fall straight at the back with a slow sway."""
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch != "A":
                continue
            if y <= 20:
                u = math.atan2(y - 26, x + 14) * 40
            else:
                u = x * 1.4 + [0, 0, 1, 1, 0, 0, -1, -1][(y // 2) % 8]
            t = PROFILE[int(round(u)) % len(PROFILE)]
            lvl = 0
            if y in SPANS and 0 <= SPANS[y][0] - x <= 2:
                lvl += 1
            if x > 32:
                lvl += 1
            if y > 44:
                lvl += 1
            for _ in range(lvl):
                t = DARKER[t]
            if 0 < x and r[x - 1] in ".TtC" and y > 2 or (x < 47 and r[x + 1] in ".TtC" and y < 22):
                t = "#" if t in "jhV" else "j"
            r[x] = t
    return ["".join(r) for r in g]


def cloth(rows):
    """Bare shoulders (B) in slate, lit on the near side; the towel (U) cream with a red stripe and folds."""
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == "B":
                r[x] = "#" if x > 0 and r[x - 1] == "." else "j" if x < 22 else "z" if x < 38 else "e"
            elif ch == "U":
                stripe = (x - y) % 9 in (0, 1)
                fold = (x + y) % 5 == 0
                r[x] = "R" if stripe else "w" if fold or x > 34 else "W"
    src = [r[:] for r in g]
    for y in range(54, 64):
        for x in range(1, 47):
            a, b = src[y][x], src[y][x - 1]
            if (a in "WwR") != (b in "WwR") and a != "." and b != ".":
                g[y][x if a in "WwR" else x - 1] = "#"
    return ["".join(r) for r in g]


EAR_TONES = {"lit": "h", "shade": "e", "rib": "k", "edge": "H", "ink": "#"}

# ---------------------------------------------------------------- stamps ('.' keeps the base)
# white drow brows: the near one level, the far one raised (he is trying to place you)
BROW_L = P.stamp("""
...HHHHH.
HHHH.....
""")
BROW_R = P.stamp("""
.HHH..
H...HH
......
""")
# red eyes, white round the iris, a little unfocused (the steam), the catchlight upper left
EYE_L = P.stamp("""
.k######.
k########
#WRW#rRW#
.WRRRRWk.
..kkkkk..
""")
EYE_R = P.stamp("""
######.
######k
#R#rRW#
WRRRW#.
.kkkk..
""")
EYE_L_CLOSED = P.stamp("""
.kkkkkkk.
ejjhhhjje
jhhhhhhhj
k##hhh##k
...###...
""")
EYE_R_CLOSED = P.stamp("""
kkkkkk.
jhhhhje
jhhhhhj
##hh##.
..##...
""")
# a long straight nose, lit on the near side
NOSE = P.stamp("""
.he..
.he..
.hje.
.hje.
.hhje
.hhje
hHhje
ehhek
.kkk.
""")
# a puzzled half smile
MOUTH = P.stamp("""
.......k
k#####k.
.eVVVe..
""")
MOUTH_TALK = P.stamp("""
.......k
k######k
#WWWWWW#
#rrrrrr#
.#VVVV#.
..eee...
""")
SHADE = {14: [(16, "zzzzzzzzzzzzzzzzzzzzz")], 15: [(16, "z"), (36, "z")],
         35: [(16, "x"), (33, "zz")], 36: [(16, "xx"), (33, "zz")], 37: [(17, "x"), (32, "zzz")],
         38: [(17, "z"), (24, "k")], 39: [(23, "k")], 40: [(23, "k")],
         30: [(17, "hHh"), (33, "z")], 31: [(17, "hHHh"), (33, "zz")], 32: [(17, "xhhx"), (32, "zzz")],
         33: [(17, "zxxz"), (32, "zzz")], 34: [(17, "zz"), (32, "zz")],
         41: [(31, "zz")], 42: [(30, "zzz")], 43: [(20, "z"), (29, "zzzz")], 44: [(21, "z"), (28, "zzzz")],
         45: [(21, "zzzzzzzzzz")], 46: [(22, "zzzzzzzzz")], 47: [(23, "qqqqqqqq")], 48: [(24, "qqqqqqq")],
         49: [(25, "qqqqq")]}
# wet strands stuck to the brow
WISPS = {12: [(22, "H")], 13: [(21, "h"), (27, "H")], 14: [(20, "H"), (28, "h")], 15: [(20, "h")],
         16: [(19, "H")]}

POS = {"brow_l": (17, 25), "brow_r": (31, 25), "eye_l": (16, 27), "eye_r": (31, 27), "nose": (25, 30),
       "mouth": (22, 41)}

BASE = cloth(hair(masses()))
# steam rising over the tiles in soft puffs placed by hand: (x, y, radius), a dithered veil with a white
# core
STEAM = [(43, 44, 3.2), (41, 38, 2.6), (44, 32, 2.8), (42, 25, 2.2), (45, 19, 2.0), (3, 2, 2.5),
         (46, 53, 2.4)]


def compose(expr="neutral"):
    g = BASE
    for cx, cy, rad in STEAM:
        for y in range(max(0, int(cy - rad)), min(64, int(cy + rad) + 1)):
            for x in range(max(0, int(cx - rad)), min(48, int(cx + rad) + 1)):
                d = math.hypot(x - cx, y - cy)
                if d <= rad and g[y][x] == ".":
                    g = P.patch(g, {y: [(x, "W" if d < rad * 0.35 else "c")]})
    g = P.leaf(g, (16, 31), (0, 17), 3.2, EAR_TONES, bulge=0.3)
    g = P.leaf(g, (36, 27), (44, 18), 2.2, EAR_TONES, where=lambda k: k in ".AHhjWV#", bulge=0.3)
    g = P.patch(P.patch(g, SHADE), WISPS)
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
