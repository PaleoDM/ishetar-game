"""Rooker's 48x64 dialogue portrait, pass 1 (hand-built, as Lyra): three expressions as palette-keyed grids.

    python3 -I rooker.py                 # writes out/rooker-portrait.png (neutral, talking, eyes closed)
    python3 -I rooker.py neutral         # ruled ASCII of one expression

A reskin (D-103) on the construction of Shining Force II's Tyrin, mirrored: a brim over the brow with the
eye line under it, a long nose down the middle, a beard filling the lower half. Everything that makes the
character is repainted; see README.md for the record. Rules: planning/design/portrait-grammar.md.

The grid is written by hand in short segments (the R() helper only joins them and checks the width), so
each row's parts can be read: backdrop | hair | face or beard | hair | backdrop or robe.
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

NAME = "Rooker"
KEY = "rooker"
BASE_SHEET, BASE_MIRROR = "tyrin", True
REFS = [
    ("player's portrait (read-only)", os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets",
                                                   "Character Portraits", "Rooker Portrait.png"), ("h", 256)),
    ("map sprite B at 4x (approved)", os.path.join(ISH, "tools", "art-map", "out", "rooker-map-B.png"), ("k", 4)),
]
LINES = ["Fascinating. The ward isn't", "broken, it's been rewritten.", "Someone wanted us in here."]

# 15 colours on the Genesis grid. Shared tones, as SF2 does: the hair greys are the skin's cool
# shadows ('b'), the eye bags and wrinkles ('n') and the irises; the hat's darkest blue is the robe's
# fold and the backdrop's lower band; white is the hair's sheen, the eye whites and the nose's highlight.
PAL = {
    "#": 0x000024,  # ink, a navy black: outline, lashes, pupils
    "r": 0x242448,  # hat underside, robe folds, backdrop low
    "R": 0x244890,  # hat shadow, robe
    "q": 0x486CB4,  # hat mid
    "Q": 0x6C90D8,  # hat light
    "Y": 0xFCD86C,  # gold stars
    "y": 0xB49048,  # star shade
    "W": 0xFCFCFC,  # hair sheen, eye whites, nose highlight
    "v": 0xB4B4D8,  # hair and beard light grey
    "b": 0x9090B4,  # hair grey, skin's cool shadow
    "n": 0x6C6C90,  # hair shadow, eye bags, wrinkles, iris
    "m": 0x48486C,  # hair's darkest: strand lines, hair edge
    "P": 0xFCD8B4,  # pale skin light (warm light, the shadows cool)
    "p": 0xD8B4B4,  # skin mid, a dusty pink
    "V": 0x48246C,  # backdrop violet
}
BACKDROP = P.backdrop([(0, "V"), (30, "r")])


def R(*parts):
    s = "".join(parts).replace(" ", "")
    if len(s) != 48:
        raise ValueError("row is %d wide: %r" % (len(s), s))
    return s


# ---- hand-drawn strands, one string per column from row 20 down ('|' marks a strand's end: a dark tick,
# then the next lock starts light). Left hair is lit: three locks with dark gaps (x5, x9). Right hair is the
# far side: two locks in b and n, gaps at x37 and x41.
HAIR = {
    2: "nnnmn|bvvWWvvvbbbbn|nvvvvvbbbbbn|bvvvvbbbbnn|nbbbnn",
    3: "nnmnb|vvWvvvvbbbbbn|bvvvvbbbbbnn|vvvvbbbnnn|bbnnnn",
    4: "nnmmn|bbvvvbbbbnnn|bvvvbbbbbbn|nbvvvbbbnnm|bbnnmm",
    5: "mmmmm|mnmmmmnmmmm|bmmmmnmmmmm|nmmmmbmmmm|nmmmmmmm",
    6: "nnmmb|vWWvvvvbbbbn|nbvvvvvbbbbn|vvvvbbbnnn|bbnnnn",
    7: "nnmmn|bvvvvvbbbbbnn|vvvvbbbbbnn|bvvvbbbnnm|bnnmmm",
    8: "nnmmm|nbbvvbbbbnnn|bbvvvbbbnnm|bbvvbbbnnm|bnnmmm",
    9: "mmmmm|mmnmmmmmmnmmm|mmmnmmmmbm|mmnmmmmmnm|mmmmmm",
    10: "nnmmm|nbbvbbbbnnnm|nbbvvbbbnnm|bbvbbbnnmm|bnnmmm",
    11: "nnmmm|mnbbbbbnnmmm|nbbbbbnnmmm|nbbbnnnmmm|bnmmmm",
    12: "nnmmm|mmnbbbnnmmmm|bbbnnmmmbb|nnmmbbbnnm|mbbnnnnn",
    13: "nnmnm|" + "m" * 31 + "|bvvbbnbnnn",
    14: "m" * 38 + "|vvbnbnnn",
    15: "m" * 39 + "|bvbnmmm",
    16: "m" * 42 + "|bnn",
    32: "m" * 43 + "|bn",
    33: "m" * 41 + "|vbnn",
    34: "m" * 39 + "|bvbnmm",
    35: "nnmnm|" + "m" * 33 + "|vbnbvnn",
    36: "nnmnm|" + "m" * 31 + "|bvbnbvbnn",
    37: "nnmnm|mmnmmmmnmmmm|mmnmmmbmmmn|mmnmmmmnm|mmmmmmmm",
    38: "nnmmn|bvvbbbbbnnnm|nbvbbbbbnnm|bvbbbbnnm|mmmmmmmm",
    39: "nnmmb|vbbbbbnnnmm|bvvbbbbnnmm|bbvbbbnnm|nmmmmmmmm",
    40: "nnmmn|bbbbnnnmnmm|nbbbbnnmmnm|bbbbnnmmm|mmmmmmmmm",
    41: "nnmmm|mmmmnmmmmmm|mmnmmmmmnmm|mmmmnmmmm|mmmmmmmmm",
    42: "nnmnb|vbbbbbnnnmm|nbvbbbbnnmm|bvbbbnnmm|nmmmmmmmm",
    43: "nnmbv|bbbbbnnnmmm|bbvbbbnnmmm|bbbbnnnmm|mmmmmmmmm",
    44: "nnmnb|bbbnnnmnmmm|nbbbnnnmmmm|bbbnnmmmm|mmmmmmmmm",
    45: "nnmmm|bnnmmmmnmmm|mbnnmmmmmmm|bnnmmmmmm|mmmmmmmmm",
}
# ---- the beard, one string per column from row 38 (the first five rows are under the moustache and
# unused): long lit streaks on the left and in the middle, darker strands to the right, a parting at x25
BEARD = {
    13: "nnnnn|mnbbbnnmmnbbbnnmmbbnnm|mmm", 14: "nnnnn|nbvvvbbbnnvvvbbbnnvvbb|nnn",
    15: "nnnnn|bvWvvvbbbnbvWvvbbbnvvb|nnn", 16: "nnnnn|nbvvbbbnnbvvvbbbnnbvbn|nnn",
    17: "nnnnn|nnbbnnmmnnbbbnmmnbbnmm|mmm", 18: "nnnnn|nvvWWvvvbbbnvvvvbbbnvb|nnn",
    19: "nnnnn|bvvvWvvbbbnnvWvvvbbbnv|nnn", 20: "nnnnn|nbbvvbbbnnmbbvvbbnnmbb|nnn",
    21: "nnnnn|mnnbbnnmmmnbbnnmmmnbnm|mmm", 22: "nnnnn|nvvWvvvbbbnnvWWvvbbbnv|nnn",
    23: "nnnnn|bvWWvvbbbnnbvvvvbbbnnv|nnn", 24: "nnnnn|nbvvvbbnnmnbvvbbbnnmbb|nnn",
    25: "nnnnn|mmnnmmmmnmmnnmmmnmmnmm|mmm", 26: "nnnnn|nbvvvbbbnnbvvWvbbbnnbv|nnn",
    27: "nnnnn|bvvWvbbbnnnbvvvbbbnnbb|nnn", 28: "nnnnn|nbbvbbbnnmmbbvbbbnnmbb|nnn",
    29: "nnnnn|mmnmmmnmmmmnmmnmmmnmmm|mmm", 30: "nnnnn|nbbvvbbnnmbbvvbbnnmbbn|nnn",
    31: "nnnnn|bbvbbbnnmmbbvbbbnnmbbn|nnn", 32: "nnnnn|nbbbbnnmmnbbbbnnmmnbnm|mmm",
    33: "nnnnn|mmnmmmmnmmmmnmmmmnmmmm|mmm", 34: "nnnnn|nbbbnnmmmbbbnnmmmbbnmm|mmm",
    35: "nnnnn|mnbnnmmmmnbnnmmmmnbmmm|mmm",
}
# the locks nearest the face and the whole far side sit in shadow: their light grey drops to grey
for _x in (7, 8, 10, 11, 12) + tuple(range(37, 46)):
    HAIR[_x] = HAIR[_x].replace("v", "b")
for _x, _s in list(HAIR.items()):
    assert len(_s.replace("|", "")) >= 44, ("hair", _x, len(_s.replace("|", "")))
for _x, _s in list(BEARD.items()):
    assert len(_s.replace("|", "")) >= 26, ("beard", _x, len(_s.replace("|", "")))
h, B = "h", "B"   # placeholders: hair and beard pixels take their column's tone

ROWS = [
    # hat crown (lit from the top-left, two diagonal creases) and the floppy tip folding over to the right
    R("........ ......#Q QqQqqqqq qqqRqRR# QQqqqqqq RR#....."),
    R("........ ......#Q qQqqqqqq qQRqqqRR #QQqqqqq qRR#...."),
    R("........ .....#QQ qQqqqqqq qQRqqqqR R#QQqqqq qqRR#..."),
    R("........ .....#Qq Qqqqqqqq QRqqqqqq RR#QQqqq qqqRR#.."),
    R("........ ....#QQq QqqqqqqQ Rqqqqqqq qRR#QQqq qqqqRR#."),
    R("........ ....#QqQ qqqqqqQR qqqqqqqQ RqRR#QQq qqqqRR#."),
    R("........ ...#QQqQ qqqqqqQR qqqqqqQR qqqRR#QQ qqqqRR#."),
    R("........ ...#QqQq qqqqqQRq qqqqqqQR qqqqRR#Q QqqqRR#."),
    R("........ ..#QQqQq qqqqQRqq qqqqqQRq qqqqqRR# QQqqRR#."),
    R("........ ..#QqQqq qqqQRqqq qqqqQRqq qqqqqqRR #QqqRR#."),
    R("........ .#QQqQqq qqQRqqqq qqqQRqqq qqqqqqRR R#QqRR#."),
    R("........ .#QqQqqq qQRqqqqq qqqQRqqq qqqqqRRR #.#QRR#."),
    R("........ #qQqRqRR qRRqRRRR qRRRqRRR RqRRRRRr #..#QR#."),
    # the brim: lit top surface, the rolled lip, the front edge, the underside where it droops
    R("....#qqQ QQqQQQQQ qQQQQQQq QQQqQqqq qQqqqqqq qRRR##.."),
    R("..#qqQqQ QqQQQqQQ QQqQQQqQ QqQqqQqq qqqRqqqR qqRRRR#."),
    R("#qqQqqQq QqQqQQqQ qQQqQqQq QqqqQqqq qRqqRqRq RRqRRRr#"),
    R("qqqQqqqQ qqqqQqqq qqQqqqqq qQqqqqqR qqRqRRqR RRRqRRrr"),
    R("RqQQQqQQ QQQQqQQQ QQQQqQQQ QQQqQQQq QqqqqqqR qqRqRRrr"),
    R("rRqqqqRq qqqqRqqq qqRqqqqq RqqqRqqR qRRqRRRR RRRrRrrr"),
    R("rrRrRRrR RRrRRrRR qRRRqRRR RqRRRRRr RRrrrRrr rRrrrrrr"),
    R("rRrrrRrr rrRrrr## ######## ######## ###rrrRr rrrRrrrr"),
    # the forehead in the brim's shadow; hair starts under the drooping sides
    R("rrRrrrrR rr####mn nmnnnnmn nnnnmnnn mnm####r rRrrrRrr"),
    R("rRrrrr## ##hhhhnb nbbnbbbn bbbbnbbn bnnhhhh# ###rrRrr"),
    R("rrR###hh hhhhhnbp bpppbppp bpppbppb bnbhhhhh hhh###rr"),
    R("###", h * 8, "#", "nbpPPPPpPPPPPPpPPPpppbpbn", "#", h * 7, "###"),
]
# rows 25-36: hair | the face, x12-36: sunken temples, cheekbones, hollow cheeks | hair
FACE_E = "bpPPPPPPPbpPPppbPPPPPppbn"
FACE = {25: "bbpPPPPPpPPPPPpPPPPppbbbn", 34: "bPPPPPPPppPPPpbpPPPPppbbn",
        35: "npPWPPpppbPPpbnbpPPpbbnbm", 36: "mbbpPPPppnPPPPpnpPPppbbnm"}
for y in range(25, 37):
    edge = "#" if y % 4 == 0 else "m"   # the lit hair's edge is its own darkest tone, with ink now and then
    ROWS.append(R(".", edge, h * 9, "#", FACE.get(y, FACE_E), "#", h * 8, "#."))
# rows 37-42: the jaw narrows; the moustache's two wings droop past the mouth
LOW = {37: "nbbpPppnppPPbnpnpPpbbnm", 38: "nbbbpnpppbnpnmppnpbbbnm",
       39: "nbpmbvWWvvbnbvvWvbbmbnm", 40: "nmvWWvvvbbnmnbvvWvvbbmn",
       41: "mvWvvbbnnmmmmmnnbvvbbnm", 42: "vvbbnmnbnmnbnmnbnmnbvbm",
       43: "mnnmnnbnmnnmnnmnbnnmnnm"}
for y in range(37, 50):
    edge = "#" if y % 4 == 0 else "m"
    left = "##" if y == 49 else "." + edge
    right = "##" if y == 49 else "#."
    ROWS.append(R(left, h * 10, "#", LOW.get(y, B * 23), "#", h * 9, right))
# rows 50-63: the robe's shoulders come in at the corners; long hair and the beard run to the frame's foot
ROWS += [
    R("Qq#", h * 9, "#", B * 23, "#", h * 8, "#qR"),
    R("qRq#", h * 8, "#", B * 23, "#", h * 7, "#qRR"),
    R("RqRq#", h * 7, "#", B * 23, "#", h * 6, "#qRRr"),
    R("RRrR#", h * 7, "#", B * 23, "#", h * 6, "#RRrR"),
    R("rRRRq#", h * 6, "#", B * 23, "#", h * 5, "#qRRrR"),
    R("RrRRR#", h * 6, "#", B * 23, "#", h * 5, "#RRrRr"),
    R("RRrRR#", h * 7, "#", B * 21, "#", h * 6, "#RrRRr"),
    R("rRRrR#", h * 7, "#", B * 21, "#", h * 6, "#RRrRR"),
    R("RRRrRR#", h * 7, "#", B * 19, "#", h * 6, "#RRrRRr"),
    R("RrRRRr#", h * 8, "#", B * 17, "#", h * 7, "#RRRrRR"),
    R("RRrRRRr#", h * 7, "#", B * 17, "#", h * 6, "#RRrRRRr"),
    R("rRRRrRR#", h * 8, "#", B * 15, "#", h * 7, "#RrRRRrR"),
    R("RRRrRRrR#", h * 7, "#", B * 15, "#", h * 6, "#RRrRRRrR"),
    R("RrRRRrRR#", h * 8, "#", B * 13, "#", h * 7, "#RRRrRRrR"),
]
assert len(ROWS) == 64, len(ROWS)
ROWS = P.fill_cols(ROWS, "h", HAIR, 20)
ROWS = P.fill_cols(ROWS, "B", BEARD, 38)
BASE = ROWS
assert len(BASE) == 64, len(BASE)

# ---------------------------------------------------------------- stamps ('.' keeps the base)
STAR = P.stamp("""
..Y..
YYYYy
.YYy.
.Y.y.
""")
STAR_S = P.stamp("""
.Y.
YYy
.y.
""")
STARS = [(STAR, 15, 4), (STAR_S, 26, 7), (STAR_S, 39, 3), (STAR_S, 33, 9), (STAR, 8, 14), (STAR_S, 33, 15),
         (STAR, 0, 58), (STAR, 42, 59)]
# brows: bushy grey, the inner ends raised (the startled stare), the outer ends low
BROW_L = P.stamp("""
....bvvWv
.bvvWvvbn
bvvbbnn..
nbn......
""")
BROW_R = P.stamp("""
vWvvb....
nbvvWvvb.
..nnbbvvb
......nbn
""")
# eyes: round and staring, white all round a small grey iris and pupil, sunk in a shadowed socket; the
# lower lid in grey, and heavy bags under it
EYE = P.stamp("""
.bnnnnnb.
.b#####b.
b#WWWWW#b
#WWbnbWW#
#WWn#nWW#
#vWbnbWv#
bnvWWWvnb
.bnnnnnb.
..nbbbn..
...bbb...
""")
# eyes closed: a heavy lid with a sheen dab, the lash a downward arc; the bags stay
EYE_CLOSED = P.stamp("""
.bnnnnnb.
.bpPPPpb.
bpPPWPPpb
pPPPPPPPp
#pPPPPPp#
.##pPp##.
b..###..b
.bnnnnnb.
..nbbbn..
...bbb...
""")
# a long thin nose: lit on the left, its shadow line on the right, a bulb at the tip, nostrils under it
NOSE = P.stamp("""
.pb..
.Pb..
.Pb..
.Pb..
.PPb.
.PPb.
.PPb.
.PPpb
.PPpb
pPPpb
PWPpb
PWPpn
pPPbn
bnpnm
""")
MOUTH = P.stamp("""
bm###mb
.npPpn.
""")
MOUTH_TALK = P.stamp("""
#######
#Wv#vW#
n#####n
.npPpn.
""")
# wrinkles: crow's feet at the outer corners
WRINKLES = [(12, 29, "n"), (12, 31, "n"), (36, 29, "n"), (36, 31, "n")]

POS = {"brow_l": (13, 23), "brow_r": (27, 23), "eye_l": (13, 26), "eye_r": (27, 26), "nose": (22, 25),
       "mouth": (21, 41)}


def compose(expr="neutral"):
    g = BASE
    for st, x, y in STARS:
        g = P.paste(g, st, x, y)
    g = P.paste(g, BROW_L, *POS["brow_l"])
    g = P.paste(g, BROW_R, *POS["brow_r"])
    if expr == "closed":
        g = P.paste(g, EYE_CLOSED, *POS["eye_l"])
        g = P.paste(g, EYE_CLOSED, *POS["eye_r"])
    else:
        g = P.paste(g, EYE, *POS["eye_l"])
        g = P.paste(g, EYE, *POS["eye_r"])
    for x, y, k in WRINKLES:
        g = P.patch(g, {y: [(x, k)]})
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
