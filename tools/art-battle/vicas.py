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

def idle():
    ox, oy = BASE_AT["idle"]
    g = B.from_base("gerhalt", 0, BASE_KEYS, ox, oy)
    B.erase(g, {(x + ox, y + oy) for x in range(12, 31) for y in range(0, 12)})
    fore = P(ox, oy, (4, 15), (12, 15), (12, 25), (4, 25))
    hand = P(ox, oy, (5, 24), (14, 24), (14, 37), (5, 37))
    back_fore = P(ox, oy, (27, 26), (40, 26), (40, 31), (27, 31))
    back_hand = P(ox, oy, (19, 29), (27, 29), (27, 38), (19, 38))
    torso = P(ox, oy, (9, 11), (40, 11), (40, 26), (38, 38), (12, 38), (12, 26), (9, 15))
    trousers = P(ox, oy, (6, 37), (38, 37), (38, 50), (4, 50))
    shins = P(ox, oy, (4, 49), (38, 49), (38, 62), (4, 62))
    ankles = P(ox, oy, (3, 62), (40, 62), (40, 65), (3, 65))
    feet = P(ox, oy, (0, 64), (44, 64), (44, 71), (0, 71))
    low = {(x, y) for x in range(B.N) for y in range(84, 92) if g[y][x] == "#" and not any(
        B.inside(x + a, y + b) and g[y + b][x + a] not in ".#" for a, b in B.NB4)}
    B.erase(g, low)
    hands(g, hand | back_hand | feet)
    bandage(g, fore | back_fore | ankles)
    # the wrap robe and the trousers hang looser than the wolfman's vest and breeches: Vicas is broad
    torso = B.grow(g, torso - hand - back_hand - fore - back_fore, 3, "R",
                   limit=P(ox, oy, (6, 10), (44, 10), (44, 40), (8, 40)))
    trousers = B.grow(g, trousers, 2, "r", limit=P(ox, oy, (2, 37), (42, 37), (42, 52), (0, 52)))
    robe(g, torso,
         [((54, 33), (64, 58)), ((60, 33), (70, 50)), ((66, 34), (74, 46)), ((52, 40), (56, 56))])
    shaded(g, trousers, "r", "R", "r")
    scales(g, shins)
    scales(g, {(x, y) for x, y in feet if g[y][x] in "gGv"})
    rope(g, oy + 36, ox + 10, ox + 38)
    strap(g, 52, 34, 74, 56, torso)
    B.outline(g, colour_only=True)
    B.shadow(g, 88, [(44, 84), (40, 88), (42, 86), (50, 78)])
    B.paste(g, SATCHEL, 74, 54)
    head(g, 44, 22)
    return finish(g, "idle")


def attack():
    ox, oy = BASE_AT["attack"]
    g = B.from_base("gerhalt", 3, BASE_KEYS, ox, oy)
    B.erase(g, {(x + ox, y + oy) for x in range(15, 34) for y in range(0, 20)})
    fist = P(ox, oy, (0, 12), (8, 12), (8, 24), (0, 24))
    fore = P(ox, oy, (8, 12), (18, 12), (18, 24), (8, 24))
    up_fist = P(ox, oy, (34, 0), (48, 0), (48, 7), (34, 7))
    up_fore = P(ox, oy, (34, 6), (46, 6), (46, 13), (34, 13))
    torso = P(ox, oy, (18, 10), (50, 6), (50, 34), (28, 36), (18, 22))
    trousers = P(ox, oy, (26, 30), (60, 26), (62, 40), (44, 44), (28, 46))
    shins = P(ox, oy, (26, 44), (46, 44), (46, 58), (26, 58)) | P(ox, oy, (58, 24), (76, 24), (76, 42), (58, 42))
    feet = P(ox, oy, (24, 56), (48, 56), (48, 63), (24, 63))
    low = {(x, y) for x in range(B.N) for y in range(84, 92) if g[y][x] == "#" and not any(
        B.inside(x + a, y + b) and g[y + b][x + a] not in ".#" for a, b in B.NB4)}
    B.erase(g, low)
    hands(g, fist | up_fist | feet)
    bandage(g, fore | up_fore)
    torso = B.grow(g, torso - fist - fore - up_fist - up_fore, 3, "R",
                   limit=P(ox, oy, (16, 6), (54, 2), (54, 38), (26, 40), (16, 24)))
    trousers = B.grow(g, trousers - torso, 2, "r", limit=P(ox, oy, (22, 26), (64, 22), (66, 44), (44, 48), (24, 50)))
    robe(g, torso,
         [((42, 40), (52, 62)), ((48, 38), (60, 54)), ((54, 37), (66, 48)), ((40, 46), (44, 60))])
    shaded(g, trousers - torso, "r", "R", "r")
    scales(g, shins - trousers - torso)
    B.shadow(g, 88, [(42, 80), (38, 84), (40, 82), (48, 74)])
    scales(g, {(x, y) for x, y in feet if g[y][x] in "gGv"})
    rope(g, oy + 33, ox + 26, ox + 52)
    strap(g, 46, 38, 66, 62, torso)
    B.outline(g, colour_only=True)
    B.paste(g, SATCHEL, 63, 60)
    head(g, 29, 31)
    # Vicas's own lunge (the D-103 overlap fix): the body leans 7 px further into the punch, and the
    # kicked leg swings 5 px further back
    g = B.lean(g, 62, 30, -7)
    g = B.shear(g, 60, 91, 5, 60, 95)
    B.reshadow(g, [(42, 80), (38, 84), (40, 82), (48, 74)])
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
