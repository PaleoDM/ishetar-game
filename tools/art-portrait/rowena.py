"""Lady Rowena's 48x64 dialogue portrait, the shipped version: approved as pass A, on Eric's construction (D-165).
The townsfolk run's pass 2 (pass 1 is this file's first commit, the night run's draft). Its review sheet is
.snaps/art/portrait/townsfolk-rowena-portrait-pass1.png. A later pass on Mitula was turned down and is kept unused in
rowena_mitula.py.

Pass 2 matches her approved map sprite (D-158) and the user's own art of her: the locs re-keyed to the sprite's
near-black brown with warm strands (pass 1's blue-grey read as a mail coif), the lilac eyes the user chose for the
sprite, soft brows in the skin's line, and silver plate with the gold emblem where pass 1 had a purple tabard.

    python3 -I rowena.py                 # writes out/rowena-portrait.png (neutral, talking, eyes closed)
    python3 -I rowena.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Eric: a near-frontal head filling the frame,
pointed ears out at both sides at eye level, the chin at row 54 over an armoured collar. Everything that
makes the character is repainted; see README.md for the record. Rules: planning/design/portrait-grammar.md.

The grid is typed by hand in groups (spaces are dropped). The locs are placeholders (L near side, M far
side, U the up-do) filled by ropes(): each loc is a hand-placed three-pixel rope with a twist (the light
steps across it and a dark tick closes each turn). Keys x and z are hand-placed dither (pgrid.dither).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Lady Rowena"
KEY = "rowena"
SHEET_KEY = "townsfolk-rowena"
BASE_SHEET, BASE_MIRROR = "eric", False
REFS = [
    ("character art (read-only)", os.path.join(K.ARCHIVE, "Monster Portraits", "Rowena Portrait.png"), ("h", 256)),
    ("the user's sprite of her (read-only)", os.path.join(K.ARCHIVE, "Monster Sprites", "Rowena South.png"), ("h", 160)),
    ("her map sprite (approved, D-158) at 4x", os.path.join(K.MAP_OUT, "npc-rowena-map.png"), ("k", 4)),
]
LINES = ["The Empire is at war. My", "brothers have every ship and", "every sail. None will come."]

# 14 colours on the Genesis grid, after the approved map sprite (deep brown skin, near-black locs with warm strands,
# silver plate, the gold emblem, lilac eyes). Shared tones: the locs are the ink, the skin's line and the skin's
# shadow (a dark brown rope lit warm), the sheen on a lit loc is the skin's mid; the plate's light is the eye white;
# the lilac is also the window's violet panes; the window's red is also the tongue.
PAL = {
    "#": 0x240000,  # ink, a warm black; the locs' darkest
    "g": 0x48486C,  # plate dark
    "a": 0x6C6C90,  # plate mid
    "A": 0xB4B4D8,  # plate light, eye whites
    "W": 0xFCFCFC,  # plate glint, catchlights
    "S": 0xD8906C,  # skin light
    "s": 0xB46C48,  # skin mid, gold shade; a lit loc's sheen
    "e": 0x904824,  # skin shadow; the locs' lit strands
    "k": 0x482424,  # skin line, the window's leading; the locs' body; her brows
    "V": 0xD8B4FC,  # her eyes, lilac (lit); the window's violet
    "v": 0x9C78D8,  # lilac, the iris's upper half
    "Y": 0xFCB448,  # gold
    "R": 0xB42448,  # window red, tongue
    "B": 0x4890D8,  # window blue
}
DITHER = {"x": ("S", "s"), "z": ("s", "e")}


def window():
    """The stained glass behind her (the character art's window): diamond panes in lead, the colours set
    by hand per diagonal band, paler panes of clear glass between."""
    cols = "VYBAVRBYAVBR"
    out = []
    for y in range(64):
        r = ""
        for x in range(48):
            if (x + y) % 7 == 0 or (x - y) % 7 == 0:
                r += "k"
            else:
                r += cols[((x + y) // 7 + 2 * ((x - y + 70) // 7)) % len(cols)]
        out.append(r)
    return out


BACKDROP = window()

BASE = P.grid("""
 0 ......... UUUUUUUUUUUUUUUUUUUUUUUUUUUUUU .........
 1 ......... UUUUUUUUUUUUUUUUUUUUUUUUUUUUUU .........
 2 ......... UUUUUUUUUUUUUUUUUUUUUUUUUUUUUU .........
 3 ......... UUUU k sYYWYYYYsYYYYsYYYYYss k UUU .........
 4 ......... UUUU k ssYYYsYYYYsYYYYsYYsss k UUU .........
 5 ......... UUUUUUUUUUUUUUUUUUUUUUUUUUUUUU .........
 6 LLLLLLLLLL UUUUUUUUUUUUUUUUUUUUUUUUUUUU MMMMMMMMMM
 7 LLLLLLLLLL UUUUUUUUUUUUUUUUUUUUUUUUUUUU MMMMMMMMMM
 8 LLLLLLLLLL UUUUUUUUUUUUUUUUUUUUUUUUUUUU MMMMMMMMMM
 9 LLLLLLLLLL UUUUUUUUUUUUUUUUUUUUUUUUUUUU MMMMMMMMMM
10 LLLLLLLLLL UUUUUUUUUUUUUUUUUUUUUUUUUUUU MMMMMMMMMM
11 LLLLLLLLLL UUUUUUUUUUUUUUUUUUUUUUUUUUUU MMMMMMMMMM
12 LLLLLLLLLL UUUU kesSSSSSSSxxsssssezk UUUU MMMMMMMMMM
13 LLLLLLLLLL UUU kesSSSSSSSSxxssssssezk UUU MMMMMMMMMM
14 LLLLLLLLLLL U kesSSSSSSSSSxxsssssszzek U MMMMMMMMMMM
15 LLLLLLLLLLL esSSSSSSSSSSSxxssssssszzee MMMMMMMMMMM
16 LLLLLLLLLLL esSSSSSSSSSSSxxssssssszzee MMMMMMMMMMM
17 L#LLLLLLLLL esSSSSSSSSSSSxxssssssszzee MMMMMMMMMMM
18 L#S#LLLLLLL esSSSSSSSSSSSxxssssssszzee MMMMMMMMMMM
19 L#Ss#LLLLLL esSSSSSSSSSSSxxssssssszzee MMMMMMMM#MM
20 L#SSs#LLLLL esSSSSSSSSSSSxxssssssszzee MMMMMMM#s#M
21 LL#SSs#LLLL esSSSSSSSSSSxxssssssszzzee MMMMMM#se#M
22 LL#SeSs#LLL esSSSSSSSSSSxxssssssszzzee MMMMM#see#M
23 LLL#SeSs#LL esSSSSSSSSSSxxssssssszzzee MMMM#ssek#M
24 LLL#SkeSs#L esSSSSSSSSSSxxssssssszzzee MMM#ssek#MM
25 LLLL#SkeSse esSSSSSSSSSSxxssssssszzzee MM#ssek#MMM
26 LLLL#Sekese esSSSSSSSSSSxxssssssszzzee M#ssee#MMMM
27 LLLLL#Sekse esSSSSSSSSSSxxssssssszzzee kssek#MMMMM
28 LLLLL#Sekse esSSSSSSSSSSxxssssssszzzee kseek#MMMMM
29 LLLLL#sSese esSSSSSSSSSSxxssssssszzzee ksekk#MMMMM
30 LLLLL#sSese esSSSSSSSSSSxxssssssszzzee kseek#MMMMM
31 LLLLLL#sese esSSSSSSSSSSxxssssssszzzee kssek#MMMMM
32 LLLLLL#seee esSSSSSSSxxxsssssssszzzzee kseY#MMMMMM
33 LLLLLL#Y#ek esSSSSSSSxxxsssssssszzzzee kk##MMMMMMM
34 LLLLLLL##kk esSSSSSSSxxxsssssssszzzzee MMMMMMMMMMM
35 LLLLLLLLLLk esSSSSSSSxxxsssssssszzzzee MMMMMMMMMMM
36 LLLLLLLLLLL esSSSSSSSxxxsssssssszzzzee MMMMMMMMMMM
37 LLLLLLLLLLL essSSSSSxxxssssssszzzzeeek MMMMMMMMMMM
38 LLLLLLLLLLL essSSSSSxxxssssssszzzzeeek MMMMMMMMMMM
39 LLLLLLLLLLL essSSSSSxxxssssssszzzzeeek MMMMMMMMMMM
40 LLLLLLLLLLL essSSSSSxxxssssssszzzzeeek MMMMMMMMMMM
41 LLLLLLLLLL # kssSSSSxxxssssssszzzzzeeek # MMMMMMMMMM
42 LLLLLLLLLLL # ksSSSSxxxsssssszzzzzeeek # MMMMMMMMMMM
43 LLLLLLLLLLL # ksSSSSxxxsssssszzzzzeeek # MMMMMMMMMMM
44 LLLLLLLLLLLL # ksSSSxxxssssszzzzzeeek # MMMMMMMMMMMM
45 LLLLLLLLLLLL # ksSSSxxxssssszzzzzeeek # MMMMMMMMMMMM
46 LLLLLLLLLLLLL # ksSSxxxssssszzzzeeek # MMMMMMMMMMMMM
47 LLLLLLLLLLLLLL # ksSxxxsssszzzzeeek # MMMMMMMMMMMMMM
48 LLLLLLLLLLLLLLL # kssxxssszzzzeeek # MMMMMMMMMMMMMMM
49 LLLLLLLLLLLLLLLL # kssSxssszzzeek # MMMMMMMMMMMMMMMM
50 LLLLLLLLLLLLLLLL # k ksSSxsszzeek k # MMMMMMMMMMMMMMMM
51 LLLLLLLLLLLLLLLL # e k ksSSxszzek k e # MMMMMMMMMMMMMMMM
52 LLLLLLLLLLLLLLLL # ee k kesSszek k ek # MMMMMMMMMMMMMMMM
53 LLLLLLLLLLLLLLLL # eee k kezzek k eek # MMMMMMMMMMMMMMMM
54 LLLLLLLLLLLLLLLL # kee # ###### # eek # MMMMMMMMMMMMMMMM
55 L###########LL LL#keeeeeeeeeeek#MMM MM###########M
56 #aAAAWWAAAag#L L#WAAAAAAaaaaaaagg#M M#aAAAaaagggg#
57 aAAWWAAAAaagg# #aAAWAAAAaaaaaagggg# #aAAaaaggggggg
58 gaAAAAAaaaggg# #gaaaaaaaaaaagggggg# #aaaaagggggggg
59 ##########gg## ##YYYYYYYYYYYYYYYY## ##g###########
60 aAAWAAAaaagg#a agaaaaaaaaYYaaaagagg a#aAAaaagggggg
61 aAAAAaaaagggg# aagaaaaaYYYYYYaagagg #aAaaagggggggg
62 ############g# aaagaaaaYsaasYaaaggg #g############
63 aAAAaaaggggg#a agaagaaaYYaaYYagaggg a#aAaaaggggggg
""")

# The locs: (first column, twist phase, lit or dark), placed by hand. Each loc is four pixels wide and
# twists in four-row beads: a gap tick, the lit turn, its body, the shadowed turn; the right column stays
# dark so the locs part. The near side is lit; the far side and the up-do's right half sit in shadow.
# Placeholder pixels between locs are deep shadow, except the outer columns, where the window shows through.
LIT = ("#ek#", "ksk#", "kee#", "#kk#")
DARK = ("#kk#", "kek#", "kkk#", "##k#")
NEAR_LOCS = [(3, 0, LIT), (7, 2, LIT), (11, 1, LIT)]
FAR_LOCS = [(32, 1, DARK), (36, 3, DARK), (40, 0, DARK)]
UP_LOCS = [(9, 0, LIT), (13, 2, LIT), (17, 1, LIT), (21, 3, LIT), (25, 0, LIT), (29, 2, DARK), (33, 1, DARK),
           (37, 3, DARK)]


def ropes(rows, key, locs):
    g = [list(r) for r in rows]
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == key:
                t = "." if (x <= 2 or x >= 45) else "#"
                for x0, ph, pat in locs:
                    if x0 <= x < x0 + 4:
                        t = pat[(y + ph) % 4][x - x0]
                r[x] = t
    return ["".join(r) for r in g]


BASE = ropes(ropes(ropes(BASE, "L", NEAR_LOCS), "M", FAR_LOCS), "U", UP_LOCS)

# ---------------------------------------------------------------- stamps ('.' keeps the base)
# gold cuffs on a few locs, a loc falling in front of the far temple, sheen dabs on the lit locs
CUFF = P.stamp("""
sYs
YYs
""")
CUFFS = [(4, 22), (8, 34), (12, 47), (4, 46), (33, 26), (37, 42), (41, 50)]
TEMPLE_LOC = P.stamp("""
#ek#
ksk#
kee#
#kk#
#ek#
ksk#
kee#
#kk#
#ek#
.ke#
.#k#
""")
# brows: soft and level, in the skin's line with a shadow under (gentle and alert, as on her map sprite)
BROW_L = P.stamp("""
.kkkkk...
..eeekkk.
""")
BROW_R = P.stamp("""
...kkkk.
.kkkeee.
""")
# eyes: almond, a heavy lash with an outer flick, lilac irises (the darker violet above, lit below), the pupil,
# a catchlight on the upper left; the whites only at the corners
EYE_L = P.stamp("""
..eeeeee..
.k######k.
#########k
#AvW##vvA#
.Avv##vVs.
.sAVVVVA..
..seeees..
""")
EYE_R = P.stamp("""
.eeeee..
k######.
#######k
AvW##vA#
Avv#vVs.
sAVVVA..
.seees..
""")
EYE_L_CLOSED = P.stamp("""
..eeeeee..
.sssSSsss.
ssSSSSSSss
sSSSSSSSss
k#sSSSSs#k
.e##ss##e.
..seeees..
""")
EYE_R_CLOSED = P.stamp("""
.eeeee..
ssSSsss.
sSSSSSss
sSSSSSss
#sSSSs#k
.##ss##.
.seees..
""")
# a broad nose: the bridge lit on the near side, wide wings, the nostrils in line
NOSE = P.stamp("""
.Se....
.Se....
.Sse...
.SSe...
.SSse..
.SSse..
sSSSsez
eSWSSse
kSSSSek
ekkeekk
.eesee.
""")
# full lips, closed and level; the lower lip lit
MOUTH = P.stamp("""
.eekkkee..
ekeeeeeke.
k########k
.esSSSse..
..eeeee...
""")
MOUTH_TALK = P.stamp("""
.eekkkee..
ekeeeeeke.
k#WWWWW##k
.#kkkkk#..
.esRRRse..
..eeeee...
""")

POS = {"brow_l": (13, 21), "brow_r": (27, 21), "eye_l": (12, 23), "eye_r": (27, 23), "nose": (21, 25),
       "mouth": (19, 40), "temple": (33, 12)}


def compose(expr="neutral"):
    g = BASE
    g = P.paste(g, TEMPLE_LOC, *POS["temple"])
    for x, y in CUFFS:
        g = P.paste(g, CUFF, x, y)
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
