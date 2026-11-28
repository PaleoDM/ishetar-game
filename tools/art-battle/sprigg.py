"""Elder Sprigg's attack-scene sprite (96x96), a reskin (D-103) on Shining Force II's Jaha, gladiator row: the
vegepygmy elder of his map sprite (`tools/art-map/npc_sprigg.py`). Grammar: planning/design/battle-sprite-grammar.md.
Provenance: README.md.

    python3 -I sprigg.py                    # writes out/sprigg-battle.png (idle, attack, cast)
    python3 -I sprigg.py idle 40 20 70 60   # ruled ASCII of a box of one frame
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402

OUT = os.path.join(HERE, "out")

# 12 colours, ink included, on the Mega Drive's 8 levels, after his map sprite. Shared tones: the straw's shade
# is the bark's light; the sage shade is the fungal legs' shade; lichen white lights the fronds, the beard, the
# cap's spots and the legs.
PAL = {
    "#": 0x000000,  # ink
    "W": 0xEEEECC,  # lichen white: beard, frond tips, cap spots (the highlight)
    "G": 0x88AA66,  # sage skin and fronds
    "g": 0x668844,  # sage shade
    "m": 0x224422,  # moss, the deepest green
    "B": 0xAA8844,  # bark, lit; the straw's shade
    "b": 0x664422,  # bark
    "d": 0x442200,  # bark, deep
    "Y": 0xEECC66,  # straw: the reed kilt, the cap's gills, the buckle
    "c": 0xCCCC88,  # fungal flesh: the legs
    "R": 0xCC4422,  # the toadstool cap
    "r": 0x882200,  # cap shade
}

BASE_KEYS = {
    "#000000": "#", "#222222": "8", "#444444": "9", "#888888": "0",   # the black domes' greys
    "#442200": "1", "#664400": "2", "#AA6600": "3", "#EEAA66": "5", "#CCAA66": "4",   # leather, skin, boots
    "#006688": "6", "#00CCCC": "7",                                   # the teal scale armour
    "#8888CC": "v", "#EEEEEE": "w",                                   # the plume, the white highlights
}
BASE_FRAMES = {"idle": ("jaha", 5), "attack": ("jaha", 8), "cast": ("jaha", 5)}
BASE_AT = {"idle": (40, 29), "attack": (40, 28), "cast": (40, 29)}
SETTLED = {}


def P(ox, oy, *pts):
    return B.poly_pts([(x + ox, y + oy) for x, y in pts])


def h(x, y, s=0):
    return ((x * 73856093) ^ (y * 19349663) ^ (s * 83492791)) & 0xFFFF


# ------------------------------------------------------------------ materials

def bark(g, pts, x_lit):
    """Bark armour: flat-filled, then ridges running down every 4 columns, an ink crack beside each lit crest,
    broken now and then, the whole grain stepping a column every 8 rows; a few cross cracks. The plate is lit on
    its left. The base's inner lines inside go."""
    B.flat(g, pts, "b")
    cells = [(x, y) for x, y in pts if B.inside(x, y) and g[y][x] == "b"]
    for x, y in cells:
        c = (x + (y // 8) % 2) % 4
        if c == 0:
            g[y][x] = "#" if h(x, y, 1) % 7 else "b"
        elif c == 1:
            g[y][x] = "Y" if (x < x_lit and h(x, y, 2) % 5 == 0) else "B"
        elif c == 3 and (y % 2 or x > x_lit + 8):
            g[y][x] = "d"
        if h(x // 4, y // 3, 4) % 23 == 0 and c in (1, 2):
            g[y][x] = "#"
    return g


def kilt(g, pts):
    """The straw reed kilt: reeds 2 px wide parted by ink, lit straw on top, shaded toward the hem, ragged ends."""
    B.flat(g, pts, "Y")
    cells = [(x, y) for x, y in pts if B.inside(x, y) and g[y][x] == "Y"]
    bottom = {}
    for x, y in cells:
        bottom[x] = max(bottom.get(x, 0), y)
    for x, y in cells:
        if x % 3 == 0:
            g[y][x] = "#"
        elif y >= bottom[x] - 2 and (x + y) % 2:
            g[y][x] = "B"
        elif x % 3 == 2:
            g[y][x] = "B" if y % 4 else "Y"
    for x, b in bottom.items():
        if x % 3 == 1 and h(x, b) % 2:
            g[b][x] = "."
    return g


def arm(g, pts):
    """An arm redrawn: flat sage, lit down its left edge and shaded on the right, with an ink crease at the
    elbow and the wrist every 6 rows (the base's inner lines inside go)."""
    B.flat(g, pts, "G")
    cells = [(x, y) for x, y in pts if B.inside(x, y) and g[y][x] == "G"]
    rows = {}
    for x, y in cells:
        rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        lo, hi = min(xs), max(xs)
        for x in xs:
            u = (x - lo) / max(1, hi - lo)
            k = "W" if u < 0.12 and y % 3 else ("g" if u > 0.7 or (u > 0.5 and (x + y) % 2) else "G")
            if y % 6 == 0 and 0.2 < u < 0.8:
                k = "#"
            if h(x, y, 9) % 11 == 0:
                k = "m"
            g[y][x] = k
    return g


def skin(g, pts):
    """The base's skin and leather tones inside pts to sage: deep to moss, shade to sage shade, light to sage."""
    return B.recolor(g, {"1": "m", "2": "g", "3": "g", "5": "G", "4": "G", "w": "W", "6": "b", "7": "B",
                         "8": "d", "9": "b", "0": "B"}, pts)


def fungus(g, pts):
    """Stubby fungal legs where the gladiator's boots were, redrawn: flat cream flesh lit down the left of each
    leg and shaded on the right, ringed by broken ink gill lines every 4 rows, a sage foot under the last ring.
    The base's inner lines inside go."""
    B.flat(g, pts, "c")
    cells = {(x, y) for x, y in pts if B.inside(x, y) and g[y][x] == "c"}
    rows = {}
    for x, y in cells:
        rows.setdefault(y, []).append(x)
    bottom = max(rows)
    for y, xs in rows.items():
        lo, hi = min(xs), max(xs)
        for x in xs:
            u = (x - lo) / max(1, hi - lo)
            k = "W" if u < 0.18 else ("g" if u > 0.82 else ("c" if u < 0.6 or (x + y) % 2 else "g"))
            if 0.25 < u < 0.75 and ((x + y) % 2 and y % 3 == 1 or (x - y) % 4 == 0):
                k = "g" if (x + y) % 2 else "W"
            if y >= bottom - 3:
                k = "G" if u < 0.4 else ("g" if (x + y) % 3 else "m")
            elif y % 4 == 0 and h(x, y, 5) % 4:
                k = "#"
            g[y][x] = k
    return g


# ------------------------------------------------------------------ parts drawn new

def head(cx, cy, tilt=0):
    """The back of his head: a sage dome, mossy toward the back (right), lit on the crown; a crest of four fronds
    fanning up from the crown, each a long leaf with an ink midrib, a lit edge and a lichen-white tip; the white
    lichen beard showing past his cheek at the front (left). Returns a part."""
    part = B.new()
    dome = B.ellipse_pts(cx, cy, 7, 6.5)
    for x, y in dome:
        u, v = (x - cx) / 7, (y - cy) / 6.5
        k = "G"
        if u > 0.35 or v > 0.55:
            k = "g"
        if u > 0.7 or (v > 0.75 and u > 0):
            k = "m" if (x + y) % 2 else "g"
        if v < -0.55 and u < 0.2:
            k = "W" if (x + y) % 3 == 0 else "G"
        if k in "Gg" and h(x, y, 7) % 9 == 0 and u > -0.2:
            k = "m"
        elif k == "G" and (x + 2 * y) % 5 == 0:
            k = "g"
        part[y][x] = k
    for x, y in ((int(cx - 8), int(cy + 1)), (int(cx - 9), int(cy + 2)), (int(cx - 8), int(cy + 2))):
        part[y][x] = "G"
    # four fronds: (angle in degrees from straight up, negative toward the enemy; length)
    for ang, ln in ((-48 + tilt, 15), (-18 + tilt, 19), (10 + tilt, 18), (38 + tilt, 14)):
        t = math.radians(ang)
        bx, by = cx + 3.5 * math.sin(t), cy - 5.5
        tx, ty = bx + ln * math.sin(t), by - ln * math.cos(t)
        nx, ny = math.cos(t), math.sin(t)
        w = 2.3
        pts = B.poly_pts([(bx - nx * 1.2, by - ny * 1.2), (bx + (tx - bx) * 0.45 - nx * w, by + (ty - by) * 0.45 - ny * w),
                          (tx, ty), (bx + (tx - bx) * 0.45 + nx * w, by + (ty - by) * 0.45 + ny * w),
                          (bx + nx * 1.2, by + ny * 1.2)])
        for x, y in pts:
            d = ((x + 0.5 - bx) * nx + (y + 0.5 - by) * ny)
            along = ((x + 0.5 - bx) * (tx - bx) + (y + 0.5 - by) * (ty - by)) / (ln * ln)
            k = "G" if d < 0 else "g"
            if d < -1.2:
                k = "W" if along > 0.55 else "G"
            if along > 0.8:
                k = "W"
            part[y][x] = k
        for i, (x, y) in enumerate(B.line_pts(int(bx), int(by), int(round(tx)), int(round(ty)))):
            if 2 < i < ln - 3 and part[y][x] != ".":
                part[y][x] = "#"
    return part


def beard(x0, y0, lens=(9, 12, 8)):
    """White lichen strands hanging past the cheek at the front: 1 px each, 1 px apart (the part's ring parts
    them), lit, shading to sage at the tip, each its own length and drifting toward the enemy as it falls."""
    part = B.new()
    for i, L in enumerate(lens):
        for j in range(L):
            x = x0 + 2 * i - (j // 6)
            part[y0 + j][x] = "G" if j >= L - 2 else ("W" if (j + i) % 4 else "c")
    return part


def staff(x0, y0, x1, y1):
    """The bark staff, butt (x0, y0) to top (x1, y1), with the red toadstool cap at its top: a dome lit on its
    upper left with white spots, its straw gills underneath. Returns a part."""
    part = B.new()
    B.rod(part, x0, y0, x1, y1, "b", "B")
    for i, (x, y) in enumerate(B.line_pts(x0, y0, x1, y1)):
        if i % 8 == 5:
            part[y][x] = "d"
    ang = math.atan2(y1 - y0, x1 - x0)
    ux, uy = math.cos(ang), math.sin(ang)      # along the shaft, toward the cap
    nx, ny = -uy, ux
    cx, cy = x1 + ux * 3, y1 + uy * 3
    for x, y in B.ellipse_pts(cx, cy, 7, 7):
        a = (x + 0.5 - cx) * ux + (y + 0.5 - cy) * uy   # >0: the cap's dome side
        s = (x + 0.5 - cx) * nx + (y + 0.5 - cy) * ny
        if a < -1.5:
            continue
        if a < 0.2:
            k = "Y" if int(s) % 2 else "B"       # the gills
        else:
            k = "R"
            lit = (x + 0.5 - cx) * -0.7 + (y + 0.5 - cy) * -0.7
            if lit > 2.5:
                k = "W" if h(x, y) % 4 == 0 else "R"
            elif lit < -2:
                k = "r"
        part[y][x] = k
    for sx, sy in ((-2, -3), (2, -1), (-3, 1), (1, 3), (3, -4)):
        x, y = int(round(cx + sx * 0.8 + ux * 2)), int(round(cy + sy * 0.8 + uy * 2))
        if part[y][x] in "Rr":
            part[y][x] = "W"
    return part


def pauldron(cx, cy, rx, ry):
    """A bark pauldron in two lames over the shoulder: each a dome of bark lit on its crown, its grain running
    down, the lower lame peeping out under the upper. Returns a part."""
    part = B.new()
    for j, (dy, sx) in enumerate(((ry * 0.8, 0.8), (0, 1.0))):
        for x, y in B.ellipse_pts(cx - j * 0 + (1 - j), cy + dy, rx * sx, ry):
            if y > cy + dy + ry * 0.6 - abs(x - cx) * 0.25:
                continue
            v = (y - (cy + dy - ry)) / (2 * ry)
            k = "B" if v < 0.3 else "b"
            if v < 0.12 and (x + y) % 3 == 0:
                k = "Y"
            if (x - int(cx)) % 3 == 0 and v > 0.3:
                k = "d"
            part[y][x] = k
        if j == 0:
            part = B.outline(part)
    return part


FIST = """
.####.
#GGGG#
#G#G##
#GGgg#
#bBBb#
.####.
"""

OPEN_HAND = """
.#.#.#.
#G#G#G#
#G#G#G#
#GGGGG#
#GGGgg#
.#bBb#.
..###..
"""


def finish(g, name):
    SETTLED[name] = B.settle(g, PAL)
    return g


# ------------------------------------------------------------------ frames

def body(i, ox, oy, erase_box, torso, skirt, leg_polys, arm_polys):
    g = B.from_base("jaha", i, BASE_KEYS, ox, oy)
    x0, y0, x1, y1 = erase_box
    B.erase(g, {(x + ox, y + oy) for x in range(x0, x1) for y in range(y0, y1)})
    # the plume's tail down his back goes too
    B.erase(g, {(x, y) for x in range(B.N) for y in range(B.N) if g[y][x] in "v"})
    B.erase(g, {(x + ox, y + oy) for x in range(36, 46) for y in range(30, 46)})
    B.outline(g, colour_only=True)
    bark(g, P(ox, oy, *torso), ox + 18)
    kilt(g, P(ox, oy, *skirt))
    for lp in leg_polys:
        fungus(g, P(ox, oy, *lp))
    B.outline(g, colour_only=True)
    for ap in arm_polys:
        arm(g, P(ox, oy, *ap))
    skin(g, {(x, y) for x in range(B.N) for y in range(B.N)})
    B.reshadow(g, [(38, 84), (34, 88), (36, 86), (44, 78)])
    return g


def idle_body():
    ox, oy = BASE_AT["idle"]
    g = body(5, ox, oy, (12, 0, 33, 12),
             [(10, 11), (27, 9), (34, 16), (35, 33), (17, 33), (11, 22)],
             [(16, 33), (39, 33), (39, 45), (18, 45)],
             [[(3, 45), (22, 45), (22, 61), (1, 61)], [(22, 45), (35, 45), (35, 55), (22, 55)]],
             [[(0, 17), (17, 17), (17, 37), (0, 37)]])
    bark(g, P(ox, oy, (8, 21), (17, 21), (17, 31), (8, 31)), ox + 11)   # the bark bracer on his forearm
    B.layer(g, pauldron(69, 47, 6, 4))
    B.layer(g, head(61, 37))
    B.layer(g, pauldron(53, 49, 4, 3.5))
    B.layer(g, beard(52, 42))
    return g


def idle():
    g = idle_body()
    B.layer(g, staff(42, 90, 45, 25))
    B.paste(g, FIST, 41, 49)
    return finish(g, "idle")


def attack():
    ox, oy = BASE_AT["attack"]
    g = body(8, ox, oy, (5, 0, 26, 12),
             [(11, 12), (29, 12), (30, 31), (24, 33), (9, 33), (9, 22)],
             [(3, 32), (37, 32), (37, 45), (3, 45)],
             [[(0, 44), (15, 44), (14, 56), (0, 56)], [(19, 45), (40, 45), (40, 62), (22, 62)]],
             [[(28, 21), (40, 21), (40, 33), (28, 33)]])
    # the windup: the staff raised over his head toward the enemy from both fists behind his far shoulder
    B.layer(g, staff(84, 50, 30, 14))
    B.paste(g, FIST, 70, 44)
    B.layer(g, pauldron(62, 46, 6, 4))
    B.layer(g, head(54, 36, -8))
    B.layer(g, beard(45, 41))
    g = B.shear(g, 74, 91, -4, 0, 60)
    g = B.shear(g, 72, 91, 5, 61, 95)
    g = B.lean(g, 72, 30, -8)
    B.reshadow(g, [(30, 90), (26, 92), (28, 90), (36, 84)])
    return finish(g, "attack")


def cast():
    g = idle_body()
    # healing word: the staff raised high in the front fist, motes of light round the cap
    part = B.new()
    for y in range(32, 50):
        for d, k in ((-1, "G"), (0, "G"), (1, "g"), (2, "g")):
            part[y][44 + (y - 32) // 6 + d] = k
    B.layer(g, part)
    B.layer(g, staff(43, 72, 43, 12))
    B.paste(g, FIST, 41, 30)
    for i in range(10):
        a = math.radians(i * 36 + 10)
        x, y = int(round(43 + 13 * math.cos(a))), int(round(7 + 9 * math.sin(a)))
        if B.inside(x, y) and g[y][x] == ".":
            g[y][x] = "W" if i % 2 else "G"
            if i % 3 == 0 and B.inside(x, y - 1) and g[y - 1][x] == ".":
                g[y - 1][x] = "c"
    return finish(g, "cast")


def frames():
    return {"idle": idle(), "attack": attack(), "cast": cast()}


def main():
    fr = frames()
    os.makedirs(OUT, exist_ok=True)
    B.strip([B.to_image(fr[k], PAL) for k in fr]).save(os.path.join(OUT, "sprigg-battle.png"))
    print("wrote out/sprigg-battle.png", list(fr), "strays settled:", SETTLED)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        g = frames()[a[0]]
        box = [int(v) for v in a[1:5]] if len(a) >= 5 else [0, 0, 95, 95]
        print(B.ascii(g, *box))
    else:
        main()
