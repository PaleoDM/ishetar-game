"""Ambrosia's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I ambrosia.py                 # writes out/ambrosia-portrait.png (neutral, talking, eyes closed)
    python3 -I ambrosia.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Karna: a frontal woman's head, a band across the
crown with a mass framing the face down to the jaw, big eyes low in the frame and the chin at row 52.
Everything that makes the character is repainted; see README.md for the record. Rules:
planning/design/portrait-grammar.md.

Ambrosia is the Sun Tree's spirit, rooted in the grove, who sets three trials for anyone who wants her
shade. Her mane is leaves placed by hand back to front (pgrid.leaf), with gold blossoms; a band of twigs
crosses her brow; her bark skin is laid from a contour table, grained and modelled by hand. Keys x, z, w
and f are hand-placed dither (pgrid.dither).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Ambrosia"
KEY = "ambrosia"
SHEET_KEY = "npc-ambrosia"
BASE_SHEET, BASE_MIRROR = "karna", False
REFS = []
LINES = ["Three trials, if you want my", "shade. The first is stillness."]

# 13 colours on the Genesis grid, after the stand-in palette (leaf greens, bark-brown skin, gold) and the
# Sun Tree. Shared tones: the leaves' darkest is the robe's shade; the bark's line is the twigs; the gold
# is her eyes, the blossoms and the robe's trim; the sunlight through the canopy is the leaves' young tips.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "W": 0xFCFCD8,  # catchlights, the blossoms' light
    "S": 0xD8B490,  # bark skin, light
    "s": 0xB4906C,  # bark skin
    "e": 0x906C48,  # bark shade
    "k": 0x6C4824,  # the bark's grain and line, twigs
    "L": 0xD8FC90,  # leaf, young light
    "G": 0x90B448,  # leaf
    "g": 0x486C24,  # leaf shade, veins
    "d": 0x244800,  # leaf's darkest, the robe's shade
    "Y": 0xFCD848,  # gold: eyes, blossoms, trim
    "y": 0xD89024,  # gold shade
    "F": 0xFCFCB4,  # sunlight through the canopy
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "w": ("e", "k"), "f": ("F", "L")}
BACKDROP = P.backdrop([(0, "F"), (24, "L")])

SPANS = {17: (17, 31), 18: (15, 33), 19: (14, 34)}
SPANS.update({y: (13, 35) for y in range(20, 40)})
SPANS.update({40: (13, 35), 41: (14, 34), 42: (14, 34), 43: (15, 33), 44: (15, 33), 45: (16, 32),
              46: (17, 31), 47: (18, 30), 48: (19, 29), 49: (20, 28), 50: (22, 26)})
TERM = 25


def face(g):
    g = [list(r) for r in g]
    for y, (xl, xr) in SPANS.items():
        for x in range(xl, xr + 1):
            if x == xl:
                k = "k"
            elif x == xr:
                k = "#" if y > 36 else "k"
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
            # the grain: faint lines running down the bark, broken
            if k in "Ss" and x % 5 == 2 and (y // 3 + x) % 4 != 0:
                k = "s" if k == "S" else "e"
            g[y][x] = k
    for y in range(49, 57):
        for x in range(20, 29):
            if g[y][x] == ".":
                g[y][x] = "#" if x in (20, 28) else "w" if y < 51 else "e" if x > 25 or x % 4 == 1 else "s"
    # the robe of leaves at the shoulders, gold-trimmed at the neckline
    for y in range(54, 64):
        for x in range(48):
            d = abs(x - 24)
            if d < 3 and y < 58:
                continue
            if d < 5 + (y - 54) // 2 and y < 59:
                g[y][x] = "Y" if d >= 4 + (y - 54) // 2 - 1 and y > 54 else g[y][x]
            elif d < 10 + (y - 54) * 3:
                f = (x * 3 + y * 5) % 7
                g[y][x] = "d" if f == 0 or x > 36 else "g" if f in (3, 5) or x > 30 else "G"
    return ["".join(r) for r in g]


LEAF = {"lit": "G", "shade": "g", "rib": "g", "edge": "L", "ink": "d"}
LEAF_BACK = {"lit": "g", "shade": "d", "rib": "d", "edge": "G", "ink": "#"}
# the mane, back to front: (root, tip, half-width). Back leaves fan out behind the head; the side leaves
# fall past the jaw to the shoulders; the crown leaves stand up from the twig band.
BACK = [((24, 14), (24, -8), 5.0), ((20, 14), (6, -4), 5.0), ((28, 14), (42, -4), 5.0),
        ((15, 18), (-3, 8), 5.0), ((33, 18), (51, 8), 5.0), ((13, 26), (-4, 30), 5.0),
        ((35, 26), (52, 30), 5.0), ((12, 34), (-2, 46), 5.0), ((36, 34), (50, 46), 5.0)]
SIDE = [((14, 20), (2, 14), 4.0), ((34, 20), (46, 14), 4.0), ((13, 28), (1, 36), 4.0),
        ((35, 28), (47, 36), 4.0), ((12, 38), (3, 52), 4.0), ((36, 38), (45, 52), 4.0),
        ((10, 46), (1, 60), 3.5), ((38, 46), (47, 60), 3.5)]
CROWN = [((18, 15), (10, 2), 4.0), ((30, 15), (38, 2), 4.0), ((22, 14), (18, -2), 3.8),
         ((26, 14), (30, -2), 3.8), ((15, 16), (4, 9), 3.5), ((33, 16), (44, 9), 3.5)]


def mane(g):
    for r_, t_, w_ in BACK:
        g = P.leaf(g, r_, t_, w_, LEAF_BACK, bulge=0.45)
    g = face(g)
    for r_, t_, w_ in SIDE:
        g = P.leaf(g, r_, t_, w_, LEAF, where=lambda k: k not in "Ssxze", bulge=0.45, tip_key="L", tip_from=0.85)
    for r_, t_, w_ in CROWN:
        g = P.leaf(g, r_, t_, w_, LEAF, bulge=0.45, tip_key="L", tip_from=0.85)
    return g


# ---------------------------------------------------------------- stamps ('.' keeps the base)
# the band of twigs across her brow, knotted, with gold blossoms along it
TWIGS = {15: [(14, "..k...kk......kk...k..")], 16: [(13, "kkekkkeekkkkkkeekkkekkk")],
         17: [(13, "k.kkek..kkeekk..kekk.k")]}
BLOSSOM = P.stamp("""
.Y.
YWY
.y.
""")
BLOSSOMS = [(12, 14), (20, 13), (27, 13), (34, 14), (8, 24), (39, 24), (6, 40), (41, 41), (24, 1), (15, 6),
            (33, 6)]
# serene brows, softly arched, in the bark's line
BROW_L = P.stamp("""
..kkkk.
kk....k
""")
BROW_R = P.stamp("""
.kkkk..
k....kk
""")
# calm gold eyes, the catchlight upper left, a heavy lid
EYE_L = P.stamp("""
.kkkkkk.
k######k
#WY##YY#
.YYYYYYk
..eyye..
""")
EYE_R = P.stamp("""
.kkkkkk.
k######k
#YY##WY#
kYYYYYY.
..eyye..
""")
EYE_L_CLOSED = P.stamp("""
.kkkkkk.
essSSsse
sSSSSSSs
k#sSSs#k
.e####e.
""")
EYE_R_CLOSED = P.stamp("""
.kkkkkk.
essSSsse
sSSSSSSs
k#sSSs#k
.e####e.
""")
NOSE = P.stamp("""
.Se.
.Se.
.Sse
SWse
eSek
.kk.
""")
# a serene, knowing smile
MOUTH = P.stamp("""
k.....k
.kkkkk.
..eee..
""")
MOUTH_TALK = P.stamp("""
k......k
.k####k.
.#WWWW#.
.#kkkk#.
..eeee..
""")
SHADE = {18: [(15, "zzzzzzzzzzzzzzzzzz")], 19: [(15, "z"), (33, "z")],
         35: [(15, "x"), (31, "zz")], 36: [(15, "xx"), (31, "zz")], 37: [(16, "x"), (30, "zzz")],
         42: [(29, "zz")], 43: [(28, "zzz")], 44: [(17, "z"), (27, "zzzz")], 45: [(18, "zzzzzzzzzzzz")],
         46: [(19, "zzzzzzzzzz")], 47: [(20, "zzzzzzzz")]}

POS = {"brow_l": (14, 25), "brow_r": (27, 25), "eye_l": (13, 27), "eye_r": (27, 27), "nose": (22, 32),
       "mouth": (20, 41), "mouth_talk": (20, 40)}

BASE = mane(["." * 48 for _ in range(64)])


def compose(expr="neutral"):
    g = P.patch(P.patch(BASE, SHADE), TWIGS)
    for x, y in BLOSSOMS:
        g = P.paste(g, BLOSSOM, x, y)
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
