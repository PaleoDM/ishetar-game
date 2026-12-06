"""Ambrosia, pass 2 (Chapter 3; D-420, D-444): the awakened Sun Tree at the heart of the Restful Lily's garden, a
standing map object 4 tiles wide and 5 tall (96x120), size C from the size pitch (.snaps/art/map/ambrosia-size-pitch.png).
He doesn't walk, so he is one still front view, like Pelor's statue and Melora's shrine, only bigger. Pass 1
(obj_ambrosia_pass1.py, kept as a record) was sent back: a round crown on two arms, a smooth face, a trunk like a
plank. Pass 2, to the PM's notes:

  1. the crown wider than tall and layered: six masses of leaves, spreading past the trunk on both sides, with gaps
     between them where the boughs and the light show through, as in the painting;
  2. five boughs spreading wide and up into the crown from the top of the trunk;
  3. an aged, gnarled face: a heavy brow ridge, deep furrows through the brow and the cheeks, crow's feet, deep-set
     glowing eyes, a long knotted nose, deep folds to a quiet smile, and the bark falling below the mouth like a
     beard;
  4. a trunk broader at the base, flaring into five roots.

Drawn from the user's painting (tools/art-portrait/paintings/ambrosia.jpeg, read only).

    python3 -I obj_ambrosia.py          ->  out/obj-ambrosia.png and .json, and
                                            ishetar/.snaps/art/map/ambrosia-passN.png (never overwrites), with
                                            pass 1 and pass 2 side by side and the painting
    python3 -I obj_ambrosia.py ascii    ->  the keyed grid, for checking by eye

Every pixel is drawn by hand as keyed rows: the boughs, the trunk's bark, the roots and every line of the face; the
crown as four hand-drawn leaf clumps (pass 1's), placed one by one by hand in six masses, each mass's lower clumps
in the next tones down (the same drawings, darker keys); the sparkles and the hanging moss placed by hand. No
generated shading. The 1 px ink outline is added round the whole, as objects take. Nothing is exported to content/
or wired.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import obj_ambrosia_pass1 as P1  # noqa: E402  (the clumps, the sparkles, the helpers; and pass 1 for the sheet)

OUT = os.path.join(HERE, "out")
SHEETS = os.path.join(GAME, ".snaps", "art", "map")
PAINTING = P1.PAINTING
W, H = 96, 120

# 14 colours, ink included: pass 1's 13 and a bark highlight for the brow ridge, the nose and the cheekbones.
PAL = dict(P1.PAL)
PAL["Z"] = 0xEEDC94  # bark, catching the light

CLUMPS, DARK, STAR, TWINKLE = P1.CLUMPS, P1.DARK, P1.STAR, P1.TWINKLE

# ---------------------------------------------------------------- the crown: six masses, placed by hand
# (clump, x, y, dark, flipped). The three upper masses are painted first, then the boughs into them, then the
# trunk, then the three lower masses in front, so each bough runs up between the masses into the leaves.
CROWN_BACK = [
    # the top, over the middle
    ("Q", 30, 4, 0, 0), ("P", 37, 0, 0, 0), ("Q", 53, 3, 0, 1),
    ("P", 27, 9, 0, 0), ("P", 46, 8, 0, 1), ("S", 60, 13, 1, 1), ("S", 25, 15, 1, 0),
    # the upper left
    ("Q", 8, 12, 0, 0), ("P", 17, 10, 0, 1), ("P", 4, 19, 1, 0), ("Q", 20, 21, 1, 1), ("S", 2, 26, 1, 0),
    # the upper right
    ("P", 57, 9, 0, 0), ("Q", 72, 11, 0, 1), ("Q", 60, 20, 1, 0), ("P", 70, 19, 1, 1), ("S", 82, 25, 1, 1),
]
CROWN_FRONT = [
    # the lower left, on the far-left and left boughs' ends
    ("Q", 1, 30, 0, 0), ("P", 9, 28, 0, 1), ("S", 20, 33, 0, 1), ("P", 1, 37, 1, 0), ("Q", 13, 40, 1, 1),
    # the middle, on the centre bough
    ("S", 42, 20, 0, 0), ("Q", 35, 24, 0, 0), ("Q", 47, 23, 0, 1), ("P", 37, 31, 1, 1),
    # the lower right, on the right and far-right boughs' ends
    ("P", 64, 28, 0, 0), ("Q", 78, 29, 0, 1), ("S", 66, 33, 0, 0), ("P", 73, 36, 1, 1), ("Q", 66, 40, 1, 0),
]
SPARKLES = [(STAR, 44, 5), (STAR, 14, 15), (STAR, 72, 13), (STAR, 6, 33), (STAR, 82, 31), (STAR, 46, 27),
            (TWINKLE, 32, 8), (TWINKLE, 60, 5), (TWINKLE, 26, 22), (TWINKLE, 62, 21), (TWINKLE, 18, 38),
            (TWINKLE, 39, 36), (TWINKLE, 56, 35), (TWINKLE, 76, 41), (TWINKLE, 88, 20), (TWINKLE, 4, 25)]

# ---------------------------------------------------------------- five boughs: (row, x0, keys)
BOUGHS = [
    # far left: its underside (K, k) at each row's west end, its lit top at the east end; moss on its back
    (41, 4, "bB"), (42, 3, "kbBBb"), (43, 3, "KkbbBBb"), (44, 4, "KkbbBBb"), (45, 5, "KkbbbBBb"),
    (46, 6, "KkkbbMMBb"), (47, 7, "KkkbbbMMBb"), (48, 9, "KkkbbbBBb"), (49, 10, "KKkkbbbBBb"),
    (50, 11, "KKkkbbbbBBb"), (51, 13, "KKkkbbbbMBb"), (52, 14, "KKkkkbbbbMMB"), (53, 16, "KKkkkbbbbbBBb"),
    (54, 17, "KKkkkkbbbbbBBb"), (55, 18, "KKkkkkbbbbbbBBb"), (56, 20, "KKkkkkkbbbbbBBb"),
    (57, 21, "KKKkkkkbbbbbbBb"), (58, 23, "KKKkkkkbbbbbbB"), (59, 25, "KKKkkkkbbbbb"), (60, 26, "KKKkkkkbbbb"),
    (61, 28, "KKKkkkkbb"), (62, 29, "KKKkkkk"), (63, 31, "KKkk"),
    # far right, the same way round: its lit top at each row's west end, its underside at the east end
    (41, 90, "Bb"), (42, 88, "bBBbk"), (43, 86, "bBBbbkK"), (44, 85, "bBBbbkK"), (45, 83, "bBBbbbkK"),
    (46, 81, "bBMMbbkkK"), (47, 79, "bBMMbbbkkK"), (48, 78, "bBBbbbkkK"), (49, 76, "bBBbbbkkKK"),
    (50, 74, "bBBbbbbkkKK"), (51, 72, "bBMbbbbkkKK"), (52, 70, "BMMbbbbkkkKK"), (53, 67, "bBBbbbbbkkkKK"),
    (54, 65, "bBBbbbbbkkkkKK"), (55, 63, "bBBbbbbbbkkkkKK"), (56, 61, "bBBbbbbbkkkkkKK"),
    (57, 60, "bBbbbbbbkkkkKKK"), (58, 59, "BbbbbbbkkkkKKK"), (59, 59, "bbbbbkkkkKKK"), (60, 59, "bbbbkkkkKKK"),
    (61, 59, "bbkkkkKKK"), (62, 60, "kkkkKKK"), (63, 61, "kkKK"),
    # left, steep, up into the upper-left mass: lit on its west edge, in shade on its east
    (28, 21, "Bb"), (29, 20, "BBbk"), (30, 20, "BBbbk"), (31, 21, "BBbbk"), (32, 21, "BBbbkK"), (33, 22, "BBbkK"),
    (34, 23, "BBbkK"), (35, 23, "BMMbkK"), (36, 24, "BBMbkK"), (37, 24, "BBbbkK"), (38, 25, "BBbbkK"),
    (39, 26, "BBbkK"), (40, 26, "BBbbkK"), (41, 27, "BBbbkK"), (42, 27, "BbbbkK"), (43, 27, "BBbbbkK"),
    (44, 28, "BBbbbkK"), (45, 28, "BBbKbkK"), (46, 29, "BBbbbkK"), (47, 29, "BBbbbkK"), (48, 30, "BBbbbkK"),
    (49, 30, "BbbbbkK"), (50, 31, "BBbbbkK"), (51, 31, "BBbbkkK"), (52, 32, "BBbbbkK"), (53, 32, "BBbbbbkK"),
    (54, 33, "BBbbbkK"), (55, 33, "BBbbbkK"), (56, 33, "BbbbbkK"), (57, 34, "bbbbkK"), (58, 35, "bbkK"),
    # right, steep, up into the upper-right mass
    (28, 73, "Bb"), (29, 72, "BBbk"), (30, 71, "BBbbk"), (31, 70, "BBbbk"), (32, 69, "BBbbkK"), (33, 69, "BBbkK"),
    (34, 68, "BBbkK"), (35, 67, "BMMbkK"), (36, 66, "BBMbkK"), (37, 66, "BBbbkK"), (38, 65, "BBbbkK"),
    (39, 65, "BbbkK"), (40, 64, "BBbbkK"), (41, 63, "BBbbkK"), (42, 63, "BbbbkK"), (43, 62, "BBbbbkK"),
    (44, 61, "BBbbbkK"), (45, 61, "BbbKbkK"), (46, 60, "BBbbbkK"), (47, 60, "BbbbbkK"), (48, 59, "BBbbbkK"),
    (49, 59, "BbbbbkK"), (50, 58, "BBbbbkK"), (51, 58, "BbbbkkK"), (52, 57, "BBbbbkK"), (53, 56, "BBbbbbkK"),
    (54, 56, "BbbbbkK"), (55, 56, "BbbbbkK"), (56, 56, "bbbbbkK"), (57, 56, "bbbbkK"), (58, 57, "bbkK"),
    # the centre, straight up behind the middle mass into the top
    (22, 45, "BBbk"), (23, 45, "BBbk"), (24, 44, "BBbbkK"),
    *[(r, 45, "BBbkK") for r in range(25, 32)],
    *[(r, 45, "BBbbkK") for r in range(32, 36)],
    *[(r, 44, "BBbbbkK") for r in range(36, 40)],
    *[(r, 44, k) for r, k in zip(range(40, 59), [
        "BBbbbbkK", "BBbbbbkK", "BBbbbbkK", "BBbbbbkK", "BBbbbbkK", "BBbbbbkK", "BZbbbbkK", "BBbKKbkK",
        "BBKbbKkK", "BBbKKbkK", "BMMbbbkK", "BBMbbbkK", "BBbbbbkK", "BZbbbbkK", "BBbbbkkK", "BBbbbbkK",
        "BbbbbbkK", "bBbbbbkK", "bbbbbbkK"])],
    (59, 45, "Bbbbkk"),
]
# moss hanging from the two outer boughs' undersides: (x, first row, length)
MOSS = [(5, 45, 4), (9, 49, 6), (10, 50, 3), (15, 53, 5), (21, 57, 4),
        (90, 44, 4), (86, 47, 6), (85, 47, 3), (79, 51, 5), (73, 55, 4)]

# ---------------------------------------------------------------- the trunk, x 31-64, rows 56-99: the bark first,
# then every line of the face laid over it
BARK = [  # four rows of vertical ridges, lit in the middle, in shade to the east; used in turn
    "kKbbkbBbbBBBBBBBBBBBBBBBBbbkbbkkKK",
    "kkbbkbbBbBBBBBBBBBBBBBBBbbbkbkkkKK",
    "kKbkbbBbbBBBBBBBBBBBBBBBbbkbbbkkKK",
    "kkbbkbBbBBBBBBBBBBBBBBBBBbbkbkkKKK",
]
TRUNK_Y0, TRUNK_Y1, TRUNK_X0 = 56, 100, 31

FACE = [  # (row, x, keys), laid over the bark in this order
    # the brow's glow
    (57, 47, "YY"), (58, 46, "BYYB"), (59, 47, "YY"),
    # deep furrows across the brow, two wavy lines, broken in the middle
    (60, 35, "KKKKk"), (61, 39, "kKKKK"), (61, 52, "KKKKk"), (60, 56, "kKKKK"),
    (63, 34, "KKk"), (62, 37, "kKKKKk"), (63, 43, "kK"), (63, 51, "Kk"), (62, 53, "kKKKKk"), (63, 59, "kKK"),
    # the heavy brow ridge, arched over each eye, lit along its top, deep shadow under it
    (64, 36, "BZZZBB"), (65, 34, "bZZZZZBBBb"), (66, 33, "bBBBBBBBBBBb"), (67, 33, "kbbbbbbbbbbbk"),
    (68, 33, "KKKKKKKKKKKKK"),
    (64, 54, "BBZZBb"), (65, 51, "bBBBZZZBBk"), (66, 50, "bBBBBBBBBBbk"), (67, 50, "kbbbbbbbbbbkk"),
    (68, 50, "KKKKKKKKKKKKK"),
    # the frown lines between the brows, and the nose's root
    *[(r, 46, "K") for r in range(61, 66)], *[(r, 49, "K") for r in range(61, 66)],
    (64, 47, "BB"), (65, 47, "BZ"),
    # the eyes, deep-set: ink lids, a glowing slit, the sockets dark round them
    (69, 34, "kkK#####Kkk"), (70, 34, "kK#YWWWY#Kk"), (71, 35, "kKKKKKKKk"),
    (69, 51, "kkK#####Kkk"), (70, 51, "kK#YWWWY#Kk"), (71, 52, "kKKKKKKKk"),
    # crow's feet
    (68, 32, "K"), (70, 32, "kK"), (71, 33, "K"), (72, 33, "K"), (68, 63, "K"), (70, 62, "Kk"), (71, 62, "K"),
    (72, 62, "K"),
    # the bags under the eyes
    (72, 36, "kkkkkkk"), (73, 37, "KKKKK"), (72, 53, "kkkkkkk"), (73, 54, "KKKKK"),
    # the cheekbones and the hollows under them
    (74, 35, "BZZBB"), (75, 35, "bBBBb"), (76, 36, "kkk"), (74, 55, "BBBb"), (75, 55, "bbbk"), (76, 57, "kkk"),
    # deep furrows down the cheeks
    (76, 34, "K"), (77, 34, "K"), (78, 35, "K"), (79, 35, "K"), (80, 35, "K"), (81, 36, "K"), (82, 36, "K"),
    (83, 36, "K"), (84, 37, "K"), (85, 37, "K"), (86, 37, "K"),
    (78, 38, "k"), (79, 38, "K"), (80, 38, "K"), (81, 39, "K"), (82, 39, "k"),
    (76, 61, "K"), (77, 61, "K"), (78, 60, "K"), (79, 60, "K"), (80, 60, "K"), (81, 59, "K"), (82, 59, "K"),
    (83, 59, "K"), (84, 58, "K"), (85, 58, "K"), (86, 58, "K"),
    (78, 57, "k"), (79, 57, "K"), (80, 57, "K"), (81, 56, "K"), (82, 56, "k"),
    # the long nose: a lit bridge, a knot, a broad tip, nostrils, its shadow
    *[(r, 46, "ZBbK") for r in range(66, 74)],
    (74, 45, "kZBbbK"), (75, 45, "kZBbbK"), (76, 46, "BBbK"),
    *[(r, 46, "ZBbK") for r in range(77, 80)],
    (80, 45, "kZZBbK"), (81, 44, "kBZZBbbK"), (82, 44, "KBBBBbbK"), (83, 44, "KKbBbbKK"), (84, 45, "KKKKKK"),
    # the deep folds from the nose down past the mouth
    (77, 43, "K"), (78, 42, "Kk"), (79, 42, "Kk"), (80, 41, "Kk"), (81, 41, "Kk"), (82, 40, "Kk"), (83, 40, "Kk"),
    *[(r, 39, "Kk") for r in range(84, 90)], (90, 40, "K"), (91, 40, "K"),
    (77, 52, "K"), (78, 52, "kK"), (79, 52, "kK"), (80, 53, "kK"), (81, 53, "kK"), (82, 54, "kK"), (83, 54, "kK"),
    *[(r, 55, "kK") for r in range(84, 90)], (90, 55, "K"), (91, 55, "K"),
    # the upper lip, the quiet smile, the lower lip
    (85, 47, "kk"), (86, 47, "kk"),
    (87, 42, "K"), (87, 53, "K"), (88, 43, "##"), (88, 51, "##"), (89, 45, "######"),
    (90, 45, "BZZZZB"), (91, 45, "kKKKKk"),
    # the beard: the bark falling from the chin in strands, to a point
    (92, 41, "kBBZZBBBBZZBBk"), (93, 40, "KbBZBBkBBkBBZBbK"), (94, 39, "KbBKBBkBZZkBBKBBbK"),
    (95, 38, "KkBbKBBkBZZBkBBKbBkK"), (96, 38, "KbBkKBbkBZZBkbBKkBbK"), (97, 38, "kbBkKBbkBBZBkbBKkBbk"),
    (98, 39, "bBkKBbKBZBBKbBKkBb"), (99, 39, "bBkKBbKBBZBKbBKkBb"), (100, 40, "BkKBbKBZBBKbBKkB"),
    (101, 40, "BkKBbKBBZBKbBKkB"), (102, 41, "kKBbKBZBBKbBKk"), (103, 42, "KBbKBBZBKbBK"), (104, 43, "BbKBZBKbBK"),
    (105, 44, "bKBBBKbK"), (106, 45, "KBZBKb"), (107, 46, "KBBK"),
    # moss on his west side; a burl on the east; a glowing knot in the bark
    (77, 31, "MM"), (78, 31, "MMm"), (79, 31, "mMm"), (80, 31, "mm"), (81, 31, "Mm"), (82, 31, "mM"), (83, 31, "m"),
    (84, 30, "k"), (85, 30, "k"), (86, 30, "k"), (87, 30, "k"),
    (70, 65, "k"), (71, 65, "kK"), (72, 65, "kK"), (73, 65, "kK"), (74, 65, "K"),
    (89, 33, "K"), (90, 33, "Y"), (91, 33, "Y"), (92, 33, "K"),
]

# ---------------------------------------------------------------- the base, flaring into five roots: (row, x0, x1, keys)
ROOTS = [
    (100, 30, 65, "kkbbkbbkbBbbkBbbBbbkbbBbkbbkbbkbkkKK"),
    (101, 30, 65, "kbbkbbkbbBbkbBbbBbbkbbBbbkbbkbbkkKKK"),
    (102, 29, 66, "kkbbkbbkbbBbkbBbbBbbkbbBbbkbbkbbkbkkKK"),
    (103, 28, 67, "kkbbkbbkbbBbbkbBbbBbbkbbBbbkbbkbbkbbkkKK"),
    (104, 27, 68, "kkbbbkbbkbbBbbkbBbbBbbkbbBbbkbbkbbkbbbkkKK"),
    (105, 25, 70, "kkbbkbbbkbbkbBbbkbBbbBbbkbbBbbkbbkbbkbbkbbkkKK"),
    (106, 23, 72, "MMkbbkbbbkbbkbBbbkbBbbBbbkbbBbbkbbkbbkbbkbbbkbkkKK"),
    (107, 21, 74, "mMMbbkbbbkbbbkbBbbkbBbbBbbkbbBbbkbbkbbkbbkbbbkbbbkkKKK"),
    (108, 18, 77, "kbbBMMkbbbkbbBbbkbbBbbkbBbbBbbkbbBbbkbbkbbbkbbkbbbkbbbkkKKKK"),
    (109, 15, 80, "kbbBBmMMbbbkbbbkbbBbbkbbBbbkbBbbBbbkbbBbbkbbkbbbkbbkbbbkbbbkbbkKKK"),
    (110, 12, 83, "kbbBBbbkbbbKkbbbkbbBbbkbbBbbkbBbbBbbkbbBbbkbbkbbbkbbkbbbkbbbKkbbbbkbbkKK"),
    (111, 9, 86, "kbbBBbbkbbbkbKKbbbbkbbBbbkbbBbbkbBbbBbbkbbBbbkbbkbbbkbbkbbbkbbKKbbkbbbbkbbkkKK"),
    (112, 7, 21, "kbBBbbkbbbkbkKK"),
    (112, 25, 70, "KkbbBbbkbbBbbkbBbbBbbkbbBbbkbbkbbbkbbkbbbkbbkK"),
    (112, 74, 88, "KkbbbkbbbkbbkKK"),
    (113, 5, 17, "kbBBbbkbbbkKK"),
    (113, 24, 33, "KbBbbbkbkK"),
    (113, 36, 59, "kbbBbbkbBbbBbbkbbBbbkbkK"),
    (113, 62, 71, "KbbbkbbkkK"),
    (113, 78, 90, "KkbbbkbbbkKKK"),
    (114, 4, 13, "kbBbbkbkKK"),
    (114, 23, 33, "KbBbbbkbbkK"),
    (114, 37, 58, "kbbBbkbBbbBbbkbbBbbkkK"),
    (114, 62, 72, "KbbbkbbbkkK"),
    (114, 82, 91, "KkbbbkbkKK"),
    (115, 3, 10, "kbBbbkKK"),
    (115, 22, 32, "KbBbbkbbbkK"),
    (115, 37, 58, "kbbBbkbBbbBbbkbbBbbkkK"),
    (115, 63, 73, "KbbbkbbbkkK"),
    (115, 85, 92, "KkbbbkKK"),
    (116, 2, 7, "kBbkKK"),
    (116, 22, 31, "KBbbkbbbkK"),
    (116, 38, 57, "kbBbkbBbbBbbkbbBbkkK"),
    (116, 64, 73, "KbbkbbbkkK"),
    (116, 88, 93, "KkbkKK"),
    (117, 2, 4, "kKK"),
    (117, 21, 31, "KbBbkbbbkkK"),
    (117, 38, 57, "kbBbkbBbbBbbkbbBbkkK"),
    (117, 64, 74, "KbbkbbbbkkK"),
    (117, 91, 93, "KkK"),
    (118, 21, 30, "KKkkkkkKKK"),
    (118, 39, 56, "KKkkkkkKKkkkkkkKKK"),
    (118, 65, 74, "KKkkkkkKKK"),
]

# motes of light in the gaps between the masses, and golden leaves drifting: unoutlined single pixels
DRIFT = [(31, 40, "W"), (65, 41, "Y"), (28, 46, "Y"), (66, 47, "W"), (12, 64, "Y"), (84, 62, "Y"), (18, 80, "y"),
         (80, 78, "Y"), (14, 96, "Y"), (82, 98, "y")]


def build():
    g = P1.blank()
    put = P1.put
    for k, x, y, dark, flip in CROWN_BACK:
        put(g, CLUMPS[k], x, y, DARK if dark else None, bool(flip))
    for y, x0, keys in BOUGHS:
        put(g, [keys], x0, y)
    for x, y0, n in MOSS:
        put(g, [["M"] if i == 0 else ["m"] for i in range(n)], x, y0)
    for i, y in enumerate(range(TRUNK_Y0, TRUNK_Y1)):
        put(g, [BARK[i % len(BARK)]], TRUNK_X0, y)
    for y, x0, x1, keys in ROOTS:
        if len(keys) != x1 - x0 + 1:
            raise ValueError("root row %d: %d keys for x %d-%d" % (y, len(keys), x0, x1))
        put(g, [keys], x0, y)
    for y, x0, keys in FACE:
        put(g, [keys], x0, y)
    for k, x, y, dark, flip in CROWN_FRONT:
        put(g, CLUMPS[k], x, y, DARK if dark else None, bool(flip))
    for st, x, y in SPARKLES:
        put(g, st, x, y)
    P1.outline(g)
    for x, y, c in DRIFT:
        if g[y][x] == ".":
            g[y][x] = c
    return ["".join(r) for r in g]


def image(rows, k=1):
    im = Image.new("RGBA", (W, H))
    px = im.load()
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                v = PAL[c]
                px[x, y] = ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255)
    return im.resize((W * k, H * k), Image.NEAREST) if k != 1 else im


def json_object(rows):
    used = sorted({c for r in rows for c in r} - {"."})
    return {"id": "ambrosia", "size": [W, H], "source": "tools/art-map/obj_ambrosia.py",
            "palette": {c: "#%06X" % PAL[c] for c in used}, "rows": rows}


GUESSES = [
    "Guesses (the painting doesn't show these):",
    "- his roots: the painting stops above them. Five roots flaring from a broad base, moss on them, are mine.",
    "- the crown's whole shape: the painting crops it. Six masses of leaf clumps, wider than tall, the lower",
    "  clumps of each a tone darker, with gaps where the boughs show, are mine.",
    "- five boughs (the painting shows more, smaller ones too); moss on them and hanging from the outer two.",
    "- the light from the top left, as on the sprites (the painting lights his face from the glow above).",
    "- one glowing knot on his west side (the painting has several), and the glow in his brow.",
    "- motes of light in the gaps and golden leaves drifting: single pixels, part of the object, so they don't move.",
    "- no shade on the lawn: the crown's shade (D-420) is the map's to draw, as a tile.",
]


def scene(obj):
    """Ambrosia on the game's grass, two tiles of lawn either side and one above, Lyra beside him."""
    from present_townsfolk import hero, tile
    t = 24
    cols, rows = W // t + 4, H // t + 1
    im = Image.new("RGBA", (cols * t, rows * t))
    for j in range(rows):
        for i in range(cols):
            im.alpha_composite(tile("grass", (i + j) % 2), (i * t, j * t))
    im.alpha_composite(obj, (2 * t, t))
    im.alpha_composite(hero("lyra")["down_a"], (t, rows * t - t))
    return im


def main():
    from present import BG, DIM, F, FM, INK
    rows = build()
    obj = image(rows)
    os.makedirs(OUT, exist_ok=True)
    obj.save(os.path.join(OUT, "obj-ambrosia.png"))
    with open(os.path.join(OUT, "obj-ambrosia.json"), "w") as f:
        json.dump(json_object(rows), f, indent=1)
    print("wrote", os.path.join(OUT, "obj-ambrosia.png"), "and .json")

    old = P1.image(P1.build())
    pad = 24
    k = 3
    paint = Image.open(PAINTING).convert("RGBA").resize((360, 360), Image.LANCZOS)
    big1, big2 = old.resize((W * k, H * k), Image.NEAREST), obj.resize((W * k, H * k), Image.NEAREST)
    fx0, fy0, fx1, fy1 = 29, 56, 67, 108                      # his face, at 6x
    face = obj.crop((fx0, fy0, fx1, fy1))
    face = face.resize((face.width * 6, face.height * 6), Image.NEAREST)
    sc1, sc2 = scene(old), scene(obj)
    sc2x = sc2.resize((sc2.width * 3, sc2.height * 3), Image.NEAREST)
    top1 = 84
    Wd = pad + paint.width + pad + big1.width + pad + big2.width + pad + face.width + pad
    top2 = top1 + max(big1.height, face.height, paint.height + 34 + sc1.height) + 52
    Ht = top2 + sc2x.height + pad
    out = Image.new("RGBA", (max(Wd, pad + sc2x.width + pad + 640), Ht), BG)
    d = ImageDraw.Draw(out)
    d.text((pad, 14), "Ambrosia, pass 2 (D-420, D-444): the awakened Sun Tree, a standing map object, 4 x 5 tiles "
           "(96 x 120)", font=F, fill=INK)
    d.text((pad, 42), "Pass 1 sent back: a round crown on two arms, a smooth face, a trunk like a plank. Pass 2: a "
           "wide layered crown, five boughs, an aged and gnarled face, a base flaring into roots. 14 colours.",
           font=FM, fill=DIM)
    x = pad
    for cap, im in (("the user's painting", paint), ("pass 1, 3x", big1), ("pass 2, 3x", big2),
                    ("pass 2: his face, 6x", face)):
        d.text((x, top1 - 20), cap, font=FM, fill=INK)
        out.alpha_composite(im, (x, top1))
        x += im.width + pad
    d.text((pad, top1 + paint.height + 14), "1x beside Lyra: pass 1, pass 2", font=FM, fill=INK)
    out.alpha_composite(sc1, (pad, top1 + paint.height + 34))
    out.alpha_composite(sc2, (pad + sc1.width + 12, top1 + paint.height + 34))
    d.text((pad, top2 - 20), "Pass 2 on the game's grass beside Lyra, 3x (about the phone's 2.6x)", font=FM, fill=INK)
    out.alpha_composite(sc2x, (pad, top2))
    gy = top2
    for line in GUESSES:
        d.text((pad + sc2x.width + pad, gy), line, font=FM, fill=INK if line.startswith("Guesses") else DIM)
        gy += 20
    os.makedirs(SHEETS, exist_ok=True)
    n = 2
    path = os.path.join(SHEETS, "ambrosia-pass%d.png" % n)
    while os.path.exists(path):
        n += 1
        path = os.path.join(SHEETS, "ambrosia-pass%d.png" % n)
    out.save(path)
    print("wrote", path, out.size)


if __name__ == "__main__":
    if sys.argv[1:] == ["ascii"]:
        for i, r in enumerate(build()):
            print("%03d %s" % (i, r))
    else:
        main()
