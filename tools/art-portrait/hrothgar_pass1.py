"""Old Hrothgar's 48x64 dialogue portrait, pass 1 (hand-built; a night-run draft never shown, superseded by hrothgar.py): three expressions as palette-keyed grids.

    python3 -I hrothgar_pass1.py           # writes out/hrothgar-pass1-portrait.png (neutral, talking, eyes closed)
    python3 -I hrothgar_pass1.py neutral        # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Gyan, mirrored so he turns toward the text box:
a dwarf's broad head, the crown cut by the top edge, small eyes under a heavy brow, a big nose, and a wide
beard filling the lower half. Everything that makes the character is repainted; see README.md for the record.
Rules: planning/design/portrait-grammar.md.

The grid is typed by hand in groups (spaces are dropped). The beard (B) and the grey fringe at his temples
(T) are placeholders (the beard is Z in the grid) filled from hand-typed strand profiles, crimped by a wave as they fall. Keys x, z, w, m
and c are hand-placed dither (pgrid.dither).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Hrothgar"
KEY = "hrothgar-pass1"
BASE_SHEET, BASE_MIRROR = "gyan", True
REFS = [("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-hrothgar-map.png"), ("k", 4))]
LINES = ["Shut that door, the draught's", "got teeth. Devils at the", "gate, was it? Finally."]

# 15 colours on the Genesis grid, after the map sprite (ruddy skin, a white beard, the faded red coat,
# leather, brass). Shared tones: the skin's line is the leather and the backdrop's upper band (the
# tavern's firelit wood); the coat's shadow is the backdrop's lower band; white is the beard's light, the
# crown's sheen and the catchlights.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "W": 0xFCFCFC,  # beard light, the crown's sheen, catchlights
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin
    "e": 0xD8906C,  # skin shadow
    "k": 0x904824,  # skin line, leather, firelit wood
    "r": 0xD86C6C,  # the ruddy nose and cheeks
    "B": 0xD8D8D8,  # beard
    "b": 0xB4B4B4,  # beard grey
    "d": 0x909090,  # beard shadow
    "g": 0x6C6C6C,  # beard's darkest: strand lines
    "i": 0x6C90B4,  # iris, a cold grey-blue
    "R": 0xB44824,  # the old general's coat, faded red
    "q": 0x6C2424,  # coat shadow, the backdrop low
    "Y": 0xFCB448,  # brass: the beard ring, buttons
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "w": ("W", "S"), "m": ("r", "s"), "c": ("R", "q")}
BACKDROP = P.backdrop([(0, "k"), (24, "q")])

BASE = P.grid("""
 0 ..... # sSSSSwwwSSSSSSSSxxssssssssssszzzeeek # .....
 1 .... # esSSSwWWwSSSSSSSSxxsssssssssssszzzeeek # ....
 2 ... # esSSSwWWWwSSSSSSSSxxsssssssssssszzzeeekk # ...
 3 ... # esSSSSwWwSSSSSSSSSxxsssssssssssszzzeeekk # ...
 4 .. # esSSSSSwSSSSSSSSSSSxxsssssssssssszzzeeeekk # ..
 5 .. # esSSSSSSSSSSSSSSSSxxssssssssssssszzzeeeekk # ..
 6 .. # esSSSSSSSSSSSSSSSxxsssssssssssssszzzeeeekk # ..
 7 .. # esSSSSSSSSSSSSSSSxxsssssssssssssszzzeeeekk # ..
 8 .. # esSSSSSSSSSSSSSSSxxsssssssssssssszzzeeeekk # ..
 9 .. # esSSSSSSSSSSSSSSSxxsssssssssssssszzzeeeekk # ..
10 .. # esSSSSSSSSSSSSSSSxxsssssssssssssszzzeeeekk # ..
11 .. # esSSSSSSSSSSSSSSSxxsssssssssssssszzzeeeekk # ..
12 .. # TTTT esSSSSSSSSSSSSSxxsssssssssszzzeeek TTTT # ..
13 . # TTTTTT esSSSSSSSSSSSSxxssssssssszzzeeek TTTTTT # .
14 . # TTTTTT esSSSSSSSSSSSSxxssssssssszzzeeek TTTTTT # .
15 . # TTTTTT esSSSSSSSSSSSSxxssssssssszzzeeek TTTTTT # .
16 . # TTTTTT esSSSSSSSSSSSSxxssssssssszzzeeek TTTTTT # .
17 # TTTTTTTT esSSSSSSSSSSSxxsssssssszzzeeek TTTTTTTT #
18 # TTTTTTTT esSSSSSSSSSSSxxsssssssszzzeeek TTTTTTTT #
19 # TTTTTTTT esSSSSSSSSSSSxxsssssssszzzeeek TTTTTTTT #
20 # TTTTTTTT esSSSSSSSSSSSxxsssssssszzzeeek TTTTTTTT #
21 # TTTTTTTT esSSSSSSSSSSSxxsssssssszzzeeek TTTTTTTT #
22 #TTTTTTT esSSSSSSSSSSSSxxssssssssszzzeeek TTTTTTT#
23 #TTTTTTT esSSSSSSSSSSSSxxssssssssszzzeeek TTTTTTT#
24 #TTTTTTs esSSSSSSSSSSSSxxssssssssszzzeeek sTTTTTT#
25 ##sSsTTs esSSSSSSSSSSSSxxssssssssszzzeeek sTTses##
26 #sSSesTs esSSSSSSSSSSSSxxssssssssszzzeeek sTsezes#
27 #sSkesss esSSSSSSSSSSSSxxssssssssszzzeeek sssekes#
28 #sSkesss esSSSSSSSSSSSSxxssssssssszzzeeek sssekes#
29 #sSkesss esSSSSSSSSSSSSxxssssssssszzzeeek sssekes#
30 #sSeksss ZZZZZZ sSSSSSSSxxssssszzeek ZZZZZZ sssekes#
31 #ssekess ZZZZZZ sSSSSSSSxxssssszzeek ZZZZZZ ssekees#
32 #esSesss ZZZZZZ sSSSSSSSxxssssszzeek ZZZZZZ sssezee#
33 #Tessk#s ZZZZZZ sSSSSSSSxxssssszzeek ZZZZZZ s#kesTT#
34 #TT###ss ZZZZZZ sSSSSSSSxxssssszzeek ZZZZZZ ss###TT#
35 #TTTTTss ZZZZZZ sSSSSSSSxxssssszzeek ZZZZZZ ssTTTTT#
36 ...# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #...
37 ..# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #..
38 ..# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #..
39 ..# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #..
40 ..# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #..
41 ..# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #..
42 ..# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #..
43 ..# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #..
44 RR# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #RR
45 Rc# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #cR
46 cR# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #Rc
47 RY# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #cR
48 Rc# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #Rc
49 cR# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #cR
50 RRcR# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #RcRR
51 kkkk# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #kkkk
52 RYcR# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #RcqR
53 RcRc# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #cRqc
54 cRRk# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #kRcq
55 RcRk# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #kcRq
56 RcRkcR# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #RckRcq
57 cRYkRc# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #cRkcqR
58 RcRkcR# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #RckRcq
59 cRRkRc# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #cRkcqR
60 RcRkcR# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #RckRcq
61 cRYkRc# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #cRkcqR
62 RcRkcR# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #RckRcq
63 cRRkRc# ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ #cRkcqR
""")

# Strands, hand-typed across the frame (light on the left, darker on the far side), crimped by a wave as
# they fall; the beard's lower half is greyer.
CRIMP = [0, 0, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0]
BEARD = [(30, "dbBWWBbgdbBWBbdgbBWWBbdgdbBWBbdgdbBBbddggddbbdgg"),
         (46, "dbBBBbdgdbBBbbdgbBBWBbdgdbBBbbdgdbbbbddggddbddgg")]
FRINGE = [(12, "bBdgbBbdgBbdgbBdgbBdbgbBdgbdgBbdgbBdbgbBdgbdBbdgbBdb")]


def strands(prof, key_rows, y0, phase):
    cols = {}
    for x in range(48):
        s = ""
        for y in range(y0, 64):
            p = [t for yy, t in prof if y >= yy][-1]
            s += p[min(len(p) - 1, x + 1 + CRIMP[(y + phase) % len(CRIMP)])]
        cols[x] = s
    return cols


BASE = P.fill_cols(P.fill_cols(BASE, "T", strands(FRINGE, None, 12, 0), 12), "Z", strands(BEARD, None, 30, 2), 30)

# ---------------------------------------------------------------- stamps ('.' keeps the base)
# bushy white brows overhanging the eyes, the inner ends pulled low (gruff)
BROW_L = P.stamp("""
....BWWWB...
..BWWWWWWWB.
.BWWBWWWBWWb
bWBbWWBWWBWb
b.d.dbBbdBb.
..g...g.dg..
""")
BROW_R = P.stamp("""
...BWWWB...
.BWWWWWWWB.
bWWBWWWBWWB
bWBWWBWWbBW
.bBdbBbd.db
..gd.g...g.
""")
# small eyes, deep-set and narrowed, cold grey-blue, the catchlight on the upper left
EYE_L = P.stamp("""
.eeeeee.
e######e
#Wi#iWW#
.#WiiW#.
..eeee..
""")
EYE_R = P.stamp("""
.eeeee.
e#####e
#i#iWW#
.#iiW#.
..eee..
""")
EYE_L_CLOSED = P.stamp("""
.eeeeee.
essSSsse
e##ss##e
.ek##ke.
..eeee..
""")
EYE_R_CLOSED = P.stamp("""
.eeeee.
essSsse
e##s##e
.ek#ke.
..eee..
""")
# a big bulbous nose, ruddy at the tip, lit on the near side
NOSE = P.stamp("""
...Se....
...Sse...
...SSe...
..sSSse..
..sSSse..
.sSSSSse.
.sSWrSse.
sSWWrrSse
sSWrrrrse
esrrrrree
ek#errek#
.kk#e#kk.
""")
# the moustache: two bushy wings sweeping out and down from under the nose, a dark underside parting them
# from the beard, a gap at the middle where the mouth shows
MOUSTACHE = P.stamp("""
..........bWWBBWWb..........
......bBWWWBBBBWWWBBbb......
...bBWWBBWWbBBBWWBBWWBbb....
.bBWWBBbBWWbgbbWWBbBWWBBbb..
bWWBbgbBWBbg####gbBWBbgbBWbb
bBbgbdgbBbg#....#gbBbgbdgbBg
.gdg..gdgg........ggdg..gdgg
""")
MOUTH = P.stamp("""
e####e
.srrs.
""")
MOUTH_TALK = P.stamp("""
######
#WWWW#
#kqqk#
.#rr#.
""")
# the brass ring round a braid at the beard's foot, buttons on the coat
RING = P.stamp("""
.gddg.
#YYYY#
YWYYYk
#kkkk#
.gddg.
""")
# age on the crown: spots, and an old scar in a pale line
SPOTS = [(14, 8, "e"), (15, 9, "e"), (30, 5, "z"), (33, 10, "e"), (19, 12, "z"), (27, 3, "e"), (11, 5, "x"),
         (36, 2, "W"), (37, 3, "W"), (37, 4, "e"), (38, 5, "W"), (38, 6, "e"), (39, 7, "W")]
# an old soldier's brow: three wrinkle lines across the forehead, each lit below
WRINKLES = {11: [(15, "eezee"), (24, "zeeez")], 12: [(15, "SS"), (25, "SSS")],
            13: [(13, "zeezee"), (22, "eezzeez")], 14: [(14, "SSS"), (23, "SSSS")],
            15: [(14, "zeee"), (21, "ezee"), (27, "eez")], 16: [(15, "SS"), (22, "SS")]}
CHEEKS = {28: [(12, "mmmm"), (33, "mm")], 29: [(11, "mmmmm"), (33, "mm")], 30: [(15, "mmm"), (31, "m")]}

POS = {"brow_l": (8, 16), "brow_r": (27, 16), "eye_l": (11, 21), "eye_r": (29, 21), "nose": (20, 22),
       "moustache": (10, 33), "mouth": (21, 38), "ring": (21, 54)}


def compose(expr="neutral"):
    g = BASE
    for x, y, k in SPOTS:
        g = P.patch(g, {y: [(x, k)]})
    g = P.patch(P.patch(g, WRINKLES), CHEEKS)
    g = P.paste(g, RING, *POS["ring"])
    if expr == "closed":
        g = P.paste(g, EYE_L_CLOSED, *POS["eye_l"])
        g = P.paste(g, EYE_R_CLOSED, *POS["eye_r"])
    else:
        g = P.paste(g, EYE_L, *POS["eye_l"])
        g = P.paste(g, EYE_R, *POS["eye_r"])
    g = P.paste(g, BROW_L, *POS["brow_l"])
    g = P.paste(g, BROW_R, *POS["brow_r"])
    g = P.paste(g, NOSE, *POS["nose"])
    g = P.paste(g, MOUSTACHE, *POS["moustache"])
    g = P.paste(g, MOUTH_TALK if expr == "talking" else MOUTH, *POS["mouth"])
    return g


EXPRS = K.EXPRS
frames, images, main = K.bind(globals())

if __name__ == "__main__":
    K.cli(globals())
