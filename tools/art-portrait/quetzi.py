"""Quetzi's 48x64 dialogue portrait, drawn by hand on two SF2 enemy sprites, the Wyvern and the Pyrohydra (the user's
choice of base, 2026-11-29: "quetzi i would use a mix of pyrohydra and wyvern as a base").

    python3 -I quetzi.py                 # writes out/quetzi-portrait.png (neutral, talking, eyes closed)
    python3 -I quetzi.py neutral         # ruled ASCII of one expression

A stand-in, approved by the PM for the user (2026-11-29): the user asked for Hrothgar and Quetzi "decent" so that
Chapter 1's art is done, as the one exception to D-198.

The bases (art-reference/sf2/enemies/, read-only; no SEGA pixels are stored here), construction only:
- the Wyvern (wyvern.png), for the head and face: a frontal dragon's head, the skull broad under two horns sweeping up
  and out at its top corners, heavy brow ridges with the eyes under them on the front plane either side of the snout's
  bridge, the cheeks widest at the eye line, then the head narrowing into a short foreshortened muzzle with the
  nostrils at its end and the mouth across it.
- the Pyrohydra (pyrohydra.png), for the serpent: the long neck rising under the jaw with its belly in segmented
  plates (each a lit top row, a shade and a seam), the scales' 50% checkers where the tones meet, the barbels at the
  mouth's corners and the slit-pupilled eyes.
SF2's portraits give only the frame, the crop and the expression rules (portrait-grammar.md section 1): 48x64, the
head filling the frame, neutral, talking (mouth only) and eyes closed (eyes only).

Repainted into Quetzi from the user's art of her (Archive/.../Monster Sprites/Quetzi {North,South,East,West}.png,
read-only) and her approved map sprite (tools/art-map/ch1_quetzi.py, pass A): teal scales with lighter spots, two
gold horns and gold spines down the sides of her head, big gold eyes, a cream throat and belly, and her great golden
wings spread behind her, yellow at the top through orange to red-orange tips; the sea's slate blue behind her (the
shrine stands by the sea). Everything that made the Wyvern (its blue hide, red eyes, bat wings and fangs) and the
Pyrohydra (its orange-brown scales, grey plates and three heads) is gone. "A little dragon. She's so pretty!": the
eyes are big and calm under softly arched brows, the mouth smiles a little.

BASE was laid out in a scratch draft, by hand: the wings first, each feather placed with pgrid.leaf (root, tip, width
and tones chosen by hand, back to front from the low tips up the fan); the neck as spans per row swaying a pixel as
it falls, with the belly plates down its middle; the head as tone runs typed per row on the Wyvern's construction
(ink, the lit near side, a checker, the mid, a checker, the far side's shadow); the horns and spines with
pgrid.leaf; then the brow ridges, the snout's bridge, the muzzle, the scale plates, the spots and the barbels as
hand-placed runs. It was pasted here and is edited by hand. The features are stamps; the expressions differ only in
the eyes and the mouth.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as R  # noqa: E402
import pgrid as P  # noqa: E402

OUT = R.OUT
NAME = "Quetzi"
KEY = "quetzi"
BASE_SHEET, BASE_MIRROR = None, False  # no SF2 portrait: the bases are two enemy sprites (BASES)
BASES = [os.path.join(R.ROOT, "art-reference", "sf2", "enemies", n) for n in ("wyvern.png", "pyrohydra.png")]
ART = os.path.join(R.ARCHIVE, "Monster Sprites", "Quetzi South.png")
REFS = [("the user's art of her (read-only)", ART, ("h", 256)),
        ("approved map sprite at 4x", os.path.join(R.MAP_OUT, "ch1-quetzi-map.png"), ("k", 4))]
LINES = ["*cough cough*. Thank you", "heroes. I'm so lucky you", "came when you did."]  # c1-maple.json

# 15 colours on the Genesis grid, after the map sprite (teal scales, the cream belly, gold horns and eyes, the yellow,
# orange and red-orange feathers). Shared tones: the gold is the horns, the spines, the irises and the upper
# feathers; the orange is the horns' and the irises' shade and the middle feathers; the red-orange is the feathers'
# tips, their rims and the tongue; the cream is the throat, the plates, the feathers' lit rims, the barbels and the
# fangs; the scales' deep tone is the mouth's inside.
PAL = {
    "#": 0x002424,  # ink, a teal black
    "H": 0x90D8D8,  # scales' highlight, her light spots
    "T": 0x48B4B4,  # scales, lit
    "t": 0x249090,  # scales
    "n": 0x246C6C,  # scales, shadow
    "N": 0x244848,  # scales, deep; the mouth's inside
    "C": 0xFCFCB4,  # cream: the throat and belly, lit; the feathers' lit rims; the barbels; the fangs
    "c": 0xD8D890,  # cream shade
    "y": 0xB4B46C,  # cream's deep shade: the plates' seams
    "Y": 0xFCD848,  # gold: horns, spines, eyes, the upper feathers
    "O": 0xFC9024,  # orange: the horns' and the eyes' shade, the middle feathers
    "o": 0xD86C24,  # red-orange: the feathers' tips and rims, the tongue
    "W": 0xFCFCFC,  # catchlights
    "v": 0x486C90,  # backdrop: the sky over the sea
    "V": 0x24486C,  # backdrop: the sea
}
# hand-placed 50% checkers between two tones
DITHER = {"x": ("T", "t"), "z": ("t", "n"), "u": ("n", "N"), "j": ("C", "c")}
BACKDROP = P.backdrop([(0, "v"), (30, "V")])

BASE = P.grid("""
 0 ........ ....Cooo ........ ........ CCoo.... ........
 1 ........ ....CYYO o....... .......C YYYo.... ........
 2 ........ ....CYYO Oo...... ......CY YYOo.... ........
 3 ........ ....CYYY Oo...... ......CY YYOo.... ........
 4 ........ ....CYYY Oo...... ......CY YOOo.... ........
 5 ...Y.... .....CYY YOoTTTTT xxtttCYY YOo..... ....o...
 6 ....oY.. .....CYY YOoTTTTx xttttCYY OOo..... ..Yo....
 7 .....oYY ....#TCY HToTTHTx xttTtCYY Oon#.... YYo.....
 8 .....oOO YY.#TTTn TTnTnTTn xtnttnoo ozzn#.YY OOo.....
 9 ......oO OY#TTTTT TTTTTTHx xttttttt tzznn#YO Oo......
10 .......o OOYTTHTT TTHTTTTx TtttttTt tzznnYOO o.......
11 ........ ooYTnTTn TnTTnTTx tntttntt nzznnooo ........
12 ........ .#TTTTTT TTTTTTTx xtTttttt tzznnn#. ........
13 ........ #THTTTTH TTTTTHTx xttTtttt ttznnnn# ........
14 .Y...... #nTTnTnT TnTTnTTn xtnttntt nnznnnn# ......Y.
15 .oYYYY.# TTTTTTTT THTTTTTx xtttttTt tzznnnnn #.YYYYo.
16 ..oOOYY# TTTTTTTT nTTnTTTx xttttntt nzznnnnn #YYOOo..
17 ...oOOOY TTTTTHHH HTTTTTTx xttttTTT Tzznnnnn YOOOo...
18 ....oooY TTTHHHHH HHTTTTTx xtttTTTT Ttznnnnn oooo....
19 ......#T TTTHHHTT TTxtTTTx xttTTttt tttznnnn n#......
20 ...oo.#T TTnnnnnn nnnnTTTx xttnnnnn nnnnunnn n#.Co...
21 ...oYo#T TTTTTTTT TTTTTHTt tttttttt tzznnnnn n#CYo...
22 ....oY#T TTTTTTTT TTTTTHTt tttttttt tzznnnnn n#Yo....
23 .....o#T HTTTTTTT TTTTTTTx xttttttt tzznnntn n#o.....
24 .....o#n TTnTTTTT TTTTTTTx xttttttt tzznnntn n#o.....
25 ......#T THTTTTTT TTTTTTTx xttttttt tzznnnnn n#......
26 C.....#T TTTTTTTT TTTTHHTT ttzttttt tzznnnnn n#.....C
27 oCCCCYYY YTTTnnnn nnnTHHTT ttztnnnn nnnnnnno YYYCCCoo
28 .oYYYOOO oTTTTttt ttTTHHTT ttzttnnn nnznnnno OOOYYYo.
29 ..YOoooo Y#TTTTTT TTTTHHTT tttztttt tzznnn#Y ooooOY..
30 .YoooOYY YYHTTTTT TTTTTTTx xttttttt tzztn#YY YYOoooo.
31 .....oOO YYnTnTTT TTTTTTTx xttttttt tznn#YYY OOo.....
32 ......oO OOYY#TTT TTTHHHTT Tttttztt zzn#YYOO Oo......
33 CCCCCCYo ooOO#TTT TTTTTTTx xttttttt zzn#OOoo oYCCCCCC
34 ooYYYYYY YYoo#TTn TTTHHHHT Ttttzntt zzn#ooYY YYYYYYoo
35 ..ooOOYY YYYYY#Tn TTHHHHHT Ttttzntz zn#YYYYY YYOOoo..
36 ....oOOO OOOYY#Tn tTTHHHTT Ttttzntz zn#YYOOO OOOo....
37 .....ooO Ooooo#Tn ttTTTTTT tttnzntz zn#ooooO Ooo.....
38 ....YYYo oOYYY#Tn nttTTTTt tttnnntz zn#YYYOo oYYY....
39 .YYYOOOO OOOOO#Nn nttttttt tnnnnNtz zn#OOOOO OOOOYYY.
40 YYYYYYYY YYYYYCNn ntTTTTTt tnnnnNtz znCYYYYY YYYYYYYo
41 .ooooooo oooCC#Nn tTTTTTTT ttnnnNtz zn#CCooo ooooooo.
42 ....oooo oCYoo.#T TTTTTTTx xtttttzz n#.ooYCo oooo....
43 .....YYo YoOYY.#T CCCCCjjc cccccccc yt#YYOoY oYY.....
44 ...YYOOY OOOYYY.# TCCCCjjc cccccccy t#oYYOOO YOOYY...
45 ..YOOOOY YYYooo.# TCCCCjjc cccccccy t#oooYYY YOOOOY..
46 YYYYYYoo oooooo.# #TCCCjjc ccccccct #.oooooo ooYYYYYY
47 oooooooo ooooY..# T#CCCjjc ccccccy# #..Yoooo oooooooo
48 .....ooo ooOOYY.# TxCCCCCC CCCCCczn #.oYOOoo ooo.....
49 .....YOO OOYYYo.# TxCjjjjj jjjjjjcz n#oYYYOO OOY.....
50 ....YOOO YYYooo.# Txyccccc ccccccyz n#oooYYY OOOY....
51 ...YOOYY ooooo... #TxCCCCC CCCCCCcz n#.ooooo YYOOY...
52 .YYOYYoo oooooO.. #TxCjjjj jjjjjjcz n##ooooo ooYYOYY.
53 YYYYoooo oooOO#.. #Txycccc ccccccyz n##OOooo ooooYYYY
54 Yooooooo ooOOo#.. #TxCCCCC CCCCCCCc zn#oOOoo oooooooY
55 .....Ooo oOOoo#.. #TxCjjjj jjjjjjjc zn#ooOOo ooO.....
56 ....OooO Oooo#OO. #Txycccc cccccccy zn##oooO OooO....
57 ....OoOO ooo#oOo# .#TxCCCC CCCCCCCc zn#o#ooo OOoO....
58 ...OoOOo o##oOoo# .#TxCjjj jjjjjjjc zn#Oo##o oOOoO...
59 ..OOOoo# #ooOOo#. .#Txyccc cccccccy zn#OOoo# #ooOOO..
60 ..OO###O ooOOoo#. .#TxCCCC CCCCCCCC czn#OOoo ####OO..
61 .O##...O oOOoo#.. .#TxCjjj jjjjjjjj czn#oOOo #...##O.
62 O.....Oo OOoo##.. .#Txyccc cccccccc yzn#ooOO o#.....O
63 ......OO ####.... .#TxCCCC CCCCCCCC czn#OOOO ##......
""")

# finished by hand: more scale plates, so the head reads as scaled (the Pyrohydra's): on the lit cheek a highlight on
# top and a shadow rim under it; in the mid band a lit top and a shadow rim; on the far side a mid top and a deep rim
SCALES = {
    17: [(8, "nTTn")],
    28: [(10, "HT"), (35, "tn")], 29: [(10, "nTTn"), (34, "NttN"), (26, "Tt")],
    30: [(14, "HT"), (18, "HT"), (25, "nttn")], 31: [(13, "nTTn"), (17, "nTTn")],
    12: [(35, "tn")], 13: [(34, "NttN")], 15: [(36, "tn")], 16: [(9, "HT"), (35, "NttN")],
    18: [(36, "tn")], 19: [(8, "H"), (35, "NttN")], 24: [(38, "tn")], 25: [(37, "NttN")],
    # a few more of her light spots
    10: [(9, "")], 26: [(9, "H")], 32: [(15, "H")],
}
BASE = P.patch(BASE, SCALES)

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# the eyes: big gold almonds open under the brow's shadow, a lash flicking up at the outer corner, a slit pupil, the
# catchlight on the iris's upper left, gold above fading to orange below
EYE_L = P.stamp("""
#..#####..
.#.YYYYY#.
##WWYY#YO#
.#WYYY#YO#
..#OYY#Oo#
...#OO#o#.
....####..
""")
EYE_R = P.stamp("""
..#####..#
.#YYYYY.#.
#WWY#YYO##
#WYY#YYO#.
#OYY#OOo#.
.#OO#oo#..
..####....
""")
# eyes closed: the scaled lid down with a sheen dab, the lash a line curving down in the middle, the flick kept
EYE_L_CLOSED = P.stamp("""
#..nnnnn..
.#nTTHHTn.
##TTTTTTt.
.#tTTTTtt#
..##tTt##.
....###...
""")
EYE_R_CLOSED = P.stamp("""
..nnnnn..#
.nTHHTTn#.
.TTTTTTt##
#tTTTTtt#.
.##tTt##..
...###....
""")
# the nostrils at the muzzle's end
NOSTRIL_L = P.stamp("""
##.
#nt
""")
NOSTRIL_R = P.stamp("""
.##
tn#
""")
# the mouth: a line across the muzzle, its corners lifted (a gentle smile)
MOUTH = P.stamp("""
##................##
..################..
""")
# talking: the jaw parts on two small fangs, the dark inside and the tongue
MOUTH_TALK = P.stamp("""
##................##
..#CNNNNNNNNNNNNC#..
...#NNooooooooNN#...
....############....
""")
POS = {"eye_l": (11, 21), "eye_r": (27, 21), "nostril_l": (17, 37), "nostril_r": (28, 37), "mouth": (14, 41)}


def compose(expr="neutral"):
    g = list(BASE)
    if expr == "closed":
        g = P.paste(g, EYE_L_CLOSED, *POS["eye_l"])
        g = P.paste(g, EYE_R_CLOSED, *POS["eye_r"])
    else:
        g = P.paste(g, EYE_L, *POS["eye_l"])
        g = P.paste(g, EYE_R, *POS["eye_r"])
    g = P.paste(g, NOSTRIL_L, *POS["nostril_l"])
    g = P.paste(g, NOSTRIL_R, *POS["nostril_r"])
    g = P.paste(g, MOUTH_TALK if expr == "talking" else MOUTH, *POS["mouth"])
    return g


EXPRS = R.EXPRS
frames, images, main = R.bind(globals())

if __name__ == "__main__":
    R.cli(globals())
