"""Vicas's 48x64 portrait, version E: A's layout (vicas.py, on SF2's Lemon) with D's scales.

    python3 -I vicas_e.py            # writes out/vicas-e-portrait.png (neutral, talking, eyes closed)
    python3 -I vicas_e.py neutral    # ruled ASCII of one expression

The user, on D (the reskin on adult Kiwi): "The face is awkwardly turned and doesn't even fit in frame." E keeps
A's layout exactly (frontal, facing the viewer, fitting the frame: the crest, the cheek frills, the muzzle's
pale tip, the jaw, the throat and the robe), so A's provenance (the Lemon base, the reskin record) still holds,
and repaints the head's scales in D's manner so they read as scales: imbricate plates, rows offset by half a
plate, each lit on its upper left with a pale highlight and its lower rim dark, the tones stepped by a light
from the top left (bright on the crown, the near side and the muzzle's top, falling off across the far cheek,
darker on the lower jaw). Bigger plates on the head, small scales on the lower jaw.

His expression is sterner and calmer than A's: heavier brows with the inner ends low and their shadow over
narrower eyes, a closed level mouth whose corners turn a pixel down (A's rose into a grin and showed fangs),
and a talking frame that only parts the jaws on a row of teeth (A's opened a red grin).

BASE is A's grid with the head's scale pixels repainted in a scratch draft (A's outline, rims, spikes, frills,
muzzle tip, throat and robe left as they were) and the mouth's corners redrawn, then pasted here. The features
are stamps.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as R  # noqa: E402
import pgrid as P  # noqa: E402
import vicas as A  # noqa: E402

OUT = R.OUT
NAME = "Vicas"
KEY = "vicas-e"
BASE_SHEET, BASE_MIRROR = "lemon", False
REFS = A.REFS
E_NOTE = "A's layout with D's scales; sterner"
LINES = A.LINES

# 15 colours: A's palette less the mouth's red and the white (teeth and catchlights are the pale throat tone
# now), plus two scale tones for D's plates. Shared tones as in A.
PAL = {
    "#": 0x002400,  # ink, a green black
    "v": 0x244824,  # scales, deep shadow; the scales' lower rims
    "g": 0x489024,  # scales, shadow
    "n": 0x6C9048,  # scales
    "G": 0x90B448,  # scales, lit
    "H": 0xD8FC90,  # scales' highlight
    "c": 0xD8D890,  # pale throat, muzzle tip, chest; teeth and catchlights
    "o": 0xFC6C24,  # eyes
    "O": 0xFCB448,  # eyes, lit
    "R": 0x6C6C48,  # robe, olive
    "r": 0x484824,  # robe, dark
    "w": 0xB49048,  # robe's inner edge, strap light
    "l": 0x6C4824,  # leather strap
    "b": 0x24486C,  # backdrop, steel blue
    "B": 0x486C90,  # backdrop, light band at the top
}
BACKDROP = A.BACKDROP
DITHER = {}

BASE = P.grid("""
 0 ...#.... .....#.. .......v G#...... ...r#... .....#..
 1 ....#... .....##. .......v Gg#..... ..r#.... ....#...
 2 .....#.. ......v# ......vG GG#..... .v#..... ..v#....
 3 .....#v# ......vG #.....vg GG#..... vg#..... .vv#....
 4 ......#G #.....vG G#....vg GGg#...v gg#..... vv#.....
 5 .......# G#....#g Gg#..vGg GGg#..vg gv#...vv v#......
 6 ........ #G#....v GggvvvgG ggvgvvgv g#...vgv #.......
 7 ........ .vGv#..v Gggggggg gggggGgg g#.vvgg# ........
 8 ........ .#GGgrvG GHGnnGGn nGGggnng gvrgvgv# ........
 9 ........ ..#GGHGn GHngnGng nGnvgngv gngvgv#. ........
10 ........ ...rnGGn nGnggnng gnnvvggv vggvv#.. ........
11 ........ ...vGnnG Gngnnggn nggggvvg gvvgv#.. ........
12 ........ ..vGHGGH HGnGGnnG Gnnnnggn nggnvv#. ........
13 ........ ..vHGnGH ngnGngnG gvgngvgn g#vgvv#. ........
14 ........ ..vGGnnG nggnnggn gvvggvvg g##vvv#. ........
15 ........ ..vnnGGn gnnggnng vggvvggv vvv##v#. ........
16 ........ ..vGGHHG nGGnnGGn gnnggnng gggvvv#. ........
17 ........ ..vnGHGn nGngnGng gngvgngv ggv#vv#. ........
18 ........ ..vnnGGn gnnggnng vggvvggv vvv##g#. ........
19 ........ ..vGGnnG nggnnggn gvvggvvg g##vvv#. ........
20 ##...... ..vHHGGH GnnGGnnG nggnnggn nvvggv#. ........
21 .##vv#.. ..vHGnGH ngnGngnG gvgngvgn g#vgvv#. .......#
22 ...#GGvv vvGGGnnG nggnnggn gvvggvvg g##vvvvv vvvvr##.
23 ....#GGG GGGnnGGn gnnggnng vggvvggv vvv##vvv vggv#...
24 .....#gG GgHGGHHG nGGnnGGn gnnggnng gggvvgvv ggv#....
25 ......## gGGnGHGn nGngnGng gngvgngv ggv#vgvv vv#.....
26 ........ #cGnnGGn gnnggnng gngvvggv vvv##vvv ##......
27 ........ .vnGGnnG nggnnggn ngvggvvg gv#vv#v# ........
28 ........ .vGHHGGH GGGGHGGG GnnGGnnG ngvggvg# ........
29 ........ .vGHGnGH nnGHGnGH ngnGngnG gvvgv#v# ........
30 ........ vGnGGnnG nnnGGnnG nggnnggg g##vv#vg #.......
31 #vvvvvvv GGGnnGGn gGGnnGGn gnnggnnv vvv##vvv vvv#....
32 .#GGGGGg GGHGGHHG nHHGGHHG nGGnnGGg gggvvgvv gvvgvr##
33 ..##GGGG GGGnGHGn nHGnGHGn nGngnGng ggv#vgvv vgggv#..
34 ....##gg GgGnnGGn gGGnnGGn gnnggnng vvv##vvv vvv##...
35 ......#g GGnGGnnG nnnGGnnG nggnnggn g##vv#vv vv#.....
36 .......# GGGHHGGH HGGHHGGH HnnGGnnG nvvggvgv v#......
37 ........ vcGHGnGH GnGHGnGH GnnGngnG gvvgv#vv #.......
38 ........ vGnGGncG cccccccc cccnngvg gvvvv#vg #.......
39 ........ vGGGGGGn cccccccc cccgvggv vgg#vvvv #.......
40 .......v GGgvvcGg cccccccc cccngnng gnvvgvvv g#......
41 .....vvG gGGGGvvG vvvvvvvv vvvvvvvv vvvvvvvv vv#.....
42 ....vGGG GGGGcGv# ######## ######## ###vvgvv gggv#...
43 ..#####g gGGngn#G GcGGgggg Gggggggg vvv##vvv v#####..
44 .......# ##GGnggn nggnnvvg gvvggvvv v##vvvg# #.......
45 ........ ..vGGGGG GngnGgvg ngvgngvg gvvvvv#. ........
46 ........ ..#####c cccccccc cccccccc GGG####. ........
47 ........ .......# cccccccc cccccccG GG#..... ........
48 ........ ........ #ccccccc ccccccGG G#...... ........
49 ........ ........ .#cccccc cccccGGG #....... ........
50 ........ ........ ..#ccccc ccccGGG# ........ ........
51 ........ ........ ...vcccc cccGGG#. ........ ........
52 ........ ........ vvvvvvvv vvvvvvvv v#...... ........
53 ........ ........ vccccccc cccccccc c#...... ........
54 rrrrrrrr rrrrrr#. vcGcGcGc GcGcGcGc G#.rrrrr rrrrrrrr
55 RRrrwllR RrrRRRrr gccccccc cccccccc cvrRRRRR rrRRRrrr
56 rrRRRRwl lRRRRRrr wccccccc cccccccc crRrrRRR RRrrRrrr
57 wRRRRrrw wllRrrwR rwGccccG ccccGccc rRRRRrrR RRRRrrrr
58 RRRrrRRR RRwllRRR RrwcccGc cccGcccr rrRRRRRr rRRRRrrr
59 RrrRRRRR rrRRwllr rRrwcGcc ccGcccrR RRrrRRRR RrrRRrrr
60 rwRRRRrr wRRRRrwl lRRrwccc cGcccrrR RRRRrrRR RRRrrrrr
61 RRRRrrRR RRRrrRRR wllrrwcc GcccrRRr rRRRRRrr RRRRRrrr
62 RRrrRRRR RrrRRRRR rrwllrwG cccrRRRR RrrRRRRR rrRRRrrr
63 rrwRRRRr rwRRRRrr wRRRwllw ccrRrrRR RRRrrRRR RRrrRrrr
""")

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# brows: heavy ridges, lit on top, their dark undersides overhanging the eyes, the inner ends low (stern)
BROW_L = P.stamp("""
.HGGGn.....
GGGnnnGn...
#vvnnnnGGn.
.##vvvvvvv#
.....######
""")
BROW_R = P.stamp("""
.....nGGn..
...gnggggGn
.ngggggvvv#
#vvvvvvv##.
######.....
""")
# eyes: narrow under the brows, orange, a slit pupil, the catchlight on the lit side
EYE_L = P.stamp("""
########
#cOO#oo#
#Oo##ov#
.#oo#v#.
..####..
""")
EYE_R = P.stamp("""
########
#cOo#oo#
#oo##ov#
.#oo#v#.
..####..
""")
# eyes closed: the scaled lid down, the lid line straight (calm)
EYE_CLOSED = P.stamp("""
########
#GnnnngG
#gggggvv
.######.
..vvvv..
""")
# the nostrils at the muzzle's pale tip, as A
NOSTRILS = A.NOSTRILS
# talking: the jaws part on a row of teeth, the lower lip line under it (the neutral mouth is closed, in BASE)
MOUTH_TALK = P.stamp("""
.##################.
.#cvcvcvcvcvcvcvcv#.
..#vvvvvvvvvvvvvv#..
...##############...
""")
POS = {"brow_l": (9, 21), "brow_r": (28, 21), "eye_l": (11, 25), "eye_r": (29, 25), "nostrils": (20, 38),
       "mouth": (15, 42)}


def compose(expr="neutral"):
    g = BASE
    if expr == "closed":
        g = P.paste(g, EYE_CLOSED, *POS["eye_l"])
        g = P.paste(g, EYE_CLOSED, *POS["eye_r"])
    else:
        g = P.paste(g, EYE_L, *POS["eye_l"])
        g = P.paste(g, EYE_R, *POS["eye_r"])
    g = P.paste(g, BROW_L, *POS["brow_l"])
    g = P.paste(g, BROW_R, *POS["brow_r"])
    g = P.paste(g, NOSTRILS, *POS["nostrils"])
    if expr == "talking":
        g = P.paste(g, MOUTH_TALK, *POS["mouth"])
    return g


EXPRS = R.EXPRS
frames, images, main = R.bind(globals())

if __name__ == "__main__":
    R.cli(globals())
