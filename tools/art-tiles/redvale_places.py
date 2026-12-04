"""The Red Vale's five overworld places (DRAFT, not wired into the game), pass 1, for the user's review.

    python3 -I redvale_places.py     # writes the drafts to drafts/redvale/places/ and the review sheet to
                                     # .snaps/art/tiles/red-vale-places-pass1.png, and prints the colour counts

Drawn the way Chapter 1's world-map places are (coast.py): hand-written rows and hand-placed stamps, no rng; blocked
pieces and objects outlined in ink like the sprites, lit from the upper left, at most 15 colours a tile and 16 an
object.

- The vegepygmy village: a 2x2 tile piece like Ishetar's town (coast.town, townNW..townSE), cut from one 48x48
  canvas into villageNW/NE/SW/SE, on the vale's olive ground so it sits seamlessly in valeGrass. The plant-folk's
  home, not a human town: houses that are giant toadstools (the cap of Elder Sprigg's staff: red, lichen-white
  spots, straw gills) with round bark doors in pale stems, a moss-and-frond dome hut (their sage skin, moss and
  lichen-tipped fronds), a ring of little toadstools, a trodden path. Its colours are the approved map sprites'
  (tools/art-map/out/npc-vegepygmy-*-map.png, npc-sprigg-map.png, npc-thorny-map.png), each on the kit's nearest
  key, and one new key: '_' the vegepygmies' sage (#9CB080), which the kit has nothing near.
- Kareth Varn on his pike: an object, one cell wide, as his approved map sprite has him (tools/art-map/npc_kareth.py):
  hanging from his planted pike, gripping the shaft above his head, feet off the ground. No wound and no blood: the
  pike stands behind him. Two heights for the user to choose between: 24x32, rising above its cell like the
  town's well and chimney, so the spike reads tall; and 24x24, inside its cell like the signpost. At its foot a low
  mound and two shattered lances apart from it (the recap's field of broken cavalry lances).
- The three undead sites, one-cell objects like the Quetzi ruins: high-level icons with no relic in any of them (the
  user's call). The Helm-Faced Pool: dark still pools in a ring of grey rock, mist lying over them (no helm). The
  Braided Spear: the old battlefield, a tattered crimson standard on a plain pole, weathered grave stones and the
  lieutenant's grave broken open (no spear). The Breached Hollow: a farmstead in ruins, a broken gable wall with
  dark doorway and window, bare rafters, rubble, a broken fence (no armour).

Nothing here is read by the game. Wiring it in later: '_' into kit.PAL; the village's tiles into tiles.build() with
a terrain entry (blocked, as the town); the object into objects.build().
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import N, T, to_image  # noqa: E402
import redvale as rv  # noqa: E402
from coast import Big  # noqa: E402
import objects as ob  # noqa: E402

PLACES = os.path.join(rv.DRAFTS, "places")
SAGE = "_"
PPAL = dict(rv.VPAL, **{SAGE: 0x9CB080})


def rows_of(spec, w):
    out = [r for r in spec]
    assert all(len(r) == w for r in out), [(i, len(r)) for i, r in enumerate(out) if len(r) != w]
    return out


# ================================================================ the vegepygmy village (2x2 tiles)
# cap red A, its shade z, lichen spots x; straw gills k with bark j; pale stems x w v; bark doors j round h
BIG_CAP = rows_of([
    ".......AAAAAAAA.......",
    ".....AAxxAAAAAAAAz....",
    "...AAAxxxxAAAAAxAAzz..",
    "..AAAAxxAAAAAAxxxAAzz.",
    ".AAAAAAAAAAAAAAxxAAzzz",
    "AAxxAAAAAAxxAAAAAAzzzz",
    "AxxxxAAAAxxxxAAAAzzzzz",
    "AAxxAAAAAAxxAAAAAzzzzz",
    "zAAAAAAAAAAAAAAzzzzzzz",
    ".zzzzzzzzzzzzzzzzzzzz.",
    "...kjkjkjkjkjkjkjkj...",
], 22)
BIG_STEM = rows_of([
    "xxwwwwwwvv",
    "xwwwwwwwwv",
    "xwjjwwwwvv",
    "xwjhwwwwvv",
    "xwwwwjjjvv",
    "xwwwjhhhjv",
    "xwwwjhhhjv",
    "xwwwjhhhjv",
    "xwwwjhhhjv",
    "xwwwjhhhjv",
], 10)
SMALL_CAP = rows_of([
    ".....AAAAAA.....",
    "...AAxxAAAAAz...",
    "..AAxxxAAAAxAzz.",
    ".AAAxAAAAAxxxAzz",
    "AxxAAAAAAAAxAzzz",
    "AxxAAAAxAAAAzzzz",
    "zAAAAAAAAAAzzzzz",
    ".zzzzzzzzzzzzzz.",
    "...kjkjkjkjk....",
], 16)
SMALL_STEM = rows_of([
    "xwwwwwvv",
    "xwwjjjwv",
    "xwjhhhjv",
    "xwjhhhjv",
    "xwjhhhjv",
    "xwjhhhjv",
], 8)
# the moss dome: sage _ lit, moss > body, deep moss ; shade, lichen x; fronds on top tipped with lichen
FRONDS = rows_of([
    "..x...x...x...",
    "..__.x_..x_...",
    "...__._.__....",
], 14)
DOME = rows_of([
    "......______......",
    "....___x____>>....",
    "...__xx_____>>>...",
    "..___x______>>>>..",
    ".__________>>>>>;.",
    ".______>>__x>>>>;.",
    "___>x__>>>__>>>;;;",
    "_____>>jjjj>>>>>;;",
    "___>>>jhhhhj>>>;;;",
    "__>>>>jhhhhj>>>;;;",
    ">>>>>>jhhhhj>>;;;;",
], 18)
TINY = rows_of([".AA.", "AxAz", ".wv."], 4)          # a little toadstool
TUFT = rows_of(["x._", "_>."], 3)                   # a frond tuft on the ground (no ink, it is ground)
SHADE = "/"                                          # the vale's dark olive: shadows on the ground
# the trodden path from the south edge up to the elder's door: (y, first x, last x) per row, hand-chosen; then specks
PATH_SPANS = [(22, 34, 37), (23, 33, 37), (24, 32, 36), (25, 31, 35), (26, 30, 34), (27, 29, 33), (28, 28, 32),
              (29, 27, 31), (30, 26, 30), (31, 25, 29), (32, 24, 28), (33, 24, 28), (34, 23, 27), (35, 23, 27),
              (36, 23, 27), (37, 22, 26), (38, 22, 26), (39, 22, 26), (40, 22, 26), (41, 23, 27), (42, 23, 27),
              (43, 23, 27), (44, 24, 28), (45, 24, 28), (46, 24, 28), (47, 24, 28)]
PATH_SPECKS = [(35, 23, "j"), (31, 27, "j"), (28, 31, "j"), (25, 35, "j"), (24, 39, "j"), (26, 43, "j"), (25, 46, "j")]


def village():
    b = Big(",")
    # ground: the vale's specks and tufts, hand-placed
    b.dot([(2, 1, "'"), (2, 2, "/"), (13, 0, "'"), (45, 13, "'"), (46, 14, "/"), (1, 22, "'"), (1, 23, "/"),
           (22, 18, "'"), (40, 46, "'"), (41, 47, "/"), (2, 45, "'"), (3, 46, "/"), (20, 2, "/"), (46, 30, "'")])
    # shadows to the lower right of what stands, then the path
    b.put([SHADE * 14, "." + SHADE * 14], 6, 17, solid=False)  # (drawn before the pieces, so never over them)
    b.put(["." + SHADE * 11, ".." + SHADE * 11], 30, 21, solid=False)
    b.put(["." + SHADE * 8, ".." + SHADE * 7], 9, 39, solid=False)
    for (y, x0, x1) in PATH_SPANS:
        b.put(["k" * (x1 - x0 + 1)], x0, y, solid=False)
    b.dot(PATH_SPECKS)
    # the moss dome hut (back left), its fronds, then the elder's toadstool (back right), the small one (front left)
    b.put(FRONDS, 4, 2)
    b.put(DOME, 2, 5)
    b.put(BIG_CAP, 24, 1)
    b.put(BIG_STEM, 30, 12)
    b.put(SMALL_CAP, 3, 23)
    b.put(SMALL_STEM, 7, 32)
    # a ring of little toadstools on a moss patch (front right)
    b.put(["..>_>>..", ">>_>>>>>", ".>>>>;>."], 36, 37, solid=False)
    for (x, y) in [(33, 33), (39, 31), (44, 35), (44, 41), (38, 44), (32, 40)]:
        b.put(TINY, x, y)
    b.outline()
    for (x, y) in [(20, 6), (45, 25), (19, 41), (1, 40)]:
        b.put(TUFT, x, y, solid=False)
    return b


# ================================================================ Kareth Varn on his pike (an object)
# steel s q o, hair w ], skin l, crimson z y, belt L with the oath's gold Q, the pike's shaft M (old wood), its
# blade in steel; at its foot a cairn of stones (q p) on the vale's ground
FIGURE = rows_of([
    "..........lMl...........",
    ".........s.M.o..........",
    "........s..M..o.........",
    ".......sq.www.qo........",
    ".......sq.wlw.qo........",
    "......ssq]wlw]qoo.......",
    "......sqq]zzz]qqo.......",
    ".......qozzQzyoo........",
    "........LLLQLLL.........",
    ".........sqzqo..........",
    ".........sqMqo..........",
    ".........sqMqo..........",
    ".........ooMoo..........",
], 24)
BLADE = rows_of([
    "...........s............",
    "..........sqo...........",
    "..........sqo...........",
    "...........o............",
], 24)
SHAFT = "...........M............"
FOOT = rows_of([                   # a low mound at the pike's foot, two shattered lances stuck in the field apart
    "....................k...",
    "....k..............L....",
    "....M.....M.......L.....",
    "....M....jMj.....L......",
    "....M...jiMij...L.......",
], 24)


def kareth(h):
    """The pike h px tall in a 24 x h object: the blade, two px of bare shaft, Kareth hanging from it by his hands
    with his arms raised round his head (his map sprite's pose), the bare shaft below his feet, two broken lances in
    the mound at its foot; outlined in ink, then its shadow on the ground (no ink)."""
    c = ob.C(24, h)
    c.stamp(BLADE, 0, 0)
    top = 6
    for y in range(4, top):
        c.stamp([SHAFT], 0, y)
    c.stamp(FIGURE, 0, top)
    for y in range(top + len(FIGURE), h - len(FOOT)):
        c.stamp([SHAFT], 0, y)
    c.stamp(FOOT, 0, h - len(FOOT))
    c.outline()
    on_ground(c, ["." * 13 + "///////", "." * 12 + "/////"], 0, h - 2)
    return c


# ================================================================ the three undead sites (objects, one cell each)
# High-level icons, like the Quetzi ruins: no relic in any of them (the user's call), haunted but nothing gory.

def on_ground(c, rows, x, y):
    """A shadow (no ink): drawn only where the canvas is still empty, so it never covers the outline."""
    for dy, r in enumerate(rows):
        for dx, ch in enumerate(r):
            if ch != "." and c.get(x + dx, y + dy) == ".":
                c.set(x + dx, y + dy, ch)


def pad24(spec):
    out = [r + "." * (24 - len(r)) for r in spec]
    assert len(out) == 24 and all(len(r) == 24 for r in out), [(i, len(r)) for i, r in enumerate(out) if len(r) != 24]
    return out


# The Helm-Faced Pool: two still, dark pools in a ring of grey rocks (r q p o), mist (s ~, no ink) lying over them
POOL = pad24([
    "", "", "", "", "",
    "...............rrq",
    "...rrq........rqqqp",
    "..rqqqp.......rqqppo",
    ".rqqqppo..%%%%qqppo",
    ".rqqppo%%%$$$$%%ppo",
    "..qppo%$$$$$$$$$%%rqp",
    "...oo%$$*$$$$$$$$%rqqp",
    "....%$$$$$$$**$$$%qqpo",
    "...%$$$$$$$$$$$*$%qppo",
    "..rq%$$**$$$$$$$%%ooo",
    ".rqqp%$$$$$$$$$%%",
    ".qqpo%%%$$$$$%%.rqp",
    "..ooo..%%%%%%..rqqpo",
    "........rqqp...qqppo",
    ".......rqqppo...ooo",
    "........oooo",
    "", "", "",
])
POOL_MIST = pad24([
    "", "",
    "..........~s~",
    ".....~sss~~...~ss~",
    "........~~~ss~~~",
    "", "", "", "", "",
    ".........~ss~~",
    "......~~~.....~s~",
    "",
    "..........~s~~",
    "", "", "", "", "", "", "", "", "", "",
])


def pool():
    c = ob.C(24, 24)
    c.stamp(POOL, 0, 0)
    c.outline()
    c.stamp(POOL_MIST, 0, 0)
    on_ground(c, ["........//////////"], 0, 20)
    return c


# The Braided Spear: the old battlefield where the oathbound dead rose: a tattered crimson standard on its pole (no
# spearhead: a knob), three weathered grave stones, one leaning, and the lieutenant's grave broken open
SPEAR_FIELD = pad24([
    "",
    "....JMJ",
    "..LLLMLLLL",
    "..AAAzAAzy",
    "..AAAAAzzy",
    "..AzAAAzzy",
    "..AAzAzzy",
    "..zAz.Mzy",
    "..zy..Mz",
    "...y..M.........rq",
    "......M...rq...rqqp",
    "......M..rqqp..rqqp",
    "......M..rqpp.rqqp...rq",
    "......M..qqpo.qqpo..rqqp",
    "......M..qqpo.qqpo..rqpp",
    "......M..qppo.qppo..qqpo",
    ".....jMj.........jj.qqpo",
    "...jjiMijj....jjiijjqppo",
    "..jiiiiiij..jiiJJJJiij",
    "...jjjjjj..jiJJJJJJJiij",
    "............jjiiiiiijj",
    "", "", "",
])


def braided_spear():
    c = ob.C(24, 24)
    c.stamp(SPEAR_FIELD, 0, 0)
    c.outline()
    on_ground(c, ["...........//////////"], 0, 21)
    return c


# The Breached Hollow: a farmstead in ruins: a gable wall of daub (w v u) with a dark doorway and window, its roof
# gone to bare rafters (M L), the side wall broken down, a fallen beam, a broken fence
HOLLOW = pad24([
    "",
    "",
    "..........L",
    ".........L.L",
    "........L...L",
    ".......L.....L",
    "......L...v...L",
    ".....w...wvv...L",
    "....wwv.wwvvu",
    "...wwvvwwwvvuu",
    "...wJJvvwwvvvuu..L",
    "...wJJvvvvJJJuu.LM",
    "...wvvvvvJJJJJu..M",
    "...wvvvvvJJJJJuu.M..u",
    "...vvuvvvJJJJJuu.Mvuu",
    "..uvuuuuuJJJJJtuuuuut",
    ".tuu.tt.........ttu",
    "...LMMMMLL......M..M",
    "................M..M",
    "................MMMM",
    "", "", "", "",
])


def hollow():
    c = ob.C(24, 24)
    c.stamp(HOLLOW, 0, 0)
    c.outline()
    on_ground(c, ["....////////////////"], 0, 20)
    return c


# ================================================================ the drafts and the review sheet
def built():
    v = village()
    tiles = {}
    for (tid, qx, qy) in (("villageNW", 0, 0), ("villageNE", 1, 0), ("villageSW", 0, 1), ("villageSE", 1, 1)):
        tiles[tid] = v.quarter(qx, qy)
    objs = {"kareth-pike": kareth(32), "kareth-pike-short": kareth(24), "helm-faced-pool": pool(),
            "braided-spear": braided_spear(), "breached-hollow": hollow()}
    return v, tiles, objs


def tile_json(tid, t):
    rows = t.rows()
    used = sorted({c for r in rows for c in r})
    assert len(rows) == N and all(len(r) == N for r in rows) and "." not in "".join(rows), tid
    assert len(used) <= 15, (tid, len(used), "15 colours per tile at most")
    return {"id": tid, "size": N, "source": "tools/art-tiles/redvale_places.py (draft, not in the kit)",
            "note": "the vegepygmy village, a 2x2 piece (blocked, as the town): " + tid[-2:] + " quarter",
            "palette": {k: "#%06X" % PPAL[k] for k in used}, "variants": [rows], "edges": []}


def object_json(oid, c, note):
    rows = c.rows()
    used = sorted({ch for r in rows for ch in r if ch != "."})
    assert len(used) <= 16, (oid, len(used), "16 colours per object at most")
    return {"id": oid, "key": "obj-" + oid, "width": c.w, "height": c.h,
            "source": "tools/art-tiles/redvale_places.py (draft, not in the kit)", "note": note,
            "palette": {k: "#%06X" % PPAL[k] for k in used}, "rows": rows}


NOTES = {
    "kareth-pike": "Kareth Varn hanging from his planted pike, 24x32: one cell, rising above it like the well",
    "kareth-pike-short": "Kareth Varn hanging from his planted pike, 24x24: inside its cell like the signpost",
    "helm-faced-pool": "the Helm-Faced Pool: misty pools in a ring of rock (no helm)",
    "braided-spear": "the Braided Spear: an old battlefield, a tattered standard, grave stones, an opened grave (no spear)",
    "breached-hollow": "the Breached Hollow: a ruined farmstead, a gable wall, bare rafters, a broken fence",
}


def write_drafts(tiles, objs):
    os.makedirs(PLACES, exist_ok=True)
    for f in os.listdir(PLACES):
        if f.endswith(".json"):
            os.remove(os.path.join(PLACES, f))
    for tid, t in tiles.items():
        with open(os.path.join(PLACES, tid + ".json"), "w") as f:
            json.dump(tile_json(tid, t), f, indent=1)
            f.write("\n")
    for oid, c in objs.items():
        with open(os.path.join(PLACES, oid + ".json"), "w") as f:
            json.dump(object_json(oid, c, NOTES[oid]), f, indent=1)
            f.write("\n")


def obj_image(c):
    from PIL import Image
    im = Image.new("RGBA", (c.w, c.h), (0, 0, 0, 0))
    for y, r in enumerate(c.rows()):
        for x, ch in enumerate(r):
            if ch != ".":
                v = PPAL[ch]
                im.putpixel((x, y), ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255))
    return im


def kit_with_places(tiles):
    kit = rv.kit_with_drafts(rv.build())
    kit.update({tid: {"variants": [t], "edges": []} for tid, t in tiles.items()})
    return kit


def render(kit, grid, things=()):
    """rv.render with the places' palette, then objects anchored bottom-centre on their cell (as the game does)."""
    from PIL import Image
    im = Image.new("RGBA", (len(grid[0]) * N, len(grid) * N), rv.BG + (255,))
    for y in range(len(grid)):
        for x in range(len(grid[0])):
            im.paste(to_image(rv.compose(kit, grid, x, y, 0).rows(), PPAL), (x * N, y * N))
    for (o, x, y) in sorted(things, key=lambda t: t[2]):
        im.alpha_composite(o, (x * N + N // 2 - o.width // 2, (y + 1) * N - o.height))
    return im


def up(im, k):
    from PIL import Image
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


# test placements only (the user places each by column and row): the village beside the path near the entry,
# Kareth mid-island, the three sites fanned round him (north-east, north-west, south-east)
TEST_AT = {"village": (2, 20), "kareth-pike": (11, 13), "helm-faced-pool": (13, 6), "breached-hollow": (5, 9),
           "braided-spear": (20, 15)}
NAMES = [("kareth-pike", "Kareth Varn on the Great Pike, 24x32"),
         ("kareth-pike-short", "Kareth, the 24x24 alternative"),
         ("helm-faced-pool", "the Helm-Faced Pool, 24x24"),
         ("braided-spear", "the Braided Spear, 24x24"),
         ("breached-hollow", "the Breached Hollow, 24x24")]


def sheet(tiles, objs):
    from PIL import Image, ImageDraw
    kit = kit_with_places(tiles)
    pad, k = 14, 3
    canvas = Image.new("RGBA", (1800, 2400), rv.BG + (255,))
    d = ImageDraw.Draw(canvas)
    white, grey, gold = (230, 230, 230, 255), (170, 170, 180, 255), (250, 230, 120, 255)
    d.text((pad, 6), "The Red Vale's five places, pass 1 (DRAFT, not wired): each at 3x with 1x beside it, on "
                     "valeGrass. Drawn in tools/art-tiles/redvale_places.py", fill=white)
    y = 26
    # the village inside a ring of valeGrass, 4x4
    g = [["valeGrass"] * 4 for _ in range(4)]
    g[1][1], g[1][2], g[2][1], g[2][2] = "villageNW", "villageNE", "villageSW", "villageSE"
    im = render(kit, g)
    canvas.paste(up(im, k), (pad, y))
    canvas.paste(im, (pad + im.width * k + 10, y))
    d.text((pad, y + im.height * k + 4), "the vegepygmy village: villageNW NE / SW SE, a 2x2 tile piece (blocked, as "
                                        "Ishetar's town), set in valeGrass", fill=white)
    y += im.height * k + 30
    # the five objects, each on a 3x3 of valeGrass
    x = pad
    for (oid, name) in NAMES:
        o = obj_image(objs[oid])
        im = render(kit, [["valeGrass"] * 3 for _ in range(3)], [(o, 1, 1)])
        if x + im.width * k + 10 + im.width > canvas.width - pad:
            x, y = pad, y + im.height * k + 40
        canvas.paste(up(im, k), (x, y))
        canvas.paste(im, (x + im.width * k + 10, y))
        d.text((x, y + im.height * k + 4), name, fill=white)
        x += im.width * k + 10 + im.width + 30
    y += 3 * N * k + 40
    # the whole map mock with all five set on open ground
    rows, legend = rv.load_vale_map()
    grid = [[rv.TILE_OF[legend[c]] for c in r] for r in rows]
    vx, vy = TEST_AT["village"]
    for (dx, dy, q) in ((0, 0, "NW"), (1, 0, "NE"), (0, 1, "SW"), (1, 1, "SE")):
        assert rows[vy + dy][vx + dx] == ".", (vx + dx, vy + dy)
        grid[vy + dy][vx + dx] = "village" + q
    things = []
    for oid, (x_, y_) in TEST_AT.items():
        if oid != "village":
            assert rows[y_][x_] == ".", (oid, x_, y_)
            things.append((obj_image(objs[oid]), x_, y_))
    im = render(kit, grid, things)
    d.text((pad, y), "placement is only a test: the map mock with the village at columns %d-%d, rows %d-%d; Kareth at "
                     "%d,%d; the Helm-Faced Pool at %d,%d; the Breached Hollow at %d,%d; the Braided Spear at %d,%d "
                     "(column,row). Nothing is placed yet." % ((vx, vx + 1, vy, vy + 1) + TEST_AT["kareth-pike"] +
                     TEST_AT["helm-faced-pool"] + TEST_AT["breached-hollow"] + TEST_AT["braided-spear"]), fill=gold)
    y += 16
    canvas.paste(up(im, 2), (pad, y))
    canvas.paste(im, (pad + im.width * 2 + 16, y))
    d.text((pad + im.width * 2 + 16, y + im.height + 4), "the same at 1x", fill=grey)
    d.text((pad + im.width * 2 + 16, y + im.height + 20), "(the mock above is at 2x)", fill=grey)
    y += im.height * 2 + pad
    canvas = canvas.crop((0, 0, canvas.width, y))
    out = os.path.join(rv.SNAPS, "red-vale-places-pass1.png")
    canvas.save(out)
    return out


if __name__ == "__main__":
    v, tiles, objs = built()
    for tid, t in tiles.items():
        print("  %-18s %2d colours" % (tid, len(tile_json(tid, t)["palette"])))
    for oid, c in objs.items():
        print("  %-18s %dx%d %2d colours" % (oid, c.w, c.h, len(object_json(oid, c, "")["palette"])))
    write_drafts(tiles, objs)
    print("wrote", sheet(tiles, objs))
    print("wrote", PLACES)
