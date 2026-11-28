"""Sombra's 48x64 dialogue portrait, the flat front-facing pass, kept as a record (the user: "Sombra's is awful...
Sombra should be built off of Slade"). The A/B that replaces it is sombra.py (on Slade) and sombra_b.py (on Gerhalt
promoted). Its sheet is .snaps/art/portrait/townsfolk-sombra-portrait-pass1.png.

Pass 2 ties her to her map sprite (pass 3) and the user's own art of her: the inner ears and nose in the sprite's red
(pass 1's mauve), and the satchel's leather strap across her chest from her right shoulder, as the user's portrait and
sprite both have it. The fur, gold eyes, robe and trim are pass 1's.

    python3 -I sombra.py                 # writes out/sombra-portrait.png (neutral, talking, eyes closed)
    python3 -I sombra.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Slade: a three-quarter beast head turned toward
the text box, a big ear at the upper left and a smaller far ear, the near eye large, the muzzle forward and
a collar below. Everything that makes the character is repainted; see README.md for the record.
Rules: planning/design/portrait-grammar.md.

The grid is typed by hand in groups of eight (spaces are dropped). Keys u, v, j and c are hand-placed
dither (pgrid.dither): a 50% checker of two palette tones.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as K  # noqa: E402
import pgrid as P  # noqa: E402

OUT = K.OUT
NAME = "Sombra"
KEY = "sombra-pass1"
SHEET_KEY = "townsfolk-sombra-pass1"
BASE_SHEET, BASE_MIRROR = "slade", False
REFS = [
    ("character art (read-only)", os.path.join(K.ARCHIVE, "Monster Portraits", "Sombra Portrait.png"), ("h", 256)),
    ("the user's sprite of her (read-only)", os.path.join(K.ARCHIVE, "Monster Sprites", "Sombra South.png"), ("h", 160)),
    ("her map sprite (pass 3) at 4x", os.path.join(K.MAP_OUT, "npc-sombra-map.png"), ("k", 4)),
]
LINES = ["What you've learned doesn't", "leave you. It only goes", "quiet. I can wake it again."]

# 14 colours on the Genesis grid, after the map sprite (a black cat's fur with a cool sheen, gold eyes and
# trim, the umber robe, the red inside her ears). Shared tones: the gold is her eyes and the robe's trim; the eye
# light is the clasp's glint; the robe's lit tone is the backdrop's lower band (the library's lamplight) and the
# satchel's strap.
PAL = {
    "#": 0x000024,  # ink, a navy black
    "f": 0x242448,  # fur, dark
    "F": 0x48486C,  # fur
    "K": 0x6C6C90,  # fur, lit
    "Q": 0x9090B4,  # fur sheen
    "q": 0xB4B4D8,  # whiskers, the brightest sheen
    "n": 0xB44848,  # inner ear, nose, the mouth's inside: a dusky red, as on her map sprite
    "Y": 0xFCD848,  # gold: eyes, trim
    "y": 0xB46C24,  # gold shade, the iris under the lid
    "W": 0xFCFCD8,  # eye light, the clasp's glint
    "R": 0x6C4848,  # robe, umber
    "r": 0x482424,  # robe shadow
    "L": 0x906C48,  # robe lit, lamplight low
    "O": 0xD8B46C,  # lamplight high
}
DITHER = {"u": ("f", "F"), "v": ("F", "K"), "j": ("K", "Q"), "c": ("R", "r")}


def shelves():
    """The library behind her (the character art's bookshelves): book spines of hand-set widths and colours
    between two shelf boards, a gilt band on every other spine, lamplight above."""
    widths = [3, 2, 3, 3, 2, 4, 2, 3, 2, 3, 3, 2, 4, 3, 2, 3, 2, 3]
    tones = "LyROrLyORLrOyLRyOL"
    spine = []
    for w, t in zip(widths, tones):
        spine += [t] * w
    out = []
    for y in range(64):
        if y % 14 in (12,):
            out.append("O" * 48)
        elif y % 14 == 13:
            out.append("r" * 48)
        else:
            row = ""
            for x in range(48):
                i = (x + 7 * (y // 14)) % len(spine)
                t = spine[i]
                edge = i == 0 or spine[i - 1] != t
                row += "r" if edge else ("Y" if y % 14 == 4 and (i // 3) % 2 == 0 else t)
            out.append(row)
    return out


BACKDROP = shelves()

BASE = P.grid("""
 0 ....#FK# ........ ........ ........ ....#K#. ........
 1 ...#FKn# ........ ........ ........ ...#KKf# ........
 2 ...#FKnn #....... ........ ........ ..#KKnff #.......
 3 ..#FKKnn n#...... ........ ........ .#KKnnff f#......
 4 ..#FKjnn nn#..... ........ ........ #KKnnnnf ff#.....
 5 ..#FKjnn Qnn#.... ...##### #######. #KnnnnnF fff#....
 6 .#FKjjnn Qnnn###K QjjKjQjK KvKvFFF# KnnnnnnF ffff#...
 7 .#FKjjnn nQnnfKKj QjjKjQjK KvKvFFvF KnnnnnFF fffff#..
 8 .#FKjnnn QnnfFKjQ jQjjKjQj KKvKvFvF FnnnnFFf fFffff#.
 9 #FKjnnnQ nnfFKjQj jKjQjjKK vKvFvFFF vFnnnFff FfFfuf#.
10 #FKjnnQn nffFKjjQ jjKKjKKv KvKFvFFF FvFnnFff uFfufu#.
11 #FKjnnnf fFKKjKKv KKvKKvKF vFvFFvFF FFFvFFff FufFuf#.
12 #FKjnnfF FKKvKKvK vKvFvKvF FvFFFFFF vFFFuFff uFufuf#.
13 #FKKnfFF KvKvKvFv FvFvFFvF FFFFvFFF FFuFFfuf Fufuff#.
14 #FKjfFFK vKvFvFFF vFFFFvFF FFFvFFFF FuFFufuF ufufuf#.
15 #FKfFFvK vFFFFFFF FFFFFFFF FFFFFFFF FFuFuFuF fufuff#.
16 #FKfFvKv FFFFFFFF FFFFFFFF FFFFFFFF uFuFFufF ufuFuf#.
17 #FKfFvFF FFFFFFFF FFFFFFFF FFFFFFFF FFFFuFuf ufuf#...
18 #FKfvFFF FFFFFFFF FFFFFFFF FFFFFFFF FFFuFufu fufu#...
19 #FKfFvFF FFFFFFFF FFFFFFvF FFFFFFFF FFFFuFuf ufuf#...
20 #FKvFFFF FFFFFFFF FFFFFvKv FFFFFFFF FFFuFufu fufu#...
21 #FKfFvFF FFFFFFFF FFFFvKvF FFFFFFFF FFFFuFuf ufuf#...
22 #FKvFFFF FFFFFFFF FFFFvKvF FFFFFFFF FFFuFufu fufu#...
23 #FKfFvFF FFFFFFFF FFFFvKKv FFFFFFFF FFFFuFuf ufuf#...
24 #FKvFFFF FFFFFFFF FFFFvKKv FFFFFFFF FFFuFufu fufu#...
25 #FKfFvFF FFFFFFFF FFFFFvKK vFFFFFFF FFFFuFuf ufuf#...
26 #FKvFFFF FFFFFFFF FFFFFvKK vFFFFFFF FFFuFufu fufu#...
27 #FKfFvFF FFFFFFFF FFFFFFvK KvFFFFFF FFFFuFuf ufuf#...
28 #FKfFvFF FFFFFFFF FFFFFvKK KKvFFFFF FFFFuFuf ufu#YRRr
29 #FKfvFFF FFFFFFFF FFFFvKKK KKKvFFFF FFFFFuFu fuf#YRrr
30 #FKvFFvF FFFFFFFF FFFvKKKK KKKKvFFF FFFFuFuf uf#YyRrc
31 #FKfFvFF FFFFFFFF FFvKKjKK KKjKKvFF FFFuFufu f#YyRRrc
32 .#FKfvFF FFFFFFFF FvKjKKjK KjKKjKvF FFFuFufu #YyRrRcr
33 ..#FKfvF FFFFFFFF FvKKjKKK KKKjKKvF FFuFuffu #YRrRcrr
34 ...#FKfF vFFFFFFF FFvKKKKK KKKKKvFF FuFuFfuf #YRRrcrr
35 ..#FKfFv FFFFFFFF FFFvKKKv vKKKvFFF FuFuffuf #yRrRcrr
36 .#FKffFF vFFFFFFF FFFFvvFF FFvvFFFF uFuffuf# YRrRrcrr
37 #FKf#FFv FFFFFFFF FFFFFFFF FFFFFFFu Fufuff#Y yRrRccrr
38 #Kf#FFvF FFFFFFFF FFFFFFFF FFFFFFuF ufuff#Yy RrRrcrrr
39 Y#f#FvFF FFFFFFFF FFFFFFFF FFFFFuFu fuff#YyR rRrcrrrr
40 yY##FFFF uFFFFFFF FFFFFFFF FFFFuFuf uf##YyRr RrcrRrrr
41 RyY#u#u# #FFFFFFF FFFFFFFF FFFFFuf# u#u#YRrR rcrRrrrr
42 RRcR#uFu FFFFFFFF FFFFFFFF FFFFuFuf u#YyRrRc rRrrrRrr
43 RcRRY#uF FFFFFFFF FFFFFFFF FFFuFufu #YyRrcRr RrcRrrrr
44 YYYYYy#u FFFFFFFF FFFFFFFF FFuFufu# YYyRrcRr RrRcrrrr
45 yRRRRYy# uFFFFFFF FFFFFFFF FuFufu#Y yRrRcRrR rcRrrrrr
46 RLRRRRRY #uFFFFFF FFFFFFFF uFufu#Yy RrRcRrRr cRrRrrrr
47 RLLRRRRR Y#uFuFFF FFFFFFuF ufu#YyRr RcRrRrcR rRrrrrrr
48 RRLLRRRR RY###### ######## ####YyRR rRcRrcRr RrrrrrRr
49 rRRLLRRR RRYYYYYY YYYYYYYY YYYYyRRR rRcRrcRr RrcrrrRr
50 rrRRLLRR RRRyyyyy yyyyyyyy yyyyRRRr RcRrcRrR rcrrrrrr
51 crRRRLLR RRRRRRRR RRRRRRRR RRRRRRrR cRrcRrRr crrrrrrr
52 rcrRRRLL RRRRRRRR RRRRRRRR RRRRRRRr RcRrcRrc rrrrrrrr
53 rrcrRRRR LRRRYRRR RRRRRRRR RRRRRRRR RRRYRRRr rcrrrrrr
54 rcrrRRRR RLRRRYRR RRRRRRYY YYRRRRRR RRYRRRrr crrrrrrr
55 rrcrrRRR RRLRRRYR RRRRYWYy YyRRRRRR RYRRRRrr rcrrrrrr
56 rcrrrRRR RRRLRRRY RRRRyYYy yRRRRRRY RRRRRrrr crrrrrrr
57 rrcrrrRR RRRRLRRR YRRRRRRR RRRRRRYR RRRRrrrr rcrrrrrr
58 rcrrrrRR RRRRRLRR RYRRRRRR RRRRRYRR RRRrrrrr crrrrrrr
59 rrcrrrrR RRRRRRLR RRYRRRRR RRRRYRRR RRrrrrrr rcrrrrrr
60 rcrrrrrR RRRRRRRL RRRYRRRR RRRYRRRR Rrrrrrrr crrrrrrr
61 rrcrrrrr RRRRRRRR LRRRYRRR RRYRRRRR rrrrrrrr rcrrrrrr
62 rcrrrrrr RRRRRRRR RLRRRYRR RYRRRRRr rrrrrrrr crrrrrrr
63 rrcrrrrr rRRRRRRR RRLRRRYR YRRRRRrr rrrrrrrr rcrrrrrr
""")

# ---------------------------------------------------------------- stamps ('.' keeps the base)
# brows: tufts of lit fur over each eye, the inner ends raised a little (attentive)
BROW_L = P.stamp("""
....KQQK.
.KjK...KK
K........
""")
BROW_R = P.stamp("""
.KQQK...
K....jK.
.......K
""")
# eyes: big and gold, the iris shaded under the lid, a black slit pupil, the catchlight on the upper left
EYE_L = P.stamp("""
..######..
.#yyyyyy#.
#yyY##Yyy#
#yYW##YYY#
#YYY##YYY#
#YYY##YYW#
.#YY##YY#.
..#Y##Y#..
...####...
""")
EYE_R = P.stamp("""
.#####.
#yyyyy#
#yY#Yy#
#YW#YY#
#YY#YY#
#YY#YW#
.#Y#Y#.
..###..
""")
# eyes closed: the lid in fur, the lid line a downward arc, a lash tuft at the outer end
EYE_L_CLOSED = P.stamp("""
..........
..FFFFFF..
.FvKKKKvF.
FvKKjjKKvF
#FvKKKKvF#
.##FvvF##.
...####...
..........
..........
""")
EYE_R_CLOSED = P.stamp("""
.......
.FFFFF.
FvKKKvF
FKKjKKF
#FvKvF#
.##F##.
..###..
.......
""")
NOSE = P.stamp("""
.###.
#nnn#
.#n#.
..#..
""")
MOUTH = P.stamp("""
...#...
#..#..#
.##.##.
""")
MOUTH_TALK = P.stamp("""
...#...
##.#.##
#WnnnW#
.#nnn#.
..###..
""")
# whiskers in the brightest sheen, three on each side, and the dark whisker roots on the pads
WHISKERS = {27: [(42, "q")], 28: [(15, "qq"), (39, "qqq")], 29: [(17, "qqq"), (36, "qqq")],
            30: [(20, "q"), (34, "qq")], 31: [(40, "qqqq")], 32: [(14, "qq"), (34, "qqqqqq")],
            33: [(15, "qqqqqqq")], 34: [(20, "q"), (34, "qq")], 35: [(18, "qq"), (36, "qqq")],
            36: [(16, "qq"), (39, "qq")], 37: [(41, "q")]}
# fur strokes placed by hand along the fur's growth: up and out on the brow, out and down on the cheeks
# and chin; lit strokes on the lit upper left, dark ones on the far side and below
LIT_A = P.stamp("K.\n.v")
LIT_B = P.stamp(".K\nv.")
DARK_C = P.stamp("f.\n.u")
DARK_D = P.stamp(".f\nu.")
SHEEN = P.stamp("Q\nK")
STROKES = [(LIT_A, 9, 10), (LIT_A, 13, 9), (LIT_A, 16, 11), (LIT_A, 11, 13), (LIT_A, 15, 14), (LIT_A, 19, 13),
           (LIT_A, 8, 15), (SHEEN, 12, 8), (SHEEN, 18, 8), (SHEEN, 22, 9), (DARK_D, 26, 10), (DARK_D, 30, 9),
           (DARK_D, 34, 11), (DARK_D, 28, 13), (DARK_D, 33, 14), (DARK_D, 37, 12), (DARK_D, 39, 9),
           (DARK_D, 31, 16), (DARK_D, 36, 16), (DARK_D, 25, 15), (LIT_B, 4, 26), (LIT_B, 7, 28), (LIT_B, 3, 31),
           (LIT_B, 6, 33), (LIT_B, 9, 30), (LIT_B, 5, 36), (LIT_B, 8, 38), (LIT_B, 11, 35), (LIT_B, 7, 21),
           (LIT_B, 4, 18), (LIT_B, 8, 24), (SHEEN, 3, 13), (SHEEN, 5, 22), (DARK_C, 36, 27), (DARK_C, 38, 30),
           (DARK_C, 35, 33), (DARK_C, 37, 36), (DARK_C, 33, 38), (DARK_C, 31, 40), (DARK_C, 38, 20),
           (DARK_C, 40, 24), (DARK_C, 37, 23), (DARK_C, 15, 40), (DARK_C, 19, 42), (DARK_D, 24, 43),
           (DARK_C, 28, 41), (DARK_D, 13, 44), (DARK_C, 22, 46), (DARK_D, 17, 45), (LIT_B, 12, 40),
           (LIT_B, 14, 37), (DARK_C, 26, 38), (DARK_D, 20, 39)]
# the robe's folds, drawn as lines by hand: a lit ridge beside each shadowed crease
FOLDS = {51: [(3, "L"), (44, "r")], 52: [(3, "Lr"), (43, "Lr")], 53: [(4, "Lr"), (42, "Lr")],
         54: [(4, "Lr"), (41, "Lr")], 55: [(5, "Lr"), (8, "c"), (40, "Lr")], 56: [(5, "Lr"), (8, "Lr"), (39, "Lr")],
         57: [(6, "Lr"), (9, "Lr"), (38, "Lr"), (35, "c")], 58: [(6, "Lr"), (10, "Lr"), (37, "Lr"), (34, "Lr")],
         59: [(7, "Lr"), (11, "Lr"), (36, "Lr"), (33, "Lr")], 60: [(7, "Lr"), (11, "Lr"), (35, "Lr"), (32, "Lr")],
         61: [(8, "Lr"), (12, "Lr"), (34, "Lr"), (31, "Lr")], 62: [(8, "Lr"), (13, "Lr"), (33, "Lr"), (30, "Lr")],
         63: [(9, "Lr"), (13, "Lr"), (32, "Lr"), (29, "Lr")]}
ROOTS = [(23, 31), (25, 32), (23, 33), (31, 31), (29, 32), (31, 33)]

POS = {"brow_l": (11, 14), "brow_r": (28, 15), "eye_l": (11, 17), "eye_r": (29, 18), "nose": (25, 28),
       "mouth": (24, 32)}


# the satchel's strap: leather, lit along its upper edge, two pixels wide between shadowed edges, from her right shoulder (the viewer's
# left) down across the robe and its gold trim toward her left hip
STRAP = {50 + t: [(5 + t, "rOL"), (8 + t, "r")] for t in range(14)}


def compose(expr="neutral"):
    g = BASE
    for st, x, y in STROKES:
        g = P.paste(g, st, x, y)
    g = P.patch(P.patch(P.patch(g, FOLDS), STRAP), WHISKERS)
    for x, y in ROOTS:
        g = P.patch(g, {y: [(x, "f")]})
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
