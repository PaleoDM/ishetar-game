"""Lady Rowena's attack-scene sprite (96x96), guest look, a reskin (D-103) on Shining Force II's Lemon: the paladin
of her guest map sprite (`tools/art-map/npc_rowena.py`, `GUEST_PAL`). Grammar: planning/design/battle-sprite-grammar.md.
Provenance: README.md.

    python3 -I rowena.py                    # writes out/rowena-battle.png (idle, attack, cast)
    python3 -I rowena.py idle 40 20 70 60   # ruled ASCII of a box of one frame
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402

OUT = os.path.join(HERE, "out")

# 14 colours, ink included, on the Mega Drive's 8 levels, after her guest map sprite. The plate runs four greys
# (its light is the highlight); the purple is the tabard and the cape; gold is the Lawbearer's scales, the locs'
# cuffs, the trim and the hilt. Shared tones: the plate's tones are also the sword's blade and the gauntlets; the
# plate's light is the spell's white core.
PAL = {
    "#": 0x000000,  # ink
    "A": 0xEEEEEE,  # plate, light (the highlight)
    "l": 0xCCCCEE,  # plate, lit
    "a": 0x8888AA,  # plate
    "g": 0x444466,  # plate, dark
    "Q": 0x8866CC,  # purple, lit
    "P": 0x6644AA,  # the imperial purple
    "p": 0x442266,  # purple shadow
    "Y": 0xEECC44,  # gold
    "y": 0xAA6622,  # gold shade
    "S": 0xCC8866,  # skin
    "s": 0x884422,  # skin shade
    "H": 0x6688CC,  # locs, lit (the navy's sheen)
    "h": 0x223366,  # locs
}

BASE_KEYS = {
    "#000000": "#", "#442200": "1", "#884400": "5", "#CC8844": "9",   # leather
    "#880000": "2", "#CC0000": "3", "#EE6666": "8",                   # the red plate and cape
    "#444466": "4", "#8888AA": "7", "#AAAACC": "0",                   # steel: shield face, gauntlets
    "#CC6600": "6", "#EECC22": "b", "#EEEEEE": "c",                   # gold, white
}
BASE_FRAMES = {"idle": ("lemon", 0), "attack": ("lemon", 3), "cast": ("lemon", 0)}
BASE_AT = {"idle": (30, 24), "attack": (26, 25), "cast": (30, 24)}
SETTLED = {}


def P(ox, oy, *pts):
    return B.poly_pts([(x + ox, y + oy) for x, y in pts])


def h(x, y, s=0):
    return ((x * 73856093) ^ (y * 19349663) ^ (s * 83492791)) & 0xFFFF


# ------------------------------------------------------------------ materials

def plate(g, pts, band=6):
    """Silver plate redrawn: flat, lit on the left and dark on the right, in lames: an ink line every `band` rows
    with the row under it catching the light. The base's inner lines inside go."""
    B.flat(g, pts, "a")
    cells = [(x, y) for x, y in pts if B.inside(x, y) and g[y][x] == "a"]
    rows = {}
    for x, y in cells:
        rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        lo, hi = min(xs), max(xs)
        for x in xs:
            u = (x - lo) / max(1, hi - lo)
            k = "l" if u < 0.25 else ("g" if u > 0.8 or (u > 0.62 and (x + y) % 2) else "a")
            if y % band == 0:
                k = "#"
            elif y % band == 1:
                k = "A" if u < 0.4 else "l" if u < 0.7 else "a"
            elif (y // band) % 2 and abs(u - 0.55) < 0.05:
                k = "#"
            elif y % band == band - 1 and u > 0.3:
                k = "g"
            g[y][x] = k
    return g


def cape(g, pts, emblem=None):
    """The imperial purple cape: flat, folds falling from the shoulders (a dark crease and a lit crest every 5
    columns, bending outward as they fall), a gold trim at the hem; the Lawbearer's scales in gold on the back."""
    B.flat(g, pts, "P")
    cells = [(x, y) for x, y in pts if B.inside(x, y) and g[y][x] == "P"]
    cols = {}
    for x, y in cells:
        cols.setdefault(x, []).append(y)
    top = min(y for _, y in cells)
    for x, y in cells:
        c = (x - (y - top) // 10) % 5
        k = "p" if c == 0 else ("Q" if c == 1 and y % 3 else "P")
        if c == 0 and (y - top) > 12 and y % 4 == 0:
            k = "#"
        if y >= max(cols[x]) - 1:
            k = "Y" if y == max(cols[x]) - 1 else "y"
        g[y][x] = k
    if emblem:
        ex, ey = emblem
        B.paste(g, SCALES, ex, ey)
    return g


SCALES = """
...#Y#...
.YYYYYYY.
..#.Y.#..
.Y..Y..Y.
YYY.Y.YYY
.y..Y..y.
...YYY...
"""


def locs_head(cx, cy):
    """Her head from behind: navy locs as ropes hanging from the crown (the lit tone on every other column), gathered
    high in gold cuffs into a tail that rises and falls back over her shoulder; the pointed ear and the cheek's
    sliver of deep brown skin at the front (left). Returns a part."""
    part = B.new()
    hx, hy = cx + 1, cy - 8      # the tie at the crown: every strand runs up to it
    for x, y in B.ellipse_pts(cx, cy, 6.5, 7):
        u, v = (x - cx) / 6.5, (y - cy) / 7
        if v > 0.55 - 0.25 * abs(u):
            # the nape under the hairline: her hair is pulled up, so the back of her neck shows
            k = "S" if u < 0.2 else "s"
            if v < 0.7 - 0.25 * abs(u):
                k = "#"
        else:
            a = math.degrees(math.atan2(x + 0.5 - hx, y + 0.5 - hy))
            c = int((a + 90) / 13) % 3
            p = ((a + 90) / 13) % 1
            k = "#" if (c == 0 and p < 0.3 and v > -0.5) else ("H" if 0.3 < p < 0.7 else "h")
            if u > 0.4 and k == "H" and (x + y) % 2:
                k = "h"
        part[y][x] = k
    # the cheek sliver and the pointed ear, up and back, at the front edge
    for x, y, k in ((cx - 7, cy + 1, "S"), (cx - 7, cy + 2, "S"), (cx - 7, cy + 3, "s"), (cx - 6, cy + 4, "s"),
                    (cx - 7, cy - 1, "S"), (cx - 8, cy - 2, "S"), (cx - 8, cy - 3, "S"), (cx - 7, cy - 2, "s"),
                    (cx - 8, cy - 4, "s")):
        part[int(y)][int(x)] = k
    # the high tail: cuffs at the crown, then the locs rising and falling back over the near shoulder
    path = [(cx + 1, cy - 7), (cx + 2, cy - 11), (cx + 5, cy - 13), (cx + 9, cy - 11), (cx + 12, cy - 5),
            (cx + 14, cy + 3), (cx + 15, cy + 12), (cx + 14, cy + 20)]
    pts = []
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        pts += B.line_pts(int(ax), int(ay), int(bx), int(by))
    for i, (x, y) in enumerate(pts):
        w = 3 if i < len(pts) - 6 else 2
        for d in range(-w // 2, w - w // 2 + 1):
            a, b = x + d, y
            if B.inside(a, b):
                part[b][a] = "H" if (a + (i // 4)) % 2 else "h"
    for i in (1, 4):    # the gold cuffs
        x, y = pts[i]
        for d in range(-2, 3):
            part[y][x + d] = "Y" if d < 1 else "y"
    return part


def sword(x0, y0, x1, y1):
    """Her longsword, grip end (x0, y0) to point (x1, y1): a broad steel blade with a white edge and a fuller,
    a gold crossguard and grip. Returns a part."""
    part = B.new()
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    gx, gy = x0 + ux * 6, y0 + uy * 6        # the crossguard
    for t in range(0, int(L)):
        x, y = x0 + ux * t, y0 + uy * t
        if t < 6:
            part[int(round(y))][int(round(x))] = "y" if t % 2 else "Y"
            continue
        for d, k in ((-1, "A"), (0, "a" if t % 5 else "g"), (1, "l"), (2, "g")):
            if t > L - 3 and d in (-1, 2):
                continue
            a, b = int(round(x + nx * d)), int(round(y + ny * d))
            if B.inside(a, b):
                part[b][a] = k
    for d in range(-4, 5):
        a, b = int(round(gx + nx * d)), int(round(gy + ny * d))
        part[b][a] = "Y" if d < 2 else "y"
    return part


def arm(g, sx, sy, ex, ey, wx, wy):
    """A plate arm from shoulder to elbow to wrist: 4 px thick, lit on its upper edge, a couter at the elbow.
    Returns a part."""
    part = B.new()
    for (ax, ay), (bx, by) in (((sx, sy), (ex, ey)), ((ex, ey), (wx, wy))):
        for x, y in B.line_pts(ax, ay, bx, by):
            for d in range(-2, 2):
                steep = abs(by - ay) > abs(bx - ax)
                a, b = (x + d, y) if steep else (x, y + d)
                part[b][a] = "l" if d == -2 else ("a" if d < 1 else "g")
    for a, b in B.ellipse_pts(ex + 0.5, ey + 0.5, 2.2, 2.2):
        part[b][a] = "A" if b < ey else "a"
    return part


FISTS = """
.#####.
#lAla##
#a#a#a#
#aaagg#
.#####.
"""

OPEN_HAND = """
.#.#.#.
#l#A#l#
#a#a#a#
#aaaaa#
#laagg#
.#####.
"""

GLOW = """
....Y....
.Y..Y..Y.
..Y.A.Y..
...YAY...
YYAAAAAYY
...YAY...
..Y.A.Y..
.Y..Y..Y.
....Y....
"""


def finish(g, name):
    SETTLED[name] = B.settle(g, PAL)
    return g


# ------------------------------------------------------------------ frames

def body(i, ox, oy, erase_boxes, torso, cape_poly, emblem, legs, boots_y):
    g = B.from_base("lemon", i, BASE_KEYS, ox, oy)
    for x0, y0, x1, y1 in erase_boxes:
        B.erase(g, {(x + ox, y + oy) for x in range(x0, x1) for y in range(y0, y1)})
    B.outline(g, colour_only=True)
    plate(g, P(ox, oy, *torso))
    for lp in legs:
        plate(g, P(ox, oy, *lp), band=7)
    B.recolor(g, {"1": "g", "5": "a", "9": "l", "2": "g", "3": "a", "8": "l", "4": "g", "7": "a", "0": "l",
                  "6": "y", "b": "Y", "c": "A"})
    cape(g, P(ox, oy, *cape_poly), emblem)
    return g


def idle_body(sword_arm=True):
    ox, oy = BASE_AT["idle"]
    g = body(0, ox, oy, [(17, 0, 32, 10), (0, 7, 16, 34)],
             [(16, 9), (31, 9), (30, 34), (16, 34)],
             [(24, 11), (36, 11), (40, 20), (40, 56), (31, 57), (24, 40)], (60, 44),
             [[(13, 36), (31, 36), (30, 56), (14, 56)]], 56)
    B.layer(g, locs_head(55, 28))
    B.reshadow(g, [(36, 86), (32, 90), (34, 88), (40, 82)])
    return g


def idle():
    g = idle_body()
    # on guard: both hands on the hilt before her, the blade's point raised toward the enemy
    B.layer(g, arm(g, 49, 38, 42, 46, 38, 52))
    B.layer(g, sword(39, 56, 26, 18))
    B.paste(g, FISTS, 34, 50)
    return finish(g, "idle")


def attack():
    ox, oy = BASE_AT["attack"]
    g = body(3, ox, oy, [(20, 1, 34, 13), (0, 0, 19, 27)],
             [(16, 11), (33, 11), (33, 30), (17, 30)],
             [(17, 30), (28, 30), (29, 61), (16, 61)], None,
             [[(0, 31), (17, 31), (16, 62), (0, 62)], [(28, 30), (51, 30), (50, 64), (30, 64)]], 60)
    B.layer(g, locs_head(53, 32))
    # the far arm forward, the gauntlet open to ward; the sword raised high behind her for the cut
    B.layer(g, arm(g, 44, 41, 36, 44, 29, 41))
    B.paste(g, OPEN_HAND, 24, 36)
    B.layer(g, sword(84, 48, 66, 8))
    B.paste(g, FISTS, 80, 45)
    # her own cut (the D-103 overlap fix): the body leaning 7 px into it, the front foot 3 px forward and the
    # back foot 4 px back, a shallow new shadow
    g = B.shear(g, 74, 91, -3, 0, 46)
    g = B.shear(g, 72, 91, 4, 50, 95)
    g = B.lean(g, 72, 30, -7)
    B.reshadow(g, [(20, 90), (24, 86)], y0=90)
    return finish(g, "attack")


def cast():
    g = idle_body()
    # cure wounds: the far hand raised high and open, the Lawbearer's gold light in it; the sword lowered at her side
    B.layer(g, sword(66, 58, 74, 88))
    B.layer(g, arm(g, 49, 38, 43, 30, 40, 20))
    B.paste(g, OPEN_HAND, 36, 14)
    glow = B.new()
    B.paste(glow, GLOW, 35, 3)
    B.layer(g, glow)
    return finish(g, "cast")


def frames():
    return {"idle": idle(), "attack": attack(), "cast": cast()}


def main():
    fr = frames()
    os.makedirs(OUT, exist_ok=True)
    B.strip([B.to_image(fr[k], PAL) for k in fr]).save(os.path.join(OUT, "rowena-battle.png"))
    print("wrote out/rowena-battle.png", list(fr), "strays settled:", SETTLED)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        g = frames()[a[0]]
        box = [int(v) for v in a[1:5]] if len(a) >= 5 else [0, 0, 95, 95]
        print(B.ascii(g, *box))
    else:
        main()
