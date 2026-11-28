"""Miss Tibbets's 48x64 portrait, version D: a reskin (D-103) on SF2's Mitula, in style A (D-125).

    python3 -I miss_tibbets_d.py          # writes out/miss-tibbets-d-portrait.png (neutral, talking, eyes closed)
    python3 -I miss_tibbets_d.py neutral  # ruled ASCII of one expression

Her A (on Jaro) "doesn't look like a person at all" and her C (drawn from her source) was not liked either.
D stands on the construction of Mitula, Shining Force II's goddess (art-reference/sf2/npcs/npcs.png, the
third portrait row; sheet.EXTRA): a warm, front three-quarter face turned a little toward the text box, lit
from the top-left, with big expressive eyes looking out at the viewer, a long nose drawn as one shadow line
from the brow, a small smiling mouth and a V jaw. Kept from Mitula: the face's construction (its width at
each row, the eye, brow, nose and mouth placement relative to one another, the jaw's curve) and the eye's
build (a heavy lash, the iris on the inner side with its pupil and catchlight, the eye white shaded under the
lid). The whole face is set 5 rows higher than Mitula's, so the chin clears the robe.

Repainted into Miss Tibbets from her source portrait (Archive/.../Monster Portraits/Miss Tibbets.png):
near-black hair swept back to a topknot with a pale blue band and a few loose strands down both sides; long
pointed elf ears; an older face with clean age lines (two across the brow, crow's feet, the lines under the
eyes, the smile's folds and the lines below the mouth's corners), no texture; pale blue eyes under strong dark
brows and a knowing, warm closed smile; a violet robe crossed at the neck with pale lapels and the red-orange
flower pin; a dark night with stars behind. Everything that made Mitula (the blue hair, the tiara, the
earrings, the youth, the sky) is gone.

BASE was laid out in a scratch draft (the hair's streaks, the knot, the ears, the face's spans after
Mitula's, the form shading as hand-placed runs, the strands, the robe and the flower), then pasted here.
The features are stamps; the expressions differ only in the eyes and the mouth.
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
KEY = "miss-tibbets-d"
BASE_SHEET, BASE_MIRROR = "mitula", False
REFS = [
    ("source portrait (read-only)", os.path.join(R.ARCHIVE, "Monster Portraits", "Miss Tibbets.png"), ("h", 256)),
]
D_NOTE = "reskin on SF2's Mitula (style A)"
LINES = ["Rest a while, dear. The", "story will keep, and so", "will I."]

# 15 colours on the Genesis grid. Shared tones: the hair's mid is the night, the irises' rim and the band's
# shadow; the hair's sheen is the eye white's shade, the lapels' shade and the faint stars; the pale blue is
# the irises, the band and a few stars; white is the eye whites, the catchlights, the hair's glints and the
# bright stars; the skin's deep shadow is the flower's shade.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "h": 0x242424,  # hair, near black
    "H": 0x48486C,  # hair mid, the irises' rim, the band's shadow, the night
    "i": 0x9090B4,  # hair sheen, the eye white's shade, the lapels' shade, stars
    "b": 0x90D8FC,  # pale blue: irises, the band, stars
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin mid
    "t": 0xD8906C,  # skin shadow, the lines of her face
    "u": 0xB46C48,  # skin deep shadow, the flower's shade
    "k": 0x6C2424,  # skin line: lids, the mouth, the nostrils
    "W": 0xFCFCFC,  # eye whites, catchlights, glints, stars
    "p": 0x6C24B4,  # robe, violet
    "L": 0xD8B4FC,  # the lapels, the robe's lit edge
    "f": 0xFC4824,  # the flower, red-orange
    "q": 0x482490,  # the robe's folds
}
BACKDROP = P.backdrop([(0, "H")])
DITHER = {}

BASE = P.grid("""
 0 ........ b......h hhhhhhhh hhhhh... .......W ........
 1 ........ ....W..h HWHhihHH Hhhhh... ..b..... ..i.....
 2 .......i .......H HhiHHHhh hHHHh... ........ ........
 3 ...W.... .......h hHHihhhH Hhhhh.i. ........ ........
 4 ........ ........ hhhhHHHh hHHHh... ........ W.......
 5 ........ .b.....h bhhHhhhH Hhhbhhh. ....i... ......b.
 6 ........ .......H hWWbbbbb bHHHHhhh h....... ........
 7 ........ .......h hHHHHHHH HHHhhhhh hh...... .i......
 8 .....W.. ......hh hHHhhhhH HhHhhhhh hhh...i. iWi.....
 9 .#...... .....hhh iihHHhHH hHhiihhh hhhh.... .i......
10 .S#..... ..i..hhi ihiHhhHh HHhhiiHh hhhh.... ......#.
11 .S#..... ....hhii hihihHhh ihihihHH hhhhh... .....S#.
12 .SS#..i. ...hhHHh WhihhWhh ihihhihH Hhhhhh.. .i...S#.
13 ..W#.... ...hHhHH hhihhihh ihihhHhh HHHhhh.. ....St#.
14 ..SS#... ..hhHHhH hhHhhihh ihHHhhHh HhHHhhh. ....Su#.
15 ..SS#... ..hhHHhH hhHhHHhh s#hHhhHH HhhHhhh. ...Su#..
16 ..SSu#.. ..hHHhhH hHHhssss Sssss#Hh hHhHHhh. ...SS#..
17 ...WS#.. .hhHHhHH hhssSSSS SSSSSst# hHHhhHhh ..Sut#..
18 .W.SSu#. .hhHhhHh ssSSSSSS SSSSSSSt t#HhhHhh ..Su#...
19 ...SSu#. .hhHhHhs SSSSSSSS SSSSSSSS St#HhhHh ..SS#..i
20 ...SSut# .hhHhhsS SSSSSSSS SSSSSSSS Sst#HhHh .Sut#...
21 ....WSu# .hhhHsSS SSSSSSSS SSSSSSSS SssthhHh .Sut#...
22 ....SSut #hhiHSSS SSSSSSSS SSSSSSSS SSsshhHh .Su#....
23 ....SSut #hhHsSSS SSSSSSSS SSSSSSSS SSssHh#h Sut#....
24 ....SSut shhHSSSS SSSSSSSS SSSSSSSS SSsstihS utt#b...
25 .b...SSu thHSSSSS SSSSSSSS SSSSSSSS SSssthhS utt#....
26 .....SSu hhHSSSSS SSSSSSSS SSSsSSSS SSsstHhS ut#.....
27 .....SSu hhHSSSSS SSSSSSSS SSSsSSSS SSsstHhs ut#..W..
28 .....SSu hiHSSSSS SSSSSSSS SSssSSSS SSsstHhs ut#.....
29 .....Ssh h#HSSSSS SSSSSSSS SSSSSSSS SSsstHhh ut#.....
30 i.....Sh hHSSSSSS SSSSSSSS SSSSSSSS SSssttHh ut#...i.
31 ......sh hHSSSSSS SSSSSSSS SSSSSSSS SSssttih tt#.....
32 ......sh hHSSSSSS SSSSSSSS SSSSSSSS SSssttHh h#......
33 ....i.sh hHSSSSSS SSSSSSSS SSSSSSSS SSssttHh h#......
34 ......hs hHSSSSSS SSSSSSSS SSSSSSSS SSssttHh h#...i..
35 ......hs hHSSsSSS SSSSSSSS SSSSSSSS sSssttHh h.......
36 ......hs hiSSSsss SSSSSSSS SSSSSSSs ssssttHh h.......
37 ......h. hHsSSsss SSSSSSSS SSSSSSsS SStsttH# h.......
38 ..b...h. hHsSssss sSSSSSSS SSSSSsss Sttsttui hh...W..
39 ......h. hH#sssss SSSSSSSS SSSSSssS sttttu#H hh......
40 ....i.h. hH.#sssS SSSSSSSS SSSSSSSs stttu#.H hh......
41 ...iWii. hH.#sSSS SSSSSSSS SSSSSSss stttu#.H hh......
42 ....i.h. hH.#sSSS SSSSSSSS SSSSSSss stttu#.H hh......
43 .....h.. hH..#sSS SSSSSSSS SSSSSsss sttu#..H hh..i...
44 .....h.. hi..#sSS SSSSSSSS SSSSSsss tttu#..H hh......
45 .....h.. hH...#sS SSSSSSSS SSSSSsss tttu#..H i.h.....
46 ..W..h.. hH...#ss SSSSSSSS SSSSSsss ttu#...H h.h.b...
47 .....h.. hH....#s sSSSSSSS SSSSssst ttu#...H h.h.....
48 .....h.. hH....#s sSSSSSSS SSSSsstt tu#....H h.h.....
49 .....h.. hH.....# ssSSSSSS SSSSsstt tu#....H h.h.....
50 .b...h.. h.H..... #ssSSSSS SSSssstt u#.....H h.....i.
51 ####.h.. .hH..... .#ssSSSS SSSssttu #.....H. h...####
52 pLpp#### .hH..... ..#sssSS SSssttt# ......Hh .###pppp
53 ppLLLppp ####.... ...#ssss ssssss#. ......## #pppppLp
54 LppppLLL LLpp#### ..#tttts sssstuuu #..###pp ppppLppp
55 ppLppppp pppLLLp# LLLittut tttuuuui LL#ppppL ppppppqp
56 ppppqppL ppppppLp #LLLituu uuuuuuiL L#ppfpff pLpqppqp
57 pppppqpp ppqppLpp p#LLLiuu uutuuiLL #ppfffuf pppqpqpp
58 pqpppqpp ppqppppp pp#LLLit ttttiLL# #ppffWSf fpqppqpp
59 pqppppqp pppqpppp pp##LLLi tttiLL#t #pppufff upqppqpp
60 ppqpppqp pppqpppq pp#t#LLL itiLL#tt #pppfufp pqpppqpp
61 ppqppppq pppqpppq pp#tt#LL LiLL#ttt #pppqppp pqppppqp
62 pppqpppq ppppqppp qp#ttt#L iLL#tttt #pppqppp qpppppqp
63 pppqpppp qpppqppp qp#tttti LL#itttt #ppqpppp qpppppqp
""")

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# brows: strong and dark, nearly straight, after the source
BROW_L = P.stamp("""
...hhhhhhh
.hhhHHhhhH
hhh.......
""")
BROW_R = P.stamp("""
hhhhhhh...
HhhhHHhhh.
.......hhh
""")
# eyes, after Mitula's build: the hooded lid's crease (age), a heavy lash with a flick at the outer corner, the
# eye white shaded under the lid, the pale blue iris on the inner side (she looks out at the viewer) with its
# pupil and a catchlight on the lit side, the lower lid raised by the smile; crow's feet at the near corner
EYE_L = P.stamp("""
...ttttttt...
..#########..
t##iiiW##H#..
.t#iWWb##bW#.
..t.iWbbbbW#.
.....tkkkkt..
""")
EYE_R = P.stamp("""
..ttttttt.
.########.
.#W##Hii##
#Wb##bWWi#
#Wbbbbi.t.
.tkkkkt...
""")
# eyes closed: the lid in skin, the lash a line curving down in the middle
EYE_L_CLOSED = P.stamp("""
...ttttttt...
..SSSSSSSSS..
t#sSSSSSSSs..
.t###sSSs##..
..t..####t...
.....tkkkkt..
""")
EYE_R_CLOSED = P.stamp("""
..ttttttt.
.SSSSSSSs.
.sSSSSSSs#
.##sSSs##.
..t####.t.
.tkkkkt...
""")
# nose: Mitula's long shadow line from the brow down the far side, ending in a broad, rounded tip with a sheen
NOSE = P.stamp("""
....s....
....s....
....t....
....t....
....ts...
....ts...
....ts...
...SSt...
..sSWSt..
.sSSSSut.
.ktSSkuu.
..tttt...
""")
# mouth: a knowing, warm closed smile, the far corner a little higher; the talking frame opens it on the teeth
MOUTH = P.stamp("""
.............k
k...........k.
.kkssssssskk..
...kkkkkkkk...
....sSSSSs....
.....tttt.....
""")
MOUTH_TALK = P.stamp("""
.............k
k...........k.
.kkssssssskk..
..kkkkkkkkkk..
..kWWWWWWWWk..
...k######k...
....ksSSsk....
.....tttt.....
""")
POS = {"brow_l": (10, 25), "brow_r": (29, 25), "eye_l": (9, 28), "eye_r": (29, 28), "nose": (22, 31),
       "mouth": (19, 44)}
LINES_AGE = [  # age lines: (x, y, keys)
    (16, 19, "ttt.tt"), (25, 19, "tttt"), (31, 19, "uu"),
    (14, 21, "tt.ttt"), (23, 21, "ttttt"), (30, 21, "u.uu"),
    (22, 40, "t"), (21, 41, "t"), (20, 42, "t"), (19, 43, "t"), (18, 44, "t"),  # smile fold, near
    (30, 40, "u"), (31, 41, "u"), (32, 42, "u"), (33, 43, "u"),  # smile fold, far
    (17, 47, "t"), (17, 48, "t"), (33, 46, "u"), (33, 47, "u"),  # the lines below the mouth's corners
    (13, 35, "ttt"), (31, 35, "ttt"), (15, 36, "ss"), (32, 36, "ss"),  # under the eyes
    (10, 28, "t"), (9, 33, "t"), (38, 33, "u"),  # crow's feet
]




def compose(expr="neutral"):
    g = list(BASE)
    for x, y, s in LINES_AGE:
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


EXPRS = R.EXPRS
frames, images, main = R.bind(globals())

if __name__ == "__main__":
    R.cli(globals())
