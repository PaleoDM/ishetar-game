"""Vicas's attack-scene sprite (96x96), a reskin (D-103) on Shining Force II's Gerhalt, wolfman row.
Grammar: planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I vicas.py                    # writes out/vicas-battle.png (idle, attack)
    python3 -I vicas.py idle 40 20 70 60   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402

OUT = os.path.join(HERE, "out")

# 12 colours, ink included, on the Mega Drive's 8 levels, after his map-sprite draft. Shared tones: the
# pale 'c' is his throat, snout tip and claws; 'W' and 'w' are the bandages and the rope; 'l' the satchel.
PAL = {
    "#": 0x000000,  # ink
    "c": 0xCCEE88,  # pale throat scales, snout tip, claws
    "G": 0x88CC44,  # scales light
    "g": 0x448822,  # scales
    "v": 0x224422,  # scales shadow, the crest
    "o": 0xEE8822,  # eye
    "q": 0xAAAA66,  # robe light
    "R": 0x888844,  # robe, olive
    "r": 0x444422,  # robe dark
    "W": 0xEEEEAA,  # bandage and rope light
    "w": 0xAA8844,  # bandage and rope shade
    "l": 0x664422,  # satchel and strap leather
}

BASE_KEYS = {
    "#000000": "#",
    "#212442": "t", "#6B6D8C": "T", "#B5B6D6": "U",                     # trousers, claws
    "#006D21": "n", "#6BDB8C": "N",                                     # bandana, ankle wraps
    "#4A2408": "1", "#6B2408": "2", "#6B4908": "3", "#B56D10": "4", "#B59252": "5", "#FFB65A": "6",  # fur
    "#FFFFFF": "0",                                                     # the shared white
}
BASE_FRAMES = {"idle": ("gerhalt", 0), "attack": ("gerhalt", 3)}
BASE_AT = {"idle": (40, 21), "attack": (20, 29)}
SETTLED = {}


def P(ox, oy, *pts):
    return B.poly_pts([(x + ox, y + oy) for x, y in pts])


# The dragon head from behind, turned left (patch 29 x 16): the scaled skull lit on the left, the snout
# reaching well past it with a nostril, a mouth line and the pale jaw, the orange eye under a brow ridge.
# The horns and the neck crest are drawn by head(). Drawn new.
HEAD = """
.............######..........
...........##GGGGgg##........
..........#GGGGGgggggv#......
.........#GGGGgggggggvv#.....
........#G###ggggggggvvvv#...
......###Go#Gggggggggvvvv#...
....##GGGGG#ggggggggvvvvv#...
..##GGGGGGGGgggggggvvvvvv#...
.#G#GGGGGGGgggggggvvvvvv#....
#GGGGGGGGGggggggvvvvvvv#.....
#c#######ggggggvvvvvvvv#.....
.#cccccc#gggggvvvvvvvvv#.....
..######ccgggvvvvvvvvv#......
........#ccggvvvvvvvv#.......
.........#ccgvvvvvv##........
..........########...........
"""


def horn(x0, y0, x1, y1, w0=2):
    """A tapered horn from its root to its tip, lit on its upper side ('W'), ivory shade ('w')."""
    part = B.new()
    pts = B.line_pts(x0, y0, x1, y1)
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        w = max(0, round(w0 * (1 - i / n)))
        for d in range(-w, w + 1):
            if B.inside(x, y + d):
                part[y + d][x] = "W" if d < 0 or w == 0 else "w"
    return part


def head(g, x, y):
    """Vicas's head at patch origin (x, y): two horns swept back behind the skull, the skull and snout,
    and a crest of spikes down the back of the neck."""
    B.layer(g, horn(x + 17, y + 2, x + 24, y - 6, 2))
    B.layer(g, horn(x + 20, y + 3, x + 29, y - 4, 2))
    spikes = B.new()
    for sx, sy, ln in ((x + 25, y + 4, 4), (x + 25, y + 8, 4), (x + 24, y + 12, 3)):
        for i in range(ln):
            for d in range(-(ln - i) // 2, (ln - i) // 2 + 1):
                if B.inside(sx + i, sy + d):
                    spikes[sy + d][sx + i] = "v" if d >= 0 else "G"
    B.layer(g, spikes)
    return B.paste(g, HEAD, x, y)


SATCHEL = """
.#####.
#wWWWw#
#lwwwl#
#llllr#
#lllrr#
.#####.
"""


def h(x, y):
    return (x * 73856093 ^ y * 19349663) & 0xFFFF


def shaded(g, pts, k, lit, dark, base_dark=None):
    """Flat-fill a region, then light it: the left edge lit, a dithered shadow on the right third."""
    B.flat(g, pts, k)
    rows = {}
    for x, y in pts:
        if g[y][x] == k:
            rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        lo, hi = min(xs), max(xs)
        w = max(1, hi - lo)
        for x in xs:
            u = (x - lo) / w
            if x <= lo + 1:
                g[y][x] = lit
            elif x >= hi - 1 or (u > 0.62 and (x + y) % 2 == 0):
                g[y][x] = dark
    return g


def robe(g, pts, folds):
    shaded(g, pts, "R", "q", "r")
    for (xa, ya), (xb, yb) in folds:
        for x, y in B.line_pts(xa, ya, xb, yb):
            if (x, y) in pts and g[y][x] in "Rqr":
                g[y][x] = "r"
                if g[y][x - 1] == "R":
                    g[y][x - 1] = "q"
    return g


def scales(g, pts):
    """Green scales: lit left, shadowed right, each scale a lit dab over a shadow dab, rows offset."""
    shaded(g, pts, "g", "G", "v")
    for x, y in pts:
        if g[y][x] == "g":
            if y % 2 == 0 and (x + 2 * (y // 2)) % 4 == 0:
                g[y][x] = "G"
            elif y % 2 == 1 and (x + 2 * (y // 2)) % 4 == 2:
                g[y][x] = "v"
    return g


def bandage(g, pts):
    """Wrapped bandages: light and shade bands slanting across the limb, the base's inner lines gone."""
    B.flat(g, pts, "W")
    for x, y in pts:
        if g[y][x] == "W" and (x + 2 * y) % 5 in (0, 1):
            g[y][x] = "w"
    return g


def hands(g, pts):
    """Bare clawed hands: green, the base's pale claws turned to his pale claw colour."""
    return B.recolor(g, {"U": "c", "0": "c", "T": "g", "t": "v", "1": "v", "2": "v", "3": "g", "4": "g",
                         "5": "G", "6": "c"}, pts)


def rope(g, row, x0, x1):
    for x in range(x0, x1 + 1):
        if g[row][x] not in ".#":
            g[row][x] = "W" if x % 2 else "w"
            if g[row + 1][x] not in ".#":
                g[row + 1][x] = "w" if x % 2 else "W"
    return g


def strap(g, x0, y0, x1, y1, pts):
    for x, y in B.line_pts(x0, y0, x1, y1):
        for d in (0, 1):
            if (x + d, y) in pts and g[y][x + d] not in ".#":
                g[y][x + d] = "l" if d == 0 else "r"
    return g


def finish(g, name):
    SETTLED[name] = B.settle(g, PAL)
    return g


# ------------------------------------------------------------------ frames

# ------------------------------------------------------------------ pass 2 parts (the user: "the hands come
# out of the wrong direction of the shoulders"): the upper body is drawn new on joints that follow Gerhalt's
# arm layout; only the legs keep the base's outline.

# The dragon head, pass 2 (patch 25 x 16): a shorter, defined snout (brow ridge, nostril, mouth line, pale
# jaw) and a 2 x 2 orange eye at its root.
HEAD2 = """
..........######.........
........##GGGGgg##.......
.......#GGGGGgggggv#.....
......#GGGgggggggggvv#...
.....#G####ggggggggvvv#..
...###Goo#gggggggggvvvv#.
..#GGG#oo#ggggggggvvvvv#.
.#GGGGG##ggggggggvvvvvv#.
#GGG#GGGggggggggvvvvvv#..
#GGGGGGGgggggggvvvvvvv#..
#c######ggggggvvvvvvvv#..
.#ccccc#gggggvvvvvvvv#...
..#####ccgggvvvvvvvv#....
.......#ccggvvvvvv##.....
........#ccgvvvv##.......
.........########........
"""

# A clawed fist raised in guard: pale claws over the knuckles, green fist, the bandaged wrist below.
FIST_UP = """
.c.c.c.
#c#c#c#
#GGGGg#
#GGggv#
#Ggvvv#
#WwWwW#
.#####.
"""

# The punching fist, knuckles forward (left): pale claws at the front, the bandaged wrist behind.
FIST_PUNCH = """
.######.
#cGGGg#W
c#GGgv#w
#cGggv#W
c#Ggvv#w
#cvvvv#W
.######.
"""


def head2(g, x, y):
    """The pass-2 head at patch origin (x, y): two ivory horns swept back, the skull and snout, and a
    crest of spikes down the back of the neck, each laid with its own ink ring."""
    B.layer(g, horn(x + 13, y + 2, x + 19, y - 6, 2))
    B.layer(g, horn(x + 16, y + 3, x + 25, y - 4, 2))
    spikes = B.new()
    for sx, sy, ln in ((x + 22, y + 5, 4), (x + 22, y + 9, 4), (x + 20, y + 13, 3)):
        for i in range(ln):
            for d in range(-(ln - i) // 2, (ln - i) // 2 + 1):
                if B.inside(sx + i, sy + d):
                    spikes[sy + d][sx + i] = "v" if d >= 0 else "G"
    B.layer(g, spikes)
    return B.paste(g, HEAD2, x, y)


def sleeve(x0, y0, x1, y1, keys="qqRRRrr"):
    """An olive robe sleeve from the shoulder to the elbow, its own shape, with a rolled cuff."""
    part = B.segment(x0, y0, x1, y1, keys)
    for x, y in B.line_pts(int(x1), int(y1), int(x1), int(y1)):
        pass
    n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(2):
        t = 1 - i / max(1, n)
        cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        for d in range(-4, 5):
            for ax, ay in ((int(round(cx + d)), int(round(cy))), (int(round(cx)), int(round(cy + d)))):
                if B.inside(ax, ay) and part[ay][ax] in "qRr":
                    part[ay][ax] = "q" if i == 0 else part[ay][ax]
    return part


def forearm(x0, y0, x1, y1):
    """A bandaged forearm from the elbow to the wrist: light and shade bands slanting across it."""
    part = B.segment(x0, y0, x1, y1, "WWww")
    for y in range(B.N):
        for x in range(B.N):
            if part[y][x] in "Ww":
                part[y][x] = "W" if (x + 2 * y) % 4 < 2 else "w"
    return part


def torso_robe(g, shape, folds, belt, strap_line, satchel_at):
    """The wrap robe's body, drawn new over a broad frame: shoulders lit on their top rows, my own
    folds, the rope belt, the satchel's strap, and the satchel."""
    part = B.new()
    B.fill(part, shape, "R")
    robe(part, shape, folds)
    tops = {}
    for x, y in shape:
        tops[x] = min(tops.get(x, 99), y)
    for x, y in shape:
        if y <= tops[x] + 1 and part[y][x] in "Rr":
            part[y][x] = "q"
    rope(part, belt, min(x for x, y in shape if y == belt), max(x for x, y in shape if y == belt))
    strap(part, *strap_line, shape)
    B.layer(g, part)
    B.paste(g, SATCHEL, *satchel_at)
    return g


def legs(g, ox, oy, trousers, shins, feet, ankles=None, limit=None):
    hands(g, feet)
    if ankles:
        bandage(g, ankles)
    trousers = B.grow(g, trousers, 2, "r", limit=limit)
    shaded(g, trousers, "r", "R", "r")
    scales(g, shins - trousers)
    scales(g, {(x, y) for x, y in feet if g[y][x] in "gGv"})
    return g


def arm(g, shoulder, elbow, wrist, fist_patch, fist_at, sleeve_keys="qqRRRrr"):
    B.layer(g, sleeve(*shoulder, *elbow, sleeve_keys))
    B.layer(g, forearm(*elbow, *wrist))
    return B.paste(g, fist_patch, *fist_at)


# Joints, frame coordinates, for the overlay check (ours) and in the base sprite's own coordinates (base).
JOINTS = {
    "idle": {
        "base": {"near": [(12, 14), (12, 34), (7, 21)], "far": [(30, 15), (31, 31), (19, 21)],
                 "near leg": [(22, 38), (10, 47), (9, 62)], "far leg": [(22, 38), (30, 48), (35, 62)]},
        "ours": {"near": [(51, 40), (49, 53), (43, 42)], "far": [(73, 40), (73, 53), (59, 43)],
                 "near leg": [(62, 59), (50, 68), (49, 83)], "far leg": [(62, 59), (70, 69), (75, 83)]},
    },
    "attack": {
        "base": {"near": [(24, 15), (14, 15), (2, 17)], "far": [(38, 14), (46, 10), (41, 3)],
                 "near leg": [(38, 32), (30, 44), (30, 56)], "far leg": [(38, 32), (56, 34), (70, 32)]},
        "ours": {"near": [(44, 47), (33, 49), (19, 50)], "far": [(61, 44), (69, 40), (72, 28)],
                 "near leg": [(58, 61), (54, 75), (57, 86)], "far leg": [(58, 61), (77, 62), (92, 60)]},
    },
}


def idle():
    ox, oy = BASE_AT["idle"]
    g = B.from_base("gerhalt", 0, BASE_KEYS, ox, oy)
    B.erase(g, {(x, y) for x in range(30, 96) for y in range(0, 59)})
    B.erase(g, {(x, y) for x in range(B.N) for y in range(84, 92) if g[y][x] == "#" and not any(
        B.inside(x + a, y + b) and g[y + b][x + a] not in ".#" for a, b in B.NB4)})
    legs(g, ox, oy, P(ox, oy, (6, 37), (38, 37), (38, 50), (4, 50)), P(ox, oy, (4, 49), (38, 49), (38, 62), (4, 62)),
         P(ox, oy, (0, 64), (44, 64), (44, 71), (0, 71)), P(ox, oy, (3, 62), (40, 62), (40, 65), (3, 65)),
         limit=P(ox, oy, (2, 37), (42, 37), (42, 52), (0, 52)))
    B.outline(g, colour_only=True)
    B.shadow(g, 88, [(44, 84), (40, 88), (42, 86), (50, 78)])
    # the far arm first: its sleeve at the far shoulder, the bandaged forearm crossing to a raised fist
    B.layer(g, sleeve(73, 40, 73, 53, "qRRRrrr"))
    shape = B.poly_pts([(50, 38), (57, 36), (68, 36), (75, 38), (78, 43), (77, 58), (74, 62), (51, 62),
                        (48, 58), (47, 43)])
    torso_robe(g, shape, [((55, 40), (71, 58)), ((60, 38), (74, 50)), ((66, 38), (76, 46)), ((52, 46), (55, 60))],
               57, (56, 38, 75, 55), (74, 54))
    B.layer(g, forearm(73, 53, 62, 47))
    B.paste(g, FIST_UP, 56, 40)
    # the near arm: the sleeve at the near shoulder, the forearm rising to the guard fist
    arm(g, (51, 40), (49, 53), (45, 46), FIST_UP, (40, 39))
    head2(g, 47, 22)
    return finish(g, "idle")


def attack():
    ox, oy = BASE_AT["attack"]
    g = B.from_base("gerhalt", 3, BASE_KEYS, ox, oy)
    B.erase(g, {(x, y) for x in range(0, 68) for y in range(0, 59)})
    B.erase(g, {(x, y) for x in range(68, 96) for y in range(0, 52)})
    B.erase(g, {(x, y) for x in range(B.N) for y in range(84, 92) if g[y][x] == "#" and not any(
        B.inside(x + a, y + b) and g[y + b][x + a] not in ".#" for a, b in B.NB4)})
    legs(g, ox, oy, P(ox, oy, (26, 30), (60, 26), (62, 40), (44, 44), (28, 46)),
         P(ox, oy, (26, 44), (46, 44), (46, 58), (26, 58)) | P(ox, oy, (58, 24), (76, 24), (76, 42), (58, 42)),
         P(ox, oy, (24, 56), (48, 56), (48, 63), (24, 63)),
         limit=P(ox, oy, (22, 26), (64, 22), (66, 44), (44, 48), (24, 50)))
    B.outline(g, colour_only=True)
    g = B.shear(g, 54, 74, 5, 66, 95)  # the kicked leg swings further back (the front foot stays whole)
    B.reshadow(g, [(42, 80), (38, 84), (40, 82), (48, 74)])
    # the rear arm, cocked high behind the head: its root covered by the torso
    B.layer(g, sleeve(61, 44, 69, 40, "qRRRrr"))
    B.layer(g, forearm(69, 40, 72, 32))
    B.paste(g, FIST_UP, 69, 25)
    shape = B.poly_pts([(38, 46), (46, 42), (58, 40), (65, 44), (67, 57), (63, 62), (43, 62), (38, 55)])
    torso_robe(g, shape, [((45, 46), (60, 61)), ((51, 43), (64, 55)), ((57, 42), (66, 50)), ((41, 50), (44, 60))],
               58, (47, 44, 63, 60), (61, 57))
    # the punching arm: out of the near shoulder, under the snout, the fist the furthest point forward
    arm(g, (44, 47), (33, 49), (25, 50), FIST_PUNCH, (16, 47), "qqRRRr")
    head2(g, 38, 27)
    return finish(g, "attack")


def frames():
    return {"idle": idle(), "attack": attack()}


def main():
    fr = frames()
    os.makedirs(OUT, exist_ok=True)
    B.strip([B.to_image(fr[k], PAL) for k in fr]).save(os.path.join(OUT, "vicas-battle.png"))
    print("wrote out/vicas-battle.png", list(fr), "strays settled:", SETTLED)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        g = frames()[a[0]]
        box = [int(v) for v in a[1:5]] if len(a) >= 5 else [0, 0, 95, 95]
        print(B.ascii(g, *box))
    else:
        main()
