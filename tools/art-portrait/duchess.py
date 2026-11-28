"""Duchess Lyla's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I duchess.py                 # writes out/duchess-portrait.png (neutral, talking, eyes closed)
    python3 -I duchess.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Sheela (Meris stands on the same base; the two share
only the construction): a three-quarter head turned toward the text box, the hair gathered up off the face into a
mass at the crown, the near ear at the side, the chin low. Everything that makes the character is repainted; see
README.md for the record. Rules: planning/design/portrait-grammar.md.

Lyla O'Rin, Duchess of Emberspost, "a woman with a poisoned cup and a plan", after her map sprite: plum-black hair
up in a bun under a gold coronet with a pearl, a curl at each temple, a crimson gown with a pearled gold neckline,
and the gold cup, raised at the frame's corner with something green in it. The hair's strands run from the
hairline up to the bun (each pixel's strand from its angle round the bun); the face and features are laid by hand.
Keys x, z and c are hand-placed dither (pgrid.dither).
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
NAME = "Duchess Lyla"
KEY = "duchess"
SHEET_KEY = "npc-duchess"
BASE_SHEET, BASE_MIRROR = "sheela", False
REFS = [("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-duchess-map.png"), ("k", 4))]
LINES = ["Walk the palace.", "The truth is in a cup", "somewhere."]

# 14 colours on the Genesis grid, after the map sprite (plum-black hair, crimson gown, gold, pearls, the green in
# the cup). Shared tones: the hair's mid is the skin's line; the hair's sheen is her eyeshadow; the crimson light
# is her lips; the green is her irises and the poison; the gold is the coronet, the neckline, the cup and the
# palace's gilt behind her; white is the pearls, the eye whites and the catchlights.
PAL = {
    "#": 0x240000,  # ink, a warm maroon-black
    "W": 0xFCFCFC,  # pearls, eye whites, catchlights
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin
    "e": 0xD8906C,  # skin shadow
    "h": 0x482448,  # hair, dark
    "H": 0x6C486C,  # hair; the skin's line
    "J": 0x906C90,  # hair's sheen, eyeshadow
    "R": 0xB42448,  # crimson
    "r": 0x6C0024,  # crimson shade
    "Q": 0xFC6C6C,  # crimson light, lips
    "Y": 0xFCD848,  # gold
    "y": 0xB49024,  # gold shade; the gilt wall
    "g": 0x48B448,  # green: irises, the poison
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "c": ("R", "r")}


def gilt():
    """The palace behind her: a dark gilt wall with a small lozenge damask in the gold."""
    out = []
    for y in range(64):
        out.append("".join("Y" if (x % 8, y % 8) in ((4, 1), (3, 2), (5, 2), (4, 3)) else "y" for x in range(48)))
    return out


BACKDROP = gilt()

# ---- the face, filling the frame as SF2's do: outline span per row, the near (left) side toward the light
def _xl(y):
    return 7 if y < 44 else [7, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 20, 22, 24][min(14, y - 44)]


def _xr(y):
    return 39 if y < 41 else [39, 39, 38, 38, 37, 37, 36, 36, 35, 35, 34, 34, 33, 33, 32, 31, 30, 28][min(17, y - 41)]


SPANS = {y: (_xl(y), _xr(y)) for y in range(15, 59)}
TERM = {y: 27 if y < 37 else 25 if y < 47 else 24 for y in range(15, 59)}
HAIRLINE = {x: 20 + max(0, abs(x - 23) - 7) // 2 for x in range(0, 48)}  # rows above it are hair
HAIR = {y: (1, 46) for y in range(0, 12)}
HAIR.update({y: (2 + max(0, y - 20) // 3, 45 - max(0, y - 22) // 2) for y in range(12, 33)})
BUN = (14, -3, 14.0)  # centre and radius of the bun at the crown's back, cut by the top edge


def masses():
    g = [["."] * 48 for _ in range(64)]
    for y, (a, b) in HAIR.items():
        for x in range(a, b + 1):
            g[y][x] = "U"
    for y, (xl, xr) in SPANS.items():
        t = TERM[y]
        for x in range(xl, xr + 1):
            if y < HAIRLINE.get(x, 99):
                continue
            if x == xr or (x == xl and y > 44):
                k = "#"
            elif x == xl:
                k = "H"
            elif x == xl + 1:
                k = "s"
            elif y > 54:
                k = "z" if x < xr - 2 else "e"
            elif 44 <= y <= 52 and x <= xl + 4:
                k = "z" if x > xl + 1 else "s"
            elif x < t:
                k = "S"
            elif x < t + 2:
                k = "x"
            elif x < xr - 6:
                k = "s"
            elif x < xr - 3:
                k = "z"
            else:
                k = "e"
            g[y][x] = k
    # the near ear at the side under the hair, with a pearl drop at the lobe
    for y in range(30, 45):
        for x in range(1, 9):
            d = (x - 5) ** 2 / 12 + (y - 37) ** 2 / 50
            if d <= 1 and g[y][x] in ".U":
                g[y][x] = "#" if d > 0.8 else ("e" if x < 4 or (x + y) % 4 == 0 else "s")
    for y, x, k in ((45, 4, "#"), (46, 3, "#"), (46, 4, "W"), (46, 5, "#"), (47, 4, "#")):
        g[y][x] = k
    # the neck, in shade under the jaw, the far side darker
    for y in range(52, 64):
        for x in range(19, 32):
            if g[y][x] in ".U":
                g[y][x] = "#" if x in (19, 31) else ("e" if y < 57 or x > 28 else "z")
    # the gown: crimson at the shoulders, a gold neckline scooped across the breast
    for y in range(57, 64):
        for x in range(48):
            if y < 61 and abs(x - 25) < 12 - (y - 57) * 2:
                continue
            g[y][x] = "G"
    return ["".join(r) for r in g]


def hair_tone(x, y):
    """Swept up to the bun: the strand index is the angle round the bun's centre, so the strand lines radiate from
    it; a sheen band of short strands rides across the crown on the near side; the locks darken toward the face,
    at the edges and on the far side."""
    bx, by, br = BUN
    dx, dy = x - bx, y - by
    r = math.hypot(dx, dy)
    ang = math.atan2(dy, dx)
    if r <= br:  # the bun: locks wound round its centre (a pinwheel of strands), lit upper left
        lock = int(ang * 5 + r * 0.35) % 3
        if r > br - 1.2 or lock == 0:
            return "h"
        if dx < 3 and lock == 1 and r > 4:
            return "J" if (x + y) % 3 else "H"
        return "H" if lock == 1 else "h"
    strand = int(ang * 42 + (r % 3 == 0)) % 5
    far = x > 31
    if strand in (0, 3):
        return "h"
    if 14 < r < 23 and not far and strand in (1, 2):
        return "J"
    if r > 27 or far or y > 24:
        return "h" if strand != 2 else "H"
    return "H"


def hair(rows):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == "U":
                r[x] = hair_tone(x, y)
    # the hair's outline: its own dark where it meets the backdrop on the lit side, ink elsewhere
    src = [r[:] for r in g]
    for y in range(64):
        for x in range(48):
            if src[y][x] in "hHJ" and any(0 <= x + dx < 48 and 0 <= y + dy < 64 and src[y + dy][x + dx] in "yY"
                                          for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                g[y][x] = "h" if x < 20 and y < 12 else "#"
    return ["".join(r) for r in g]


def gown(rows):
    g = [list(r) for r in rows]
    src = [r[:] for r in g]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch != "G":
                continue
            up = src[y - 1][x] if y else "G"
            if up not in "G":
                r[x] = "Y"  # the neckline's gold trim, pearled every third pixel
                if (x + y) % 3 == 0 and 14 < x < 34:
                    r[x] = "W"
            elif src[y - 2][x] not in "G" and y > 1:
                r[x] = "y"
            elif x > 34 or (x - y) % 7 == 0:
                r[x] = "r"
            elif x > 28:
                r[x] = "c"
            elif (x + y) % 9 == 0:
                r[x] = "Q"
            else:
                r[x] = "R"
    return ["".join(r) for r in g]


# ---------------------------------------------------------------- stamps ('.' keeps the base)
# the coronet: a gold band across the crown with three points, a pearl on the centre one
CORONET = P.stamp("""
..............#W#...............
....#Y#.......#Y#........#Y#....
...#YyY#.....#YYY#......#YyY#...
..#YYYYY#####YYyYY######YYYYy#..
.#YYyYYYYYYYYYYYYYYYYYYYYYyYyy#.
#YyyYYYYyYYYYYWYYYYYyYYYYYYyyyy#
#yyyyyyyyyyyyyyyyyyyyyyyyyyyyyy#
.##############################.
""")
# a curl at each temple: hanging ringlets in front of the ear and past the far cheek
CURL_TONES = {"lit": "J", "shade": "H", "rib": "h", "edge": "J", "ink": "#"}
CURLS = [((8, 22), (7, 46), 2.6), ((40, 22), (42, 44), 2.2)]
# arched brows, the far one a little higher: composed, and measuring you
BROW_L = P.stamp("""
...HHHHHH..
.HHh.....H.
Hh.........
""")
BROW_R = P.stamp("""
..HHHHH.
.H.....H
H.......
""")
EYE_L = P.stamp("""
...JJJJJJ...
#.########..
.##########.
##W##W####W#
.WW#gWg#gWW.
.WWgggggggW.
..eegggggee.
....eeee....
""")
EYE_R = P.stamp("""
..JJJJ...
.#######.
#########
#W###W##.
WWg#gWgW.
.Wgggggg.
..eggge..
""")
EYE_L_CLOSED = P.stamp("""
...JJJJJJ...
...JJJJJJJ..
..JJsssJJJ..
.sSSSSSSSSs.
.sSSSSSSSSs.
##sSSSSSSs##
..###ss###..
....eeee....
""")
EYE_R_CLOSED = P.stamp("""
..JJJJ...
.JJJJJJ..
.JsssJJ..
sSSSSSSs.
sSSSSSSs.
#sSSSSs##
.##ss##..
""")
NOSE = P.stamp("""
.Sz..
.Sz..
.Sz..
.Ssz.
.SSz.
.SSse
SWSse
eSSeH
.HHH.
""")
# a small, closed smile: she knows something
MOUTH = P.stamp("""
H........H.
.HH####HH..
...eQQQe...
....eee....
""")
MOUTH_TALK = P.stamp("""
.HH####HH..
H#WWWWWW#..
.#rrQQrr#..
..#eQQe#...
""")
# the cup, raised at the corner nearest the text box: a gold goblet, its bowl lit on the left, the poison's green
# glinting at the rim
CUP = P.stamp("""
############
#gggWgggggg#
#YYYYYYYYyy#
#YWYYYYYyyy#
.#YWYYYYyy#.
.#YYYYYyyy#.
..#YYYYyy#..
...#YYyy#...
....#Yy#....
....#Yy#....
....#Yy#....
""")
HAND = P.stamp("""
...######...
..#sSSSSs#..
.#sSSSSSSs#.
#sSSSSSSSse#
#eSSSSSSsee#
#ezSSSSsee#.
""")
# the face's planes by hand: the sockets and lid creases, the cheekbone, the shade under the far cheekbone and
# along the jaw, and a warm dither of colour on the near cheek
SHADE = {30: [(11, "zzzzzzzzz"), (29, "zzzzzzz")], 31: [(10, "z"), (28, "z")],
         40: [(11, "x"), (30, "z")], 41: [(30, "zz")], 42: [(30, "zzz"), (33, "e")], 43: [(29, "zzzz")],
         44: [(29, "zzzz")], 45: [(28, "zzzzz")], 46: [(28, "zzzz")], 47: [(27, "zzzz")],
         52: [(15, "zz")], 53: [(16, "zzz"), (25, "zzzz")], 54: [(18, "zzzzzzzzzzzz")]}
BLUSH = {41: [(13, "x.x.x")], 42: [(12, ".x.x.x")], 43: [(13, "x.x.x")]}

POS = {"coronet": (8, 13), "brow_l": (9, 27), "brow_r": (29, 27), "eye_l": (9, 31), "eye_r": (29, 31),
       "nose": (24, 36), "mouth": (19, 47), "cup": (36, 44), "hand": (36, 55)}

BASE = gown(hair(masses()))


def compose(expr="neutral"):
    g = BASE
    for r_, t_, w_ in CURLS:
        g = P.leaf(g, r_, t_, w_, CURL_TONES, bulge=0.3)
    g = P.paste(g, CORONET, *POS["coronet"])
    g = P.patch(P.patch(g, SHADE), BLUSH)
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
    g = P.paste(g, CUP, *POS["cup"])
    g = P.paste(g, HAND, *POS["hand"])
    return g


EXPRS = K.EXPRS
frames, images, main = K.bind(globals())

if __name__ == "__main__":
    K.cli(globals())
