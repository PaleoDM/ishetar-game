"""Vicas's 48x64 portrait, version D: a reskin (D-103) on SF2's adult Kiwi, in style A (D-125).

    python3 -I vicas_d.py            # writes out/vicas-d-portrait.png (neutral, talking, eyes closed)
    python3 -I vicas_d.py neutral    # ruled ASCII of one expression

The user, on Vicas A (on Lemon): "I'd love if we could make it read more like scales"; A reads as a friendly
cartoon lizard. D stands on the construction of Kiwi's adult (promoted) portraits, the top row on
art-reference/sf2/full/kiwi.png: a big snouted head turned three-quarters toward the text box (not mirrored:
it already turns that way), a heavy diagonal mass across the top and the far side (Kiwi's horned helmet, here
the skull, the crest and the heavy brow running into the snout's bridge), one eye under it on the near side,
a frill behind the eye (here the cheek frills), the mouth's line across the lower face and a pale lower jaw at
the frame's foot.

Repainted into Vicas, a green dragonborn monk, after his player portrait and his approved map sprite
(tools/art-map/vicas.py: its greens, the pale chest, the orange eyes, the olive robe): green scales drawn as
imbricate plates (rows offset by half a scale, each lit on its upper left with a pale highlight and its lower
rim dark, the tone stepped by the light on each plane), bigger plates on the skull and the snout and small
scales on the cheek and the jaw; a crest of five spikes swept back over the skull and three cheek frills; a
heavy brow over a narrow orange eye with a slit pupil (stern, calm); a long dragon snout to the frame's edge
with a lit ridge and a nostril; a straight mouth with two fangs; the pale jaw and throat plates; the olive robe
wrapped at the collar; a steel-blue backdrop with a pale band behind the crest. Everything that made Kiwi (the
helmet, the turtle's round face, the big round blue eye, the red fin, the open grin, his colours) is gone.

BASE was laid out in a scratch draft (the masses as hand-placed polygons, the scales as tiles toned per plane,
the spikes placed with pgrid.leaf, the brow, socket, ridge and robe by hand), then pasted here. The features
are stamps; the expressions differ only in the eye and the mouth.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as R  # noqa: E402
import pgrid as P  # noqa: E402

OUT = R.OUT
NAME = "Vicas"
KEY = "vicas-d"
BASE_SHEET, BASE_MIRROR = "kiwi", False
REFS = [
    ("player's portrait (read-only)", os.path.join(R.ARCHIVE, "Character Portraits", "Vicas Portrait.png"), ("h", 256)),
    ("map sprite at 4x (approved)", os.path.join(R.MAP_OUT, "vicas-map.png"), ("k", 4)),
]
A_NOTE = "reskin on SF2's Lemon (current)"
D_NOTE = "reskin on SF2's adult Kiwi (style A, scales)"
LINES = ["Breathe. The fear is only", "weather. Let it pass, then", "strike."]

# 15 colours on the Genesis grid, the greens, pale chest, orange eyes and olive robe after the map sprite.
# Shared tones: the pale shade is also the robe's lit edge and the throat plates' lines; the scales' highlight
# is also the crest's lit edge; the ink is a green black.
PAL = {
    "#": 0x002400,  # ink, a green black
    "v": 0x244824,  # scales, deep shadow; the socket
    "g": 0x489024,  # scales, shadow
    "n": 0x6C9048,  # scales
    "G": 0x90B448,  # scales, lit
    "H": 0xD8FC90,  # scales' highlight, the spikes' lit edge
    "c": 0xD8D890,  # pale jaw, throat, chest
    "C": 0xB4B46C,  # pale shade, the throat plates' lines, the robe's lit edge
    "o": 0xFC6C24,  # eye
    "O": 0xFCB448,  # eye, lit
    "W": 0xFCFCD8,  # fangs, teeth, the catchlight
    "R": 0x6C6C48,  # robe, olive
    "r": 0x484824,  # robe, dark
    "b": 0x24486C,  # backdrop, steel blue
    "B": 0x90B4D8,  # backdrop, the pale band behind the crest
}
BACKDROP = P.backdrop([(0, "B"), (18, "b")])
DITHER = {}

BASE = P.grid("""
 0 ........ .......H ##.....H ##...... #....... ........
 1 .....#.. .......H ng#....H ng#....H #....... ........
 2 ......#. .......H nng#...H nng#...H #....... ........
 3 ......H# #......H Gngg#..H Gng#..HG n#...... ........
 4 .......H n#.....H Gnngg#.H Gngg#.Hn n#...... ........
 5 .......H ng##.... HGngg#.H Gngg#.Hn n#...... ........
 6 .......H Gngg#... HGnng##H Gnng#HGn g#...... ........
 7 ........ HGngg#.. HGGng#Gn HGn#.HGn g#...... ........
 8 ........ HGGngg## #HGnn#HG HH#G#HGn gg#..... ........
 9 ........ .HGnng#n GHHH#HGn GHGnGHGn g#...... ........
10 ##...... .HGGnng# nGGnnGGn nGGngnHn g#...... ........
11 #n#..... .#HGGng# GnnGGnnG Gnnnngg# #....... ........
12 .#n##..# #GGHHH#H HGGHHGGH HGnGGnnG #....... ........
13 ..#ng##H GnGHGnGH GnGHGnGH GgnGngnG n#...... ........
14 ..#gngg# GnnGGnnG GnnGGnnG nggnnggn n#...... ........
15 ...#gngg #GGnnGGn nGGnnGGg gnnggnng g#...... ........
16 ...#ggng #HHGGHHG GHHGGHGn nGGnnGGn nG#..... ........
17 ...##ggn g#GnGHGn GHGnGGng nGngnGng nG#..... ........
18 ..#vv##g #GGnnGGn nGGngnng gnnggnng gn#..... ........
19 .#vggvv# GnnGGnnG Gnnnnggn nggnnggn ngG#.... ........
20 .#gnnggH HGGHHGGH HGnGGnnG GnnGGnnG GGGG.... ........
21 #vgngvgH GnGHGnGH GgnGngnG ngnGngGG GGGGG... ........
22 gvvggvvG GnnGGnnG nggnnggn nggnGHGn nnnnnn.. ........
23 vggvvggn nGGnnGGv vggvvggv vGGnnGGn nnnnnn.. ........
24 gnnggnnG GGHHGHHG HHGHgnng GnnGGnnG GnnGGn#. ........
25 HHHvGHGH HGGGGGGG GGGGHGHH GHHHHGGH HHGHHGG# #.......
26 #nGHGGGG GGGGGGGG GGGGGGGG GGGGGnGH GGHHGnGH G#......
27 #gnnnnnn nnnnnnnn nnnnnnnn nnnnHHnG GnGGHHHG Gn#.....
28 v#gnvvvv vvvvvvvv vvvvvvvv vvvvv#Gn nGGnGGGH HGG#....
29 ###gg### #vvvvvvv ##vvvvvv vv###HHG GHHGGHHG GHHH#...
30 v#v#gggn nvvvvvvv vvvvvvvv ##ngGHGn GHGnGHGn GGGGHH..
31 ##v#gggg nvvvvvvv vvvvvvvv gnnggnnn nGGnnGGn nGGnGGHH
32 vv###### #vvvvvvv vvvvvvvv nggnnggn ngnGGnnG GnnGGnGG
33 vgv#vgng nGvvvvvv vvvvvvvv nnnGGnnG GnnGGGGH HGGHHG#.
34 vv##vHgg nnvvvvvv vvvvvvvv vvgnngnG ngnGngnG GnGHvn#.
35 HHHHHGHH ggvvvvvv vvvvvvvv vvvggvvn nggnnggn ngg##n#.
36 HGGGGGGG Hgvvvvvv vvvvvvvv vggvvggv vgnggnng gnnggn#.
37 #nnnnnGG Hvggvvgg vvgggnng gnnggnng gnnggGGn nGGnnG#.
38 #ggggnnn Hgvvggvv ggvvgngv gngvgngv gngvgngv nGngnG#.
39 v##gggg# gngvgngv gngvvggv vggvvggv vggvvggv vggggn#.
40 vv##gg## ggvvggvv ggvggvvg gvvggvvg gvvggvvg gvvggv#.
41 ##vv##gg vvggvvgg vvgnnggn nggnnggn nggnnggn nggnng#.
42 v#vgv#vg v#vgv#vg v#vngvgn gvgngvgn gvgngvgn gvgngv#.
43 ##vv##vv ##vv##vv ##vvv##v v##vv##v v##vv##v v##vv##.
44 #v##HHHH Hv##vv## vv###vv# #vv##vv# #vv##vv# #vv##v#.
45 .##HGGGG nHv#vgv# vgvvvggv vggvvggv vggvvggv vggvvg#.
46 ..HGGGnn n###vv## vvv#vgv# vgv#vgv# vgv#vgv# vgv#vg#.
47 .HGnnngg g#vv##vv ##v##vv# #vv##vv# #vv##vv# #vv#vg#.
48 Hnnngggg ##vgv#vg v##vv##v v##vv##v v##vv#ng vgngvg#.
49 ######## ##vv##vv ##vggvvg gvvggvvg gggvvggv vggvvg#.
50 #....... ..##v##v v##vgvvg gvvggvvg gvvggvvg gvvggv#.
51 ........ ...#gv#v gv#vngvg ngvgngvg ngvgnccc cccccc#.
52 RRC#.... ...#v##v v##vgvvg gCCCCCCC CCCCCCCC CCC###..
53 RRRRRrC# ...#cccc cccccccc cccccccc cccccccc c##CrRR.
54 RRRRRRrC #c#ccccc cccccCCC CCCCCCCC CCCCCRRR RRRrRRR.
55 RRRRRRrR RC#CCCCC CCCCCCCC CCCCCCCC CCRRrRRR RRRrRRR.
56 rRRRRRRr RRRC#ccc cccccccc cccccccc #CRrRRRR RRrRRRR.
57 rRRRRRRr RRRRC#CC CCCCCCCC CCCCCCCC RRRrRRRR RRrRRRR.
58 RrRRRRRR rRRRRRC# cccccccc cccccc#C RRrRRRRR RrRRRRR.
59 RrRRRRRR rRRRRRRC #CCCCCCC CCCCCCRR RRrRRRRR RrRRRRR.
60 RRrRRRRR RrRRRRRR rC#ccccc cccc#CRR RrRRRRRR rRRRRRR.
61 RRrRRRRR RrRRRRRR rRRC#CCC CCCRRRRR RrRRRRRR rRRRRRR.
62 RRRrRRRR RRrRRRRR RrRRC#cc #CRRRRRR rRRRRRRr RRRRRRr.
63 RRRrRRRR RRrRRRRR RrRRRRC# RrRRRRRR rRRRRRRr RRRRRRr.
""")

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# the eye: orange, narrow and level under the heavy brow (stern, calm), a slit pupil, the catchlight on the lit
# side, set in the socket's shadow
EYE = P.stamp("""
...########..
.##WOOOoooo#.
#oOOOoo#oooo#
#ooOooo#ooov#
.#voooo#oov#.
..##vvvvvv#..
""")
# eye closed: the scaled lid down, lit along its top, the lid line straight
EYE_CLOSED = P.stamp("""
...########..
.##nGGGGGggg#
#vgGggggggggv
#vgggggggggv#
.#v#######v#.
..##vvvvvv#..
""")
# the mouth: a long straight line down the snout from the jaw's hinge, two fangs over the lower jaw; talking
# drops the jaw a little on two rows of teeth
MOUTH = P.stamp("""
#.........................
.##.......................
...####################...
.......W.........W.....##.
""")
MOUTH_TALK = P.stamp("""
#.........................
.##.......................
...####################...
...#WvWvWvWvWvWvWvWvWW##..
....#vvvvvvvvvvvvvvvv#....
.....#WvWvWvWvWvWvW##.....
......##############......
""")
POS = {"eye": (10, 30), "mouth": (16, 46)}


def compose(expr="neutral"):
    g = P.paste(BASE, EYE_CLOSED if expr == "closed" else EYE, *POS["eye"])
    g = P.paste(g, MOUTH_TALK if expr == "talking" else MOUTH, *POS["mouth"])
    return g


EXPRS = R.EXPRS
frames, images, main = R.bind(globals())

if __name__ == "__main__":
    R.cli(globals())
