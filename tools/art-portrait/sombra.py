"""Sombra's 48x64 dialogue portrait, drawn by hand on SF2's Slade (portrait-grammar.md section 10).

    python3 -I sombra.py                 # writes out/sombra-portrait.png (neutral, talking, eyes closed)
    python3 -I sombra.py neutral         # ruled ASCII of one expression
    python3 -I sombra.py sheet           # the review sheet: .snaps/art/portrait/sombra-portrait-hand.png

A reskin (D-103) on the construction of Shining Force II's Slade, not mirrored: his head turned toward the text
box, the big near ear at the upper left cut by the top edge, the near eye high and left of the centre with the far
eye tucked by the far silhouette, the muzzle running forward and down to the right with the whiskers out to the
right edge, the head filling the frame to the left edge, the backdrop at the lower left and the collar below.
SF2 has no cat. Where a rat is not a cat it is redrawn: the ear is a cat's triangle with the cheek's fur where
Slade's ear hangs low, a far ear stands on the crown, and the long snout is cut back to a cat's short muzzle, so
the nose sits under the far eye.

Repainted into Sombra from the user's art of her (Archive/.../Monster Portraits/Sombra Portrait.png): a black
cat, warm-lit from her staff on the left; big round gold eyes with black pupils and a catchlight; tall ears,
dusky rose inside with pale tufts; a dark nose; white whiskers; the charcoal hood down as a cowl, its gold edges
meeting at a gold clasp; the satchel's leather strap across her chest; the library's lamplight behind her.
Everything that made Slade (the grey rat, his pink ear, his orange eye, the green collar, the red backdrop) is
gone.

BASE was laid out in a scratch draft, by hand: the head and the cowl as spans per row following Slade, the rows of
the head then typed one by one (the scalloped fur clumps of the lit cheek, the crown's sheen, the brow ridges, the
bridge, the pads, the chin), the cowl's gold edges and folds as hand-placed runs, the whiskers root to tip. It was
pasted here and is edited by hand. The features are stamps; the expressions differ only in the eyes and the mouth.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as R  # noqa: E402
import pgrid as P  # noqa: E402

OUT = R.OUT
NAME = "Sombra"
KEY = "sombra"
SHEET_KEY = "sombra-hand"
BASE_SHEET, BASE_MIRROR = "slade", False
ART = os.path.join(R.ARCHIVE, "Monster Portraits", "Sombra Portrait.png")
REFS = [("the user's art of her (read-only)", ART, ("h", 256))]
LINES = ["What you've learned doesn't", "leave you. It only goes", "quiet. I can wake it again."]

# 14 colours on the Genesis grid. A black cat lit warm from the left, in a charcoal cowl. Shared tones: the fur's
# sheen is also the deep of her ears and her nose; the warm-lit fur is the cowl's lit side and the strap; the rim
# of her staff's glow is the gold's shade and the strap's shine; her eyes' gold is the trim and the clasp; the
# light is her catchlights, whiskers and the clasp's studs; the grey is the whiskers' tips and her ears' tufts.
PAL = {
    "#": 0x000000,  # ink: outlines, pupils, the deepest partings
    "d": 0x242424,  # fur, near black; the cowl's creases; the robe's front
    "f": 0x482424,  # fur's sheen, a warm dark brown; the deep of her ears; her nose
    "F": 0x6C4824,  # fur in her staff's light; the cowl's lit side; the strap
    "r": 0xB46C24,  # the rim of her staff's glow; the gold's shade; the strap's shine
    "y": 0xD89024,  # gold: the iris under the lid, the trim's shade, the clasp
    "Y": 0xFCD848,  # gold: her eyes, the trim, the hottest rim
    "W": 0xFCFCD8,  # catchlights, whiskers, the clasp's studs, her fangs
    "G": 0x909090,  # the whiskers' tips, the tufts in her ears
    "e": 0x904848,  # the inside of her ears, her tongue
    "c": 0x484848,  # the cowl, charcoal
    "C": 0x6C6C6C,  # the cowl's lit folds
    "b": 0x904824,  # backdrop: the library in lamplight
    "B": 0x6C2400,  # backdrop, low
}
BACKDROP = P.backdrop([(0, "b"), (30, "B")])
DITHER = {}

BASE = P.grid("""
 0 ....#rdf d#...... ........ ........ ..#ffed# ........
 1 ....#rdf e#...... ........ ........ ..#feed# ........
 2 ...#rdfe ed#..... ........ ........ .#ffeedd #.......
 3 ...#rdfe Gd#..... ....##.. ........ #ffeeedd #.......
 4 ..#rddfe eGd#.... .###fd## ##.....# ffeeGedd #.......
 5 ..#rrdfe eeGd#.## #FFfffff f######f feeeGfdd d#......
 6 .#rFdfee eGed##FF Fffdffff dffff#df feGeGfdd d#......
 7 .#rFdffe eGGedFFf fdffffdd fffddd#d feeGGfdd d#......
 8 #rFddfee GeGGdFff ddfdffdd dfddfdd# dfGeGffd dd#.....
 9 rFddffee eGGfGdFf fddfdfdd ddfdddfd #dfGfGfd dd#.....
10 rFfddffe GeGGfdFf dfdfddfd fddfdfdd ddddfffd dd#.....
11 rFfdddff GGfGfdFd dfddfdfd dfdfddfd fdddfddd #d#.....
12 .rFFFffd dfddfdfd ddfddfdd dddfddfd ddfdd#dd dd#.....
13 .rFFffdf ddfddfdd ddddffff ffddffdd dfdddd#d dd#.....
14 .rFfffdd ddfddddd dddddddd ddddffdd dfffffdd fd#.....
15 YFffdddd dfddddfd dddddddd ddddffdd dddddddd dd#.....
16 .rFFFFff dddddfdd dddddddd ddddffdd dddddddd fd#.....
17 .rFFFfff fdddfddd dddddddd ddddffdd dddddddd fd#.....
18 .rFfffdd dfdddddf dddddddd ddddffdd dddddddd #d#.....
19 .rffdddd fdddddfd dddddddd ddddffdd dddddddd dd#.....
20 YFfddddd dfddfddd dddddddd ddddfffd dddddddd fd#.....
21 .rFFFFff ddfdfddd dddddddd ddddfffd dddddddd dd#.....
22 .rFFfffd fddfdddf dddddddd ddddfffd dddddddd df#.....
23 YFffdddd dfdddfdd dddddddd dddffffd dddddddd ddd#....
24 .rFFFFff fddddddd ddffffff fddfffff dfffffdd dfd#....
25 .rFFFfff ffdddddf fffffddd dddddfff ffdddddd ddd#....
26 ..rFfffd dfddfddG Gddfdfdd dfddddff dddddddd fdd#....
27 .rFffddd dfddfddd dGGWWddd FFFFffff ddddddff ffd#...G
28 .YFfdddd ddfdddfd dfdddWWW fffdffdf fdddddff ffdWWGG.
29 ...rFFff fdddfddd ddfddfdd WWfdffdf fdddddfd fdW#....
30 ...rFfff dfdfdddd dfddfddd ddfffffd dddddfdf fdd#....
31 ..YFfddd ddfddfdd dGGWWWWW WWdffffd dddddddd ddWWWG##
32 ....rFfd dfdfddGG Gdfddfdd ddddfffd dddddddd dd##CCcc
33 .....rFf fddfdddd ddfddfdd dWddfddd dddddddd dWYyCCcc
34 ....YFfd dfddfddd dfddddWW WdddGdff ffddfdGd #YycCCcc
35 ......rF fdfddfdd ddddGWdd dddddGdf fffdddd# YyccCCcd
36 ..####.Y Fddddddd ddGGdddd dddddddd d######Y yccCCccd
37 .#rFFYYy #FFffdfd dGddfddd dddddd## #ddddd#Y yccccccC
38 #rFFFccY Yy#FFfdf fddfdddd dddddddd ddddd#Yy ccccCCCc
39 rFFFFccc cYYy#FfF fdffdddf dddfdddd dddd#Yyc cccCcc##
40 FFFFFccc CdcYy#fF fdffdfdd dddfdddd ddf#Yycc ccCc##cc
41 FFFFcccC dcccYy#F Ffdfffdd fdddddfd dd#Yyccc CC##Cdcc
42 FFFFccCd cccccYy# fFffdfdd dfddddfd d#YycccC ##ccCdcc
43 FFFccCdc ccccccYy #dFfddfd ddddfddd d#YyccC# ccccCdcc
44 FFFccCdc ccccccYy #fFfdfdd fdddddfd #YyccC#c ccccCdcc
45 FFccCdcc cccccccY y#dfFdfd ddfdddd# YyccC#cc ccccCdcc
46 FccCdccc cccccCdc Yy#fdfdf dddddfd# YycC#ccc cccccCdc
47 cccCdccc ccccCdcc Yy#dfdfd dfdddf#Y ycC#cccc cccccCdc
48 ccCdcccc ccccCdcc cYy##dfd ddfdd#Yy cccccccc cccccCCC
49 cCdccccc cccCdccc ccYy#dfd dfddd#Yy cccccccc cCCCCCdc
50 Cdcccccc ccCdcccc cccY#### #####Yyc cccccccC Ccdddddd
51 dccccccc ccCdcccc cCcy#YYy yyr#Yycc cccccCCc ddcccCdc
52 cccCdccc cCdccccc cCcc#YWy yWr#cccc ccCCCddd cccccCdc
53 ccCdcccc Cdcccccc Cccc#yyr rrr#cccc cCccdccc cccccCdc
54 cCdccccc Cdcccccc Cccc#### ####cccC Cdddcccc cccccCdc
55 CdcccccC dccccccc CcccYy#d dd#Yycc# FrF#cccc cccccCdc
56 dcccccCc dccccccC ccccYy#d dd#Yyc#F rF#ccccc cccccCdc
57 ccccccCd cccccccC ccccYy#d dd#Yy#Fr F#ccCdcc ccccCdcc
58 ccccccCc cccccccC ccccYy#d ddd##FrF #ccCdccc ccccCdcc
59 cccccCdc cccccccC cccYy#dd ddd#FrF# ccCdcccc ccccCdcc
60 cccccCdc cccccccC cccYy#dd dd#FrF#c cCdccccc ccccCdcc
61 ccccCcdc cccccccc cccYy#dd d#FrF#yc Cdcccccc ccccCdcc
62 ccccCdcc cccccccc cccYy#dd #FrF#Yyc cccccccc ccccCdcc
63 ccccCdcc cccccccc ccYy#dd# FrF##Yyc cccccccc ccccCdcc
""")

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# the near eye, big and round as in her art: a dark rim, the gold shaded under the lid, a black pupil, the
# catchlight on its upper left (her staff's side), the gold brightest at the foot
EYE_N = P.stamp("""
..######..
.##ryyr##.
#ryWW#yyr#
#yyWW##yy#
#yYY###YY#
#YYY###YY#
#YYY###YY#
#YYYY#YYY#
.#YYWYYY#.
..######..
""")
# the far eye, foreshortened by the turn
EYE_F = P.stamp("""
.#####.
#rryyr#
#yW##y#
#yY##Y#
#YY##Y#
#YY##Y#
#YYY#Y#
.#YWY#.
..###..
""")
# eyes closed: the lid in fur with its sheen, the lash a line curving down in the middle, a lash at the outer end
EYE_N_CLOSED = P.stamp("""
..dddddd..
.dddffddd.
ddfffFffdd
dffffffffd
dfffffffdd
#ddffffdd#
.##dddd##.
...####...
dddddddddd
.dddddddd.
""")
EYE_F_CLOSED = P.stamp("""
.ddddd.
dffffdd
dfffffd
dffffdd
#dfffd#
.##d##.
..###..
ddddddd
.ddddd.
""")
# her nose: the leather's lit top, the dark nose itself
NOSE = P.stamp("""
.fFFf.
#ffff#
.#ff#.
..##..
""")
# the mouth: the line from the nose, splitting under the pads, the corners a pixel up for a small smile
MOUTH = P.stamp("""
....#...
....#...
.##f.##.
#.....f#
""")
# talking opens it: the upper lip, two fangs, the dark inside, the tongue
MOUTH_TALK = P.stamp("""
....#...
..##.##.
.#W###W#
.##eee##
..#eee#.
...###..
""")
POS = {"eye_n": (18, 14), "eye_f": (32, 15), "nose": (32, 26), "mouth": (30, 30)}


def compose(expr="neutral"):
    g = list(BASE)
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

# the approved, shipped hero portraits (export.py's list), for the side-by-side row
HEROES = [("lyra", "Lyra"), ("azrael", "Azrael"), ("rooker", "Rooker"), ("thump", "Thump"), ("vicas_e", "Vicas"),
          ("miss_tibbets", "Miss Tibbets")]


def sheet():
    """The review sheet: Slade, ours and the user's art at one size; the three expressions at 4x and 1x; her in the
    dialogue box at 1x (and 2x to read it); her beside the approved heroes at 2x and 1x; the measure and overlap
    numbers. Writes .snaps/art/portrait/sombra-portrait-hand.png (outside git)."""
    import importlib
    from PIL import Image, ImageDraw
    import measure
    import present
    import snes
    main()
    strip = os.path.join(OUT, "%s-portrait.png" % KEY)
    ims = images()
    f22, f16, f14 = present.font(22), present.font(16), present.font(14)
    sh = Image.new("RGB", (1500, 1700), present.BG)
    d = ImageDraw.Draw(sh)
    d.text((20, 12), "Sombra: drawn by hand on SF2's Slade (portrait-grammar section 10)", fill=present.INK, font=f22)
    d.text((20, 42), "Slade's head turn, near ear, high eye, muzzle running forward-right and collar; repainted from "
                     "the user's art: a warm-lit black cat, gold eyes, charcoal cowl, gold clasp, strap.",
           fill=present.DIM, font=f14)
    y = 72
    slade = present.base_images(BASE_SHEET, BASE_MIRROR)[0]
    sh.paste(P.preview(slade, 6), (20, y))
    sh.paste(P.preview(ims["neutral"], 6), (330, y))
    art = present.load_ref(ART, ("h", 384))
    sh.paste(art, (640, y))
    for x, lab in ((20, "base: SF2 Slade, neutral\n(SEGA, comparison only)"), (330, "Sombra, neutral (6x)"),
                   (640, "the user's art of her (read-only)")):
        d.multiline_text((x, y + 390), lab, fill=present.DIM, font=f14)
    x0 = 640 + art.width + 24
    d.text((x0, y), "expressions, 4x and 1x", fill=present.INK, font=f16)
    for i, e in enumerate(EXPRS):
        sh.paste(ims[e].resize((192, 256), Image.NEAREST), (x0 + (i % 2) * 200, y + 26 + (i // 2) * 290))
        d.text((x0 + (i % 2) * 200, y + 26 + (i // 2) * 290 + 258), e, fill=present.DIM, font=f14)
    for i, e in enumerate(EXPRS):
        sh.paste(ims[e], (x0 + 200 + i * 54, y + 26 + 290 + 60))
    d.text((x0 + 200, y + 26 + 290 + 130), "1x", fill=present.DIM, font=f14)
    y = 72 + 640
    d.text((20, y), "in the dialogue box: 1x (the game's 256x224 screen) and 2x", fill=present.INK, font=f16)
    scr = snes.dialogue(ims["neutral"], NAME, LINES)
    sh.paste(scr, (20, y + 26))
    talk = snes.dialogue(ims["talking"], NAME, LINES)
    sh.paste(talk, (290, y + 26))
    d.text((20, y + 254), "neutral, 1x", fill=present.DIM, font=f14)
    d.text((290, y + 254), "talking, 1x", fill=present.DIM, font=f14)
    sh.paste(scr.crop((0, 92, 256, 224)).resize((512, 264), Image.NEAREST), (580, y + 26))
    d.text((580, y + 294), "neutral, 2x (cropped to the box)", fill=present.DIM, font=f14)
    y += 330
    d.text((20, y), "beside the approved hero portraits (shipped versions): 2x, then 1x", fill=present.INK, font=f16)
    row = [(importlib.import_module(m).images()["neutral"], n) for m, n in HEROES] + [(ims["neutral"], NAME)]
    for i, (im, n) in enumerate(row):
        sh.paste(im.resize((96, 128), Image.NEAREST), (20 + i * 106, y + 26))
        d.text((20 + i * 106, y + 158), n, fill=present.DIM, font=f14)
        sh.paste(im, (20 + i * 52, y + 186))
    y += 270
    tab = measure.table(strip)[0]
    d.text((20, y), "measure.py (a check, not a target): ours, SF2's p10-p90, where ours sits", fill=present.INK,
           font=f16)
    for j, r in enumerate(tab):
        d.text((20, y + 24 + j * 18), "%-13s %8s   %-14s %s" % (r[0], r[1], r[2], r[-1]), fill=present.DIM, font=f14)
    ov = present.overlap_lines(strip, BASE_SHEET, BASE_MIRROR)
    for j, ln in enumerate(ov):
        d.text((640, y + 24 + j * 18), ln, fill=present.DIM, font=f14)
    sh = sh.crop((0, 0, 1500, y + 24 + max(len(tab), len(ov)) * 18 + 20))
    os.makedirs(present.SNAPS, exist_ok=True)
    out = os.path.join(present.SNAPS, "sombra-portrait-hand.png")
    sh.save(out)
    print(os.path.normpath(out), sh.size)


if __name__ == "__main__":
    if sys.argv[1:] == ["sheet"]:
        sheet()
    else:
        R.cli(globals())
