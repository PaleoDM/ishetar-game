"""Meris's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I meris.py                 # writes out/meris-portrait.png (neutral, talking, eyes closed)
    python3 -I meris.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Sheela: a three-quarter head turned toward the
text box, hair out to the near edge, the near ear at the side, the chin low. Everything that makes the
character is repainted; see README.md for the record. Rules: planning/design/portrait-grammar.md.

The grid is written by hand in groups of eight (spaces are dropped). Keys v, x, z and q are hand-placed
dither (pgrid.dither): a 50% checker of two palette tones.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Meris"
KEY = "meris-night"
BASE_SHEET, BASE_MIRROR = "sheela", False
REFS = [
    ("character art (read-only)", os.path.join(K.ARCHIVE, "Monster Portraits", "Meris Portrait.png"), ("h", 256)),
    ("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-meris-map.png"), ("k", 4)),
]
LINES = ["Four of them left: Dalrick,", "Bran, Jora, Mickell. That was", "days ago. Nobody has come back."]

# 15 colours on the Genesis grid, after the map sprite (brown hair, teal shawl, rust dress, cream
# swaddling). Shared tones: the hair's light is the skin's deep shadow and the dress; the hair's mid is
# the skin's line (brows, lids, nostril); the hair's dark is the iris; white is the eye white, the
# catchlight and the swaddling's light; the shawl's light is the backdrop's lower band.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "h": 0x482400,  # hair dark, strand lines, iris
    "H": 0x904824,  # hair, skin line, the dress's folds
    "I": 0xB46C48,  # hair light, skin deep shadow, the dress (rust)
    "e": 0xD8906C,  # skin shadow
    "s": 0xFCB490,  # skin mid
    "S": 0xFCD8B4,  # skin light
    "r": 0xD86C6C,  # wind-burn on the cheeks, the lips
    "W": 0xFCFCFC,  # eye whites, catchlights, swaddling light
    "w": 0xD8D8B4,  # swaddling shade
    "T": 0x489090,  # shawl, teal
    "t": 0x244848,  # shawl shadow
    "U": 0x6CB4B4,  # shawl light, backdrop low
    "B": 0xB4D8D8,  # backdrop: a pale storm sky
    "b": 0x90B4B4,  # backdrop mid
}
DITHER = {"v": ("H", "I"), "x": ("S", "s"), "z": ("s", "e"), "q": ("r", "s"), "y": ("e", "I"), "u": ("T", "U")}
BACKDROP = P.backdrop([(0, "B"), (14, "b"), (40, "U")])

# ---- the crown, typed by hand: locks sweeping down and out from a parting at x22 (the scalp shows), a
# sheen band across rows 2-5 on the lit side; rows 8 on are hair placeholders A (near side) and Z (far
# side), filled from LOCKS below.
CROWN = P.grid("""
 0 ..#Hh HHvH h HvHHH h HvH h HH e h HH h HHvH h HHHv h HHHH h HHh # ..
 1 .#Hh IvIH h IvIIH h IvH h vIH e h HvH h HvHH h HHvH h HHvH h HHh #.
 2 #Ih IIvI h IIvII h IIv h IIvI e h HvHv h vHvH h HvHH h HvHH h HHh #
 3 #h IIvI h IIIvI h IIv h IIv h I e h vHvHv h vHvH h HvHv h HvHH h Hh #
 4 # IvII h IIvII h IvI h IvI h Iv e h HvHvHH h vHvH h HvHv h HHvH h h #
 5 # vIv h IvIIv h IIv h IvI h IvI e h HHvHvHH h HvHv h HHvH h HvHH h #
 6 # Hv h vIvIH h IvH h vIH h IvIH e h HHHvHHHH h HHvH h HHHv h HHHh #
 7 # H h HvHHH h HvH h HHH h HHh e sSS e h HHHHvHH h HHHH h HvHH h HHh #
""", h=8)
# rows 8-63: near hair A | the face (and the ear) | far hair Z | backdrop; the shawl and dress below
LOWER = P.grid("""
 8 AAAAAAAAAAAAAAAAAAAAA eSSse ZZZZZZZZZZZZZZZZZZZZ #.
 9 AAAAAAAAAAAAAAAAAAA esSSSSSse ZZZZZZZZZZZZZZZZZZ #.
10 AAAAAAAAAAAAAAAAAA esSSSSSSxsse ZZZZZZZZZZZZZZZZ #.
11 AAAAAAAAAAAAAAAAA esSSSSSSSSxxsse ZZZZZZZZZZZZZZ #.
12 AAAAAAAAAAAAAAAA esSSSSSSSSSxxssse ZZZZZZZZZZZZZ #.
13 AAAAAAAAAAAAAAA esSSSSSSSSSSxxxssze ZZZZZZZZZZZ #..
14 AAAAAAAAAAAAAAA esSSSSSSSSSSxxxsssze ZZZZZZZZZZ #..
15 AAAAAAAAAAAAAA eesSSSSSSSSSSxxxssssze ZZZZZZZZZ #..
16 AAAAAAAAAAAAAA eesSSSSSSSSSSSxxxssssze ZZZZZZZZ #..
17 AAAAAAAAAAAAAA esSSSSSSSSSSSSxxxsssszze ZZZZZZZ #..
18 AAAAAAAAAAAAAA esSSSSSSSSSSSSxxxsssszze ZZZZZZZ #..
19 AAAAAAAAAAAAAA esSSSSSSSSSSSSxxxsssszze ZZZZZZZ #..
20 AAAAAAAAAAAAAA esSSSSSSSSSSSSxxxsssszze ZZZZZZZ #..
21 AAAAAAAAAAAAAA esSSSSSSSSSSSSxxxsssszze ZZZZZZZ #..
22 AAAAAAAAAAAAAA esSSSSSSSSSSSSxxxsssszze ZZZZZZZ #..
23 AAAAAAAAAAAAAA esSSSSSSSSSSSSxxxsssszze ZZZZZZZ #..
24 AAAAAAAAAAAAAA esSSSSSSSSSSSSxxxsssszze ZZZZZZZ #..
25 AAAAAAAAAAAAAA esSSSSSSSSSSSSxxxssssszze ZZZZZZ #..
26 AAAAAAAAAAAAAA esSSSSSSSSSSSSxxxssssszze ZZZZZZ #..
27 AAAAAAAAAAAAAA esSSSSSSSSSSSSxxxssssszze ZZZZZZ #..
28 AAAAAAAAAAAAAA esSSSSSSSSSSSSxxxssssszze ZZZZZZ #..
29 AAAAAAAAAAAAAA esSSSSSSSSSSSSxxxssssszze ZZZZZZ #..
30 AAAAAAAA A###AA esSSSSSSSSSSSSxxxssssszze ZZZZZ #...
31 AAAAAAAA #sse#A esSSSSSSSSSSSSxxxssssszze ZZZZZ #...
32 AAAAAAAA #sSse# xSSSSSSSSSSSSSxxxssssszze ZZZZZ #...
33 AAAAAAAA #sSIe# xSSSSSSSSSSSSSxxxssssszze ZZZZZ #...
34 AAAAAAAA #sSIHe sSSSSSSSSSSSSSxxxsssszze ZZZZZZ #...
35 AAAAAAAA #sSIHe sSSSSSSSSSSSSSxxxsssszze ZZZZZZ #...
36 AAAAAAAA #sSIes sSSSSSSSSSSSSSxxxsssszze ZZZZZZ #...
37 AAAAAAAA #ssIes sSSSSSSSSSSSSSxxxsssszze ZZZZZZ #...
38 AAAAAAAA #seIes xSSSSSSSSSSSSSxxxsssszze ZZZZZZ #...
39 AAAAAAAA #seees xSSSSSSSSSSSSSxxxsssszze ZZZZZZ #...
40 AAAAAAAA A#see# xSSSSSSSSSSSSSxxxsssszze ZZZZZZ #...
41 AAAAAAAA AA###e xSSSSSSSSSSSSSxxxssszze ZZZZZZZ #...
42 AAAAAAAAAAAAAA# xSSSSSSSSSSSSxxxssszze #ZZZZZZ #...
43 AAAAAAAAAAAAAA# xSSSSSSSSSSSSxxxssszze #ZZZZZZ #...
44 AAAAAAAAAAAAAAA# xSSSSSSSSSSSxxxssszze #ZZZZZZ #...
45 AAAAAAAAAAAAAAA# xSSSSSSSSSSSxxxssszze #ZZZZZZ #...
46 AAAAAAAAAAAAAAAA# xSSSSSSSSSSxxxsszze #ZZZZZZZ #...
47 AAAAAAAAAAAAAAAA# xxSSSSSSSSSxxxsszze #ZZZZZZZ #...
48 AAAAAAAAAAAAAAAAA# xxSSSSSSSSxxxsszze #ZZZZZZZ #...
49 AAAAAAAAAAAAAAAAAA# zxSSSSSSSSxxxszze #yZZZZZZ #...
50 AAAAAAAAAAAAAAAAAAA# zxSSSSSSSxxszze #yyZZZZZZ #...
51 AAAAAAAAAAAAAAAAAAAA# zxxSSSSSSxxsze #yyZZZZZZ #...
52 AAAAAAAAAAAAAAAAAAAAA# zzxSSSSSxxsze #yyZZZZZZ #...
53 AAAAAAAAAAAAAAAAAAAAAy# zzxSSSSxsze #yyyZZZZZZ #.TT
54 AAAAAAAAAAAAAAAAAAAAAyy# zzxxSSxsze #yyyZZZZZZ #TUT
55 AAAAAAAAAAAAAAAAAAAAAyyy# zzzxxxsze #yyZZZZZZZ #TUT
56 AAAAAAAAAAAAAAAAAAAAAyyyy# ezzzzze #yyyZZZZZZZ #UTT
57 t AAAAAAAAAAAAAAAAAAA T yyyyy ####### yyyy ZZZZZZZ # UuT
58 tT AAAAAAAAAAAAAAAA TTt yeyeyeIIIeeey yyy ZZZZZZ # TUuT
59 TUt AAAAAAAAAAAAA tTTTt yeyIIIIIIIyyy yyI ZZZZZ # tTuUT
60 UuTt AAAAAAAAA tTUuTTt # HHHyyyyyyyHHH # T # WWWwww # TuUT
61 uTUTt AAAAAA tTUuTUuTt # IIvHHIIIHHvII # T # WWWWwww # uUT
62 TuTUTtT AAA tTUuTUuTUt # IIIIvHIIIvHII # T # WWwWWwww # UT
63 uTUuTTUuTUuTUuTUuTTt # HIIIIIHvIIIIH # T # WWWWwwwwh # T
""", h=56)
# Long wavy hair: each mass is a hand-typed lock profile (the tones across the locks, light to the left)
# shifted sideways by a wave as it falls, so the strand lines ripple; three profiles from the lit crown
# down to the shadowed ends. The far mass is darker and ripples out of phase.
WAVE = [0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0, -1, -1, -2, -2, -2, -1, -1]
NEAR = [(8, "IeIhHIIeIHhIvIIhHIeIhHIIvhIe"), (25, "HvIhHHeIHhHIvHhHvIHhHHeIHhHv"),
        (45, "HHvhhHHvHhHHvHhhHvHhHHvHhhHH")]
FAR = [(8, "HhHvHHhHHvHhHHvhHHvHhHHvhHH"), (30, "hHHhHvhHHhHhhHvHhhHHhHhhhHh")]


def locks(prof, x0, x1, phase):
    cols = {}
    for x in range(x0, x1 + 1):
        s = ""
        for y in range(8, 64):
            p = [t for y0, t in prof if y >= y0][-1]
            s += p[x - x0 + 2 + WAVE[(y + phase) % len(WAVE)]]
        cols[x] = s
    return cols


BASE = P.fill_cols(P.fill_cols(CROWN + LOWER, "A", locks(NEAR, 0, 21, 0), 8), "Z", locks(FAR, 24, 46, 6), 8)

# ---------------------------------------------------------------- stamps ('.' keeps the base)
# Brows: worried, the inner ends raised and pinched; the near brow in hair-dark, the far one thinner.
BROW_L = P.stamp("""
......hhH
...hhHH..
.hHH.....
H........
""")
BROW_R = P.stamp("""
hhH.....
..HHhh..
.....hHH
""")
# Eyes, worried: a lid crease, a heavy upper lash with an outer flick, dark brown irises (the upper half
# dark under the lid, lit below), the catchlight on the upper left, a tired line under each eye.
EYE_L = P.stamp("""
..eeeeee..
.H######H.
#########h
#WhW##hWW#
.Wh##hhWe.
.eWhhhhW..
..eHHHHe..
...eeeee..
""")
EYE_R = P.stamp("""
.eeeee..
H######.
#######h
WhW##hW#
Wh##hWe.
eWhhhW..
.eHHHe..
..eee...
""")
# Eyes closed: the lid in skin with its crease and a sheen dab, the lash a downward arc, an outer lash.
EYE_L_CLOSED = P.stamp("""
..eeeeee..
.essSSsse.
esSSSWSSse
sSSSSSSSss
H#sSSSSs#H
.e##ss##e.
...e##e...
...eeeee..
""")
EYE_R_CLOSED = P.stamp("""
.eeeee..
essSSse.
sSSWSSse
sSSSSSss
#sSSSs#H
.##ss##.
..e##e..
..eee...
""")
# The nose, turned toward the text box: the bridge lit on the near side with its shadow on the far side,
# the tip catching light, the nostril and the shadow under it.
NOSE = P.stamp("""
.Se..
.Se..
.Sse.
.SSe.
.SSse
.SSse
SWSse
SWSSe
eSSIH
.eIHe
..ee.
""")
# The mouth: worried, the corners turned down, the lower lip lit.
MOUTH = P.stamp("""
.........
.eHHHHHe.
H#rrrr#.H
.erSSre..
..eeee...
""")
MOUTH_TALK = P.stamp("""
.........
.eHHHHHe.
H#WWWW##H
.#####r#.
.e#rrr#e.
..erSre..
...eee...
""")
# the wind-burn: a dithered patch on each cheek
BLUSH = [(17, 37, "qqqqq"), (16, 38, "qqqqqq"), (17, 39, "qqqqq"), (34, 37, "qq"), (34, 38, "qq")]
# loose wavy strands across the brow from the parting, and a lock falling over the near ear
STRANDS = {9: [(20, "Hh")], 10: [(19, "H"), (26, "hH")], 11: [(18, "H"), (28, "Hh")],
           12: [(18, "Hh"), (30, "Hh")], 13: [(17, "hH"), (31, "H")], 14: [(17, "H")],
           15: [(16, "He")], 29: [(9, "hIH")], 30: [(9, "vhH")]}

# modelling, by hand: the far cheek's shadow plane under the cheekbone, a soft dither under the near
# cheekbone, and the neck in the jaw's shadow (deep under the chin, lighter below)
SHADE = {33: [(33, "sszz")], 34: [(33, "szze")], 35: [(33, "zzee")], 36: [(32, "szeez")],
         37: [(32, "szeez")], 38: [(32, "szzez")], 39: [(32, "sszzz")], 40: [(33, "szz")], 41: [(33, "sz")],
         43: [(16, "xx")], 44: [(17, "xx")], 45: [(18, "xxx")], 46: [(20, "xx")],
         49: [(37, "I")], 50: [(37, "II")], 51: [(37, "Ie")], 52: [(37, "Ie")], 53: [(21, "I"), (36, "Iee")],
         54: [(21, "Ie"), (36, "Iez")], 55: [(21, "Iee"), (36, "Ie")], 56: [(21, "Ieez"), (35, "Iee")],
         57: [(21, "Ieezz"), (33, "IIee")], 58: [(21, "zezzzIIIIIeeez"), (35, "zz")],
         59: [(21, "zzeeIIIIIeezz"), (34, "zzI")]}

POS = {"brow_l": (15, 22), "brow_r": (30, 22), "eye_l": (14, 25), "eye_r": (30, 25), "nose": (28, 29),
       "mouth": (25, 45)}


def compose(expr="neutral"):
    g = P.patch(P.patch(BASE, SHADE), STRANDS)
    for x, y, s in BLUSH:
        g = P.patch(g, {y: [(x, s)]})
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
