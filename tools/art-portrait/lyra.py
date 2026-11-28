"""Lyra's 48x64 dialogue portrait, pass 1: three expressions as palette-keyed grids.

    python3 -I lyra.py                 # writes out/lyra-portrait.png (3 x 48x64: neutral, talking, eyes closed)
    python3 -I lyra.py neutral         # ruled ASCII of one expression (neutral | talking | closed)

A reskin (D-103) on the construction of Shining Force II's Sarah, mirrored: her head size, eye line
and chin row. Everything that makes the character is repainted; see README.md for the record.
The rules are in planning/design/portrait-grammar.md.

BASE holds the hair, face, ears, neck and armour; the face's features are stamps pasted over it.
The expressions differ only in their eye and mouth stamps (SF2's rule: about 40 px for talking,
about 80 for the eyes).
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

NAME = "Lyra"
KEY = "lyra"
BASE_SHEET, BASE_MIRROR = "sarah", True
# design references for the review sheet: (label, path, scale or target height)
REFS = [
    ("player's portrait (read-only)", os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets",
                                                   "Character Portraits", "Lyra Portrait.png"), ("h", 256)),
    ("64x64 reference (D-088) at 4x", os.path.join(ISH, ".snaps", "art", "ref-lyra.png"), ("k", 4)),
    ("map sprite A at 4x (approved, D-107)", os.path.join(ISH, "tools", "art-map", "out", "lyra-map.png"), ("k", 4)),
]
LINES = ["Hold still. The Dawnfather's", "light will close that cut,", "and then you owe me tea."]

# 15 colours, one Genesis palette line (8 levels per channel: 00 24 48 6C 90 B4 D8 FC).
# Shared tones, as SF2 does: 'h' is the hair's dark, the skin's line tone (brows, nose, lid crease)
# and the gold's deepest; 'I' is the copper's light and the skin's deep shadow; 's' is the skin's
# mid tone and the copper's sheen; 'M' is the mail's light and the eye-white's shade; the iris
# greens are the backdrop's greens.
PAL = {
    "#": 0x240000,  # ink: outline, lashes, pupils (a dark maroon, as SF2's skin outlines)
    "h": 0x6C2400,  # copper dark, skin line, gold's deepest
    "H": 0xB44824,  # copper
    "I": 0xD86C48,  # copper light, skin deep shadow
    "e": 0xD8906C,  # skin shadow, freckles
    "s": 0xFCB490,  # skin mid, copper sheen
    "S": 0xFCD8B4,  # skin light
    "W": 0xFCFCFC,  # white: eye whites, catchlights, the cheek's highlight
    "Y": 0xFCD86C,  # gold light
    "z": 0xD89024,  # gold
    "y": 0x904800,  # gold shadow
    "M": 0x9090B4,  # mail light, eye-white shade
    "m": 0x48486C,  # mail dark
    "G": 0x246C48,  # backdrop dark green, iris dark
    "g": 0x6CB46C,  # backdrop light green, iris light
}
# the greenhouse light behind her: light green above, a dithered seam, dark green below
BACKDROP = P.backdrop([(0, "g"), (5, "G"), (6, "g"), (10, "G")])

BASE = P.parse("""
 0 .......#HHHHHhHHHHHHhHHHh#hHHHHhHHHHHhHH#.......
 1 .....##hHHHHhHHHHHHHhHHHh#hHHHHhHHHHHhHHHh#.....
 2 ....#HIIssIhHHHHHHHhHHHHh#hHHHHHhHHHHHhIIIH#....
 3 ...#HIsSsshIssIHHHhHHHHHh#hHHHHHHhHHIIshIIHH#...
 4 ...#HHIsIhHHIsSsIhHHHHHHh#hHHHHHIIhIsIHHhHHh#...
 5 ...#IHHIhHHHHIsshIsIHHHHhhhHHIIsIHHhHHHHHhHh#...
 6 ...#IHHhHHHHHHIhIsSsIHHHhhhIssIHHHHHhHHHHHhh#...
 7 ...#IHhHHHHHHHhHHHIssIHHhhhIIHHHHHHHHhHHHHhh#...
 8 ...#IHhHHHHHHhHHHHHIIsIHhhhsIHHHHHHHHHhHHHhh#...
 9 ...#IhHHHHHHhHHHHHHHHhIHhhhHIhHHHHHHIhHHHHhh#...
10 ...#IhIHHHHHhIHHHHHHhIHHhhhHHIhHHHHHHHhHHHhh#...
11 ...#IhHHHHHHhHHHHHHhIHHHhhhHHHIhHHHHHHhHHHhh#...
12 ...#IhIHHHHhIHHHHHhIHHHHhhhHHHHIhHHHHIhHHHhh#...
13 ...#IhHHHHHhHHHHHhIHHHHHhhhHHHHHIhHHHHhHHHhh#...
14 ...#IhIHHHHhIHHHhIHHHHHhhhhhHHHHHIhHHHhHHHhh#...
15 ...#IhHHHHHhHHHhIHHHHHhhhhhhhHHHHHIhHIhHHHhh#...
16 ...#IhIHHhHhIHhIHHhIHHHhseehHHHHhHHHhHhHHhhh#...
17 ...#IhHHHHHhHHhHHHhHHHhsSSSehHHHhHHHhHhHHHhh#...
18 ...#IhIHHHHhIHhIHhIHHhsSSSSsehHHIhHIhIhHHHhh#...
19 ...#IhHHHHHhHhHHhHHHhsSSSSSSsehHHHhHHhhHHHhh#...
20 .#.#IhIHHhhIHhIHhIHhsSSSSSSSSsehHHhHHhhHHhhh#...
21 #S#hIhHHHHhHHhHHhHhsSSSSSSSSSSsehIhHHhhHHHHh#...
22 #Se#IhIHHHhIhIHhIhsSSSSSSSSSSSSsehHhHhHhHHHh#.#.
23 #Se#IHHHHHHHhHhHhsSSSSSSSSSSSSSSsehHhhHhHHHhh#s#
24 #SIe#hhHHhHHhIhhsSSSSSSSSSSSSSSSSsehhHhhHhHhh#s#
25 .#SIe#hHHHHHhHhsSSSSSSSSSSSSSSSSSSsehHhhHHHh#se#
26 .#SIe#hHHHHhhhsSSSSSSSSSSSSSSSSSSSSsehhHHHh#sIe#
27 ..#SIe#hHHhhssSSSSSSSSSSSSSSSSSSSSSSsehHHHh#se#.
28 ..#SsIe#hhssSSSSSSSSSSSSSSSSSSSSSSSsss#hHh#sIe#.
29 ...#SIe#hsSSSSSSSSSSSSSSSSSSSSSSSSSSsss#h#sIe#..
30 ...#SsIeeSSSSSSSSSSSSSSSSSSSSSSSSSSSsseeeSeIe#..
31 ...##SIeeSSSSSSSSSSSSSSSSSSSSSSSSSSSsseeesIe#...
32 ...##SIeeSSSSSSSSSSSSSSSSSSSSSSSSSSSsseeesIe#...
33 ...#I#SeeSSSSSSSSSSSSSSSSSSSSSSSSSSSsseeese##...
34 ...#I#SeeSSSSSSSSSSSSSSSSSSSSSSSSSSSsseeese##...
35 ...#IH#SeSSSSSSSSSSSSSSSSSSSSSSSSSSSsseees#h#...
36 ...#IH#S#SSSSSSSSSSSSSSSSSSSSSSSSSSSsse###hh#...
37 ...#IHH##SSSSSSSSSSSSSSSSSSSSSSSSSSSsse#hHhh#...
38 ...#IhIh#SWSSSSSSSSSSSSSSSSSSSSSSSSSsse#hHhh#...
39 ...#IhHh#SWSSSSSSSSSSSSSSSSSSSSSSSSSsse#hHhh#...
40 ...#IhIh#SWSSSSSSSSSSSSSSSSSSSSSSSSSsee#hhhh#...
41 ...#IhHh#SSWSSSSSSSSSSSSSSSSSSSSSSSSsee#hHHh#...
42 ...#IHHh#SSSSSSSSSSSSSSSSSSSSSSSSSSSsee#hHHh#...
43 ...#IHHh#SSSSSSSSSSSSSSSSSSSSSSSSSSSsee#hHHh#...
44 ..#IhIhh#SSSSSSSSSSSSSSSSSSSSSSSSSSssee#hhIhh#..
45 ..#ssHHhh#SSSSSSSSSSSSSSSSSSSSSSSSSssee#hHHIh#..
46 ..#sIHHhh#sSSSSSSSSSSSSSSSSSSSSSSSssee#hhHIIh#..
47 ..#IsHHhHh#sSSSSSSSSSSSSSSSSSSSSSSssee#hhHIhh#..
48 ..#hIhIHhh#sSSSSSSSSSSSSSSSSSSSSSssee#hhHhhhh#..
49 ..#hHhHHhHh#sSSSSSSSSSSSSSSSSSSSSssee#hhHHhhh#..
50 ...#hHhIhIHh#sSSSSSSSSSSSSSSSSSSssee#hhHHhHh#...
51 ...#hhhHHhHHh#sSSSSSSSSSSSSSSSSssee#hIhHHhhh#...
52 ##..#hhHhhHhhh#sSSSSSSSSSSSSSSssee#hhhHhhHh#..##
53 YY##.##hhhhhhhhh#sSSSSSSSSSSSssee##hhhhhhh####Yz
54 zYYY##.############sSSSSSSSssee##########.##YYYz
55 zzYYYz##MmMmMmMmM#II#SSSSssee#I#mMmMmMmM##zYYYzz
56 yzzzYYYz#mMmMmMmM#eeI########II#MmMmMmM#zYYYzzzy
57 yyzzzzYYz#MmMmMmM#eeIIIIIIIIIIe#mMmMmM#zYYzzzzyy
58 yyyzzzzzy#mMmMmMm#eeeeeeeeeeeII#MmMmMm#zzzzzzyyy
59 yyyyzzzyy#MmMmMmM###############mMmMmM#zzzzzyyyy
60 ##########mmmmmmmMMmMmMmMmMmMmMMmmmmmm##########
61 YYYYzzzzz##############################YYYzzzzzy
62 zzzzzzzzy#YYYYYYYYYYYYYYzzzzzzzzzzzzzz#zzzzzzzyy
63 yzzzzzzyy#zzzzzzzzzzzzzzzzzzzzzyyyyyyy#zzzzzzyyy
""", h=64)

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# Brows: thin copper arcs, the outer end lower, the inner end lighter.
BROW_L = P.stamp("""
..hhhh..
hh....HH
""")
BROW_R = P.stamp("""
..hhhh..
HH....hh
""")
# Eyes, calm: a soft lid crease, a heavy two-row upper lash with a flick at the outer corner, the iris
# dark under the lid and lit at its foot (SF2's eye), the catchlight on the upper-left of both irises
# (one light), the eye-white shaded under the lid, a soft lower lid in copper.
EYE_L = P.stamp("""
...eeeee..
..#######.
.#########
##MGW##GM#
.#WGW##GW.
..WgggggM.
...hgggh..
....hhh...
""")
EYE_R = P.stamp("""
..eeeee..
.#######.
#########
#MGW##GM#
.WGW##GW#
.MgggggW.
..hgggh..
...hhh...
""")
# Eyes closed: the lid in skin with its crease, the lash line a soft downward arc, two lashes at
# the outer end.
EYE_L_CLOSED = P.stamp("""
...eeeee..
..sssssss.
.sSSSSSSss
.sSSSSSSSs
##sSSSSSs#
.h##sss##.
..h.###...
..........
""")
EYE_R_CLOSED = P.stamp("""
..eeeee..
.sssssss.
ssSSSSSSs
sSSSSSSSs
#sSSSSSs#
.##sss##h
...###.h.
.........
""")
NOSE = P.stamp("""
.s.
.se
.Se
WSe
WSI
.SI
Ihh
.ee
""")
MOUTH = P.stamp("""
e......e
.hh##hh.
..eeee..
...ss...
""")
MOUTH_TALK = P.stamp("""
e......e
.hhhhhh.
.hWWWWh.
.h####h.
.h#II#h.
..hIIh..
...ee...
""")
FRECKLES = [(12, 37), (14, 36), (16, 38), (13, 39), (18, 36), (15, 40), (21, 37), (22, 35), (28, 36),
            (30, 37), (32, 36), (34, 38), (31, 39), (33, 40)]

POS = {"brow_l": (12, 25), "brow_r": (29, 25), "eye_l": (9, 27), "eye_r": (30, 27), "nose": (24, 35),
       "mouth": (21, 45)}


def compose(expr="neutral"):
    g = P.paste(BASE, BROW_L, *POS["brow_l"])
    g = P.paste(g, BROW_R, *POS["brow_r"])
    for x, y in FRECKLES:
        g = P.patch(g, {y: [(x, "e")]})
    g = P.paste(g, NOSE, *POS["nose"])
    if expr == "closed":
        g = P.paste(g, EYE_L_CLOSED, *POS["eye_l"])
        g = P.paste(g, EYE_R_CLOSED, *POS["eye_r"])
    else:
        g = P.paste(g, EYE_L, *POS["eye_l"])
        g = P.paste(g, EYE_R, *POS["eye_r"])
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
        ims[e].save(os.path.join(OUT, "lyra-portrait-%s.png" % e))
    strip.save(os.path.join(OUT, "lyra-portrait.png"))
    fr = frames()
    print("colours used:", len({c for g in fr.values() for r in g for c in r}))
    print("talking changes %d px, eyes closed %d px" % (P.diff_count(fr["neutral"], fr["talking"]),
                                                         P.diff_count(fr["neutral"], fr["closed"])))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(P.ruled(P.fill_bg(compose(sys.argv[1]), BACKDROP), sys.argv[1]))
    else:
        main()
