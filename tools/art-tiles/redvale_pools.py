"""Chapter 2's Red Vale site fight at the Helm-Faced Pool: the battle map, pass 1 (DRAFT, not wired into the game).

    python3 -I redvale_pools.py      # writes drafts/redvale/battle/helm-faced-pool.json, the new tile drafts in
                                     # drafts/redvale/battle/helm-faced-pool-tiles/, and
                                     # .snaps/art/battle/helm-faced-pool-pass1.png, and prints the checks

Rock-ringed pools in a basin on the vale floor, laid out after the user's old map (art-reference/red-vale/battle-maps/
Pools.png) as a layout guide only, redrawn in the vale's tiles: two big pools across the north joined by a channel to a
third in the middle, a smaller one west and one in the south-west corner, a little one south; boulders ringing each;
walkable shelves of ground between them; brush in the corners where the old map has its palms. 20 x 20, as the Spear.
Left out of the old map: its bones and the skull by the north pools (a skull there could be read as the site's helm),
so nothing on the map can be taken for the relic; and its watermark.

The pools are the overworld icon's (redvale_places.pool): still, dark water (the icon's $ % *, mist ~ s over it), not
the rust bog. Drawn as the rust bog is (redvale.bog_water: its stagnant surface, its two frames), recoloured; where it
meets the land, a rim of small wet stones, so each pool reads as ringed with rock between the boulders. Their walking
rule is the bog's, still undecided: the map works whether they block (every square of ground is reachable round them)
or are rough (the checks run both ways). Swapping them for the rust bog is
one legend entry: the same terrain kind.

Pieces: the approved vale set (redvale.py) as drawn; valeRock (the boulders: Chapter 1's rock in the vale's olive, from
the Spear's drafts, redvale_spear.py); and one new piece, the still pool (stillPool0/1, as the bog's terrain).

The party, six with the first guest (H6), starts at the south edge; ten numbered enemy squares wait about a quarter of
the way down (the user's call on the Spear), beside the boulders round the north pools and in scrub. No monsters are
drawn: which enemies fight here is the user's call. The checks are battlemaps.py's own (check()), imported, never run
as a script.
"""
import json
import os
import re
import sys
from collections import deque

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import N, to_image  # noqa: E402
import tiles as tl  # noqa: E402
import redvale as rv  # noqa: E402
import redvale_spear as sp  # noqa: E402  (valeRock)
import battlemaps as bm  # noqa: E402  (its checks only; nothing here writes content/)

NAME = "helm-faced-pool"
OUT_JSON = os.path.join(rv.DRAFTS, "battle", NAME + ".json")
OUT_TILES = os.path.join(rv.DRAFTS, "battle", NAME + "-tiles")
OUT_PNG = os.path.join(rv.ROOT, ".snaps", "art", "battle", NAME + "-pass1.png")
REF = os.path.normpath(os.path.join(rv.ROOT, "..", "art-reference", "red-vale", "battle-maps", "Pools.png"))

# ================================================================ the still pool
# The rust bog's surface in the icon's water: its rust base | -> $, its dark pools and swell ` -> !, its lit wavelets
# and floating mats ? -> %, the pale catch of light v -> *, the dull sheen u -> &; the dead sedge grey in the mist
# (} ' -> &, / -> o, ) -> !). Mist lies over it in streaks (the icon's ~ s); frame 1 drifts each a pixel east.
STILL = str.maketrans({"|": "$", "`": "!", "?": "%", "v": "*", "J": "%", "u": "&",
                       "}": "&", "'": "&", "/": "o", ")": "!"})
MIST = [
    [(["~ss~~"], 4, 9), (["~s~"], 14, 17)],
    [(["~~ss~"], 9, 4), (["~s~~"], 3, 18)],
    [(["~s~"], 2, 8)],
]
POOL_IDS = ["stillPool0", "stillPool1"]
# The rim, where a pool meets anything but pool: wet stones of every size along the bank (lit q on top, r on the big
# ones, p, o shade at their foot) with their dark shadow on the water (!), and wet mud between them (o), so every pool
# reads as ringed with rock between the boulders, and none as a built basin. Read from the bank inward; it repeats every
# 24 px, so a run of pool meets itself.
RIM_SPANS = [("stone", 5, 3), ("gap", 1, 0), ("stone", 3, 2), ("mud", 2, 0), ("stone", 6, 4), ("stone", 2, 2),
             ("mud", 2, 0), ("stone", 3, 3)]


def rim_rows():
    rows = [["."] * N for _ in range(5)]
    x = 0
    for (kind, w, h) in RIM_SPANS:
        for i in range(w):
            col = x + i
            if kind == "gap":
                rows[0][col] = "o"
            elif kind == "mud":
                rows[0][col], rows[1][col] = "o", "!"
            else:
                end = i in (0, w - 1)
                for d in range(h):
                    if d == h - 1 and end and w > 2:
                        continue                  # the stone's rounded foot
                    if d == 0:
                        k = "r" if h >= 3 and not end and i <= w // 2 else "q"
                    elif d == h - 1:
                        k = "o"
                    else:
                        k = "p" if (i == w - 1 or d > 1) else "q"
                    rows[d][col] = k
                if not end:
                    rows[h][col] = "!"            # its shadow on the water
        x += w
    assert x == N, x
    return ["".join(r) for r in rows]


RIM = rim_rows()


def still_water(frame, v):
    t = rv.recolour(rv.bog_water(frame, v), STILL)
    for (rows, x, y) in MIST[v]:
        rv.put(t, rows, x + frame, y)
    return t


def pool_lip(side):
    return tl.side_rows(side, lambda i: [r[i] for r in RIM])


# ================================================================ the set
NEW_TERRAIN = [
    {"id": "stillPool", "kind": "water", "tile": "stillPool0",
     "animate": ["stillPool0", "stillPool0", "stillPool1", "stillPool1"], "cloneOf": "rustBog"},
]
REUSED = {"valeRock": "drafts/redvale/battle/braided-spear-tiles/valeRock.json (the Spear's draft)"}


def build():
    lip = [{"side": s, "whenNot": POOL_IDS, "rows": pool_lip(s).rows()} for s in "nesw"]
    S = {}
    for f in (0, 1):
        S["stillPool%d" % f] = {"variants": [still_water(f, v) for v in range(3)], "edges": lip,
                                "note": "a still, dark pool (the Helm-Faced Pool's water, as its overworld icon), frame "
                                        "%d of 2: the rust bog's stagnant surface recoloured, mist lying over it; a rim "
                                        "of small wet stones where it meets anything but pool" % f}
    return S


def kit_all():
    kit = rv.kit_with_drafts(rv.build())
    S = build()
    kit.update({k: {"variants": d["variants"], "edges": d.get("edges", [])} for k, d in S.items()})
    kit["valeRock"] = {"variants": sp.vale_rock(kit), "edges": []}
    return kit, S


# ================================================================ the map
LEGEND = {".": "valeGrass", ",": "valeWeeds", "s": "valeScrub", "f": "valeForest", "D": "deadTree", "R": "valeRock",
          "~": "stillPool"}
TILE_OF = dict(rv.TILE_OF, valeRock="valeRock", stillPool="stillPool0")
ROWS = [
    "ffs...........ss.sff",
    "f......,...,......sf",
    "..............D.R...",
    "s..RR.R..RR.R..ssR..",
    "s.R~~~~R..~~~R...R..",
    ".R~~~~~R.R~~~~~R..R.",
    "..R~~~R...R~~~~~R...",
    "...RR.....R~~~~R....",
    ".,.......R~~RRR.....",
    ".....R...R~R......RR",
    ".RR.....R~~~~R.,....",
    "..~~R.,..~~~~R......",
    "..~~~R..R~~~R....RR.",
    "..R~R....~~R..RR....",
    "R..R.....RR.........",
    "~~R...R~~R..RR......",
    "~~~R...RR......RR...",
    "~~~R.........,..sffs",
    ".~R.....,........sf.",
    "...sffs.............",
]
W, H = 20, 20
HEROES = [(10, 18), (9, 18), (11, 18), (10, 19), (9, 19), (11, 19)]
ENEMIES = [(17, 5), (15, 3), (14, 4), (11, 3), (8, 4), (8, 5), (5, 3), (1, 4), (1, 6), (0, 4)]
WHERE = ["beside the boulders north-east", "in scrub north-east", "beside the boulders at the east pool's head",
         "between the boulders above the east pool", "on the neck of ground between the pools, by a boulder",
         "on the neck of ground between the pools, between boulders", "between the boulders above the west pool",
         "beside the boulders at the west pool's head", "beside the boulders west of the west pool", "in scrub, west"]


def grid():
    assert len(ROWS) == H and all(len(r) == W for r in ROWS), [len(r) for r in ROWS]
    return [[LEGEND[c] for c in r] for r in ROWS]


def terrain(pool_kind):
    terr, cost = bm.terrain_defs()
    terr = dict(terr)
    for t in rv.TERRAIN + sp.NEW_TERRAIN + NEW_TERRAIN:
        terr[t["id"]] = t
    for k in ("rustBog", "rustBogGear", "stillPool"):
        terr[k] = dict(terr[k], kind=pool_kind)
    return terr, cost


def checks(pool_kind, reach=1):
    """battlemaps.check() on this map, with the draft terrain (the pools, and the bog, as pool_kind) and each marker as
    a foot unit of reach 1 or 3 (stand-ins until the user picks the enemies)."""
    terr, cost = terrain(pool_kind)
    saved = (bm.terrain_defs, bm.mtype, dict(bm.REACH))
    bm.terrain_defs = lambda: (terr, cost)
    bm.mtype = lambda monster: "foot"
    bm.REACH["marker"] = reach
    try:
        out = bm.check(NAME, grid(), [{"x": x, "y": y} for (x, y) in HEROES],
                       [{"x": x, "y": y, "monster": "marker"} for (x, y) in ENEMIES], [])
    finally:
        bm.terrain_defs, bm.mtype = saved[0], saved[1]
        bm.REACH.clear(), bm.REACH.update(saved[2])
    num = {(x, y): i + 1 for i, (x, y) in enumerate(ENEMIES)}
    return [re.sub(r"marker at (\d+),(\d+)", lambda m: "enemy %d at %s,%s" % (num[(int(m[1]), int(m[2]))], m[1], m[2]),
                   line) for line in out]


def walk_check():
    """With the pools blocking: every square of ground reachable from the hero starts."""
    terr, cost = terrain("water")
    g = grid()
    ok = lambda x, y: cost["foot"][terr[g[y][x]]["kind"]] is not None  # noqa: E731
    seen = {HEROES[0]}
    q = deque([HEROES[0]])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in seen and ok(*n):
                seen.add(n)
                q.append(n)
    cut = [(x, y) for y in range(H) for x in range(W) if ok(x, y) and (x, y) not in seen]
    return ["with the pools blocking, every square of ground is reachable from the hero starts" if not cut else
            "  ! with the pools blocking, cut off: %s" % cut]


# ================================================================ output
def write_tiles(S):
    os.makedirs(OUT_TILES, exist_ok=True)
    for f in os.listdir(OUT_TILES):
        if f.endswith(".json") and f[:-5] not in S:
            os.remove(os.path.join(OUT_TILES, f))
    for tid, d in S.items():
        j = rv.tile_json(tid, d)  # asserts: 24 x 24, opaque, 15 colours at most
        j["source"] = "tools/art-tiles/redvale_pools.py (draft, not in the kit)"
        with open(os.path.join(OUT_TILES, tid + ".json"), "w") as f:
            json.dump(j, f, indent=1)
            f.write("\n")
    return OUT_TILES


def write_json():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        f.write("{\n")
        for k, v in (("id", NAME),
                     ("status", "DRAFT, not loaded by the game: the map, the hero starts and numbered enemy squares only "
                                "(no monsters, no backdrop yet). tools/art-tiles/redvale_pools.py writes it"),
                     ("ambush", False), ("size", [W, H]), ("legend", LEGEND)):
            f.write(' %s: %s,\n' % (json.dumps(k), json.dumps(v)))
        f.write(' "newTerrain": [\n' + ",\n".join("  " + json.dumps(t) for t in NEW_TERRAIN) + "\n ],\n")
        f.write(' "newTiles": %s,\n' % json.dumps("drafts/redvale/battle/%s-tiles/" % NAME))
        f.write(' "reusedDrafts": %s,\n' % json.dumps(REUSED))
        f.write(' "rows": [\n' + ",\n".join("  " + json.dumps(r) for r in ROWS) + "\n ],\n")
        f.write(' "heroStarts": [' + ", ".join(json.dumps({"x": x, "y": y}) for (x, y) in HEROES) + "],\n")
        f.write(' "enemyMarkers": [\n' + ",\n".join("  " + json.dumps({"n": i + 1, "x": x, "y": y, "where": w})
                                                    for i, ((x, y), w) in enumerate(zip(ENEMIES, WHERE))) + "\n ]\n}\n")
    json.load(open(OUT_JSON))
    return OUT_JSON


def render_map(kit):
    from PIL import Image
    g = [[TILE_OF.get(t, t) for t in row] for row in grid()]
    im = Image.new("RGBA", (W * N, H * N), rv.BG + (255,))
    for y in range(H):
        for x in range(W):
            im.paste(to_image(rv.compose(kit, g, x, y, 0).rows(), rv.VPAL), (x * N, y * N))
    return im


def sheet(kit, lines):
    from PIL import Image, ImageDraw, ImageFont
    k = 2
    base = render_map(kit)
    big = base.resize((base.width * k, base.height * k), Image.NEAREST)
    cell = N * k
    marked = big.copy()
    over = Image.new("RGBA", big.size, (0, 0, 0, 0))
    o = ImageDraw.Draw(over)
    for i in range(1, W):
        o.line((i * cell, 0, i * cell, big.height), fill=(255, 255, 255, 56))
    for i in range(1, H):
        o.line((0, i * cell, big.width, i * cell), fill=(255, 255, 255, 56))
    font = ImageFont.load_default(size=20)
    small = ImageFont.load_default(size=14)
    for n, (x, y) in enumerate(HEROES, 1):
        o.rectangle((x * cell + 6, y * cell + 6, (x + 1) * cell - 6, (y + 1) * cell - 6), fill=(40, 110, 220, 150),
                    outline=(170, 210, 255, 255), width=2)
        o.text(((x + 0.5) * cell, (y + 0.5) * cell), "H%d" % n, fill=(255, 255, 255, 255), font=font, anchor="mm")
    for n, (x, y) in enumerate(ENEMIES, 1):
        o.rectangle((x * cell + 6, y * cell + 6, (x + 1) * cell - 6, (y + 1) * cell - 6), fill=(200, 40, 40, 150),
                    outline=(255, 190, 170, 255), width=2)
        o.text(((x + 0.5) * cell, (y + 0.5) * cell), str(n), fill=(255, 255, 255, 255), font=font, anchor="mm")
    marked.alpha_composite(over)
    ref = Image.open(REF).convert("RGBA")
    ref = ref.resize((round(ref.width * big.height / ref.height), big.height), Image.LANCZOS)
    m, top, pad = 34, 40, 16
    Wd = pad + big.width + pad + m + big.width + m + pad + ref.width + pad
    Ht = top + m + big.height + m + 20 + 16 * (len(lines) + 1) + pad
    c = Image.new("RGBA", (Wd, Ht), rv.BG + (255,))
    d = ImageDraw.Draw(c)
    white, grey = (230, 230, 230, 255), (175, 175, 185, 255)
    d.text((pad, 6), "Chapter 2, the Helm-Faced Pool (DRAFT, not wired): the battle map, %dx%d in the vale tiles, the "
                     "Spear's boulders and a new still pool (the icon's water, mist over it), 2x. No monsters drawn."
           % (W, H), fill=white, font=small)
    d.text((pad, 22), "left: the map. middle: columns and rows from 0, hero starts H1-H6 at the south edge, enemy squares "
                      "1-10 a quarter of the way down. right: the user's old map (Pools.png), shrunk, for layout only.",
           fill=grey, font=small)
    c.paste(big, (pad, top + m))
    x0, y0 = pad + big.width + pad + m, top + m
    c.paste(marked, (x0, y0))
    for i in range(W):
        cx = x0 + i * cell + cell // 2
        d.text((cx, y0 - 6), str(i), fill=white, font=small, anchor="ms")
        d.text((cx, y0 + big.height + 6), str(i), fill=white, font=small, anchor="mt")
    for i in range(H):
        cy = y0 + i * cell + cell // 2
        d.text((x0 - 6, cy), str(i), fill=white, font=small, anchor="rm")
        d.text((x0 + big.width + 6, cy), str(i), fill=white, font=small, anchor="lm")
    c.paste(ref, (x0 + big.width + m + pad, top + m))
    ty = top + m + big.height + m
    for i, line in enumerate(lines):
        d.text((pad, ty + 16 * i), line, fill=grey, font=small)
    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
    c.save(OUT_PNG)
    return OUT_PNG


if __name__ == "__main__":
    kit, S = kit_all()
    lines = walk_check()
    for kind in ("water", "rough"):
        for reach in (1, 3):
            lines.append("checks with the pools as %s, each square a foot unit, move 6, %s reach %d:" % (
                kind, "melee" if reach == 1 else "ranged", reach))
            res = checks(kind, reach)
            lines += res + ([] if len(res) > 1 else ["  no enemy square reaches a hero on turn 1"])
    print("\n".join(lines))
    for tid, d in S.items():
        print("  %-13s %s" % (tid, " | ".join("%2d colours" % rv.stats(v)[0] for v in d["variants"])))
    a, b = S["stillPool0"]["variants"], S["stillPool1"]["variants"]
    print("  stillPool frame 0 -> 1: %s px change per variant" % "/".join(
        str(sum(p != q for ra, rb in zip(x.rows(), y.rows()) for p, q in zip(ra, rb))) for x, y in zip(a, b)))
    print("wrote", write_tiles(S))
    print("wrote", write_json())
    print("wrote", sheet(kit, lines))
