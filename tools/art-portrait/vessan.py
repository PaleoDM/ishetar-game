"""Vessan's 48x64 dialogue portrait, drawn by hand on SF2's Kazin (portrait-grammar.md section 10).

    python3 -I vessan.py                 # writes out/vessan-portrait.png (neutral, talking, eyes closed)
    python3 -I vessan.py neutral         # ruled ASCII of one expression
    python3 -I vessan.py sheet           # the review sheet: .snaps/art/portrait/vessan-portrait-hand.png

A reskin (D-103) on the construction of Shining Force II's Kazin, not mirrored: a frontal head, long and narrow,
the hair parted in the middle and falling straight down both sides to the frame's foot, a lock crossing the
forehead from the part, the far eye a row above the near one, a long nose drawn from between the eyes to a tip at
row 42, a wide mouth low in the face and a jaw of two diagonals meeting in a narrow chin at row 60, a collar
under it.

Repainted into Vessan from the user's art of him (Archive/.../Monster Portraits/Vessan Portrait.png): dead blue
skin, a gaunt face with deep-set sockets and hollow cheeks, eyes of white light with no iris or pupil, long
pointed ears out through the hair, a stern, sorrowful mouth, the deep cowl of a ragged charcoal robe, and the dim
gold glow of a halo against dark stone behind him. Kept from his approved map sprite, as the brief has him: the
silver hair (the art's is dark) and the ring of icy thorns, here seen at both top corners behind the crown.
Everything that made Kazin (the blond hair, the green eyes, the warm skin, the black collar, the green backdrop)
is gone. Lit from the top-left, the game's rule, so the far side of the face, the far ear and the far curtain
of hair are in shade.

BASE was laid out in a scratch draft, by hand: the halo's ring and thorns as hand-placed lines and points, the
hair, face, ears and cowl as spans per row following Kazin's head, the strand lines as hand-placed lines, the
silver's light, the face's form shading and the cowl's folds as hand-placed runs. It was pasted here and is
edited by hand. The features are stamps; the expressions differ only in the eyes and the mouth.
His humanoid form; the elk of his second phase is not drawn.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as R  # noqa: E402
import pgrid as P  # noqa: E402

OUT = R.OUT
NAME = "Vessan"
KEY = "vessan"
BASE_SHEET, BASE_MIRROR = "kazin", False
ART = os.path.join(R.ARCHIVE, "Monster Portraits", "Vessan Portrait.png")
REFS = [("the user's art of him (read-only)", ART, ("h", 256))]
LINES = ["You walk where I once kept", "watch. The light that sent", "me here has long gone out."]
TITLE = "Vessan: drawn by hand on SF2's Kazin (portrait-grammar section 10)"
SUBTITLE = ("Kazin's frontal long face, centre part and straight curtains of hair, long nose and narrow chin; "
            "repainted: blue skin, white-light eyes, long ears, silver hair, thorn halo, cowl.")

# 14 colours on the Genesis grid. Shared tones: the hair's dark is the cowl's lit folds and the halo's shade; the
# hair's light is the eyes' glow and the thorns; white is the eyes' light, the silver's sheen and the thorns'
# glints; the skin's deep shadow is its line (lids, nostrils, mouth).
PAL = {
    "#": 0x000024,  # ink, a blue black: the contour, the lashes, the cowl's deepest folds
    "u": 0x242448,  # skin deep shadow and line
    "e": 0x24486C,  # skin shadow
    "s": 0x486C90,  # skin, dead blue
    "S": 0x6C90B4,  # skin lit
    "K": 0x90B4D8,  # skin, the brightest lights
    "W": 0xFCFCFC,  # the eyes' light, the silver's sheen, the thorns' glints
    "G": 0xB4D8FC,  # the eyes' glow, the silver lit, the thorns
    "i": 0x9090B4,  # the silver
    "j": 0x48486C,  # the silver's strand lines; the cowl's lit folds; the halo's shade
    "r": 0x242424,  # the robe, charcoal
    "b": 0x242400,  # backdrop: dark stone
    "B": 0x484824,  # backdrop: the halo's dim glow on the stone
    "Y": 0xB4B46C,  # the halo's glow, a spark
}
BACKDROP = P.backdrop([(0, "B"), (26, "b")])
DITHER = {}

BASE = P.grid("""
 0 .Y..Y... j.jGiiii ijiiiiij iiiiijii iiiiGj.j ...Y..Y.
 1 .....W.. .jGiiiiG GiiGWGij iGiiiiji iiiiiGj. ..W.....
 2 ..Y.b.j. jGiiiGWG jiGWWiij iiGjiiGi iiiiiiGj .j.b.Y..
 3 Y......j GiiiGWij WGGjGWij iGGijiij iiiiiiiG j......Y
 4 ...W..jG iiGWGijG WGjiGiij iiiGjiii Giiiiiii Gj..W...
 5 .b..j.jG iGGiiGWW GijGGiij iiGiijii ijiiiiii Gj.j..b.
 6 Y....jGi iWGjjGWG ijGWiiij iiiiGiji iijijiii iGj....Y
 7 .W..jGii GWjiGWGi jGiiiiij iiiiiiiG iijiijii iiGj..W.
 8 ..j.jGiG GjiWGiiG Giiiiiij iiiiiiii jiijiiji iiGj.j..
 9 b..jGiiG jGWGiiGj iiiiiiii jiiiiiii jGiijiij iiiGj..b
10 W..jGiGG iiGiiiji iiiiiiii jiiiiiii ijiijiii jiiGj..W
11 .jjGiiGi GWjiijii iiiiiiii jiiiiiii iijiGiii ijiiGjj.
12 ..jGiGGi iWiiijii iiiiiiii jiiiiiii iijiijii iijiGj..
13 .jGiGWGi jiiijiii iiiiiiiG jiiiiiii iiijiiGi iijiiGj.
14 WjGiGGii jiiiGGWG GGGiiiji GjiiGGii ijiiiiji iiijiGjW
15 .jGGjiii jiiiGGGW GGiiijij iijiiGii ijiiiiiG iiijiGj.
16 jGiWjiij iiiiGGGG WGieeeee eeeeeiGi ijiiiiii jiiijiGj
17 jGijiiij iiiGGGWG GeSSSSSS ssssseGi ijiiiiii jiiijiGj
18 jGijiiWj iiiGGGGe KKKSSSSS ssssssei Gijiiiii jiiijiGj
19 WGiWiiji iiiGGWeK KKKSSSSS ssssssei Giijiiii jiiijii.
20 WujiWiji iiiGGeKK KKSSSSSS ssssssee iijiiiii iGiiji#.
21 .uSiiijW iiiGSKKK SSSSSSSs ssssssee jiijiiii ijiiis#.
22 .ueKGGjW jjiGSSSS SSSSSSss ssssssee ejiijiji ijjisu#.
23 GiueKGGi jjiiSSSS SSSSSsss ssssssee ssejiiji iijsu#Wj
24 GGuWsKGi jjiisSSS SSSSssss sssuusee sssejijj iiseu#Gi
25 GGiuisSi jjuueees ssssssss ssssssse eessss#j iseu#iGi
26 GGiuseiS jjueeeee esssssss ssseeeee eessss#j seie#iGi
27 iGGiuess Sjuessss ssssssss ssssssss ssssue#s eeu#iiGj
28 iGGiuses ss#sssss ssssssss ssssssss ssssueee eue#iiGi
29 iGGijuse ss#sssss ssssssss ssssssss ssssueee ue#jGiGi
30 iGGijusi ssssssss ssssssss ssssssss sseeeeee ue#iiiGi
31 WGGijGus esusssss ssssssss ssuussss sseeeueu e#jiiiii
32 iGGijGus essuuuss ssuussss sssessss sseeeueu e#jiiiGi
33 iWGGijGu sssSKKKS SSSSSsss ssssssss sseeeuee #iWiiiGi
34 iGGjijGu sssSKKSS SSSSSsss ssssssss sseeuuee #ijiiiWi
35 iGGGWjGG ussSSSSS SSSSSsss ssssssss sseeuue# iiiijiiG
36 iGGGijGG ussSSSSS SSSSSsss ssssssss sseeuue# iWiijiiG
37 iGGGWjGG iGijssSS SSSSSsss ssssssss sseejiii iiiijiiG
38 GGijGGGG iGijsess SSSSSsss ssssssss sseejiii iiWijiiG
39 GGiiGGGG iGijsees SSSSSsss ssssssss sseejiii iiiijiiW
40 WGijGGGi iGijeeee SSSSSsss ssssssss sseujiii iiiijiiG
41 WGiWWGGG iGijeeee uSSSSsss ssssssss sseujiii iijiiGii
42 GGijGGGW ijGijeee uSSSSsss ssssssss ssejiiii iijiiGii
43 GGijGiGG ijGijeeu eSSSssss ssssssss ssejiiii iijiiGii
44 WGGijGGG ijGijeeu eSSssSss ssssssss ssejiiii iijGiGii
45 iGGijGGG ijGijeee eSssssss ssssssss ssejiiii iijiiGii
46 iGGijGGG ij#Gijee ssesssss ssssssss ssjiii#j iiijiiGi
47 iGGijGGW ijiGijee ssssSsss ssssssss sejiiijj GiijiiGi
48 iiGijGGG iji#Gije ssssssss ssssssss sjiii#jj iiiWiiGi
49 GGGiWGGi ijiiGije ssssssss ssssssss ejiiiijj iiijiiGi
50 GGGijGGW ijii#Gij sessssss ssssssss jiii#ijj iiijiiGj
51 GGGWjGGi ijiiiGij sssSssss ssssssse jiiiiijj iiijiiGi
52 GGGijGGi ijiii#ij ssssssss ssssssse uji#iiji iiijiiWi
53 iGGijGGG ijiiiiij ssssKSss ssssssee ujiiiiji iiWjiiGi
54 iGGiiGGG ijiiii## sssSKKss sssssseu s##iiiji iiijiiGi
55 jjjijGGG ijiiiii# sssSSSss ssssseeu s#iiiiji iiijrjjr
56 rjjjrrGG ijiiiii# #sssSSss ssssseus ##iiiiji iirrrjjr
57 jrrjjjrr riiiiiii ##ssssss sssseus# #iiiiiir rrrjrjjr
58 rjrrrjjj rjrrriii i##seeee eseeus## iiiirrrj r#rrrjjr
59 rrjrrrr# jjrrrjrr ii##seee eeeus##i irrr#rrr rrrrrjrr
60 #rjjrjrr rjjjrrrr r#jjuuuu uuuuujj# rrr#rrjr rjrrjrrr
61 r#rrjrjr rrr#jjrr r#rjjuuu uuujj#rr rr#rrjrr rrjrjrrr
62 rr#rrjrj rrrjrjjj r#rrjjjj #jjrrrjr rrjrr#rr rrrr#rrr
63 rrrjrrjr rrrrrr#j jr#rrrjj #jjjrrr# rrrrrrr# jrrrrjrr
""")

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# brows: silver, thin, drawn up at the inner ends (sorrow), the far one a row higher with the eyes
BROW_N = P.stamp("""
.....GGi
..GGGi..
iGi.....
""")
BROW_F = P.stamp("""
iGG.....
..iGGG..
.....iGi
""")
# eyes of white light: the lid's line above, no iris or pupil, the glow at the corners and on the lower lid, and
# its light cast on the socket round them
EYE_N = P.stamp("""
....GGGG....
..########..
.K#GWWWWG#K.
.KWWWWWWWWK.
..KGWWWWGK..
...KGGGGK...
....uuuu....
""")
EYE_F = EYE_N
# eyes closed: the lid in skin, the lash a line curving down in the middle; the light is shut in
EYE_N_CLOSED = P.stamp("""
....eeee....
..ssssssss..
.#esssssse#.
..##ssss##..
....####....
...eeeeee...
....eeee....
""")
EYE_F_CLOSED = EYE_N_CLOSED
# the long nose: lit down its near side, shaded on the far side, the tip's sheen, the nostrils
NOSE = P.stamp("""
..Se...
..Se...
..Se...
..Sse..
..Sse..
..Sse..
..Sse..
..SSe..
..SSe..
.sSSee.
.sSSSe.
sSSWSee
euSSeue
..eee..
""")
# the mouth: thin and stern, both corners turned down
MOUTH = P.stamp("""
.uuuu##uuuu.
u..........u
....eeee....
""")
# talking opens it on the teeth
MOUTH_TALK = P.stamp("""
.uuuuuuuuuu.
u#WWWWWWWW#u
.u########u.
..ussssssu..
...eeeeee...
""")
POS = {"brow_n": (11, 22), "brow_f": (29, 21), "eye_n": (9, 26), "eye_f": (27, 25), "nose": (20, 30),
       "mouth": (17, 48)}


def compose(expr="neutral"):
    g = list(BASE)
    g = P.paste(g, BROW_N, *POS["brow_n"])
    g = P.paste(g, BROW_F, *POS["brow_f"])
    if expr == "closed":
        g = P.paste(g, EYE_N_CLOSED, *POS["eye_n"])
        g = P.paste(g, EYE_F_CLOSED, *POS["eye_f"])
    else:
        g = P.paste(g, EYE_N, *POS["eye_n"])
        g = P.paste(g, EYE_F, *POS["eye_f"])
    g = P.paste(g, NOSE, *POS["nose"])
    g = P.paste(g, MOUTH_TALK if expr == "talking" else MOUTH, *POS["mouth"])
    return g


EXPRS = R.EXPRS
frames, images, main = R.bind(globals())

if __name__ == "__main__":
    if sys.argv[1:] == ["sheet"]:
        import handsheet
        handsheet.sheet(sys.modules[__name__])
    else:
        R.cli(globals())
