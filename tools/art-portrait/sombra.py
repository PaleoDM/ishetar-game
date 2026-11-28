"""Sombra's 48x64 dialogue portrait, townsfolk pass, version A, on Slade: three expressions as palette-keyed grids.

    python3 -I sombra.py                 # writes out/sombra-portrait.png (neutral, talking, eyes closed)
    python3 -I sombra.py neutral         # ruled ASCII of one expression

The user, on pass 1 (a flat, front-facing cat face; kept as sombra_pass1.py): "Sombra's is awful... Sombra should be
built off of Slade", and then "The promoted version of Gerhalt is also a good comp for Sombra". So two versions, for
an A/B: A on Slade, B on Gerhalt's promoted portrait.

A reskin (D-103) on the construction of SF2's furred beast head turned toward the text box: a big near ear at the upper left, the eye high, the long muzzle forward and down, a collar below. SF2 has no cat. Kept from the base: the head's turn and silhouette, the ear's place
and size, the eye's height, the muzzle's line and the collar's place. Everything inside is ours: the near-black fur
modelled in five tones (lit planes on the crown, brow and cheek, the shadow side away from the light) with a warm rim
on the edges that face her staff's glow; the pale warm muzzle with its dusky nose and mouth; the red inner ear; the
big gold eye with a slit pupil and a catchlight; the whiskers; the umber robe with its hood down as a cowl where the
base's collar sits, the cowl's gold edge and the satchel's strap across her chest; the library behind her.

BASE was laid out by a scratch script from the base's silhouette (its regions only: ear, head, muzzle, collar) with
our own fill, then pasted here. Keys u, j and M are hand-placed dither (pgrid.dither).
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
KEY = "sombra"
SHEET_KEY = "townsfolk-sombra"
BASE_NAME = "slade"
BASE_SHEET, BASE_MIRROR = "slade", False
REFS = [
    ("character art (read-only)", os.path.join(K.ARCHIVE, "Monster Portraits", "Sombra Portrait.png"), ("h", 256)),
    ("the user's sprite of her (read-only)", os.path.join(K.ARCHIVE, "Monster Sprites", "Sombra South.png"), ("h", 160)),
]
LINES = ["What you've learned doesn't", "leave you. It only goes", "quiet. I can wake it again."]

# 15 colours on the Genesis grid. A black cat lit warm, as in the user's portrait: near-black greys with a warm rim
# from her staff's glow. Shared tones: the rim's hot gold is the robe's trim and the book spines' gilt; the gold
# shade is the rim, the iris's shade and the lamplight on the shelves; the red is her inner ears, her nose and a
# book; the leather is the strap and the shelves' wood.
PAL = {
    "#": 0x000000,  # ink
    "d": 0x242424,  # fur, deep
    "f": 0x484848,  # fur
    "F": 0x906C6C,  # fur, lit: a warm brown-grey, black fur in her staff's light
    "m": 0xB4906C,  # the muzzle, a pale warm grey
    "r": 0xB46C24,  # the warm rim, the iris's shade, lamplight
    "R": 0xFCB448,  # the rim's hottest, the robe's gold trim, gilt
    "Y": 0xFCD848,  # her eyes, gold
    "W": 0xFCFCD8,  # the catchlight
    "w": 0xD8D8B4,  # whiskers
    "e": 0xB44848,  # inner ear, nose, a book
    "E": 0x6C2424,  # inner ear's shade, the mouth's inside
    "C": 0x6C4848,  # the robe, umber
    "c": 0x482424,  # robe shadow
    "L": 0x906C48,  # leather: the strap, the shelves
}
DITHER = {"u": ("f", "d"), "j": ("F", "f"), "M": ("m", "f")}


def shelves():
    """The library behind her in her staff's warm light: book spines of set widths and colours between shelf boards,
    gilt bands on the leather ones; the spines run light (gold, leather, red) so the black cat stands out on them."""
    widths = [3, 2, 3, 3, 2, 4, 2, 3, 2, 3, 3, 2, 4, 3, 2, 3, 2, 3]
    tones = "RLeYLRcLYeRLCRLeYL"
    spine = []
    for w, t in zip(widths, tones):
        spine += [t] * w
    spine = (spine * 2)[:48]
    out = []
    for y in range(64):
        if y % 21 in (0, 1):
            out.append("L" * 48 if y % 21 == 0 else "c" * 48)
            continue
        r = ""
        for x in range(48):
            k = spine[(x + (y // 21) * 5) % 48]
            if y % 21 in (5, 15) and k in "CLe":
                k = "Y" if x % 3 else "r"
            if x in (sum(widths[:i]) for i in range(len(widths))) and k != "c":
                k = "c"
            r += k
        out.append(r)
    return out


BACKDROP = shelves()

BASE = P.grid("""
 0 ......#........................##...............
 1 ......##.......................##...............
 2 .....#ff#..............##.....#####.............
 3 .....#ff#............##rF###..####..............
 4 .....#fff#......#..##rFFFFFj##rf###.............
 5 ....#ffff#....#.###rFFFFFFFFjjjjf##.............
 6 ....#ffef#....##rFFFFFFFFFFFjjjjff##............
 7 ....#feeff#...#rFFFFFFFFFFFFjjjjjfff#...........
 8 ....#feeff#...#rFFFFFFFFFFFFjjjjjffff#..........
 9 ...#fffeeff#..#rFFFFFFFFFFFFjjjjjfffff#.........
10 ...#ffefeff#..#rFFFFFFFFFFFFjjjjjfffffu#........
11 ...#feeefeff#.#rFFFFFFFFFFFFjjjjffffff#.........
12 ..#ffeEefEff#.#rFFFFFFFFFFFjjjjjfffffff#........
13 ..#ffeeeefef#.#rFFFFFFFFFFFjjjjjffffffuu#.......
14 ..#feEeeEfeff#rFFFFFFFFFFFjjjjjjffffffuuu#......
15 .#ffeeeeefeffFFFFFFFFFFFFFjjjjjfffffffuuu#......
16 .#ffEeeEefEffFFFFFFFFFFFFjjjjjjfffffffuuuu#.....
17 .#feeeeeeefffFFFFFFFFFFFFjjjjjffffffffuuuuu##...
18 .#fEeeEeeEfffFFFFFFFFFFFjjjjjjfffffffuuuuuuff#..
19 #ffeeeeeeefffFFFFFFFFFFjjjjjjffffffffuuuuuufff#.
20 #ffeeEeeEffffFFFFFFFFFjjjjjjjffffffffuuuuudeff#.
21 #ffeeeeeeffffFFFFFFFFjjjjjjjffffffffuuuuuudedf#.
22 .#ffEeeEfffffFFFFFFFjjjjjjjfffffffffuuuuueddef#.
23 .#ffeeeefffefFFFFFjjjjjjjjfffffffffuuuuuuedeef#.
24 ..#ffeEeffffEFFFjjjjjjjjjfffffffffuuuuuuuedeef#.
25 ..#fffeefffffjjjjjjjjjjjfffffffmmmmmmuuuedeeff#.
26 ...#ffffffffejjjjjjjjjjffffffffmmmmmmMMuddefff#.
27 ....#ffffffffjjjjjjjjjfffffffffmmmmmmmuMdddff#..
28 .....#fffffefjjjjjjjfffffffffffmmmmmmuMdMddd#...
29 ......#rffjjjjjjjjfffffffffffffmmmmmuMuddddd#...
30 .......#rfffffffffffffffffffffummmmmMuddddddd#..
31 .......#rffffffffffffffffffffuummmmmuMdddddddd#.
32 .......#rffffffffffffffffffuuuummmmuMddddddd####
33 .......#rfffffffffffffffffuuuuummMMMdMddddd#....
34 ........##fffffffffffffffuuuuuumMMudddddddd#....
35 ..........#rfffffffffffuuuuuuuuuuuMMdfdfddd#....
36 .........##ufffffffffuuuuuuuuuuMMMMffdddddd#....
37 .........#.#ruuuuuuuuuuuuuuuuuuMMfffdddfddd#....
38 ...........#ruuuuuuuuuuuuuuuuudfffddfffdddd#....
39 ............#ruuuuuuuuuuuuuuudddddddddddddd#....
40 ............#ruuuuuuuuuuuuuddddddddddddddd#.....
41 .............#ruuuuuuuuuudddddddddddddddd#......
42 .............#ruuuuuuuuddddddddddddddddd#.......
43 .............#rddddddddddddddddddddddd##........
44 ..............#rdddddddddddddddddddd##..........
45 ..............#rddddddddddddddddddd#............
46 ..............#rdddddddddddddddddd#.............
47 ............######################..............
48 ..........##RRRRRRRRRRRRRRRRRRRRR#..............
49 ........##CCrCcrCCrCCrCCrCCrcCrCC#..............
50 ......##LcCCCCCCcCCCCCCcCCCCCCcCC#..............
51 ....##CcLLccCCCCCCcCCCCCCcCCCCCCc#..............
52 ..##CCcCcLLcCcCCCCCCcCCCCCCcCCCCC#..............
53 ##CCCCCCccLLcCCcCCCCCCcCCCCCCcCCC#..............
54 #CCcCCCCCCcLLcCCCcCCCCCCcCCCCCCcC#..............
55 #CCCCcCCCCCcLLcCCCCcCCCCCCcCCCCCC#..............
56 #CCCCCCcCCCCcLLcCCCCCcCCCCCCcCCCC#..............
57 #CcCCCCCCcCCCcLLcCCCCCCcCCCCCCcCC#..............
58 #CCCcCCCCCCcCCcLLccCCCCCCcCCCCCCc#..............
59 #CCCCCcCCCCCCcCcLLcCcCCCCCCcCCCCC#..............
60 #cCCCCCCcCCCCCCccLLcCCcCCCCCCcCCC#..............
61 #CCcCCCCCCcCCCCCCcLLcCCCcCCCCCCc#...............
62 #CCCCcCCCCCCcCCCCCcLLcCCCCcCCCC#................
63 ###############################.................
""")

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# the near eye: gold, a vertical slit pupil, the catchlight on the lit side, the lower lid in the gold's shade
EYE = P.stamp("""
..#####..
.#YYYYW#.
#YYYY#YY#
#YYY##YY#
#rYY#YYr#
.#rrrrr#.
..#####..
""")
EYE_CLOSED = P.stamp("""
..fffff..
.fFFFFff.
fFFFjjjff
#jjjjjjf#
.#fffff#.
..#####..
.........
""")
NOSE = P.stamp("""
.##.
#ee#
#eE#
.##.
""")
# the mouth: a short line from under the nose, curling back; talking opens it on a dark mouth and the tongue
MOUTH = P.stamp("""
.........#.
........#..
....####...
..##.......
...........
""")
MOUTH_TALK = P.stamp("""
......####.
....##EEE#.
..##EEEeE#.
.#EEEeeeE#.
.#EEEeee#..
..#EEEE#...
...####....
""")
WHISKERS = P.stamp("""
....wwww
www.....
.....www
..www...
......ww
""")
POS = {"eye": (17, 15), "nose": (41, 29), "mouth": (33, 32), "whiskers": (37, 33)}


def compose(expr="neutral"):
    g = BASE
    g = P.paste(g, EYE_CLOSED if expr == "closed" else EYE, *POS["eye"])
    g = P.paste(g, MOUTH_TALK if expr == "talking" else MOUTH, *POS["mouth"])
    g = P.paste(g, NOSE, *POS["nose"])
    g = P.paste(g, WHISKERS, *POS["whiskers"])
    return g


EXPRS = K.EXPRS
frames, images, main = K.bind(globals())

if __name__ == "__main__":
    K.cli(globals())
