"""Solara's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I solara.py                 # writes out/solara-portrait.png (neutral, talking, eyes closed)
    python3 -I solara.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Kazin: a frontal head with long hair parted in
the middle and falling down both sides of the face to the frame's foot, long ears out through the hair at
the sides. Everything that makes the character is repainted; see README.md for the record. Rules:
planning/design/portrait-grammar.md.

Solara is a founder of the Restful Lily, a lamia for years and an elf again: kind, and sharper than she
lets on; the sun's half of the sun-and-moon shrine. The hair is strands radiating from the parting and
falling straight with a sway (a hand-typed profile), darkening toward the face; the ears are hand-placed
leaves (pgrid.leaf); the face is laid from a contour table and modelled by hand. Keys x, z, w, c and f
are hand-placed dither (pgrid.dither).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Solara"
KEY = "solara"
SHEET_KEY = "npc-solara"
BASE_SHEET, BASE_MIRROR = "kazin", False
REFS = [("her cursed map sprite at 4x", os.path.join(K.MAP_OUT, "mon-cursed-solara-map.png"), ("k", 4))]
LINES = ["They fed on what we feared", "about ourselves. When we said", "no, they hung us in a portrait."]

# 14 colours on the Genesis grid, after her cursed sprite and the stand-in for the freed founder (copper
# hair parted in the middle, warm skin, a faded sunset wrap). Shared tones: the copper is her irises and
# the dawn's gold; the hair's sheen is the dawn's horizon and the sun earring; the skin's line is her
# freckles; the wrap's shade is the hair's deepest; cream is the eye whites and catchlights.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "W": 0xFCFCD8,  # eye whites, catchlights, teeth
    "Y": 0xFCD890,  # hair sheen, the earring, the dawn's horizon
    "H": 0xFC9048,  # copper hair, irises
    "h": 0xB44824,  # copper shade
    "j": 0x6C2400,  # copper's darkest: strand lines, brows, the wrap's deepest
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin
    "e": 0xD8906C,  # skin shadow
    "k": 0xB46C48,  # the skin's line, freckles
    "R": 0xD86C24,  # the sunset wrap
    "r": 0x902424,  # wrap shade, lips' depth
    "P": 0xD890B4,  # the dawn's rose
    "b": 0x6C90D8,  # the morning sky
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "w": ("e", "k"), "c": ("R", "r"), "f": ("k", "s")}
BACKDROP = P.backdrop([(0, "b"), (14, "P"), (30, "Y")])

SPANS = {17: (19, 30), 18: (16, 33), 19: (14, 35)}
SPANS.update({y: (13, 36) for y in range(20, 44)})
SPANS.update({44: (13, 35), 45: (14, 35), 46: (14, 34), 47: (15, 34), 48: (16, 33), 49: (17, 32),
              50: (18, 31), 51: (19, 30), 52: (20, 29), 53: (21, 28), 54: (23, 26)})
TERM = 28
PART = 24


def masses():
    g = [["."] * 48 for _ in range(64)]
    for y in range(0, 64):
        r_ = (30.0 ** 2 - max(0, 22 - y) ** 2) ** 0.5
        a, b = max(0, int(24.5 - r_)), min(47, int(24.5 + r_))
        for x in range(a, b + 1):
            if y < 22 or x < 14 or x > 35:
                g[y][x] = "A"
    for y, (xl, xr) in SPANS.items():
        for x in range(xl, xr + 1):
            if g[y][x] == "A" and (x < xl + 2 or x > xr - 2) and y < 40:
                continue  # the curtains fall in front of the temples
            if x == xl:
                k = "k"
            elif x == xr:
                k = "#" if y > 40 else "k"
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
    for y in range(52, 60):
        for x in range(20, 30):
            if g[y][x] in ".A" and 14 <= x <= 35:
                g[y][x] = "#" if x in (20, 29) else "w" if y < 54 else "e" if x > 26 else "s"
    # the sunset wrap round her shoulders, crossing at the breast
    for y in range(56, 64):
        for x in range(48):
            d = abs(x - 24.5)
            if d < 3 - (y - 56) // 3 and y < 60:
                continue
            if d < 9 + (y - 56) * 3:
                g[y][x] = "O"
    return ["".join(r) for r in g]


PROFILE = "HhjHHYHhjhHHhjHYHhhjHHhjjHYHHhjhHhjHHYhjHh"
DARKER = {"Y": "H", "H": "h", "h": "j", "j": "j"}
SWAY = [0, 0, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0]


def hair(rows):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch != "A":
                continue
            u = (x - PART) * 18.0 / (min(y, 16) + 8)
            if y >= 16:
                u += SWAY[(y + (x < PART) * 6) % len(SWAY)]
            t = PROFILE[int(round(u)) % len(PROFILE)]
            lvl = 0
            if y in SPANS:
                xl, xr = SPANS[y]
                dface = xl - x if x < xl else x - xr
                lvl += 2 if dface <= 1 else 1 if dface <= 3 else 0
            if x > 36 or x >= PART + 1 and y < 18:
                lvl += 1
            if 17 <= y <= 19 and 15 <= x <= 34:
                lvl += 1
            if y > 54 and 12 < x < 37:
                lvl += 2  # behind the neck
            for _ in range(lvl):
                t = DARKER[t]
            if x == PART and y < 15:
                t = "e" if y % 3 else "k"
            r[x] = t
    return ["".join(r) for r in g]


def wrap(rows):
    """The wrap: sunset orange in folds that sweep down to where it crosses, the far side in shade."""
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == "O":
                fold = (x + (y if x < 25 else -y)) % 5
                rim = 0 < x < 47 and (r[x - 1] not in "Ocr#R" and x > 0) and y > 56
                r[x] = "#" if rim else "r" if fold == 0 or x > 38 else "c" if fold == 3 or x > 32 else "R"
    return ["".join(r) for r in g]


EAR_TONES = {"lit": "S", "shade": "e", "rib": "k", "edge": "s", "ink": "#"}

# ---------------------------------------------------------------- stamps ('.' keeps the base)
# copper brows, the far one with a sharper arch
BROW_L = P.stamp("""
..hhhhh.
hhh.....
""")
BROW_R = P.stamp("""
..hh..
hh..hh
......
""")
# almond amber eyes, the lower lid pushed up a little (a smile in the eyes), the catchlight upper left
EYE_L = P.stamp("""
.k######.
k########
#WHW#HHW#
.WHHHHWk.
..kkkkk..
""")
EYE_R = P.stamp("""
######k.
#######k
#WH#HWW#
.WHHHWk.
..kkkk..
""")
EYE_L_CLOSED = P.stamp("""
.kkkkkkk.
esSSSSSse
sSSSSSSSs
k##sss##k
...###...
""")
EYE_R_CLOSED = P.stamp("""
kkkkkkk.
sSSSSSse
sSSSSSSs
##sss##.
..###...
""")
NOSE = P.stamp("""
.Se..
.Se..
.Sse.
.SSe.
.SSse
SWSse
eSSek
.kkk.
""")
# a warm smile, kind at the corners
MOUTH = P.stamp("""
k......k
.k####k.
..erRe..
...ee...
""")
MOUTH_TALK = P.stamp("""
k......k
.k####k.
#WWWWWW#
#rrrrrr#
.#rRRr#.
..eeee..
""")
# a small gold sun hanging from the near ear
EARRING = P.stamp("""
..#..
.#Y#.
#YWY#
.#Y#.
..#..
""")
# sun-kissed freckles across the nose and cheeks
FRECKLES = [(17, 34), (19, 35), (21, 34), (18, 36), (23, 35), (26, 34), (31, 34), (33, 35), (30, 36),
            (20, 37), (32, 37), (16, 36)]
SHADE = {20: [(14, "zzzzzzzzzzzzzzzzzzzzzz")], 21: [(14, "z"), (34, "z")], 22: [(14, "z"), (34, "z")],
         23: [(17, "SxSx")], 36: [(14, "x"), (32, "zz")], 37: [(14, "xx"), (32, "zz")], 38: [(15, "x"), (31, "zzz")],
         44: [(30, "zz")], 45: [(29, "zzzz")], 46: [(16, "z"), (28, "zzzz")], 47: [(17, "zz"), (27, "zzzzz")],
         48: [(18, "zzzzzzzzzzzzzz")], 49: [(19, "zzzzzzzzzzzz")], 50: [(20, "zzzzzzzzzz")]}
# a few strands escaping the parting across the brow
WISPS = {17: [(22, "h")], 18: [(21, "j"), (27, "h")], 19: [(20, "h"), (28, "j")], 20: [(19, "j")]}

POS = {"brow_l": (15, 26), "brow_r": (29, 25), "eye_l": (14, 28), "eye_r": (29, 28), "nose": (23, 31),
       "mouth": (20, 43), "earring": (4, 36)}

BASE = wrap(hair(masses()))


def compose(expr="neutral"):
    g = P.leaf(BASE, (13, 32), (0, 22), 3.0, EAR_TONES, bulge=0.3)
    g = P.leaf(g, (35, 32), (47, 22), 2.8, EAR_TONES, bulge=0.3)
    g = P.patch(P.patch(g, SHADE), WISPS)
    for x, y in FRECKLES:
        g = P.patch(g, {y: [(x, "k")]})
    g = P.paste(g, EARRING, *POS["earring"])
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
