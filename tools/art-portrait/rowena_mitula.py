"""Lady Rowena's 48x64 dialogue portrait on Mitula's construction: turned down and unused, kept as a record (the
user: "horrendous. It's like the agent didn't understand that Mitula has her head tilted down"). The shipped portrait
is rowena.py (the Eric pass, D-165). The lesson: it kept Mitula's row spans but drew a level face, so the features
sat where a tilted-down head puts them and read wrong. Three expressions as palette-keyed grids.

    python3 -I rowena_mitula.py          # writes out/rowena-mitula-portrait.png (neutral, talking, eyes closed)
    python3 -I rowena_mitula.py neutral  # ruled ASCII of one expression

A reskin (D-103) on the construction of Mitula, Shining Force II's goddess (art-reference/sf2/npcs/npcs.png;
sheet.EXTRA): a woman's front three-quarter face, its width at each row, the eye, brow, nose and mouth placement and
the V jaw's curve, set 5 rows higher than Mitula's so the chin clears the collar, as Miss Tibbets D (who shares the
base) does. The face's spans were taken from Tibbets D's grid, which records them; nothing else of hers is used.

Kept from pass 2 (the Eric pass, rowena.py) and her approved map sprite (D-158): her deep brown skin, the rope
locs falling both sides and the up-do with its gold tie, the lilac eyes, the soft brows in the skin's line, the silver
plate collar with the gold emblem, and the stained-glass window. New in pass 3, against the flatness the user saw: the
face modelled in five tones of her ramp (the lit plane of the forehead, cheekbone and nose bridge; the mid; the
shadow side; the hollows under the cheekbones, the eye sockets and under the lower lip; a warm bounce along the jaw's
shadow side), and the V jaw. Distinct from Tibbets at 1x: the skin, the locs and up-do, the plate, the lilac eyes,
a level young mouth, short ears and the window.

BASE was laid out by a scratch script (the spans after Tibbets D's grid, the locs and ears as placeholders, the face's
tones ranked from a lit ellipsoid with hand-placed cheekbone, socket, nose and lip terms), then pasted here. Keys x and
z are hand-placed dither (pgrid.dither).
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
KEY = "rowena-mitula"
SHEET_KEY = "townsfolk-rowena-mitula"
BASE_SHEET, BASE_MIRROR = "mitula", False
REFS = [
    ("character art (read-only)", os.path.join(K.ARCHIVE, "Monster Portraits", "Rowena Portrait.png"), ("h", 256)),
    ("the user's sprite of her (read-only)", os.path.join(K.ARCHIVE, "Monster Sprites", "Rowena South.png"), ("h", 160)),
    ("her map sprite (approved, D-158) at 4x", os.path.join(K.MAP_OUT, "npc-rowena-map.png"), ("k", 4)),
]
LINES = ["The Empire is at war. My", "brothers have every ship and", "every sail. None will come."]
BEFORE_STRIP = os.path.join(HERE, "..", "..", ".snaps", "art", "portrait", "townsfolk-rowena-portrait-pass1-frames.png")
BEFORE_LABEL = "pass 2, on Eric"
ALSO_AGAINST = ["miss-tibbets-d"]  # Miss Tibbets D shares the base: the sheet reports Rowena against her too

# 15 colours on the Genesis grid. Shared tones: the locs are the ink, the skin's line and the skin's shadow (a dark
# brown rope lit warm), the sheen on a lit loc is the skin's mid; the plate's light is the eye white; the lilac is also
# the window's violet panes; the window's red is also the tongue.
PAL = {
    "#": 0x240000,  # ink, a warm black; the locs' darkest
    "g": 0x48486C,  # plate dark
    "a": 0x6C6C90,  # plate mid
    "A": 0xB4B4D8,  # plate light, eye whites
    "W": 0xFCFCFC,  # plate glint, catchlights
    "S": 0xD8906C,  # skin, the lit plane
    "s": 0xB46C48,  # skin mid, gold shade; a lit loc's sheen
    "e": 0x904824,  # skin shadow; the locs' lit strands
    "q": 0x6C2424,  # skin deep shadow: under the jaw, the sockets' depth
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
 0 ...............UUUUUUUUUUUUUU...................
 1 ...............UUUUUUUUUUUUUU.....U.............
 2 ...............UUUUUUUUUUUUUU...................
 3 ...............UUUUUUUUUUUUUU.U.................
 4 ................UUUUUUUUUUUUU...................
 5 ...............UUUUUUUUUUUUUUUU.................
 6 LLLLLLLLL......UUYYYYYYYYUUUUUUUU.......MMMMMMMM
 7 LLLLLLLLL......UUUUUUUUUUUUUUUUUUU......MMMMMMMM
 8 LLLLLLLLL......UUUUUUUUUUUUUUUUUUUU.....MMMMMMMM
 9 LLLLLLLLLLLLLLLLLLLLLLLLMMMMMMMMMMMMMMMMMMMMMMMM
10 LLLLLLLLLLLLLLLLLLLLLLLLMMMMMMMMMMMMMMMMMMMMMMMM
11 LLLLLLLLLLLLLLLLLLLLLLLLMMMMMMMMMMMMMMMMMMMMMMMM
12 LLLLLLLLLLLLLLLLLLLLLLLLMMMMMMMMMMMMMMMMMMMMMMMM
13 LLLLLLLLLLLLLLLLLLLLLLLLMMMMMMMMMMMMMMMMMMMMMMMM
14 LLLLLLLLLLLLLLLLLLLLLLLLMMMMMMMMMMMMMMMMMMMMMMMM
15 LLLLLLLLLLLLLLLLLLLLLLLLx#MMMMMMMMMMMMMMMMMMMMMM
16 LLLLLLLLLLLLLLLLLLLLSSSSSxxss#MMMMMMMMMMMMMMMMMM
17 LLLLLLLLLLLLLLLLLLSSSSSSSxxssss#MMMMMMMMMMMMMMMM
18 LLLLLLLLLLLLLLLLSSSSSSSSSSxsssssz#MMMMMMMMMMMMMM
19 LLLLLLLLLLLLLLLSSSSSSSSSSSxxsssszz#MMMMMMMMMMMMM
20 LLLLLLLLLLLLLLSSSSSSSSSSSSSxsssszze#MMMMMMMMMMMM
21 LLLLSSz#LLLLLSSSSSSSSSSSSSSxsssszzeeMMMMMSze#MMM
22 LLLLSSze#LLLLSSSSSSSSSSSSSxxssssszzeMMMMMSz#MMMM
23 LLLLSSze#LLLSSSSSSSSSSSSSSxxssssszzeMM#MSze#MMMM
24 LLLLSSzesLLLSSSSSSSSSSSSSSxxssssszzeeMMqzee#MMMM
25 LLLLLSSzeLLSSSSSSSSSSSSSSSxxssssszzeeMMqzee#MMMM
26 LLLLLSSzLLLSSSSSSSSSSSSSSSxxssssszzeeMMqze#MMMMM
27 LLLLLSSzLLLSSSSSSSSSSSSSSSxxssssszzeeMMqze#MMSMM
28 LLLLLSSzLLLSSSSSSSSSSSSSSxxsssssszzeeMMqze#MMMMM
29 LLLLLSsLL#LSSSSSSSSSSSSSSxxsssssszzeeMMMze#MMMMM
30 LLLLLLSLLLxSSSSSSSSSSSSSSxsssssszzzeeqMMze#MMMMM
31 LLLLLLLLLLxSSSSSSSSSSSSSSxsssssszzzeeeMMMMMMMMMM
32 LLLLLLLLLLxSSSSSSSSSSSSSSssssssszzzeeeMMMMMMMMMM
33 LLLLLLLLLLxSSSSSSSSSSSSSSsssssssszzeeeMMMMMMMMMM
34 LLLLLLLLLLxSSSSSSSSSSSSSSsssssssszzeeeMMMMMMMMMM
35 LLLLLLLLLLxSSSSSSSSSSSSSxsssssssszzeeqMMMMMMMMMM
36 LLLLLLLLLLxSSSSSSSSSSSSSxsssssssszzeeqMMMMMMMMMM
37 LLLLLLLLLLxSSSSSSSSSSSSSxsssssssszzeeqM#MMMMMMMM
38 LLLLLLLLLLsxSSSSSSSSSSSSxsssssssszzeeqqMMMMMMMMM
39 LLLLLLLLLL#xSSSSSSSSSSSSxsssssssszzeeq#MMMMMMMMM
40 LLLLLLLLLLL#SSSSSSSSSSSSxssssssszzees#MMMMMMMMMM
41 LLLLLLLLLLL#xSSSSSSSSSxxxsssssszzeees#MMMMMMMMMM
42 LLLLLLLLLLL#xxxxxxxxSxxxxsssssszeeess#MMMMMMMMMM
43 LLLLLLLLLLLL#xxxxxxxxxxxssssssszzees#MMMMMMMMMMM
44 LLLLLLLLLLLL#xxxxSSSxxxxssssssszzees#MMMMMMMMMMM
45 LLLLLLLLLLLLL#xxxSxxxxxssssssszzzess#MMMMMMMMMMM
46 LLLLLLLLLLLLL#xxxxxxxxsssssssszzees#MMMMMMMMMMMM
47 LLLLLLLLLLLLLL#xxxxxxxssssssszzzess#MMMMMMMMMMMM
48 LLLLLLLLLLLLLL#ssxxxssssssssszzees#MMMMMMMMMMMMM
49 LLLLLLLLLLLLLLL#sssssssssssszzzess#MMMMMMMMMMMMM
50 LLLLLLLLLLLLLLLL#sssssssszzzzzess#MMMMMMMMMMMMMM
51 LLLLLLLLLLLLLLLLL#sssssssszzzess#MMMMMMMMMMMMMMM
52 LLLLLLLLLLLLLLLLLL#sssssszzzess#MMMMMMMMMMMMMMMM
53 LLLLLLLLL###LLLLLLL#sssszzzees#MMMMMMM##MMMMMMMM
54 LLLLLLLLLLLL####LL#zzzzzzeeeqqqs#MM###MMMMMMMMMM
55 .###########ek###keeeeeeeeeeek###kk############.
56 #aAAAWWAAAag#k##WAAAAAAaaaaaaagg#ek#aAAAaaagggg#
57 aAAWWAAAAaagg##aAAWAAAAaaaaaagggg##aAAaaaggggggg
58 gaAAAAAaaaggg##gaaaaaaaaaaagggggg##aaaaagggggggg
59 ##########gg####YYYYYYYYYYYYYYYY####g###########
60 aAAWAAAaaagg#aagaaaaaaaaYYaaaagagga#aAAaaagggggg
61 aAAAAaaaagggg#aagaaaaaYYYYYYaagagg#aAaaagggggggg
62 ############g#aaagaaaaYsaasYaaaggg#g############
63 aAAAaaaggggg#aagaagaaaYYaaYYagaggga#aAaaaggggggg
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
# gold cuffs on a few locs
CUFF = P.stamp("""
sYs
YYs
""")
CUFFS = [(4, 36), (7, 46), (3, 14), (41, 36), (37, 46), (42, 13)]
# brows: soft and level, in the skin's line with a shadow under (gentle and alert, as on her map sprite)
BROW_L = P.stamp("""
....ekkkkk
.ekkkeee..
""")
BROW_R = P.stamp("""
kkkkke....
..eeekkke.
""")
# eyes, after Mitula's build: a heavy lash with a flick at the outer corner, the eye white shaded under the lid, the
# lilac iris on the inner side (she looks out at the viewer) with its pupil and a catchlight on the lit side, the
# lower lid; a soft crease above (young: the skin's mid, no age lines)
EYE_L = P.stamp("""
...sssssss...
..#########..
e##aaaW##v#..
.e#aAvV##VA#.
..e.aAVVVVA#.
.....ekkkke..
""")
EYE_R = P.stamp("""
..sssssss.
.########.
.#W##vaa##
#Av##VAAa#
#AVVVVa.e.
.ekkkke...
""")
EYE_L_CLOSED = P.stamp("""
...sssssss...
..SSSSSSSSS..
e#sSSSSSSSs..
.e###sSSs##..
..e..####e...
.....ekkkke..
""")
EYE_R_CLOSED = P.stamp("""
..sssssss.
.sSSSSSSs.
.sSSSSSSs#
.##sSSs##.
..e####.e.
.ekkkke...
""")
# a broad nose on Mitula's line: the bridge lit on the near side, the far side in shadow, wide wings, the nostrils
NOSE = P.stamp("""
....s....
...Se....
...Se....
...See...
...Sse...
...SSe...
..SSSse..
..SSSSe..
.sSSSSse.
sSkSSSkez
.eekeekk.
..eeeee..
""")
# full lips, closed and level (stern and young); the lower lip lit, its shade below. Talking opens on the teeth.
MOUTH = P.stamp("""
.eekkkkee..
ekeeeeeeke.
k#########k
.esSSSSse..
..qeeeeq...
""")
MOUTH_TALK = P.stamp("""
.eekkkkee..
ekeeeeeeke.
k#WWWWWW##k
.#kkRRkk#..
.#kRRRRk#..
.esSSSSse..
..qeeeeq...
""")
POS = {"brow_l": (10, 25), "brow_r": (29, 25), "eye_l": (9, 28), "eye_r": (29, 28), "nose": (21, 31),
       "mouth": (20, 44)}


def compose(expr="neutral"):
    g = BASE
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
