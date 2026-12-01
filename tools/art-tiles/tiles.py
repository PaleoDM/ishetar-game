"""The Ishetar terrain tileset, pass 1: every tile id the maps use, as 24x24 keyed grids.

    python3 -I tiles.py            # prints each tile's colour count and base share
    python3 -I tiles.py grass 0    # prints one variant as rows

Original drawing (no SF2 tile is a base): the rules come from planning/design/tile-grammar.md.
Each builder returns variants (interchangeable at every seam) and, where a tile meets other terrain,
edge overlays keyed by side with the neighbour ids that trigger them.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import N, T, PAL, rng, scatter

# ---------------------------------------------------------------- ground: grass family

TUFTS = [
    ["e.e", "cec", ".c."],
    [".e.e.", "ecece", ".c.c."],
    ["e..", "ce.", ".c."],
    ["..e", ".ec", ".c."],
    [".e..", "ece.", ".cfe", "..c."],
]
SPECKS = "cccce"


def grass(seed, tufts=7, specks=11, glints=2, patch=False):
    r = rng(seed)
    t = T("d")
    if patch:  # a darker clump of thicker grass
        x0, y0 = r.randint(3, 13), r.randint(3, 13)
        for dy in range(5):
            for dx in range(7):
                if ((dx - 3) / 3.5) ** 2 + ((dy - 2) / 2.5) ** 2 < 1 and r.random() < 0.6:
                    t.set(x0 + dx, y0 + dy, "c")
        for dx in range(0, 8, 2):
            t.set(x0 + dx + r.randint(0, 1), y0 + r.randint(0, 1), "e")
    for (x, y) in scatter(r, tufts, 5, 4, 6.5):
        p = r.choice(TUFTS)
        t.stamp(p, x + r.randint(0, 5 - len(p[0])), y)
    for _ in range(specks):
        x, y = r.randrange(N), r.randrange(N)
        if t.get(x, y) == "d" and all(t.get(x + dx, y + dy, True) == "d" for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            t.set(x, y, r.choice(SPECKS))
    for _ in range(glints):
        x, y = r.randrange(N), r.randrange(N)
        if t.get(x, y) == "d":
            t.set(x, y, "f")
    return t


FLOWER = {
    "white": [".S.", "SPS", ".c."],
    "pink": [".W.", "WPW", ".c."],
    "violet": [".X.", "XSX", ".c."],
    "yellow": [".P.", "PSP", ".c."],
}


def flowers(seed, kinds):
    r = rng(seed)
    t = grass(seed + 50, tufts=4, specks=7, glints=1)
    pts = scatter(r, 5, 3, 3, 7, margin=1)
    for i, (x, y) in enumerate(pts):
        t.stamp(FLOWER[kinds[i % len(kinds)]], x, y)
    for (x, y) in scatter(r, 4, 1, 2, 4, taken=[(x + 1.5, y + 1.5) for x, y in pts]):
        t.set(x, y, r.choice("SP"))
        t.set(x, y + 1, "c")
    return t


# ---------------------------------------------------------------- crowns and boulders (outlined objects)

def outline(t, mask, ink="#"):
    """SF2 sprite rule: a 1 px 4-connected outline around the mask."""
    for y in range(N):
        for x in range(N):
            if (x, y) in mask:
                continue
            if any((x + dx, y + dy) in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                t.set(x, y, ink)


def blob_mask(r, cx, cy, rx, ry, bumps, bump_r):
    m = set()
    circles = [(cx, cy, rx, ry)]
    for k in range(bumps):
        a = 2 * math.pi * k / bumps + r.uniform(-0.3, 0.3)
        circles.append((cx + math.cos(a) * rx * 0.78, cy + math.sin(a) * ry * 0.78, bump_r, bump_r))
    for y in range(N):
        for x in range(N):
            for (ux, uy, ax, ay) in circles:
                if ((x + 0.5 - ux) / ax) ** 2 + ((y + 0.5 - uy) / ay) ** 2 <= 1:
                    m.add((x, y))
                    break
    return m


def shade_balls(t, mask, r, ramp, spacing, ball_r, gw=0.55, bias=0.0, box=None):
    """Fill a mask with overlapping lit 'balls' (leaf clumps, stone lumps): each lit upper-left,
    shaded lower-right, on top of a global light from the upper left."""
    xs = [p[0] for p in mask]
    ys = [p[1] for p in mask]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = max(1, (x1 - x0) / 2), max(1, (y1 - y0) / 2)
    balls = []
    yy = y0 - 1
    row = 0
    while yy <= y1 + 1:
        xx = x0 - 1 + (spacing / 2 if row % 2 else 0)
        while xx <= x1 + 1:
            balls.append((xx + r.uniform(-1, 1), yy + r.uniform(-1, 1)))
            xx += spacing
        yy += spacing * 0.8
        row += 1
    n = len(ramp)
    for (x, y) in mask:
        g = -((x - cx) / rx * 0.55 + (y - cy) / ry * 0.85)          # global light
        best = None
        for (bx, by) in balls:  # the ball drawn on top is the lowest one covering the pixel
            d2 = (x - bx) ** 2 + (y - by) ** 2
            if d2 <= ball_r * ball_r and (best is None or by > best[1]):
                best = (bx, by)
        if best is None:
            loc = -0.6
        else:
            ox, oy = (x - best[0]) / ball_r, (y - best[1]) / ball_r
            loc = -(ox * 0.6 + oy * 0.8)
        v = gw * g + (1 - gw) * loc + bias
        i = int(round((v + 1) / 2 * (n - 1)))
        t.set(x, y, ramp[max(0, min(n - 1, i))])


def crown(t, r, mask, ramp="abcdef"):
    shade_balls(t, mask, r, ramp, spacing=4.2, ball_r=2.9, gw=0.5, bias=0.05)
    outline(t, mask)
    # deepest crevices go to ink, as the sprites' inner lines
    for (x, y) in mask:
        if t.get(x, y) == ramp[0] and r.random() < 0.35:
            t.set(x, y, "#")


def tree(seed, cx=12.0, rx=10.4, ry=7.8, cy=8.7, bumps=8, lo=1, hi=22):
    r = rng(seed)
    t = grass(seed + 7, tufts=3, specks=5, glints=0)
    tx = int(round(cx)) - 2  # trunk follows the crown
    # shadow on the grass, then trunk, then the crown
    for y in range(18, 24):
        for x in range(N):
            if ((x + 0.5 - (cx + 0.5)) / 9.5) ** 2 + ((y + 0.5 - 20.5) / 3.2) ** 2 <= 1:
                t.set(x, y, "b" if ((x + 0.5 - (cx + 1)) / 6.5) ** 2 + ((y + 0.5 - 20.7) / 2.2) ** 2 > 1 else "a")
    trunk = {(x, y) for x in range(tx, tx + 4) for y in range(14, 21)} | {(tx - 1, 20), (tx + 4, 20)}
    for (x, y) in trunk:
        t.set(x, y, "M" if x <= tx else ("L" if x <= tx + 2 else "J"))
    t.set(tx + 1, 18, "J"); t.set(tx + 2, 16, "M")
    mask = blob_mask(r, cx, cy, rx, ry, bumps=bumps, bump_r=r.uniform(3.0, 3.6))
    mask = {(x, y) for (x, y) in mask if lo <= x <= hi and 1 <= y <= 18}
    outline(t, trunk - mask)
    crown(t, r, mask)
    return t


def conifer(seed, cx=12):
    """A dark fir: three tiers, each wider than the one above, the tier edges notched."""
    r = rng(seed)
    t = grass(seed + 9, tufts=3, specks=5, glints=0)
    for y in range(19, 24):
        for x in range(N):
            if ((x + 0.5 - (cx + 1.5)) / 7.5) ** 2 + ((y + 0.5 - 21) / 2.6) ** 2 <= 1:
                t.set(x, y, "b")
    trunk = {(x, y) for x in range(cx - 1, cx + 2) for y in range(16, 21)}
    for (x, y) in trunk:
        t.set(x, y, "M" if x == cx - 1 else ("L" if x == cx else "J"))
    mask = set()
    tiers = [(1, 7, 1.0, 5.2), (5, 12, 2.5, 7.6), (9, 18, 3.5, 10.0)]
    for (y0, y1, w0, w1) in tiers:
        for y in range(y0, y1 + 1):
            hw = w0 + (w1 - w0) * (y - y0) / (y1 - y0)
            jag = 1 if (y - y0) % 3 == 2 else 0
            for x in range(N):
                if abs(x + 0.5 - (cx + 0.5)) <= hw - jag:
                    mask.add((x, y))
    shade_balls(t, mask, r, "abcde", spacing=3.4, ball_r=2.3, gw=0.6, bias=-0.05)
    outline(t, mask)
    outline(t, trunk - mask)
    for (x, y) in mask:
        if t.get(x, y) == "a" and r.random() < 0.4:
            t.set(x, y, "#")
    return t


def bush_on(t, r, cx, cy, rx, ry):
    m = blob_mask(r, cx, cy, rx, ry, bumps=6, bump_r=min(rx, ry) * 0.55)
    m = {(x, y) for (x, y) in m if 1 <= x <= 22 and 1 <= y <= 22}
    # small shadow below-right
    for (x, y) in m:
        for (sx, sy) in ((x + 1, y + 2), (x, y + 2)):
            if (sx, sy) not in m and t.get(sx, sy) in ("d", "e", "c", "f"):
                t.set(sx, sy, "b")
    shade_balls(t, m, r, "abcde", spacing=3.4, ball_r=2.3, gw=0.5, bias=0.12)
    outline(t, m)
    for (x, y) in m:
        if t.get(x, y) == "a" and r.random() < 0.3:
            t.set(x, y, "#")
        elif t.get(x, y) == "e" and r.random() < 0.12:
            t.set(x, y, "f")
    return m


def forest(seed, layout):
    r = rng(seed)
    t = grass(seed + 3, tufts=4, specks=6, glints=1)
    for (cx, cy, rx, ry) in layout:
        bush_on(t, r, cx, cy, rx, ry)
    return t


def boulder_on(t, r, cx, cy, rx, ry, moss=True):
    m = blob_mask(r, cx, cy, rx, ry, bumps=5, bump_r=min(rx, ry) * 0.6)
    m = {(x, y) for (x, y) in m if 1 <= x <= 22 and 1 <= y <= 21}
    ys = [y for _, y in m]
    for (x, y) in m:  # contact shadow
        for (sx, sy) in ((x + 1, y + 1), (x + 1, y + 2), (x, y + 2)):
            if (sx, sy) not in m and t.get(sx, sy) in ("d", "e", "c", "f", "S", "P"):
                t.set(sx, sy, "b")
    shade_balls(t, m, r, "opqrs", spacing=5.5, ball_r=4.2, gw=0.7, bias=-0.05)
    outline(t, m)
    # a crack or two, in ink, running down from a lit edge
    for _ in range(2):
        pts = sorted(m)
        x, y = r.choice([p for p in pts if p[1] < min(ys) + (max(ys) - min(ys)) * 0.6])
        for _ in range(r.randint(3, 5)):
            if (x, y) in m:
                t.set(x, y, "n")
            x += r.choice((0, 1, 1)); y += 1
    if moss:
        top = min(ys)
        for (x, y) in m:
            if y <= top + 1 and t.get(x, y) in ("r", "s", "q") and r.random() < 0.55:
                t.set(x, y, r.choice("cde"))
    return m


def rock(seed, layout):
    r = rng(seed)
    t = grass(seed + 11, tufts=3, specks=6, glints=0)
    for (cx, cy, rx, ry) in layout:
        boulder_on(t, r, cx, cy, rx, ry)
    return t


def rubble(seed):
    """Broken wall stone on bare grey-brown earth. No grass in the tile, so it sits on a cave floor
    as well as outdoors, where the grass fringe (an edge) blends it into the meadow."""
    r = rng(seed)
    t = T("u")
    for _ in range(46):
        x, y = r.randrange(N), r.randrange(N)
        t.set(x, y, r.choice("ttjjv"))
    stones = [(5, 4), (4, 3), (6, 4), (4, 4), (3, 3), (5, 3)]
    for (x, y) in scatter(r, 6, 7, 6, 6.5, margin=1):
        w, h = r.choice(stones)
        cells = {(x + dx, y + dy) for dx in range(w) for dy in range(h)}
        if r.random() < 0.6:
            cells.discard((x + w - 1, y))  # a broken corner
        for (px, py) in cells:
            t.set(px + 1, py + 1, "U")  # shadow below-right
        for (px, py) in cells:
            lit = (px == x) or (py == y)
            t.set(px, py, "x" if (lit and r.random() < 0.8) else ("v" if (px == x + w - 1 or py == y + h - 1) else "w"))
        outline(t, cells, ink="U")
    for (x, y) in scatter(r, 5, 1, 1, 4):  # chips
        if t.get(x, y) in ("u", "t", "j"):
            t.set(x, y, "w")
    return t


# ---------------------------------------------------------------- ground: earth and stone

PEBBLES = [["ml", ".j"], [".ml", "mlj", ".jj"], ["lj"], ["m", "j"]]


def path(seed, pebbles=6, grains=16):
    r = rng(seed)
    t = T("k")
    for (x, y) in scatter(r, pebbles, 3, 3, 5.5):
        t.stamp(r.choice(PEBBLES), x, y)
    for _ in range(grains):
        x, y = r.randrange(N), r.randrange(N)
        if t.get(x, y) == "k":
            t.set(x, y, r.choice("jjjjlli"))
    for (x, y) in scatter(r, 3, 2, 2, 8):  # small dark clods
        t.stamp(["ij", "j."], x, y, only=("k",))
    return t


def cobble(seed):
    """Rounded setts in courses 6 high; odd courses offset 3. The one sett that crosses the tile's
    side edge is drawn the same in every variant, so variants meet without a seam."""
    r = rng(seed)
    t = T("o")
    courses = [(0, 6), (6, 6), (12, 6), (18, 6)]
    for ci, (y0, h) in enumerate(courses):
        if ci % 2 == 0:
            cuts = [0, 6, 12, 18]
        else:
            cuts = [3, 9, 15, 21]
        for j, x0 in enumerate(cuts):
            crossing = (x0 + 6 > N)
            rr = rng(1000 + ci * 10 + j) if crossing else r
            body = rr.choice("qqqp")
            lit = "r" if body == "q" else "q"
            shd = "p" if body == "q" else "o"
            w = 5
            hh = h - 1
            inset = rr.choice((0, 0, 1))
            for dy in range(inset, hh):
                for dx in range(w):
                    corner = (dx in (0, w - 1)) and (dy in (inset, hh - 1))
                    if corner:
                        continue
                    c = body
                    if dy == inset or dx == 0:
                        c = lit
                    if dy == hh - 1 or dx == w - 1:
                        c = shd
                    t.set(x0 + dx, y0 + dy, c, wrap=True)
            if rr.random() < 0.3:
                t.set(x0 + 1, y0 + inset + 1, "s", wrap=True)
            if rr.random() < 0.15 and not crossing:
                t.set(x0 + 2, y0 + 3, shd, wrap=True)
                t.set(x0 + 3, y0 + 2, shd, wrap=True)
    return t


def slabs(base, lit, shd, grout, size=12, seed=0, veins=None):
    r = rng(seed)
    t = T(base)
    for sy in range(0, N, size):
        for sx in range(0, N, size):
            for i in range(size):
                t.set(sx + i, sy, grout)
                t.set(sx, sy + i, grout)
                if 0 < i < size:
                    t.set(sx + i, sy + 1, lit)
                    t.set(sx + 1, sy + i, lit)
                    t.set(sx + i, sy + size - 1, shd)
                    t.set(sx + size - 1, sy + i, shd)
            t.set(sx + 1, sy + size - 1, base); t.set(sx + size - 1, sy + 1, base)
            if veins:
                x, y = sx + r.randint(3, 6), sy + r.randint(2, 4)
                for _ in range(r.randint(3, 6)):
                    if 2 <= x - sx <= size - 3 and 2 <= y - sy <= size - 3:
                        t.set(x, y, veins)
                    x += r.choice((-1, 1, 1)); y += 1
    return t


def holy(seed):
    """Cream flagstones; a gold rosette at every slab junction (tile corners and centre)."""
    r = rng(seed)
    t = slabs("w", "x", "v", "u", seed=seed, veins="v" if seed % 2 else None)
    for _ in range(14):
        x, y = r.randint(2, 21), r.randint(2, 21)
        if t.get(x, y) == "w":
            t.set(x, y, r.choice("vvx"))
    ros = [".R.", "RPQ", ".Q."]
    t.stamp(ros, 11, 11)
    for (x, y) in ((-1, -1), (23, -1), (-1, 23), (23, 23)):
        t.stamp(ros, x, y, wrap=True)
    return t


def shrine_floor(seed):
    """Polished slabs in a two-tone checker that continues across tiles."""
    t = slabs("r", "s", "q", "o", seed=seed, veins="q")
    dark = slabs("q", "r", "p", "o", seed=seed + 1, veins="p")
    for y in range(N):
        for x in range(N):
            if (x // 12 + y // 12) % 2 == 1:
                t.set(x, y, dark.get(x, y))
    return t


def water(frame, seed):
    """Deep blue with short lit ripples; frame 1 moves each ripple 1 px along and swaps its glint."""
    r = rng(seed)
    t = T("F")
    for _ in range(26):  # darker swell texture
        x, y = r.randrange(N), r.randrange(N)
        t.set(x, y, "E")
    pts = scatter(r, 7, 6, 2, 5.5, margin=1)
    for i, (x, y) in enumerate(pts):
        ln = r.randint(3, 5)
        dirn = 1 if i % 2 == 0 else -1
        sx = x + (dirn if frame else 0)
        sx = max(1, min(N - 1 - ln, sx))
        for dx in range(ln):
            t.set(sx + dx, y, "G")
            t.set(sx + dx, y + 1, "E")
        t.set(sx + (ln - 1 if frame else 0), y, "H")
        if i % 3 == 0:
            t.set(sx + ln // 2, y - 1, "H" if frame else "G")
    for (x, y) in scatter(r, 3, 1, 1, 6, taken=[(x + 3, y + 1) for x, y in pts]):
        t.set(x, y, "I" if frame == (x % 2) else "H")
    return t


def bridge():
    """Planks run across (for a north-south crossing), 4 px boards."""
    t = T("N")
    for b in range(6):
        y = b * 4
        for x in range(N):
            t.set(x, y, "O")
            t.set(x, y + 3, "J")
            if (x + b * 7) % 11 == 0:
                t.set(x, y + 1, "M")
        for x in ((b * 9 + 3) % 24, (b * 9 + 15) % 24):
            t.set(x, y + 1, "L"); t.set(x, y + 2, "L")
    return t


# ---------------------------------------------------------------- built: walls, roofs, doors, floors

def masonry(seed, moss=False, crack=False):
    """Warm limestone in running bond: courses 6 high, blocks 12 wide, joints offset 6."""
    r = rng(seed)
    t = T("v")
    for ci in range(4):
        y0 = ci * 6
        off = 0 if ci % 2 == 0 else 6
        for j in range(3):
            x0 = off + j * 12
            tone = r.choice("vvvvwu")
            lit = "x" if tone in "vw" else "v"
            shd = "u" if tone in "vw" else "t"
            for dy in range(6):
                for dx in range(12):
                    x, y = x0 + dx, y0 + dy
                    if dy == 5 or dx == 11:
                        c = "t"
                    elif dy == 0 or dx == 0:
                        c = lit
                    elif dy == 4 or dx == 10:
                        c = shd
                    else:
                        c = tone
                    t.set(x, y, c, wrap=True)
            for _ in range(2):  # pits
                px, py = x0 + r.randint(2, 9), y0 + r.randint(1, 3)
                t.set(px, py, shd, wrap=True)
    if crack:
        x, y = r.randint(4, 18), r.randint(1, 8)
        for _ in range(7):
            t.set(x, y, "t", wrap=True)
            x += r.choice((-1, 0, 1)); y += 1
    if moss:
        for x in range(N):
            if r.random() < 0.45:
                t.set(x, 23 - (1 if r.random() < 0.3 else 0), r.choice("cdb"))
    return t


def roof(seed):
    """Clay tiles in courses 4 high, each tile 4 wide, offset 2 per course; lit at its top-left."""
    r = rng(seed)
    t = T("A")
    for ci in range(6):
        y0 = ci * 4
        off = 0 if ci % 2 == 0 else 2
        for j in range(6):
            x0 = off + j * 4
            weathered = r.random() < 0.12
            body = "z" if weathered else "A"
            for dy in range(4):
                for dx in range(4):
                    if dy == 3:
                        c = "y" if dx in (0, 3) else "z"
                    elif dx == 3:
                        c = "z"
                    elif dy == 0 and dx <= 1:
                        c = "C" if (dx == 0 and not weathered) else "B"
                    elif dx == 0:
                        c = "B" if not weathered else "A"
                    else:
                        c = body
                    t.set(x0 + dx, y0 + dy, c, wrap=True)
    return t


def door():
    t = masonry(4)
    # opening x 5..18, rows 6..23; stone jambs and a lintel
    for y in range(4, 24):
        t.set(4, y, "x"); t.set(19, y, "u")
        t.set(3, y, "t"); t.set(20, y, "t")
    for x in range(3, 21):
        t.set(x, 3, "t"); t.set(x, 4, "x"); t.set(x, 5, "w")
    t.set(11, 5, "x"); t.set(12, 5, "x"); t.set(10, 4, "t"); t.set(13, 4, "t")  # keystone
    for y in range(6, 24):
        for x in range(5, 19):
            plank = (x - 5) % 4
            c = "N" if plank == 0 else ("L" if plank == 3 else "M")
            t.set(x, y, c)
        t.set(5, y, "J")
        t.set(18, y, "J")
    for x in range(5, 19):
        t.set(x, 6, "J")
    for by in (9, 18):  # iron bands with studs
        for x in range(6, 18):
            t.set(x, by, "o")
            t.set(x, by + 1, "n")
        for x in (7, 11, 15):
            t.set(x, by, "r")
    t.set(15, 13, "P"); t.set(16, 14, "Q"); t.set(14, 14, "Q"); t.set(15, 15, "R")  # ring
    t.set(15, 14, "J")
    for x in range(5, 19):
        t.set(x, 23, "u")
    return t


def floor(seed):
    r = rng(seed)
    t = T("M")
    for b in range(4):
        y = b * 6
        for x in range(N):
            t.set(x, y, "N")
            t.set(x, y + 5, "J")
        joint = (b * 11 + 5) % 24
        for dy in range(1, 5):
            t.set(joint, y + dy, "J")
            t.set((joint + 1) % 24, y + dy, "N")
        for _ in range(3):  # grain
            gx, gy = r.randrange(N), y + r.randint(1, 4)
            for dx in range(r.randint(2, 4)):
                if t.get((gx + dx) % 24, gy) == "M":
                    t.set((gx + dx) % 24, gy, "L")
    return t


def cave_floor(seed):
    r = rng(seed)
    t = T("u")
    for _ in range(40):
        x, y = r.randrange(N), r.randrange(N)
        t.set(x, y, r.choice("ttth"))
    for (x, y) in scatter(r, 4, 2, 2, 7):
        t.stamp(["v.", "ut"], x, y)
    return t


def cave_wall(seed):
    r = rng(seed)
    t = T("o")
    m = {(x, y) for x in range(N) for y in range(N)}
    shade_balls(t, m, r, "Unop", spacing=6.0, ball_r=4.6, gw=0.0, bias=-0.1)
    for _ in range(3):  # crevices
        x, y = r.randrange(N), r.randrange(N)
        for _ in range(r.randint(3, 6)):
            t.set(x, y, "#", wrap=True)
            x += r.choice((-1, 0, 1)); y += 1
    return t


# ---------------------------------------------------------------- edges (overlays on the receiving tile)

def side_rows(side, depth_fn):
    """An overlay grid: for each position along a side, depth_fn(i) -> list of keys from the edge inward."""
    t = T(".")
    for i in range(N):
        keys = depth_fn(i)
        for d, c in enumerate(keys):
            if c == ".":
                continue
            if side == "n":
                t.set(i, d, c)
            elif side == "s":
                t.set(i, N - 1 - d, c)
            elif side == "w":
                t.set(d, i, c)
            elif side == "e":
                t.set(N - 1 - d, i, c)
    return t


# a ragged grass lip; the profile is periodic so runs of tiles meet
LIP = [3, 4, 4, 3, 2, 3, 4, 5, 4, 3, 3, 2, 3, 3, 4, 4, 3, 2, 2, 3, 4, 4, 3, 3]


def grass_fringe(side):
    def f(i):
        d = LIP[i]
        keys = ["d"] * d
        keys[d - 1] = "c"                       # the lip's shaded edge
        if d >= 3:
            keys[d - 2] = "e" if i % 2 else "d"  # blade tips catch the light
        if i % 6 == 1:
            keys[0] = "e"
        return keys
    return side_rows(side, f)


def water_bank(side):
    if side == "n":  # land above: an earth bank face, then a foam line
        return side_rows("n", lambda i: ["h", "i" if i % 3 else "j", "i", "h", "D", "H" if i % 4 == 1 else ("G" if i % 2 else "E")])
    return side_rows(side, lambda i: ["h", "D", "G" if i % 3 == 0 else "E"])


def roof_edge(side):
    if side == "n":
        return side_rows("n", lambda i: ["y", "C" if i % 4 == 1 else "B", "B" if i % 4 != 3 else "A", "z", "y"])
    if side == "s":
        return side_rows("s", lambda i: ["#", "y", "z"])
    if side == "w":
        return side_rows("w", lambda i: ["y", "C" if i % 4 == 0 else "B"])
    return side_rows("e", lambda i: ["y", "z"])


def wall_cap():
    return side_rows("n", lambda i: ["t", "S" if i % 6 == 1 else "x", "w", "u" if i % 12 else "t", "t"])


def eave_shadow():
    return side_rows("n", lambda i: ["t", "t" if i % 2 else "u", "u" if i % 2 == 0 else "."])


def window():
    """A small shuttered window, for the upper wall row of a house (wall under roof, wall below)."""
    t = T(".")
    rows = [
        "..tttttttt..",
        ".tLxxxxxxLt.",
        ".tMtEEEEtMt.",
        ".tMtEHGEtMt.",
        ".tMtEGEDtMt.",
        ".tMtttttMt..",
        ".tttuuuuttt.",
    ]
    t.stamp(rows, 6, 7)
    return t


def bridge_rail(side):
    return side_rows(side, lambda i: ["J", "O" if i % 12 in (2, 3) else "M", "L" if i % 12 in (2, 3) else "J"])


def cave_face():
    """Where open floor lies below: the wall's south face, 10 rows of lumpy lit rock between a dark
    brow and an ink foot."""
    t = T(".")
    mask = {(x, y) for x in range(N) for y in range(13, 23)}
    shade_balls(t, mask, rng(7), "nopq", spacing=5.0, ball_r=3.6, gw=0.25, bias=0.15)
    r = rng(8)
    for x in range(N):
        t.set(x, 12, "#" if r.random() < 0.4 else "U")
        t.set(x, 23, "#")
    for _ in range(4):  # fissures
        x, y = r.randint(1, 22), 13
        for _ in range(r.randint(4, 9)):
            t.set(x, y, "#" if r.random() < 0.6 else "n")
            x += r.choice((-1, 0, 0, 1)); y += 1
            if y > 22 or not 0 <= x < N:
                break
    return t


def cave_lip(side):
    return side_rows(side, lambda i: ["#", "p" if i % 3 else "q"])


# ---------------------------------------------------------------- the set

GRASSY = ["grass", "grassFlowers", "forest", "tree", "rock", "fenceRingA", "fenceRingB"]  # the ring: the training arena's fence (arena.py)
WATERY = ["water0", "water1", "bridge"]
ROOFY = ["roof"]
WALLY = ["wall", "roof", "door"]
# Q-23 (the town): grass-based town tiles also raise the grass lip on earth and stone; the shallows and the dock
# don't raise the water's bank; every roof material shades a wall below it, and every wall or door takes no cap
# under a roof. These only add names, so no existing map changes.
GRASSY += ["fence", "plazaNW", "plazaNE", "plazaSW", "plazaSE"]
# Phase 6: the South Gate's field grass and its big trees raise the grass lip on earth and stone as grass does
GRASSY += ["fieldGrass", "fieldTree"]
WATERY += ["shallows0", "shallows1", "dock"]
ROOFS = ["roof", "thatch", "slate", "shingle", "roofHoly"]
WALLS = ["wall", "timber", "plank", "marble", "rampart"]
DOORS = ["door", "doorTimber", "doorPlank", "doorHoly", "doorRampart", "gateArch"]
WALLY += [k for k in ROOFS + WALLS + DOORS if k not in WALLY]


def edges_grass_fringe():
    return [{"side": s, "when": GRASSY, "rows": grass_fringe(s).rows()} for s in "nesw"]


def build():
    """tile id -> {"variants": [T...], "edges": [...], "note": str}"""
    S = {}
    S["grass"] = {"variants": [grass(1), grass(2), grass(3, patch=True)],
                  "note": "calm base, 5-8 small tufts lit at the tip; variant 3 has a darker clump"}
    S["grassFlowers"] = {"variants": [flowers(21, ["white", "yellow"]), flowers(22, ["pink", "white", "violet"])],
                         "note": "grass with 5 small flowers and buds"}
    S["path"] = {"variants": [path(31), path(32), path(33, pebbles=4, grains=20)], "edges": edges_grass_fringe(),
                 "note": "trodden earth, pebbles lit top-left with a shadow below-right"}
    S["forest"] = {"variants": [forest(41, [(8, 9, 6.5, 5), (16, 15, 6.2, 5)]),
                                forest(42, [(15, 8, 6.2, 4.8), (7, 16, 6.0, 4.8)]),
                                forest(43, [(12, 7, 5.2, 4.2), (6, 16, 4.6, 3.8), (17, 16, 5.0, 4.2)])],
                   "note": "two low bushes on grass: passable thicket"}
    S["rubble"] = {"variants": [rubble(51), rubble(52)], "edges": edges_grass_fringe(),
                   "note": "broken wall stone on bare earth; grass fringe outdoors"}
    S["holy"] = {"variants": [holy(60), holy(61)], "edges": edges_grass_fringe(),
                 "note": "pale cream flagstones, gold rosettes at the junctions"}
    w0 = [water(0, 71), water(0, 72)]
    w1 = [water(1, 71), water(1, 72)]
    bank = [{"side": s, "whenNot": WATERY, "rows": water_bank(s).rows()} for s in "nesw"]
    S["water0"] = {"variants": w0, "edges": bank, "note": "frame 0 of 2; variant k animates to water1 variant k"}
    S["water1"] = {"variants": w1, "edges": bank, "note": "frame 1 of 2"}
    S["tree"] = {"variants": [tree(81), tree(82, cx=11.0, rx=10.8, ry=8.3, cy=9.0, bumps=9, lo=0, hi=22), conifer(83)],
                 "note": "one tree per tile, ink outline: two broadleaf shapes and a fir"}
    S["rock"] = {"variants": [rock(91, [(12, 11, 9.5, 8)]), rock(92, [(9, 9, 7, 6), (17, 16, 5, 4.2)]),
                              rock(93, [(15, 8, 6.2, 5.2), (7, 15, 5.4, 4.6), (17, 18, 3.6, 3)])],
                 "note": "grey boulders with moss, ink outline"}
    S["bridge"] = {"variants": [bridge()],
                   "edges": [{"side": s, "when": ["water0", "water1"], "rows": bridge_rail(s).rows()} for s in "nesw"],
                   "note": "planks across; a rail on any side that meets water"}
    S["shrineFloor"] = {"variants": [shrine_floor(101), shrine_floor(102)], "edges": edges_grass_fringe(),
                        "note": "polished pale stone slabs, 12 px, bevelled"}
    S["cobble"] = {"variants": [cobble(111), cobble(112), cobble(113)], "edges": edges_grass_fringe(),
                   "note": "rounded grey setts in offset courses"}
    S["wall"] = {"variants": [masonry(121), masonry(122, crack=True), masonry(123, moss=True)],
                 "edges": [{"side": "n", "whenNot": WALLY, "rows": wall_cap().rows()},
                           {"side": "n", "when": ROOFS, "rows": eave_shadow().rows()},
                           {"side": "n", "when": ROOFS, "andS": ["wall"], "rows": window().rows()}],
                 "note": "warm limestone, running bond"}
    S["roof"] = {"variants": [roof(131), roof(132)],
                 "edges": [{"side": "n", "whenNot": ROOFY, "rows": roof_edge("n").rows()},
                           {"side": "s", "whenNot": ROOFY, "rows": roof_edge("s").rows()},
                           {"side": "w", "whenNot": ROOFY, "rows": roof_edge("w").rows()},
                           {"side": "e", "whenNot": ROOFY, "rows": roof_edge("e").rows()}],
                 "note": "terracotta clay tiles in courses"}
    S["door"] = {"variants": [door()],
                 "edges": [{"side": "n", "whenNot": WALLY, "rows": wall_cap().rows()},
                           {"side": "n", "when": ROOFS, "rows": eave_shadow().rows()}],
                 "note": "planked door with iron bands in a stone frame"}
    S["floor"] = {"variants": [floor(141)], "note": "wooden boards, staggered joints"}
    S["caveFloor"] = {"variants": [cave_floor(151), cave_floor(152)], "edges": edges_grass_fringe(), "note": "dusty dark earth with grit"}
    S["caveWall"] = {"variants": [cave_wall(161), cave_wall(162)],
                     "edges": [{"side": "s", "whenNot": ["caveWall"], "rows": cave_face().rows()}] +
                              [{"side": s, "whenNot": ["caveWall"], "rows": cave_lip(s).rows()} for s in "new"],
                     "note": "lumpy dark rock; a lit face where floor lies below"}
    import town  # Q-23: the town's shore, docks, farm, square, gates and building materials (town.py)
    S.update(town.build())
    import coast  # D-188: the world map's shore, ridge, highland, hills, town and fort (coast.py)
    S.update(coast.build())
    import battle  # Q-36: Chapter 1's battle maps (battle.py)
    S.update(battle.build())
    import arena  # D-240: the training arena's hay bale and fence ring (arena.py)
    S.update(arena.build())
    return S


def stats(t):
    from collections import Counter
    c = Counter(ch for r in t.rows() for ch in r)
    base = c.most_common(1)[0]
    return len(c), base[1] * 100 // (N * N)


if __name__ == "__main__":
    S = build()
    if len(sys.argv) > 1:
        v = S[sys.argv[1]]["variants"][int(sys.argv[2]) if len(sys.argv) > 2 else 0]
        print("\n".join(v.rows()))
    else:
        allk = set()
        for k, d in S.items():
            out = []
            for v in d["variants"]:
                n, b = stats(v)
                out.append("%2d cols base %2d%%" % (n, b))
                allk |= v.keys()
            print("%-13s %s" % (k, " | ".join(out)))
        print("tileset keys used:", len(allk), "of", len(PAL))
