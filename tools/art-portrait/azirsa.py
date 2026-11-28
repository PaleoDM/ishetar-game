"""Azirsa's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I azirsa.py                 # writes out/azirsa-portrait.png (neutral, talking, eyes closed)
    python3 -I azirsa.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Taya: a wide hat whose brim sweeps across the
top of the frame, long hair falling down both sides to the frame's foot, and the face set low under it
with the chin at row 56. Everything that makes the character is repainted; see README.md for the record.
Rules: planning/design/portrait-grammar.md.

Azirsa is the coven's host in her glamour, leading the sun salutation on the Lily's lawn: radiant, warm,
and hungry underneath. The hat and face are laid from span tables and modelled by hand; the hair is
strands from a hand-typed profile with a sway, darkening toward the face; the backdrop is the sun's rays.
Keys x, z, w, m and t are hand-placed dither (pgrid.dither).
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
NAME = "Azirsa"
KEY = "azirsa"
SHEET_KEY = "npc-azirsa"
BASE_SHEET, BASE_MIRROR = "taya", False
REFS = []
LINES = ["Join us! Face the sun.", "Breathe in, breathe out."]

# 15 colours on the Genesis grid, after the stand-in palette (sun-gold robe and hair, warm skin, cream and
# white trim). Shared tones: the hair's gold is the robe, the hat's band and the sun brooch; the hair's
# dark is the skin's line and the robe's folds; the cream is the hat, the eye whites and the sun's rays;
# the lawn's green is her irises (the hag shows there first); the rose is her lips and the hat's flower.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "W": 0xFCFCD8,  # cream-white: the hat's light, eye whites, catchlights, the rays
    "w": 0xD8D8B4,  # the hat, cream
    "v": 0x90906C,  # the hat's deep shade
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin
    "e": 0xD8906C,  # skin shadow
    "G": 0xFCD848,  # gold: hair light, robe, the band, the brooch
    "g": 0xD89024,  # gold mid
    "d": 0x904800,  # gold dark: strand lines, the skin's line, the robe's folds
    "R": 0xD84848,  # rose: lips, the hat's flower
    "L": 0x48B448,  # the lawn's green: leaves, her irises
    "B": 0xB4D8FC,  # the morning sky
    "b": 0x6C90D8,  # the sky's deeper band
    "Y": 0xFCFC90,  # the glow round her, the rays' warm edge
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "m": ("R", "s"), "t": ("w", "v"), "u": ("G", "g")}


def rays():
    """The sun behind her, up in the top-left: rays in wedges of white and warm glow over the sky, a deeper
    band of sky lower down."""
    out = []
    for y in range(64):
        row = ""
        for x in range(48):
            a = math.atan2(y + 6, x + 6)
            r = math.hypot(x + 6, y + 6)
            if r < 14:
                k = "W" if r < 10 else "Y"
            elif int(a * 14) % 2 == 0 and r < 46:
                k = "Y" if r > 30 else "W"
            else:
                k = "B" if y < 40 else "b"
            row += k
        out.append(row)
    return out


BACKDROP = rays()

SPANS = {20: (16, 35), 21: (14, 36)}
SPANS.update({y: (13, 37) for y in range(22, 45)})
SPANS.update({45: (14, 37), 46: (14, 36), 47: (15, 36), 48: (15, 35), 49: (16, 35), 50: (17, 34),
              51: (18, 33), 52: (19, 32), 53: (20, 31), 54: (21, 30), 55: (23, 28)})
TERM = 29


def brim(x, y):
    """Inside the brim's ellipse: centre (27, 15), tilted down to the right."""
    c, s_ = math.cos(0.2), math.sin(0.2)
    dx, dy = x - 27, y - 15
    u, v = dx * c + dy * s_, -dx * s_ + dy * c
    return (u / 27.0) ** 2 + (v / 7.5) ** 2, v


def masses():
    g = [["."] * 48 for _ in range(64)]
    # long gold hair down both sides from under the brim
    for y in range(12, 64):
        for x in range(0, 15 - max(0, y - 56)):
            g[y][x] = "A"
        for x in range(35 + max(0, y - 58), 48):
            g[y][x] = "A"
    for y, (xl, xr) in SPANS.items():
        for x in range(xl, xr + 1):
            if x == xl:
                k = "d"
            elif x == xr:
                k = "#" if y > 40 else "d"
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
    for y in range(54, 61):
        for x in range(21, 30):
            if g[y][x] in ".A":
                g[y][x] = "#" if x in (21, 29) else "e" if y < 57 or x > 26 else "s"
    # the robe: sun-gold shoulders, a cream collar round a scooped neckline
    for y in range(56, 64):
        for x in range(48):
            d = abs(x - 25)
            if d <= 2 + (y - 56) // 2 and y < 60:
                continue
            if d <= 6 + (y - 56):
                g[y][x] = "N"
            elif d <= 12 + (y - 56) * 3:
                g[y][x] = "O"
    return ["".join(r) for r in g]


def hat(rows):
    """A wide cream sun hat: the brim's top surface lit on the near side with straw-weave dabs, its far
    side and its lower edge in shade, a crown with a gold band, the brim's shadow across the brow."""
    g = [list(r) for r in rows]
    for y in range(0, 26):
        for x in range(48):
            e, v = brim(x, y)
            hw = [6, 8, 9, 10, 10, 11, 11, 11][min(7, y - 4)] if y >= 4 else -1
            in_crown = 4 <= y <= 11 and abs(x - 28) <= hw
            if e > 1.0 and not in_crown:
                continue
            if in_crown and (e > 0.55 or v < -2):
                if y in (9, 10):
                    k = "G" if (x + y) % 4 else "g"
                elif y == 11:
                    k = "d"
                else:
                    k = "W" if x < 24 and (x + y) % 3 == 0 else "v" if x > 35 else "w"
                if abs(x - 28) == hw or y == 4:
                    k = "#"
            else:
                if e > 0.86:
                    k = "#" if v > 0 or x > 40 else "v"
                elif v > 4.6:
                    k = "v"
                elif v > 3.2:
                    k = "t"
                else:
                    weave = (x * 3 + y * 2) % 7
                    k = "W" if weave == 0 and x < 30 else "v" if weave == 3 and x > 30 else "t" if x > 38 else "w"
            g[y][x] = k
    return ["".join(r) for r in g]


PROFILE = "GgdGGgGdgGGgdgGGdgGgGdGGgdgG"
DARKER = {"G": "g", "g": "d", "d": "d", "u": "g"}
SWAY = [0, 0, 1, 1, 1, 0, 0, -1, -1, -1]


def hair(rows):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch != "A":
                continue
            t = PROFILE[(x + SWAY[(y + (x > 24) * 5) % len(SWAY)]) % len(PROFILE)]
            if t == "G" and (x + y) % 4 == 0 and x < 24:
                t = "Y"
            lvl = 0
            if y in SPANS:
                xl, xr = SPANS[y]
                dface = xl - x if x < xl else x - xr
                lvl += 2 if dface <= 1 else 1 if dface <= 3 else 0
            if y < 22:
                lvl += 1  # under the brim
            if x > 40:
                lvl += 1
            for _ in range(lvl):
                t = DARKER.get(t, t)
            if t == "Y" and lvl:
                t = "G"
            r[x] = t
    return ["".join(r) for r in g]


def robe(rows):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == "N":
                r[x] = "W" if x < 26 else "w"
            elif ch == "O":
                f = (x * 3 + y * 5) % 8
                r[x] = "d" if f == 0 or x > 40 else "g" if x > 32 or f == 4 else "G"
    return ["".join(r) for r in g]


# ---------------------------------------------------------------- stamps ('.' keeps the base)
# the hat's flower and the sun brooch on the band, near side
FLOWER = P.stamp("""
.#RR#..
#RWRR#.
#RRRRd#
.#RRd#L
..##LL#
....#..
""")
SUN = P.stamp("""
..G..
.GWG.
GWGGd
.Gdd.
..d..
""")
# soft arched brows, warm and lifted
BROW_L = P.stamp("""
..dddd..
dd....d.
""")
BROW_R = P.stamp("""
.ddd..
d...dd
""")
# bright wide eyes, green irises with the catchlight on the upper left, a full lash, a flick at the outer
# corner
EYE_L = P.stamp("""
#.........
.#######..
#W######d.
.WLW#LLW#.
.WLLLLLW..
..eLLLe...
...eee....
""")
EYE_R = P.stamp("""
........
.######.
d######W
#WL#LWW.
.WLLLW..
..eLe...
...e....
""")
# serene, breathing: the closed eyes are happy arcs curving up like the smile
EYE_L_CLOSED = P.stamp("""
#.........
.eeeeee...
esSSSSse..
sS####Ss..
s#SSSS#s..
.sSSSSs...
...eee....
""")
EYE_R_CLOSED = P.stamp("""
........
.eeeee..
esSSSse.
sS###Ss.
#SSSSS#.
.sSSSs..
...e....
""")
NOSE = P.stamp("""
.Se..
.Se..
.Sse.
.SSe.
.SSse
SWSse
eSSed
.ddd.
""")
# the host's smile: wide, a shade too wide
MOUTH = P.stamp("""
d..........d
.d########d.
..eRRRRRRe..
...eeeeee...
""")
MOUTH_TALK = P.stamp("""
d..........d
.d########d.
.#WWWWWWWW#.
..#RRRRRR#..
...eeeeee...
""")
SHADE = {20: [(16, "ezzzzzzzzzzzzzzzzzzz")], 21: [(14, "ezzzzzzzzzzzzzzzzzzzzze")],
         22: [(14, "zxzxzxzxzxzxzxzxz"), (34, "ee")], 23: [(14, "x"), (34, "zz")],
         38: [(16, "mm"), (32, "z")], 39: [(15, "xmmx"), (32, "mz")], 40: [(16, "x"), (32, "zz")],
         41: [(32, "zz")], 42: [(16, "x"), (31, "zzz")], 47: [(31, "zz")], 48: [(30, "zzz")],
         49: [(17, "z"), (29, "zzzz")], 50: [(18, "zz"), (28, "zzzz")], 51: [(19, "zzzzzzzzzzzzzz")],
         52: [(20, "zzzzzzzzzzzz")], 53: [(21, "zzzzzzzzzz")]}

POS = {"flower": (14, 6), "sun": (21, 7), "brow_l": (16, 29), "brow_r": (30, 28), "eye_l": (15, 30),
       "eye_r": (30, 30), "nose": (24, 35), "mouth": (18, 44), "pendant": (23, 58)}

BASE = robe(hat(hair(masses())))


def compose(expr="neutral"):
    g = P.patch(BASE, SHADE)
    g = P.paste(g, FLOWER, *POS["flower"])
    g = P.paste(g, SUN, *POS["sun"])
    g = P.paste(g, SUN, *POS["pendant"])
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
