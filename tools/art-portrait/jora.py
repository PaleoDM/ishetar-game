"""Jora's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I jora.py                 # writes out/jora-portrait.png (neutral, talking, eyes closed)
    python3 -I jora.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Rick: a young, lean face turned toward the text
box, the crown filling the top of the frame, the near ear at the side and hair falling on the far side
past the jaw. Everything that makes the character is repainted; see README.md for the record. Rules:
planning/design/portrait-grammar.md.

The headscarf is folds radiating from its knot at the nape (a hand-typed fold profile read by angle), the
far lock is strands, and the face is laid from a contour table and modelled by hand. Keys x, z, w, v and
u are hand-placed dither (pgrid.dither).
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
NAME = "Jora"
KEY = "jora"
SHEET_KEY = "npc-jora"
BASE_SHEET, BASE_MIRROR = "rick", False
REFS = [("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-jora-map.png"), ("k", 4))]
LINES = ["Quartermaster's counter. Azrael", "said you would forget supplies.", "He was right."]

# 15 colours on the Genesis grid, after the map sprite (warm brown skin, near-black hair, the teal
# headscarf, a leather jerkin over a cream shirt, the machete's steel). Shared tones: the leather is the
# skin's line; the leather's shade is her irises and the backdrop's lower band; cream is the shirt, the
# eye whites, the machete's edge and the earring; the steel is the hair's sheen.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "W": 0xFCFCD8,  # cream: shirt, eye whites, the blade's edge, catchlights
    "S": 0xD8B490,  # skin light
    "s": 0xB4906C,  # skin, warm brown
    "e": 0x906C48,  # skin shade
    "L": 0x6C4824,  # leather, lit; the skin's line
    "l": 0x482400,  # leather shade, irises, the backdrop low
    "h": 0x242424,  # hair, near black; brows, lashes
    "H": 0x484848,  # hair dark
    "g": 0x6C6C90,  # hair sheen, the machete's steel
    "T": 0x48B4B4,  # the headscarf, teal
    "t": 0x246C6C,  # scarf shade
    "V": 0x90D8D8,  # scarf light
    "O": 0xD8906C,  # the forge's glow behind her
    "w": 0xD8D8B4,  # shirt shade
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "q": ("e", "L"), "v": ("T", "V"), "u": ("T", "t")}
BACKDROP = P.backdrop([(0, "O"), (30, "l")])

SPANS = {y: (12, 37) for y in range(16, 40)}
SPANS.update({40: (13, 37), 41: (13, 36), 42: (14, 36), 43: (14, 35), 44: (15, 35), 45: (16, 34),
              46: (17, 34), 47: (18, 33), 48: (19, 32), 49: (20, 31), 50: (21, 30), 51: (23, 29)})
TERM = 29
KNOT = (3, 21)


def hem(x):
    """The scarf's front edge across the brow: low at the near temple (it wraps behind the ear to the
    knot), high over the far brow, curving down behind the far temple."""
    if x <= 14:
        return 24
    if x <= 24:
        return 24 - (x - 14) * 6 // 10
    if x <= 36:
        return 18 - (x - 24) // 6
    return 16 + (x - 36) // 2


def masses():
    g = [["."] * 48 for _ in range(64)]
    # the far lock of hair, falling from under the scarf past the jaw
    for y in range(16, 50):
        for x in range(34, min(47, 42 + (y - 16) // 4) + 1 - max(0, y - 44)):
            g[y][x] = "A"
    # the near temple's hair, in front of the ear's top
    for y in range(20, 30):
        for x in range(9, 15):
            g[y][x] = "A"
    for y, (xl, xr) in SPANS.items():
        for x in range(xl, xr + 1):
            if x == xl:
                k = "l"
            elif x == xr:
                k = "#"
            elif x == xl + 1:
                k = "s"
            elif x < TERM:
                k = "S"
            elif x < TERM + 2:
                k = "x"
            elif x < xr - 3:
                k = "s"
            elif x < xr - 1:
                k = "z"
            else:
                k = "e"
            g[y][x] = k
    # the neck, slender, in the jaw's shadow
    for y in range(50, 58):
        for x in range(19, 30):
            if g[y][x] == ".":
                g[y][x] = "#" if x in (19, 29) else "L" if y < 52 else "e" if x > 25 else "s"
    # the scarf over the crown, its knot at the nape and two tails hanging behind the ear
    for y in range(0, 26):
        r_ = math.sqrt(max(0.0, 23.0 ** 2 - max(0, 19 - y) ** 2))
        a, b = max(0, int(22 - r_)), min(46, int(22 + r_))
        for x in range(a, b + 1):
            if y <= hem(x) and (g[y][x] in ".A" or y < hem(x)):
                g[y][x] = "C"
    for y in range(16, 54):
        for x in range(0, 9 - max(0, (y - 30) // 6)):
            if y < 27 or (x + (y - 27) // 4) % 5 != 4:
                g[y][x] = "C" if y < 27 else "D"
    # the shirt and jerkin
    for y in range(52, 64):
        for x in range(48):
            if g[y][x] not in ".D":
                continue
            v = abs(x - 24.5) < (y - 51) * 0.9
            g[y][x] = "M" if y >= 55 and v and abs(x - 24.5) < 4 else "N" if v or abs(x - 24.5) < 9 else "J"
    return ["".join(r) for r in g]


FOLDS = "TTVTtTTTVVTtTTVTTtTVTTTtTTVTtTVTTtTTVT"


def scarf(rows):
    """Folds radiating from the knot: the fold's tone comes from the angle round the knot; the far side
    and the hem are a step darker; the knot is bunched; the tails hang in two flat bands."""
    g = [list(r) for r in rows]
    step = {"V": "T", "T": "t", "t": "t"}
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == "C":
                kx, ky = KNOT
                d = math.hypot(x - kx, y - ky)
                if d < 5.5:
                    k = "#" if d > 4.6 else "t" if (x + y) % 3 == 0 else "V" if x + y < kx + ky - 1 else "T"
                else:
                    ang = math.atan2(y - ky, x - kx)
                    k = FOLDS[int((ang + math.pi) * 9) % len(FOLDS)]
                    h_ = (x * 7 + y * 5) % 13
                    if h_ == 0:
                        k = "V" if k == "T" else "T"
                    elif h_ == 6 and k == "T":
                        k = "t"
                    if x > 30:
                        k = step[k]
                    if y >= hem(x) - 1 and x > 12:
                        k = "t"
                    if y == hem(x) and x > 12:
                        k = "#" if x > 20 else "l"
                    if 0 <= x - 1 < 48 and g[y][x - 1] == "." and y > 1:
                        k = "#"
                r[x] = k
            elif ch == "D":
                band = (x + (y - 27) // 4) % 5
                r[x] = "#" if band == 3 or x == 0 and y % 2 else "V" if band == 0 else "u" if band == 2 else "T"
    return ["".join(r) for r in g]


SWAY = [0, 0, 1, 1, 0, 0, -1, -1]
LOCK = "HhHgHhhHHgHhhHgHhHHgh"


def hair(rows):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == "A":
                k = LOCK[(x + SWAY[y % len(SWAY)]) % len(LOCK)]
                if x > 43 or (x < 15 and x < 10):
                    k = "h"
                if 0 < x < 47 and r[x + 1] not in "Ah#gH" and x > 34:
                    k = "#"
                r[x] = k
    return ["".join(r) for r in g]


def cloth(rows):
    """The cream shirt (N, M the V of skin at the neck) and the leather jerkin (J) laced up the front."""
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == "N":
                r[x] = "w" if x > 27 or (x + y) % 4 == 0 or (x - y) % 5 == 0 else "W"
            elif ch == "M":
                r[x] = "e" if x > 25 else "s"
            elif ch == "J":
                far = x > 24
                f = (x * 5 + y * 3) % 7
                r[x] = ("L" if f == 2 else "l") if far else "l" if f == 0 else "e" if f == 4 and y % 2 else "L"
    for y in range(52, 64):
        for x in range(1, 47):
            if g[y][x] in "Ll" and g[y][x - 1] in "Ww" or g[y][x] in "Ww" and g[y][x - 1] in "Ll":
                g[y][x] = "#"
    return ["".join(r) for r in g]


BLADE = {"lit": "W", "shade": "g", "rib": "g", "edge": "W", "ink": "#"}

# ---------------------------------------------------------------- stamps ('.' keeps the base)
# level dark brows, the far one cocked a pixel higher (she always knows)
BROW_L = P.stamp("""
...hhhhh.
.hhhhH...
hh.......
""")
BROW_R = P.stamp("""
..hhh..
hhH.hhh
.......
""")
# sharp brown eyes under a heavy lash, the catchlight on the upper left
EYE_L = P.stamp("""
.......h.
.hhhhhhh.
hhWl#llhh
.WlW#llWe
.eWllllW.
..eLLLLe.
""")
EYE_R = P.stamp("""
.hhhhh.
hhhhhhh
hlW#lWh
lW#llW.
eWlllW.
.eLLLe.
""")
EYE_L_CLOSED = P.stamp("""
.......h.
.essSsse.
essSSSSse
sSSSSSSSe
h#sSSSs#h
.ehhhhhe.
""")
EYE_R_CLOSED = P.stamp("""
.eeeee.
esSSSse
sSSSSSs
#sSSSs#
.#hhh#.
.......
""")
NOSE = P.stamp("""
.Se..
.Se..
.Sse.
.SSe.
.SSse
SWSse
SSSel
eSsel
.lll.
""")
# a knowing half-smile: the near corner flat, the far corner lifted
MOUTH = P.stamp("""
.......l
l#####l.
.eLLLLe.
..eeee..
""")
MOUTH_TALK = P.stamp("""
.......l
l######l
#WWWWWW#
#lllll#.
.#LLL#..
..eee...
""")
# the near ear, half under the temple hair, with a small cream hoop
EAR = P.stamp("""
.l##.
lses#
lSse#
lSle#
lSse#
.lse#
..l#.
..W..
.W.W.
..W..
""")
SHADE = {19: [(16, "SxSxSx")], 20: [(15, "xSxSx")], 21: [(14, "x"), (24, "x")], 22: [(14, "x")],
         23: [(14, "x")], 24: [(14, "x")], 39: [(15, "xsxsx")], 40: [(15, "sxsx")], 25: [(14, "z")], 26: [(13, "z")], 33: [(32, "zz")], 34: [(14, "x"), (31, "zze")],
         35: [(14, "xx"), (31, "zze")], 36: [(15, "zx"), (31, "zz")], 37: [(15, "zz"), (31, "zz")],
         38: [(16, "zsxsx"), (24, "l")], 39: [(23, "l")], 40: [(14, "z")], 41: [(14, "zz")], 42: [(15, "zz"), (33, "zz")],
         43: [(15, "zzz"), (32, "zzz")], 44: [(16, "zz"), (31, "zzz")], 45: [(17, "z"), (30, "zz")],
         46: [(18, "z"), (29, "zzz")], 47: [(19, "zzzz"), (27, "zzzz")], 48: [(20, "zzzzzzzzzz")],
         49: [(21, "zzzzzzzz")], 50: [(22, "qqqqqq")]}

# sparks from the forge, drifting in the glow behind her
SPARKS = [(44, 3, "W"), (46, 9, "V"), (40, 2, "S"), (45, 14, "W"), (2, 3, "S"), (6, 1, "W"), (47, 20, "S"),
          (43, 8, "S"), (1, 8, "W"), (3, 12, "V")]

POS = {"brow_l": (15, 25), "brow_r": (29, 24), "eye_l": (15, 27), "eye_r": (29, 27), "nose": (25, 30),
       "mouth": (21, 43), "ear": (8, 27)}

BASE = cloth(hair(scarf(masses())))


def compose(expr="neutral"):
    g = P.leaf(BASE, (33, 66), (48, 36), 2.4, BLADE, where=lambda k: k in "Ll#.Oh", bulge=0.7)
    g = P.patch(g, SHADE)
    for x, y, k in SPARKS:
        if g[y][x] == ".":
            g = P.patch(g, {y: [(x, k)]})
    g = P.paste(g, EAR, *POS["ear"])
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
