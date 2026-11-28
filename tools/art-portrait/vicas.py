"""Vicas's 48x64 dialogue portrait, pass 1 (hand-built, as Lyra): three expressions as palette-keyed grids.

    python3 -I vicas.py                  # writes out/vicas-portrait.png (neutral, talking, eyes closed)
    python3 -I vicas.py neutral          # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Lemon: a frontal head filling the frame, framed by
a hood whose outline becomes the crest and the cheek frills, the eye line under a heavy brow, a strong jaw.
Kiwi and Slade were considered and dropped: both are snouts in profile, and Vicas faces the viewer.
Everything that makes the character is repainted; see README.md for the record.

BASE was laid out in a scratch draft and pasted here: the head, muzzle, jaw, throat and robe from hand-chosen
spans, scales as a staggered tile of small arcs, the crest and frill spikes placed by hand (tip and two roots
each, lit on the upper edge). The face's features are stamps.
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

NAME = "Vicas"
KEY = "vicas"
BASE_SHEET, BASE_MIRROR = "lemon", False
REFS = [
    ("player's portrait (read-only)", os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets",
                                                   "Character Portraits", "Vicas Portrait.png"), ("h", 256)),
    ("map sprite at 4x (draft)", os.path.join(ISH, "tools", "art-map", "out", "vicas-map.png"), ("k", 4)),
]
LINES = ["Breathe. The fear is only", "weather. Let it pass, then", "strike."]

# 15 colours on the Genesis grid. Shared tones: the pale throat is also the muzzle's tip and the teeth's
# shade; the scales' darkest is their lit edge; the bandage tan is also the strap's light.
PAL = {
    "#": 0x002400,  # ink, a green black
    "v": 0x244824,  # scales, shadow; the scales' edge
    "g": 0x489024,  # scales
    "G": 0x90B448,  # scales, lit
    "c": 0xD8D890,  # pale throat, muzzle tip, chest
    "o": 0xFC6C24,  # eyes
    "O": 0xFCB448,  # eyes, lit
    "W": 0xFCFCD8,  # teeth, catchlights
    "m": 0x902424,  # the mouth's inside
    "R": 0x6C6C48,  # robe, olive
    "r": 0x484824,  # robe, dark
    "w": 0xB49048,  # robe's inner edge, strap light
    "l": 0x6C4824,  # leather strap
    "b": 0x24486C,  # backdrop, steel blue
    "B": 0x486C90,  # backdrop, light band at the top
}
BACKDROP = P.backdrop([(0, "B"), (8, "b")])

BASE = P.parse("""
 0 ...#.........#.........vG#.........r#........#..
 1 ....#........##........vGg#.......r#........#...
 2 .....#........v#......vGGG#......v#.......v#....
 3 .....#v#......vG#.....vgGG#.....vg#......vv#....
 4 ......#G#.....vGG#....vgGGg#...vgg#.....vv#.....
 5 .......#G#....#gGg#..vGgGGg#..vggv#...vvv#......
 6 ........#G#....vGggvvvgGggvgvvgvg#...vgv#.......
 7 .........vGv#..vGggggggggggggGggg#.vvgg#........
 8 .........#GGgrvGGgvgggGvggggvggggvrgggv#........
 9 ..........#GGGGGGgggggggggggGggggvvvgv#.........
10 ...........rGGGgGgggvGgggvggggvgggvvv#..........
11 ...........vGGGGGggggggggggGgggggvvvv#..........
12 ..........vGgGGGcvggGgvggggvggggvvgvvv#.........
13 ..........vGGGGGGgggggggggGggggggvvvvv#.........
14 ..........vGGGgcGggvggggvggggvggGvvgvv#.........
15 ..........vGGGGGGggggggggGgggggggvvvvv#.........
16 ..........vgGGcGggGggvggggvggggvgvvvgv#.........
17 ..........vGGGGGGgggggggGggggggggvvvvv#.........
18 ..........vGGcGGGGvggggvggggvgGgggvvvg#.........
19 ..........vGGGGGGggggggGgggggggggvvvvv#.........
20 ##........vGcGGgGgggvggggvgggGvggvgvvv#.........
21 .##vv#....vGGGGGGgggggGggggggggggvvvvv#........#
22 ...#GGvvvvGcgGGGGvggggvggggvGgggvvvgvvvvvvvvr##.
23 ....#GGGGGGGGGGGcggggGgggggggggggvvvvvvvvggv#...
24 .....#gGGgcGGGgGGggvggggvggGgvgggvvvgvvvggv#....
25 ......##gGGGGGGcGgggGggggggggggggvvvvvvvvv#.....
26 ........#cGgGGGGgggggvggggvggggvggvvvgvv##......
27 .........vGGGGcGGggGggGGgGggvvggGvvvvvv#........
28 .........vGGGgGGGgvgggGGGgggvvgggvgvvvg#........
29 .........vGGGcGGGgGggGGGgggGgvvGgvvvvvv#........
30 ........vGgGGGGgGggggGGGggGggvvggvvgvvvg#.......
31 #vvvvvvvGGGGcGGGGGggGGGcgGgggGvvgvvvvvvvvvv#....
32 .#GGGGGgGGGGgGGGGvggGGcGGgggGgvvvvvvgvvvgvvgvr##
33 ..##GGGGGGGcGGGGGgggGcGGgggGggvvgvvvvvvvvgggv#..
34 ....##ggGgGGGGgGcggGcGGGggGgggGvvgvvvgvvvvv##...
35 ......#gGGcGGGGGGggcGGGGgGgggGgvvvvvvvvvvv#.....
36 .......#GGGgGGGcggcGGGGGGgggGgggvvgvvvgvv#......
37 ........vcGGGGGGggGGGGGcgggGgggGvvvvvvvv#.......
38 ........vGGGGgcGcccccccccccGGGGGGGvgvvvg#.......
39 ........vGGGGGGGcccccccccccGGGGGGGvvvvvv#.......
40 .......vGGg##cGgcccccccccccGGGGGGGvvg##vg#......
41 .....vvGgGGGG##Gvvvvvvvvvvvvvvvvvvv##vvvvv#.....
42 ....vGGGGGGGcGG####################vvgvvgggv#...
43 ..#####ggGGGGGGGGcGGggggGgggggggvvvvvvvvv#####..
44 .......###GcGGgGGGGgggggvggggvGgvvgvvvg##.......
45 ..........vGGGGGcGGGgggGggggggggvvvvvv#.........
46 ..........#####cccccccccccccccccGGG####.........
47 ...............#cccccccccccccccGGG#.............
48 ................#cccccccccccccGGG#..............
49 .................#cccccccccccGGG#...............
50 ..................#cccccccccGGG#................
51 ...................vcccccccGGG#.................
52 ................vvvvvvvvvvvvvvvvv#..............
53 ................vcccccccccccccccc#..............
54 rrrrrrrrrrrrrr#.vcGcGcGcGcGcGcGcG#.rrrrrrrrrrrrr
55 RRrrwllRRrrRRRrrgccccccccccccccccvrRRRRRrrRRRrrr
56 rrRRRRwllRRRRRrrwccccccccccccccccrRrrRRRRRrrRrrr
57 wRRRRrrwwllRrrwRrwGccccGccccGcccrRRRRrrRRRRRrrrr
58 RRRrrRRRRRwllRRRRrwcccGccccGcccrrrRRRRRrrRRRRrrr
59 RrrRRRRRrrRRwllrrRrwcGccccGcccrRRRrrRRRRRrrRRrrr
60 rwRRRRrrwRRRRrwllRRrwccccGcccrrRRRRRrrRRRRRrrrrr
61 RRRRrrRRRRRrrRRRwllrrwccGcccrRRrrRRRRRrrRRRRRrrr
62 RRrrRRRRRrrRRRRRrrwllrwGcccrRRRRRrrRRRRRrrRRRrrr
63 rrwRRRRrrwRRRRrrwRRRwllwccrRrrRRRRRrrRRRRRrrRrrr
""", h=64)

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# brow ridges: heavy, lit on top, deep shadow over the eyes
BROW_L = P.stamp("""
..GGGGg...
.GgggggvG.
#vvvvvvvv#
""")
BROW_R = P.stamp("""
...gGGGg..
.Gvgggggv.
#vvvvvvvv#
""")
# eyes: deep-set, orange, a slit pupil, the catchlight on the upper left
EYE_L = P.stamp("""
.######.
#WOo#oo#
#Oo#oov#
.#o#ov#.
..####..
""")
EYE_R = P.stamp("""
.######.
#WOo#oo#
#Oo#oov#
.#o#ov#.
..####..
""")
# eyes closed: the scaled lid down, the lid line a downward arc
EYE_CLOSED = P.stamp("""
.vvvvvv.
vgGGGggv
#gggggv#
.##vv##.
...##...
""")
# nostrils at the snout's pale tip
NOSTRILS = P.stamp("""
#v.....v#
.#.....#.
""")
# the mouth: a long line under the snout, rising at the corners, a fang showing each side
MOUTH = P.stamp("""
##.................##
..#################..
...W.............W...
""")
MOUTH_TALK = P.stamp("""
##.................##
.#WvWvWvWvWvWvWvWvW#.
..#mmmmmmmmmmmmmmm#..
..#mmmmmmmmmmmmmmm#..
...#WvWvWvWvWvWvW#...
....#############....
""")

POS = {"brow_l": (10, 22), "brow_r": (28, 22), "eye_l": (11, 25), "eye_r": (29, 25), "nostrils": (20, 38),
       "mouth": (14, 41)}


def compose(expr="neutral"):
    g = P.paste(BASE, BROW_L, *POS["brow_l"])
    g = P.paste(g, BROW_R, *POS["brow_r"])
    if expr == "closed":
        g = P.paste(g, EYE_CLOSED, *POS["eye_l"])
        g = P.paste(g, EYE_CLOSED, *POS["eye_r"])
    else:
        g = P.paste(g, EYE_L, *POS["eye_l"])
        g = P.paste(g, EYE_R, *POS["eye_r"])
    g = P.paste(g, NOSTRILS, *POS["nostrils"])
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
