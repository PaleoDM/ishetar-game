"""High Priest Hiccup's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I hiccup.py                 # writes out/hiccup-portrait.png (neutral, talking, eyes closed)
    python3 -I hiccup.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Rohde: an old man's head filling the frame under a cap
cut by the top edge that comes down to the brow, small eyes, a big nose at the centre and a great moustache and
beard filling the lower half. Everything that makes the character is repainted; see README.md for the record.
Rules: planning/design/portrait-grammar.md.

Hiccup is the gnome High Priest of the Raven Queen at Emberspost, the one healer in the palace the party can trust
with a bed, after his map sprite: a raised violet hood, bushy white brows, a big ruddy nose, a long white beard, a
gold stole, and the raven from his staff, here on his shoulder. The hood is shaded by hand-typed bands; the beard
is locks placed by hand back to front (pgrid.leaf). Keys x and z are hand-placed dither (pgrid.dither).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "High Priest Hiccup"
KEY = "hiccup"
SHEET_KEY = "npc-hiccup"
BASE_SHEET, BASE_MIRROR = "rohde", False
REFS = [("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-hiccup-map.png"), ("k", 4))]
LINES = ["The Raven Queen keeps this", "temple open to anyone who", "is tired. Sit down."]

# 15 colours on the Genesis grid, after the map sprite (violet hood, white beard, gold stole, a raven). Shared
# tones: the beard's shade is the skin's line; the robe's deepest violet is the raven and his irises; the hood's
# lit violet is the raven's sheen; the skin's shadow is the ruddy nose; white is the beard, the brows, the raven's
# eye and the catchlights; the temple's slate behind him is the only colour he doesn't wear.
PAL = {
    "#": 0x240024,  # ink, a violet-black
    "W": 0xFCFCFC,  # beard and brows, catchlights
    "w": 0xB4B4D8,  # beard, mid
    "m": 0x6C6C90,  # beard shade; the skin's line
    "V": 0xB490D8,  # hood, lit
    "v": 0x6C48B4,  # hood
    "P": 0x482490,  # hood shade, the robe
    "p": 0x242448,  # the robe's deepest; the raven; irises
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin
    "e": 0xD8906C,  # skin shadow, the ruddy nose
    "Y": 0xFCD848,  # gold: the stole, the raven's beak
    "y": 0xB49024,  # gold shade
    "B": 0x244848,  # the temple at dusk
    "b": 0x486C6C,  # candle-smoke light
}
DITHER = {"x": ("S", "s"), "z": ("s", "e")}
BACKDROP = P.backdrop([(0, "B"), (22, "b"), (25, "B")])

# ---- the hood: its outer edge per row (cut by the top edge, out to the shoulders), and the opening the face and
# beard show through, a rounded arch; the face fills the opening, the hood's rim its outline
HOOD = {y: (max(0, 8 - y // 3), min(47, 39 + y // 3)) for y in range(0, 64)}


def _hw(y):
    return min(15.5, 3 + (y - 8) * 2.1)


OPEN = {y: (round(24 - _hw(y)), round(24 + _hw(y))) for y in range(9, 64)}
TERM = 24


def hood_tone(x, y, a, b):
    """Rolled and lit at the rim, then the hood's body in bands following the opening: lit on the near (left) side
    and the crown, the far side in shade, a fold line every few pixels out from the rim."""
    o = OPEN.get(y)
    if o:
        d = o[0] - x if x < o[0] else x - o[1]
    else:
        d = 9 - y + abs(x - 24) // 3
    if x in (a, b) or (y == 0 and False):
        return "#"
    near = x < 24
    if d <= 0:
        return "#"
    if d <= 2:
        return ("V" if near or y < 12 else "v") if d == 2 or y < 14 else "p"
    if d % 5 == 0:
        return "P" if near else "p"
    if y > 46:
        return "v" if near and d < 8 else "P"
    if near:
        return "V" if (d % 5 in (1, 2) and y < 30) else "v"
    return "v" if d % 5 == 1 else "P"


def masses():
    g = [["."] * 48 for _ in range(64)]
    for y, (a, b) in HOOD.items():
        o = OPEN.get(y)
        for x in range(a, b + 1):
            if o and o[0] < x < o[1]:
                continue
            g[y][x] = hood_tone(x, y, a, b)
    for y in range(9, 45):
        xl, xr = OPEN[y]
        for x in range(xl + 1, xr):
            if x == xl + 1:
                k = "s"
            elif y < 12:
                k = "z" if y == 11 else "e"  # the hood's shadow across the brow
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
    # below the face, inside the opening: the robe (the beard is painted over it)
    for y in range(40, 64):
        xl, xr = OPEN[y]
        for x in range(xl + 1, xr):
            if g[y][x] == ".":
                g[y][x] = "P" if (x + y) % 5 else "p"
    # the gold stole down both sides of the beard, its inner edge in shade
    for y in range(46, 64):
        for x0 in (6 - (y - 46) // 5, 38 + (y - 46) // 5):
            for i in range(5):
                x = x0 + i
                if 0 <= x < 48:
                    g[y][x] = "#" if i in (0, 4) else "y" if (i == 3 or (y % 6 == 0)) else "Y"
    return ["".join(r) for r in g]


# The beard as locks placed by hand back to front: (root, tip, half-width), fanning from under the moustache and
# hanging over the robe to the frame's foot, widths and lengths varied so it doesn't rule into stripes; lit on the
# near side, the shade side's rim in the beard's shade. The far side and the foot are a step darker after.
LOCK_TONES = {"lit": "W", "shade": "w", "rib": "m", "edge": "w", "ink": "m"}
LOCKS = [((12, 36), (6, 58), 3.6), ((36, 36), (42, 57), 3.4), ((15, 39), (10, 64), 4.2),
         ((33, 39), (37, 65), 3.8), ((19, 40), (16, 69), 4.6), ((29, 40), (31, 68), 4.2),
         ((24, 41), (23, 70), 4.0), ((21, 45), (20, 63), 2.4), ((27, 45), (28, 62), 2.2),
         ((17, 50), (14, 63), 2.0), ((32, 50), (35, 62), 1.8)]


def beard(g):
    for r_, t_, w_ in LOCKS:
        g = P.leaf(g, r_, t_, w_, LOCK_TONES, bulge=0.3)
    rows = [list(r) for r in g]
    for y in range(36, 64):
        for x in range(48):
            if rows[y][x] == "W" and (x > 30 or y > 56 or (x + y) % 7 == 0):
                rows[y][x] = "w"
            elif rows[y][x] == "w" and (x > 34 or y > 59) and (x + y) % 2 == 0:
                rows[y][x] = "m"
            if rows[y][x] in "Ww" and (x * 7 + y * 13) % 11 == 0:
                rows[y][x] = "m" if rows[y][x] == "w" else "w"  # strand ends breaking the locks
    return ["".join(r) for r in rows]


def weave(g):
    """The hood's cloth: single dabs of the next tone up or down, so the bands aren't flat fields."""
    rows = [list(r) for r in g]
    for y in range(64):
        for x in range(48):
            k = rows[y][x]
            h = (x * 5 + y * 3) % 13
            if k == "v" and h == 0:
                rows[y][x] = "V" if x < 24 else "P"
            elif k == "P" and h == 6:
                rows[y][x] = "v" if x < 20 else "p"
            elif k == "V" and h == 9:
                rows[y][x] = "v"
    return ["".join(r) for r in rows]


# ---------------------------------------------------------------- stamps ('.' keeps the base)
# bushy white brows, tufted and overhanging at the outer ends
BROW_L = P.stamp("""
...WWWWWWWW..
.WWWWwWWWWWW.
WWwWWwwmwWWWW
WwmwmW..mwWW.
Wm.m.......m.
""")
BROW_R = P.stamp("""
..WWWWWWW...
.WWWWWwWWWW.
WWWWwmwwWwWW
.WWm..WmwmwW
.m.......m.m
""")
# small, kind old eyes, crinkled at the corners under the brows
EYE_L = P.stamp("""
m.######.
.#WppWp#m
m.#ppp#..
.m..m..m.
""")
EYE_R = P.stamp("""
.######.m
m#pWppW#.
..#ppp#.m
.m..m..m.
""")
EYE_L_CLOSED = P.stamp("""
m........
.sSSSSSsm
m.#####..
.m..m..m.
""")
EYE_R_CLOSED = P.stamp("""
........m
msSSSSSs.
..#####.m
.m..m..m.
""")
# the big ruddy gnome's nose, a round bulb lit on the near side
NOSE = P.stamp("""
....mSSm.....
....SSSzm....
...mSSSszm...
...SSSSszzm..
..mSSSSszzem.
.mSSWWSszzeem
mSSSWWSszzeem
mSSSSSszzeeem
mxSSSsszzeee#
.mxxsszzzee#.
..mmzzeeeem..
....mmmmmm...
""")
# the moustache: two white wings drooping out over the beard, a gap in the middle for the mouth
MOUSTACHE = P.stamp("""
.......wWWWm.wWWWw.......
.....wWWWWWwmwWWWWWw.....
...wWWWwWWWm..mWWwWWWw...
.mwWWWwmwWm#...#mWwmwWWm.
mwWWwm..mm.......mm..mWwm
.mwm...................mm
""")
MOUTH = P.stamp("""
.#####.
.mppppm
""")
MOUTH_TALK = P.stamp("""
.#######.
#WWWWWWW#
#ppeeepp#
.#ppppp#.
..#####..
""")
# the raven on his shoulder, from his staff: a black bird with a violet sheen, a white eye and a gold beak, looking
# toward the text box
RAVEN = P.stamp("""
.....####....
....#pppp#...
...#pVpppp##.
...#pWpppYYY#
...#ppppp##..
..#pVpppp#...
.#pVVpppp#...
#pVpppppp#...
#ppVppppp#...
#pppVpppp#...
.#pppppp#....
..#pppp#.....
...#pp#......
""")
# the face's planes by hand: the brow ridge's shade, the cheeks' warmth, the far cheek's shade
SHADE = {29: [(11, "x.x.x"), (33, "zz")], 30: [(10, ".x.x.x"), (33, "zze")], 31: [(11, "x.x.x"), (32, "zzz")],
         32: [(12, "x.x"), (32, "zz")], 26: [(34, "z")], 27: [(34, "zz")], 28: [(34, "z")]}
WRINKLES = {14: [(15, "mmmm"), (22, "mmmmm"), (30, "mmm")], 15: [(15, "SSS"), (22, "SSSS"), (30, "SS")],
            17: [(17, "mmm"), (27, "mmm")], 18: [(18, "SS"), (27, "SS")]}

POS = {"brow_l": (9, 18), "brow_r": (27, 18), "eye_l": (12, 23), "eye_r": (27, 23), "nose": (18, 24),
       "moustache": (12, 35), "mouth": (21, 40), "mouth_talk": (20, 39), "raven": (35, 38)}

BASE = weave(masses())


def compose(expr="neutral"):
    g = P.patch(P.patch(BASE, SHADE), WRINKLES)
    g = beard(g)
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
    g = P.paste(g, MOUSTACHE, *POS["moustache"])
    g = P.paste(g, RAVEN, *POS["raven"])
    return g


EXPRS = K.EXPRS
frames, images, main = K.bind(globals())

if __name__ == "__main__":
    K.cli(globals())
