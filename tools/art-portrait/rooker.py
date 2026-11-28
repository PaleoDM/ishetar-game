"""Rooker's 48x64 portrait, pass 1 (kit.py). A reskin on the construction of SF2's Tyrin: a brim over
the brow, the eye line at rows 24-31, a long nose, and a beard filling the lower half. Everything that
makes Rooker is his own: the floppy star-strewn hat, long grey hair, wide staring eyes over dark bags,
the gaunt pale face, the long beard, the navy robe.

    python3 -I rooker.py            # writes out/rooker-portrait.png
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from kit import ARCH, ISH, Portrait, S, ellipse, eye_pair, mirror_x, poly, polyline  # noqa: E402

PAL = {
    "#": 0x000024,  # ink, navy-black
    "n": 0x242448,  # robe and hat darkest, backdrop
    "A": 0x244890,  # hat and robe
    "B": 0x486CB4,  # hat light
    "C": 0x6C90D8,  # hat rim light
    "Y": 0xFCD86C,  # gold stars
    "y": 0xB49024,  # star shade, nails
    "w": 0x6C6C90,  # hair dark, iris
    "v": 0xB4B4D8,  # hair mid
    "W": 0xFCFCFC,  # hair light, eye whites
    "S": 0xFCD8B4,  # pale skin light
    "s": 0xD8B4B4,  # pale skin mid
    "e": 0x906C90,  # eye bags, deep skin shadow
    "b": 0x48246C,  # backdrop violet
}
R = Portrait(
    "rooker", "Rooker", PAL, [(0, "b"), (20, "n")], "tyrin", False,
    refs=[("player's portrait (read-only)", os.path.join(ARCH, "Character Portraits", "Rooker Portrait.png"), ("h", 256)),
          ("64x64 reference at 4x", os.path.join(ISH, ".snaps", "art", "ref-rooker.png"), ("k", 4)),
          ("map sprite B at 4x (approved)", os.path.join(ISH, "tools", "art-map", "out", "rooker-map-B.png"), ("k", 4))],
    lines=["Fascinating. The ward isn't", "broken, it's been rewritten.", "Someone wanted us in here."],
)

# back hair: long and grey, hanging from under the hat to the frame's foot
R.add("hair", poly((4, 15), (43, 15), (46, 40), (47, 63), (0, 63), (1, 40)), ("W", "v", "w"), edge="#", rim=1, shade=2)
# robe at the shoulders
robe_l = poly((0, 50), (9, 47), (15, 63), (0, 63))
R.add("robe", robe_l | mirror_x(robe_l), ("B", "A", "n"), edge="#", rim=1, shade=2)
# the gaunt face
R.add("face", poly((12, 17), (35, 17), (37, 27), (36, 36), (31, 44), (24, 46), (17, 44), (12, 36), (10, 27)),
      ("S", "s", "e"), edge="#", rim=1, shade=2, far_frac=0.18)
# the long beard and the mustache
R.add("beard", poly((14, 39), (33, 39), (37, 47), (35, 56), (30, 63), (17, 63), (12, 56), (10, 47)),
      ("W", "v", "w"), edge="#", rim=1, shade=2)
R.add("mustache", poly((15, 37), (24, 35), (33, 37), (34, 41), (27, 40), (24, 41), (21, 40), (14, 41)),
      ("W", "v", "w"), edge="#", rim=1, shade=1)
# the hat: a floppy crown whose tip folds over to the right, and a wide drooping brim
R.add("hat", poly((7, 17), (12, 7), (19, 1), (26, -1), (35, -1), (42, 3), (46, 9), (47, 14), (41, 17)),
      ("C", "B", "A"), edge="#", rim=2, shade=2)
R.add("brim", poly((0, 23), (3, 17), (12, 14), (24, 13), (36, 14), (45, 17), (47, 22), (42, 23), (33, 20),
                   (24, 19), (15, 20), (5, 23)), ("C", "B", "A"), edge="#", rim=1, shade=2)
# hair strands (dark lines) and beard strands
for pts in (((5, 24), (4, 40), (3, 62)), ((8, 24), (8, 44), (6, 62)), ((40, 24), (42, 44), (44, 62)),
            ((43, 26), (45, 50)), ((2, 30), (1, 58))):
    R.line(polyline(*pts), "w", "hair")
for pts in (((18, 44), (17, 52), (19, 62)), ((22, 45), (22, 62)), ((26, 45), (27, 62)), ((30, 44), (32, 55), (29, 62))):
    R.line(polyline(*pts), "w", "beard")
R.line(polyline((20, 48), (20, 58)), "W", "beard")
R.line(polyline((10, 16), (16, 10), (24, 6), (34, 6)), "A", "hat")    # the crown's fold
# gold stars on the hat and the robe
STAR = S("""
.Y.
YYY
.y.
""")
for x, y in ((15, 8), (27, 3), (37, 9), (8, 18), (30, 15), (42, 19)):
    R.stamp(STAR, x, y)
for x, y in ((3, 56), (9, 60), (40, 55), (44, 61)):
    R.dots.append((x, y, "Y"))
# the brim's shadow across the brow
R.patch({21: [(13, "ssssssssssssssssssssss")], 22: [(12, "ssseeessssssssseeesss")]})
# eyes: wide and staring, pale grey irises, dark bags beneath
eL, eR, cL, cR = eye_pair("wide", 12, 26, 23, iris=("w", "v"), white="W", shade="v", lash="#", lower="e", crease="e")
R.stamp(eL[0], eL[1], eL[2], ["neutral", "talking"])
R.stamp(eR[0], eR[1], eR[2], ["neutral", "talking"])
R.stamp(cL[0], cL[1], cL[2], ["closed"])
R.stamp(cR[0], cR[1], cR[2], ["closed"])
BAGS = S("""
.eeeeee.
..eeee..
""")
R.stamp(BAGS, 13, 31)
R.stamp(BAGS, 27, 31)
BROWS = S("""
.www....wwww
www......www
""")
R.stamp(S("""
wwww....
....ww..
"""), 13, 22)
R.stamp(S("""
....wwww
..ww....
"""), 27, 22)
NOSE = S("""
.s.
.Se
.Se
.Se
.Se
SSe
sse
.ee
""")
R.stamp(NOSE, 23, 29)
# mouth inside the beard: a dark line under the mustache; talking opens it
R.stamp(S("""
.#####.
"""), 21, 42, ["neutral", "closed"])
R.stamp(S("""
.#####.
#e###e#
#ess#e#
.#####.
..###..
"""), 21, 41, ["talking"])

PORTRAIT = R

if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(R.ascii(sys.argv[1]))
    else:
        R.main()
