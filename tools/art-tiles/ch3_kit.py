"""Chapter 3's shared tile kit (DRAFT, not wired into the game): the new palette keys, tile JSON, composing with edges,
the walking checks and the review sheets, for the ch3_*.py scripts (the dungeon, the coast road, the Restful Lily).

Nothing here writes content/ (D-422). Every draft goes to tools/art-tiles/drafts/ch3/, every review sheet to
.snaps/art/ch3/. It reads, never edits: kit.py (the palette, the 24x24 grid), redvale.py (the vale's keys), mock.py
(the exported kit, the variant hash, the edge rules) and the map sprites in tools/art-map/ (Lyra and Chapter 3's cast,
for scale on the sheets).

The new keys: kit.PAL and redvale.NEW use every printable ASCII character, so Chapter 3's colours are keyed with Greek
and Cyrillic letters (one character each, as the game's tile loader reads keys: `for (const ch of rows)`). The tile
JSON carries its own palette, as every exported tile does. Wiring later: NEW into kit.PAL, as redvale.NEW.
"""
import json
import os
import sys
from collections import deque

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ART_MAP = os.path.normpath(os.path.join(HERE, "..", "art-map"))
sys.path.insert(0, HERE)
sys.path.insert(1, ART_MAP)
from kit import N, PAL, T, to_image  # noqa: E402
import redvale as rv  # noqa: E402  (the vale's keys only)

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
DRAFTS = os.path.join(HERE, "drafts", "ch3")
SNAPS = os.path.join(ROOT, ".snaps", "art", "ch3")
BG = (24, 20, 32)

# ================================================================ the palette: Chapter 3's new keys
NEW = {
    # ---- the dungeon below the temple (ch3_dungeon.py), D-421 --------------------------------------------------
    # its worked stone under room 1's cold silver light, abyss to glint (the floor's base is e, luma 95)
    "α": 0x0E1016, "β": 0x1C2029, "γ": 0x2C313D, "δ": 0x3E4553, "ε": 0x566074, "ζ": 0x6E7A90, "η": 0x8C98B0,
    "θ": 0xB8C6DC, "ι": 0xE6EEF8,
    # the same stone under room 2's warm gold light, step for step
    "Γ": 0x160E08, "Δ": 0x281C12, "Θ": 0x3C2C1E, "Λ": 0x54402C, "Ξ": 0x725A3E, "Π": 0x907452, "Σ": 0xAE9264,
    "Φ": 0xD8BA7C, "Ψ": 0xF8E6B0,
    # mirror glass in the silver light: deep reflection, glass, sheen
    "κ": 0x4A6684, "λ": 0x7E9EBC, "μ": 0xBCD4E8,
    # mirror glass in the gold light
    "Ω": 0x6E5A40, "б": 0xA8906A, "в": 0xDCC8A0,
    # cold fire: the moon braziers' silver flame, deep to the heart (the heart is ι)
    "г": 0x3C4C98, "д": 0x7090D8, "ж": 0xB4CCF4,
    # verdigris: tarnished bronze on the old fittings
    "з": 0x2E4A44, "и": 0x4E7466,
    # the moon's silver inlay, tarnished to bright (the same in both rooms)
    "ш": 0x7C8698, "щ": 0xB0BAC8, "ы": 0xE0E6EE,
    # the sun's gold inlay, its darkest tarnish (the rest is kit's gold R Q P)
    "й": 0x5A4214,
    # ---- the coast road (ch3_coast.py), D-416, D-417 ---------------------------------------------------------
    # the giant dark trees' crowns, cold and deep (pass 2: darker, cooler): the shade under them to the lit leaf
    "ф": 0x0A1414, "х": 0x11221F, "ц": 0x1A332F, "ч": 0x26463F, "ъ": 0x375C52, "ь": 0x4F7466,
    # their dead-grey bark, crevice to lit ridge; and the grey moss hanging from them
    "э": 0x161616, "ю": 0x2C2A2C, "я": 0x464244, "ё": 0x666064, "Ю": 0x8A9478,
    # the cliffs' and the gorge's rock (pass 2): a cool grey-brown, crevice to the sunlit lip
    "ξ": 0x211B18, "π": 0x3D342D, "φ": 0x5A4D43, "ψ": 0x7A6A5C, "ω": 0x9C8C7A, "ϑ": 0xBFB09A,
    # ---- the Restful Lily (the road's icon now; the Lily's maps later), D-418, D-419 ------------------------
    # cream walls, light to shade
    "Б": 0xF4ECD4, "Ж": 0xDCCCA8, "З": 0xB0A07E,
    # teal trim, deep to light
    "И": 0x16484C, "Й": 0x2A7476, "Ц": 0x5AAAA4,
    # the low brick wall: mortar shade, brick, lit brick
    "Ч": 0x4E241C, "Щ": 0x7E3C2C, "Ъ": 0xA8604A,
    # the lawn mown in stripes, light and dark (D-418: too perfect)
    "τ": 0x78B83E, "σ": 0x6CAC38,
    # the temple's old pale stone in daylight, step for step with the dungeon's (abyss .. the brightest lip)
    "Д": 0x1E1C1E, "Л": 0x3A3634, "П": 0x58524C, "Ф": 0x7A7268, "Ш": 0x9C9486, "Э": 0xBAB2A2, "Ы": 0xD2CBBA,
    "Ь": 0xE6E0D0, "Я": 0xF6F2E6,
    # ---- the Lily's Courtyard (ch3_lily.py), D-420 ------------------------------------------------------------
    # Cyrena's spring: turquoise hot-spring water, deep to the foam (the prettiest water in the Lily)
    "м": 0x0E6470, "н": 0x1A929A, "т": 0x40BEBA, "к": 0x9CE6DA,
    # the lawn in Ambrosia's shade: the two mown stripes, a step darker
    "л": 0x5E9A34, "п": 0x55902F,
}
assert not set(NEW) & set(PAL) and not set(NEW) & set(rv.NEW), (set(NEW) & set(PAL), set(NEW) & set(rv.NEW))
assert all(len(k) == 1 and ord(k) < 0x10000 for k in NEW)
CPAL = dict(PAL)
CPAL.update(rv.NEW)
CPAL.update(NEW)


def keyed(rows, legend):
    """Literal rows drawn with local ASCII keys -> the global keys (anything not in the legend kept as it is)."""
    return [''.join(legend.get(c, c) for c in r) for r in rows]


def tr(table):
    return str.maketrans(table)


def recolour(t, table):
    return T.of([r.translate(table) for r in t.rows()])


def put(t, rows, x, y, wrap=False):
    """Stamp literal rows ('.' skips); without wrap, marks never cross the tile's edge."""
    if not wrap:
        assert 0 <= x and x + max(len(r) for r in rows) <= N and 0 <= y and y + len(rows) <= N, (x, y, rows)
    t.stamp(rows, x, y, wrap=wrap)
    return t


def fill(t, key, x0=0, y0=0, x1=N, y1=N):
    for y in range(y0, y1):
        for x in range(x0, x1):
            t.set(x, y, key)
    return t


def hsh(*a):
    """A small deterministic hash, for hand-seeded variation (no rng)."""
    h = 2166136261
    for v in a:
        h = ((h ^ (v & 0xFFFFFFFF)) * 16777619) & 0xFFFFFFFF
    return h


# ================================================================ tile JSON (export.tile_json's shape, the Chapter 3 palette)
def tile_json(tid, d, source):
    variants = [v.rows() for v in d["variants"]]
    edges = []
    for e in d.get("edges", []):
        out = {"side": e["side"]}
        for k in ("when", "whenNot", "andS"):
            if k in e:
                out[k] = e[k]
        out["rows"] = e["rows"] if isinstance(e["rows"], list) else e["rows"].rows()
        edges.append(out)
    used = {c for rows in variants + [e["rows"] for e in edges] for r in rows for c in r if c != "."}
    for rows in variants:
        assert len(rows) == N and all(len(r) == N for r in rows), tid
        assert "." not in "".join(rows), (tid, "variants are opaque")
        assert len({c for r in rows for c in r}) <= 15, (tid, "15 colours per tile at most",
                                                         len({c for r in rows for c in r}))
    for e in edges:
        assert len(e["rows"]) == N and all(len(r) == N for r in e["rows"]), (tid, e["side"])
    missing = used - set(CPAL)
    assert not missing, (tid, missing)
    return {"id": tid, "size": N, "source": source, "note": d.get("note", ""),
            "palette": {k: "#%06X" % CPAL[k] for k in sorted(used)}, "variants": variants, "edges": edges}


def write_tiles(S, folder, source):
    """Each tile as drafts/ch3/<folder>/<id>.json; a stale file this script no longer makes is removed."""
    out = os.path.join(DRAFTS, folder)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".json") and f[:-5] not in S and not f.startswith("_"):
            os.remove(os.path.join(out, f))
    for tid, d in S.items():
        with open(os.path.join(out, tid + ".json"), "w") as f:
            json.dump(tile_json(tid, d, source), f, indent=1)
            f.write("\n")
    return out


def stats(t):
    from collections import Counter
    c = Counter(ch for r in t.rows() for ch in r)
    return len(c), c.most_common(1)[0][1] * 100 // (N * N)


def luma(k):
    v = CPAL[k]
    return 0.299 * ((v >> 16) & 255) + 0.587 * ((v >> 8) & 255) + 0.114 * (v & 255)


# ================================================================ composing a map (as the game's tile kit does)
def variant_index(x, y, n):
    """index.json's variantHash (mock.variant_index)."""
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


def base_kit():
    """The exported kit as the game gets it (content/ishetar/art/tiles, read only)."""
    import mock
    return mock.load_exported()


def add(kit, S):
    kit.update({k: {"variants": d["variants"], "edges": [dict(e, rows=e["rows"] if isinstance(e["rows"], list)
                                                               else e["rows"].rows()) for e in d.get("edges", [])]}
                for k, d in S.items()})
    return kit


def compose(kit, grid, x, y, anim=None, frame=0):
    """One cell with its edges; neighbours compared by their frame-0 id, as the game does; off the map counts as the
    cell itself, so the map's border gets no edges."""
    H, W = len(grid), len(grid[0])
    own = grid[y][x]
    tid = (anim or {}).get(own, own) if frame else own
    d = kit[tid]
    t = d["variants"][variant_index(x, y, len(d["variants"]))].copy()

    def at(xx, yy):
        return grid[yy][xx] if 0 <= xx < W and 0 <= yy < H else own
    nbs = {"n": at(x, y - 1), "s": at(x, y + 1), "w": at(x - 1, y), "e": at(x + 1, y)}
    for e in d.get("edges", []):
        if edge_applies(e, nbs[e["side"]], nbs["s"]):
            t.over(T.of(e["rows"]))
    return t


def render(kit, grid, anim=None, frame=0):
    from PIL import Image
    im = Image.new("RGBA", (len(grid[0]) * N, len(grid) * N), BG + (255,))
    for y in range(len(grid)):
        for x in range(len(grid[0])):
            im.paste(to_image(compose(kit, grid, x, y, anim, frame).rows(), CPAL), (x * N, y * N))
    return im


def obj_image(rows, pal=None):
    """A keyed object (any size) as an image; pal maps keys to 0xRRGGBB (default CPAL)."""
    from PIL import Image
    pal = pal or CPAL
    h, w = len(rows), len(rows[0])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".":
                v = pal[ch]
                px[x, y] = ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255)
    return im


def place_object(im, obj, x, y):
    """Anchored bottom-centre on its square, as FieldScene draws objects."""
    im.alpha_composite(obj, (x * N + N // 2 - obj.width // 2, (y + 1) * N - obj.height))


# ================================================================ terrain and the walking checks
def terrain_defs(extra=()):
    """terrain.json and movement.json (read only), plus the draft terrain entries `extra`."""
    content = os.path.join(ROOT, "content", "ishetar")
    terr = {t["id"]: t for t in json.load(open(os.path.join(content, "terrain.json")))}
    for t in rv.TERRAIN:
        terr.setdefault(t["id"], t)
    for t in extra:
        terr[t["id"]] = t
    cost = json.load(open(os.path.join(content, "movement.json")))["cost"]
    return terr, cost


def clone_check(extra):
    """Each new piece is exactly the terrain it stands in for: its kind and its cover."""
    terr, _ = terrain_defs()
    out = []
    for t in extra:
        c = t.get("cloneOf")
        if c is None:
            continue
        base = terr[c]
        assert base["kind"] == t["kind"] and base.get("cover") == t.get("cover"), (t, base)
        out.append(t["id"])
    return out


def walk_check(grid, extra, label="", move="foot", start=None):
    """Every square a unit can stand on is joined to every other (4-way, on foot, any number of steps); and every
    square is either standable or blocked (no water or unknown terrain unless the map means it)."""
    terr, cost = terrain_defs(extra)
    H, W = len(grid), len(grid[0])
    unknown = sorted({grid[y][x] for y in range(H) for x in range(W) if grid[y][x] not in terr})
    assert not unknown, unknown
    ok = lambda x, y: cost[move][terr[grid[y][x]]["kind"]] is not None  # noqa: E731
    cells = [(x, y) for y in range(H) for x in range(W) if ok(x, y)]
    kinds = {}
    for y in range(H):
        for x in range(W):
            k = terr[grid[y][x]]["kind"]
            kinds[k] = kinds.get(k, 0) + 1
    start = start or cells[0]
    seen = {start}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in seen and ok(*n):
                seen.add(n)
                q.append(n)
    cut = [c for c in cells if c not in seen]
    head = "%s%dx%d: %s" % (label + " " if label else "", W, H, ", ".join("%d %s" % (v, k) for k, v in sorted(kinds.items())))
    body = ("  every square a unit can stand on (%d) reaches every other, on foot" % len(cells) if not cut else
            "  ! %d squares cut off from %s: %s" % (len(cut), start, " ".join("%d,%d" % c for c in cut)))
    return [head, body], seen


def steps_between(grid, extra, a, b, move="foot"):
    terr, cost = terrain_defs(extra)
    H, W = len(grid), len(grid[0])
    best = {a: 0}
    q = deque([a])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in best:
                c = cost[move][terr[grid[n[1]][n[0]]]["kind"]]
                if c is not None:
                    best[n] = best[(x, y)] + 1
                    q.append(n)
    return best.get(b)


# ================================================================ the cast, for scale on the sheets (read only)
CAST = {
    # name: (module in tools/art-map, or the exported sprite in content/), what it is
    "lyra": ("content:lyra", "Lyra"),
    "sylvarie": ("npc_sylvarie", "Sylvarie"), "solara": ("npc_solara", "Solara"),
    "greensong": ("npc_greensong", "Greensong"), "azirssa": ("npc_azirssa", "Azirssa"),
    "morgana": ("npc_morgana", "Morgana"), "cyrena": ("npc_cyrena", "Cyrena"), "gorba": ("npc_gorba", "Gorba"),
    "th0l": ("npc_th0l", "Th0l"), "morty": ("npc_morty", "Morty"),
    "redcap": ("mon_redcap", "Redcap"), "sprite": ("mon_sprite", "Sprite"), "dryad": ("mon_dryad", "Dryad"),
    "faerie_dragon": ("mon_faerie_dragon", "Faerie Dragon"), "quickling": ("mon_quickling", "Quickling"),
    "mocking_reflection": ("content:mocking-reflection", "Mocking Reflection"),
    "divine_wisp": ("content:divine-wisp", "Divine Wisp"),
}
ENGINE = {"up_a": "up0", "up_b": "up1", "right_a": "right0", "right_b": "right1",
          "left_a": "left0", "left_b": "left1", "down_a": "down0", "down_b": "down1"}


def cast(name):
    """The 8 frames of one of the cast, as images keyed up_a ... down_b."""
    import contextlib
    import importlib
    import io
    src, _ = CAST[name]
    if src.startswith("content:"):
        d = json.load(open(os.path.join(ROOT, "content", "ishetar", "art", "sprites", src[8:] + "-map.json")))
        pal = {k: int(c[1:], 16) for k, c in d["palette"].items()}
        return {k: obj_image(d["frames"][v], pal) for k, v in ENGINE.items()}
    with contextlib.redirect_stdout(io.StringIO()):
        mod = importlib.import_module(src)
        fr = mod.build()
    return {k: obj_image(v, mod.PAL) for k, v in fr.items()}


def ambrosia():
    """Ambrosia (obj_ambrosia.py, pass 2, D-444): 96x120, rendered from its script, never redrawn."""
    import contextlib
    import importlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        mod = importlib.import_module("obj_ambrosia")
        rows = mod.build()
    return obj_image(rows, mod.PAL)


def sehanine_shrine():
    """Sehanine's shrine, version A, the moon altar (obj_sehanine_shrine.py, D-445): 24x24, from its script."""
    import contextlib
    import importlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        mod = importlib.import_module("obj_sehanine_shrine")
        rows = mod.finish(mod.A)
    return obj_image(rows, mod.PAL)


# ================================================================ the review sheets
def font(n):
    from PIL import ImageFont
    return ImageFont.load_default(size=n)


WHITE, GREY, GOLD = (232, 232, 232, 255), (178, 178, 190, 255), (250, 226, 130, 255)


def up(im, k):
    from PIL import Image
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def text_block(d, x, y, lines, w_px=None, size=14, fill=GREY, head=None):
    """Draw lines (wrapped to w_px if given); returns the y below."""
    f = font(size)
    if head:
        d.text((x, y), head, fill=WHITE, font=font(size + 2))
        y += size + 8
    for line in lines:
        if w_px:
            words, cur = line.split(" "), ""
            out = []
            for wd in words:
                t = (cur + " " + wd).strip()
                if d.textlength(t, font=f) > w_px and cur:
                    out.append(cur)
                    cur = wd
                else:
                    cur = t
            out.append(cur)
        else:
            out = [line]
        for i, o in enumerate(out):
            d.text((x + (12 if i else 0), y), o, fill=fill, font=f)
            y += size + 4
    return y


def tile_cell(kit, tid, v=0):
    return to_image(kit[tid]["variants"][v].rows(), CPAL)


def tiles_sheet(path, title, sub, kit, groups, assemblies, notes, guesses, width=1800):
    """A tileset review sheet: each group's tiles (every variant at 3x, its 1x beside it), then the assemblies (small
    patches composed with their edges, with the cast standing on them, at 1x and 3x), then the notes and guesses.
    groups: [(heading, [(tid, label)])]; assemblies: [(heading, grid of ids, [(image, x, y)], anim)]."""
    from PIL import Image, ImageDraw
    c = Image.new("RGBA", (width, 12000), BG + (255,))
    d = ImageDraw.Draw(c)
    pad, k = 16, 3
    d.text((pad, 8), title, fill=WHITE, font=font(18))
    y = text_block(d, pad, 34, sub, width - 2 * pad)
    y += 8
    for head, items in groups:
        d.text((pad, y), head, fill=GOLD, font=font(15))
        y += 22
        x = pad
        rowh = 0
        for tid, label in items:
            vs = kit[tid]["variants"]
            wneed = len(vs) * (N * k + N + 10) + 6
            if x + wneed > width - pad:
                x = pad
                y += rowh
                rowh = 0
            for i, v in enumerate(vs):
                im = to_image(v.rows(), CPAL)
                c.paste(up(im, k), (x, y))
                c.paste(im, (x + N * k + 3, y))
                x += N * k + N + 10
            d.text((x - len(vs) * (N * k + N + 10), y + N * k + 3), "%s%s" % (label, "" if len(vs) == 1 else
                                                                                   " (%d variants)" % len(vs)),
                   fill=WHITE, font=font(12))
            x += 10
            rowh = max(rowh, N * k + 24)
        y += rowh + 8
    for head, grid, things, anim in assemblies:
        if head:
            y = text_block(d, pad, y, [head], width - 2 * pad, size=15, fill=GOLD) + 4
        ims = []
        for fr in ([0, 1] if anim else [0]):
            im = render(kit, grid, anim, fr)
            for (spr, gx, gy) in things:
                place_object(im, spr, gx, gy)
            ims.append(im)
        big = up(ims[0], k)
        kk = k
        while pad + ims[0].width + pad + big.width > width - pad and kk > 1:
            kk -= 1
            big = up(ims[0], kk)
        c.paste(ims[0], (pad, y))
        if len(ims) > 1:
            c.paste(ims[1], (pad, y + ims[0].height + 6))
            d.text((pad, y + 2 * ims[0].height + 10), "1x, frames 0 and 1", fill=GREY, font=font(12))
        c.paste(big, (pad + ims[0].width + pad, y))
        y += max(big.height, 2 * ims[0].height + 30) + 16
    if notes:
        y = text_block(d, pad, y, notes, width - 2 * pad, head="Notes")
        y += 8
    if guesses:
        y = text_block(d, pad, y, guesses, width - 2 * pad, head="Guesses for the user to confirm", fill=GOLD)
    c = c.crop((0, 0, width, y + pad))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c.save(path)
    return path


def numbered(big, cell, W, H, marks=()):
    """The map with a faint grid and column/row numbers round it; marks: [(x, y, w, h, label, colour)]."""
    from PIL import Image, ImageDraw
    m = 30
    out = Image.new("RGBA", (big.width + 2 * m, big.height + 2 * m), BG + (255,))
    over = Image.new("RGBA", big.size, (0, 0, 0, 0))
    o = ImageDraw.Draw(over)
    for i in range(1, W):
        o.line((i * cell, 0, i * cell, big.height), fill=(255, 255, 255, 52))
    for i in range(1, H):
        o.line((0, i * cell, big.width, i * cell), fill=(255, 255, 255, 52))
    for (x, y, w, h, lab, col) in marks:
        o.rectangle((x * cell + 2, y * cell + 2, (x + w) * cell - 3, (y + h) * cell - 3), outline=col + (255,), width=3)
        if lab:
            o.text((x * cell + 6, y * cell + 4), lab, fill=col + (255,), font=font(13))
    b = big.copy()
    b.alpha_composite(over)
    out.paste(b, (m, m))
    d = ImageDraw.Draw(out)
    f = font(12)
    for i in range(W):
        cx = m + i * cell + cell // 2
        d.text((cx, m - 4), str(i), fill=WHITE, font=f, anchor="ms")
        d.text((cx, m + big.height + 4), str(i), fill=WHITE, font=f, anchor="mt")
    for i in range(H):
        cy = m + i * cell + cell // 2
        d.text((m - 4, cy), str(i), fill=WHITE, font=f, anchor="rm")
        d.text((m + big.width + 4, cy), str(i), fill=WHITE, font=f, anchor="lm")
    return out


def map_sheet(path, title, sub, base, W, H, marks, key, lineup, notes, guesses, checks, k=2, extra=()):
    """A map review sheet: the map at k x; the same with a numbered grid and the marks (joins, arrival spots); the map
    at 1x; the cast for scale on a crop of the map at 3x; then the key, the checks, the notes and the guesses.
    base: the rendered map (1x); lineup: (image at 1x, caption); extra: [(image, caption)] shown after the lineup."""
    from PIL import Image, ImageDraw
    big = up(base, k)
    grid_im = numbered(big, N * k, W, H, marks)
    pad = 16
    width = max(pad + big.width + pad + grid_im.width + pad, 1500)
    c = Image.new("RGBA", (width, 20000), BG + (255,))
    d = ImageDraw.Draw(c)
    d.text((pad, 8), title, fill=WHITE, font=font(18))
    y = text_block(d, pad, 34, sub, width - 2 * pad) + 8
    c.paste(big, (pad, y + 30))
    c.paste(grid_im, (pad + big.width + pad, y))
    y += max(big.height + 30, grid_im.height) + 16
    d.text((pad, y), "1x (the game's own size; the phone shows about 2.6x)", fill=GOLD, font=font(14))
    c.paste(base, (pad, y + 20))
    x2 = pad + base.width + 2 * pad
    yy = y
    if lineup is not None:
        im, cap = lineup
        d.text((x2, yy), cap, fill=GOLD, font=font(14))
        c.paste(up(im, 3), (x2, yy + 20))
        yy += im.height * 3 + 36
    for im, cap in extra:
        d.text((x2, yy), cap, fill=GOLD, font=font(14))
        c.paste(im, (x2, yy + 20))
        yy += im.height + 36
    y = max(y + 20 + base.height, yy) + 16
    col_w = (width - 3 * pad) // 2
    y1 = text_block(d, pad, y, key, col_w, head="Key")
    y2 = text_block(d, pad * 2 + col_w, y, checks, col_w, head="Checks", fill=(170, 220, 170, 255))
    y = max(y1, y2) + 12
    if notes:
        y = text_block(d, pad, y, notes, width - 2 * pad, head="Notes") + 8
    if guesses:
        y = text_block(d, pad, y, guesses, width - 2 * pad, head="Guesses for the user to confirm", fill=GOLD)
    c = c.crop((0, 0, width, y + pad))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c.save(path)
    return path


def lineup_on(base, x0, y0, w, h, people):
    """A crop of the rendered map (w x h squares from x0, y0) with the cast standing on it, for scale and contrast:
    people: [(frames image, x, y)] in the crop's own squares."""
    im = base.crop((x0 * N, y0 * N, (x0 + w) * N, (y0 + h) * N))
    for (spr, x, y) in people:
        im.alpha_composite(spr, (x * N, y * N))
    return im
