"""Miss Tibbets's 48x64 portrait, version C: the middle-ground style, drawn from her source portrait.

    python3 -I miss_tibbets_c.py         # writes out/miss-tibbets-c-portrait.png (neutral, talking, eyes closed)
    python3 -I miss_tibbets_c.py neutral # ruled ASCII of one expression

Version A (miss_tibbets.py, a reskin on SF2's Jaro) was turned down. C follows the style the heroes' C
established: version A's clean SF2 look (crisp clusters, readable eyes, flat lit planes, coloured outlines),
light from the top-left (the game's rule), a slight turn toward the text box, and one clean two-tone shadow
side, with no dither. The likeness comes from her source portrait, downscaled to this crop as an underlay
(guide.py, GUIDE below; never pasted): an old elf woman's near-frontal face, the hair pulled back to a
topknot with a pale blue band, long ears out at both sides, dark brows, pale blue smiling eyes, a broad nose,
a wide closed smile, the purple robe crossed at the neck and the orange flower at the far shoulder, on a
starry night. Her age is carried by a few deliberate lines (two across the brow, crow's feet, the line under
each eye, the smile's fold, the neck's lines), not by texture.

BASE was laid out in a scratch draft, every row keyed by hand as runs or literal strings, and pasted here;
the features are stamps.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as R  # noqa: E402
import pgrid as P  # noqa: E402

OUT = R.OUT
NAME = "Miss Tibbets"
KEY = "miss-tibbets-c"
BASE_SHEET, BASE_MIRROR = None, False
GUIDE = ("tib", 66, 39, 282)  # guide.py: the source portrait, crop x, y, width (source px)
REFS = [
    ("source portrait (read-only)", os.path.join(R.ARCHIVE, "Monster Portraits", "Miss Tibbets.png"), ("h", 256)),
]
A_NOTE = "reskin on SF2's Jaro, mirrored (turned down)"
C_NOTE = "the middle-ground style, from her source portrait"
LINES = ["Rest a while, dear. The", "story will keep, and so", "will I."]

# 15 colours on the Genesis grid. Shared tones: the topknot's band is also her irises and a star; the skin's
# line is the flower's heart; white is the eye white, the catchlight, the band's glint and the stars; the
# robe's shadow is the backdrop's lower band.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "h": 0x242424,  # hair, near black
    "H": 0x48486C,  # hair sheen
    "i": 0x9090B4,  # hair's brightest sheen
    "b": 0x6CB4FC,  # the topknot's band, pale blue irises, a star
    "S": 0xFCD890,  # skin light, warm
    "s": 0xD8B46C,  # skin mid
    "t": 0xB48C48,  # skin shadow, the lines of her face
    "k": 0x6C4824,  # skin line: contour, lids, the mouth, the flower's heart
    "W": 0xFCFCFC,  # eye whites, catchlights, stars
    "p": 0x6C2490,  # robe
    "P": 0xB46CD8,  # robe's edge, lit
    "q": 0x48246C,  # robe's shadow, the backdrop's lower band
    "f": 0xFC6C24,  # the flower
    "n": 0x242448,  # backdrop: night
}
BACKDROP = P.backdrop([(0, "n"), (36, "q")])
DITHER = {}

BASE = P.grid("""
 0 ....#Hii HHhhh#.. ....W... ........ ....i... ..W.....
 1 ...#HiiH HHhhh#.. .b...... ......b. ........ ........
 2 ...#HHiH Hhhhh#.. ........ .W...... ......i. ....#s#.
 3 ...#HhHH hhhhh#.. #ihhhhhH hhhhhHhh h#...... ....#s#.
 4 .i..#bWb bbbbb##h hhihhhhh HhhhhhHh hhh#.... ...#ss#.
 5 .....#bb bbbbb#Hh hhhihhhh hHhhhhhH hhhhh#.. ...#ts#.
 6 ......#h ihhhhhih hhhhihhh hhHhhhhh Hhhhhh#. ..#tss#h
 7 ..W..... .#hhhhhi hhhhhihh hhhHhhhh hHhhhhhH h##tss#.
 8 ........ #hihhhhh ihhhhhHh hhhhHhhh hhHhhhhh #.ttss#.
 9 ........ #hhHhhhh hHhhhhhH hhhhhHhh hhhHhhhh h#ttss#.
10 #......# hhhhHhhh hhHhhhhh HhhhhhHh hhhhHhhh ##ttss#.
11 #S#...#H hhhhhHhh hhhHhhhh hHhhhhhH hhhhhHh# #ttss#..
12 #Ss##hhh HhhhhhHh hhhhHhhh hhHhhhhh HhhhhhHh #ttss#..
13 #SsS#hhH hhssssss ssssssss ssssssss ssssstth #tss#...
14 #SssS#hH hkSSSSSS SSSSSSSS SSSSSSSS SSsssttk #tss#...
15 .#SssS#H hkSSSSSS SSSSSSSS SSSSSSSS SSsssttk #tss#...
16 .#StsS#H hkSSSSSS SSSSSSSS SSSSSSSS SSsssttk #ts#hh..
17 b#StssS# hkSSSSSt tttttSSS tttttttt SSsssttk #ts#hh..
18 ..#StssS #kSSSSSS SSSSSSSS SSSSSSSS SSsssttk #ts#hh..
19 ..#StssS #kSSSSSS SSSSSSSS SSSSSSSS SSsssttk #ts#hh..
20 ...#Stss SkSSSSSS StttttSS SStttttt tSsssttk ts#hhh..
21 ...#Stss SkSSSSSS SSSSSSSS SSSSSSSS SSsssttk ts#hhhW.
22 ....#Sts SkSSSSSS SSSSSSSS SSSSSSSS SSsssttk ts#hhh..
23 ....#Sts SkSSSSSS SSSSSSSS SSSSSSSS SSsssttk s#Hhhh..
24 ..hh#Sts SkSSSSSS SSSSSSSS SSSSSSSS SSsssttk t#Hhhh..
25 ..hhH#St skSSSSSS SSSSSSSS SSSSSSSS SSsssttk hhHhhh..
26 .HhhH#St skSSSSSS SSSSSSSS SSSSSSSS SSsssttk hhHhhh..
27 .HhhHh#S tkSSSSSS SSSSSSSS SSSSSSSS Sssssttk hhHhhh..
28 .HhhHh#S tkSSSSSS SSSSSSSS SSSSSSSS Sssssttk hhHhhh.i
29 hHhhHh#S tkSSSSSS SSSSSSSS SSSSSSSS Sssssttk hhHhhh..
30 hHhhHh#S tkSSSSSS SSSSSSSS SSSSSSSS Sssssttk hhHhhh..
31 hHhhHhh# SkSSSSSS SSSSSSSS SSSSSSSS sssstttk hhHhhh..
32 hHhhHhh# SkSSSSSS SSSSSSSS SSSSSSSS sssstttk hhHhhh..
33 hHhhHhh# SkSSSSSS SSSSSSSS SSSSSSSS sssstttk hhHhhh..
34 hHhhHhhH #kSSSSSS SSSSSSSS SSSSSSSS sssstttk hhHhhhb.
35 hHhhHhhH hkSSSSSS SSSSSSSS SSSSSSSS sssstttk hhHhhh..
36 hHhhHhhH hkSSSSSS SSSSSSSS SSSSSSSS sssstttk hhHhhh..
37 hHhhHhhH hkSSSSSt SSSSSSSS SSSSSSSS sssttttk hhHhhh..
38 hHhhHhhH hkSSSStS SSSSSSSS SSSSSSSS sssttttk hhHhhh..
39 hHhhHhhH hkSSStSS SSSSSSSS SSSSSSSS sssttttk hhHhhh..
40 hHhhhHhH hhkSSStS SSSSSSSS SSSSSSSS sssttttk hhHhhh..
41 hHhhhHhH hhkSSStS SSSSSSSS SSSSSSSs ssttttkh hhHhhh.W
42 hHhhhHhH hhhkSStS SSSSSSSS SSSSSSSs ssttttkh hhHhhh..
43 hHhhhHhH hhhkSStS SSSSSSSS SSSSSSss sttttkhh hhHhhh..
44 hHhhhHhH hhhhkSSt SSSSSSSS SSSSSSss sttttkhh hHhhh...
45 hHhhhHhH hhhhkSSS tSSSSSSS SSSSSsss ttttkhhh hHhhh...
46 hHhhhHhh HhhhhkSS SSSSSSSS SSSSSSSS ssttkhhh hHhhh...
47 hHhhhHhh HhhhhkSS SSSSSSSS SSSSSSSs sttkhhhh hHhh..i.
48 hHhhhHhh HhhssskS SSSSSSSS SSSSSSss ttkhhHhh hHh.....
49 hHhhhHhh Hhhssssk SSSSSSSS SSSSSsst tkhHhhhh hH......
50 hHhhhHhh Hhhsssss kSSSSSSS SSSSsstt khhHhhhh h.......
51 hHhhhHhh H#pPsstt ttksSSSS SSSssttk tttttPq# hHhhhh..
52 hHhhhHhh H#ppPsst ttttksss sstttktt ttttPqq# hHhhhh..
53 hHhhhHhh H#pppPss tttttkkk kkkkkttt tttPqqq# hHhhhh..
54 hHhhhHhh H#ppppPs sttttttt tttttttt tttPqqqq hHhhhh..
55 hHhhhHhh H#pqpppP sskttttt ttkttttt ttPqqqqq hHffhh..
56 hHhhhHhh H#pppppp Psstkttt tktttttt tPqpqqqq fSfffh..
57 hHhhhHhh H#ppqppp pPsktttt kkttkttt Pqqqqqqf Sffkff..
58 hHhhhHhh H#pppppp ppPsttkt tttktttP qqpqqqfS ffkkfff.
59 hHhhhHhh H#pppqpp pppPsttt ktttttPq qqqqqqqf fkkkkfff
60 hHhhhHhh H#pppppp ppppPstk ttkttPqq qpqqqqff ffkkfff.
61 hHhhhHhh H#ppppqp pppppPst tkttPqqq qqqqqqqf ffkffk..
62 hHhhhHhh H#pppppp ppppppPs tktPqqqq pqqqqqqq fkffff..
63 hHhhhHhh H#pppppq pppppppP stPqqqqq qqqqqqqq .kkk....
""")

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# brows: dark and strong, nearly straight, the inner ends a little lower
BROW_L = P.stamp("""
..hhhhhhhh.
hhhhHHhhhh.
""")
BROW_R = P.stamp("""
.hhhhhhh..
.hhhHHhhhh
""")
# eyes: kind and smiling, the lower lid raised, a two-row lash, pale blue irises turned toward the text box,
# the catchlight on the lit (upper left) side, crow's feet at the outer corner, the line under the eye
EYE_L = P.stamp("""
...ttttt..
..#######.
k#########
.#WWbW#b#.
k.tWbbbt..
...ttttt..
""")
EYE_R = P.stamp("""
..ttttt...
.#######..
#########k
.#WWbW#b#.
.tWbbbt..k
..ttttt...
""")
EYE_L_CLOSED = P.stamp("""
...ttttt..
..SSSSSSS.
k.SSSSSSS.
.#SSSSSS#.
k.##SS##..
...ttttt..
""")
EYE_R_CLOSED = P.stamp("""
..ttttt...
.SSSSSSs..
.SSSSSSs.k
.#SSSSs#..
..##ss##.k
..ttttt...
""")
# nose: broad, lit on its left, its shadow side and the shadow under it on the right and below
NOSE = P.stamp("""
...Ss....
...Ss....
...SSs...
...SSs...
..SSSSs..
.sSWSSst.
.tkSSSkt.
..tttttt.
""")
# mouth: a wide closed smile, the corners lifted high, the lower lip lit
MOUTH = P.stamp("""
k................k
kk.ssssssssssss.kk
.kkkkkkkkkkkkkkkk.
...sSSSSSSSSSSs...
.....ssssssss.....
""")
MOUTH_TALK = P.stamp("""
k................k
kk.ssssssssssss.kk
.kkkkkkkkkkkkkkkk.
..kWWWWWWWWWWWWk..
...k##########k...
....kssSSSSssk....
......ssssss......
""")
POS = {"brow_l": (11, 24), "brow_r": (28, 24), "eye_l": (12, 26), "eye_r": (29, 26), "nose": (21, 31),
       "mouth": (16, 40)}


def compose(expr="neutral"):
    g = P.paste(BASE, BROW_L, *POS["brow_l"])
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


EXPRS = R.EXPRS
frames, images, main = R.bind(globals())

if __name__ == "__main__":
    R.cli(globals())
