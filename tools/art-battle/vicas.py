"""Vicas's attack-scene sprite (96x96), a reskin (D-103). Passes 1 and 2 were on Shining Force II's Gerhalt; pass 3
(2026-12-01, the user's call) is on Zynk: the idle on his standing frame, the attack on his punch, turned toward us,
the punch in Vicas's right hand as the game shows him (see the pass 3 note above idle()).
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
BASE_AT = {"idle": (40, 21), "attack": (20, 29)}  # pass 2's placement of Gerhalt (kept for the record)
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
    """A bandaged forearm from the elbow to the wrist: light and shade bands slanting across it. A level forearm (the
    punch at full stretch) is filled as a band 4 px deep, which the segment's sampling leaves gappy when level."""
    if y0 == y1:
        part = B.new()
        B.fill(part, B.poly_pts([(min(x0, x1), y0 - 2), (max(x0, x1) + 1, y0 - 2), (max(x0, x1) + 1, y0 + 2),
                                 (min(x0, x1), y0 + 2)]), "W")
        for y in range(B.N):
            for x in range(B.N):
                if part[y][x] == "W":
                    part[y][x] = "W" if (x + 2 * y) % 4 < 2 else "w"
        return part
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


# ------------------------------------------------------------------ pass 3 (2026-12-01), on ZYNK. The user, on pass 2:
# "it's based off of gerhalt. but its backwards. it shows his arms on his back, and he punches with the wrong hand",
# then "Honestly looking at it now, Zynk might be a better/easyer comp". The base is now Shining Force II's Zynk
# (art-reference/sf2/full/zynk.png): the idle on his standing frame (sprite 0), the attack on his punch (sprite 4,
# row 3's second frame). Zynk stands turned toward us, facing left, as these frames are drawn; export.py mirrors them,
# so the game shows Vicas facing right, turned toward us. Zynk punches with the arm nearest us, his left; mirrored,
# the arm nearest us is Vicas's RIGHT, so a straight flip gives the right-handed punch the user wants, and the other
# arm stays back. One change from Zynk: his fist flies out on a cable (he's a robot); Vicas's punch is a normal arm at
# full stretch with a bandaged fist.
#
# Kept from Zynk: the stance, the arms' layout, the legs' outline and the ragged cloak's fall, recoloured as Vicas's
# olive robe (the user: keep the robe falling the way Zynk's cloak does). Drawn new: the dragon head (head2), the
# sleeves, bandaged forearms and clawed fists, the rope belt, the satchel and its strap, the pale throat in the
# collar's V, and the scaled legs and clawed feet (flat-filled and repainted, the wraps' lines gone).

ZYNK_KEYS = {
    "#000000": "#",
    "#004400": "r", "#668844": "R", "#888844": "q",          # the cloak: Vicas's robe, dark, olive, light
    "#664400": "1", "#AA8844": "2", "#CCCC88": "3",          # the wraps (repainted below)
    "#444466": "m", "#AAAACC": "M", "#EEEEEE": "0",          # the metal (repainted below)
    "#EE2222": "X", "#880000": "x",                          # the shoulder gem (erased)
}
CLOAK_KEYS = {"3": "q", "2": "R", "1": "r", "m": "r", "M": "R", "0": "q", "X": "R", "x": "r"}
ZYNK_AT = {"idle": (24, 21), "attack": (4, 26)}
BASE_FRAMES = {"idle": ("zynk", 0), "attack": ("zynk", 4)}

COLLAR = """
.ccc.
#ccc#
.#cc#
..#c#
...##
"""
KNOT_ROPE = """
WwW
wWw
.w.
"""


def zynk(name, erase_keep, erase_all, cloak):
    """Zynk's frame laid in: the head's and arms' boxes cleared (erase_keep keeps the cloak's colours in them,
    erase_all clears everything), the cloak's wraps and metal turned to the robe's tones, and the legs and feet
    flat-filled and repainted as green scales, with pale claws at the toes."""
    i = BASE_FRAMES[name][1]
    ox, oy = ZYNK_AT[name]
    g = B.from_base("zynk", i, ZYNK_KEYS, ox, oy)
    for (x0, y0, x1, y1) in erase_keep:
        B.erase(g, {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) if g[y][x] not in "rRq"})
    for (x0, y0, x1, y1) in erase_all:
        B.erase(g, {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)})
    body = B.poly_pts(cloak)
    for x, y in body:
        if g[y][x] in CLOAK_KEYS:
            g[y][x] = CLOAK_KEYS[g[y][x]]
    legs_pts = {(x, y) for y in range(B.N) for x in range(B.N) if g[y][x] in "123mM0Xx"}
    scales(g, legs_pts)
    B.outline(g, colour_only=True)
    return g


def claws(g, pts):
    for x, y in pts:
        if B.inside(x, y) and g[y][x] in "gGv":
            g[y][x] = "c"
    return g


def front_robe(g, belt, belt_x, strap_line, satchel_at, collar_at, knot_at):
    """Vicas's robe details over Zynk's cloak: the rope belt with its knot in front, the satchel's strap across the
    chest, the satchel at the hip, the pale throat in the collar's V."""
    rope(g, belt, *belt_x)
    for x, y in B.line_pts(*strap_line):
        for d in (0, 1):
            if B.inside(x + d, y) and g[y][x + d] in "Rqr":
                g[y][x + d] = "l" if d == 0 else "r"
    B.paste(g, SATCHEL, *satchel_at)
    B.paste(g, COLLAR, *collar_at)
    B.paste(g, KNOT_ROPE, *knot_at)
    return g


def idle():
    g = zynk("idle", erase_keep=[(20, 18, 66, 37), (20, 36, 41, 60), (36, 36, 45, 45), (57, 36, 70, 50)], erase_all=[],
             cloak=[(41, 34), (60, 34), (63, 48), (59, 63), (52, 73), (46, 73), (45, 62), (45, 50), (41, 46)])
    claws(g, [(32, 88), (34, 89), (36, 89), (53, 86), (55, 87), (57, 87)])
    B.shadow(g, 88, [(36, 74), (32, 78), (34, 76), (42, 68)])
    front_robe(g, 50, (45, 58), (58, 37, 47, 58), (55, 49), (43, 35), (48, 49))
    # the far arm (his left in the game), as Zynk's: up the far side, the fist raised beside the head
    arm(g, (58, 39), (65, 47), (65, 38), FIST_UP, (61, 31), "qRRRrrr")
    head2(g, 33, 20)
    # the near arm (his right in the game), as Zynk's: forward and down in front of him, the fist ready at the front
    arm(g, (44, 40), (37, 49), (31, 47), FIST_UP, (25, 42))
    return finish(g, "idle")


def attack():
    g = zynk("attack", erase_keep=[(30, 22, 58, 41), (54, 41, 78, 62)], erase_all=[(0, 36, 43, 52), (43, 36, 56, 43)],
             cloak=[(43, 40), (58, 40), (64, 58), (63, 70), (56, 70), (48, 66), (46, 55), (43, 48)])
    claws(g, [(31, 88), (33, 89), (35, 89), (65, 86), (67, 86), (69, 86)])
    B.shadow(g, 88, [(32, 76), (28, 80), (30, 78), (38, 72)])
    front_robe(g, 52, (46, 57), (57, 43, 49, 60), (58, 53), (41, 40), (50, 51))
    # the arm kept back (his left in the game), as Zynk's: down and back on the far side, the fist at his hip
    arm(g, (58, 44), (64, 51), (68, 55), FIST_UP, (64, 53), "qRRRrr")
    head2(g, 28, 25)
    # the punch (his right in the game): the arm nearest us thrown straight out at the enemy at full stretch, no cable
    arm(g, (46, 44), (34, 45), (24, 45), FIST_PUNCH, (17, 41), "qqRRRr")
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
