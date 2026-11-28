"""Thump's 48x64 dialogue portrait, pass 1 (hand-built, as Lyra): three expressions as palette-keyed grids.

    python3 -I thump.py                  # writes out/thump-portrait.png (neutral, talking, eyes closed)
    python3 -I thump.py neutral          # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Jaha: a round face with wide cheeks filling the
frame, ears out at the sides, a low chin. Everything that makes the character is repainted; see README.md for
the record. Rules: planning/design/portrait-grammar.md.

BASE was laid out in a scratch draft and pasted here: the masses from hand-chosen spans, then the curls of
the mop, the mantle's leaves and the squirrel as small stamps placed by hand. It is finished by hand below
(SHADE) and the face's features are stamps.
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

NAME = "Thump"
KEY = "thump"
BASE_SHEET, BASE_MIRROR = "jaha", False
REFS = [
    ("player's portrait (read-only)", os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets",
                                                   "Character Portraits", "Thump Portrait.png"), ("h", 256)),
    ("map sprite B at 4x (draft)", os.path.join(ISH, "tools", "art-map", "out", "thump-b-map.png"), ("k", 4)),
]
LINES = ["Nutkin says the roots here", "are singing. Badly. Somebody", "should check on them."]

# 15 colours on the Genesis grid. Shared tones: the copper hair is also the squirrel; the leaf greens are
# also his irises; the hair's dark is the skin's line tone (brows, nostrils) after the ink.
PAL = {
    "#": 0x240000,  # ink, a dark maroon: outlines, lashes, pupils
    "h": 0x902400,  # hair dark, the squirrel's dark, skin line
    "H": 0xD86C24,  # hair, the squirrel
    "I": 0xFC9048,  # hair light
    "i": 0xFCD890,  # hair sheen
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin mid
    "t": 0xD8906C,  # skin shadow
    "r": 0xFC6C6C,  # rosy cheeks, the tongue
    "W": 0xFCFCFC,  # eye whites, teeth, catchlights
    "f": 0x244824,  # leaf dark, iris dark
    "g": 0x489024,  # leaf, iris
    "G": 0x90B448,  # leaf lit, iris lit
    "b": 0xB4D890,  # backdrop light (garden light)
    "c": 0x6C9048,  # backdrop low
}
BACKDROP = P.backdrop([(0, "b"), (40, "c")])

BASE = P.parse("""
 0 IHhhHHHhhIIHHhHHhhhIIHHhHHHhhIIHhhHHHhhIIHHhIIHh
 1 HhIIHhhhhHHHHIHhhhhHHHIIHhhhhHHhIIHhhhhHHHHIHHhh
 2 hIiIHhhIIHhHIiHhhIIHhIiIHhhHIHhIiIHhhIIHhHIiHhh.
 3 .IIHHhIiIHhIIHhhIiIHhIIHHhHIiHhIIHHhIiIHhIIHhhh.
 4 hHHHhhIIHHhHHhhhIIHHhHHHhhIIHhhHHHhhIIHHhHHhhhhh
 5 IIHhhhHHHhHIHhhhHHHhIIHhhhHHhhIIHhhhHHHhHIHhhhhh
 6 iIHhhIIHhHIiHhhIIHhIiIHhhHIHhIiIHhhIIHhHIiHhhIIH
 7 IHHhIiIHhIIHhhIiIHhIIHHhHIiHhIIHHhIiIHhIIHhhIiIH
 8 HHhhIIHHhHHhhhIIHHhHHHhhIIHhhHHHhhIIHHhHHhhhIIHH
 9 hhIIHHHhhhhhIIHHHhhhhhHIHHhhhhhhIIHHHhhhhhIIHHHh
10 hIiIHhhHIHhIiIHhhIIHhHIiHhhIIHhIiIHhhHIHhIiIHhhh
11 hIIHHhHIiHhIIHHhIiIHhIIHhhIiIHhIIHHhHIiHhIIHHhhh
12 hHHHhhIIHhhHHHhhIIHHhHHhhhIIHHhHHHhhIIHhhHHHhhhh
13 IIHhhhHHhIIHhhhhHHHHIHhhhhHHHIIHhhhhHHhIIHhhhhhh
14 iIHhHIHhIiIHhhIIHhHIiHhhIIHhIiIHhhHIHhIiIHhhIIHh
15 IHHHIiHhIIHHhIiIHhIIHhhIiIHhIIHHhHIiHhIIHHhIiIHh
16 H##IIHhhHHHhHIHHHhHHhhHIHHHhHHHhHIHHhhHHHhhIIHHh
17 H#S#HhhhhhhHIiHhhIIHhHIiHhhIIHhHIiHhhhhhhhhII##h
18 Ii#SthhhhhhIIHhhIiIHhIIHhhIiIHhIIHhhIIHhhhIi#s#h
19 IH#StthhhhhHHhhhIIHHhHHhhSIIHHhHHhhIiIHhhhIss#hh
20 HhI#StthhhhhhhSSHHHhhShhSSHHHhhshhsIIHHhhhsss#IH
21 hhI#SstthhhhSSSSShhhSSSSSSShhhsssssHHHhhhsss#IiH
22 .IIH#SstthhSSSSSSSSSSSSSSSSSSSSssssshhhthsss#IHh
23 IiIH#Ssttt#SSSSSSSSSSSSSSSSSSSSssssssttt#ss#IIHh
24 IIHHh#Sstt#SSSSSSSSSSSSSSSSSSSSssssssttt#ss#iIHh
25 HHHhh#Sstt#SSSSSSSSSSSSSSSSSSSSssssssttt#ss#IHHh
26 .hhhh#Sstt#SSSSSSSSSSSSSSSSSSSSssssssttt#ss#HHhh
27 .....#Sstt#SSSSSSSSSSSSSSSSSSSSssssssttt#ss#hhh.
28 .....#Sstt#SSSSSSSSSSSSSSSSSSSSssssssttt#ss#....
29 .....#Sstt#SSSSSSSSSSSSSSSSSSSSssssssttt#ss#....
30 .....#Sstt#SSSSSSSSSSSSSSSSSSSSssssssttt#ss#....
31 .....#Sstt#SSSSSSSSSSSSSSSSSSSSssssssttt#s#.....
32 .....######SSSSSSSSSSSSSSSSSSSSssssssttt#.......
33 .........#SSSSSSSSSSSSSSSSSSSSSssssssttt#.......
34 .........#SSSSSSSSSSSSSSSSSSSSSssssssttt#.......
35 .........#SSSSSSSSSSSSSSSSSSSSSssssssttt#.......
36 ........#SSSSSSSSSSSSSSSSSSSSSSsssssssttt#......
37 ........#SSSSSSSSSSSSSSSSSSSSSSsssssssttt#...#h#
38 ........#SSSSSSSSSSSSSSSSSSSSSSsssssssttt#..hHIH
39 ........#SSSSSSSSSSSSSSSSSSSSSSsssssssttt#..HIiI
40 ........#SSSSSSSSSSSSSSSSSSSSSSsssssssttt#.hHIIH
41 ........#SSSSSSSSSSSSSSSSSSSSSSsssssssttt#.hHHIH
42 ........#SSSSSSSSSSSSSSSSSSSSSSsssssssttt#..hHHH
43 .........#SSSSSSSSSSSSSSSSSSSSSssssssttt#h...hHH
44 .........#SSSSSSSSSSSSSSSSSSSSSsssssstt#IIh..hHH
45 ..........#SSSSSSSSSSSSSSSSSSSssssssstthIIHhhHHh
46 ..........#SSSSSSSSSSSSSSSSSSSsssssssthHIIIHHHh.
47 ...........#SSSSSSSSSSSSSSSSSSssssssthHHI#IHHh..
48 ............#SSSSSSSSSSSSSSSSsssssstt#SHIIIHHh..
49 .Ggg.........#SSSSSSSSSSSSSSSssssstt#.#SSSIHhGg.
50 Ggggf.GGg.....#SSSSSSSSSSSSSSsssstt#...#SSHhGggf
51 ggfffGGggf.....#SSSSSSSSSSSSssssst#...GhSShgGgff
52 .gfGggGgff......#SSSSSSSSSSSsssst#....ggfff.gGGg
53 ..GgggfgfGGg......#SSSSSSSSSssst#......Ggg..GGgg
54 ..ggffffGGggf.Ggg..#SSSSSSSsst#...GGg.Ggggf.gGgf
55 Ggggff..gGgffGgggf...#SSSSst#....GGggfggfff..gGG
56 gggffGGg.ggf.ggfGGg.ttssssstttGgggGgff.gfGgg.GGg
57 gfffGGggf.fGgggGGggfttsssssttGgggfgGGg..GgggfgGg
58 gff.gGgff.GgggfgGgffttsssssttggfffGGggf.ggfff.gg
59 .fGggggGGgggfff.gGGgttsssssGGggff.gGgGGg.gff...G
60 .GgggfGGggfgGgg.GGggf.Ggg.GGggffGgggGGggf.Ggg.GG
61 gggfffgGgGgggggfgGgGgggggfgGgGgggggfgGgGgggggfgG
62 ggffGGggGgggffGGggGgggffGGggGgggffGGggGgggffGGgg
63 fffGGggfggfffGGggfggfffGGggfggfffGGggfggfffGGggf
""", h=64)

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# brows: raised copper arcs, cheerful
BROW_L = P.stamp("""
..hHHh..
.h....hh
""")
BROW_R = P.stamp("""
..hHHh..
hh....h.
""")
# eyes: merry and a little narrow, a heavy lash, green irises with the catchlight in the dark upper half,
# the lower lid pushed up by the grin
EYE_L = P.stamp("""
...tttt.
..#####.
.##fWf##
#WWfgfW#
.tWggWt.
..tttt..
""")
EYE_R = P.stamp("""
.tttt...
.#####..
##fWf##.
#WfgfWW#
.tWggWt.
..tttt..
""")
# eyes closed: happy arcs, curving up like the grin (as Bowie's closed frame smiles)
EYE_L_CLOSED = P.stamp("""
...tttt.
..ssss..
..####..
.#ssss#.
#ssssss#
.tsssst.
""")
EYE_R_CLOSED = P.stamp("""
.tttt...
..ssss..
..####..
.#ssss#.
#ssssss#
.tsssst.
""")
# a button nose with a sheen, the nostrils in the skin line
NOSE = P.stamp("""
.sss.
sSWst
tssst
.hth.
""")
# the grin: corners raised, a row of teeth; talking opens it to a laugh
MOUTH = P.stamp("""
h.........h
.h#######h.
..#WWWWW#..
...#####...
....ttt....
""")
MOUTH_TALK = P.stamp("""
h.........h
.h#######h.
.h#WWWWW#h.
..#######..
..#rrrrr#..
..##rrr##..
...#####...
....ttt....
""")
# rosy cheeks dithered into the skin, freckles across the nose and cheeks
SHADE = ([(x, y, "r") for y in range(37, 42) for x in range(11, 18) if (x + y) % 2 == 0] +
         [(x, y, "r") for y in range(37, 42) for x in range(31, 37) if (x + y) % 2 == 0] +
         [(x, y, "r") for y in range(38, 41) for x in range(12, 17) if (x + y) % 2 == 1] +
         [(x, y, "r") for y in range(38, 41) for x in range(32, 36) if (x + y) % 2 == 1] +
         [(19, 36, "t"), (21, 38, "t"), (29, 36, "t"), (27, 38, "t"), (18, 39, "t"), (30, 39, "t"),
          (14, 35, "t"), (34, 35, "t")])

POS = {"brow_l": (13, 25), "brow_r": (29, 25), "eye_l": (13, 27), "eye_r": (29, 27), "nose": (23, 34),
       "mouth": (19, 43)}


def compose(expr="neutral"):
    g = BASE
    for x, y, k in SHADE:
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
