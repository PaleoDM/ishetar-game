"""Vessan's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I vessan.py                 # writes out/vessan-portrait.png (neutral, talking, eyes closed)
    python3 -I vessan.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Kazin: a frontal head with long hair parted in
the middle and falling straight down both sides of a narrow face to the frame's foot. Everything that makes
the character is repainted; see README.md for the record. Rules: planning/design/portrait-grammar.md.

The crown is typed by hand; the long hair is placeholders (A near side, Z far side) filled from hand-typed
lock profiles that sway a pixel as they fall. Keys x, z and w are hand-placed dither (pgrid.dither).
His humanoid form; the elk of his second phase is not drawn.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Vessan"
KEY = "vessan-night"
BASE_SHEET, BASE_MIRROR = "kazin", False
REFS = [
    ("character art (read-only)", os.path.join(K.ARCHIVE, "Monster Portraits", "Vessan Portrait.png"), ("h", 256)),
    ("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-vessan-map.png"), ("k", 4)),
]
LINES = ["Visitors. How tiresome.", "I only wanted the child."]

# 15 colours on the Genesis grid, after the map sprite (dead pale-blue skin, dark blue-black hair, eyes of
# light, a charcoal robe, tarnished gold). Shared tones: the hair's dark is the robe's deepest fold; the
# robe's dark is the backdrop's lower band; the glow is the eyes' rim and the light in his open mouth.
PAL = {
    "#": 0x000024,  # ink, a navy black
    "h": 0x242448,  # hair dark, the robe's deepest
    "H": 0x48486C,  # hair
    "J": 0x6C6C90,  # hair sheen
    "Q": 0xB4D8FC,  # skin light
    "S": 0x90B4D8,  # skin, a dead pale blue
    "s": 0x6C90B4,  # skin shadow
    "e": 0x486C90,  # the hollows: sockets, temples, cheeks
    "E": 0xFCFCFC,  # his eyes of light
    "L": 0x90D8FC,  # the glow
    "Y": 0xB49048,  # tarnished gold: the broken halo, the collar
    "y": 0x6C6C48,  # tarnish and rot
    "R": 0x6C6C6C,  # robe, charcoal
    "r": 0x484848,  # robe shadow, backdrop low
    "g": 0x486C6C,  # the shrine's murk
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "w": ("Q", "S"), "v": ("H", "J"), "u": ("h", "H")}
BACKDROP = P.backdrop([(0, "g"), (12, "r")])

CROWN = P.grid("""
 0 ....... # hHJHhHJJHhHJHhh e hHHhHHJHhHHhHHhh # .......
 1 ...... # hHJJHhHJJHhHJJHh e hhHHhHHJHhHHhHHhh # ......
 2 ..... # hHJJHhJJJHhHJJHhh e hhHHhHHJHhHHhHHhhh # .....
 3 .... # hHJJHhHJJJHhHJJHhh e hhHHhHHJHHhHHhHHhhh # ....
 4 .... # HJJHhHJJJHhHJJHhHh e hHHhHHJHhHHhHHhHhhh # ....
 5 ... # hHJHhHJJHhHJJHhHJhh e hhHhHHJHhHHhHHhHHhhh # ...
 6 ... # HHhHHJHhHHJHhHHHhhh e hhHHhHHhHHhHHhHHhhhh # ...
 7 .. # hHHhHHhHHhHHhHHhhhhh e hhhHHhHHhHHhHHhHHhhhh # ..
""", h=8)
LOWER = P.grid("""
 8 .. AAAAAAAAAAAAAAAAAA ewSSSsse ZZZZZZZZZZZZZZZZZZ ..
 9 .. AAAAAAAAAAAAAAAAA ewSSSSssse ZZZZZZZZZZZZZZZZZ ..
10 .. AAAAAAAAAAAAAAA esQwSSSSSSxsse ZZZZZZZZZZZZZZZ ..
11 .. AAAAAAAAAAAAAA esQwwSSSSSSxxsse ZZZZZZZZZZZZZZ ..
12 .. AAAAAAAAAAAAA esQQwSSSSSSSxxssze ZZZZZZZZZZZZZ ..
13 .. AAAAAAAAAAAA esQQwwSSSSSSSxxsszze ZZZZZZZZZZZZ ..
14 .. AAAAAAAAAAA esQQwwSSSSSSSSSxxsszze ZZZZZZZZZZZ ..
15 .. AAAAAAAAAAA esQQwwSSSSSSSSSxxsszze ZZZZZZZZZZZ ..
16 .. AAAAAAAAAAA esQQwwSSSSSSSSSxxsszze ZZZZZZZZZZZ ..
17 AAAAAAAAAAAAA esQQwwSSSSSSSSSxxsszze ZZZZZZZZZZZZZ
18 AAAAAAAAAAAAA esQQwwSSSSSSSSSxxsszze ZZZZZZZZZZZZZ
19 AAAAAAAAAAAAA esQQwwSSSSSSSSSxxsszze ZZZZZZZZZZZZZ
20 AAAAAAAAAAAAA esQQwwSSSSSSSSSxxsszze ZZZZZZZZZZZZZ
21 AAAAAAAAAAAAA esQQwwSSSSSSSSSxxsszze ZZZZZZZZZZZZZ
22 AAA#AAAAAAAAA zsSSSSSSSSSSSSSSxxsszz ZZZZZZZZZ#ZZZ
23 AAA#S#AAAAAAA zsSSSSSSSSSSSSSSxxsszz ZZZZZZZ#s#ZZZ
24 AAAA#Ss#AAAAA zsSSSSSSSSSSSSSSxxsszz ZZZZZ#ss#ZZZZ
25 AAAA#SSs#AAAA zsSSSSSSSSSSSSSSxxsszz ZZZZ#sss#ZZZZ
26 AAAAA#SSs#AAA zsSSSSSSSSSSSSSSxxsszz ZZZ#sss#ZZZZZ
27 AAAAA#SeSs#AA zsSSSSSSSSSSSSSSxxsszz ZZ#sses#ZZZZZ
28 AAAAAA#SeSse# zsSSSSSSSSSSSSSSxxsszz #ezsez#ZZZZZZ
29 AAAAAA#SesSse zsSSSSSSSSSSSSSSxxsszz ezssez#ZZZZZZ
30 AAAAAA#seSsse zsSSSSSSSSSSSSSSxxsszz essezs#ZZZZZZ
31 AAAAAAA#esssz zsSSSSSSSSSSSSSSxxsszz zssse#ZZZZZZZ
32 AAAAAAA#sszez zsSSSSSSSSSSSSSSxxsszz zezss#ZZZZZZZ
33 AAAAAAAA##zez zsQwSSSSSSSSSSSxxSsszz zez##ZZZZZZZZ
34 AAAAAAAAAA#ez zsQwSSSSSSSSSSSxxSsszz ze#ZZZZZZZZZZ
35 AAAAAAAAAAAAA zsQwSSSSSSSSSSSxxSsszz ZZZZZZZZZZZZZ
36 AAAAAAAAAAAAA zsSSSSSSSSSSSSSSxxsszz ZZZZZZZZZZZZZ
37 AAAAAAAAAAAAA ezzsSSSSSSSSSSSxsszeez ZZZZZZZZZZZZZ
38 AAAAAAAAAAAAA ezzsSSSSSSSSSSSxsszeez ZZZZZZZZZZZZZ
39 AAAAAAAAAAAAA ezzsSSSSSSSSSSSxsszeez ZZZZZZZZZZZZZ
40 AAAAAAAAAAAAA ezzsSSSSSSSSSSSxsszeez ZZZZZZZZZZZZZ
41 AAAAAAAAAAAAA # ezzsSSSSSSSSSSxszeez # ZZZZZZZZZZZZZ
42 AAAAAAAAAAAAA # ezzsSSSSSSSSSSxszeez # ZZZZZZZZZZZZZ
43 AAAAAAAAAAAAAA # ezzsSSSSSSSSxsszee # ZZZZZZZZZZZZZZ
44 AAAAAAAAAAAAAA # ezzsSSSSSSSSxsszee # ZZZZZZZZZZZZZZ
45 AAAAAAAAAAAAAAA # ezsSSSSSSSSxszee # ZZZZZZZZZZZZZZZ
46 AAAAAAAAAAAAAAA # ezsSSSSSSSSxszee # ZZZZZZZZZZZZZZZ
47 AAAAAAAAAAAAAAAA # ezsSSSSSSxszee # ZZZZZZZZZZZZZZZZ
48 AAAAAAAAAAAAAAAA # ezsSSSSSSxszee # ZZZZZZZZZZZZZZZZ
49 AAAAAAAAAAAAAAAAA # esSSwwSSxsze # ZZZZZZZZZZZZZZZZZ
50 AAAAAAAAAAAAAAAAA # esSSwwSSxsze # ZZZZZZZZZZZZZZZZZ
51 AAAAAAAAAAAAAAAAAA # esSwwSxsze # ZZZZZZZZZZZZZZZZZZ
52 AAAAAAAAAAAAAAAAAAA # esSSxsze # ZZZZZZZZZZZZZZZZZZZ
53 AAAAAAAAAAAAAAAAAAAA # ezssze # ZZZZZZZZZZZZZZZZZZZZ
54 AAAAAAAAAAAAAAAAAAAA ######## ZZZZZZZZZZZZZZZZZZZZ
55 AAAAAAAAAAAAAAAAAAA eezzeezzee ZZZZZZZZZZZZZZZZZZZ
56 AAAAAAAAAAAAA # YyYYyYYyYYyYYyYYyYYy # ZZZZZZZZZZZZZ
57 AAAAAAAAAAAA # yYYyYYYyYYYyYYYyYYyYYy # ZZZZZZZZZZZZ
58 AAAAAAAAAAAA # yy#y##yy#y###yy#y##y#y # ZZZZZZZZZZZZ
59 AAAAAAAAAAA # hrRRrRRrRRyRRrRRrRRrrRrh ZZZZZZZZZZZZ
60 AAAAAAAAAAA # hrRrRRryRRrRrrRRrRyRrrRh ZZZZZZZZZZZZ
61 AAAAAAAAAA # hrrRrRRrRyRrRrrRRrRRryRrh ZZZZZZZZZZZZ
62 AAAAAAAAAA # hrRRrRrRRyyRrRrRRrRrrRRrh ZZZZZZZZZZZZ
63 AAAAAAAAA # hrRrRRrRRryRrRRrRRrRryRrrh ZZZZZZZZZZZZ
""", h=56)
# Long straight hair: hand-typed lock profiles (tones across the locks) swaying a pixel as they fall; the
# near side catches the light, the far side sits in shadow, both darken toward the ends.
WAVE = [0, 0, 0, 1, 1, 1, 0, 0, 0, -1, -1, -1]
NEAR = [(8, "HJvHhHJvHhHHJHhHvJHhHHvHhHJ"), (31, "HhvHhHHhHhHvHhhHHvhhHhHHhhH")]
FAR = [(8, "hHuhHHvHhHhHuhHhHvhHHhuHhhHh"), (31, "hhHuhHHhhuhhHhHuhHhhHuhhHhhh")]


def locks(prof, x0, x1, phase):
    cols = {}
    for x in range(x0, x1 + 1):
        s = ""
        for y in range(8, 64):
            p = [t for y0, t in prof if y >= y0][-1]
            s += p[x - x0 + 2 + WAVE[(y + phase) % len(WAVE)]]
        cols[x] = s
    return cols


BASE = P.fill_cols(P.fill_cols(CROWN + LOWER, "A", locks(NEAR, 0, 22, 0), 8), "Z", locks(FAR, 24, 47, 5), 8)

# ---------------------------------------------------------------- stamps ('.' keeps the base)
# the broken halo behind his head: two arcs of tarnished gold in the top corners, a gap where it cracked
HALO = {0: [(3, "YYy"), (42, "yYY")], 1: [(2, "YY"), (44, "YY")], 2: [(1, "Yy"), (45, "Yy")],
        3: [(1, "y"), (46, "y")], 6: [(0, "Y")], 7: [(0, "Yy")], 8: [(0, "y"), (46, "Y")], 9: [(0, "Y"), (46, "YY")],
        10: [(0, "Y"), (47, "y")], 11: [(1, "y")], 12: [(47, "Y")]}
# brows: thin and high, arched (calm, patient)
BROW_L = P.stamp("""
...hhhh.
.hh....h
h.......
""")
BROW_R = P.stamp("""
.hhhh...
h....hh.
.......h
""")
# eyes of light: a white almond with a pale-blue glow at its rim, no pupil, set in a deep socket
EYE_L = P.stamp("""
..eeeeee..
.ee####ee.
e#LEEEEEL#
eLEEEEEEEL
eLEEEEEEL.
.eLLLLLLe.
..eeeeee..
""")
EYE_R = P.stamp("""
.eeeeee..
ee####ee.
#LEEEEEL#
LEEEEEEEL
.LEEEEELe
.eLLLLLe.
..eeeee..
""")
# eyes closed: the lids in skin, the lash line a downward arc, the light leaking through at its middle
EYE_L_CLOSED = P.stamp("""
..eeeeee..
.essSSsse.
esSSSSSSse
esSSSSSSse
e##sSSs##e
.ee#LL#ee.
..eeeeee..
""")
EYE_R_CLOSED = P.stamp("""
.eeeeee..
essSSsse.
sSSSSSSse
sSSSSSSse
##sSSs##e
ee#LL#ee.
.eeeeee..
""")
# a long thin nose, lit on the near side, the nostrils in ink
NOSE = P.stamp("""
.Se.
.Se.
.Se.
.Se.
.Sse
.Sse
.Qse
sQSe
eSse
.#e#
..e.
""")
# a thin mouth with the corners lifted a pixel: patient, and wrong
MOUTH = P.stamp("""
e......e
.e####e.
..ssss..
""")
# talking: teeth, and the same light in his mouth as in his eyes
MOUTH_TALK = P.stamp("""
e......e
.######.
.#EEEE#.
.#LLLL#.
..####..
..ssss..
""")
# rot on the robe and a crack across the far cheek
# the gaunt face, modelled by hand: hollow temples, lit cheekbones, sunken cheeks, the lines from the nose
# to the mouth's corners
SHADE = {y: [(13, "ezz"), (32, "zze")] for y in range(17, 31)}
SHADE.update({32: [(15, "QQw"), (29, "xS")], 33: [(15, "Qw"), (29, "x")], 31: [(16, "w")]})
for _y in range(37, 41):
    SHADE[_y] = [(14, "zez"), (31, "zez")]
SHADE.update({41: [(15, "zez"), (20, "e"), (27, "e"), (30, "zez")], 42: [(15, "zez"), (20, "e"), (27, "e"), (30, "zez")],
              43: [(16, "ez"), (19, "e"), (28, "e"), (30, "ze")], 44: [(16, "ez"), (30, "ze")],
              45: [(17, "ez"), (29, "ze")], 46: [(17, "ez"), (29, "ze")], 40: [(14, "zez"), (21, "e"), (26, "e"), (31, "zez")]})
ROT = {60: [(20, "y")], 61: [(27, "yy")], 62: [(15, "y")], 37: [(31, "e")], 38: [(30, "e")], 39: [(30, "ze")]}

POS = {"brow_l": (13, 21), "brow_r": (26, 21), "eye_l": (12, 24), "eye_r": (25, 24), "nose": (22, 28),
       "mouth": (20, 44)}


def compose(expr="neutral"):
    g = P.patch(P.patch(P.patch(BASE, SHADE), HALO), ROT)
    g = P.paste(g, BROW_L, *POS["brow_l"])
    g = P.paste(g, BROW_R, *POS["brow_r"])
    if expr == "closed":
        g = P.paste(g, EYE_L_CLOSED, *POS["eye_l"])
        g = P.paste(g, EYE_R_CLOSED, *POS["eye_r"])
    else:
        g = P.paste(g, EYE_L, *POS["eye_l"])
        g = P.paste(g, EYE_R, *POS["eye_r"])
    g = P.paste(g, NOSE, *POS["nose"])
    g = P.paste(g, MOUTH_TALK if expr == "talking" else MOUTH, *POS["mouth"])
    return g


EXPRS = K.EXPRS
frames, images, main = K.bind(globals())

if __name__ == "__main__":
    K.cli(globals())
