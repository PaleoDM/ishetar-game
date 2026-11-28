"""Sylvari's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I sylvari.py                 # writes out/sylvari-portrait.png (neutral, talking, eyes closed)
    python3 -I sylvari.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Elric: a mass across the crown at the top of the
frame (his hat), long silver hair down the near side to the frame's foot, the face set below it and
turned toward the text box, the chin at row 54. Everything that makes the character is repainted; see
README.md for the record. Rules: planning/design/portrait-grammar.md.

Sylvari is a founder of the Restful Lily, a medusa for years and an elf again, who keeps the shrine and
the books: the moon's half of the sun-and-moon shrine. Her braid (coiled round her crown) and her ears are
hand-placed leaves (pgrid.leaf); the near lock is strands; one stray lock still curls up like a snake.
Keys x, z, q and c are hand-placed dither (pgrid.dither).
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
NAME = "Sylvari"
KEY = "sylvari"
SHEET_KEY = "npc-sylvari"
BASE_SHEET, BASE_MIRROR = "elric", False
REFS = [("her cursed map sprite at 4x", os.path.join(K.MAP_OUT, "mon-cursed-sylvari-map.png"), ("k", 4))]
LINES = ["We built the Lily as a place", "to heal. Three sisters came to", "stay, and never left."]

# 14 colours on the Genesis grid, after the stand-in palette for the freed founder (silver hair, tan
# skin, the faded sea-blue robe, silver trim) and her cursed sprite's robe. Shared tones: the robe's blue
# is her irises; the robe's shade is the night behind her; the hair's light is the collar and the moon;
# the skin's line is the spectacles' frame; white is the hair's sheen, the eye whites and the stars.
PAL = {
    "#": 0x000024,  # ink, a navy black
    "W": 0xFCFCFC,  # hair sheen, eye whites, the lenses' glint, stars
    "H": 0xD8D8FC,  # silver hair; the collar, the moon
    "h": 0x9090B4,  # hair shade
    "j": 0x6C6C90,  # hair's darkest: strand lines, brows
    "S": 0xFCD8B4,  # skin light
    "s": 0xD8B490,  # skin, tan
    "e": 0xB4906C,  # skin shade
    "k": 0x906C48,  # the skin's line, the spectacles' frame
    "B": 0x4890B4,  # the robe, sea-blue; irises
    "b": 0x24486C,  # robe shade, the night
    "C": 0x90D8FC,  # robe light, the moon's glow
    "n": 0x242448,  # the night, deep
    "r": 0xD86C6C,  # lips
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "q": ("H", "h"), "c": ("B", "b")}


def night():
    out = []
    stars = {(3, 4), (44, 2), (40, 9), (6, 11), (46, 15), (2, 20), (45, 25)}
    for y in range(64):
        out.append("".join("W" if (x, y) in stars else "b" if y < 22 or (x + y) % 2 and y < 23 else "n"
                           for x in range(48)))
    return out


BACKDROP = night()

SPANS = {17: (16, 34), 18: (14, 36)}
SPANS.update({y: (13, 37) for y in range(19, 41)})
SPANS.update({41: (13, 36), 42: (14, 36), 43: (14, 35), 44: (15, 35), 45: (15, 34), 46: (16, 34),
              47: (17, 33), 48: (18, 32), 49: (19, 31), 50: (20, 30), 51: (21, 29), 52: (22, 28), 53: (24, 27)})
TERM = 29


def masses():
    g = [["."] * 48 for _ in range(64)]
    # the hair swept back over the skull, under the braid
    for y in range(0, 22):
        r_ = math.sqrt(max(0.0, 20.0 ** 2 - max(0, 18 - y) ** 2))
        for x in range(max(0, int(25 - r_)), min(48, int(25 + r_) + 1)):
            g[y][x] = "A"
    # the long lock down the near side, in front of the shoulder
    for y in range(18, 60):
        for x in range(5 + max(0, (y - 50)), 14 - max(0, y - 54)):
            g[y][x] = "A"
    for y, (xl, xr) in SPANS.items():
        for x in range(xl, xr + 1):
            if g[y][x] == "A" and x < xl + 2 and y < 40:
                continue  # the near lock falls in front of the temple
            if x == xl:
                k = "k"
            elif x == xr:
                k = "#" if y > 38 else "k"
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
    for y in range(52, 59):
        for x in range(21, 30):
            if g[y][x] == ".":
                g[y][x] = "#" if x in (21, 29) else "e" if y < 54 or x > 26 else "s"
    # the robe: a silver collar, the sea-blue robe
    for y in range(55, 64):
        for x in range(48):
            d = abs(x - 25)
            if d <= 3 and y < 58:
                continue
            if d <= 5 + (y - 55) // 2 and y < 59:
                g[y][x] = "N"
            elif d <= 10 + (y - 55) * 3 and g[y][x] in ".A" or d <= 10 + (y - 55) * 3 and y > 58:
                g[y][x] = "O"
    return ["".join(r) for r in g]


PROFILE = "HhjHHWHhjhHHhjHWHhhjHHhjjHWHHhj"
DARKER = {"W": "H", "H": "h", "h": "j", "j": "j", "q": "h"}


def hair(rows):
    """Strands swept back from the hairline toward the braid over the skull; straight down in the lock."""
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch != "A":
                continue
            if y < 18:
                u = (x - 25) * 14.0 / (y + 6)
            else:
                u = x + [0, 0, 1, 1, 0, 0, -1, -1][y % 8]
            t = PROFILE[int(round(u)) % len(PROFILE)]
            lvl = (1 if x > 32 else 0) + (1 if y >= 18 and x >= 12 else 0) + (1 if y > 50 else 0)
            for _ in range(lvl):
                t = DARKER[t]
            r[x] = t
    return ["".join(r) for r in g]


def robe(rows):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == "N":
                r[x] = "W" if x < 22 and y < 57 else "H" if x < 28 else "h"
            elif ch == "O":
                f = (x * 3 + y * 7) % 9
                r[x] = "b" if x > 36 or f == 0 else "c" if x > 30 or f == 5 else "C" if f == 2 and x < 16 else "B"
    return ["".join(r) for r in g]


# The braid coiled round her crown: beads placed along an arc from the near ear over the top to the far
# side, each a short leaf (lit rim, a strand line down its middle), back to front.
BRAID_TONES = {"lit": "H", "shade": "h", "rib": "j", "edge": "W", "ink": "#"}
EAR_TONES = {"lit": "S", "shade": "e", "rib": "k", "edge": "s", "ink": "#"}
SNAKE_TONES = {"lit": "W", "shade": "H", "rib": "h", "edge": "W", "ink": "#"}


def braid(g):
    pts = []
    for i in range(15):
        a = math.pi * (0.98 - i * 0.068)
        pts.append((25 + 19 * math.cos(a), 15 - 12 * math.sin(a)))
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        dx, dy = x1 - x0, y1 - y0
        sg = 1 if i % 2 else -1  # the plaits alternate, leaning one way and then the other
        nx, ny = -dy * 0.45 * sg, dx * 0.45 * sg
        g = P.leaf(g, (x0 - dx * 0.3 + nx, y0 - dy * 0.3 + ny), (x1 + dx * 0.3 - nx, y1 + dy * 0.3 - ny),
                   3.0, BRAID_TONES, bulge=0.45)
    return g


# ---------------------------------------------------------------- stamps ('.' keeps the base)
# soft silver brows, gently raised
BROW_L = P.stamp("""
..jjjjj.
jjh.....
""")
BROW_R = P.stamp("""
.jjjj.
j....j
""")
# eyes, kind and tired: blue irises, the catchlight on the upper left, under a soft lid
EYE_L = P.stamp("""
.kkkkkk.
k######k
#WBW#BW#
.WBBBBW.
..ekke..
""")
EYE_R = P.stamp("""
.kkkkk.
k######
#WB#BW#
.WBBBW.
..eke..
""")
EYE_L_CLOSED = P.stamp("""
.kkkkkk.
essSSsse
sSSSSSSs
k#sSSs#k
.e####e.
""")
EYE_R_CLOSED = P.stamp("""
.kkkkk.
esSSsse
sSSSSSs
#sSSs#.
.e###e.
""")
# round reading spectacles: a thin bronze frame round each eye, a glint on each lens, the bridge
SPECS = {25: [(14, "kkkkkkkkk"), (29, "kkkkkkk")], 26: [(13, "k"), (23, "k"), (28, "k"), (36, "k")],
         27: [(13, "k"), (23, "kkkkk"), (36, "kk")], 28: [(13, "k"), (23, "k"), (28, "k"), (36, "k")],
         29: [(13, "k"), (23, "k"), (28, "k"), (36, "k")], 30: [(13, "k"), (23, "k"), (28, "k"), (36, "k")],
         31: [(14, "kkkkkkkkk"), (29, "kkkkkkk")]}
GLINT = {26: [(15, "W"), (30, "W")]}
NOSE = P.stamp("""
.Se..
.Se..
.Sse.
.SSe.
SWSse
eSSek
.kkk.
""")
# a grateful smile, soft
MOUTH = P.stamp("""
k.....k
.kkrrkk
..erre.
""")
MOUTH_TALK = P.stamp("""
k......k
.k####k.
.#WWWW#.
.#rrrr#.
..#rr#..
""")
# the crescent moon clasp at her collar
MOON = P.stamp("""
.#HH.
#HW..
#H...
#HW..
.#HH.
""")
# loose strands across the brow from the hair swept back, crossing the face's edge
WISPS = {17: [(18, "h"), (24, "j"), (31, "h")], 18: [(17, "j"), (23, "h"), (32, "hj")], 19: [(16, "h"), (33, "j")],
         20: [(15, "j")]}
SHADE = {19: [(14, "zzzzzzzzzzzzzzzzzzzzzzz")], 20: [(14, "z"), (35, "z")], 21: [(14, "z"), (35, "z")],
         22: [(17, "SxSx"), (35, "z")], 23: [(18, "xSx")],
         34: [(15, "x"), (32, "zz")], 35: [(15, "xx"), (32, "zz")], 36: [(16, "x"), (31, "zzz")],
         42: [(16, "z"), (32, "zz")], 44: [(30, "zz")], 45: [(17, "z"), (29, "zzz")],
         46: [(18, "z"), (28, "zzzz")], 47: [(19, "zzzzzzzzzzzzz")], 48: [(20, "zzzzzzzzzz")],
         49: [(21, "zzzzzzzz")], 37: [(31, "zz")], 38: [(15, "rsr"), (31, "rs")]}

POS = {"brow_l": (15, 23), "brow_r": (29, 23), "eye_l": (15, 26), "eye_r": (29, 26), "nose": (24, 30),
       "mouth": (21, 41), "mouth_talk": (20, 41), "moon": (23, 56)}

BASE = robe(hair(masses()))


def compose(expr="neutral"):
    g = P.leaf(BASE, (14, 30), (0, 13), 3.6, EAR_TONES, where=lambda k: k in ".bnWAHhj", bulge=0.3)
    g = P.leaf(g, (36, 29), (47, 15), 3.0, EAR_TONES, where=lambda k: k in ".bnW", bulge=0.3)
    g = braid(g)
    # the stray lock that still has a mind of its own, curling up out of the hair on the far side
    g = P.leaf(g, (36, 13), (45, 5), 2.2, SNAKE_TONES, where=lambda k: k in ".bnWAHhj", bulge=0.4)
    g = P.leaf(g, (46, 6), (42, 0), 1.9, SNAKE_TONES, where=lambda k: k in ".bnWHhj#", bulge=0.5)
    g = P.patch(P.patch(g, SHADE), WISPS)
    g = P.paste(g, MOON, *POS["moon"])
    if expr == "closed":
        g = P.paste(g, EYE_L_CLOSED, *POS["eye_l"])
        g = P.paste(g, EYE_R_CLOSED, *POS["eye_r"])
    else:
        g = P.paste(g, EYE_L, *POS["eye_l"])
        g = P.paste(g, EYE_R, *POS["eye_r"])
    g = P.paste(g, BROW_L, *POS["brow_l"])
    g = P.paste(g, BROW_R, *POS["brow_r"])
    g = P.patch(P.patch(g, SPECS), GLINT)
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
