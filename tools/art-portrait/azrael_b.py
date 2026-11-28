"""Azrael's 48x64 dialogue portrait, version B: drawn from the player's portrait, under SF2's craft rules.

    python3 -I azrael_b.py               # writes out/azrael-b-portrait.png (neutral, talking, eyes closed)
    python3 -I azrael_b.py neutral       # ruled ASCII of one expression

Version A (azrael.py) is a reskin on SF2's Bowie. B tests the other strategy: SF2 for the size and the craft,
the player's portrait for the likeness. The player's portrait was scaled to this crop as an underlay (guide.py,
never shipped or pasted) for the face's width, the square jaw, the age, the turn and the light; the hair and
eye colours are the approved map sprite's.

Pose and light are the portrait's: the head turned a quarter toward the viewer's left, a key light from the
upper left, so the near cheek, the ear and the jaw's underside are the shadow side (short lighting), and the
wings' cyan glow rims the hair and armour from behind. BASE was laid out in a scratch draft (the face and
armour keyed as runs by hand, the hair as 21 spikes placed by hand with pgrid.leaf, back to front), pasted
here and finished by hand; the features are stamps.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as R  # noqa: E402
import pgrid as P  # noqa: E402

OUT = R.OUT
NAME = "Azrael"
KEY = "azrael-b"
BASE_SHEET, BASE_MIRROR = None, False
GUIDE = ("azrael", 420, 214, 72)  # guide.py: the player's portrait, crop x, y, width (source px)
REFS = [
    ("player's portrait (read-only)", os.path.join(R.ARCHIVE, "Character Portraits", "Azrael Portrait.png"), ("h", 256)),
    ("map sprite at 4x (approved)", os.path.join(R.MAP_OUT, "azrael-map.png"), ("k", 4)),
]
A_NOTE = "reskin on SF2's Bowie, mirrored"
B_NOTE = "from the player's portrait, turned and lit as in it"
HEAD_CROP = (396, 176, 516, 326)  # ab.py: the head in detail, source px
LINES = ["Stay behind me. Whatever", "is down there already knows", "we're coming."]

# 15 colours on the Genesis grid. Shared tones: the hair's pale sheen is the eye white, the catchlight and the
# wings' cyan rim on the armour; the armour's darkest is the cowl.
PAL = {
    "#": 0x000024,  # ink: outlines, lashes, pupils
    "h": 0x0024B4,  # hair dark, brows
    "H": 0x246CFC,  # hair, bright blue
    "G": 0x48B4FC,  # hair light, the wings' glow on the armour
    "j": 0xD8FCFC,  # hair sheen, eye whites, catchlights, the rim's hottest
    "S": 0xFCD8B4,  # skin light
    "s": 0xD8B490,  # skin mid
    "t": 0xB4906C,  # skin shadow
    "u": 0x906C48,  # skin deep shadow
    "k": 0x482424,  # skin line: contour, lids, mouth, nostrils
    "e": 0xD82424,  # red iris
    "A": 0x242448,  # cowl, armour shadow
    "b": 0x48486C,  # armour
    "B": 0x9090B4,  # armour light
    "c": 0x24486C,  # backdrop, a night blue
}
BACKDROP = P.backdrop([(0, "c"), (44, "A")])
DITHER = {"1": ("t", "s"), "2": ("s", "S"), "3": ("t", "u")}  # hand-placed 50% checkers at the tone edges

BASE = P.grid("""
 0 hGGGhhhh hhhhhhhh GGGGhhhj jjjjjjjG GGhhhhGG GG###hhh
 1 hhGHHhHH HHjjjjhG HHHHhHHj GGGGGGGj jhHHHhHh hhhh#hhh
 2 hhGHHhHj jjGGGGjG HHHhhHhH GGGGGGGG GjHHHhhh hhh#hhhh
 3 hhGHHHhj GGGGGHHh HHHhHHhh HHHGGGGG GGjHHhhh hh#hhhhh
 4 hhGHHHHj GGGGHHHh HHHhjhHH hHHHHHGG GGGjhhhh h#hhhhhh
 5 hhGHHHjG GGGHjHHh HHHjGHHH HhhHHHHH HGGGjhGG GGGGGGGG
 6 GGGGGGjG GGHjGjjh GHhjGHHH HHHhHHHH HHHHGjjH HHHHHHHG
 7 GHHHHHjG GHjGGHHh GGhjGGHH HHHhHHHH HHHHHHHj HHHHHHh#
 8 hhhHHjGG HjGGGHHh jhhjhGjh hHHhhhhh hhhhhhhh jHHhhhh#
 9 hHHhhjGH jGGGHHHh HhjHHhHH HhHHhhhh hGHHHHHH Hhhhhhh#
10 hHHHHjHH jGGGHHHh HhGHHhGH HHhhHhhh GHHHHHhh hhhhhhh#
11 hhHHHjhh jGGHHHHh HhGHHhGH HHHhHHh# GHHHhhhh hhhhh##h
12 hhhHjHHH jGHHHHHh HhGHHHhG HHHhHHHh Ghhhhhhh GGhh#hhh
13 hhhhhHHj GGHHHHhH HhGHHHhG HHHhHHHH hhhhhhGG HHGGGGhh
14 hhhhhGGj GHHHHhHH HhGHHHhG HHHhHHHH HhhGGGHH HHHHHHGG
15 hhhhGHHj GHHHhGHH HhGHHHhG GHHhGHHH HhGHHHHH HHHHHHHG
16 hhGGHHHj HHHhGGHH HhGHHHhj GHHhGGHH HHhHHHHh hhhhhhh#
17 hGHHHHHj HhhjGHHH hSjGHhSS jGHhGGHH HHhhhhhh hhhhhhh#
18 GHHHhhhj hhHjGHHH hSjGHhSS jGHhGGGH HHh#hhhh hhhhhh##
19 GhhhhHjh HHHjGHHh SSjGHhSS SjGHhGGG HHh##GGG GGGG##hh
20 hHHHHHHG GGHjGHhS SSSjHhSS SSjHhjGG HHHhkGHH HHHHGhhh
21 hhhhhGGH HHGjHHhS SSSjhSSS SSSjh1jG GHHh#hhH HHHHHGhh
22 hhhGGHHH HhhjHhSS SSSShSSS SSS2j1tj GGHh#hhh hhHHHHGG
23 hhhGHHHh hHHjHhSS SSSShSSS SSS2s1tt jjHHhhhG ###hhhHG
24 hhhGHHhh HHhjhSSS SSSSjSSS SS2s1ttt ttjHh#GH hhh##hh#
25 hhGHHhhG GGhjSSSS SSSSSSSS SS2s1ttt tttjhukG Hhhh####
26 hhGHhhGH hhhhSSSS SSSSSSSS SS2s1ttt ttttjukG Hhhhh#hh
27 hGHhhGHH hHhSSSSS SSSSSSSS SS2s1ttt tttttkkk HHhhh#hh
28 hGhhHGHH hHhsssss ssttSSSS Su2s1uuu uuttuuts khHhhGh#
29 GhhhGHHh HHhSSSSS SsttSSSS SS2s1ttt ttttuutt skHhhGHh
30 Ghh.GHHh HhSSSSSS SSttSSSS SS2s1ttt ttttuuut tskhhGHj
31 ....GHhH HhSSSSSS SSSttSSS SS2s1ttt ttttuuku tskhGHhG
32 ....GHhH hSSSSSSS SSSttSSS SS2s1ttt ttttuuku ttkhGHG.
33 ....GhHh SSSSSSSS SsstttSS SS2s1ttt ttttuuku utkhHHj.
34 ....GhHh sSSSSSSS SSStttSS SS2s1ttt tt3uuukt utkhHhGG
35 ....GHhk s2SSSSSS SSSttttS SS2s1ttt t3uututk utkHhHj.
36 ....hh.k sSSSSSS2 SSSttttS SS2s1ttt 3uuututk ttkhHhG.
37 ...Gh..k s2S2SSSS S2SttttS S2s1tttt 3uutuutt utkHhGj.
38 ...G...k sSSS2SSS s2SttttS S2s1ttt3 uuuututt tkhHhGG.
39 .......k s2SSSSS2 s2SttttS 2s1tttt3 uuuututt khHhHj..
40 .......k sS2SSSSs ssSttttt 2s1ttttt 3uuututk hhHhG..G
41 .......k s2S2SSSs ssSttttt 2s1ttttt 3uuutkkh HhHhj...
42 .......k sSSS2SS2 ss2Stttt s1tttttt 3uuutkhh HhG.....
43 .......k s2SSS2SS ssSSttt2 s1tttttt 3uuutkhH hj.....G
44 ........ ksSSSSSS S2SSSt2s 1ttttttt 3uuutkhh jhhh#hhh
45 ........ ks2SSSSS SSSSSS2s 1ttttttt 3uuutkhj hhh#A#hh
46 ........ .ksSSSSS SSSSSS2s 1ttttttt 3uuuk... ..#AA#G.
47 ........ .ks2SSSS SSSSS2s1 ttttttt3 uuuku... ###bA#..
48 ........ ..ksSSSS SSSSS2s1 tttttt3t uuuku..# AAAbAA#G
49 ........ ..ks2SSS SSSS2s1t ttttt3tu uukuu.#A AAbAAA#.
50 ......## ...ksSSS SSSS2s1t tttt3ttu ukuuu#AA AAbAAA#.
51 .....#AA #..k2SSS SSS2s1tt ttt3ttuu kuuu#AAA AbAAAAA#
52 ...b#AAA A#..k2SS SSS2s1tt tt3ttuuk uuu#AAAb bAAAAAA#
53 ...##AAb AA#..ks2 SSS2s1tt t3ttuuku uu#AAAAb #AAAAAA#
54 ..#AAAbA AAA#.skk kkkkkkkk kkkkkuuu ##AAAAbA AAAAAA#j
55 .#AAAbAA AAAA##ss tttttttt tttttt## AAAAbbAA AAA#jGGG
56 #BBAbA#A AbAAAA## tttttttt tttt##AA AAAbAA#A A#jGbbbb
57 bBBBb#AA AAbAAAAA ######## ##AAAAAb AbAAAAAA #bGbbbbb
58 BbbBbb#A AAA#AbAA AAAAAAAA AAAAAAAA #AAAAAA# jGbbbbbb
59 BBbbbbb# AAAAAAbA AbAAAAAA AAAAAbbA AAAAAA#j Gbbbbbbb
60 bBbbbbbb #AAAAAAA bAAAAAAA AAAA#bAA AAAbA#jG bbbbbbbb
61 Bbbbbbbb b#AAbAAA AAAAbBBb AAAAAAAA AAAA#Gbb bbbbbbbb
62 bbbbbbbb bb#AA#AA AAAbBjBB bAAAAAAA AbA#Gbbb bbbbbbbb
63 bbbbbbbb bb#AAAAA AAbBBBBB BbAjAAAA AAA#Gbbb bbbbbbbb
""")

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# brows: heavy, low and angled down to the nose (his scowl), the outer ends lifting
BROW_L = P.stamp("""
hhh......
#hhhhh...
..##hhhh#
""")
BROW_R = P.stamp("""
......hhh
...hhhhh#
#hhhh##..
""")
# eyes: a heavy two-row lash, the red irises turned the way he faces, the catchlight upper left (the key
# light's side), a thin lower lid in the skin line
EYE_L = P.stamp("""
.#######
########
#je##jj.
.eee#jk.
..kkkk..
""")
EYE_R = P.stamp("""
#######..
#########
.je##jjj#
.eee#jjk.
..kkkkk..
""")
EYE_L_CLOSED = P.stamp("""
.ssssss.
sSSSSSs.
#sSSSs#.
.##ss##.
...##...
""")
EYE_R_CLOSED = P.stamp("""
.tttttt..
tsssssst.
#tssstt##
.##ttt##.
...###...
""")
# nose: the tip pointing the way he faces, lit on its upper left, the wing and the shadow under it
NOSE = P.stamp("""
..SSt.
.SSStt
sSSstt
kssku.
.tttu.
""")
MOUTH = P.stamp("""
.sssssstt.
kkkkkkkkkk
.SSSSsstt.
..sssttt..
""")
MOUTH_TALK = P.stamp("""
.sssssstt.
kkkkkkkkkk
k#jjjjjj#k
.k######k.
..kssstk..
...tttt...
""")
POS = {"brow_l": (9, 26), "brow_r": (24, 26), "eye_l": (9, 29), "eye_r": (24, 29), "nose": (13, 38),
       "mouth": (13, 45)}


def compose(expr="neutral"):
    g = P.paste(BASE, BROW_L, *POS["brow_l"])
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


EXPRS = R.EXPRS
frames, images, main = R.bind(globals())

if __name__ == "__main__":
    R.cli(globals())
