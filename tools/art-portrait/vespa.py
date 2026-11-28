"""Keeper Vespa's 48x64 dialogue portrait, pass 1 (hand-built): three expressions as palette-keyed grids.

    python3 -I vespa.py                 # writes out/vespa-portrait.png (neutral, talking, eyes closed)
    python3 -I vespa.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Karna: a frontal woman's head, a headdress across
the crown with hair framing the face, big eyes low in the frame and the chin at row 54. Everything that
makes the character is repainted; see README.md for the record. Rules: planning/design/portrait-grammar.md.

The grid is typed by hand in groups (spaces are dropped). The hair (A) is swept up from the face into a
bun: each strand's place across the head is set by where it reaches the bun, so the strand lines fan up to
it; the tones across the strands are a hand-typed profile, darker on the far side. Keys x, z, w and m are
hand-placed dither (pgrid.dither).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Keeper Vespa"
KEY = "vespa"
BASE_SHEET, BASE_MIRROR = "karna", False
REFS = [("map sprite draft at 4x", os.path.join(K.MAP_OUT, "npc-vespa-map.png"), ("k", 4))]
LINES = ["Welcome to the lighthouse.", "The light is low, but the", "temple is warm."]

# 15 colours on the Genesis grid, after the map sprite (silver hair, a gold sun circlet and stole, the
# sea-blue mantle over a white robe). Shared tones: the mantle's blues are her irises and the night sea
# behind her and its wall; the hair's darkest is the mortar; the hair's mid is the mantle's lit edge; white
# is the hair's sheen, the robe and the eyes.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "W": 0xFCFCFC,  # hair sheen, robe, eye whites
    "H": 0xB4B4D8,  # silver hair, light
    "h": 0x9090B4,  # silver hair, the mantle's lit edge
    "j": 0x6C6C90,  # hair's darkest: strand lines, brows
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin
    "e": 0xD8906C,  # skin shadow, lines
    "k": 0xB46C48,  # skin's line: lids, nostrils, the lips' edge
    "r": 0xD86C6C,  # lips
    "w": 0xD8D8B4,  # robe shade
    "Y": 0xFCD848,  # gold
    "y": 0xD89024,  # gold shade
    "B": 0x486CB4,  # the sea-blue mantle, iris, the sea
    "b": 0x24486C,  # mantle shadow, the night
}
DITHER = {"x": ("S", "s"), "z": ("s", "e"), "w": ("W", "S"), "m": ("r", "s"), "c": ("B", "b"), "v": ("H", "W"),
          "u": ("h", "j")}


def stones():
    """The lighthouse temple's wall behind her: dark stone courses five rows high in grey mortar, the joints
    staggered, the top of each stone catching a little light."""
    out = []
    for y in range(64):
        c, r = divmod(y, 5)
        row = ""
        for x in range(48):
            if r == 4 or (x + 5 * (c % 2) + 3 * (c % 3)) % 11 == 0:
                row += "j"
            elif r == 0 and (x + c) % 3 == 0:
                row += "c"
            else:
                row += "b"
        out.append(row)
    return out


BACKDROP = stones()

BASE = P.grid("""
 0 ................ # hHHWHhhHHWHhhj # ................
 1 ............... # jhHWWHhhhHWWHhhj # ...............
 2 .............. yYWYYYYYYYYYYYYYYYYy ..............
 3 ............ # AAA jhHHWHhjhHHWHhjh AAA # ............
 4 .......... # AAAAA #hhjhhjjhhjhhjh# AAAAA # ..........
 5 ......... # AAAAAAAAAAAAAAAAAAAAAAAAAAAA # .........
 6 ........ # AAAAAAAAAAAAAAAAAAAAAAAAAAAAAA # ........
 7 ....... # AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA # .......
 8 ....... # AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA # .......
 9 ....... # AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA # .......
10 ....... # AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA # .......
11 ....... # AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA # .......
12 ....... # AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA # .......
13 ....... # AAAAAAA ezSSSSSSSxxsssszee AAAAAAA # .......
14 ....... # AAAAA ezsSSSSSSSSxxsssssszee AAAAA # .......
15 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
16 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
17 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
18 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
19 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
20 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
21 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
22 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
23 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
24 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
25 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
26 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
27 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
28 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
29 ....... # AAAA esSSSSSSSSSSxxssssssszze AAAA # .......
30 ....... #AAAs esSSSSSSSSSSxxssssssszze sAAA# .......
31 ....... #sSes esSSSSSSSSSSxxssssssszze szes# .......
32 ....... #sSks esSSSSSSSSSSxxssssssszze skes# .......
33 ....... #sSks esSSSSSSSSSSxxssssssszze skes# .......
34 ....... #sSke esSSSSSSSSSSxxssssssszze skes# .......
35 ....... #seks esSSSSSSSSSSxxssssssszze skez# .......
36 ....... #sees esSSSSSSSSSSxxssssssszze szee# .......
37 ....... .#ess esSSSSSSSSSSxxssssssszze sse#. .......
38 ....... ..##s esSSSSSSSSSSxxssssssszze s##.. .......
39 ........... # ezsSSSSSSSSSxxsssssszzee # ...........
40 ........... # ezsSSSSSSSSSxxsssssszzee # ...........
41 ........... # ezsSSSSSSSSSxxsssssszzee # ...........
42 ............ # ezsSSSSSSSSxxssssszzee # ............
43 ............ # ezsSSSSSSSSxxssssszzee # ............
44 ............ # ezsSSSSSSSSxxssssszzee # ............
45 ............ # ezsSSSSSSSSxxssssszzee # ............
46 ............ # ezsSSSSSSSSxxssssszzee # ............
47 ............. # ezsSSSSSSSxxsssszzee # .............
48 .............. # ezsSSSSSSxxssszzee # ..............
49 ............... # ezsSSSwwSxsszzee # ...............
50 ................ # ezsSwwSSxszzee # ................
51 ................ e# ezsSSxxsszze #e ................
52 ................ ee## ezsSxzee ##ee ................
53 ................ eeee######## eeee ................
54 hhhBBBBBBBBBbb# #WWeezssssssszeWW# #bbbBBBBBBBBBhb
55 BhBBBBbBBBBBbb# #WwYeezsssszeeYwW# #bbBBBBBBbBBBBb
56 BBhBBBbBBBBbbb# #WwYyeezsszeeyYwW# #bbbBBBBbBBBBbb
57 BBBhBBbBBBbBbb# #WwWYyeezzeeyYWwW# #bbBbBBBbBBBbbb
58 BBBBhBbBBBbBbb# #WwWwYyeeeeyYwWwW# #bbBbBBbBBBbbbb
59 bBBBBhbBBbBBbb# #WwWwWYy##yYWwWwW# #bbBBbBbBBbbbbb
60 bbBBBBhBBbBbbb# #WwWwyYYYYYYywWwW# #bbbBbbBBbbBbbb
61 BbbBBBBhBbBbbb# #WwWyYYWYYWYYywWw# #bbBbbBBbbBbbbb
62 BBbbBBBBhbBbbb# #wWwyYWYYYYWYywWw# #bbbBbBbbBbbbbb
63 BBBbbBBBBhBbbb# #WwWwyYYYYYYywWwW# #bbBbbBbbbBbbbb
""")

# Swept-up hair: a strand's place across the head is set by where it meets the bun (x 23.5, row -10), so
# its line fans up to the bun; the tones across the strands are hand-typed, the far side darker.
STRANDS = "jhHvWHHhjuhHvWHhjhHvHhjuhHWvHhjjhHWvhhjuhHvWHhjhHvhj"
FAR_TONE = {"W": "H", "H": "h", "h": "u", "j": "j", "v": "H", "u": "j"}
RIPPLE = [0, 0, 1, 1, 0, 0, -1, -1]


def fan(rows):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == "A":
                u = int(round((x - 23.5) * 22.0 / (y + 10) + 24)) + RIPPLE[y % len(RIPPLE)]
                t = STRANDS[max(0, min(len(STRANDS) - 1, u))]
                r[x] = FAR_TONE[t] if x >= 26 else t
    return ["".join(r) for r in g]


BASE = fan(BASE)

# ---------------------------------------------------------------- stamps ('.' keeps the base)
# the gold circlet across the brow, and Pelor's sun at its middle
CIRCLET = {17: [(11, "yYYYYYYYYYYYYYYYYYYYYYYYYy")], 18: [(11, "#yyyyyyyyyyyyyyyyyyyyyyyy#")]}
SUN = P.stamp("""
...YY...
.Y.yy.Y.
..yYYy..
YyYWWYyY
YyYWYYyY
..yYYy..
.Y.yy.Y.
...YY...
""")
# brows: soft arcs in the hair's darkest, kindly raised in the middle
BROW_L = P.stamp("""
..jjjj..
jj....jj
""")
BROW_R = P.stamp("""
..jjjj..
jj....jj
""")
# eyes: blue, under a full lid, the catchlight on the upper left, a soft lower lid
EYE_L = P.stamp("""
..eeeeee..
.k######k.
#########k
#WbW##bWW#
.Wb##bbWe.
.eWBBBBW..
..ekkkke..
""")
EYE_R = P.stamp("""
.eeeeee.
.k######
k#######
#WbW##bW
.Wb##bbW
.eWBBBBW
..ekkkke
""")
EYE_L_CLOSED = P.stamp("""
..eeeeee..
.essSSsse.
esSSSSSSse
sSSSSSSSss
k#sSSSSs#k
.e##ss##e.
..eeeeee..
""")
EYE_R_CLOSED = P.stamp("""
.eeeeee.
.essSSss
esSSSSSS
sSSSSSSS
k#sSSSSs
.e##ss##
..eeeeee
""")
NOSE = P.stamp("""
.Se..
.Se..
.Sse.
.SSe.
sSSse
SWSse
eSSek
.ekk.
""")
# a soft, kind smile
MOUTH = P.stamp("""
k.......k
.kkrrrkk.
..erSre..
...eee...
""")
MOUTH_TALK = P.stamp("""
k.......k
.kkkkkkk.
.kWWWWWk.
.k#rrr#k.
..erSre..
...eee...
""")
# age, kindly: crow's feet, the smile's folds, a warm dither on the cheeks
LINES_ = {30: [(11, "e"), (36, "e")], 32: [(11, "e"), (36, "e")], 31: [(10, "e")],
          41: [(17, "e"), (30, "e")], 42: [(18, "e"), (29, "e")], 43: [(18, "e"), (29, "e")],
          37: [(14, "mmm"), (30, "mmm")], 38: [(13, "mmmm"), (30, "mmmm")]}

# the face modelled by hand: the far side's shadow plane, a lit cheekbone, the soft hollow under it, the
# temples in the hair's shade, the chin lit
SHADE = {y: [(12, "z"), (31, "xzz")] for y in range(15, 30)}
SHADE.update({y: [(13, "x"), (30, "xszz")] for y in range(30, 39)})
SHADE.update({33: [(14, "SwS"), (13, "x"), (30, "xszz")], 34: [(14, "wS"), (13, "x"), (30, "xszz")],
              39: [(15, "zx"), (29, "xzz")], 40: [(15, "zx"), (29, "xzz")], 41: [(15, "z"), (29, "xz")],
              46: [(21, "ww")], 47: [(21, "ww")], 22: [(14, "w"), (16, "w")], 20: [(15, "ww")]})

POS = {"brow_l": (14, 26), "brow_r": (27, 26), "eye_l": (12, 28), "eye_r": (27, 28), "nose": (21, 35),
       "mouth": (19, 44), "sun": (20, 14)}


def compose(expr="neutral"):
    g = P.patch(P.patch(P.patch(BASE, SHADE), CIRCLET), LINES_)
    g = P.paste(g, SUN, *POS["sun"])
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
