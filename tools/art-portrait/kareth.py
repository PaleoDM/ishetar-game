"""Kareth Varn's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I kareth.py                 # writes out/kareth-portrait.png (neutral, talking, eyes closed)
    python3 -I kareth.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Chaz: a long, narrow face turned toward the text
box between two curtains of long hair parted in the middle and falling to the frame's foot, a moustache
over the chin. Everything that makes the character is repainted; see README.md for the record. Rules:
planning/design/portrait-grammar.md.

The hair is strands: each pixel's strand is set by where it leaves the parting (radiating over the skull,
then falling straight), and its tone comes from a hand-typed strand profile with a sway as it falls,
darker on the far side. The face is laid from a contour table (one span per row, lit on the near side,
the terminator by the nose) and modelled by hand. Keys x, z, w, q and v are hand-placed dither.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Kareth Varn"
KEY = "kareth"
SHEET_KEY = "npc-kareth"
BASE_SHEET, BASE_MIRROR = "chaz", False
REFS = [("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-kareth-map.png"), ("k", 4))]
LINES = ["I swore an oath that no one", "could break. Not even a queen", "of devils. Come closer."]

# 15 colours on the Genesis grid, after the map sprite (long grey hair gone straw-pale, weathered skin,
# battered steel, the faded crimson gambeson, the oath's gold sigil). Shared tones: the hair's sheen is the
# eye whites, the steel's glint and the scar; the steel's mid is his irises; the skin's shadow is the Red
# Vale's dusk behind him; the gambeson's shade is the backdrop's lower band and his mouth.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "W": 0xFCFCD8,  # hair sheen, eye whites, steel glint, the scar
    "H": 0xD8D8B4,  # hair, straw-grey
    "h": 0x9C9C78,  # hair shade
    "j": 0x5A5A3C,  # hair's darkest: strand lines, brows
    "S": 0xFCD8B4,  # skin light
    "s": 0xD8A880,  # skin, weathered
    "e": 0xB46C48,  # skin shadow, the dusk
    "k": 0x6C3624,  # the hollows' deep line
    "A": 0xD8D8FC,  # steel, light
    "a": 0x9090B4,  # steel, irises
    "d": 0x484868,  # steel, dark
    "R": 0xB42424,  # the gambeson, faded crimson
    "r": 0x6C1212,  # crimson shade, the backdrop low, the mouth
    "Y": 0xFCD848,  # the oath's gold sigil
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "w": ("e", "k"), "q": ("h", "s"), "v": ("H", "W")}
BACKDROP = P.backdrop([(0, "e"), (22, "r")])

# ---- the masses: hair (A), face spans, the neck, the gambeson and the pauldrons
HAIR_OUT = {0: (8, 42), 1: (7, 43), 2: (6, 44), 3: (5, 45), 4: (4, 45), 5: (3, 46), 6: (2, 46), 7: (2, 47),
            8: (1, 47), 9: (1, 47)}
HAIR_OUT.update({y: (0, 47) for y in range(10, 64)})
# the visible face: (xl, xr) per row, the near curtain over the temple and cheek, the far one at the side
SPANS = {11: (19, 33), 12: (17, 35), 13: (16, 36), 14: (15, 37), 15: (15, 37), 16: (14, 37)}
SPANS.update({y: (14, 38) for y in range(17, 33)})
SPANS.update({33: (15, 38), 34: (15, 38), 35: (16, 37), 36: (16, 37), 37: (17, 37), 38: (17, 36),
              39: (18, 36), 40: (18, 35), 41: (19, 35), 42: (20, 34), 43: (21, 34), 44: (22, 33),
              45: (23, 32), 46: (24, 31)})
TERM = {y: 30 if y < 22 else 29 for y in SPANS}
NECK = {y: (22, 31) for y in range(46, 53)}


def masses():
    g = [["."] * 48 for _ in range(64)]
    for y, (a, b) in HAIR_OUT.items():
        for x in range(a, b + 1):
            g[y][x] = "A"
    for y, (a, b) in NECK.items():
        for x in range(a, b + 1):
            g[y][x] = "#" if x in (a, b) else "e" if x < a + 2 or x > b - 4 else "s" if x < b - 6 else "z"
    for y, (xl, xr) in SPANS.items():
        t = TERM[y]
        for x in range(xl, xr + 1):
            if x == xl:
                k = "k"
            elif x == xr:
                k = "#" if y > 36 else "k"
            elif x == xl + 1:
                k = "s"
            elif x < t:
                k = "S"
            elif x < t + 2:
                k = "x"
            elif x < t + 4:
                k = "s"
            elif x < xr - 2:
                k = "z"
            else:
                k = "e"
            g[y][x] = k
    # the gambeson: a crimson collar round the neck, a V opening, quilted
    for y in range(51, 64):
        for x in range(12, 40):
            if g[y][x] == "A" or g[y][x] == "." or y > 52:
                g[y][x] = "C"
    # the pauldrons at the corners, over the hair's ends
    for y in range(50, 64):
        for x in range(0, min(14, 4 + (y - 50))):
            g[y][x] = "M"
        for x in range(48 - min(12, 3 + (y - 50)), 48):
            g[y][x] = "M"
    return ["".join(r) for r in g]


# Strands: a hand-typed profile of tones across the strands (W sheen, H, h, j the lines), read at the
# strand's index; over the skull the strands radiate from the parting, then fall straight with a sway.
PROFILE = "HhjHHWHhjhHHhjHWHhhjHHhjjHWHHhjhHhjHHWhjHhHhjHWHhjhHHhjHWHhhjHHhjjHWHHhjhHhjHHWhjHh"
FAR = {"W": "H", "H": "h", "h": "h", "j": "j"}
DARKER = {"W": "H", "H": "h", "h": "j", "j": "j"}
SWAY = [0, 0, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0]
PART = 26


def hair(rows):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch != "A":
                continue
            u = (x - PART) * 20.0 / (min(y, 14) + 6)
            if y >= 14:
                u += SWAY[(y + (x < PART) * 4) % len(SWAY)]
            t = PROFILE[int(round(u)) % len(PROFILE)]
            far = x >= PART
            if far:
                t = FAR[t]
            elif t == "H" and 2 <= y <= 7 and (x + y) % 3 == 0:
                t = "W"
            # locks darken toward the face, toward the back of the head and behind the neck
            lvl = 0
            if y in SPANS:
                xl, xr = SPANS[y]
                dface = xl - x if x < xl else x - xr
                lvl += 2 if dface <= 1 else 1 if dface <= 3 else 0
            elif 9 <= y <= 10 and 16 <= x <= 36:
                lvl += 1
            if y >= 47 and 15 <= x <= 37:
                lvl += 2
            a, b = HAIR_OUT[y]
            if y >= 10 and (x - a <= 1 or b - x <= 1):
                lvl += 1
            for _ in range(lvl):
                t = DARKER[t]
            if x == PART and y < 12:
                t = "k" if y < 11 else "j"
            if y >= 40 and x in (0, 1, 46, 47) and (y + x) % 3 == 0:
                t = "."  # lank ends: the backdrop shows between strands at the edges
            r[x] = t
    return ["".join(r) for r in g]


def cloth(rows):
    """The gambeson (C): crimson, quilted in diamonds; the pauldrons (M): steel lames with a dark rim, a lit
    top edge and dents."""
    g = [list(r) for r in rows]
    cm = {(x, y) for y, r in enumerate(g) for x, ch in enumerate(r) if ch == "C"}
    mm = {(x, y) for y, r in enumerate(g) for x, ch in enumerate(r) if ch == "M"}
    for (x, y) in cm:
        rim = any((x + dx, y + dy) not in cm and 0 <= x + dx < 48 and 0 <= y + dy < 64 and
                  g[y + dy][x + dx] not in "#" for dx, dy in ((1, 0), (-1, 0), (0, -1)))
        quilt = (x + y) % 6 == 0 or (x - y) % 6 == 0
        g[y][x] = "#" if rim else "r" if quilt or x > 33 else "R"
    for (x, y) in mm:
        rim = any((x + dx, y + dy) not in mm and 0 <= x + dx < 48 and 0 <= y + dy < 64
                  for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        lame = (y - 50 + (x > 24) * 2) % 4
        far = x > 24
        if rim:
            k = "#"
        elif lame == 3:
            k = "#" if far else "d"
        elif lame == 0:
            k = "a" if far else ("W" if (x + y) % 5 == 0 else "A")
        else:
            k = "d" if far else ("d" if (x * 3 + y) % 7 == 0 else "a")
        g[y][x] = k
    return ["".join(r) for r in g]


# ---------------------------------------------------------------- stamps ('.' keeps the base)
# heavy level brows in the hair's darkest, grey above, the inner ends drawn down a pixel
BROW_L = P.stamp("""
.hhHHHh...
jjjjjjjjj.
....hjjjjj
""")
BROW_R = P.stamp("""
..hHHh.
jjjjjjj
jjjjh..
""")
# deep-set weary eyes: the socket's shadow above, a heavy lid, steel-blue irises with the catchlight on the
# upper left, bags beneath
EYE_L = P.stamp("""
.zzwwwwz..
zw######w.
k###WaW###
.WWa##aWWk
.ezWaaWzek
..zkkkkze.
...zzzzz..
""")
EYE_R = P.stamp("""
.zwwwwz.
w######w
###aW###
#Wa##aW.
eWaaWze.
.zkkkze.
..zzzz..
""")
EYE_L_CLOSED = P.stamp("""
.zzwwwwz..
zwsssssw..
kssSSSsse.
.e#ssss#ek
..ek##kee.
..zkkkkze.
...zzzzz..
""")
EYE_R_CLOSED = P.stamp("""
.zwwwwz.
wssssssw
sSSSSsse
#sss#se.
e#kk#ze.
.zkkkze.
..zzzz..
""")
# a long straight nose, the bridge lit on the near side, a little hooked at the tip
NOSE = P.stamp("""
.Se...
.Se...
.Sse..
.Sse..
.SSe..
.SSe..
.SSse.
.SSse.
SSSse.
SWSSse
SWSSek
eSSekk
.kek#.
""")
# a grizzled grey moustache drooping over a short beard on the jaw
MOUSTACHE = P.stamp("""
...hHHHhjhHHh....
.hHHWHhjjjhHHHh..
hHWHHhj###jhHHHh.
hHhjh#.....#hjHh.
hj.j.........j.h.
""")
MOUTH = P.stamp("""
e###e
.eSe.
""")
MOUTH_TALK = P.stamp("""
k#####k
#WWWWW#
#rrrrr#
.#rrr#.
..eee..
""")
# the oath's gold sigil on the gambeson: a small sun over a bar
SIGIL = P.stamp("""
.Y.Y.
..Y..
YYWYY
..Y..
.Y.Y.
""")
# the face's planes by hand: the brow's shadow, the sockets, the cheekbone lit over a hollow cheek, the
# far cheek in shade, the jaw's grizzle (q), lines from the nose to the mouth, a scar on the far cheek
SHADE = {16: [(15, "e"), (20, "zz"), (31, "z")], 17: [(15, "e")], 18: [(15, "e")],
         30: [(16, "xSSSx"), (32, "zz")], 31: [(16, "zxxSSx"), (31, "zze")], 32: [(16, "zzzzz"), (31, "zzee")],
         33: [(16, "ezzzz"), (24, "k"), (31, "zee")], 34: [(17, "eezz"), (23, "k"), (31, "ze")],
         35: [(17, "eez"), (23, "k")], 36: [(18, "eq"), (22, "k")], 37: [(18, "qqq"), (33, "qq")],
         38: [(18, "qqqq"), (33, "qqq")], 39: [(19, "qqqqq"), (32, "qqqq")], 40: [(19, "qqqqqqqqqqqqqqqq")],
         41: [(20, "qqqqqqqqqqqqqqq")], 42: [(21, "qqqqqqqqqqqqq")], 43: [(22, "qqqqqqqqqqqq")],
         44: [(23, "qqqqqqqqqq")], 45: [(24, "qqqqqqqq")], 24: [(35, "W")], 25: [(35, "W")], 26: [(34, "W")],
         27: [(34, "We")], 28: [(33, "W")],
         47: [(23, "kkwwwwkk")], 48: [(23, "eezzzeek")], 49: [(23, "sezsezek")], 50: [(23, "sezsezek")],
         51: [(23, "szesezze")], 52: [(23, "zesszeze")]}
# a strand or two across the brow from the parting
STRANDS = {11: [(24, "j")], 12: [(23, "h"), (28, "h")], 13: [(22, "hj"), (29, "h")], 14: [(21, "Hh"), (30, "j")],
           15: [(20, "h")], 16: [(19, "j")]}

POS = {"brow_l": (15, 20), "brow_r": (30, 20), "eye_l": (15, 22), "eye_r": (30, 22), "nose": (25, 24),
       "moustache": (18, 36), "mouth": (24, 39), "mouth_talk": (23, 39), "sigil": (24, 56)}

BASE = cloth(hair(masses()))


def compose(expr="neutral"):
    g = P.patch(P.patch(BASE, SHADE), STRANDS)
    g = P.paste(g, SIGIL, *POS["sigil"])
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
    return g


EXPRS = K.EXPRS
frames, images, main = K.bind(globals())

if __name__ == "__main__":
    K.cli(globals())
