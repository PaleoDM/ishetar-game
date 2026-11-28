"""Lyra's 48x64 dialogue portrait, version B: drawn from the player's portrait, under SF2's craft rules.

    python3 -I lyra_b.py                 # writes out/lyra-b-portrait.png (neutral, talking, eyes closed)
    python3 -I lyra_b.py neutral         # ruled ASCII of one expression

Version A (lyra.py) is a reskin on SF2's Sarah. B tests the other strategy: SF2 for the size and the craft,
the player's portrait for the likeness. The player's portrait was downscaled to this crop as an underlay
(guide.py, never shipped or pasted) for the face's width, the jaw, the age, the turn and the light; every
pixel here is keyed by hand. She keeps her approved jaw-length copper bob, not the portrait's long hair.

The light is the portrait's: a soft key from the upper right, the side she turns to, so the near cheek, the
ear and the near hair are the shadow side and the nose throws its shadow onto the near cheek.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as R  # noqa: E402
import pgrid as P  # noqa: E402

OUT = R.OUT
NAME = "Lyra"
KEY = "lyra-b"
BASE_SHEET, BASE_MIRROR = None, False
GUIDE = ("lyra", 296, 62, 320)  # guide.py: the player's portrait, crop x, y, width (source px)
REFS = [
    ("player's portrait (read-only)", os.path.join(R.ARCHIVE, "Character Portraits", "Lyra Portrait.png"), ("h", 256)),
    ("map sprite A at 4x (approved)", os.path.join(R.MAP_OUT, "lyra-map.png"), ("k", 4)),
]
A_NOTE = "reskin on SF2's Sarah, mirrored"
B_NOTE = "from the player's portrait, lit from her right"
LINES = ["Hold still. The Dawnfather's", "light will close that cut,", "and then you owe me tea."]

# 15 colours on the Genesis grid. Shared tones: 'h' is the copper's dark and the skin's line tone; 'I' is
# the copper's light, the skin's deep shadow and the lips; 's' is the skin's mid and the copper's sheen;
# the greens are the greenhouse behind her, her irises and the gambeson collar.
PAL = {
    "#": 0x240000,  # ink: outline, lashes, pupils (a dark maroon)
    "h": 0x6C2400,  # copper dark, skin line
    "H": 0xB44824,  # copper
    "I": 0xD86C48,  # copper light, skin deep shadow, lips
    "e": 0xD8906C,  # skin shadow, freckles
    "s": 0xFCB490,  # skin mid, copper sheen
    "S": 0xFCD8B4,  # skin light
    "W": 0xFCFCFC,  # white: catchlights, eye whites, the brightest skin highlight
    "Y": 0xFCD86C,  # gold light
    "z": 0xD89024,  # gold
    "y": 0x904800,  # gold shadow
    "L": 0xB4D890,  # greenhouse glass, the backdrop's light
    "g": 0x6C9048,  # backdrop green, iris light, collar light
    "G": 0x486C48,  # backdrop dark, iris dark, collar
    "q": 0x244824,  # collar shadow
}
BACKDROP = P.backdrop([(0, "L"), (9, "g"), (34, "G")])
DITHER = {"1": ("e", "s"), "2": ("s", "S")}  # hand-placed 50% checkers at the tone edges

BASE = P.grid("""
 0 .......h HHHHHhHH HHIHHHhH HIsHHhhI IHsIIHII IIHh....
 1 ......hH HIHIhHHH IIHHshHI IIHHhhIs ssIIHIss IIHHh...
 2 .....hHH HIIhHHII IHHHhHII IHHhhIss SsIIIHIs sIIHHh..
 3 .....hHI IIhHHHII HHHhHIsI HHhhIsSs sIIIHIss IIIHHHh.
 4 ....hHII IhHHHIIH HHhHIIIH HhhIIsss IIHHIIsI sIIHHHHh
 5 ....hHII hHHHIIHH HIHHIIHH hhHHIIsI IIHHIIII IIHIHsHH
 6 ....hHIh HHhIIHHH hHHHIHHH hhHHIIII IHHIsIII HIIHIHHH
 7 ....hHhH HHIHHHHI HHHHHHHh HHHHHIII HHIIIIIH IIsIIHHH
 8 ....hhHH HHHHHHhH HHHIHHhH hHHHHHII HsIIIIHH IHIIIHHH
 9 ....hHIH HHHhHhHH HHHHHIHH HhhHHHHH IIIIIHHs HIIIHIHH
10 ....hHHH HHHHhIHH HHHHhHHH HHHhsSSS hHHIHIIH IIIIIHIH
11 ....hHHh IHHhHHHH HHIhHHHH HheesssS SshHHHIH IIIIIHsI
12 .#s#hHHH IhHHHIHh HHHHhHHh eessSSSS SSSshHHI HIIIIHIH
13 .#sS#HIH hHHHIHhH HHHHHhee essSSSSS SSSSSshH IIIHIHII
14 ..#sS#HH HHHIhHHH HHHHheee 1s2SSSSS SSSSSSsh HIIIHsHI
15 ..#esS#H HhIhHHHH HHHhee11 sSSSSSSS SSSSSSSs hIIIHIHI
16 ...#esS# HIhHHHIH HHheeee1 s2SSSSSS SSSSSSSS shIIHIHI
17 ...#eIsS #IhHHHHH Hheeee1s 2SSSSSSS SSSSSSSS SshIHIhI
18 ....#eIs S#IHHHHH heeee11s 2SSSSSSS SSSSSSSS SshIHIHI
19 ....#eIe sS#HHIHh eeeee1s2 SSSSSSSS SSSSSSSS SSshIHHI
20 ...#h#eI esS#HHHh eeeee1s2 SSSSSSSS SSSSSSSS SSshsHHI
21 ...#h#es IesS#Hhe eeee11s2 SSSSSSSS SSSSSSSS SSSshHIH
22 ...#hH#e sIesS#he eeeee1s2 SSSSSSSS SSSSSSSS SSSshIHH
23 ...#Hh#e sIIeshee eeeee1s2 SSSSSSSS SSSSSSSS SSSshIHI
24 ...#HIh# esIIehee eeee11s2 SSSSSSes SSSSSSSS SSSSshII
25 ...#HhH# essIehee eeeee1s2 SSSSSSee SSSSSSSS SSSSshIH
26 ...#hHIH #esIehee eeeee1s2 SSSSSSee SSSSSSSS SSSSssIH
27 ...#hHIh #esIshee eeee11s2 SSSSSSse SSSSSSSS SSSSshHI
28 ...#HhhI h#esIhee eeeee1s2 SSSSSSse SSSSSSSS SSSSshHI
29 ...#HhHI H#esIhee eeeee1s2 SSSSSsee SSSSSSSS SSSSshhH
30 ...#hHhH H#esehee eeee11s2 SSSSSsee SSSSSSSS SSSSshIH
31 ...#hIhH HH#eshee eeeee1s2 SSSSseee SSSSSSSS SSSSshHI
32 ...#HIhH HH#eshee eeeee1s2 SSSSseee SSSSSSSW SSSSssHI
33 ...#HIhH HHh#ehee eeee11s2 SSSSseee SSSSSSWW SSSSshIH
34 ...#hHHh hHH##hee eeeee1s2 SSSsseee SSSSSSSW SSSSshIH
35 ...#hHIh HIhHHhee eeeee1s2 SSSsseee SSSSSSSS SSSSshHI
36 ...#hHIh HIhIIhee eeee11s2 SSssseee SSSSSSSS SSSs2hHI
37 ...#HhIH hHhIHhee eeeee1s2 SssseeeS SSSSSSSS SSSsshIH
38 ...#HhHI hHhIHhee eeeee1s2 sssseeeS SSSSSSSS SSSs2sIH
39 ...#HhHI HhHIHhee eeee11s2 ssssseeS SSSSSSSS SSsshHHI
40 ...#hHhI HhhHIhee eeeee1s2 ssssseeS SSSSSSSS SSs2hHHI
41 ...#HHhI HhHhIhIe eeeeee1s 2ssseSSS SSSSSSSS SSssHIHH
42 ...#hIhH IhHhHhIe eeeee11s 2ssesSSS SSSSSSSS SSs2hIHH
43 ...#HIhH IhHhHIhI eeeeee1s 2sesSSSS SSSSSSSS SsshHIsH
44 ...#HIhH HhIhHIhI eeeeee1s 2essSSSS SSSSSSSS s2hHIHHI
45 ...#HHhI HhIhHIIh Ieeeee11 s2sSSSSS SSSSSSSS sshHHIHH
46 ...#hHHI hHIhHIIh Ieeeeee1 s2SSSSSS SSSSSSSs 2hHHIsHH
47 ...#hHhI hHIHhIIh hIeeeeee 1s2SSSSS SSSSSSSs shHIHHhH
48 ...#hIhH hHIIheeI I#Ieeeee 11s2SSSS SSSSSSs2 hHHIhhH#
49 ....#hII HIIh#eee eI#Ieeee ee1s2SSS SSSSSSss hHIhh#..
50 .....#hh HHhh#eee eeeI#Iee eee1s2SS SSSSSs2h hhIh##..
51 ..#####h hh##eeee eeeeee#I eee11s2S SSSSsshe e#h#....
52 .#zYYYz# q####eee eeeeeeee #Ieee1s2 SSSssh#e ee#.....
53 #zzzYYYz #qGGG### eeeeeeee ee##Iess Ssh#eees s#......
54 yzzzzYYz #qqGGGGG #####eee eeII#### ##IIeees ###G####
55 yzzzzzYz #qqGGGGG qGGGG### ##IIIIII IIIII### ggG#zYYz
56 yyzzzzzz #qqqGGGG qqGGGGGG GG###### #####Ggg gg#zYYYz
57 yyyzzzzz ######qG GGqGGGGq GGGGqGGG GqGGgggq g#zYYYzz
58 ######## #zzYYz## ######GG qGGGGqGG GGggg### ##zzYYYz
59 zzYYYYYz #zzzYYYY YYYYYz## ######## #####zYY Y#zzzYYz
60 yzzzzzzz #yzzzzzz zzzzzzYY YYYYYYYY YYYYYYYY Y#yzzzYz
61 yyzzzzzz #yyzzzzz zzzzzzzz zzzzzzzz zzzzzzzz z#yyzzzz
62 yyyzzzzz ######## ######## ######## ######## ##yyyzzz
63 #yyyzzzz #zzzzzzY YYYYYYYY YYYYYYYY YYYYYYzz z#yyyyzz
""")

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# Brows: thick copper arcs, the inner end heavier, the outer end tapering down.
BROW_L = P.stamp("""
...hhhhh..
.hhHIIHHh.
hh........
""")
BROW_R = P.stamp("""
..hhhhh.
.hHIIHhh
hh.....h
""")
# Eyes: a lid crease, a two-row upper lash with a flick at the outer corner, the irises pushed toward the
# side she turns to, the catchlight on the lit (right) side of each iris, the iris lit at its foot.
EYE_L = P.stamp("""
...eeeee..
..#######.
.#########
##WWG##W#.
.#WWgG#g#.
..eWgggge.
...eeee...
""")
EYE_R = P.stamp("""
..eeeee.
.######.
.#######
.WWG##W#
.eWgGgG.
..eeee..
""")
EYE_L_CLOSED = P.stamp("""
...eeeee..
..sssssss.
.sSSSSSSs.
.sSSSSSSss
##sSSSSs#.
.h##sss##.
...e###e..
""")
EYE_R_CLOSED = P.stamp("""
..eeeee.
.ssssss.
.sSSSSSs
.sSSSSSs
.#sSSS##
..##s#h.
""")
# Nose: lit on its right, its shadow side and cast shadow on the near cheek, a white dab on the bridge
# and the tip, the nostril wing in the line tone.
NOSE = P.stamp("""
..s.....
..S.....
.eS.....
.eSS....
.eSS....
.esSS...
.esSS...
eesSSS..
eIesSWS.
hIesSSs.
.hhIeeh.
..eeee..
""")
# Mouth: full lips with the corners raised, the upper lip in shadow, the lower lip lit on top.
MOUTH = P.stamp("""
e.IIIII.e
.hhhhhhh.
..IIssI..
...eee...
""")
MOUTH_TALK = P.stamp("""
e.IIIII.e
.hhhhhhh.
.hWWWWWh.
.h#####h.
..hIsIh..
...eee...
""")
FRECKLES = [(21, 33), (23, 32), (25, 34), (22, 35), (26, 31), (24, 36), (19, 34), (27, 35), (38, 31), (40, 32),
            (37, 34), (41, 34), (39, 36), (42, 31), (33, 29), (35, 30), (28, 37),
            (20, 31), (24, 30), (17, 33), (23, 37), (36, 32), (40, 29), (38, 37), (43, 33), (30, 38), (34, 28)]
POS = {"brow_l": (18, 21), "brow_r": (35, 22), "eye_l": (18, 23), "eye_r": (35, 24), "nose": (30, 29),
       "mouth": (27, 44)}


def compose(expr="neutral"):
    g = BASE
    for x, y in FRECKLES:
        g = P.patch(g, {y: [(x, "e" if g[y][x] == "S" else "I")]})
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


EXPRS = R.EXPRS
frames, images, main = R.bind(globals())

if __name__ == "__main__":
    R.cli(globals())
