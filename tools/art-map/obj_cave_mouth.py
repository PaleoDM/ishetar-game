"""A cave-mouth object for the Shrine Road's den entrance, draft 1: 48x48 (two cells by two), drawn by code in the
tile artist's style (tools/art-tiles: the shared tile palette, rock lumps lit by `shade_balls`, a 1 px ink outline as
objects take, moss on the top rim, ink cracks). It is an object, not a tile: it needs no new terrain id or map char.

On shrine-road the den mouth is the 2x2 block at x 19-20, y 20-21 (`c` cave floor at x 19, `X` cave wall at x 20),
at the east end of the road with rock outcrops above and below. The object covers that block: a rock mass with a
dark arched opening facing west, toward the road, the threshold floor in front of it scattered with bones and a
scorch mark (the hellhounds' den). Placement: an entity on shrine-road, kind "object", art "cave-mouth", at
{x: 19, y: 20}, drawn 48x48 from that cell's top-left over the four cells. Not wired: maps and objects.ts are another
lane's.

    python3 -I obj_cave_mouth.py     # out/obj-cave-mouth.png and .json, and .snaps/art/map/obj-cave-mouth-draft1.png
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
TILES_DIR = os.path.abspath(os.path.join(HERE, "..", "art-tiles"))
sys.path.insert(0, TILES_DIR)
import kit  # noqa: E402  (the tile palette and grid; read only)
import tiles  # noqa: E402  (grass, cave floor, shade_balls; read only)
from PIL import Image, ImageDraw  # noqa: E402

W = H = 48
GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "out")
SNAP = os.path.join(GAME, ".snaps", "art", "map")
ROCK = "opqrs"  # the tile artist's rock ramp (cool stone), as tiles.boulder_on uses it


class Canvas:
    """A 48x48 keyed grid with the T interface shade_balls needs (set, get)."""

    def __init__(self):
        self.g = [["."] * W for _ in range(H)]

    def set(self, x, y, c, wrap=False):
        if 0 <= x < W and 0 <= y < H:
            self.g[y][x] = c

    def get(self, x, y, wrap=False):
        return self.g[y][x] if 0 <= x < W and 0 <= y < H else None

    def paste(self, t, x0, y0):
        for y, row in enumerate(t.rows()):
            for x, c in enumerate(row):
                if c != ".":
                    self.set(x0 + x, y0 + y, c)

    def rows(self):
        return ["".join(r) for r in self.g]


def ellipse(cx, cy, rx, ry):
    return {(x, y) for y in range(H) for x in range(W) if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1}


def ring(mask):
    """Pixels outside the mask that touch it (4-connected): the ink outline."""
    out = set()
    for (x, y) in mask:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + dx, y + dy)
            if p not in mask and 0 <= p[0] < W and 0 <= p[1] < H:
                out.add(p)
    return out


BONE = ["x.x", ".w.", ".w.", "x.x"]
BONE_SIDE = ["x..x", ".ww.", "x..x"]
SKULL = [".xx.", "xwwx", "x##x", ".xw."]


def build():
    r = kit.rng(4041)
    c = Canvas()
    # the ground: the grass of the rock tiles on the right and top/bottom, the cave floor's grit at the mouth
    for i, (qx, qy) in enumerate(((0, 0), (24, 0), (0, 24), (24, 24))):
        c.paste(tiles.grass(4100 + i, tufts=3, specks=6, glints=0), qx, qy)
    floor = ellipse(2, 30, 20, 16) | {(x, y) for x in range(0, 6) for y in range(14, 46)}
    fl = [tiles.cave_floor(4110), tiles.cave_floor(4111)]
    for (x, y) in floor:
        c.set(x, y, fl[(y // 24) % 2].get(x % 24, y % 24))
    # the rock mass: lumps from the top-left round to the bottom-right, an overhang over the mouth
    rock = set()
    for (cx, cy, rx, ry) in ((30, 10, 18, 11), (40, 24, 10, 20), (34, 39, 14, 9), (16, 7, 13, 7), (20, 44, 9, 4)):
        rock |= ellipse(cx, cy, rx, ry)
    rock = {(x, y) for (x, y) in rock if 1 <= y <= 46 and x <= 46}
    # the opening: an arch facing west, its floor at the bottom, its back in the rock
    hole = {(x, y) for (x, y) in ellipse(8, 33, 21, 17) if y <= 41}
    rock -= hole
    rock = {(x, y) for (x, y) in rock if x >= 4 or y < 14}
    # contact shadow on the ground under the rock
    for (x, y) in rock:
        for (sx, sy) in ((x + 1, y + 1), (x, y + 2)):
            if (sx, sy) not in rock and c.get(sx, sy) in ("d", "e", "c", "f"):
                c.set(sx, sy, "b")
    tiles.shade_balls(c, rock, r, ROCK, spacing=8.0, ball_r=6.0, gw=0.8, bias=-0.05)  # bigger lumps: a crag, not a boulder
    # the dark: deepest at the back (east and up), warming to the cave floor's brown at the lip
    for (x, y) in hole:
        if (x, y) in rock:
            continue
        depth = (x - 0) / 26 + (40 - y) / 30
        k = "#" if depth > 1.05 else "n" if depth > 0.8 else "U" if depth > 0.5 else "t"
        if y >= 38:
            k = "U" if depth > 0.45 else "t"
        c.set(x, y, k)
    # the arch's underside: a dark band under the overhang, then a lit lip on the overhang's edge
    for (x, y) in ring(hole):
        if (x, y) in rock:
            below = (x, y + 1) in hole
            c.set(x, y, "n" if below else "q")
    for (x, y) in ring(rock):
        if (x, y) not in hole or c.get(x, y) in ("t",):
            c.set(x, y, "#")
    # ink where the rock meets the dark, except along the floor
    for (x, y) in hole:
        if any((x + dx, y + dy) in rock for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) and y < 38:
            c.set(x, y, "#")
    # moss on the top rim, cracks running down from lit edges
    top = {}
    for (x, y) in rock:
        top[x] = min(top.get(x, 99), y)
    for x, y in top.items():
        if r.random() < 0.6:
            c.set(x, y, r.choice("cde"))
    for _ in range(5):
        x, y = r.choice(sorted(p for p in rock if p[1] < 30 and p[0] > 14))
        for _ in range(r.randint(3, 6)):
            if (x, y) in rock:
                c.set(x, y, "n")
            x += r.choice((0, 1, 1)); y += 1
    # the den's leavings on the threshold: bones and a skull (outlined, as objects are), a scorch
    for (sx, sy) in ((3, 40), (4, 41), (2, 42), (5, 39), (8, 42), (9, 41)):
        c.set(sx, sy, "h")
    for pat, (x, y) in ((BONE, (10, 38)), (SKULL, (15, 41)), (BONE_SIDE, (19, 44))):
        m = {(x + i, y + j) for j, row in enumerate(pat) for i, k in enumerate(row) if k != "."}
        for p in ring(m):
            if p not in rock:
                c.set(p[0], p[1], "#")
        for j, row in enumerate(pat):
            for i, k in enumerate(row):
                if k != ".":
                    c.set(x + i, y + j, k)
    return c.rows()


def image(rows, k=1):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                v = kit.PAL[ch]
                px[x, y] = ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255)
    return im.resize((W * k, H * k), Image.NEAREST)


def context(obj):
    """Before and after on the real shrine-road map (tiles with edges, from the exported tile JSON), cropped round
    the den, with Lyra on the den-mouth spot's approach."""
    import mock  # tools/art-tiles/mock.py, read only
    S = mock.load_exported()
    grid, _ = mock.load_map("shrine-road")
    full = mock.render_map(S, grid)
    box = (13 * 24, 15 * 24, 23 * 24, 27 * 24)
    before = full.crop(box)
    after_full = full.copy()
    after_full.alpha_composite(obj, (19 * 24, 20 * 24))
    after = after_full.crop(box)
    try:
        sys.path.insert(0, HERE)
        import lyra
        import grid as G
        hero = G.to_image(lyra.build()["right_a"] if hasattr(lyra, "build") else None, lyra.PAL)
        for im in (before, after):
            im.alpha_composite(hero, ((15 - 13) * 24, (20 - 15) * 24))
    except Exception:
        pass
    return before, after


def main():
    rows = build()
    os.makedirs(OUT, exist_ok=True)
    obj = image(rows)
    obj.save(os.path.join(OUT, "obj-cave-mouth.png"))
    used = sorted({ch for row in rows for ch in row} - {"."})
    quads = [len({rows[y][x] for y in range(qy, qy + 24) for x in range(qx, qx + 24)} - {"."})
             for qy in (0, 24) for qx in (0, 24)]
    print("colours per 24x24 cell (the tile rule is at most 15):", quads)
    json.dump({"id": "cave-mouth", "size": [W, H], "palette": {k: "#%06X" % kit.PAL[k] for k in used},
               "rows": rows, "placement": {"map": "shrine-road", "kind": "object", "art": "cave-mouth",
                                           "at": {"x": 19, "y": 20}, "covers": "x 19-20, y 20-21"}},
              open(os.path.join(OUT, "obj-cave-mouth.json"), "w"), indent=1)
    before, after = context(obj)
    sheet = Image.new("RGBA", (40 + 48 * 6 + 40 + before.width * 2 * 2 + 40, 40 + before.height * 2 + 30), (88, 94, 104, 255))
    d = ImageDraw.Draw(sheet)
    d.text((20, 10), "Cave mouth, draft 1: 48x48 object over shrine-road x19-20, y20-21 (tile palette; %d colours)" % len(used),
           fill=(236, 236, 228))
    sheet.alpha_composite(image(rows, 6), (20, 40))
    sheet.alpha_composite(obj, (20, 40 + 48 * 6 + 10))
    x = 20 + 48 * 6 + 40
    d.text((x, 26), "before (2x)", fill=(170, 176, 186))
    sheet.alpha_composite(before.resize((before.width * 2, before.height * 2), Image.NEAREST), (x, 40))
    x += before.width * 2 + 20
    d.text((x, 26), "after (2x)", fill=(170, 176, 186))
    sheet.alpha_composite(after.resize((after.width * 2, after.height * 2), Image.NEAREST), (x, 40))
    os.makedirs(SNAP, exist_ok=True)
    p = os.path.join(SNAP, "obj-cave-mouth-draft1.png")
    sheet.save(p)
    print("wrote", p, sheet.size, "colours", len(used), used)


if __name__ == "__main__":
    main()
