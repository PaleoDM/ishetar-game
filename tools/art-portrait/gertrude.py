"""Gertrude's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I gertrude.py                 # writes out/gertrude-portrait.png (neutral, talking, eyes closed)
    python3 -I gertrude.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Randolf, mirrored so she turns toward the text
box: a broad, full face filling the frame under a head-wrap that comes down to the brow and over the ears,
the chin low. Everything that makes the character is repainted; see README.md for the record.
Rules: planning/design/portrait-grammar.md.

The grid is typed by hand in groups of eight (spaces are dropped). Keys x, z, m, o, p and c are
hand-placed dither (pgrid.dither): a 50% checker of two palette tones.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Gertrude"
KEY = "gertrude"
BASE_SHEET, BASE_MIRROR = "randolf", True
REFS = [("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-gertrude-map.png"), ("k", 4))]
LINES = ["Sit, all of you. Not one", "of you pays tonight."]

# 15 colours on the Genesis grid, after the map sprite (auburn hair under a mustard kerchief, ruddy skin,
# the green dress, a cream chemise and apron). Shared tones: the skin's line and shadow are the tavern's
# planks and the hair's dark their seams; the cream is the kerchief's print; the dress's green is her irises; the cream is the eye whites.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin
    "e": 0xD8906C,  # skin shadow
    "k": 0xB46C48,  # skin's line
    "r": 0xD86C6C,  # ruddy cheeks, lips
    "H": 0xB44824,  # hair, auburn
    "h": 0x6C2424,  # hair shadow, the planks' seams
    "Q": 0xFCD86C,  # kerchief light
    "K": 0xD8B448,  # kerchief, mustard
    "q": 0x906C24,  # kerchief shade, the planks
    "D": 0x486C48,  # dress, green; irises
    "d": 0x244824,  # dress shadow
    "A": 0xFCFCD8,  # chemise, eye whites
    "a": 0xB4B490,  # chemise shade
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "m": ("r", "s"), "o": ("Q", "K"), "p": ("K", "q"), "c": ("D", "d"),
          "n": ("H", "h")}


def planks():
    """The tavern's wall: vertical planks with dark seams, a nail head now and then."""
    out = []
    for y in range(64):
        row = ""
        for x in range(48):
            if x % 7 == 3:
                row += "h"
            elif (x % 7 == 5 and y % 16 == 6) or (x % 7 == 1 and y % 16 == 13):
                row += "h"
            elif x % 7 == 4:
                row += "e"
            else:
                row += "k"
        out.append(row)
    return out


BACKDROP = planks()

RAW = P.grid("""
 0 ....hHHh #QQQoQQK KKKKKKKK KKKKKKKK KKKpKKKq qqq#....
 1 ...hHnHh #QQoQQKK KKKKKKKK KKKKKKKK KKKpKKKq pqqq#...
 2 ..#hnHHh h#QoQQKK KKKKKKKK KKKKKKKK KKpKKKKq qpqqq#..
 3 ..#hhnhh #QQQQKKK KKKqKKKK KKKKKKKK KpKKKKqK qqpqqq#.
 4 ..#qQQQQ QoQQKKKK KKqKKKKK KKKKKKKK pKKKKqKK qqqpqqq#
 5 .#qQQQQo QQQKKKKK KqKKKKKK KKKKKKKp KKKKqKKK qqpqqqq#
 6 .#qQQoQQ QQKKKKKq KKKKKKKK KKKKKKpK KKKqKKKK qpqqqqq#
 7 #qQQQQQQ KKKKKKqK KKKKKKKK KKKKKpKK KKqKKKKq qqqqpqq#
 8 #qQoQQQK KKKKKqKK KKKKKKKK KKKKpKKK KqKKKKqq qqqpqqq#
 9 #qQQQQKK KKKKqKKK KKKKKKKK KKKpKKKK qKKKKqqq qqpqqqq#
10 #qQQoQKK KKKqKKKK KKKKKKKK KKpKKKKq KKKKqqqq qpqqqqq#
11 #qQQQKKK KKqKKKKK KKKKKKKK KpKKKKqK KKKqqqqq pqqqqqq#
12 #qqQQKKK KqKKKKKK KKKKKKKK pKKKKqKK KKqqqqqq qqqqqqq#
13 #qqqKKKK qKKKKKKK KKKKKKKK KKKKqKKK Kqqqqqqq qqqqqqq#
14 #qqqqKKK KKKKKKKK KKKKKKKK KKKqKKKK qqqqqqqq qqqqqq#.
15 #qqqqqqq qqqqqqqq qqqqqqqq qqqqqqqq qqqqqqqq qqqqq#..
16 #qKKKqqq hHnHhHHh nHhHHnHh HHhnHhHH hHnhHHqK KKqq#...
17 #qKKKqqh HnHhHHnH hHHnHhHH nHhHHnHh HHnhHqKK Kqq#....
18 #qKKqqhHh nHhHHnHhHHnHhHHnHhHHnHhHHnHhHh hqKKKqq#.
19 #qKKqhHh hHhsShHhsSShHhsSShHhsSShHhsShHhh hqKKqq#.
20 #qKqhHnh esSSSSSSSSSSSSSSSxxssssssssszzee hnqKqq#.
21 #qKqhHnh esSSSSSSSSSSSSSSSxxssssssssszzee hnqKqq#.
22 #qKqhHnh esSSSSSSSSSSSSSSSxxssssssssszzee hnqKqq#.
23 #qKqhHnh esSSSSSSSSSSSSSSSxxssssssssszzee hnqKqq#.
24 #qKqhHnh esSSSSSSSSSSSSSSSxxssssssssszzee hnqKqq#.
25 #qKqhHh esSSSSSSSSSSSSSSSSxxsssssssssszzee hqKq#..
26 #qKqhHh esSSSSSSSSSSSSSSSSxxsssssssssszzee hqKq#..
27 #qKqhHh esSSSSSSSSSSSSSSSSxxsssssssssszzee hqKq#..
28 #qq#sss esSSSSSSSSSSSSSSSSxxsssssssssszzee hh#....
29 #q#sSse esSSSSSSSSSSSSSSSSxxsssssssssszzee nh#....
30 .#sSkse esSSSSSSSSSSSSSSSSxxsssssssssszzee h#.....
31 .#sSkse esSSSSSSSSSSSSSSSSxxsssssssssszzee #......
32 .#sSkes esSSSSSSSSSSSSSSSSxxsssssssssszzee #......
33 .#sSkes esSSSSSSSSSSSSSSSSxxsssssssssszzee #......
34 .#sseks esSSSSSSSSSSSSSSSSxxsssssssssszzee #......
35 .#seess esSSSSSSSSSSSSSSSSxxsssssssssszzee #......
36 ..#eess esSSSSSSSSSSSSSSSSxxsssssssssszzee #......
37 ...##ss esSSSSSSSSSSSSSSSSxxsssssssssszzee #......
38 ...... # esSSSSSSSSSSSSSSSSxxsssssssssszzee # ......
39 ...... # esSSSSSSSSSSSSSSSSxxsssssssssszzee # ......
40 ...... # esSSSSSSSSSSSSSSSSxxsssssssssszzee # ......
41 ...... # esSSSSSSSSSSSSSSSSxxsssssssssszzee # ......
42 ...... # esSSSSSSSSSSSSSSSSxxsssssssssszzee # ......
43 ...... # ezsSSSSSSSSSSSSSSSxxssssssssszzzee # ......
44 ...... # ezsSSSSSSSSSSSSSSSxxssssssssszzzee # ......
45 ....... # ezsSSSSSSSSSSSSSSxxsssssssszzzee # .......
46 ....... # ezsSSSSSSSSSSSSSSxxsssssssszzzee # .......
47 ........ # ezsSSSSSSSSSSSSSxxssssssszzzee # ........
48 ........ # ezsSSSSSSSSSSSSSxxssssssszzzee # ........
49 .......... # ezsSSSSSSSSSSSxxsssssszzee # ..........
50 .......... # ezsSSSSSSSSSSSxxsssssszzee # ..........
51 ........... # ezsSSSSSSSSSSxxssssszzee # ...........
52 ............. # ezsSSSSSSSSxxssszzee # .............
53 ............... # ezsSSSSSSxxszzee # ...............
54 DDDDDDDDd# eeeeee################eeeeee #dDDDDDDDD
55 DcDDDDDDd# zeeeeesssssssssssssssseeeeez #dDDDDDDcD
56 DDcDDDDDd# #AAaAAAaAAAAaAAAaAAAAaAAaAA# #dDDDDDcDD
57 DDDcDDDDd# #aAAaAAAaAAAhAAhAAAaAAAaAAa# #dDDDDcDDD
58 DDDDcDDDd# #dDDDDDDDDdAhhAdDDDDDDDDDDd# #dDDDcDDDD
59 cDDDDcDDd# #dDDDDDDDDDdhAAhdDDDDDDDDDd# #dDDcDDDDc
60 DcDDDDcDd# #dDDDDDDDDDdAhhAdDDDDDDDDDd# #dDcDDDDcD
61 DDcDDDDcd# #dDDDDDDDDDdhAAhdDDDDDDDDDd# #dcDDDDcDD
62 DDDcDDDDc# #dDDDDDDDDDdAhhAdDDDDDDDDDd# #cDDDDcDDD
63 dDDDcDDDd# #dDDDDDDDDDdhAAhdDDDDDDDDDd# #dDDDcDDDd
""")



def kerchief(rows):
    """The kerchief's print: cream polka dots set on a staggered grid over the cloth (rows 0-14), in shade
    on the far side; and its folds, drawn by hand as lines radiating from the knot, a lit ridge on each."""
    g = [list(r) for r in rows]
    for y in range(0, 15):
        for x in range(48):
            if g[y][x] in "KQop" and y % 4 == 1 and (x + 3 * (y // 4)) % 6 == 0:
                g[y][x] = "a" if x > 30 else "A"
    for pts in FOLDS:
        for (x, y), lit in pts:
            if g[y][x] in "KQopAa":
                g[y][x] = "Q" if lit else "q"
    return ["".join(r) for r in g]


# each fold a list of ((x, y), lit) from the knot outward
FOLDS = [[((9 + i, 6 - i // 3), i % 2 == 0) for i in range(14)],
         [((9 + i, 9 + i // 5), i % 3 == 0) for i in range(22)],
         [((10 + i, 12 + i // 8), i % 2 == 1) for i in range(26)],
         [((24 + i, 2 + i // 4), False) for i in range(16)]]
BASE = kerchief(RAW)

# ---------------------------------------------------------------- stamps ('.' keeps the base)
# the kerchief's knot at the back of her head, its two tails hanging behind the ear
KNOT = P.stamp("""
..#qq#..
.#qKKq#.
#qKQKKq#
#qKKKqq#
.#qqqq#.
..#qq#..
..#qKq#.
..#qKq#.
...#qq#.
...#qq#.
....##..
""")
# her shoulders rising at the corners, and the double chin's soft fold
SHOULDERS = {50: [(0, "dD#"), (45, "#Dd")], 51: [(0, "DDd#"), (44, "#dDD")], 52: [(0, "DcDDd#"), (42, "#dDDcD")],
             53: [(0, "DDcDDDd#"), (40, "#dDDDcDD")], 49: [(20, "e"), (27, "e")], 50: [(0, "dD#"), (21, "eeeeee"), (45, "#Dd")]}
BROW_L = P.stamp("""
..HHHHh..
hH.....h.
""")
BROW_R = P.stamp("""
.hHHHH..
h.....Hh
""")
# eyes: green and merry, the lower lid pushed up by the cheeks
EYE_L = P.stamp("""
..eeeee..
.k#####k.
########k
#AdA#dAA#
.ADDDDAk.
..kkkkk..
""")
EYE_R = P.stamp("""
.eeeee..
k#####k.
#######k
AdA#dAA#
ADDDDAk.
.kkkkk..
""")
# eyes closed: happy arcs, curving up like the smile
EYE_L_CLOSED = P.stamp("""
..eeeee..
.sssssss.
..#####..
.#sSSSs#.
#sSSSSSs#
.sssssss.
""")
EYE_R_CLOSED = P.stamp("""
.eeeee..
sssssss.
.#####..
#sSSSs#.
sSSSSSs#
sssssss.
""")
# a round button nose, ruddy at the tip
NOSE = P.stamp("""
..Se..
..Se..
.sSse.
.SSse.
sSASse
sSSSme
eSSSek
.kkek.
""")
# a wide, warm smile; talking opens it to a laugh
MOUTH = P.stamp("""
k.........k
ek.......ke
.kkrrrrrkk.
..erSSSre..
...eeeee...
""")
MOUTH_TALK = P.stamp("""
k.........k
ekkkkkkkkke
.kAAAAAAAk.
.k#######k.
.k##rrr##k.
..erSSSre..
...eeeee...
""")
# the face modelled by hand: the far side's shadow plane, the jowls, the chin's fold and its light
SHADE = {y: [(36, "xzz")] for y in range(20, 43)}
SHADE.update({y: [(8, "x")] for y in range(25, 43)})
SHADE.update({43: [(9, "z"), (34, "xzz")], 44: [(9, "z"), (34, "xzz")], 45: [(10, "z"), (33, "xzz")],
              46: [(10, "zz"), (33, "xzz")], 47: [(11, "z"), (32, "xz")], 48: [(11, "zz"), (32, "xz")],
              51: [(18, "zeeeeeeeeeez")], 52: [(20, "xSSx")], 26: [(10, "SS")], 27: [(10, "S")]})
# the fringe's shadow across the brow, and the soft round of the lower cheeks
SHADE.update({20: [(9, "zzzzzzzzzzzzzzzzzzzzzzzzzzz"), (36, "zzz")], 21: [(9, "xxxxxxxxxxxxxxxxxxxxxxxxxx"), (36, "xzz")]})
for _y in range(39, 46):
    SHADE[_y] = SHADE.get(_y, []) + [(10, "xx"), (30, "xx")]
CHEEKS = {32: [(9, "mmmmm"), (34, "mmm")], 33: [(8, "mmmmmmm"), (33, "mmmm")], 34: [(9, "mmmmmm"), (33, "mmmm")],
          35: [(10, "mmmm"), (34, "mm")]}
# freckles and the smile's folds
MARKS = {31: [(12, "e"), (16, "e")], 30: [(14, "e")], 38: [(16, "k"), (33, "k")], 39: [(16, "k"), (34, "k")],
         40: [(17, "k"), (33, "k")]}

POS = {"brow_l": (12, 22), "brow_r": (29, 22), "eye_l": (12, 24), "eye_r": (29, 24), "nose": (22, 29),
       "mouth": (18, 39), "knot": (0, 6)}


def compose(expr="neutral"):
    g = P.patch(P.patch(P.patch(P.patch(BASE, SHADE), SHOULDERS), CHEEKS), MARKS)
    g = P.paste(g, KNOT, *POS["knot"])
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
