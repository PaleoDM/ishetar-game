"""The Old Maple's battle map (Phase 6, playtest note 42): the crown drawn as a canopy of red and orange autumn leaves.

    python3 -I maple.py          # prints each piece's colour count (tiles.build() adds them through battle.py)

Note 42: the first crown, a flat orange-red block, "got interpreted as a sheer cliff or rock face". The painting
(the original game's public/assets/maps/maple_tree.png, read for placement, colour and mood only, never sampled)
shows a canopy of single maple leaves massed in clusters: gold where the sun catches a cluster's top, through orange
and red to crimson underneath, with the cool dark of the shade under the crown showing in the gaps, and the trunk
and its limbs under the leaves. These pieces draw that:

- Leaves are hand-drawn stamps (a big, a middle and a small maple leaf), each lit on its own top-left edge.
- A cluster is a hand-made list of leaves, back to front, each with its own hand-picked tone: the cluster's top-left
  leaves catch the light, the ones under them sit in their shade.
- The crown's top (rows 0-1, `canopy`) and its middle (rows 2-3, `canopyShade`) are hashed variants: deep crimson
  inside the crown, a back layer of dark leaves that runs to the tile's edges (so any variant meets any other with
  nothing to line up), then lit clusters kept inside the tile, and in the middle band holes of shade with a limb in
  them.
- The crown's lower edge (row 4, the three cells that hang into row 5, and the bole) is one composed picture cut into
  cells: leaf sprays hanging over the shade under the crown, the limbs reaching out from the trunk, the trunk's
  strands, the roots. Each cell is its own tile, as the bole's eight were.

Drawn by hand (planning/design/portrait-grammar.md section 10, as it applies to tiles): every stamp is literal rows,
every leaf, cluster and limb sits at a hand-chosen coordinate with a hand-chosen tone. No rng, no scatter, no formula
shading. The tileset grammar holds (planning/design/tile-grammar.md): lit from the upper left, at most 15 colours a
tile. Terrain is unchanged: every piece keeps the kind, land effect and label of the cell it is drawn on.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import N, T  # noqa: E402
from coast import stamp_all, specks  # noqa: E402

# ================================================================ leaves
# L lit edge, B body, D shade side and stem. Tones map them onto the maple ramp (4 crimson .. 9 amber, P gold).
LEAVES = {
    "b": [  # a big leaf: five lobes, the top one tallest, a notch between each
        "...B...",
        ".B.B.B.",
        ".BBBBD.",
        "BBBBBBD",
        ".BBBBD.",
        "B.BBD.D",
        "...D...",
    ],
    "m": [  # a middle leaf
        "..B..",
        "B.B.B",
        "BBBBD",
        ".BBD.",
        "B.D.D",
    ],
    "s": [  # a small leaf
        ".B.",
        "BBD",
        ".D.",
    ],
    "t": [  # a leaf hanging on its stem (the sprays under the crown)
        ".D.",
        "B.B",
        "BBD",
        "BBD",
        ".D.",
    ],
}
# Leaves are flat colour, as the painting's: the light falls on whole leaves, not across one. D, two steps darker, is
# the leaf's lower-right edge and stem, so a leaf in front stands off the leaf behind it.
TONES = {  # tone -> (body, edge)
    0: ("5", "4"),
    1: ("6", "4"),
    2: ("7", "5"),
    3: ("8", "6"),
    4: ("9", "7"),
    5: ("9", "8"),   # the sunlit top of a cluster: amber with an orange edge (gold P only as a glint, placed by hand)
}


class Canvas:
    """A keyed canvas of any size ('.' transparent)."""

    def __init__(self, w, h, fill="."):
        self.w, self.h = w, h
        self.g = [[fill] * w for _ in range(h)]

    def set(self, x, y, c, clip=None):
        if 0 <= x < self.w and 0 <= y < self.h and c != ".":
            if clip is None or clip(x, y):
                self.g[y][x] = c

    def get(self, x, y):
        return self.g[y][x] if 0 <= x < self.w and 0 <= y < self.h else None

    def put(self, rows, x, y, clip=None):
        for dy, r in enumerate(rows):
            for dx, c in enumerate(r):
                self.set(x + dx, y + dy, c, clip)

    def cell(self, cx, cy):
        return T.of(["".join(self.g[cy * N + y][cx * N:(cx + 1) * N]) for y in range(N)])

    def rows(self):
        return ["".join(r) for r in self.g]


def leaf(cv, kind, x, y, tone, clip=None):
    body, edge = TONES[max(0, min(5, tone))]
    rows = [r.replace("B", body).replace("D", edge) for r in LEAVES[kind]]
    cv.put(rows, x, y, clip)


# A cluster: leaves back to front as (kind, dx, dy, tone); the top-left ones catch the light. About 13 x 11.
CLUSTERS = {
    "A": [("m", 7, 6, 1), ("m", 2, 6, 1), ("s", 10, 4, 2), ("b", 5, 3, 2), ("m", 0, 3, 3), ("b", 6, 0, 3),
          ("m", 2, 1, 4), ("s", 4, 0, 5), ("s", 1, 0, 4)],
    "B": [("m", 6, 5, 1), ("s", 1, 6, 1), ("b", 2, 3, 2), ("m", 8, 2, 3), ("m", 4, 0, 4), ("s", 1, 2, 4),
          ("s", 5, 1, 5)],
    "C": [("s", 6, 5, 1), ("m", 1, 4, 2), ("m", 5, 2, 3), ("m", 1, 0, 4), ("s", 3, 1, 5)],      # a small cluster
    "D": [("m", 10, 7, 1), ("m", 5, 7, 1), ("m", 0, 6, 2), ("b", 8, 3, 2), ("b", 3, 3, 3), ("m", 11, 1, 3),
          ("b", 5, 0, 4), ("m", 1, 2, 4), ("s", 7, 0, 5), ("s", 3, 2, 5)],                     # a wide one, 16 x 12
    # a mass, about 20 x 17: big leaves, crimson and red under it, orange round its body, amber on its top-left
    "M": [("b", 13, 10, 0), ("b", 7, 11, 1), ("m", 2, 11, 0), ("b", 14, 5, 1), ("b", 8, 6, 2), ("b", 2, 6, 2),
          ("b", 11, 1, 3), ("b", 5, 2, 3), ("m", 0, 3, 3), ("b", 7, 0, 4), ("m", 2, 0, 4), ("m", 15, 0, 2),
          ("s", 4, 1, 5), ("s", 9, 0, 5)],
    # a smaller mass, about 15 x 13
    "N": [("b", 8, 6, 0), ("m", 3, 8, 1), ("b", 9, 2, 2), ("b", 3, 4, 2), ("b", 5, 0, 3), ("m", 0, 1, 4),
          ("s", 3, 0, 5), ("s", 7, 0, 4)],
}


def cluster(cv, k, x, y, shift=0, clip=None):
    for (kind, dx, dy, tone) in CLUSTERS[k]:
        leaf(cv, kind, x + dx, y + dy, tone + shift, clip)


# ================================================================ the crown's top and middle (hashed variants)
# Every variant is drawn on the same back layer: dark leaves over the crimson inside of the crown, placed on the
# torus (a leaf that runs off one edge comes back on the other), so any variant meets any other without a line.
# The lit masses on top differ per variant and stay inside the tile.
BACK = [  # (kind, x, y, tone), wrapped
    ("b", 0, 0, 1), ("m", 7, 1, 2), ("b", 12, -1, 1), ("m", 19, 1, 2), ("s", 4, 5, 0), ("b", 8, 5, 1),
    ("m", 16, 5, 1), ("b", 20, 6, 2), ("m", 1, 8, 2), ("b", 12, 9, 2), ("m", 6, 11, 1), ("s", 18, 11, 0),
    ("b", 2, 14, 1), ("m", 9, 15, 2), ("b", 15, 14, 1), ("m", 21, 13, 1), ("m", 5, 19, 2), ("b", 11, 19, 1),
    ("m", 18, 18, 2), ("s", 23, 20, 1), ("s", 0, 21, 2), ("s", 15, 21, 2),
]
# the lit masses of each variant, (cluster, x, y, shift), back to front; each stays inside the tile
TOP = [  # four lit variants and two in shade, so the hash dapples the crown with light as the painting's is
    [("M", 2, 0, 0), ("C", 15, 15, -1)],
    [("N", 12, 8, -1), ("M", 0, 5, 0)],
    [("N", 9, 0, 0), ("N", 0, 10, 0)],
    [("C", 0, 1, -1), ("M", 4, 3, 0)],
    [("C", 2, 3, -2), ("N", 8, 9, -2), ("C", 15, 1, -1)],
    [("N", 0, 0, -2), ("C", 13, 12, -1), ("C", 3, 14, -2)],
]


def back_layer(base="4", shift=0):
    cv = Canvas(N, N, base)
    for (k, x, y, tone) in BACK:
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                leaf(cv, k, x + ox, y + oy, tone + shift)
    return cv


GLINTS = [[(10, 0), (5, 2)], [(8, 5), (3, 7)], [(14, 0), (8, 10)], [(11, 3), (6, 5)], [], []]


def canopy(v):
    """The crown's sunlit top (blocks walkers; the wisps fly through it, as in the original)."""
    cv = back_layer(shift=1)
    for (k, x, y, sh) in TOP[v]:
        cluster(cv, k, x, y, sh + 1)
    for (x, y) in GLINTS[v]:
        cv.set(x, y, "P")
    return T.of(cv.rows())


# The middle of the crown (rows 2-3): the same back layer, its masses a step deeper in shade, and holes where the
# shade under the crown shows through, a limb crossing each, as the painting has them round the trunk.
HOLES = {  # T, the cool shade under the crown
    "a": ["...TTTT....", ".TTTTTTTT..", "TTTTTTTTTTT", "TTTTTTTTTTT", ".TTTTTTTTT.", "..TTTTTT...", "....TT....."],
    "b": ["..TTTT...", ".TTTTTTT.", "TTTTTTTTT", "TTTTTTTT.", ".TTTTTT..", "..TTT...."],
    "c": [".TTT...", "TTTTTT.", "TTTTTTT", ".TTTTT.", "..TT..."],
}
# a limb across the shade, thin as the painting's, lit along its top (N), bark M, underside J
LIMBS = {
    "r": ["........NN", "......NNMJ", "....NNMJJ.", "..NNMJJ...", "NNMJJ.....", "MJJ......."],  # rising to the right
    "l": ["NN........", "JMNN......", ".JJMNN....", "...JJMNN..", ".....JJMNN", ".......JJM"],  # rising to the left
    "h": ["NNNNNNNNNN", "MMMMMMMMMM", "JJJJJJJJJJ"],                                     # level
}
SHADE = [  # (masses: cluster, x, y, shift), (holes: hole, x, y), (limbs: limb, x, y), (leaves over the rims)
    ([("N", 0, 0, -1), ("C", 15, 2, -1), ("C", 2, 13, -2), ("C", 14, 13, -1)], [("a", 8, 8)], [("r", 8, 9)],
     [("s", 8, 8, 1), ("m", 16, 13, 2), ("s", 11, 14, 0)]),
    ([("C", 11, 0, -1), ("M", 2, 7, -1)], [("b", 2, 2)], [], [("s", 8, 2, 1), ("s", 1, 6, 2)]),
    ([("N", 7, 2, -1), ("C", 1, 11, -2), ("C", 16, 0, -2)], [("c", 15, 12), ("c", 3, 2)], [],
     [("s", 18, 12, 1), ("s", 3, 5, 0)]),
    ([("M", 0, 7, -1), ("C", 2, 0, -2)], [("a", 12, 2)], [], [("s", 12, 2, 1), ("m", 20, 6, 1)]),
    ([("N", 3, 3, -1), ("C", 14, 10, -2), ("C", 9, 14, -1)], [], [], []),
    ([("C", 1, 1, -2), ("N", 8, 1, -1), ("C", 1, 12, -1)], [("b", 13, 14)], [],
     [("s", 13, 15, 1), ("s", 19, 18, 0)]),
]


def canopy_shade(v):
    """The crown's middle, deeper in shade, with holes and limbs (blocks walkers; the wisps fly through it)."""
    cv = back_layer()
    masses, holes, limbs, rims = SHADE[v]
    for (k, x, y, sh) in masses:
        cluster(cv, k, x, y, sh)
    for (k, x, y) in holes:
        cv.put(HOLES[k], x, y)
    for (k, x, y) in limbs:
        cv.put(LIMBS[k], x, y, clip=lambda xx, yy: cv.get(xx, yy) == "T")
    for (k, x, y, tone) in rims:
        leaf(cv, k, x, y, tone)
    return T.of(cv.rows())


# ================================================================ the crown's lower edge and the bole (composed)
# One picture 24 cells wide and three rows tall (the map's rows 3 to 5, 576 x 72 px). Cut from it: row 4 (x 0-9 and
# 14-23), the three cells that hang into row 5 (x 6, 16, 17) and the bole (x 10-13, rows 3-4). Row 3 outside the
# bole is the hashed middle band, so the picture's row 3 is drawn with the same back layer and masses for the bole's
# sides to meet it.
LW, LH = 24 * N, 3 * N
# where the crown's underside ends, every 8 px from x 0 (y in the picture; row 4 starts at 24): low on the left,
# lifting toward the trunk, dropping into the three hanging cells
UNDER = [
    38, 39, 40, 39, 38, 37, 38, 39, 40, 41, 39, 38, 37, 38, 39, 40, 38, 37,   # x 0-143 (cells 0-5)
    44, 50, 56, 52,                                                           # x 144-175: into the hanger (6, 5)
    40, 37, 35, 34, 33, 32, 30, 28,                                           # x 176-239 (cells 7-9)
    26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26,                           # x 240-335 (the bole)
    28, 31, 34, 36, 38, 40,                                                   # x 336-383 (cells 14-15)
    46, 52, 56, 58, 57, 54,                                                   # x 384-431: the hangers (16-17, 5)
    44, 40, 39, 40, 41, 40, 38, 39, 40, 41, 40, 39, 38, 39, 40, 39, 38, 39,   # x 432-575 (cells 18-23)
]
assert len(UNDER) == LW // 8
# the lit masses along the crown's last row of leaves, (cluster, x, y, shift), back to front
LOW_MASSES = [
    ("M", 2, 20, 0), ("D", 22, 26, -1), ("N", 44, 19, -1), ("M", 62, 22, 0), ("C", 84, 30, -1), ("N", 96, 20, -1),
    ("A", 112, 25, 0), ("D", 130, 30, -1), ("M", 146, 34, -1), ("N", 144, 48, -2), ("C", 152, 46, -1),
    ("C", 149, 58, -2), ("N", 170, 22, 0),
    ("C", 190, 24, -1), ("A", 200, 17, -1), ("C", 222, 14, -2),
    ("C", 338, 14, -2), ("A", 348, 18, -1), ("N", 366, 24, 0), ("D", 384, 30, -1), ("M", 400, 38, 0),
    ("M", 386, 47, -2), ("N", 410, 52, -2), ("C", 392, 46, -1), ("C", 398, 58, -2), ("C", 418, 60, -2),
    ("N", 416, 22, -1), ("M", 436, 21, 0), ("C", 458, 30, -1), ("D", 470, 22, -1),
    ("M", 494, 21, 0), ("C", 516, 29, -1), ("N", 530, 20, -1), ("A", 548, 25, 0), ("C", 563, 30, -1),
]
# leaf sprays hanging from the underside over the shade: (x, y top, number of leaves)
SPRAYS = [
    (6, 36, 2), (19, 38, 3), (33, 37, 2), (50, 38, 3), (71, 37, 2), (88, 39, 2), (104, 36, 3), (121, 38, 2),
    (137, 37, 2), (150, 52, 3), (162, 50, 2), (180, 38, 2), (196, 34, 2), (212, 31, 1),
    (342, 30, 1), (356, 34, 2), (372, 38, 2), (390, 48, 3), (404, 54, 2), (418, 52, 3), (428, 48, 2),
    (440, 41, 2), (455, 38, 3), (472, 39, 2), (489, 37, 3), (506, 40, 2), (522, 38, 2), (540, 39, 3),
    (556, 37, 2), (570, 38, 2),
]
# the two great limbs leaving the trunk under the crown, as runs of (x, y top, thickness) every 4 px, hand-placed
LIMB_W = [(244, 30, 6), (240, 31, 6), (236, 31, 6), (232, 32, 5), (228, 32, 5), (224, 33, 5), (220, 33, 5),
          (216, 34, 5), (212, 34, 4), (208, 35, 4), (204, 35, 4), (200, 36, 4), (196, 36, 3), (192, 37, 3),
          (188, 37, 3), (184, 38, 3), (180, 38, 2)]
LIMB_E = [(332, 28, 6), (336, 28, 6), (340, 29, 6), (344, 29, 5), (348, 30, 5), (352, 30, 5), (356, 31, 5),
          (360, 31, 4), (364, 32, 4), (368, 32, 4), (372, 33, 4), (376, 33, 3), (380, 34, 3), (384, 34, 3),
          (388, 35, 2), (392, 35, 2)]
BARK = "NMMLJ"  # a limb's section, top to bottom: lit, bark, bark, shade, underside


def limb_run(cv, runs):
    for (x, y, t) in runs:
        prof = BARK[:1] + BARK[1:-1][: max(0, t - 2)] + BARK[-1:] if t > 2 else ("NJ" if t == 2 else "M")
        for dx in range(4):
            for i, c in enumerate(prof):
                cv.set(x + dx, y + i, c)


def spray(cv, x, y, n):
    """A spray of leaves hanging on a dark stem: leaves left and right of it, the last one at the tip."""
    for i in range(n * 4 + 2):
        cv.set(x + 1, y + i, "4")
    for i in range(n):
        side = -2 if i % 2 == 0 else 2
        leaf(cv, "s", x + side, y + 1 + i * 4, 1 + (i % 2))
    leaf(cv, "t", x, y + n * 4, 2)


# a strand's section, west to east: outline, lit, body, shade, outline (the back strands sit a step deeper in shade)
FRONT = "JONMMMLLJ"
BACKS = "JNMMLLLJJ"
# each strand: (hand-placed centre x every few rows as (y, x), width, section). Picture y: row 3 is 0-23, row 4 is
# 24-47, row 5 is 48-71. The spring rises in the cleft between the roots at x 266-286 (cell 11).
# the trunk's silhouette, hand-placed spans (y, [(x west, x east), ...]) between which the bark fills: wide at the
# fork, waisted, flaring at the foot, split at row 5 round the cleft where the spring rises
SILHOUETTE = [
    (-2, [(246, 334)]), (6, [(256, 324)]), (14, [(263, 316)]), (22, [(266, 313)]), (30, [(264, 315)]),
    (38, [(258, 320)]), (46, [(246, 328)]), (50, [(240, 266), (286, 332)]), (58, [(228, 264), (288, 334)]),
    (66, [(220, 262), (290, 335)]), (72, [(216, 260), (292, 335)]),
]
# the strands over it: (hand-placed centre x every few rows as (y, x), width, section)
TRUNK = [
    ([(-2, 254), (6, 262), (14, 270), (22, 274), (30, 270), (38, 262), (46, 252), (52, 244), (60, 236), (68, 228), (72, 224)], 12, BACKS),
    ([(-2, 326), (6, 316), (14, 308), (22, 304), (30, 306), (38, 312), (46, 318), (52, 322), (60, 326), (68, 328), (72, 329)], 12, BACKS),
    ([(-2, 274), (8, 280), (16, 288), (24, 296), (32, 302), (40, 308), (46, 310), (52, 300), (60, 298), (68, 300), (72, 302)], 14, FRONT),
    ([(-2, 306), (8, 300), (16, 292), (24, 284), (32, 278), (40, 272), (46, 266), (52, 256), (60, 252), (68, 250), (72, 249)], 14, FRONT),
]
# how far the leaves come down over the trunk's top, every 8 px across the bole (x 240-335)
TRUNK_TOP = [9, 8, 6, 7, 5, 8, 6, 5, 7, 6, 8, 9]
MOSS_ON_TRUNK = [(258, 52, "c"), (259, 52, "d"), (260, 51, "d"), (318, 54, "c"), (319, 54, "d"), (320, 53, "e"),
                 (300, 30, "J"), (301, 30, "J"), (300, 31, "L"), (276, 22, "J"), (277, 23, "J")]


def strand(cv, pts, w, prof):
    """One strand of the trunk down its hand-placed centre line, its section stretched to the width."""
    for i in range(len(pts) - 1):
        (y0, x0), (y1, x1) = pts[i], pts[i + 1]
        for y in range(y0, y1):
            cx = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
            left = int(round(cx - w / 2))
            for j in range(w):
                k = prof[0] if j == 0 else prof[-1] if j == w - 1 else prof[1 + (j - 1) * (len(prof) - 2) // (w - 2)]
                cv.set(left + j, y, k)


# Where the crown overhangs ground (row 5 under row 4, and the ground under the hanging cells): the shade falls in a
# ragged band, cool dark at the top, the moss darkening into it. The same band is the moss's, the rock's and the
# grass's edge under the crown, so a composed cell and its plain neighbours meet. 24 wide, periodic.
SHADE_BAND = [
    "TTTTTTTTTTTTTTTTTTTTTTTT",
    "TTTTTTTTTTTTTTTTTTTTTTTT",
    "TaTTTaaTTTTaTTTaaTTTTaTT",
    "aaaTaaaaTaaaaTaaaaaTaaaa",
    "abaaaabaaaabaaaaabaaabaa",
    "bb.babb.bbab.bbab.bbbab.",
    ".b..b.b..b.b..b.b..b.b..",
]
CLEFT = [(44, 276, 278), (45, 275, 279), (46, 274, 280), (47, 273, 281), (48, 272, 282), (49, 271, 283),
         (50, 270, 284), (51, 269, 285), (52, 268, 285), (53, 268, 286), (54, 267, 286), (55, 267, 286),
         (56, 267, 286), (57, 267, 286), (58, 266, 287), (59, 266, 287), (60, 266, 287), (61, 266, 287),
         (62, 266, 287), (63, 266, 287), (64, 266, 287), (65, 266, 287)]
# the moss under the crown (row 5's composed cells): the banks' yellow-green, a tuft or two, darkening into the band
GROUND = "e"
WATERFALL = [  # the spring pouring from the cleft between the roots, white where it breaks, into the pool below
    "J3HI3HJ",
    "J3H3I3J",
    "33HI3H3",
    "3H33H33",
    "3I3H33H",
    "33H3I33",
    "3H33H3I",
    "3I3H33H",
    "33H3H33",
    "3H3I33H",
    "33H3H33",
    "3H33I3H",
    "H3IHI3H",
    "HIIIIIH",
]


def lower_crown():
    cv = Canvas(LW, LH, "T")
    # row 5's ground: moss under the shade band
    for x in range(LW):
        for y in range(48, LH):
            cv.set(x, y, GROUND)
        for i, r in enumerate(SHADE_BAND):
            cv.set(x, 48 + i, r[x % N])
    for (x, y) in [(150, 63), (170, 61), (396, 66), (410, 62), (425, 65), (230, 66), (322, 64)]:
        cv.put(["f.f", "efe", ".d."], x, y)
    # the crown's back layer down to its underside line, the same torus pattern as the hashed bands above
    under = lambda xx, yy: yy < UNDER[min(len(UNDER) - 1, xx // 8)]
    for ox in range(-N, LW + N, N):
        for oy in (-N, 0, N):
            for (k, x, y, tone) in BACK:
                leaf(cv, k, ox + x, oy + y, tone, clip=under)
    # the hashed middle band's look in row 3 (the bole's neighbours): its masses, a step into the shade
    for (k, x, y, sh) in [("N", 0, 0, -1), ("M", 30, 2, -1), ("N", 58, 0, -1), ("C", 80, 6, -1), ("M", 96, 1, -1),
                          ("N", 122, 3, -1), ("M", 146, 0, -1), ("N", 172, 2, -1), ("C", 198, 1, -1),
                          ("C", 352, 1, -1), ("N", 370, 0, -1), ("M", 392, 2, -1), ("N", 418, 0, -1),
                          ("M", 440, 3, -1), ("N", 468, 1, -1), ("M", 492, 0, -1), ("N", 520, 2, -1),
                          ("M", 544, 1, -1)]:
        cluster(cv, k, x, y, sh, clip=lambda xx, yy: yy < 24)
    limb_run(cv, LIMB_W)
    limb_run(cv, LIMB_E)
    # the trunk: four strands twisting round each other, the back two in shade, rising into the crown as limbs and
    # flaring at the foot into the roots that run down into row 5
    for i in range(len(SILHOUETTE) - 1):
        (y0, s0), (y1, s1) = SILHOUETTE[i], SILHOUETTE[i + 1]
        for y in range(y0, y1):
            spans = s0 if len(s0) == len(s1) else s1
            for (a0, b0), (a1, b1) in zip(spans, s1):
                t = (y - y0) / (y1 - y0)
                xa, xb = int(round(a0 + (a1 - a0) * t)), int(round(b0 + (b1 - b0) * t))
                for x in range(xa, xb + 1):
                    cv.set(x, y, "J" if x in (xa, xb) else "L")
    for (pts, w, prof) in TRUNK:
        strand(cv, pts, w, prof)
    for (x, y, k) in MOSS_ON_TRUNK:
        cv.set(x, y, k)
    # the cleft between the roots, narrow where it opens and widening down to the spring's pool (the pond below)
    for (y, x0, x1) in CLEFT:
        for x in range(x0, x1 + 1):
            cv.set(x, y, "J" if x in (x0, x1) else "U")
    cv.put(WATERFALL, 272, 52)
    for x in range(266, 288):
        cv.set(x, 66, "1" if x % 3 else "2")
        for y in range(67, LH):
            cv.set(x, y, "1")
    for (x, y) in [(268, 67), (269, 67), (283, 68), (284, 68), (276, 70), (271, 69)]:
        cv.set(x, y, "3")
    # the trunk's top vanishes into the leaves: the bole's first rows are all crown, as the cells above it are
    top = lambda xx, yy: yy < TRUNK_TOP[(xx - 240) // 8] if 240 <= xx < 336 else False
    for x in range(240, 336):
        for y in range(TRUNK_TOP[(x - 240) // 8]):
            cv.set(x, y, "4")
    for ox in range(240, 336, N):
        for (k, x, y, tone) in BACK:
            for oy in (-N, 0):
                leaf(cv, k, ox + x, oy + y, tone, clip=top)
    for (k, x, y, sh) in [("C", 240, 1, -1), ("N", 252, 0, -1), ("C", 268, 2, -1), ("C", 280, 0, 0), ("N", 292, 1, -1),
                          ("C", 308, 0, 0), ("C", 322, 2, -1), ("C", 236, 6, -1), ("C", 334, 5, -1), ("C", 262, 5, -2),
                          ("C", 314, 6, -2)]:
        cluster(cv, k, x, y, sh)
    for (x, y, n) in SPRAYS:
        spray(cv, x, y, n)
    for (k, x, y, sh) in LOW_MASSES:
        cluster(cv, k, x, y, sh)
    return cv


# ================================================================ the ground: lantern, stepping stones, banks, rocks
# The painting's lantern stands at (4, 11) at the head of a path of flat stones running down to the bottom-left
# corner; its banks are big warm stones in moss; the rocks under the crown's east side are boulders and bushes.
LANTERN = [  # an iron lantern on the ground, its glass glowing
    "....##....",
    "...#MJ#...",
    "..#MLLJ#..",
    ".#MLLLLJ#.",
    "#JJJJJJJJ#",
    "#L#PPPP#J#",
    "#M#PSSP#J#",
    "#M#PSSP#J#",
    "#M#PSP9#J#",
    "#L#P99P#J#",
    "#JJJJJJJJ#",
    ".#LLLJJJ#.",
    "..######..",
]
GLOW = [  # the lantern's warm light on the grass round it (f, then g nearest), placed by hand
    (6, 2, "f"), (13, 2, "f"), (4, 4, "f"), (15, 4, "f"), (3, 7, "f"), (16, 7, "f"), (3, 10, "f"), (16, 10, "f"),
    (4, 13, "f"), (15, 13, "f"), (6, 15, "f"), (13, 15, "f"), (9, 16, "f"), (5, 5, "g"), (14, 5, "g"), (5, 11, "g"),
    (14, 12, "g"), (8, 14, "g"), (11, 14, "g"), (2, 9, "f"), (17, 9, "f"),
]


MEADOW = str.maketrans("bcdef", "cdefg")  # the meadow's grass is the field's grass a step up the green ramp


def meadow_grass(seed, **kw):
    """The moss meadow under the maple: the tileset's grass drawn a step lighter and yellower, as the painting's floor
    is yellow-green moss, and the same moss as the banks' (so the banks read by their stones)."""
    import tiles as tl
    return T.of([r.translate(MEADOW) for r in tl.grass(seed, **kw).rows()])


def meadow_flowers(seed, kinds):
    import tiles as tl
    return T.of([r.translate(MEADOW) for r in tl.flowers(seed, kinds).rows()])


def lantern():
    """The lantern on the grass (open ground: it stands at the cell's back, so whoever stands there stands before it)."""
    t = meadow_grass(4)
    for (x, y, k) in GLOW:
        t.set(x, y, {"f": "g", "g": "S"}[k])
    t.stamp(LANTERN, 5, 2)
    for x in range(6, 14):  # its shadow on the grass
        t.set(x, 15, "d")
    return t


SLABS = {  # flat stepping stones, no ink (ground), lit along the top, a shadow under the front edge
    "w": [
        "...xxxxxxxxxxxw...",
        ".xxwwwwwwwwwwwwvv.",
        "xwwwwwvwwwwwwwvvvu",
        "wwwvvwwwwwwvvvvvuu",
        "wvvvvvvvvvvvvvuuuu",
        ".uvvvvvvvvvuuuuuu.",
        "...dddddddddddd...",
    ],
    "n": [
        "..xxxxxxxxxw..",
        ".xwwwwwwwwwwv.",
        "xwwwvwwwwwvvvu",
        "wvvvvvvvvvvuuu",
        ".uvvvvvvuuuuu.",
        "..dddddddddd..",
    ],
}
STONES = [[("w", 3, 9)], [("n", 2, 4), ("n", 9, 15)], [("w", 4, 6)]]


def stepping_stones(v):
    """Flat stones set in the grass, a path from the lantern down to the meadow's corner (open ground)."""
    t = meadow_grass(5 + v)
    for (k, x, y) in STONES[v]:
        t.stamp(SLABS[k], x, y)
    return t


BOULDER = {  # big warm stones, moss on their crowns, ink outline (they slow the walker: difficult)
    "big": [
        ".....########.....",
        "...##ddeeddww##...",
        "..#ddeeeddwwwvv#..",
        ".#deeddwwwwwvvvv#.",
        "#ddwwwwwwwvvvvvuu#",
        "#wwwwwwvvvvvvvuuu#",
        "#wwvvvvvvvvvvuuuu#",
        "#vvvvvvvvvuuuuuut#",
        ".#vvvvvuuuuuuuut#.",
        "..#uuuuuuuutttt#..",
        "...###uutttt###...",
        "......######......",
    ],
    "mid": [
        "...######...",
        ".##ddewwv##.",
        "#ddewwwvvvu#",
        "#wwwwvvvvuu#",
        "#wvvvvvuuut#",
        ".#vvuuuuut#.",
        "..##uuttt#..",
        "....####....",
    ],
    "pebble": [".####.", "#dwwv#", "#wvuu#", ".####."],
    "tuft": ["f.f", "efe", ".d."],
}
MOSS_LAYOUT = [
    [("big", 2, 3), ("pebble", 17, 16), ("tuft", 4, 18), ("tuft", 20, 4), ("tuft", 11, 20)],
    [("mid", 11, 1), ("big", 1, 11), ("tuft", 3, 3), ("tuft", 20, 15)],
    [("mid", 1, 2), ("big", 6, 10), ("pebble", 16, 3), ("tuft", 20, 21)],
]


def moss_rocks(v):
    """The pond's banks (difficult): a big moss-crowned stone or two in yellow-green moss."""
    t = T("e")
    for (x, y, k) in [(7, 1, "d"), (20, 6, "f"), (11, 7, "d"), (1, 12, "f"), (22, 17, "d"), (13, 22, "f"), (5, 21, "d")]:
        t.set(x, y, k)
    for (k, x, y) in MOSS_LAYOUT[v]:
        t.stamp(BOULDER[k], x, y)
    return t


BUSH = [  # a leafy bush in the shade, lit leaves on its top-left
    "..####...",
    ".#edd#.#.",
    "#eddcd#d#",
    "#ddccdcc#",
    "#dccbccb#",
    ".#cbbbb#.",
    "..#####..",
]


def maple_rocks(v):
    """The rocks under the crown's east side (blocked): big warm boulders and a bush, on dark moss."""
    t = T("c")
    for (x, y, k) in [(3, 2, "b"), (17, 4, "b"), (9, 20, "b"), (21, 21, "d"), (1, 18, "d")]:
        t.set(x, y, k)
    if v == 0:
        t.stamp(BUSH, 14, 1)
        t.stamp(BOULDER["big"], 1, 4)
        t.stamp(BOULDER["mid"], 11, 14)
    else:
        t.stamp(BOULDER["mid"], 12, 0)
        t.stamp(BUSH, 0, 1)
        t.stamp(BOULDER["big"], 5, 10)
    return t


def shade_edge():
    """The crown's shade on the ground just under it (an edge on the cells below the crown's lowest cells)."""
    t = T(".")
    for i, r in enumerate(SHADE_BAND):
        t.g[i] = list(r)
    return t


# ================================================================ the pond (Q-36, kept as it was drawn)
LILY = {
    "pad": [".cd.", "cdde", "dde.", ".dc."],
    "pad2": ["cd.", "dde", ".dc"],
    "bloom": [".W.", "WSW", ".d."],
    "ripple": ["2333", "1..."],
    "stone": ["kl", "jk"],
}


def pond(v):
    """The maple's pond: clear shallow water over a sandy bottom (difficult, cost 2: wadeable, as the original's
    grid has it). Lily pads, a bloom, the bottom's sand showing through in pale patches."""
    t = T("1")
    # the sandy bottom showing through (2), deeper hollows (0)
    patches = [(3, 4, 6), (14, 2, 5), (8, 13, 7), (17, 15, 5), (2, 19, 4)] if v == 0 else [(6, 2, 6), (15, 9, 5), (2, 12, 5), (11, 18, 7)]
    for (x, y, w) in patches:
        for dy, (a, b) in enumerate([(1, w - 1), (0, w), (1, w - 1)]):
            for xx in range(x + a, x + b):
                t.set(xx, y + dy, "2")
    for (x, y) in ([(20, 6), (21, 6), (10, 20), (11, 20)] if v == 0 else [(19, 19), (20, 19), (4, 7), (5, 7)]):
        t.set(x, y, "0")
    if v == 0:
        stamp_all(t, LILY, [("pad", 5, 8), ("bloom", 6, 7), ("pad2", 17, 3), ("ripple", 12, 10), ("pad2", 15, 19), ("ripple", 3, 16), ("stone", 21, 13)])
    else:
        stamp_all(t, LILY, [("pad2", 2, 3), ("ripple", 14, 4), ("pad", 16, 12), ("bloom", 17, 11), ("ripple", 7, 15), ("stone", 4, 20), ("pad2", 9, 8)])
    specks(t, [(8, 3, "3"), (19, 9, "3"), (4, 22, "3")] if v == 0 else [(12, 2, "3"), (22, 15, "3"), (2, 9, "3")])
    return t


def pond_shore(s):
    """Where the pond meets land: a lip of pale wet stones and moss on the water's side."""
    def f(i):
        stone = i % 7 in (1, 2, 3)
        return (["d", "q" if i % 7 == 2 else "p", "k", "2"] if stone else ["c", "d", "k", "2"])
    import tiles as tl
    return tl.side_rows(s, f)


# ---------------------------------------------------------------- the set
HEM_X = list(range(0, 10)) + list(range(14, 24))   # row 4's crown cells
HANG_X = [6, 16, 17]                                 # the crown cells that hang into row 5
ROOT_X = [9, 12, 13]                                 # row 5's root cells besides x 10 ("roots"); 11 is the spring
HEM_IDS = ["mapleHem%02d" % x for x in HEM_X]
HANG_IDS = ["mapleHang%02d" % x for x in HANG_X]
ROOT_IDS = ["mapleRoots%02d" % x for x in ROOT_X]
OVERHANG = HEM_IDS + HANG_IDS  # a cell under one of these is in the crown's shade
POND_SIDE = ["pond", "spring", "roots"] + ROOT_IDS
BOLE_IDS = [["mapleBole%d%d" % (cx, cy) for cx in range(4)] for cy in range(2)]
CROWN_IDS = ["canopy", "canopyShade"] + HEM_IDS + HANG_IDS + [i for r in BOLE_IDS for i in r]


def build():
    S = {}
    S["canopy"] = {"variants": [canopy(v) for v in range(len(TOP))],
                   "note": "the Old Maple's crown, its sunlit top: maple leaves massed in lit clusters (walkers can't enter; the wisps fly through it)"}
    S["canopyShade"] = {"variants": [canopy_shade(v) for v in range(len(SHADE))],
                        "note": "the Old Maple's crown, its middle: deeper in shade, holes with limbs in them (walkers can't enter)"}
    lc = lower_crown()
    for x, tid in zip(HEM_X, HEM_IDS):
        S[tid] = {"variants": [lc.cell(x, 1)], "note": "the Old Maple's crown, its lower edge at x %d: leaf sprays over the shade" % x}
    for x, tid in zip(HANG_X, HANG_IDS):
        S[tid] = {"variants": [lc.cell(x, 2)], "note": "the Old Maple's crown hanging into row 5 at x %d" % x}
    for cy in range(2):
        for cx in range(4):
            S[BOLE_IDS[cy][cx]] = {"variants": [lc.cell(10 + cx, cy)],
                                   "note": "the Old Maple's trunk, cell %d,%d of 4x2: twisting strands under the crown" % (cx, cy)}
    S["roots"] = {"variants": [lc.cell(10, 2)], "note": "the Old Maple's roots at x 10, from the trunk's foot (blocked)"}
    for x, tid in zip(ROOT_X, ROOT_IDS):
        S[tid] = {"variants": [lc.cell(x, 2)], "note": "the Old Maple's roots at x %d, from the trunk's foot (blocked)" % x}
    S["spring"] = {"variants": [lc.cell(11, 2)], "note": "the spring falling from the cleft between the maple's roots (blocked)"}
    S["pond"] = {"variants": [pond(0), pond(1)],
                 "edges": [{"side": d, "whenNot": POND_SIDE, "rows": pond_shore(d).rows()} for d in "nesw"],
                 "note": "the maple's pond: clear shallow water over sand, lily pads (difficult: wadeable, cost 2)"}
    shade = [{"side": "n", "when": OVERHANG, "rows": shade_edge().rows()}]
    S["mossRocks"] = {"variants": [moss_rocks(v) for v in range(len(MOSS_LAYOUT))], "edges": shade,
                      "note": "the pond's banks: big moss-crowned stones in yellow-green moss (difficult); the crown's shade under it"}
    S["mapleRocks"] = {"variants": [maple_rocks(0), maple_rocks(1)], "edges": shade,
                       "note": "the Old Maple's rocks: big warm boulders and a bush on dark moss (blocked)"}
    S["mapleLantern"] = {"variants": [lantern()], "edges": shade,
                         "note": "the Old Maple's lantern, glowing on the grass (open ground, as the painting's)"}
    S["mapleStones"] = {"variants": [stepping_stones(v) for v in range(len(STONES))],
                        "note": "flat stepping stones set in the grass (open ground)"}
    S["mapleMeadow"] = {"variants": [meadow_grass(1), meadow_grass(2), meadow_grass(3, patch=True)], "edges": shade,
                        "note": "the moss meadow under the maple: the grass a step yellower, as the painting's floor (open)"}
    S["mapleFlowers"] = {"variants": [meadow_flowers(21, ["white", "yellow"]), meadow_flowers(22, ["pink", "white", "violet"])],
                         "edges": shade, "note": "the moss meadow with flowers (open)"}
    return S


if __name__ == "__main__":
    import tiles as tl
    for k, d in build().items():
        print("%-14s %s" % (k, [tl.stats(v) for v in d["variants"]]))
