"""Rooker's attack-scene sprite (96x96), a reskin (D-103) on Shining Force II's Kazin, mage row.
Grammar: planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I rooker.py                    # writes out/rooker-battle.png (idle, attack, cast)
    python3 -I rooker.py idle 40 20 70 60   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402

OUT = os.path.join(HERE, "out")

# 12 colours, ink included, on the Mega Drive's 8 levels, after his approved map sprite (Rooker B).
# Shared tones: 'q' is the hat's mid and the robe's light; 'R' the robe and the hat's shadow; the hair's
# grey 'b' also shades his skin; 'n' is the hair's shadow and his knuckles.
PAL = {
    "#": 0x000000,  # ink
    "Q": 0x6688CC,  # hat light
    "q": 0x4466AA,  # hat mid, robe light
    "R": 0x224488,  # robe, hat shadow
    "r": 0x002266,  # robe dark
    "Y": 0xEECC66,  # gold: stars, nails, the ring
    "z": 0xAA6622,  # gold shadow
    "W": 0xEEEEEE,  # hair and beard light
    "b": 0xAAAACC,  # hair and beard grey, skin shade
    "n": 0x666688,  # hair shadow
    "N": 0x444466,  # hair deep shadow between locks
    "P": 0xEECCAA,  # pale skin
}

BASE_KEYS = {
    "#000000": "#",
    "#662200": "1", "#AA4422": "2", "#CC4422": "3", "#EE6644": "4",            # the red robe
    "#664400": "a", "#884400": "b", "#AA6622": "c", "#CC6600": "d", "#CC8844": "e",  # hair, strap, satchel
    "#EECCAA": "s", "#EEEEEE": "0",                                            # skin, the shared white
}
ROBE, BROWN, = set("1234"), set("abcde")

BASE_FRAMES = {"idle": ("kazin", 0), "attack": ("kazin", 3), "cast": ("kazin", 2)}
BASE_AT = {"idle": (44, 23), "attack": (36, 30), "cast": (44, 6)}


def P(ox, oy, *pts):
    return B.poly_pts([(x + ox, y + oy) for x, y in pts])


def h(x, y):
    return (x * 73856093 ^ y * 19349663) & 0xFFFF


# ------------------------------------------------------------------ parts drawn new

def hat(cx, by, lean=0):
    """The floppy star hat, seen from behind and turned left: a wide brim, the cone leaning back, its
    tip flopping over to the back (right) and drooping. Lit from the upper left."""
    part = B.new()
    ax = cx + lean
    cone = B.poly_pts([(cx - 7, by), (cx + 8, by), (ax + 3, by - 15), (ax - 1, by - 15)])
    tip = B.poly_pts([(ax - 1, by - 15), (ax + 3, by - 16), (ax + 9, by - 14), (ax + 13, by - 9),
                      (ax + 13, by - 6), (ax + 10, by - 8), (ax + 6, by - 11), (ax + 3, by - 11)])
    brim = B.ellipse_pts(cx + 0.5, by + 0.5, 15, 3.4)
    rows = {}
    for x, y in cone:
        rows.setdefault(y, []).append(x)
    for x, y in cone:
        xs = rows[y]
        u = (x - min(xs)) / max(1, max(xs) - min(xs))
        part[y][x] = "Q" if u < 0.3 else "q" if u < 0.72 else "R"
    tops = {}
    for x, y in tip:
        tops[x] = min(tops.get(x, 99), y)
    for x, y in tip:
        part[y][x] = "q" if y == tops[x] else "R"
    for x, y in brim:
        if y < by:
            part[y][x] = "Q" if x < cx - 5 else "q"
        elif y == by:
            part[y][x] = "q" if x < cx - 9 else "R"
        else:
            part[y][x] = "r" if y >= by + 2 else "R"
    for x, y in cone:
        if y == by - 1 or y == by:
            part[y][x] = "R" if part[y][x] != "Q" else "q"
    B.outline(part)
    # the crease where the cone meets the brim, and the tip's fold line
    for x in range(cx - 6, cx + 8):
        if part[by - 1][x] != ".":
            part[by - 1][x] = "#"
    for x, y in B.line_pts(ax + 3, by - 12, ax + 8, by - 9):
        if part[y][x] == "R":
            part[y][x] = "#"
    # gold stars: single dabs, and two five-pixel stars
    for x, y in ((cx - 3, by - 6), (cx + 3, by - 10), (ax + 9, by - 11), (cx - 10, by), (cx + 8, by + 2),
                 (cx + 12, by), (cx - 1, by + 2), (cx + 2, by - 3)):
        if part[y][x] not in ".#":
            part[y][x] = "Y"
    for sx, sy in ((cx + 1, by - 7), (cx - 6, by + 1)):
        for x, y in ((sx, sy), (sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)):
            if part[y][x] not in ".#":
                part[y][x] = "Y" if (x, y) != (sx, sy) else "W"
    return part


def locks(x0, y0, ends, slant=0):
    """Long grey hair hanging in locks from under the brim: each lock 4 px wide (a lit crest, the grey,
    a shadow, a deep line), its own length, tapering to a point, darker toward its end. slant moves
    the ends sideways (px per 10 rows) for a leaning body. Returns a part to layer."""
    part = B.new()
    for i, end in enumerate(ends):
        for y in range(y0, end + 1):
            t = (y - y0) / max(1, end - y0)
            dx = int(round((y - y0) * slant / 10))
            cols = ["W", "b", "n", "N"]
            if t > 0.55:
                cols = ["b", "n", "N", "N"]
            if t > 0.85:
                cols = [None, "n", "N", None]
            for c, k in enumerate(cols):
                x = x0 + i * 4 + c + dx
                if k and B.inside(x, y):
                    part[y][x] = k
    return part


BEARD = """
.###..
#WWb#.
#Wbbn#
.#Wbn#
.#Wbn#
..#bn#
..#bn#
...#n#
...##.
"""

HAND_UP = """
.#.#.#.
#Y#Y#Y#
#P#P#P#
#P#P#P#
#PPPPb#
#bPPbn#
.#Ybb#.
..###..
"""

HAND_LOW = """
.####.
#PPPb#
#P#Pb#
#P#Pn#
#Y#Y##
.#.#..
"""


def robe(g, pts, top, folds, hem):
    """The navy robe below the waist, repainted: flat navy, the lit left edge, the dark far side, my own
    folds (a dark crease with a light crest left of it), a dark hem, and gold stars strewn over it."""
    rows = {}
    for x, y in pts:
        if g[y][x] not in ".#":
            rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        lo, hi = min(xs), max(xs)
        w = max(1, hi - lo)
        for x in xs:
            u = (x - lo) / w
            g[y][x] = "q" if x <= lo + 1 else "r" if x >= hi - 2 else "R"
            if 0.62 < u and x < hi - 2 and (x + y) % 2 == 0:
                g[y][x] = "r"  # the shadow side, dithered into the navy
            elif x > lo + 1 and u < 0.22 and (x + y) % 2 == 0:
                g[y][x] = "q"  # the lit side, dithered
            if y >= hem - 1:
                g[y][x] = "r"
    for (xa, ya), (xb, yb) in folds:
        line = B.line_pts(xa, ya, xb, yb)
        for j, (x, y) in enumerate(line):
            if (x, y) in pts and g[y][x] in "Rqr":
                g[y][x] = "#" if j > len(line) * 0.45 else "r"
                if g[y][x - 1] == "R":
                    g[y][x - 1] = "q" if (y % 3) else "R"
                if g[y][x + 1] == "R" and j > len(line) * 0.3:
                    g[y][x + 1] = "r"
    return g


def narrow(g, xc, y0, k, ramp=8):
    """Rooker is gaunt (Rooker B): below row y0 the robe loses k columns at xc, the right part sliding
    left, eased in over `ramp` rows so the side stays a smooth line."""
    for y in range(y0, B.N):
        n = min(k, int(k * (y - y0 + 1) / ramp))
        if n <= 0:
            continue
        row = g[y]
        g[y] = row[:xc] + row[xc + n:] + ["."] * n
    return g


def robe_upper(g, pts, strokes):
    """The upper robe repainted: flat navy (the base's inner lines go), the lit left edge, the dark far
    side, and my own sleeve lines."""
    B.flat(g, pts, "R")
    rows = {}
    for x, y in pts:
        if g[y][x] == "R":
            rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        lo, hi = min(xs), max(xs)
        w = max(1, hi - lo)
        for x in xs:
            u = (x - lo) / w
            if x <= lo + 1:
                g[y][x] = "q"
            elif x >= hi - 1:
                g[y][x] = "r"
            elif u > 0.65 and (x + y) % 2 == 0:
                g[y][x] = "r"
            elif u < 0.25 and (x + y) % 2 == 0:
                g[y][x] = "q"
    for (xa, ya), (xb, yb) in strokes:
        for x, y in B.line_pts(xa, ya, xb, yb):
            if (x, y) in pts and g[y][x] in "Rqr":
                g[y][x] = "#"
                if g[y][x - 1] == "R":
                    g[y][x - 1] = "q"
    return g


def stars(g, pts, every=23):
    for x, y in pts:
        if g[y][x] in "Rr" and h(x, y) % every == 0:
            g[y][x] = "Y"
    return g


def recolour_upper(g, pts):
    """The upper robe keeps the base's arms and sleeves as lines, in navy tones."""
    return B.recolor(g, {"1": "r", "2": "R", "3": "R", "4": "q", "a": "r", "b": "R", "c": "R", "d": "q",
                         "e": "q", "0": "q"}, pts)


# ------------------------------------------------------------------ frames

def idle():
    ox, oy = BASE_AT["idle"]
    g = B.from_base("kazin", 0, BASE_KEYS, ox, oy)
    B.erase(g, {(x + ox, y + oy) for x in range(9, 27) for y in range(0, 14)})
    B.recolor(g, {"s": "P", "0": "W"}, P(ox, oy, (24, 14), (32, 14), (32, 22), (24, 22)))
    B.recolor(g, {"s": "P", "0": "W"}, P(ox, oy, (0, 33), (5, 33), (5, 40), (0, 40)))
    skirt = P(ox, oy, (0, 39), (34, 39), (34, 68), (0, 68))
    upper = P(ox, oy, (0, 12), (34, 12), (34, 39), (0, 39))
    robe_upper(g, upper, [((53, 38), (50, 56)), ((51, 45), (48, 53)), ((70, 44), (74, 57)), ((66, 52), (69, 61))])
    B.flat(g, skirt, "R")
    robe(g, skirt, oy + 39, [((51, 64), (48, 88)), ((54, 63), (53, 89)), ((57, 64), (57, 89)),
                             ((60, 62), (61, 89)), ((63, 63), (65, 88)), ((66, 64), (69, 86)),
                             ((69, 66), (73, 86))], hem=oy + 66)
    narrow(g, 66, 58, 4)
    stars(g, upper | skirt)
    B.outline(g, colour_only=True)
    B.layer(g, locks(55, 35, [50, 57, 60, 55]))
    B.layer(g, hat(63, 33))
    B.paste(g, BEARD, 50, 34)
    B.paste(g, HAND_UP, 69, 37)
    B.paste(g, HAND_LOW, 41, 56)
    return g


HANDS_FWD = """
....#.#.....
...#P#P#.#..
.#.#P#P##P#.
#P##PPPP#P#.
#PP#PPPPPP#.
.#PPPPPbbb#.
..#bPPbbn#..
...#Ybbn#...
....####....
"""

SPARKS = [(-3, -2, "W"), (-5, 2, "Q"), (-2, 5, "W"), (-6, -5, "Q"), (-8, 0, "W"), (-4, 8, "Q")]


def attack():
    ox, oy = BASE_AT["attack"]
    g = B.from_base("kazin", 3, BASE_KEYS, ox, oy)
    B.erase(g, {(x + ox, y + oy) for x in range(15, 36) for y in range(0, 13)})
    B.erase(g, {(x + ox, y + oy) for x in range(0, 17) for y in range(6, 19)})
    skirt = P(ox, oy, (14, 25), (50, 25), (50, 62), (0, 62), (0, 40))
    upper = P(ox, oy, (0, 10), (50, 10), (50, 25), (0, 25))
    robe_upper(g, upper, [((45, 46), (58, 50)), ((46, 43), (57, 45)), ((60, 44), (62, 54))])
    B.flat(g, skirt, "R")
    robe(g, skirt, oy + 25, [((56, 58), (50, 88)), ((59, 58), (55, 89)), ((62, 58), (61, 89)),
                             ((66, 58), (67, 89)), ((69, 60), (73, 88)), ((73, 61), (79, 87)),
                             ((77, 62), (84, 86))], hem=oy + 59)
    narrow(g, 72, 60, 3)
    stars(g, upper | skirt)
    B.outline(g, colour_only=True)
    B.layer(g, locks(58, 41, [52, 57, 58, 54], slant=3))
    B.layer(g, hat(61, 39, lean=-5))
    B.paste(g, BEARD, 48, 40)
    B.paste(g, HANDS_FWD, 35, 38)
    for dx, dy, k in SPARKS:
        x, y = 35 + dx, 43 + dy
        if g[y][x] == ".":
            g[y][x] = k
    # Rooker's own robe and lean (the D-103 overlap fix): the gaunt robe loses 4 more columns, its
    # forward flare is cut so it hangs straight, and he leans 5 px further into the spell
    g = narrow(g, 64, 60, 4)
    g = B.trim_front(g, 74, 90, 50, 56)
    g = B.lean(g, 62, 30, -5)
    B.reshadow(g, [(50, 84), (46, 86), (48, 84), (56, 78)])
    return g


HAND_OPEN = """
#.#.#.
#P#P#P#
#P#P#P#
#PPPPb#
.#PPb#.
"""


def v_arm(sx, sy, hx, hy):
    """A raised arm, shoulder (sx, sy) to wrist (hx, hy): the wide navy sleeve slipping back to the
    elbow, then the bony bare forearm. Returns a part to layer."""
    part = B.new()
    n = max(abs(hx - sx), abs(hy - sy))
    for i in range(n + 1):
        t = i / n
        cx, cy = sx + (hx - sx) * t, sy + (hy - sy) * t
        if t < 0.55:
            ks = [(-3, "q"), (-2, "q"), (-1, "R"), (0, "R"), (1, "R"), (2, "r"), (3, "r")]
        else:
            ks = [(-1, "P"), (0, "P"), (1, "b")]
        for d, k in ks:
            x, y = int(round(cx + d)), int(round(cy))
            if B.inside(x, y):
                part[y][x] = k
    return part


def cast():
    ox, oy = BASE_AT["cast"]
    g = B.from_base("kazin", 2, BASE_KEYS, ox, oy)
    B.erase(g, {(x + ox, y + oy) for x in range(10, 33) for y in range(0, 30)})
    skirt = P(ox, oy, (0, 44), (36, 44), (36, 86), (0, 86))
    upper = P(ox, oy, (0, 14), (36, 14), (36, 44), (0, 44))
    robe_upper(g, upper, [((52, 40), (50, 50)), ((75, 40), (77, 50))])
    B.flat(g, skirt, "R")
    robe(g, skirt, oy + 44, [((51, 62), (48, 88)), ((54, 62), (53, 89)), ((57, 62), (57, 89)),
                             ((60, 61), (61, 89)), ((63, 60), (65, 88)), ((66, 62), (69, 86)),
                             ((69, 64), (73, 86))], hem=oy + 83)
    narrow(g, 66, 58, 4)
    stars(g, upper | skirt)
    B.outline(g, colour_only=True)
    B.layer(g, v_arm(55, 38, 47, 13))
    B.layer(g, v_arm(74, 38, 82, 13))
    B.paste(g, HAND_OPEN, 44, 7)
    B.paste(g, HAND_OPEN, 79, 7)
    B.layer(g, locks(58, 33, [48, 55, 58, 52]))
    B.layer(g, hat(65, 31))
    B.paste(g, BEARD, 51, 32)
    for x, y in ((42, 4), (47, 2), (52, 6), (78, 3), (84, 1), (88, 6), (45, 10), (86, 11)):
        if g[y][x] == ".":
            g[y][x] = "W" if (x + y) % 2 else "Q"
    # Rooker's own robe and lean (the D-103 overlap fix): the gaunt robe loses 4 more columns, its
    # forward flare is cut so it hangs straight, and he leans 5 px toward the enemy as he calls the spell
    g = narrow(g, 64, 60, 4)
    g = B.trim_front(g, 76, 90, 48, 55)
    g = B.lean(g, 58, 20, -5)
    B.reshadow(g, [(48, 82), (44, 84), (46, 82), (54, 76)])
    return g


def frames():
    return {"idle": idle(), "attack": attack(), "cast": cast()}


def main():
    fr = frames()
    ims = [B.to_image(fr[k], PAL) for k in fr]
    os.makedirs(OUT, exist_ok=True)
    s = B.strip(ims)
    s.save(os.path.join(OUT, "rooker-battle.png"))
    print("wrote out/rooker-battle.png", list(fr))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        g = frames()[a[0]]
        box = [int(v) for v in a[1:5]] if len(a) >= 5 else [0, 0, 95, 95]
        print(B.ascii(g, *box))
    else:
        main()
