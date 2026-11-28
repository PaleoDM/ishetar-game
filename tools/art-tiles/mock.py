"""Review images for the tileset, written to ishetar/.snaps/art/tiles/ (outside git).

    python3 -I mock.py           # tiles-pass1.png, town-mock.png, road-mock.png

The maps are read from content/ishetar/maps/*.json and the legend from terrain.json; the heroes are
the approved map sprites from content/ishetar/art/sprites/*-map.json. Tiles are read from the exported
content/ishetar/art/tiles/*.json; variants and edges follow the rules in its index.json.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402
from kit import N, T, to_image, sprite_image  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
CONTENT = os.path.join(ROOT, "content", "ishetar")
OUT = os.path.join(ROOT, ".snaps", "art", "tiles")
BG = (24, 20, 32)


def variant_index(x, y, n):
    """Deterministic per-cell variant pick (exported as index.json 'variantHash')."""
    h = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) % n


def edge_applies(e, nb, south):
    if "when" in e and nb not in e["when"]:
        return False
    if "whenNot" in e and nb in e["whenNot"]:
        return False
    if "andS" in e and south not in e["andS"]:
        return False
    return True


def compose_cell(S, grid, x, y, edges=True, frame=0):
    H, W = len(grid), len(grid[0])
    tid = grid[y][x]
    if tid in ("water0", "water1") and frame:
        tid = "water1" if tid == "water0" else "water0"
    d = S[tid]
    t = d["variants"][variant_index(x, y, len(d["variants"]))].copy()
    if not edges:
        return t

    def at(xx, yy):
        if 0 <= xx < W and 0 <= yy < H:
            return grid[yy][xx]
        return grid[y][x]  # off the map: same as this cell, so borders get no edges
    nbs = {"n": at(x, y - 1), "s": at(x, y + 1), "w": at(x - 1, y), "e": at(x + 1, y)}
    for e in d.get("edges", []):
        if edge_applies(e, nbs[e["side"]], nbs["s"]):
            t.over(T.of(e["rows"]) if isinstance(e["rows"], list) else e["rows"])
    return t


def load_map(name):
    terr = json.load(open(os.path.join(CONTENT, "terrain.json")))
    char = {t["char"]: t["tile"] for t in terr if "char" in t}
    path = os.path.join(CONTENT, "maps", name + ".json")
    if not os.path.exists(path):
        path = os.path.join(CONTENT, "encounters", name + ".json")
    m = json.load(open(path))
    return [[char[c] for c in row] for row in m["rows"]], m


def render_map(S, grid, edges=True, frame=0):
    H, W = len(grid), len(grid[0])
    im = Image.new("RGBA", (W * N, H * N), BG + (255,))
    for y in range(H):
        for x in range(W):
            im.paste(to_image(compose_cell(S, grid, x, y, edges, frame).rows()), (x * N, y * N))
    return im


def load_exported():
    """The tileset as the game will get it: content/ishetar/art/tiles/*.json (run export.py first)."""
    d = os.path.join(CONTENT, "art", "tiles")
    idx = json.load(open(os.path.join(d, "index.json")))
    S = {}
    for tid in idx["tiles"]:
        j = json.load(open(os.path.join(d, tid + ".json")))
        S[tid] = {"variants": [T.of(v) for v in j["variants"]], "edges": j["edges"]}
    return S


def heroes():
    out = {}
    for hid in ("lyra", "rooker", "azrael"):
        d = json.load(open(os.path.join(CONTENT, "art", "sprites", hid + "-map.json")))
        out[hid] = {k: sprite_image(v, d["palette"]) for k, v in d["frames"].items()}
    return out


def place(im, spr, cells):
    for (hid, frame, x, y) in cells:
        f = spr[hid][frame]
        im.alpha_composite(f, (x * N, y * N))


def up(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def label(d, xy, s, fill=(230, 230, 230)):
    d.text(xy, s, fill=fill)


def mock(S, name, cells, out_name, note):
    grid, _ = load_map(name)
    spr = heroes()
    with_e = render_map(S, grid, True)
    place(with_e, spr, cells)
    plain = render_map(S, grid, False)
    place(plain, spr, cells)
    big = up(with_e, 2)
    pad = 16
    W = with_e.width + pad + big.width + pad * 2 + 0
    W = pad + with_e.width + pad + big.width + pad
    H = pad + 14 + max(big.height, with_e.height * 2 + 14 + pad) + pad
    canvas = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(canvas)
    label(d, (pad, 4), "%s - 1x with edges (top), 1x tiles only (below); 2x with edges (right). %s" % (name, note))
    canvas.paste(with_e, (pad, pad + 14))
    canvas.paste(plain, (pad, pad + 14 + with_e.height + 14))
    label(d, (pad, pad + 14 + with_e.height + 2), "tiles only: no edge pass, variants on")
    canvas.paste(big, (pad + with_e.width + pad, pad + 14))
    canvas.save(os.path.join(OUT, out_name))
    print("wrote", os.path.join(OUT, out_name), canvas.size)


def sheet(S):
    """Every tile and variant at 4x with its 1x beside it; every edge overlay at 4x; tiling patches."""
    cols = 8
    cell_w, cell_h = 4 * N + 8 + N + 8, 4 * N + 22
    items = []
    for tid, d in S.items():
        for i, v in enumerate(d["variants"]):
            items.append(("%s v%d" % (tid, i + 1), v))
    edge_items = []
    for tid, d in S.items():
        for e in d.get("edges", []):
            if tid == "water1":
                continue
            base = d["variants"][0].copy().over(T.of(e["rows"]))
            cond = ("when " + ",".join(e["when"])) if "when" in e else ("not " + ",".join(e["whenNot"]))
            edge_items.append(("%s %s" % (tid, e["side"]), cond[:22], base))
    patches = ["grass", "grassFlowers", "path", "cobble", "tree", "forest", "water0", "wall", "roof", "holy", "shrineFloor", "caveWall"]
    rows_a = (len(items) + cols - 1) // cols
    rows_b = (len(edge_items) + cols - 1) // cols
    pw, ph = 6, 4
    patch_w = pw * N * 2 + 12
    patch_rows = (len(patches) + 3) // 4
    W = 16 + cols * cell_w
    H = 30 + rows_a * cell_h + 30 + rows_b * (cell_h + 10) + 30 + patch_rows * (ph * N * 2 + 24) + 16
    c = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(c)
    label(d, (16, 8), "Ishetar tileset pass 1 - every tile and variant at 4x and 1x (%d grids)" % len(items))
    y0 = 30
    for k, (name, v) in enumerate(items):
        x = 16 + (k % cols) * cell_w
        y = y0 + (k // cols) * cell_h
        im = to_image(v.rows())
        c.paste(up(im, 4), (x, y))
        c.paste(im, (x + 4 * N + 8, y))
        label(d, (x, y + 4 * N + 4), name)
    y0 += rows_a * cell_h + 10
    label(d, (16, y0), "Edge overlays (drawn on the tile by its neighbours; shown on variant 1)")
    y0 += 20
    for k, (name, cond, v) in enumerate(edge_items):
        x = 16 + (k % cols) * cell_w
        y = y0 + (k // cols) * (cell_h + 10)
        im = to_image(v.rows())
        c.paste(up(im, 4), (x, y))
        c.paste(im, (x + 4 * N + 8, y))
        label(d, (x, y + 4 * N + 2), name)
        label(d, (x, y + 4 * N + 13), cond, fill=(160, 160, 170))
    y0 += rows_b * (cell_h + 10) + 10
    label(d, (16, y0), "Repetition check: 6x4 patches with the variant hash, at 2x")
    y0 += 20
    for k, tid in enumerate(patches):
        grid = [[tid] * pw for _ in range(ph)]
        im = up(render_map(S, grid, False), 2)
        x = 16 + (k % 4) * patch_w
        y = y0 + (k // 4) * (ph * N * 2 + 24)
        c.paste(im, (x, y))
        label(d, (x, y + ph * N * 2 + 4), tid)
    c.save(os.path.join(OUT, "tiles-pass1.png"))
    print("wrote", os.path.join(OUT, "tiles-pass1.png"), c.size)


TOWN_CELLS = [("lyra", "down0", 15, 9), ("rooker", "right0", 13, 10), ("azrael", "left0", 18, 9),
              ("lyra", "down1", 6, 8)]
ROAD_CELLS = [("lyra", "down0", 11, 24), ("rooker", "up0", 12, 29), ("azrael", "down0", 9, 21),
              ("rooker", "left0", 11, 4)]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    S = load_exported()
    what = sys.argv[1:] or ["sheet", "town", "road"]
    for w in what:
        if w.startswith("map:"):  # scratch preview of any map or encounter at 2x
            g, _ = load_map(w[4:])
            up(render_map(S, g), 2).save(os.path.join(OUT, "scratch-%s.png" % w[4:]))
    if "sheet" in what:
        sheet(S)
    if "town" in what:
        mock(S, "ishetar-town", TOWN_CELLS, "town-mock.png", "Objects (shrine, signs) are not tiles and are left out.")
    if "road" in what:
        mock(S, "shrine-road", ROAD_CELLS, "road-mock.png", "Objects (offerings, signs) are left out.")
