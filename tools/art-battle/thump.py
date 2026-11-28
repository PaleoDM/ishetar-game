"""Thump's attack-scene sprite (96x96), a reskin (D-103) on Shining Force II's Jaha, warrior row: the
squat halfling of Thump B. Grammar: planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I thump.py                    # writes out/thump-battle.png (idle, attack, cast)
    python3 -I thump.py idle 40 20 70 60   # ruled ASCII of a box of one frame
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402

OUT = os.path.join(HERE, "out")

# 12 colours, ink included, on the Mega Drive's 8 levels, after his map sprite. Shared tones: the
# hair's oranges are also the squirrel; the rosy 'r' is also the skin's shade; the leaf darks are the
# tunic; the wood browns are the staff, belt, arm wraps, trousers and boots.
PAL = {
    "#": 0x000000,  # ink
    "h": 0x882200,  # hair dark, squirrel shadow
    "H": 0xCC6622,  # hair, squirrel
    "I": 0xEEAA44,  # hair light, squirrel light
    "S": 0xEECCAA,  # skin
    "r": 0xCC6666,  # rosy cheek, skin shade
    "f": 0x224422,  # leaf veins, tunic dark
    "g": 0x448822,  # leaves, tunic
    "G": 0x88AA44,  # leaf tips (lit)
    "w": 0x664422,  # wood dark: staff, belt, wraps, trousers, boots
    "W": 0x886644,  # wood light
    "E": 0xEEEECC,  # specular
}

BASE_KEYS = {
    "#000000": "#",
    "#884400": "1", "#AA6600": "2", "#CCAA66": "3", "#EECCAA": "s",   # gloves, belt, beard, boots, skin
    "#004400": "4", "#008822": "5", "#00CC66": "6",                   # the green tunic
    "#002288": "7", "#0066CC": "8", "#88AACC": "9", "#EEEEEE": "0",   # blue sleeves, the white helmet and fur
}
BASE_FRAMES = {"idle": ("jaha", 0), "attack": ("jaha", 4), "cast": ("jaha", 0)}
BASE_AT = {"idle": (40, 39), "attack": (38, 36), "cast": (40, 39)}
SETTLED = {}


def P(ox, oy, *pts):
    return B.poly_pts([(x + ox, y + oy) for x, y in pts])


# ------------------------------------------------------------------ parts drawn new

def mop(cx, cy, rx, ry):
    """Thump's curly orange mop from behind: a round mass with a bumpy edge of curls, each curl lit on
    its upper left and shaded under, darker toward the back (right). Returns a part."""
    part = B.new()
    pts = set(B.ellipse_pts(cx, cy, rx, ry))
    for a in range(150, 400, 22):
        t = math.radians(a)
        pts |= B.ellipse_pts(cx + rx * math.cos(t), cy + ry * math.sin(t), 1.9, 1.9)
    for x, y in pts:
        row, ph = y % 3, (x + 2 * (y // 3)) % 4
        k = "H"
        if row == 0 and ph in (0, 1):
            k = "I"
        elif row == 2 and ph in (2, 3):
            k = "h"
        elif row == 1 and ph == 3:
            k = "h"
        if x > cx + rx * 0.35:
            k = {"I": "H", "H": "h" if (x + y) % 2 else "H", "h": "h"}[k]
        if y < cy - ry * 0.5 and x < cx and k == "I" and (x + y) % 3 == 0:
            k = "E"
        part[y][x] = k
    return part


EAR = """
#....
#s#..
#ss#.
.#sS#
.#rS#
..#r#
..##.
"""

SQUIRREL = """
...##....
..#IH#...
.#IHHh#..
.#IHhh#..
..#Hh#...
.##Hh#.#.
#IH#h##I#
#IHHhh#H#
.#IHhhhH#
..#HHhh#.
...####..
"""


def h(x, y):
    return (x * 73856093 ^ y * 19349663) & 0xFFFF


def mantle(shape, rows=3):
    """The leaf mantle: rows of overlapping leaves, each pointing down, a lit tip, the leaf green and a
    dark vein, the rows offset; the bottom edge left jagged by the leaf points. Returns a part."""
    part = B.new()
    ys = sorted({y for _, y in shape})
    for y in ys[::rows]:
        xs = sorted(x for x, yy in shape if yy == y)
        off = (y // rows) % 2 * 2
        for x0 in range(xs[0] - 1 + off, xs[-1] + 1, 4):
            x = x0 + (h(x0, y) % 3) - 1
            leaf = [(0, 0, "G"), (1, 0, "G"), (2, 0, "g"), (-1, 1, "G"), (0, 1, "g"), (1, 1, "g"), (2, 1, "f"),
                    (3, 1, "f"), (0, 2, "g"), (1, 2, "g"), (2, 2, "f"), (1, 3, "f"), (0, 3, "g"), (1, 4, "f")]
            for dx, dy, k in leaf:
                a, b = x + dx, y + dy
                if B.inside(a, b) and ((a, b - dy) in shape or (a, b) in shape):
                    part[b][a] = k
    return part


def staff(x0, y0, x1, y1, sprig_at):
    """The leafy branch staff, butt (x0, y0) to top (x1, y1): a knotted wood shaft, lit on one side,
    and sprigs of leaves at its top. Returns a part."""
    part = B.new()
    B.rod(part, x0, y0, x1, y1, "w", "W")
    for i, (x, y) in enumerate(B.line_pts(x0, y0, x1, y1)):
        if i % 9 == 4:
            part[y][x] = "E" if part[y][x] == "W" else "W"
    for sx, sy, dx, dy in sprig_at:
        for a, b in B.line_pts(sx, sy, sx + dx, sy + dy):
            part[b][a] = "w"
        for lx, ly in ((sx + dx, sy + dy), (sx + dx // 2, sy + dy // 2 - 1)):
            for a, b in B.ellipse_pts(lx + 0.5, ly + 0.5, 1.8, 1.4):
                part[b][a] = "G" if b <= ly else "g"
    return part


HAND = """
.####.
#SSSr#
#S#S##
#SSrr#
.####.
"""


def wraps(g, pts):
    """Striped arm wraps: wood light and dark bands every 2 rows, lit on the left (the base's inner lines go)."""
    B.flat(g, pts, "W")
    for x, y in pts:
        if g[y][x] not in ".#":
            g[y][x] = "W" if y % 3 else "w"
    return g


def tunic(g, pts):
    B.flat(g, pts, "g")
    rows = {}
    for x, y in pts:
        if g[y][x] == "g":
            rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        lo, hi = min(xs), max(xs)
        for x in xs:
            u = (x - lo) / max(1, hi - lo)
            g[y][x] = "G" if u < 0.2 else "f" if u > 0.8 or (u > 0.6 and (x + y) % 2 == 0) else "g"
    return g


def legs_boots(g, pts):
    """Brown trousers and boots: the base's fur leggings and shoes, flat-filled and re-lit."""
    B.flat(g, pts, "w")
    cells = {(x, y) for x, y in pts if g[y][x] == "w"}
    # each leg separately (the silhouette already parts them below the crotch)
    seen = set()
    for start in sorted(cells, key=lambda p: (p[1], p[0])):
        if start in seen:
            continue
        comp, st = [], [start]
        seen.add(start)
        while st:
            x, y = st.pop()
            comp.append((x, y))
            for a, b in B.NB4:
                q = (x + a, y + b)
                if q in cells and q not in seen:
                    seen.add(q)
                    st.append(q)
        bottom = max(y for _, y in comp)
        rows = {}
        for x, y in comp:
            rows.setdefault(y, []).append(x)
        for y, xs in rows.items():
            lo, hi = min(xs), max(xs)
            for x in xs:
                u = (x - lo) / max(1, hi - lo)
                if y >= bottom - 5:
                    g[y][x] = "#" if y == bottom - 5 else ("W" if x <= lo + 1 else "w")  # boot and its cuff
                else:
                    g[y][x] = "W" if u < 0.55 else ("w" if (x + y) % 2 or u > 0.8 else "W")
    return g


def finish(g, name):
    SETTLED[name] = B.settle(g, PAL)
    return g


# ------------------------------------------------------------------ frames

def body(i, ox, oy, head_box, mantle_poly, tunic_poly, legs_poly, wrap_polys, belt_row):
    g = B.from_base("jaha", i, BASE_KEYS, ox, oy)
    B.erase(g, {(x + ox, y + oy) for x in range(head_box[0], head_box[2]) for y in range(head_box[1], head_box[3])})
    tunic(g, P(ox, oy, *tunic_poly))
    legs_boots(g, P(ox, oy, *legs_poly))
    for wp in wrap_polys:
        wraps(g, P(ox, oy, *wp))
    for x in range(B.N):
        if g[belt_row][x] in "gGf":
            g[belt_row][x] = "w"
            g[belt_row + 1][x] = "w" if g[belt_row + 1][x] in "gGf" else g[belt_row + 1][x]
    B.recolor(g, {"1": "w", "2": "W", "3": "W", "s": "S", "0": "E", "9": "W", "8": "w", "7": "w",
                  "4": "f", "5": "g", "6": "G"})
    # the base's drop shadow goes; a new one is laid under the feet
    low = {(x, y) for x in range(B.N) for y in range(80, 92) if g[y][x] == "#" and not any(
        B.inside(x + a, y + b) and g[y + b][x + a] not in ".#" for a, b in B.NB4)}
    B.erase(g, low)
    B.outline(g, colour_only=True)
    B.shadow(g, 88, [(40, 82), (36, 86), (38, 84), (46, 76)])
    B.layer(g, mantle(P(ox, oy, *mantle_poly)))
    return g


def idle_body():
    ox, oy = BASE_AT["idle"]
    g = body(0, ox, oy, (12, 0, 30, 14),
             [(9, 10), (31, 10), (38, 17), (37, 27), (30, 29), (10, 29), (2, 26), (2, 17)],
             [(10, 16), (28, 16), (27, 38), (10, 38)],
             [(4, 37), (34, 37), (34, 53), (0, 53)],
             [[(0, 12), (13, 12), (13, 26), (0, 26)], [(24, 12), (42, 12), (42, 26), (24, 26)]], oy + 27)
    B.layer(g, mop(60, 44, 8, 6.5))
    B.paste(g, EAR, 49, 43)
    B.paste(g, SQUIRREL, 70, 43)
    return g


def idle():
    g = idle_body()
    B.layer(g, staff(44, 90, 42, 34, [(42, 34, -4, -3), (43, 37, 4, -3), (42, 41, -4, -1)]))
    B.paste(g, HAND, 40, 52)
    return finish(g, "idle")


def attack():
    ox, oy = BASE_AT["attack"]
    g = body(4, ox, oy, (14, 0, 34, 12),
             [(11, 8), (33, 8), (40, 15), (39, 25), (32, 27), (13, 27), (6, 24), (6, 15)],
             [(14, 14), (32, 14), (32, 40), (14, 40)],
             [(6, 38), (46, 38), (46, 56), (6, 56)],
             [[(0, 24), (16, 24), (16, 38), (0, 38)], [(14, 8), (30, 8), (30, 24), (14, 24)]], oy + 30)
    B.layer(g, staff(62, 52, 20, 84, [(20, 84, -4, 2), (22, 82, -3, -4), (25, 85, -1, 4)]))
    B.paste(g, HAND, 38, 66)
    B.layer(g, mop(61, 41, 8, 6.5))
    B.paste(g, EAR, 50, 40)
    B.paste(g, SQUIRREL, 72, 40)
    # Thump's own swing (the D-103 overlap fix): a wider stride, the front foot 3 px forward and the back
    # foot 5 px back, and the body leaning 5 px further into the swing
    g = B.shear(g, 72, 91, -3, 0, 58)
    g = B.shear(g, 70, 91, 5, 60, 95)
    g = B.lean(g, 70, 40, -5)
    B.reshadow(g, [(36, 90), (32, 92), (34, 90), (42, 84)])
    return finish(g, "attack")


def cast():
    g = idle_body()
    part = B.new()
    sx, sy, wx, wy = 47, 58, 40, 40  # shoulder and wrist: the front arm raised
    for y in range(wy, sy + 1):
        cx = wx + (y - wy) * (sx - wx) / (sy - wy)
        for d, k in ((-1, "W"), (0, "W" if y % 3 else "w"), (1, "w")):
            part[y][int(round(cx + d))] = k
    B.layer(g, part)
    B.layer(g, staff(40, 62, 40, 14, [(40, 14, -4, -3), (41, 17, 4, -3), (40, 20, -4, -1), (41, 22, 4, 0)]))
    B.paste(g, HAND, 37, 36)
    for x, y in ((34, 10), (46, 8), (32, 18), (48, 16), (40, 6), (36, 4), (45, 22)):
        if g[y][x] == ".":
            g[y][x] = "E" if (x + y) % 2 else "G"
    return finish(g, "cast")


def frames():
    return {"idle": idle(), "attack": attack(), "cast": cast()}


def main():
    fr = frames()
    os.makedirs(OUT, exist_ok=True)
    B.strip([B.to_image(fr[k], PAL) for k in fr]).save(os.path.join(OUT, "thump-battle.png"))
    print("wrote out/thump-battle.png", list(fr), "strays settled:", SETTLED)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        g = frames()[a[0]]
        box = [int(v) for v in a[1:5]] if len(a) >= 5 else [0, 0, 95, 95]
        print(B.ascii(g, *box))
    else:
        main()
