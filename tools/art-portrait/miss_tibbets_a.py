"""Miss Tibbets's 48x64 portrait, version A (pass 1, hand-built): a record. Turned down by the user ("doesn't
look like a person at all"); her shipped portrait is version D (miss_tibbets_d.py, via miss_tibbets.py).

    python3 -I miss_tibbets_a.py         # writes out/miss-tibbets-a-portrait.png (neutral, talking, eyes closed)
    python3 -I miss_tibbets_a.py neutral # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Jaro, mirrored: a strong three-quarter head turned
toward the text box, lit from the side, with a long pointed ear sweeping out on the near side and the far
contour in near profile (brow, nose, lips, chin). It replaces the 64x96 busts the user turned down, which
were frontal and flat. Everything that makes the character is repainted; see README.md for the record.

BASE was laid out in a scratch draft from hand-chosen outlines (hair and topknot, ears, face, robe) with the
side light's terminator down the far cheek, then pasted here. The features and wrinkles are stamps.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import pgrid as P  # noqa: E402

OUT = os.path.join(HERE, "out")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ISH = os.path.join(ROOT, "ishetar")

NAME = "Miss Tibbets"
KEY = "miss-tibbets-a"
BASE_SHEET, BASE_MIRROR = "jaro", True
REFS = [
    ("source portrait (read-only)", os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets",
                                                 "Monster Portraits", "Miss Tibbets.png"), ("h", 256)),
    ("the 64x96 bust she replaces, at 2x", os.path.join(ISH, ".snaps", "art", "bust-miss-tibbets.png"), ("k", 2)),
]
LINES = ["Rest a while, dear. The", "story will keep, and so", "will I."]

# 15 colours on the Genesis grid. Shared tones: the topknot's band is also her irises and a star; the skin's
# line is the flower's stem; white is the eye white, the catchlight, the band's glint and the stars.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "h": 0x242424,  # hair, near black
    "H": 0x48486C,  # hair sheen
    "i": 0x9090B4,  # hair's brightest sheen
    "u": 0x6CB4FC,  # the topknot's band, pale blue irises, a star
    "S": 0xFCD890,  # skin light, warm
    "s": 0xD8B46C,  # skin mid
    "t": 0xB48C48,  # skin shadow, wrinkles on the lit side
    "k": 0x6C4824,  # skin line: wrinkles, lids, the mouth
    "W": 0xFCFCFC,  # eye whites, catchlights, stars
    "p": 0x6C2490,  # robe
    "P": 0xB46CD8,  # robe's edge, lit
    "q": 0x482448,  # robe, shadow
    "f": 0xFC6C24,  # the flower
    "n": 0x242448,  # backdrop: night
}
BACKDROP = P.backdrop([(0, "n")])

BASE = P.parse("""
 0 .............hhiHHHHihhhhihhhhhhhhHh#...........
 1 .............hhHiHHHHihhhhihhhHhhhhh#...........
 2 .......W....hhHHHiHHHhihhhhihHhhhhHh#...........
 3 ............hhHHHHiHHhhihhhhihhhhHhhh#....W.....
 4 ...........hhhiHHHHiHhhhihhhhhhhhhhhh#..........
 5 ...u.......hhhhiHHHHihhhhihhHhhhhHhhh#..........
 6 ..........hHhhiHiHHHHihhhhihhhhhHhhhh#..........
 7 ..........hhhhhHuuWuuWuuWuuhHhhhhhhhHh#.........
 8 .........hhhhhHuuuuuuuuuuuuuhhhhHhhhhh#.........
 9 .........hihhihhhhHhhhhhhhihhhhHhhhhhh#.W.......
10 ........hhHhhhhhhhhhhhhhhhhHhhhhhhhHhh#.......t.
11 ........hhihhHhhhhHhhihhhhHhhhhHhhhhhh#......t..
12 #.......hhHhihhhhHhhhhHhhihhhhHhhhhHh#......tt..
13 ##......hhihhHhhihhhhHhh#hHhhhhhhhHhh#.....tt...
14 .k#....hHhHhHhhhSSSSSSSssssssttt#h#hh#....ttt...
15 .kS#...hHhhihhhhSSSSSSSsssssstttt#.###...ttt.u..
16 .#sS#..hhhHhHhhhSSSSSSSsssssstttt#...#..ttt.....
17 ..kSS#.hHhiHhhhhSSSSSSSssssssttttt#....tttt.....
18 ..kSSSkiHhHHhhHSSSSSSSSsssssstttttt#..tttt......
19 ..kSSSStHhhHhHHSSSSSSSSsssssstttttt#..tttt......
20 ..#SSsSsthHHhi#SSSSSSSSsssssstttttt#..ttt.......
21 ...kSssSStiHh#.SSSSSSSSsssssstttttt#..tt........
22 ...#SsssStHhh#.SSSSSSSSsssssstttttt#.tt.........
23 ....kSstSStHh#.SSSSSSSSsssssstttttt#.tt.........
24 ....#SSstSSthiSSSSSSSSSssssssttttttttt..........
25 .....kSsssSsthSSSSSSSSSsssssstttttt#............
26 .....#SSstsSS#SSSSSSSSSsssssstttttt#............
27 ......kSsssSS#SSSSSSSSSssssssttttt#.........W...
28 ......kSsstsS#SSSSSSSSSssssssttttt#.............
29 ......hsSsssS#SSSSSSSSSsssssstttttt#............
30 .....hhtSSstS#SSSSSSSSSSssssssttttt#............
31 .....hhhSSstS#SSSSSSSSSSsssssstttttt#...........
32 .....hhitSSsssSSSSSSSSSSsssssstttttt#...........
33 .....hhHHSSSssSSSSSSSSSSssssssttttttt#..........
34 .....hhihtSsSSSSSSSSSSSSssssssttttttt#..........
35 .....hhHHhsSSSSSSSSSSSSSsssssstttttttt#.........
36 .....hhiHhtS##SSSSSSSSSSsssssstttttttt#.........
37 .....hhHHhh#..SSSSSSSSSSssssssttttttttt#........
38 .....hhhhhH#..SSSSSSSSSSsssssstttttttt#.......u.
39 .....hhHHhi#..#SSSSSSSSSssssssttttttt#..........
40 ....hHhHHhH#...SSSSSSSSSsssssstttttt#...........
41 ....hHhHHh#....SSSSSSSSSsssssstttttt#...........
42 ....hHhhHh#....SSSSSSSSSsssssstttttt#...........
43 ....hHhHHh#....#SSSSSSSSssssssttttttt#..........
44 ....hHhHHh#.....SSSSSSsssssstttttttt#...........
45 ....hHhHhh#.....SSSSSSsssssstttttttt#....u......
46 ....hhhHH#......#SSSSSsssssstttttttt#...........
47 ...hHHhHH#.......SSSSSssssssttttttt#............
48 ...hHHhHH#.......#SSSSssssssttttttt#............
49 ...hHHhhh#........#SSSssssssttttttt#............
50 ...###hH#..........SSSsssssstttttt#.............
51 ......###..........#SSsssssstttttt#.............
52 ........#...#......s##sssssstttt##..............
53 ......qqpqqqPq#....sss#sssssttt#...............q
54 qqqqqqppppppPpPq#..ssss##s#####t........qqqqqqqp
55 PppppppppppPppppPqqssssss#tttttt.qqqqqqqpppqpppp
56 ppppppppppPpppppppPPqqqqqqqqqqqqqpppppqpppppqppp
57 pppppppppPpppppppppqPPqqqqqqqqqqpqpppfpfpppppqpp
58 ppppppppPppppppppppPqqPPqqqqqqqpppqpfWfffpppppqp
59 pppppppPppppppppppPpqqqqPPqqqqpppppqpfffpqpppppq
60 ppppppPppppppppppPppqqqqqqPPqpqpppppqpkpppqppppp
61 pppppPppppppppppPppppqqqqqqqPPpqpppppqpppppqpppp
62 ppppPppppppppppPpppppqqqqqqpppPPqpppppqpppppqppp
63 pppPppppppppppPpppppppqqqqpqpppppqpppppqpppppqpp
""", h=64)

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
BROW_L = P.stamp("""
..kkkk..
kk....k.
""")
BROW_R = P.stamp("""
.kkk.
k...k
""")
# eyes: the near eye larger, the far eye small beside the nose's bridge; pale blue, kind, the catchlight
# on the upper left (the light's side), a soft lower lid
EYE_L = P.stamp("""
...tttt.
..######
.##Wu##k
#WWuuuWk
.kWuuWk.
..kkkk..
""")
EYE_R = P.stamp("""
.ttt.
#####
#uW##
#uuW#
.kkk.
""")
EYE_L_CLOSED = P.stamp("""
...tttt.
..ssssss
.sSSSSSs
#sSSSSs#
.##ss##.
...##...
""")
EYE_R_CLOSED = P.stamp("""
.ttt.
.sss.
sSSs#
.##k.
.....
""")
# the nose: a lit ridge down to the tip on the far contour, the nostril, the shadow under it
NOSE = P.stamp("""
.st.
.st.
.st.
sst.
sstk
.kk.
""")
# a kind smile, its corner deepened on the near side
MOUTH = P.stamp("""
k.......k
.kkkkkkk.
..ttttt..
""")
MOUTH_TALK = P.stamp("""
k.......k
.kkkkkkk.
.kWWWWWk.
.k#####k.
.kk#f#kk.
..kkkkk..
...ttt...
""")
# wrinkles: lines across the brow, crow's feet, the smile's fold, the bags, the neck
WRINKLES = ([(x, 17, "t") for x in range(18, 23)] + [(x, 19, "t") for x in range(20, 27)] +
            [(x, 21, "t") for x in range(17, 21)] +
            [(15, 28, "k"), (15, 30, "k"), (16, 32, "k"), (14, 31, "t"),
             (31, 38, "k"), (30, 39, "k"), (30, 40, "k"), (29, 41, "k"), (28, 42, "k"),
             (18, 34, "t"), (19, 34, "t"), (20, 34, "t"), (21, 34, "t"), (22, 34, "t"),
             (17, 40, "t"), (18, 41, "t"), (19, 42, "t"), (21, 47, "t"), (22, 48, "t"),
             (22, 54, "t"), (23, 54, "t"), (24, 54, "t"), (26, 56, "k"), (27, 56, "k")])

POS = {"brow_l": (17, 24), "brow_r": (29, 24), "eye_l": (16, 26), "eye_r": (29, 27), "nose": (33, 33),
       "mouth": (26, 43)}


def compose(expr="neutral"):
    g = BASE
    for x, y, k in WRINKLES:
        g = P.patch(g, {y: [(x, k)]})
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


EXPRS = ["neutral", "talking", "closed"]


def frames():
    return {e: P.fill_bg(compose(e), BACKDROP) for e in EXPRS}


def images():
    return {e: P.to_image(g, PAL) for e, g in frames().items()}


def main():
    from PIL import Image
    os.makedirs(OUT, exist_ok=True)
    ims = images()
    strip = Image.new("RGB", (48 * 3, 64))
    for i, e in enumerate(EXPRS):
        strip.paste(ims[e], (48 * i, 0))
    strip.save(os.path.join(OUT, "%s-portrait.png" % KEY))
    fr = frames()
    print("colours used:", len({c for g in fr.values() for r in g for c in r}))
    print("talking changes %d px, eyes closed %d px" % (P.diff_count(fr["neutral"], fr["talking"]),
                                                         P.diff_count(fr["neutral"], fr["closed"])))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(P.ruled(P.fill_bg(compose(sys.argv[1]), BACKDROP), sys.argv[1]))
    else:
        main()
