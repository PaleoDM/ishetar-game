"""Ambrosia, pass 1, kept as a record (the PM sent it back; pass 2 is obj_ambrosia.py) (Chapter 3; D-420, D-444): the awakened Sun Tree at the heart of the Restful Lily's garden, a
standing map object 4 tiles wide and 5 tall (96x120), size C from the size pitch (.snaps/art/map/ambrosia-size-pitch.png).
He doesn't walk, so he is one still front view, like Pelor's statue and Melora's shrine, only bigger.

Drawn from the user's painting (tools/art-portrait/paintings/ambrosia.jpeg, read only): an old tree whose trunk is
a face, eyes half closed and glowing, a long nose, a quiet closed-mouth smile, the bark running down from the chin
like a beard; great gnarled boughs spreading left and right with moss on them and moss hanging; a crown of golden
leaves that glow, with sparkles of light in it; golden leaves drifting.

    python3 -I obj_ambrosia_pass1.py          ->  out/obj-ambrosia-pass1.png (its sheet is
                                                  ishetar/.snaps/art/map/ambrosia-pass1.png)
    python3 -I obj_ambrosia_pass1.py ascii    ->  the keyed grid

Every pixel is drawn by hand as keyed rows: the trunk, the face, the boughs and the roots as rows of keys; the crown
as four hand-drawn leaf clumps, placed one by one by hand in tiers from the top down, the lowest tiers in the next
tones down (the same drawings, darker keys); the sparkles and the hanging moss placed by hand. No generated shading.
The 1 px ink outline is added round the whole, as objects take. Nothing is exported to content/ or wired.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

OUT = os.path.join(HERE, "out")
SHEETS = os.path.join(GAME, ".snaps", "art", "map")
PAINTING = os.path.join(HERE, "..", "art-portrait", "paintings", "ambrosia.jpeg")
W, H = 96, 120

# 13 colours, ink included, read off the painting.
PAL = {
    "#": 0x000000,
    "W": 0xFFFCE0,  # the sparkles' white heart, the glow in his eyes
    "Y": 0xFFE070,  # glow: the brightest leaves, the sparkles' rays, his eyes, the light in his brow
    "y": 0xF0B838,  # leaves, lit
    "o": 0xD08A28,  # leaves
    "O": 0xA05A1C,  # leaves in shade
    "r": 0x5E2E12,  # the crown's deepest pockets
    "B": 0xD8C068,  # bark, lit: his face
    "b": 0xA89448,  # bark
    "k": 0x6E6028,  # bark in shade
    "K": 0x3C3416,  # the bark's deep furrows, the lines of his face
    "M": 0x88A838,  # moss, lit
    "m": 0x4E6A22,  # moss in shade
}

# ---------------------------------------------------------------- the crown: four leaf clumps, drawn by hand
CLUMPS = {
    "P": [
        "........yyy..yyy......",
        ".....yyyYyyyyyYyyy....",
        "...yyYYYyyyyyYYyyyo...",
        "..yyYYyyyyoyyyyyyyoo..",
        ".yyyyyyyyyyyyyyoyyyoo.",
        ".yyyoyyyyyyyyyyyyyooo.",
        "yyyyyyyyyyoyyyyyyoooOo",
        "yyyyyyyyyyyyyyyyooooOO",
        "oyyyyoyyyyyyyyyoooOooO",
        "oyyyyyyyyyyyoooooooOOO",
        "ooyyyyyyyooooooOoOOOOr",
        ".oooyyoooooooOOOOOOOr.",
        ".OoooooooOoooOOOOOOrr.",
        "..OOoooOOOOOOOOOrrrr..",
        "....OOOO..OOOOrrr.....",
    ],
    "Q": [
        ".....yyy.yy.....",
        "...yyYYyyyyyy...",
        "..yYYyyyyyyyyo..",
        ".yyYyyyoyyyyyoo.",
        ".yyyyyyyyyyyooo.",
        "yyyyyoyyyyyooooO",
        "yyyyyyyyyyoooOoO",
        "oyyyyyyyooooooOO",
        "ooyyyooooooOOOOr",
        ".oooooooOoOOOOr.",
        "..OOoooOOOOOrr..",
        "....OOOOOrrr....",
    ],
    "S": [
        "...yyy.yy...",
        ".yyYYyyyyy..",
        ".yYyyyyyyoo.",
        "yyyyyoyyyooO",
        "yyyyyyyyoooO",
        "oyyyyyoooOOO",
        "ooyyooooOOOr",
        ".OoooOOOOrr.",
        "...OOOrrr...",
    ],
    "T": [
        "..yyyy...",
        ".yYYyyyo.",
        "yyYyyyooO",
        "yyyyyoooO",
        "oyyyooOOO",
        ".ooOOOOr.",
        "..OOrrr..",
    ],
}
DARK = {"Y": "y", "y": "o", "o": "O", "O": "r", "r": "r"}   # the lower tiers: the same clumps, a tone down

# (clump, x, y, dark, flipped): placed by hand, painted in this order, each tier over the one above it.
CROWN_BACK = [
    ("Q", 23, 3, 0, 0), ("P", 37, 0, 0, 0), ("Q", 57, 3, 0, 1),                                   # A, the top
    ("S", 9, 13, 0, 0), ("P", 14, 7, 0, 0), ("P", 32, 6, 0, 1), ("P", 50, 6, 0, 0),
    ("Q", 70, 9, 0, 1), ("S", 81, 14, 0, 1),                                                      # B
    ("P", 1, 18, 0, 0), ("P", 19, 15, 0, 1), ("P", 37, 16, 0, 0), ("P", 55, 15, 0, 1),
    ("P", 73, 18, 0, 1),                                                                          # C
    ("Q", 1, 29, 0, 0), ("P", 11, 27, 1, 0), ("P", 29, 28, 0, 1), ("P", 47, 27, 1, 0),
    ("P", 64, 28, 0, 1), ("Q", 79, 29, 1, 1),                                                     # D
    ("P", 20, 39, 1, 0), ("P", 38, 38, 1, 1), ("P", 55, 39, 1, 0),                               # E, the underside
]
CROWN_FRONT = [                                       # over the boughs and the top of the trunk
    ("T", 2, 37, 1, 0), ("T", 85, 36, 1, 1),                                                      # the boughs' tips
    ("P", 27, 45, 1, 0), ("P", 47, 45, 1, 1),                                                     # hanging over his brow
]

# Sparkles: a big star (7x7) and a small one (3x3), placed by hand.
STAR = ["...Y...", "...Y...", "..YWY..", "YYWWWYY", "..YWY..", "...Y...", "...Y..."]
TWINKLE = [".Y.", "YWY", ".Y."]
SPARKLES = [(STAR, 28, 8), (STAR, 63, 14), (STAR, 14, 30), (STAR, 51, 33), (STAR, 80, 26),
            (TWINKLE, 45, 4), (TWINKLE, 8, 22), (TWINKLE, 27, 22), (TWINKLE, 73, 6), (TWINKLE, 88, 38),
            (TWINKLE, 36, 44), (TWINKLE, 63, 47), (TWINKLE, 6, 33), (TWINKLE, 45, 20), (TWINKLE, 70, 40)]

# ---------------------------------------------------------------- the boughs: (row, x0, keys)
BOUGHS = [
    # left, from its tip in the leaves down into the trunk: its underside (K, k) at each row's west end, its lit top
    # (B) at the east end, moss on its back
    (40, 5, "bb"), (41, 5, "bBb"), (42, 6, "bb"), (43, 6, "bBb"), (44, 6, "kbBBb"), (45, 6, "KkbbBBb"),
    (46, 6, "KKkbbbBBb"), (47, 7, "KkkbbbMMBb"), (48, 9, "KkkbbmMMBb"), (49, 10, "KkkbbbbbBBb"),
    (50, 11, "KkkkbbbbbBBb"), (51, 13, "KkkkbbbbbBBb"), (52, 14, "KKkkkbbbbbMBb"), (53, 15, "KKkkkbbbbmMMBb"),
    (54, 17, "KKkkkkbbbbbbBb"), (55, 18, "KKkkkkbbbbbbB"), (56, 19, "KKkkkkkbbbbb"), (57, 21, "KKKkkkkbbb"),
    (58, 22, "KKKkkkkbb"), (59, 23, "KKKkkkkb"), (60, 25, "KKKkkk"), (61, 26, "KKKkk"), (62, 27, "KKkk"),
    (63, 29, "Kk"), (64, 30, "K"),
    # right, the same way round: its lit top at each row's west end, its underside at the east end
    (40, 89, "bb"), (41, 88, "bBk"), (42, 87, "Bbk"), (43, 85, "BBbkK"), (44, 83, "bBBbbkK"),
    (45, 81, "bBBbbbkKK"), (46, 79, "bBMMbbkkK"), (47, 77, "bBBmMbbkkK"), (48, 75, "bBBbbbbbkkK"),
    (49, 73, "bBBbbbbbkkK"), (50, 71, "bBMMbbbbbkkK"), (51, 69, "bBBmMbbbbbkkK"), (52, 67, "bBBbbbbbbkkKK"),
    (53, 65, "bbBbbbbbbbkkKK"), (54, 65, "bbbbbbbbbkkKK"), (55, 65, "bbbbbbbkkKK"), (56, 65, "bbbbbbkkKK"),
    (57, 65, "bbbbbkkKK"), (58, 65, "bbbkkKK"), (59, 65, "bbkkKK"), (60, 65, "bkkKK"), (61, 65, "kKK"),
    (62, 65, "kK"), (63, 65, "K"),
]
# moss hanging from the boughs' undersides: (x, first row, length)
MOSS = [(8, 48, 4), (12, 51, 6), (13, 52, 3), (18, 56, 4), (24, 60, 5),
        (86, 48, 4), (80, 52, 6), (81, 52, 3), (74, 57, 4), (70, 60, 4)]

# ---------------------------------------------------------------- the trunk and his face, x 30-65 (j = x - 30)
FACE_X0 = 30
FACE = [  # rows 50-104
    ".kkbkbbBbbkbbBBbbbbkbbBbbkbbbkbkkKK.",  # 50
    ".kbbkbbBbbkbBBBbbBBbbbBbbkbbbbkbkKK.",
    ".kbbkbBbbbkbBBBbbBBbbbbBbkbbbbkbkKK.",
    ".kkbkbbBbbkbbBBbbbbkbbBbbkbbbkbkkKK.",
    ".kbbkbbBbbkbBBBbbBBbbbBbbkbbbbkbkKK.",
    ".kbbkbBbbbkbBBBbbBBbbbbBbkbbbbkbkKK.",  # 55
    ".kkbkbbBbbkbbBBbbbbkbbBbbkbbbkbkkKK.",
    ".kbbkbbBbbkbBBBbbBBbbbBbbkbbbbkbkKK.",
    ".kkbkbbBbbkbbBBbbbbkbbBbbkbbbkbkkKK.",
    ".kbbkbbBbbkbBBBbbBBbbbBbbkbbbbkbkKK.",
    ".kbbkbBBbbkbBBBBBYYBbbbBbbkbbbkbkKK.",  # 60
    ".kbbkbBbbbkbBBBBBYYBBbbbBbkbbbbkkKK.",
    ".kbbbkbbbbBBBBBBBYYBBbbbbBbbkbbbkKK.",
    ".kbbKKKKbbBBBBBBBBBBBBbbKKKKbbbbkKK.",
    ".kbbbbbKKbBBKKKBBBBKKKBBbKKbbbbbkKK.",
    ".kbbbbbbbbbbbbKKKKKKbbbbbbbbbbbkbKK.",  # 65
    ".kbbbbbBBBBBBBbbBBbbBBBBBBBbbbbbkKK.",
    ".kbbbbBBBBBBBBBbBBbBBBBBBBBBbbbbkKK.",
    "..kbbbbBBBBBBBbBBBbbBBBBBBbbbbbkkK..",
    "..kbbbkKKKKKKKkBBBbkKKKKKKKkbbbkkK..",
    "..kbbbkk#####kkBBBbkk#####kkbbbkkK..",  # 70
    "..kbbbk#YWWWY#kBBBbk#YWWWY#kbbbkkK..",
    "..kbbbbkKKKKKkbBBBbkbKKKKKkbbbbkkK..",
    "..kbbbbbkkkkkbbBBBbkbbkkkkkbbbbkkK..",
    "..kbbBBBBBBbbbbBBBbkbbbbbbbbbkbkkK..",
    ".MMbbBBBBBBBbbbBBBbkbbbbbbbbbkbkkK..",  # 75
    ".MMMbbBBBBBBbbbBBBbkbbbbbbbbbbkkkK..",
    ".mmMMbbBBBBbbbbBBBbkbbbbbbbbbbkkkK..",
    "..mmMbbbbbbbbbbBBBbKbbbbbbbbbkbkkK..",
    "..kmmbbbbbbbbbkBBBBbKbbbbbbbbkbkkK..",
    "..kmbbbbbbbbbKkBBBBbkKbbbbbbbkbkkK..",  # 80
    "..kbbbbbbbbbbKkBBBBbbkKbbbbbbkbkkK..",
    "..kbbbbbbbbbKkBBBBBbbbkKbbbbbbkkkK..",
    "..kbbbbbbbbbKkbKKbbbKKkKbbbbbbkkkK..",
    "..kbbbbbbbbKbbkkKKKKkkbbKbbbbbkkkK..",
    "..kbbbbbbbbKbbbbbkkbbbbbKbbbbbkkkK..",  # 85
    "..kbbbbbbbKbbbbbbkkbbbbbbKbbbbkkkK..",
    "..kbbbbbbbbK#bbbbbbbbbb#KbbbbbkkkkK.",
    "..kbbbbbbbbbb##########bbbbbbbkkkkK.",
    "..kbbkbbbbbbbbBBBBBBBBbbbbbkbbkkkkK.",
    "..kbbkbbbbbbbbbkkkkkkbbbbbbkbbkkkkK.",  # 90
    "..kKYkbbbbbbbBBBBBBBBBbbbbbkbbkkkkK.",
    "..kKYkbbkbbbbBBBBBBBBBbbbkbbkbkkkK..",
    "..kKYkbbkbbbbbBBBBBBBbbbbkbbkbkkkK..",
    "..kbKbbbkbbkbbbBBBBBbbkbbkbbkbkkkK..",
    "..kbbbbkbbbkbbbbbbbbbbkbbbkbbkkkkK..",  # 95
    "..kbbbbkbbbkbbkbbbbkbbkbbbkbbkkkkK..",
    "..kbbbbkbbkbbbkbbbbkbbbkbbkbbbkkkK..",
    ".kkbbbkbbbkbbbkbbbbkbbbkbbbkbbkkkKK.",
    ".kkbbbkbbbkbbkbbbbbbkbbkbbbkbbkkkKK.",
    ".kbbbkbbbkbbbkbbbbbbkbbbkbbbkbbkkKK.",  # 100
    ".kbbkbbbkbbbkbbbbbbbbkbbbkbbkbbkkKK.",
    "kbbbkbbbkbbkbbbbbbbbbkbbkbbbkbbbkkKK",
    "kbbkbbbkbbbkbbbbbbbbbbkbbkbbbkbbkkKK",
    "kbbkbbkbbbkbbbkbbbbkbbbkbbkbbbkbkkKK",  # 104
]
FACE_Y0 = 50

# ---------------------------------------------------------------- the roots, x 8-87 (rows 105-118)
ROOTS_X0 = 8
ROOTS = [
    ".....................kbbkbbbkbbbkbbbbbkbbbkbbbbkbbbkbbbkkKK....................",  # 105
    "...................kkbbkbbbkbbbkbbbbbbkbbbkbbbkbbbbkbbbkkKKK..................",
    ".................kkbbbkbbbbkbbbkbbbbbbkbbbbkbbbkbbbbkbbbbkkKK.................",
    "..............kkkbbbbkkbbbbkbbbkbbbbbbbkbbbkbbbbkbbbkbbbbbkkkKKK..............",
    "...........kkbMMbbbbkkbbbbkbbbbkbbbbbbbkbbbbkbbbbkbbbbkbbbbbbbkkKKK...........",
    "........kkbbMMMMbbkKbbbbbkbbbbkbbbbbbbbbkbbbbkbbbbkbbbbKkbbMMbbbbkkKK.........",  # 110
    "......kkbbMMmmbkKK.kbbbbkbbbbbkbbbbbbbbbkbbbbbkbbbbbkK.KkbbMMMbbbkkKK........",
    "....kkbbBbbbkkK....kbbbkbbbbbkbbbbbbbbbbbkbbbbbkbbbbK...KKkbbbmMbbbkkK.......",
    "...kbbBbbkkK......kbbbkKbbbbkbbbbbbbbbbbbkbbbbkKbbbbkK.....KkbbbbbbbbkK......",
    "..kbBbbkK........kbbbkK.kbbbkbbbbbbbbbbbbbkbbbK.kbbbbK.......KkkbbbbbkK.....",
    ".kbbbkK.........kbbbkK..kbbkbbbbkbbbbbbkbbbkbK..KkbbbbK.........KKkbbbkK....",  # 115
    ".kbkK..........kbbbbK...kbbkbbbkbbbbbbbkbbbkbK...KkbbbbK..........KKkkbK....",
    "..............kbbbbK....kbbbkbbkbbbbbbbbkbbkbbK...KkbbbbbK...........KKK....",
    "..............KKKKK.....KKkkkKKKKkkkkkKKKKkkKKK....KKKKKKK..................",  # 118
]
ROOTS_Y0 = 105

# golden leaves drifting below the crown: unoutlined single pixels, placed by hand
DRIFT = [(10, 72, "Y"), (16, 86, "y"), (84, 68, "Y"), (88, 82, "y"), (22, 98, "Y"), (76, 94, "Y")]


def blank():
    return [["."] * W for _ in range(H)]


def put(g, rows, x0, y0, remap=None, flip=False):
    for j, row in enumerate(rows):
        if flip:
            row = row[::-1]
        for i, c in enumerate(row):
            if c in ". ":
                continue
            x, y = x0 + i, y0 + j
            if not (0 <= x < W and 0 <= y < H):
                raise ValueError("pixel off the canvas at %d,%d" % (x, y))
            g[y][x] = remap.get(c, c) if remap else c


def crown(g, placements):
    for k, x, y, dark, flip in placements:
        put(g, CLUMPS[k], x, y, DARK if dark else None, bool(flip))


def outline(g):
    add = []
    for y in range(H):
        for x in range(W):
            if g[y][x] != ".":
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x + dx, y + dy
                if 0 <= a < W and 0 <= b < H and g[b][a] != ".":
                    add.append((x, y))
                    break
    for x, y in add:
        g[y][x] = "#"


def build():
    for name, rows in list(CLUMPS.items()) + [("FACE", FACE)]:
        w = len(rows[0])
        bad = [i for i, r in enumerate(rows) if len(r) != w]
        if bad:
            raise ValueError("%s: rows %s are not %d wide" % (name, bad, w))
    g = blank()
    crown(g, CROWN_BACK)
    put(g, FACE, FACE_X0, FACE_Y0)
    for y, x0, keys in BOUGHS:
        put(g, [keys], x0, y)
    for x, y0, n in MOSS:
        put(g, [["M"] if i == 0 else ["m"] for i in range(n)], x, y0)
    put(g, ROOTS, ROOTS_X0, ROOTS_Y0)
    crown(g, CROWN_FRONT)
    for st, x, y in SPARKLES:
        put(g, st, x, y)
    outline(g)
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
    "- his roots: the painting stops above them. Six roots gripping the lawn, moss on two, are mine.",
    "- the crown's whole shape: the painting crops it. A full round crown 4 tiles wide, in tiers of leaf",
    "  clumps, the lowest a tone darker, is mine.",
    "- two boughs rising from his shoulders into the crown, moss on them and hanging: the painting has more,",
    "  spreading wider; at 4 tiles the crown sits on two.",
    "- the light from the top left, as on the sprites (the painting lights his face from the glow above).",
    "- the face at 1x: the glowing eyes read; the nose and the smile read only as shading.",
    "- one glowing knot on his west side (the painting has several), and the glow in his brow.",
    "- six golden leaves drifting on the lawn: single pixels, part of the object, so they don't move.",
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
    os.makedirs(OUT, exist_ok=True)
    image(build()).save(os.path.join(OUT, "obj-ambrosia-pass1.png"))
    print("wrote", os.path.join(OUT, "obj-ambrosia-pass1.png"))


if __name__ == "__main__":
    if sys.argv[1:] == ["ascii"]:
        for i, r in enumerate(build()):
            print("%03d %s" % (i, r))
    else:
        main()
