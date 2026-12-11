"""Sombra's attack-scene sprite, pass 1, kept as a record (the user sent it back, D-501: "Why does she have a dagger?
She's a spell caster"; pass 2 is sombra.py). 96x96, guest look, a reskin (D-103) on Shining Force II's Slade, thief
row: the tabaxi librarian of her guest map sprite (`tools/art-map/npc_sombra.py`, `GUEST_PAL`), with a blade (P-19).
Grammar: planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I sombra_pass1.py                    # writes out/sombra-battle-pass1.png (idle, attack, cast)
    python3 -I sombra_pass1.py idle 40 20 70 60   # ruled ASCII of a box of one frame
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402

OUT = os.path.join(HERE, "out")

# 12 colours, ink included, on the Mega Drive's 8 levels, after her guest map sprite (the slate fur). Shared tones:
# the fur's middle is the trousers and the blade's shade; the gold shade is the belt; white lights the fur's
# sheen, the blade's edge and the spell.
PAL = {
    "#": 0x000000,  # ink
    "K": 0xAAAACC,  # fur, lit (the slate sheen)
    "k": 0x666688,  # fur; the trousers; the blade's shade
    "d": 0x333344,  # fur, deep
    "Q": 0xAA8866,  # robe, lit
    "R": 0x775533,  # robe, umber
    "r": 0x442211,  # robe shadow
    "Y": 0xEECC44,  # gold: her eye, the trim, the hilt, the spell
    "y": 0xAA6622,  # gold shade, the belt
    "M": 0xCCCCEE,  # the blade
    "W": 0xEEEEEE,  # highlight
    "P": 0xCC6688,  # the inner ear, the nose
}

BASE_KEYS = {
    "#000000": "#", "#002442": "1", "#004984": "2",                  # blue gloves
    "#004900": "3", "#009221": "4", "#00DB42": "5",                  # the green tunic
    "#214942": "6", "#6B928C": "7", "#B5DBD6": "8",                  # grey fur
    "#6B4908": "9", "#B59252": "0", "#FFDB9C": "w", "#FFFFFF": "W",  # tan trousers and sleeves
}
BASE_FRAMES = {"idle": ("slade", 0), "attack": ("slade", 3), "cast": ("slade", 0)}
BASE_AT = {"idle": (27, 29), "attack": (16, 40), "cast": (27, 29)}
SETTLED = {}


def P(ox, oy, *pts):
    return B.poly_pts([(x + ox, y + oy) for x, y in pts])


def h(x, y, s=0):
    return ((x * 73856093) ^ (y * 19349663) ^ (s * 83492791)) & 0xFFFF


# ------------------------------------------------------------------ materials

def shaded(g, pts, mid, lit, dark, fold_every=0, fold_key="#", trim=None):
    """Flat-fill a region with `mid` (the base's inner lines inside go), lit down its left, dark down its right
    with a checker between, and fold creases every `fold_every` columns that run down and turn dark toward the
    bottom. `trim` keys the region's last two rows (a hem)."""
    B.flat(g, pts, mid)
    cells = [(x, y) for x, y in pts if B.inside(x, y) and g[y][x] == mid]
    rows, cols = {}, {}
    for x, y in cells:
        rows.setdefault(y, []).append(x)
        cols.setdefault(x, []).append(y)
    for x, y in cells:
        lo, hi = min(rows[y]), max(rows[y])
        u = (x - lo) / max(1, hi - lo)
        k = lit if u < 0.2 else (dark if u > 0.78 or (u > 0.6 and (x + y) % 2) else mid)
        if fold_every and (x + (y // 9)) % fold_every == 0 and 0.15 < u < 0.9:
            k = fold_key if y % 7 else dark
        bot = max(cols[x])
        if trim and y >= bot - 1:
            k = trim if y == bot - 1 or u < 0.3 else "y"
        g[y][x] = k
    return g


# ------------------------------------------------------------------ parts drawn new

def head(cx, cy):
    """Her cat's head from behind: a round slate skull lit on the crown, darker toward the back; two pointed ears,
    the near one (back) taller, the far one showing its pink inside at the front; the cheek's sliver at the front
    edge with a gold eye corner and two white whiskers. Returns a part."""
    part = B.new()
    for x, y in B.ellipse_pts(cx, cy, 7, 6.5):
        u, v = (x - cx) / 7, (y - cy) / 6.5
        k = "k"
        if v < -0.5 and u < 0.25:
            k = "W" if (x * 3 + y) % 7 == 0 else "K"
        elif u > 0.5 or v > 0.65:
            k = "d"
        elif u < -0.55:
            k = "K"
        elif (x - 2 * y) % 6 == 0:
            k = "d" if u > 0 else "K"
        part[y][x] = k
    ears = (((cx - 7, cy - 3), (cx - 5, cy - 12), (cx - 1, cy - 5)), ((cx + 1, cy - 5), (cx + 4, cy - 14), (cx + 7, cy - 3)))
    for j, tri in enumerate(ears):
        for x, y in B.poly_pts(list(tri)):
            u = (x - tri[0][0]) / max(1, tri[2][0] - tri[0][0])
            k = "K" if u < 0.35 else ("k" if u < 0.75 else "d")
            if j == 0 and u < 0.3 and y > tri[1][1] + 2:
                k = "P"
            part[y][x] = k
        # a crease of ink down the ear's back
        x0, y0 = tri[1]
        for t in range(3, 7):
            part[int(y0 + t)][int(x0 + 1 + t // 3)] = "#"
    # the cheek sliver at the front edge: lit fur, the eye's gold corner, the nose's pink tip
    ex, ey = int(cx - 7), int(cy + 1)
    for x, y, k in ((ex, ey - 1, "Y"), (ex, ey, "K"), (ex - 1, ey + 1, "K"), (ex - 1, ey + 2, "P"), (ex, ey + 2, "K"), (ex, ey + 3, "k")):
        part[y][x] = k
    return part


def whiskers(cx, cy):
    part = B.new()
    for dy, ln in ((1, 5), (3, 4)):
        for i in range(ln):
            part[cy + dy + i // 3][cx - 8 - i] = "W"
    return part


def collar(cx, cy):
    """Her hood, down and bunched at the neck: a roll of umber lit on top, a fold of shadow under it."""
    part = B.new()
    for x, y in B.ellipse_pts(cx, cy, 8, 3):
        v = (y - cy) / 3
        part[y][x] = "Q" if v < -0.3 else ("R" if v < 0.4 else "r")
    for x in range(int(cx - 5), int(cx + 6), 4):
        part[int(cy)][x] = "#"
    return part


def tail(pts):
    """Her tail: a slate curve 3 px thick through the given points, lit on its upper edge, curling at the tip."""
    part = B.new()
    path = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        path += B.line_pts(ax, ay, bx, by)
    for i, (x, y) in enumerate(path):
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (0, -1)):
            k = "K" if dy < 0 else ("d" if dy > 0 and dx else "k")
            if B.inside(x + dx, y + dy) and (part[y + dy][x + dx] == "." or k == "K"):
                part[y + dy][x + dx] = k
    return part


def blade(x0, y0, x1, y1):
    """Her blade, hilt (x0, y0) to point (x1, y1): a slim straight sword, a white edge on the lit side and the
    steel's shade on the other, a gold crossguard and grip. Returns a part."""
    part = B.new()
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    for x, y in B.line_pts(x0, y0, x1, y1):
        part[y][x] = "M"
        a, b = int(round(x - nx)), int(round(y - ny))
        if B.inside(a, b) and math.hypot(x - x0, y - y0) < L - 2:
            part[b][a] = "W"
        a, b = int(round(x + nx)), int(round(y + ny))
        if B.inside(a, b) and math.hypot(x - x0, y - y0) < L - 3:
            part[b][a] = "k"
    for t in range(-3, 4):    # the crossguard
        a, b = int(round(x0 + 2 * ux + nx * t)), int(round(y0 + 2 * uy + ny * t))
        part[b][a] = "Y" if t < 1 else "y"
    for t in range(-2, 2):    # the grip and pommel behind it
        a, b = int(round(x0 + ux * t)), int(round(y0 + uy * t))
        part[b][a] = "y" if t > -2 else "Y"
    return part


PAW = """
.####.
#KKkk#
#K#k##
#KKkd#
.#dd#.
"""

SPELL = """
...W...
..WYW..
.WYYYW.
..WYW..
...W...
"""


def finish(g, name):
    SETTLED[name] = B.settle(g, PAL)
    return g


# ------------------------------------------------------------------ frames

def body(i, ox, oy, erase_box, coat, trousers, arm_polys, feet_y):
    g = B.from_base("slade", i, BASE_KEYS, ox, oy)
    x0, y0, x1, y1 = erase_box
    B.erase(g, {(x + ox, y + oy) for x in range(x0, x1) for y in range(y0, y1)})
    B.outline(g, colour_only=True)
    shaded(g, P(ox, oy, *coat), "R", "Q", "r", fold_every=4, trim="Y")
    for tp in trousers:
        shaded(g, P(ox, oy, *tp), "k", "K", "d", fold_every=6)
    # the sleeves (tan in the base) to the robe; the gloves and the grey fur to slate fur
    B.recolor(g, {"9": "r", "0": "R", "w": "Q", "1": "d", "2": "k", "6": "d", "7": "k", "8": "K",
                  "3": "r", "4": "R", "5": "Q", "W": "W"})
    # the arms: slate fur, flat-filled and re-lit (the base's lines inside go), a crease at elbow and wrist
    for ap in arm_polys:
        shaded(g, P(ox, oy, *ap), "k", "K", "d", fold_every=4, fold_key="d")
    # bare feet: the paws' fur lit on the toes
    B.recolor(g, {"R": "k", "Q": "K", "r": "d"}, {(x, y) for x in range(B.N) for y in range(oy + feet_y, B.N)})
    return g


def idle_body():
    ox, oy = BASE_AT["idle"]
    g = body(0, ox, oy, (16, 0, 36, 12),
             [(17, 12), (30, 12), (36, 22), (37, 37), (40, 46), (10, 46), (14, 37), (18, 24)],
             [[(12, 46), (37, 46), (38, 49), (12, 49)]],
             [[(9, 14), (18, 14), (20, 28), (9, 28)], [(33, 14), (41, 14), (41, 30), (33, 30)]], 48)
    B.layer(g, tail([(60, 70), (68, 72), (75, 69), (79, 62), (78, 56), (75, 54)]))
    B.layer(g, collar(55, 42))
    B.layer(g, head(53, 35))
    B.layer(g, whiskers(53, 35))
    B.reshadow(g, [(26, 82), (22, 86), (24, 84), (32, 78)])
    return g


def idle():
    g = idle_body()
    B.layer(g, blade(71, 49, 60, 26))
    B.paste(g, PAW, 68, 47)
    return finish(g, "idle")


def attack():
    ox, oy = BASE_AT["attack"]
    g = body(3, ox, oy, (20, 0, 40, 11),
             [(28, 11), (46, 11), (58, 25), (62, 37), (30, 37), (30, 22)],
             [[(29, 37), (43, 37), (42, 43), (29, 43)], [(52, 37), (65, 37), (66, 43), (54, 43)]],
             [[(12, 12), (30, 12), (30, 23), (12, 23)], [(40, 11), (53, 9), (55, 21), (42, 21)]], 43)
    B.layer(g, tail([(70, 66), (78, 64), (84, 58), (86, 51), (84, 47)]))
    B.layer(g, collar(59, 53))
    B.layer(g, head(57, 46))
    B.layer(g, whiskers(57, 46))
    # her own lunge (the D-103 overlap fix): the body leaning 7 px further into the thrust, the front foot
    # 3 px forward, then the blade driven forward from the leading paw toward the enemy
    g = B.lean(g, 74, 40, -7)
    g = B.shear(g, 80, 91, -3, 0, 60)
    B.reshadow(g, [(20, 94), (26, 90)], y0=90)
    B.layer(g, blade(13, 56, 1, 52))
    B.paste(g, PAW, 10, 53)
    return finish(g, "attack")


def cast():
    g = idle_body()
    B.layer(g, blade(71, 49, 60, 26))
    B.paste(g, PAW, 68, 47)
    # magic missile: three darts of gold light loosed from her open far paw
    sparks = B.new()
    for x, y in ((18, 40), (8, 46), (14, 54)):
        B.paste(sparks, SPELL, x, y)
    B.layer(g, sparks)
    for x, y in ((26, 44), (25, 50), (22, 47)):
        g[y][x] = "Y"
    return finish(g, "cast")


def frames():
    return {"idle": idle(), "attack": attack(), "cast": cast()}


def main():
    fr = frames()
    os.makedirs(OUT, exist_ok=True)
    B.strip([B.to_image(fr[k], PAL) for k in fr]).save(os.path.join(OUT, "sombra-battle-pass1.png"))
    print("wrote out/sombra-battle-pass1.png", list(fr), "strays settled:", SETTLED)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        g = frames()[a[0]]
        box = [int(v) for v in a[1:5]] if len(a) >= 5 else [0, 0, 95, 95]
        print(B.ascii(g, *box))
    else:
        main()
