"""Mickell's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I mickell.py                 # writes out/mickell-portrait.png (neutral, talking, eyes closed)
    python3 -I mickell.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Chester: a youth's round face turned toward the
text box, hair falling over the brow and out to both edges, the near ear at the side, big eyes. Everything
that makes the character is repainted; see README.md for the record. Rules: planning/design/portrait-grammar.md.

The grid is typed by hand in groups of eight (spaces are dropped). The hair (A) is shaggy: its strands
radiate from a whorl on the near side of the crown (each strand's line set by its angle from the whorl,
with a ripple), the tones across them a hand-typed profile, darker on the far side; the fringe's ragged
tips are typed into the grid. Keys x, z and j are hand-placed dither (pgrid.dither).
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
NAME = "Mickell"
KEY = "mickell"
BASE_SHEET, BASE_MIRROR = "chester", False
REFS = [("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-mickell-map.png"), ("k", 4))]
LINES = ["The maple's humming again.", "It likes having her under it."]

# 15 colours on the Genesis grid, after the map sprite (dark-blond hair, freckles, an oatmeal tunic under a
# green vest, the leafy sprig). Shared tones: the vest's greens are his irises, the sprig's leaves and the
# maple wood behind him; the hair's shadow is the sprig's twig.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin
    "e": 0xD8906C,  # skin shadow, freckles
    "k": 0xB46C48,  # skin's line
    "Y": 0xFCD890,  # hair sheen
    "H": 0xD8B46C,  # hair, dark blond
    "h": 0x906C24,  # hair shadow, the twig
    "n": 0x6C4824,  # hair's darkest: strand lines
    "T": 0xD8D8B4,  # tunic, oatmeal
    "t": 0xB4906C,  # tunic shade
    "V": 0x489048,  # vest, green; iris; leaves
    "v": 0x244824,  # vest shadow, iris dark
    "G": 0xB4D86C,  # leaf light, the maple's sunlit leaves
    "W": 0xFCFCFC,  # eye whites, catchlights
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "j": ("H", "Y"), "u": ("h", "n"), "g": ("G", "V")}
BACKDROP = P.backdrop([(0, "G"), (6, "g"), (7, "V"), (30, "g"), (31, "v")])
BACKDROP = [r.replace("g", "V") for r in BACKDROP]

BASE = P.grid("""
 0 ..AAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAA..
 1 .AAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAA.
 2 .AAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAA.
 3 .AAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAA.
 4 AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA
 5 AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA
 6 AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA
 7 AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA
 8 AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA
 9 AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA
10 AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA
11 AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA
12 AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA
13 AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA
14 AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAA.
15 AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAAA AAAAAAA.
16 AAAAAAAA AAAAAesS eAAAeSSs eAAAesss eeAAAAAA AAAAAA..
17 AAAAAAAA AAAAesSS seAAeSSS sseAesss szeAAAAA AAAAAA..
18 AAAAAAAA AAAesSSS SsAeSSSS ssseesss szzeAAAA AAAAAA..
19 AAAAAAAA AAesSSSS SSsSSSSS SSssssss szzeAAAA AAAAAA..
20 AAAAAAAA AAesSSSS SSSSSSSS SSxxssss sszzeAAA AAAAAA..
21 AAAAAAAA AAesSSSS SSSSSSSS SSxxssss ssszzeAA AAAAAA..
22 AAAAAAAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
23 AAAAAAAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
24 AAAAAAAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
25 AAAAAAAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
26 AAAAAAAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
27 AAAAAAAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
28 ..#AAAAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
29 ..#sAAAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
30 ..#sSsAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
31 ..#sSkse AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
32 ..#sSkes AeesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
33 ..#sSkes eesSSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
34 ..#sSeks eesSSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
35 ..#sseks esSSSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
36 ...#sees #eSSSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
37 ....##s# AesSSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
38 ......AA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
39 ...AAAAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
40 ...AAAAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
41 ...AAAAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
42 ...AAAAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
43 ....AAAA AAesSSSS SSSSSSSS SSxxssss ssszzzeA AAAAAA..
44 ....AAAA AAezSSSS SSSSSSSS SSxxssss sszzzeeA AAAAAA..
45 .....AAA AAezsSSS SSSSSSSS SSxxssss sszzzeeA AAAAA...
46 .....AAA AAezsSSS SSSSSSSS SSxxssss szzzeeeA AAAAA...
47 ......AAAA # ezsSSSSSSSSSSSSSxxsssszzzee # AAAAA ....
48 .......AAAA # ezsSSSSSSSSSSSSxxssszzzee # AAAA ......
49 .........AAA # ezsSSSSSSSSSSSSxxsszzee # AAA ........
50 ............. # ezsSSSSSSSSSSSxxsszee # ............
51 .............. # ezsSSSSSSSSSSxxszee # .............
52 ............... # ezsSSSSSSSSSxxzee # ..............
53 ................. # ezsSSSSSSxxzee # ...............
54 ................... # ezsSSSxsze # .................
55 VGVVVVVVVVVVv# tTeee##########eeeTt #vVVVVVVVVVVVV
56 VVGVVVVVVVVVv# #TTteeeeeeeeeeeetTT# #vvVVVVVVVVVVV
57 VVVGVVVVVVVvv# #TTTteeezzzzeeetTTT# #vvVVVVVVVVVVv
58 VVVVGVVVVVVvv# #TtTTteezzzzeetTTtT# #vvVVVVVVVVVvV
59 VVVVVGVVVVVvv# #TTtTTteezzeetTTtTT# #vvVVVVVVVVvVV
60 vVVVVVGVVVVvv# #TtTTtTtteettTtTTtT# #vvVVVVVVVvVVV
61 vvVVVVVGVVVvv# #TTtTTtTTttTTtTTtTT# #vvVVVVVVvVVVV
62 VvvVVVVVGVVvv# #TtTTtTTtTTtTTtTTtT# #vvVVVVVvVVVVV
63 VVvvVVVVVGVvv# #TTtTTtTTtTTtTTtTTT# #vvVVVVvVVVVVV
""")

# Shaggy hair: strands radiate from a whorl on the near side of the crown; a strand's place in the profile
# is its angle from the whorl, rippled; the far side darker.
WHORL = (15.0, -8.0)
STRANDS = "nhHHYHhnhHHjHhnhHYHHhnhHHjYHhnnhHYHhhnhHjHHhnhHYHhnhHHjHhn"
FAR_TONE = {"Y": "H", "j": "H", "H": "h", "h": "u", "n": "n"}
RIPPLE = [0, 0, 1, 1, 1, 0, 0, -1, -1, -1]


def shag(rows):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == "A":
                th = math.atan2(x - WHORL[0], y - WHORL[1])
                u = int((th + 1.2) * 20) + RIPPLE[(y + x // 6) % len(RIPPLE)]
                t = STRANDS[max(0, min(len(STRANDS) - 1, u))]
                r[x] = FAR_TONE[t] if x >= 32 else t
    return ["".join(r) for r in g]


BASE = shag(BASE)

# ---------------------------------------------------------------- stamps ('.' keeps the base)
# his shoulders in the green vest, rising at the corners
SHOULDERS = {52: [(0, "Vv#"), (45, "#vV")], 53: [(0, "VVVv#"), (43, "#vVVV")], 54: [(0, "GVVVVVv#"), (40, "#vVVVVVV")]}
# brows: light, the inner ends raised (earnest)
BROW_L = P.stamp("""
.....hhh.
..hhh....
hh.......
""")
BROW_R = P.stamp("""
.hhh....
....hhh.
.......h
""")
# eyes: big and green (a youth's), the catchlight on the upper left
EYE_L = P.stamp("""
..eeeeee..
.k######k.
#########k
#WvW##vWW#
#Wv##vvWW#
.eWVVVVWe.
..eVVVVe..
...ekke...
""")
EYE_R = P.stamp("""
.eeeeee.
k######.
#######k
WvW##vW#
Wv##vvW#
eWVVVVWe
.eVVVVe.
..ekke..
""")
EYE_L_CLOSED = P.stamp("""
..eeeeee..
.essSSsse.
esSSSSSSse
sSSSSSSSss
sSSSSSSSss
k#sSSSSs#k
.e##ss##e.
...####...
""")
EYE_R_CLOSED = P.stamp("""
.eeeeee.
essSSse.
sSSSSSse
sSSSSSss
sSSSSSss
#sSSSs#k
.##ss##.
..####..
""")
NOSE = P.stamp("""
.Se.
.Se.
.Sse
SWse
eSek
.kk.
""")
MOUTH = P.stamp("""
e......e
.kkkkkk.
..esse..
""")
MOUTH_TALK = P.stamp("""
e......e
.kkkkkk.
.kWWWWk.
.k#ee#k.
..eSSe..
""")
# freckles across the nose and cheeks
FRECKLES = [(15, 36), (17, 37), (19, 36), (16, 38), (21, 38), (23, 36), (30, 36), (32, 37), (34, 36), (31, 38),
            (26, 34), (28, 35)]
# the leafy sprig he holds up in his right hand, at the lower left
SPRIG = P.stamp("""
...GG....
..GVGV...
..VGVv...
...Vv.GG.
...h.GVGV
..GhGVv..
.GVhVv...
.VGhv....
..vh.....
...h.....
...h.....
..#h#....
.#sSSe#..
#sSSSse#.
#sSSSse#.
#esssse#.
""")

POS = {"brow_l": (12, 22), "brow_r": (29, 22), "eye_l": (12, 26), "eye_r": (29, 26), "nose": (24, 33),
       "mouth": (22, 44), "sprig": (2, 48)}


def compose(expr="neutral"):
    g = P.patch(BASE, SHOULDERS)
    g = P.paste(g, BROW_L, *POS["brow_l"])
    g = P.paste(g, BROW_R, *POS["brow_r"])
    if expr == "closed":
        g = P.paste(g, EYE_L_CLOSED, *POS["eye_l"])
        g = P.paste(g, EYE_R_CLOSED, *POS["eye_r"])
    else:
        g = P.paste(g, EYE_L, *POS["eye_l"])
        g = P.paste(g, EYE_R, *POS["eye_r"])
    for x, y in FRECKLES:
        g = P.patch(g, {y: [(x, "e")]})
    g = P.paste(g, NOSE, *POS["nose"])
    g = P.paste(g, MOUTH_TALK if expr == "talking" else MOUTH, *POS["mouth"])
    g = P.paste(g, SPRIG, *POS["sprig"])
    return g


EXPRS = K.EXPRS
frames, images, main = K.bind(globals())

if __name__ == "__main__":
    K.cli(globals())
