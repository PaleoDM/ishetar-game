"""Review images for the tileset, written to ishetar/.snaps/art/tiles/ (outside git).

    python3 -I mock.py           # tiles-pass1.png, town-mock.png, road-mock.png
    python3 -I mock.py town-sheet town-original    # Q-23: town-tiles-pass1.png, town-original-mock.png
    python3 -I mock.py coast-sheet coast-map       # D-188: world-map-tiles.png, ../../q26c/world-map-dressed.png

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
    tile = {t["id"]: t["tile"] for t in terr}
    char.update({c: tile[tid] for c, tid in m.get("legend", {}).items()})  # an encounter's own legend (Q-36)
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


# ---------------------------------------------------------------- the town (Q-23)

TOWN_TILES = ["sand", "shallows0", "shallows1", "dock", "soil", "wheat", "crops", "fence", "plaza", "plazaNW", "plazaNE",
              "plazaSW", "plazaSE", "rampart", "gateArch", "thatch", "slate", "shingle", "roofHoly", "timber", "plank",
              "marble", "doorTimber", "doorPlank", "doorHoly", "doorRampart"]
SCRATCH = os.path.join(OUT, "town-original.json")


def load_objects():
    """The exported objects: content/ishetar/art/tiles/objects/<id>.json -> PIL image (the whole sheet)."""
    d = os.path.join(CONTENT, "art", "tiles", "objects")
    out = {}
    for f in sorted(os.listdir(d)):
        if f.endswith(".json"):
            j = json.load(open(os.path.join(d, f)))
            pal = {k: int(v[1:], 16) for k, v in j["palette"].items()}
            im = Image.new("RGBA", (j["width"], j["height"]), (0, 0, 0, 0))
            px = im.load()
            for y, row in enumerate(j["rows"]):
                for x, c in enumerate(row):
                    if c != ".":
                        v = pal[c]
                        px[x, y] = ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255)
            out[j["id"]] = im
    return out


def all_heroes():
    out = {}
    for hid in ("lyra", "rooker", "azrael", "thump", "vicas"):
        f = os.path.join(CONTENT, "art", "sprites", hid + "-map.json")
        if os.path.exists(f):
            d = json.load(open(f))
            out[hid] = {k: sprite_image(v, d["palette"]) for k, v in d["frames"].items()}
    return out


def draw_things(im, things, objs, spr):
    """Objects and heroes, anchored bottom-centre on their cell, drawn in order of their bottom edge (as the game)."""
    items = []
    for t in things:
        x, y = t["at"]["x"], t["at"]["y"]
        if "art" in t:
            o = objs[t["art"]]
        else:
            o = spr[t["hero"]][t.get("frame", "down0")]
        px = x * N + N // 2 - o.width // 2
        py = (y + 1) * N - o.height
        items.append(((y + 1) * N, px, py, o))
    for (_, px, py, o) in sorted(items, key=lambda v: v[0]):
        im.alpha_composite(o, (px, py))


def grid_of(rows):
    terr = json.load(open(os.path.join(CONTENT, "terrain.json")))
    char = {t["char"]: t["tile"] for t in terr if "char" in t}
    return [[char[c] for c in row] for row in rows]


def town_sheet(S):
    """town-tiles-pass1.png: every new tile variant and object at 1x and 3x, the edges in context, small assemblies."""
    objs = load_objects()
    pad, k = 14, 3
    cell_w = k * N + 6 + N + 14
    cols = 9
    items = []
    for tid in TOWN_TILES:
        for i, v in enumerate(S[tid]["variants"]):
            items.append(("%s v%d" % (tid, i + 1), to_image(v.rows())))
    oitems = [(oid, im) for oid, im in objs.items()]
    # assemblies: each a little map shown at 1x and 3x
    T_ = [
        ("shore: sea ~, shallows -, sand ;, dock +", ["~~~~-;;..", "~~~--;;..", "~+++++;..", "~~~~-;;..", "~~~-;;;..", "~~~~-;;.."]),
        ("the square: 1ooo2 / ooooo x3 / 3ooo4, roads :", ["...:...", ".1ooo2.", ".ooooo.", ":ooooo:", ".ooooo.", ".3ooo4.", "...:..."]),
        ("farm: fence F, wheat y, crops v, soil u", ["FFFFF.", "yyvvu.", "yyvvu.", "vvyyu.", "vvyyu.", "......"]),
        ("north gate: LL=LL over g#A#g in the town wall #", ["...=...", ".LL=LL.", "#g#A#g#", "...:...", "...:..."]),
        ("east gate: L/L/g/gap/L/L/# down the wall", ["..#...", "..L...", "..L...", "..g...", "::::==", "..L...", "..L...", "..#..."]),
        ("shrine P/M/p, house O/I/d, library L/W/D", ["PPP.OOO.LL", "PPP.OOO.LL", "MpM.IdI.DW", "=:=.===.=="]),
        ("cottages H/J/j, smithy K/W/D, tavern K/I/d", ["HH.HHH.KKK", "Jj.JjJ.KKK", "==.===.WDW", "...KKKK...", "...IdII...", "...=====.."]),
    ]
    asm = []
    for (name, rows) in T_:
        g = grid_of(rows)
        im = render_map(S, g, True)
        asm.append((name, rows, im))
    # where the objects go in the assemblies
    asm_things = {
        0: [{"art": "boat", "at": {"x": 1, "y": 1}}],
        1: [{"art": "well", "at": {"x": 3, "y": 3}}],
        5: [{"art": "sun-emblem", "at": {"x": 1, "y": 1}}, {"art": "sign-library", "at": {"x": 9, "y": 2}}],
        6: [{"art": "nets", "at": {"x": 2, "y": 2}}, {"art": "sign-bakery", "at": {"x": 5, "y": 1}}, {"art": "chimney", "at": {"x": 9, "y": 1}},
            {"art": "sign-smithy", "at": {"x": 7, "y": 2}}, {"art": "anvil", "at": {"x": 9, "y": 3}}, {"art": "sign-tavern", "at": {"x": 3, "y": 4}},
            {"art": "barrels", "at": {"x": 2, "y": 5}}],
    }
    for i, (name, rows, im) in enumerate(asm):
        if i in asm_things:
            draw_things(im, asm_things[i], objs, {})
    rows_a = (len(items) + cols - 1) // cols
    W = pad * 2 + cols * cell_w
    # objects flow left to right, wrapping at the sheet's width
    oplace, ox, oy, orow_h = [], pad, 0, 0
    for (oid, im) in oitems:
        w = 3 * im.width + 6 + im.width + 16
        if ox + w > W - pad:
            ox, oy, orow_h = pad, oy + orow_h, 0
        oplace.append((oid, im, ox, oy))
        ox += w
        orow_h = max(orow_h, 3 * im.height + 20)
    objs_h = oy + orow_h
    asm_h = sum(max(3 * im.height, im.height + 22 + 11 * len(rows)) + 28 for (_, rows, im) in asm)
    H = 30 + rows_a * (k * N + 20) + 30 + objs_h + 30 + asm_h + pad
    c = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(c)
    label(d, (pad, 8), "Ishetar town tiles (Q-23) - every new tile variant at 3x with its 1x beside it (%d grids); objects; small assemblies with edges" % len(items))
    y0 = 30
    for i, (name, im) in enumerate(items):
        x = pad + (i % cols) * cell_w
        y = y0 + (i // cols) * (k * N + 20)
        c.paste(up(im, k), (x, y))
        c.paste(im, (x + k * N + 6, y))
        label(d, (x, y + k * N + 3), name)
    y0 += rows_a * (k * N + 20) + 8
    label(d, (pad, y0), "Objects (anchored bottom-centre on their cell) at 3x and 1x, on a mid grey")
    y0 += 20
    for (oid, im, x, oy) in oplace:
        y = y0 + oy
        bg = Image.new("RGBA", (im.width, im.height), (96, 104, 96, 255))
        bg.alpha_composite(im)
        c.paste(up(bg, 3), (x, y))
        c.paste(bg, (x + 3 * im.width + 6, y))
        label(d, (x, y + 3 * im.height + 3), "%s %dx%d" % (oid, im.width, im.height))
    y0 += objs_h + 8
    label(d, (pad, y0), "Assemblies (edges on): the map rows are printed with each; 1x left, 3x right")
    y0 += 20
    for (name, rows, im) in asm:
        label(d, (pad, y0), name)
        for i, r in enumerate(rows):
            label(d, (pad, y0 + 16 + im.height + 6 + i * 11), r, fill=(160, 160, 170))
        c.paste(im, (pad, y0 + 14))
        c.paste(up(im, 3), (pad + max(im.width, 70) + 16, y0 + 14))
        y0 += max(3 * im.height, im.height + 22 + 11 * len(rows)) + 28
    c = c.crop((0, 0, W, y0 + pad))
    c.save(os.path.join(OUT, "town-tiles-pass1.png"))
    print("wrote", os.path.join(OUT, "town-tiles-pass1.png"), c.size)


def town_original(S, path=SCRATCH):
    """town-original-mock.png: the scratch map of the ORIGINAL town (.snaps/art/tiles/town-original.json) with its
    objects and the five heroes, at 1x (with and without edges) and 3x."""
    m = json.load(open(path))
    g = grid_of(m["rows"])
    objs, spr = load_objects(), all_heroes()
    things = [t for t in m.get("entities", []) if t.get("art") in objs or t.get("hero") in spr]
    full = render_map(S, g, True)
    draw_things(full, things, objs, spr)
    big = up(full, 3)
    pad = 16
    W = pad * 2 + big.width
    H = pad + 16 + full.height + 30 + big.height + pad
    c = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(c)
    label(d, (pad, 4), "The ORIGINAL Ishetar (ishetar_new, D-140 to D-142) rebuilt in the new town tiles: 32x24, 1x (the phone shows ~2.6x). Scratch map: .snaps/art/tiles/town-original.json")
    c.paste(full, (pad, pad + 16))
    ref = os.path.join(OUT, "town-reference-numbered.png")
    if os.path.exists(ref):
        r = Image.open(ref).convert("RGBA").resize((full.width, full.height), Image.LANCZOS)
        c.paste(r, (pad + full.width + 24, pad + 16))
        label(d, (pad + full.width + 24, pad + 4), "the original, numbered (reference, scaled to the same size)")
    label(d, (pad, pad + 16 + full.height + 10), "3x, the same map (nearest neighbour)")
    c.paste(big, (pad, pad + 16 + full.height + 30))
    c.save(os.path.join(OUT, "town-original-mock.png"))
    print("wrote", os.path.join(OUT, "town-original-mock.png"), c.size)


TOWN_CELLS = [("lyra", "down0", 15, 9), ("rooker", "right0", 13, 10), ("azrael", "left0", 18, 9),
              ("lyra", "down1", 6, 8)]
ROAD_CELLS = [("lyra", "down0", 11, 24), ("rooker", "up0", 12, 29), ("azrael", "down0", 9, 21),
              ("rooker", "left0", 11, 4)]

# ---------------------------------------------------------------- the world map (D-188, coast.py)

COAST_TILES = ["shore", "shoreRock", "ridge", "highland", "hills"]
TRAVEL = os.path.normpath(os.path.join(ROOT, "..", "Archive", "Ishetar Web Game", "ishetar-game", "public", "assets", "maps", "travel.jpg"))


def coast_sheet(S):
    """world-map-tiles.png: every new world-map piece at 3x with its 1x beside it, the 2x2 town, fort and maple, the
    signpost, and three small assemblies with their edges (a ridge run with its face, hills behind their skirt,
    the shore with its rocks)."""
    objs = load_objects()
    pad, k = 12, 3
    canvas = Image.new("RGBA", (1600, 900), BG + (255,))
    d = ImageDraw.Draw(canvas)
    label(d, (pad, 4), "The Ishetar Coast (D-188): the world map's new pieces at 3x with 1x beside each; drawn by hand in coast.py")
    x, y = pad, 22
    for tid in COAST_TILES:
        for i, v in enumerate(S[tid]["variants"]):
            im = to_image(v.rows())
            if x + N * k + N + pad > canvas.width:
                x, y = pad, y + N * k + 26
            canvas.paste(up(im, k), (x, y))
            canvas.paste(im, (x + N * k + 4, y))
            label(d, (x, y + N * k + 2), "%s v%d" % (tid, i + 1))
            x += N * k + N + 4 + pad
    x, y = pad, y + N * k + 30
    label(d, (x, y - 12), "2x2 pieces (tiles) and objects, on grass")
    for pfx in ("town", "fort", "maple"):
        im = Image.new("RGBA", (48, 48))
        for (q, qx, qy) in (("NW", 0, 0), ("NE", 1, 0), ("SW", 0, 1), ("SE", 1, 1)):
            im.paste(to_image(S[pfx + q]["variants"][0].rows()), (qx * N, qy * N))
        canvas.paste(up(im, k), (x, y))
        canvas.paste(im, (x + 48 * k + 4, y))
        label(d, (x, y + 48 * k + 2), "%sNW %sNE / %sSW %sSE" % (pfx, pfx, pfx, pfx))
        x += 48 * k + 48 + 4 + pad * 2
    for oid in ("signpost",):
        o = objs[oid]
        bg = Image.new("RGBA", o.size, (0x58, 0xA0, 0x30, 255))
        bg.alpha_composite(o)
        canvas.paste(up(bg, k), (x, y))
        canvas.paste(bg, (x + o.width * k + 4, y))
        label(d, (x, y + o.height * k + 2), "%s %dx%d (object)" % (oid, o.width, o.height))
        x += o.width * k + o.width + 4 + pad * 2
    y += 60 * k + 30
    label(d, (pad, y - 12), "assemblies with edges, 3x: the Red Vale ridge and pass; hills behind the highland skirt; the shore, its rocks and the town")
    x = pad
    for rows in (["G.GGG=GG", "G.......", "G.,..e..", "......f."],
                 ["eeEEEE", ".eeEEE", "..eEEE", "TTTEEE"],
                 ["~-qqQQ.", "~-qqq..", "~-56::.", "~-78::."]):
        im = up(render_map(S, grid_of(rows)), k)
        canvas.paste(im, (x, y))
        x += im.width + pad * 2
    canvas = canvas.crop((0, 0, canvas.width, y + 4 * N * k + pad))
    canvas.save(os.path.join(OUT, "world-map-tiles.png"))
    print("wrote", os.path.join(OUT, "world-map-tiles.png"), canvas.size)


def coast_map(S, out=os.path.join(ROOT, ".snaps", "q26c", "world-map-dressed.png")):
    """world-map-dressed.png: the dressed world map at 3x with its objects (anchored as the game does), beside the
    user's painted original (travel.jpg, reference only) at the same size. Placeholder art drawn in TypeScript (the
    shrine, the cave mouth) and the ogre marker are shown as labelled boxes, since this tool cannot draw them."""
    grid, m = load_map("world-map")
    objs = load_objects()
    im = render_map(S, grid)
    real = [e for e in m["entities"] if e.get("kind") == "object" and e.get("art") in objs]
    draw_things(im, [{"at": e["at"], "art": e["art"]} for e in real], objs, {})
    k = 3
    big = up(im, k)
    d = ImageDraw.Draw(big)
    for e in m["entities"]:
        if e in real:
            continue
        x, y = e["at"]["x"] * N * k, e["at"]["y"] * N * k
        d.rectangle((x + 6, y + 6, x + N * k - 6, y + N * k - 6), outline=(250, 240, 120), width=2)
        label(d, (x + 8, y + 8), "%s (placeholder)" % e["art"], fill=(250, 240, 120))
    ref = Image.open(TRAVEL).convert("RGBA").resize(big.size, Image.LANCZOS)
    pad = 16
    canvas = Image.new("RGBA", (big.width * 2 + pad * 3, big.height + pad * 2 + 16), BG + (255,))
    dd = ImageDraw.Draw(canvas)
    label(dd, (pad, 6), "world-map (The Ishetar Coast) dressed in the D-188 tiles, 3x; walkability unchanged")
    label(dd, (big.width + pad * 2, 6), "the user's painted original, travel.jpg (reference only), scaled to the same size")
    canvas.paste(big, (pad, pad + 16))
    canvas.paste(ref, (big.width + pad * 2, pad + 16))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    canvas.save(out)
    print("wrote", out, canvas.size)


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
    if "town-sheet" in what:
        town_sheet(S)
    if "town-original" in what:
        town_original(S)
    if "coast-sheet" in what:
        coast_sheet(S)
    if "coast-map" in what:
        coast_map(S)
