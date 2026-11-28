"""Azrael's 48x64 dialogue portrait, pass 1 (hand-built, as Lyra): three expressions as palette-keyed grids.

    python3 -I azrael.py                 # writes out/azrael-portrait.png (neutral, talking, eyes closed)
    python3 -I azrael.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Bowie, mirrored (the base of his approved map
sprite too): the head filling the frame, a spiky fringe crossing the brow, the eye line, the chin row.
Everything that makes the character is repainted; see README.md for the record. His wings don't show in
the portrait, so it has one form. Rules: planning/design/portrait-grammar.md.

BASE was laid out in a scratch draft and pasted here: the hair as 16 spikes placed by hand (tip and two
roots each, drawn back to front over the hair's dark, lit on the upper edge), the face and collar as masses.
It is finished by hand below (SHADE) and the face's features are stamps.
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

NAME = "Azrael"
KEY = "azrael"
BASE_SHEET, BASE_MIRROR = "bowie", True
REFS = [
    ("player's portrait (read-only)", os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets",
                                                   "Character Portraits", "Azrael Portrait.png"), ("h", 256)),
    ("64x64 reference at 4x", os.path.join(ISH, ".snaps", "art", "ref-azrael.png"), ("k", 4)),
    ("map sprite at 4x (approved)", os.path.join(ISH, "tools", "art-map", "out", "azrael-map.png"), ("k", 4)),
]
LINES = ["Stay behind me. Whatever", "is down there already knows", "we're coming."]

# 15 colours on the Genesis grid. Shared tones: the hair's pale sheen is the eye white; the hair's
# darkest blue outlines the hair where it is lit; the armour's darkest is the cloak.
PAL = {
    "#": 0x000024,  # ink: outlines, lashes, pupils
    "h": 0x0024B4,  # hair dark, strand lines, the lit hair edge, brows
    "H": 0x246CFC,  # hair, bright blue
    "G": 0x48B4FC,  # hair light
    "j": 0xD8FCFC,  # hair sheen, eye whites
    "S": 0xFCD8D8,  # pale skin light
    "s": 0xD8B4B4,  # skin mid
    "t": 0xB49090,  # skin shadow
    "k": 0x6C2424,  # skin outline, lid lines, the mouth (a dark maroon)
    "e": 0xB42424,  # red iris
    "E": 0xFC6C6C,  # red iris, lit
    "A": 0x242448,  # cloak, armour shadow
    "b": 0x48486C,  # armour
    "B": 0x9090B4,  # armour light
    "c": 0x24486C,  # backdrop, a night blue (with the armour's light above and its dark below)
}
BACKDROP = P.backdrop([(0, "c")])

BASE = P.parse("""
 0 ......hhhGGGGGjGhhhGGjGGGGGhhhhGGGGjGhhhHh#.....
 1 ....hhHhGGHHHHHhGhGGHHGHhHHhhhGjHHHHhhhhhHh#....
 2 ...hhhhhGHHGHhhHhhGGHHHHHhHhhGGHGHhHhHhhhhHh#..#
 3 ..hhhhhGGHHHHHhHHHGHHGHHhhHhhGHHHHHHHhHhhhhhjh#.
 4 .hhhhhhGHHGGHHhHHhGHHHHHhhHHhhHGHhhHHhhHhGGGGh#.
 5 GhhhhhGGHHHHHHhhHHhGGGHHhHHHhhHHHHhHHHhGGGhHhHhh
 6 GGhhhhhhHGGHHHHHhHHHGHHHhhHHhhhHHhhHHhhHhhHhhhHh
 7 jHGGhhhhhhHHHHHhhHHhhjhHHHhHHHhhHhhHHhhHhHhhhh##
 8 hGHhGGhhhhhhhHHhhhHHhhhhhhhHHhhhhhHHHhhhHhhH##..
 9 #HHHhhjhhhhhhhhHHHHHHHhhhhhHHhhhhhhHHhhhhhh#....
10 .#HHHHHGGhhhhhhHhhhHHhhjhhhHHHhHhhhhHhHhhhhh#...
11 ..HGGHHhHGGhhhhhHhhHHHhhGhhhhHhHhhhhHhhhhhhhhh#.
12 ..hhhhHHhhHGGhhhhHhhhHHHhGhhhhhhHhhhjhhhhhhhhhhh
13 .hhHhhhhHhhHHGhhhhHhhhhHhhhhhhhhhHhhhGGhHGGGGGhh
14 hhhhHhhhhHhhhHjGhhhHhhhhHhhhhhhhhhGhhHHHhhhhHhhh
15 hGhhhHhhhhHhhhhhGjhhHhhhhHhhhhhhhhhHhGHhhHHHhhhh
16 hhhGGhHhhhhHhhhhhhhhhHhhhhHhhhhhhhhhHhHhHHHhhh##
17 ###hhGhHhhhGHHHhHHhHHHHhHHhhGGHhhhhhhhHHHhHh##..
18 ...##hhGhhhGHHHHHhhjHHHHHHhHhHHhhHHhhhGhhhh#....
19 .....hhhjhhhHGHhHhhhGGHhHhhhsjHHHHhhhGhHhhhh#...
20 ....hhhhhhGhGHHHHhhsGHHhHhHhshGHhHhhhGGGhhhhhH#.
21 ..hhhhhhhhhhGHhHhhhshHHhHhHhsshHHHhhhGHHGGGhhhHh
22 hhHhhhhhhhhhGHHHhhsSsGHhhHhssssGhHhhhGHHHHHGGhhh
23 hhhhGhhhhhhhGHhhhsSSSGHHhhhsssshhHhhhhHhhhhhHhhh
24 hhGGGGhhhhhhGHHhhsSSShHHHhssssssGhHhhhHHHHHhHhhh
25 ##GhhHGGhhhhhHhhsSSSSsGHhhsssssshhhHhhGHhHhhhH##
26 ..###hHHGhhhhGhhsSSSSShHhsSsssssththhGGhhhhh##..
27 .....hhHhGhhhGhsSSSSSSshhsSsssssttthhhGhhhh#....
28 ...GhhhhHhhhhGhsSSSSSSShsSSsssssstttthHGGhhh#...
29 ..hGGhhhhHhhhhsSSSSSSSSsSSSsssssstttthhHHGhhhh#.
30 #hhGHGGhh###ssSSSSSSSSSSSSSsssssstttt##GhHGhhhh#
31 .hhGHGhG#.kkSSSSSSSSSSSSSSSsssssstttk..#GHHGGh#.
32 .hhGHGHhhhSssSSSSSSSSSSSSSSssssssttttk..HGhhhh#.
33 .hhGHGHGhsttSSSSSSSSSSSSSSSsssssstttttk.hHGGhh#.
34 .hGGHGhHhStsSSSSSSSSSSSSSSSssssssttttsk.hHHHGh#.
35 .hGHHGhHHSttSSSSSSSSSSSSSSSsssssstttttk.hhHHhH#.
36 .#GHhGHhhhssSSSSSSSSSSSSSSSssssssttttsk.hhHHhh#.
37 ..GhhGHh#kSsSSSSSSSSSSSSSSSssssssttttk..#hhHh#..
38 ..hHhGh#..kkSSSSSSSSSSSSSSSsssssstttk....hhHh#..
39 .###hGh#....kSSSSSSSSSSSSSSsssssstttk....#hh#...
40 ....#H#......kSSSSSSSSSSSSSssssstttk......#h#...
41 .....#.......kSSSSSSSSSSSSSssssstttk.......##...
42 .............kSSSSSSSSSSSSSssssstttk............
43 .............kSSSSSSSSSSSSSssssstttk............
44 .............kSSSSSSSSSSSSSssssstttk............
45 .............kSSSSSSSSSSSSSssssstttk............
46 ..............kSSSSSSSSSSSssssstttk.............
47 ..............kSSSSSSSSSSSssssstttk.............
48 ...............kSSSSSSSSSSsssssttk..............
49 ...............kSSSSSSSSSSsssssttk..............
50 ###.............kSSSSSSSSSsssssttk...........###
51 bbb##............kSSSSSSSssssttk...........##bbb
52 AAAbb##....#BBBBBBkSSSSSSsssstkBBBBBB#...##bbAAA
53 AAAAAbb##..#BbbbbAtkSSSSSssttktAbbbbb#.##bbAAAAA
54 AAAA#AAbb##BbbbbbAttkSSSssttkttAbbbbbb#bbAAA#AAA
55 AAAA#AA#Ab#BbbBbbAtstkSSsstktstAbbBbbb#AA#AA#AAA
56 AAAAAAA#AA#BbbbbbAtsstkkkkktsttAbbbbbb#AA#AAAAAA
57 AAAA#AA#AA#BbbbbbAtssttttttttstAbbbbbb#AA#AA#AAA
58 AAAA#AAAA#Bb#######tsssssssttt#######bb#A#AA#AAA
59 AAAA#AA#AABbbBBBBBBBBBBBABBBBBBBBBBBbbbAAAAA#AAA
60 AAAA#AA#AAAAbbbbbbBbbbbBAbbbbbBbbbbbbAAAA#AA#AAA
61 AAAAAAA#AAAAbbbbbbbbbbbBAbbbbbbbbbbbbAAAA#AAAAAA
62 AAAA#AA#AAAAbbbbbbbbbbbBAbbbbbbbbbbbbAAAA#AA#AAA
63 AAAA#AAAAAAAbbbbbbbbbbbBAbbbbbbbbbbbbAAAA#AA#AAA
""", h=64)

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# brows: straight and low, angled down to the centre (a frown); the fringe crosses the left one's end
BROW_L = P.stamp("""
hhh.....
.hhHhh..
...hhhhh
""")
BROW_R = P.stamp("""
.....hhh
..hhHhh.
hhhhh...
""")
# eyes: level and intent, a heavy two-row lash with a flick at the outer corner, the upper half of the
# eye dark with the catchlight on the iris's upper left, the red lit from below, a thin lower lash
EYE_L = P.stamp("""
...tttt..
.#######.
#########
#jkj#kjj.
.jeEEEej.
..keeek..
...ttt...
""")
EYE_R = P.stamp("""
..tttt..
#######.
########
jjkj#kj#
jeEEEej.
.keeek..
..ttt...
""")
# eyes closed: the lid in skin with its crease, the lash a downward arc, a lash at the outer end
EYE_L_CLOSED = P.stamp("""
...tttt..
..sssss..
.sSSSSSs.
#sSSSSSss
.##sss##.
...###...
""")
EYE_R_CLOSED = P.stamp("""
..tttt..
.sssss..
sSSSSSs.
ssSSSSs#
.##ss##.
...##...
""")
# nose: a lit ridge, its shadow on the right (the face turns right), a small shadow under the tip
NOSE = P.stamp("""
.S..
.St.
.St.
.st.
.Sst
SSst
.ttk
""")
MOUTH = P.stamp("""
t......t
.kkkkkk.
..tttt..
""")
MOUTH_TALK = P.stamp("""
t......t
.kkkkkk.
.kjjjjk.
.k####k.
.k#ee#k.
..kkkk..
...tt...
""")
# hand shading over the face's planes: the light-to-mid and mid-to-shadow edges follow the cheek's curve,
# the shadow under the near cheekbone, a faint line from the nose's wing toward the mouth
SHADE = ([(27, y, "S") for y in range(39, 45)] + [(26, y, "s") for y in range(45, 50)] +
         [(32, y, "t") for y in range(41, 47)] + [(31, y, "t") for y in range(47, 51)] + [(14, 40, "s"), (14, 41, "s"), (15, 42, "s"), (15, 43, "s"), (16, 44, "s"), (16, 45, "s"),
          (21, 42, "s"), (21, 43, "s"), (20, 44, "s"), (22, 50, "s"), (23, 50, "s"), (24, 50, "s"),
          (19, 33, "S"), (30, 34, "s"), (31, 34, "s")] +
         # the cloak's folds lit on their left, rivets and edge glints on the collar, seams on the gorget
         [(x, y, "b") for y in range(54, 64, 2) for x in (3, 6, 40, 43)] +
         [(13, 54, "B"), (13, 57, "B"), (35, 54, "B"), (35, 57, "B"), (12, 56, "B"), (36, 56, "B"),
          (14, 61, "A"), (18, 61, "A"), (29, 61, "A"), (33, 61, "A"), (16, 62, "B"), (31, 62, "B"),
          (20, 63, "A"), (27, 63, "A"), (15, 60, "B"), (32, 60, "B")])

POS = {"brow_l": (14, 26), "brow_r": (28, 26), "eye_l": (13, 28), "eye_r": (28, 28), "nose": (23, 35),
       "mouth": (20, 46)}


def compose(expr="neutral"):
    g = BASE
    for x, y, k in SHADE:
        g = P.patch(g, {y: [(x, k)]})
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
    strip.save(os.path.join(OUT, "%s-portrait.png" % KEY))
    fr = frames()
    print("colours used:", len({c for g in fr.values() for r in g for c in r}))
    print("talking changes %d px, eyes closed %d px" % (P.diff_count(fr["neutral"], fr["talking"]),
                                                         P.diff_count(fr["neutral"], fr["closed"])))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(P.ruled(P.fill_bg(compose(sys.argv[1]), BACKDROP), sys.argv[1]))
    else:
        main()
