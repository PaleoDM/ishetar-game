"""Old Hrothgar's 48x64 dialogue portrait, drawn by hand on SF2's Gyan, mirrored (portrait-grammar.md section 10).

    python3 -I hrothgar.py                 # writes out/hrothgar-portrait.png (neutral, talking, eyes closed)
    python3 -I hrothgar.py neutral         # ruled ASCII of one expression

A stand-in, approved by the PM for the user (2026-11-29): the user asked for Hrothgar and Quetzi "decent" so that
Chapter 1's art is done, as the one exception to D-198.

A reskin (D-103) on the construction of Shining Force II's Gyan, mirrored so he turns toward the text box (section 9):
the dwarf's broad head filling the frame with the crown cut by the top edge, a strong three-quarter turn, so the near
eye sits large left of the centre (x 14-22) and the far eye small by the far contour (x 32-37), the big nose between
them running down to a bulb at rows 28-33, the far ear out at the right edge, the near ear at the left edge behind the
sideburn, and the beard filling the lower half from the moustache (row 34) to the frame's foot.

Repainted into Hrothgar from his approved map sprite (content/ishetar/art/sprites/hrothgar-map.json; the user has no
art of him, in the Art Assets or the original game): bald, the dome lit from the top-left with a sheen and age spots
and three lines across the brow; grey hair at the temples over round ears; bushy white brows; small grey-blue eyes;
a big ruddy nose and ruddy cheeks; a white moustache sweeping out both ways over a white beard forked into two braids
with brass rings; the faded red coat at the shoulders and the leather apron with its brass buckle between the
braids; firelit wood behind him. Everything that made Gyan (the horned gold helmet, the red-brown beard, his wide
blue eyes, the sky) is gone.

BASE was laid out in a scratch draft, by hand: the dome, the face, the ears, the coat and the apron as spans per row
following Gyan's masses (his material map: helmet, skin, beard, eyes); every grey pixel then became a back mass,
and the hair was laid on it lock by lock with pgrid.leaf, back to front, each root, tip and width chosen by hand
(the far cheek's locks, the near sideburn, five front locks of the beard, two sweeps of the moustache each side,
the tufts at the temples, two tuft ends standing out past the skull into the backdrop). The sheen, the age spots,
the brow's lines, the cheek's flush and fold, the coat's lit shoulder, the rings' glint and shade and the plaited
braid tips are hand-placed runs. It was pasted here and is edited by hand. The features are stamps; the expressions
differ only in the eyes and the mouth.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as R  # noqa: E402
import pgrid as P  # noqa: E402

OUT = R.OUT
NAME = "Hrothgar"
KEY = "hrothgar"
BASE_SHEET, BASE_MIRROR = "gyan", True
REFS = [("approved map sprite at 4x", os.path.join(R.MAP_OUT, "npc-hrothgar-map.png"), ("k", 4))]
LINES = ["I may be an old veteran, but", "I can still help you learn", "combat tactics!"]

# 15 colours on the Genesis grid, after the map sprite (ruddy skin, white hair, the faded red coat, leather, brass).
# Shared tones: the skin's line is the leather, the brass's dark and the backdrop's upper band (firelit wood); the
# skin's shadow is the brass's shade; the ruddy flush is the coat's lit folds; the coat's shadow is the backdrop's
# lower band; white is the hair's light, the dome's sheen, the eye whites, the catchlights and the teeth.
PAL = {
    "#": 0x240000,  # ink, a warm black
    "W": 0xFCFCFC,  # hair light, the sheen, eye whites, catchlights, teeth, the rings' glint
    "B": 0xD8D8D8,  # hair
    "b": 0xB4B4B4,  # hair grey; the eye whites' shade
    "d": 0x909090,  # hair shadow
    "g": 0x6C6C6C,  # hair's darkest: the gaps between locks
    "S": 0xFCD8B4,  # skin light
    "s": 0xFCB490,  # skin
    "e": 0xD8906C,  # skin shadow; the brass's shade
    "k": 0x904824,  # skin line; leather; the brass's dark; firelit wood
    "r": 0xD86C6C,  # the ruddy nose and cheeks; the coat's lit folds
    "i": 0x6C90B4,  # iris, a cold grey-blue
    "R": 0xB44824,  # the old general's coat, faded red
    "q": 0x6C2424,  # coat shadow; the backdrop low
    "Y": 0xFCB448,  # brass: the rings, the buckle
}
# hand-placed 50% checkers between two tones
DITHER = {"w": ("W", "S"), "x": ("S", "s"), "z": ("s", "e"), "m": ("r", "s"), "c": ("R", "q")}
BACKDROP = P.backdrop([(0, "k"), (24, "q")])

BASE = P.grid("""
 0 .....#SS SSSSSSSS SSSSSxxs ssssssss szzeek#. ........
 1 ....#SSS SSSSSSSw WWWwSxxs ssssssss sszzeek# ........
 2 ...#SSSS SSSSWWWW WwSSSxws ssssssss sszzeeek #.......
 3 ..#SSSSS SSWWWwSS SSSSSwxs ssssssss sszzeeek k#......
 4 .#SSSSSS SWWwSSSS SSSSSxxs ssssssss sszzeeee k#......
 5 #SSSSSSS wWwSSSSS SSSSSxxs ssssssss sszzeeee k#......
 6 #SSSSSSS wwSSSSSS SSSSSxxs ssseesss sszzeeee ek#.....
 7 sSSSSSSw SSSSSSSS SSSSSxxs ssssesss ssszzeee ek#.....
 8 sSSSSSSS SSSSSSSS SSSSxxss ssssssss ssszzeee ekk#..Bg
 9 esSSSSSS SSSSSSSS SSSSxxss ssssssse ssszzeee eeBBBgg.
10 esSSSSSS SSSSxSSS SSSxxsss ssssssss ssszzeee eBbbbg..
11 esSSSSSS SSSSSSSS SSxeeeee eeeessss zzeeekBg ggggg...
12 esSSSSSS SSSSSSSS zezsSSSS SSSseees zzeeekbb gggd#...
13 dWBBeSSS SSSSSSSS Sxeeeeee eeeeesss szzeekBb gBbBBBBB
14 dWBBbeSS SSSSSSSz ezxSSSSS SSSSseez szzeekBb gbgbbgg.
15 WBBggBeS SSSSSSSS xxssseee eeeessss zzeekdBb bgbgg##.
16 WggWBBBe SSSSSSSS xxzzssSS SSSszezs zzeekBBb bbggB#s#
17 ddWBBBWB eSSSSSSS xxssssss sssssssz zeeekBbB bbbggsSs
18 ddWBBWBB BeSSSSSS xxssssss sssssssz zeeekdBb BBbbgeSs
19 ddWBgWBB beSSSSSx xsssssss sssssssz zeeekdBb bdBbgkks
20 dWBgWBBB beSSSSSx xsssssss sssssssz zeeekdBb bbgBgkes
21 dggdWBBb geSSSSSx xsssssss sssssssz zeeekddB bbdgk#es
22 sSse#Bbg deSSSSSx xsssssss sssssssz zeeekddd Bbbgkkes
23 Sske#Bgd deSSSSSx xsssssss sssssssz zeeekddd dBbgkkee
24 skes#gWd deSSSSSx xsssssss sssssssz zeeekddd dBbkeeke
25 skeskBBg deSSSSSx xsssssss sssssssz zeeekddd ddBBdeke
26 ekeskBBg deSSSSSx xsssssss sssssssz zeeekddd dddBgkee
27 eske#BBg deSSSSSx xsssssss sssssssz zeeekddd ddddBkek
28 eesk#Bbg deSSSSSS SSSSSSxx sssssssz zeeekddd dddBb##k
29 kee#BBbg deSSmmmm SSSSSSxx sssssssz zeeekddd dddBbdg#
30 #k#BBBbg deSmmmmm mSSSSSxx sssssssz zeeekddd ddBbbdgd
31 ##WBBBbg deSmmmmm mSSSSSxx zssssssz zeeekddd ddBbbbdg
32 #dWBBBbg deSSmmmm SSSSSSxz essssssz zeeekddd ddBbbbdg
33 ddWBBbbg desxSSSS SSSSxzee sssssssz zeeekddd Bggbbbdg
34 ddWBBbbg WeSSSSSS SSssskWW WWssssss skWWWWWB bdgbbbdg
35 ddWBBbgd WBeSSSss sskBBBBB BWWkkkdd WWBBBBBW Wdgbbbdg
36 ddWBBbgW BBesek#d WBBBBWWW WBWWdddg BBWWWBBB BWdgbbdg
37 ddWBBbgW BBb#gdWW BBBWWBBB WWWddddg BBBBBWWB BBWgbbdg
38 ddWBBgWB BB#bWWBB WWWWBBWW W#d#dddg gbBBBBBW BBBWbbdg
39 ddWBbgWB BBbWWWWW bWBBWWb# bd#ddddd WgbbBBBB WBBBWbbg
40 ddWBgdWB BBWWdddd WBWWbbbd dddWddWW WbgbbbBB BWgggWWg
41 ddWBgdWB WdddBWWW WWbddddW dWWWbdWB Wbdggggb BBWdgggg
42 ddWBgdWB BbWBBWWd dddbbWBW ddBWbdWB Wbbdbbdg gggWgbbg
43 ddWgddWB BbWBWdbW BBWbWBBW bdBWbbdB Wbbdbbdd gbdggBbg
44 #dWgddWB BbWBBWWB BBWbWBBW bdBWbbdB Wbbdbbdd gbbdgBb#
45 r#WgddWB BbWBBWWB BBWbWBWW bdBWbbdB Wbbbdbdd gbbdgB#R
46 rR#dddWB bgWBBWWB BWWWBBWb bdBWbbbd Wbbdbbdg Bbbdg#qR
47 rrR#ddWB gdWBWbWB BWbWBBWb bdBWbbdB Wbbdbbdg Bbbg#cRR
48 RrrR#dWB gdWBWbWB BWbbWBWb bdBWWbdB WWbdbbdg dBb#qRcR
49 RRrr#dWg ddWBWbdW BWbdWBWb dWBWWbdB BWbdBbdg dB#RqRRc
50 RRRrq#Wg ddWBWbdW WWbdWBWb ddWBWbdW BWddBbdg d#RcRqRR
51 cRRRq#Wd dddWWddW WbddWBWd ddWBWddW BWddBbbg #cRRqRcR
52 RqRRq#dd dddWdddW WbddWWWd ddWBWddW BWdddBg# qRRcRqRR
53 RqcRq#dd dddWdddW WddddW#k k#dWWddd WWdddB#q RcRRqRcR
54 cRqcRq#d dddWdddW Wdddd#kY k#dWWddd Wdddd#Rq RRcRqRRc
55 RcRRcq#d dddWdddW ddddd#qk kq#Wdddd dddd#qRR cRqRRcRq
56 RRcRRcq# dddddddW dddd#Rqk kqR#dddd dddd#RqR RcRqRcRq
57 cRRcRRq# #WYYYYYY YYYe#Rqk kqR#WYYY YYYYYYe# RcRqRcRq
58 RcRRcRq# #keeeeee eeek#qRk kRq#keee eeeeeek# RqRcRRcR
59 RRcRRcRq R#BWBbgB bdd#RqRk kRqR#bBW bgbBdd#R cRqRRcRq
60 cRRcRRcR q#bBWgBb d#qRRqkk kkqRR#BW bgBbd#Rq RcRRqRcR
61 RcRRcRRc Rq#gBWbd #RqRRqkY kqRRqR#g BWbdd#qR cRqRRcRq
62 RRcRRcRR cRq#BbgW #qRRRqkk kqRRRqR# BWbg#RqR RcRqRcRq
63 cRRcRRcR RcRq#Wbd #RqRRqkk kqRRqRRq #Wbd#qRR cRqRRcRq
""")

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# brows: bushy and white, the inner ends pulled low over the eyes (gruff); lit on top, their undersides in shadow
BROW_N = P.stamp("""
..WWBb..........
.WBWWBBbb.......
bBWBbWWBBbb.....
.dbBbBWWBBbbd...
..dgdbbBBWBbbd..
.......ddbbBbdg.
""")
BROW_F = P.stamp("""
........bBb.
.....bBBWBbd
..bbBWBBbbd.
dbBWBbbdd...
gdbbdd......
.gd.........
""")
# the near eye, small under the brow: a heavy lash, the white shaded at the outer corner, the grey-blue iris turned
# toward the text box, dark in its upper half round the pupil, the catchlight on its upper side, lit below; the lower
# lid and the bag under it
EYE_N = P.stamp("""
.eeeeeee.
#########
#bWi##iW#
#bWiWiiW.
.#bWiiiW.
..#kkkk#.
...eeee..
""")
# the far eye, foreshortened by the turn and tucked under the far brow
EYE_F = P.stamp("""
.eeee.
######
#Wi#i#
#WiWi#
.#iii#
..kkk.
""")
# eyes closed: the lid in skin with a sheen dab, the lash a line curving down in the middle
EYE_N_CLOSED = P.stamp("""
.eeeeeee.
.esSSSse.
.sSSWSSs.
#sSSSSSs#
.##sSs##.
...###...
...eeee..
""")
EYE_F_CLOSED = P.stamp("""
.eeee.
.sSSs.
#sSWs#
.#sS#.
..##..
..ee..
""")
# the big nose: the bridge lit on its near side down from the brows, the far side's shadow and line, a ruddy bulb with
# its sheen on the upper left, the wing and nostrils, the shadow under it on the moustache's root
NOSE = P.stamp("""
....Ss......
....SSe.....
....SSe.....
....SSse....
....SSSe....
...sSSSse...
...sSSSsek..
..ssSWSSsek.
.smSWWSrsek.
.smSSSrrrsk.
smrrrrrrrrek
.ek#eeeek#k.
..kkeeeekk..
""")
# the mouth shows only under the moustache: a dark line and the lower lip
MOUTH = P.stamp("""
d######d
.gesseg.
""")
# talking: the teeth under the moustache, the dark inside, the lower lip lit
MOUTH_TALK = P.stamp("""
gWWBWWWg
#kk##kk#
.#esse#.
..dggd..
""")
POS = {"brow_n": (9, 18), "brow_f": (31, 16), "eye_n": (14, 23), "eye_f": (32, 21), "nose": (25, 21),
       "mouth": (23, 39)}


def compose(expr="neutral"):
    g = list(BASE)
    if expr == "closed":
        g = P.paste(g, EYE_N_CLOSED, *POS["eye_n"])
        g = P.paste(g, EYE_F_CLOSED, *POS["eye_f"])
    else:
        g = P.paste(g, EYE_N, *POS["eye_n"])
        g = P.paste(g, EYE_F, *POS["eye_f"])
    g = P.paste(g, BROW_N, *POS["brow_n"])
    g = P.paste(g, BROW_F, *POS["brow_f"])
    g = P.paste(g, NOSE, *POS["nose"])
    g = P.paste(g, MOUTH_TALK if expr == "talking" else MOUTH, *POS["mouth"])
    return g


EXPRS = R.EXPRS
frames, images, main = R.bind(globals())

if __name__ == "__main__":
    R.cli(globals())
