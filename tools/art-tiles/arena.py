"""The training arena (DRAFT, not wired into the game): a small bare practice paddock behind Ishetar's tavern, where
the party fights wooden training dummies. The user's design: 12 x 12, mostly flat dirt, a fence round the edge, a patch
of grass and a couple of hay bales and fence posts to practise terrain on; the party starts at the bottom, the dummies
come from the top.

    python3 -I arena.py            # writes the draft map and tile to drafts/, the renders to .snaps/art/arena/,
                                   # and prints the checks
    python3 -I arena.py --check    # prints the checks only

What it reuses and what is new:
- the dirt is `path` (trodden earth), the grass patch `grass`, the two lone posts `fence` (a post on its own square of
  grass; with no fence beside it, it draws no rails): existing terrain and existing tiles, unchanged.
- the hay bales are one new tile, `hayBale`: a straw bale with two twine bands, drawn by hand (literal rows, no rng) on
  the path's own dirt, ink-outlined like the den's boulders and the fallen log. Its terrain is a copy of the fallen log
  (`logW`: rough, +1 Defense), labelled "Hay bale", the way Phase 6's pieces copy the terrain they stand for.
- the fence round the edge is `fenceRingA` and `fenceRingB`: the fence's own art and terrain under two ids, so its rails
  run along the ring and never off the map (see RING). No new pixels.

Nothing here is read by the game: the map and the tiles live in tools/art-tiles/drafts/, outside content/ (a file in a
subfolder of content/ishetar/encounters/ fails validate-content: collections are one level deep). tiles.build() and
export.py don't include them. Wiring it in later: add build()'s tiles to tiles.build() and RING to tiles.GRASSY, the
TERRAIN entries to terrain.json, the ids to keys.ts TILE_INDEX and catalog.json, and turn the draft map into an
encounter (its units, party and the dummies are not part of this draft).
"""
import json
import os
import sys
from collections import deque

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import N, PAL, T  # noqa: E402
import tiles as tl  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
CONTENT = os.path.join(ROOT, "content", "ishetar")
DRAFTS = os.path.join(HERE, "drafts")
SNAPS = os.path.join(ROOT, ".snaps", "art", "arena")


# ================================================================ the hay bale
# A rectangular straw bale lying east-west, seen from above and the south like the boulders: the top lit (S P, a few
# Q straws running along it), the south face in shade (Q with R straws, R along its foot), the east end a step darker;
# two twine bands round it (M on the lit top, L on the shaded face). Ink outline with rounded corners; its shadow falls
# on the dirt to the south-east (j), lit from the upper left like everything else.
BALE = [
    "..################..",
    ".#SSPPPMPPPPPMPPPQ#.",
    "#SPPPPPMPPPPPMPPPQQ#",
    "#PPPPPPMPQQQPMPPPQQ#",
    "#PPQQPPMPPPPPMPQQPQ#",
    "#PPPPPPMPPPPQMPPPQQ#",
    "#QQQQQQLQQQQQLQQQQR#",
    "#QRRQQQLQQQQQLQRRQR#",
    "#QQQQRRLRQQQQLQQQRR#",
    "#QQQQQQLQQRRQLQQQRR#",
    "#RQQRRQLQQQQQLRRQRR#",
    "#RRRRRRLRRRRRLRRRRR#",
    ".#RRRRRLRRRRRLRRRR#.",
    "..################..",
]
BALE_AT = (2, 4)  # the same place in every variant, so the grass lip can be cut round it (bale_lip)
BALE_SHADOW = [(20, y) for y in range(3, 13)] + [(19, 13)] + [(x, 14) for x in range(3, 21)]
# loose straws on the dirt, a different few per variant (P lit, Q body)
STRAWS = [
    [(3, 20, "Q"), (4, 20, "P"), (19, 2, "P"), (20, 2, "Q")],
    [(1, 19, "P"), (2, 20, "Q"), (3, 20, "Q"), (21, 20, "P"), (6, 2, "Q"), (7, 2, "P")],
]


def bale_mask():
    """The pixels the bale and its shadow cover, in tile coordinates."""
    bx, by = BALE_AT
    m = {(bx + x, by + y) for y, r in enumerate(BALE) for x, c in enumerate(r) if c != "."}
    return m | {(bx + x, by + y) for (x, y) in BALE_SHADOW}


def hay_bale(v):
    """A hay bale on the yard's dirt (the path tile's own variant v under it)."""
    t = tl.path(31 + v)  # the path tile's variants 0 and 1 (tiles.build(): path(31), path(32))
    for (x, y) in BALE_SHADOW:
        t.set(BALE_AT[0] + x, BALE_AT[1] + y, "j")
    t.stamp(BALE, *BALE_AT)
    for (x, y, c) in STRAWS[v]:
        assert (x, y) not in bale_mask(), (x, y)
        t.set(x, y, c)
    return t


def bale_lip(side):
    """The path's grass lip (tiles.grass_fringe) where grass lies beside the bale, cut round the bale so the grass
    never draws over it."""
    t = tl.grass_fringe(side)
    for (x, y) in bale_mask():
        t.set(x, y, ".")
    return t


# The fence round the yard. The kit counts a neighbour off the map as the same tile as the cell (index.json, offMap),
# so a ring of plain `fence` along the map's edge grows a rail out of the map from every post. The ring is drawn with
# two copies of the fence instead, the fence's own art and terrain, alternating round the ring (checkerboard parity):
# each joins its rails to the other and to `fence`, never to itself, so the rails run along the ring and never off the
# map. The two lone posts in the yard are the plain `fence`.
RING = ["fenceRingA", "fenceRingB"]
# what raises the path's grass lip: the kit's list plus the ring (wiring it in adds these names to tiles.GRASSY, as
# Q-23 and Phase 6 did: names only, so no existing map changes)
GRASSY = tl.GRASSY  # the ring is in tiles.GRASSY since the arena was wired in (D-240)


def ring_id(x, y):
    return RING[(x + y) % 2]


def build():
    """The draft's new tiles, in the shape tiles.build() returns."""
    import town
    S = {"hayBale": {"variants": [hay_bale(0), hay_bale(1)],
                     "edges": [{"side": s, "when": GRASSY, "rows": bale_lip(s).rows()} for s in "nesw"],
                     "note": "a straw bale with two twine bands on the yard's dirt (rough: Hay bale, a copy of the "
                             "fallen log); the grass lip where grass lies, cut round the bale"}}
    for me, other in (RING, RING[::-1]):
        S[me] = {"variants": [town.fence(361), town.fence(362)],
                 "edges": [{"side": s, "when": ["fence", other], "rows": town.fence_rail(s).rows()} for s in "nesw"],
                 "note": "the fence round a yard at the map's edge: the fence's own art; alternates with %s round the "
                         "ring so its rails join along the ring, never off the map (Fence, blocked)" % other}
    return S


# ================================================================ terrain
# The bale is cover: rough (2 to enter on foot, 3 armoured, 1 for skirmishers and flyers) with +1 Defense, exactly the
# fallen log's terrain. Posts are the fence's own terrain (blocked). Dirt and grass are open with no land effect.
TERRAIN = [{"id": "hayBale", "kind": "rough", "defense": 1, "label": "Hay bale", "tile": "hayBale"}] + \
          [{"id": r, "kind": "blocked", "label": "Fence", "tile": r} for r in RING]
CLONE_OF = {"hayBale": "logW", "fenceRingA": "fence", "fenceRingB": "fence"}
OWN_LABEL = {"hayBale": "Hay bale"}  # the clones keep their source's label, except the bale, named for what is drawn

# ================================================================ the map
# x 0-11, y 0-11. The fence rings the yard (R: fenceRingA or B by parity, filled in by grid()) with a two-square gate
# at the top centre (x 5 and 6), where the dummies come in. In the yard: two hay bales (B) on the flanks, two lone
# posts (F) across the middle, a patch of grass (.) to the right of the party.
LEGEND = {"=": "path", ".": "grass", "F": "fence", "B": "hayBale", "R": "fenceRing"}
ROWS = [
    "RRRRR==RRRRR",
    "R==========R",
    "R==========R",
    "R==========R",
    "R==========R",
    "R=B===F====R",
    "R========B=R",
    "R===F==..==R",
    "R======...=R",
    "R==========R",
    "R==========R",
    "RRRRRRRRRRRR",
]
HERO_STARTS = [(5, 9), (6, 9), (5, 10), (6, 10), (4, 10)]
# each 8 or more squares from every hero start: out of reach of a melee unit with the standard move 6 on its first turn
# (the starting-gap rule, note 23), whatever the dummies turn out to be
DUMMY_STARTS = [(6, 1), (3, 2), (8, 2)]
SPAWN = (5, 0)


def terrain_defs():
    terr = {t["id"]: t for t in json.load(open(os.path.join(CONTENT, "terrain.json")))}
    for t in TERRAIN:
        assert t["id"] not in terr, t["id"]
        terr[t["id"]] = t
    cost = json.load(open(os.path.join(CONTENT, "movement.json")))["cost"]
    return terr, cost


def grid():
    return [[ring_id(x, y) if c == "R" else LEGEND[c] for x, c in enumerate(row)] for y, row in enumerate(ROWS)]


def legend_out():
    """The legend as an encounter would carry it: one character per terrain id (the ring's two ids get their own)."""
    out = {c: t for c, t in LEGEND.items() if c != "R"}
    out.update({"A": "fenceRingA", "Z": "fenceRingB"})
    return out


def rows_out():
    inv = {t: c for c, t in legend_out().items()}
    return ["".join(inv[t] for t in row) for row in grid()]


def walk(g, start, terr, cost, block=()):
    """Cheapest foot cost from start to every square (open 1, rough 2)."""
    H, W = len(g), len(g[0])
    best = {start: 0}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if not (0 <= nx < W and 0 <= ny < H) or (nx, ny) in block:
                continue
            c = cost["foot"][terr[g[ny][nx]]["kind"]]
            if c is None:
                continue
            d = best[(x, y)] + c
            if d < best.get((nx, ny), 1e9):
                best[(nx, ny)] = d
                q.append((nx, ny))
    return best


def check():
    terr, cost = terrain_defs()
    g = grid()
    out = []
    assert len(g) == 12 and all(len(r) == 12 for r in g), "12 x 12"
    marks = [("hero start", p) for p in HERO_STARTS] + [("dummy", p) for p in DUMMY_STARTS] + [("spawn", SPAWN)]
    assert len(HERO_STARTS) == 5 and len(DUMMY_STARTS) == 3
    assert len({p for _, p in marks}) == len(marks), "one mark per square"
    for what, (x, y) in marks:
        k = terr[g[y][x]]["kind"]
        if k != "open":
            out.append("  ! %s at %d,%d stands on %s (%s)" % (what, x, y, g[y][x], k))
    # clones: the bale is the fallen log's terrain exactly (kind, land effect), under its own label
    for tid, src in CLONE_OF.items():
        a, b = terr[tid], terr[src]
        for k in ("kind", "defense", "resilience"):
            if a.get(k) != b.get(k):
                out.append("  ! %s's %s differs from %s's" % (tid, k, src))
        if a["label"] != OWN_LABEL.get(tid, b["label"]):
            out.append("  ! %s's label is %r" % (tid, a["label"]))
    # the ring alternates, so no two ring cells of one id touch (their rails would not join)
    for y in range(len(g)):
        for x in range(len(g[0])):
            for nx, ny in ((x + 1, y), (x, y + 1)):
                if nx < len(g[0]) and ny < len(g) and g[y][x] in RING and g[y][x] == g[ny][nx]:
                    out.append("  ! %s at %d,%d and %d,%d" % (g[y][x], x, y, nx, ny))
    # every hero start walks to every dummy square and the spawn; how far the nearest hero start is, in squares and in
    # foot move (the dummies have no stats yet: a unit with move 6 and reach r can hit on its first turn if move <= 6 + r)
    gap = []
    for (dx, dy) in DUMMY_STARTS + [SPAWN]:
        d = walk(g, (dx, dy), terr, cost)
        for h in HERO_STARTS:
            if h not in d:
                out.append("  ! hero start %d,%d can't reach %d,%d" % (h + (dx, dy)))
        manh = min(abs(hx - dx) + abs(hy - dy) for (hx, hy) in HERO_STARTS)
        gap.append((min(d.get(h, 10 ** 6) for h in HERO_STARTS), manh, (dx, dy)))
    kinds = {}
    for row in g:
        for t in row:
            kinds[t] = kinds.get(t, 0) + 1
    head = ["training-arena (draft) 12x12: " + ", ".join(
        "%d %s (%s%s)" % (n, t, terr[t]["kind"], ", +%d Defense" % terr[t]["defense"] if terr[t].get("defense") else "")
        for t, n in sorted(kinds.items(), key=lambda kv: -kv[1]))]
    for (mv, manh, (dx, dy)) in sorted(gap):
        head.append("  %s %d,%d: the nearest hero start is %d squares away, %d move on foot" % (
            "spawn" if (dx, dy) == SPAWN else "dummy", dx, dy, manh, mv))
    return head + out


def tile_checks(S):
    """The tile checks the exported kit is held to (export.tile_json's asserts: 24x24, opaque variants, at most 15
    colours a tile; tileKit.checkKit: every key in the palette, edges 24x24), plus the grammar's numbers (study.py
    --ours prints these for the wired tiles)."""
    import export
    out = []
    for tid, d in S.items():
        j = export.tile_json(tid, d)  # asserts
        for v in j["variants"] + [e["rows"] for e in j["edges"]]:
            for ch in "".join(v):
                assert ch == "." or ch in j["palette"], (tid, ch)
        cols = [tl.stats(v) for v in d["variants"]]
        ink = [sum(r.count("#") for r in v.rows()) * 100 // (N * N) for v in d["variants"]]
        out.append("  %s: %s; ink %s%% of the tile; palette %s (all from kit.PAL, no new colours)" % (
            tid, " | ".join("%d colours, base %d%%" % c for c in cols), "/".join(map(str, ink)), "".join(sorted(j["palette"]))))
    return out


def write_drafts(S):
    import export
    os.makedirs(DRAFTS, exist_ok=True)
    for tid, d in S.items():
        j = export.tile_json(tid, d)
        j["source"] = "tools/art-tiles/arena.py (draft, not in the kit)"
        with open(os.path.join(DRAFTS, tid + ".json"), "w") as f:
            json.dump(j, f, indent=1)
            f.write("\n")
    pt = lambda p: {"x": p[0], "y": p[1]}
    m = {
        "id": "training-arena",
        "name": "Training arena (draft)",
        "status": "draft: not an encounter and not loaded by the game; tools/art-tiles/arena.py writes it",
        "about": "A small bare practice paddock behind Ishetar's tavern, where the party fights wooden training dummies (the user's design).",
        "legend": legend_out(),
        "terrain": TERRAIN,
        "cloneOf": CLONE_OF,
        "rows": rows_out(),
        "heroStarts": [pt(p) for p in HERO_STARTS],
        "dummyStarts": [pt(p) for p in DUMMY_STARTS],
        "spawn": pt(SPAWN),
    }
    with open(os.path.join(DRAFTS, "training-arena.map.json"), "w") as f:
        json.dump(m, f, indent=2)
        f.write("\n")


# ================================================================ renders
def render(S):
    """The full map at 1x and 3x, clean and with the marks. Uses the exported kit (mock.load_exported) plus the draft."""
    from PIL import Image, ImageDraw
    import mock
    kit = mock.load_exported()
    kit.update({k: {"variants": d["variants"], "edges": [dict(e, rows=e["rows"]) for e in d["edges"]]} for k, d in S.items()})
    for e in kit["path"]["edges"]:  # wiring adds the ring to tiles.GRASSY; until then, the render adds it to the path's lip
        if e.get("when") == tl.GRASSY:
            e["when"] = GRASSY
    g = grid()
    one = mock.render_map(kit, g)
    os.makedirs(SNAPS, exist_ok=True)
    one.save(os.path.join(SNAPS, "training-arena-1x.png"))
    k = 3
    big = one.resize((one.width * k, one.height * k), Image.NEAREST)
    big.save(os.path.join(SNAPS, "training-arena-3x.png"))
    # the marks: hero starts blue, dummy squares red, the spawn orange; a frame inside the square and its letter
    marked = big.copy()
    d = ImageDraw.Draw(marked)
    cell = N * k
    style = {"hero": ((80, 168, 248), "H"), "dummy": ((240, 64, 56), "D"), "spawn": ((248, 160, 32), "S")}
    for what, pts in (("hero", HERO_STARTS), ("dummy", DUMMY_STARTS), ("spawn", [SPAWN])):
        col, letter = style[what]
        for i, (x, y) in enumerate(pts):
            x0, y0 = x * cell, y * cell
            for w in range(3):
                d.rectangle([x0 + 3 + w, y0 + 3 + w, x0 + cell - 4 - w, y0 + cell - 4 - w], outline=col + (255,))
            tag = letter + (str(i + 1) if what == "hero" else "")
            d.rectangle([x0 + 6, y0 + 6, x0 + 8 + 6 * len(tag) + 2, y0 + 19], fill=(16, 16, 24, 255))
            d.text((x0 + 9, y0 + 7), tag, fill=col + (255,))
    pad, foot = 12, 64
    canvas = Image.new("RGBA", (marked.width + 2 * pad, marked.height + 2 * pad + foot), (24, 20, 32, 255))
    canvas.paste(marked, (pad, pad))
    d = ImageDraw.Draw(canvas)
    y = marked.height + pad + 8
    d.text((pad, y), "Training arena (draft), 12 x 12 at 3x.  H1-H5 hero starts   D dummy starts   S spawn (in the top gate)", fill=(232, 232, 232, 255))
    d.text((pad, y + 16), "Dirt = Path (open)   grass patch = Grass (open)   fence ring and the two lone posts = Fence (blocked)   "
                          "bales = Hay bale (rough, +1 Defense)", fill=(200, 200, 200, 255))
    d.text((pad, y + 32), "Rendered by tools/art-tiles/arena.py with the exported kit plus the draft tiles, as the game's tile kit composes them.",
           fill=(160, 160, 160, 255))
    canvas.save(os.path.join(SNAPS, "training-arena-3x-marked.png"))
    return [os.path.join(SNAPS, n) for n in ("training-arena-1x.png", "training-arena-3x.png", "training-arena-3x-marked.png")]


if __name__ == "__main__":
    S = build()
    print("\n".join(check()))
    print("tile checks:")
    print("\n".join(tile_checks(S)))
    if "--check" not in sys.argv:
        write_drafts(S)
        for p in render(S):
            print("wrote", p)
        print("wrote", os.path.join(DRAFTS, "training-arena.map.json"), "and", ", ".join(os.path.join(DRAFTS, k + ".json") for k in S))
