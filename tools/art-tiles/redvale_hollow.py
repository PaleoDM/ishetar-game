"""Chapter 2's Red Vale site fight at the Breached Hollow: the battle map, pass 2 (DRAFT, not wired into the game).

    python3 -I redvale_hollow.py     # writes drafts/redvale/battle/breached-hollow.json, the new tile drafts in
                                     # drafts/redvale/battle/breached-hollow-tiles/, and
                                     # .snaps/art/battle/breached-hollow-pass2.png, and prints the checks

A ruined farmstead in a hollow among ridges of rock, laid out after the user's old map (art-reference/red-vale/
battle-maps/Hollow.png) as a layout guide only, redrawn in the vale's tiles: the crater's cliff along the north and
down the north-east; long low ridges of boulders curving through it (two down the west, one inside their curve, a ring
east of the farmstead, a long one from the cliff's foot toward the middle, two across the south with the breach
between them, lit by two torches); torches at the ridges' ends; dead trees; a worn trail from the breach winding up
to the farmhouse's door.
Pass 2 (the user's call): the camp (pass 1's tent and fire) is now ruined farmhouses, as on the approved overworld
icon (redvale_places.HOLLOW: a gable wall of daub with a dark doorway and window, bare rafters, a broken fence). The
farmhouse's gable end still stands (2x2, its east half fallen, the rafters crossed over the peak, the door hanging);
its side wall is broken to stubs and its roof lies fallen behind them; a smaller ruin west of it is down to two wall
stubs and rubble; a broken yard fence runs in front, the trail passing through its gap. The torches stay as drawn
(the site's warning line has torchlight in the hollow). The rest is pass 1's, approved as drawn.
Left out of the old map: its bodies and bones, the armoured figure, the stone ring and the cart in the middle (any of
them could be read as a relic or as the story), its fallen tree and crates, and its night and mist (the vale's tiles
are drawn by day; layout only).

Pieces: the approved vale set (redvale.py) as drawn; valeRock (the Spear's, approved); the torch (pass 1's, approved,
renamed hollowTorch); and new pieces for the ruins, each the same terrain as a Chapter 1 piece: the gable (four
tiles) and the wall stubs blocked as Chapter 1's ruinWall, the rubble rough with stone cover as its rubble, the fence
blocked as its fence. The path (Chapter 1's, with the vale's olive lip, as on the overworld) runs the trail; its
olive lip is drawn toward the boulders and the ruins too (they stand on the vale's ground), appended to its edges as
redvale.py appends the vale's.
There is no bog or pool on this map, so it plays the same whichever way their walking rule goes; the checks run both.

The party, six with the first guest (H6), starts at the south edge in the breach; ten numbered enemy squares wait about
a quarter of the way down, in the ruins' rubble (cover), in scrub or beside the rocks, and between the west ridges. No
monsters are drawn: which enemies fight here is the user's call. The checks are battlemaps.py's own (check()),
imported, never run as a script.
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
import objects as ob  # noqa: E402
import redvale as rv  # noqa: E402
import redvale_spear as sp  # noqa: E402  (valeRock, ground)
import battlemaps as bm  # noqa: E402  (its checks only; nothing here writes content/)

NAME = "breached-hollow"
OUT_JSON = os.path.join(rv.DRAFTS, "battle", NAME + ".json")
OUT_TILES = os.path.join(rv.DRAFTS, "battle", NAME + "-tiles")
OUT_PNG = os.path.join(rv.ROOT, ".snaps", "art", "battle", NAME + "-pass2.png")
REF = os.path.normpath(os.path.join(rv.ROOT, "..", "art-reference", "red-vale", "battle-maps", "Hollow.png"))

# ================================================================ the torch (pass 1's, approved)
# Fire in Chapter 1's flame ramp (P the white-yellow heart, 9, 8, 7 the red edge), drawn without ink as the sprites'
# fire is; the wood M L J as the banner's.
FLAME = [
    ["...8...", "..989..", "..8P9..", ".89P98.", ".7PPP9.", ".79P97.", "..777.."],
    ["....8..", "...98..", "..9P8..", ".8PP97.", ".79PP8.", ".7P9P7.", "..777.."],
]


def shade(t, m, x0, y0):
    """The 1 px shadow, south-east, of a piece's mask, on the ground only."""
    for (x, y) in m:
        q = (x0 + x + 1, y0 + y + 1)
        if (q[0] - x0, q[1] - y0) not in m and q[0] < N and q[1] < N:
            t.set(q[0], q[1], ")")


def torch(frame):
    """A torch on its stake: the pitch-wrapped head (J L) on a stake (M L) planted in the ground, burning."""
    c = ob.C(24, 24)
    c.stamp(["JLLJ", "LJJL"], 10, 7)                      # the wrapped head
    for y in range(9, 21):                                # the stake
        c.set(11, y, "M")
        c.set(12, y, "L")
    c.stamp([".jj.", "jiij"], 10, 20)                      # the earth heaped round its foot
    c.outline()
    t = sp.ground(641 + frame, tufts=3)
    for (x, y) in [(x, 21) for x in range(14, 18)] + [(x, 20) for x in range(16, 19)]:
        if (x, y) not in c.mask():
            t.set(x, y, ")")                              # the stake's shadow, as the dead tree's
    t.stamp(c.rows(), 0, 0)
    t.stamp(FLAME[frame], 9, 1)
    return t


# ================================================================ the farmstead's ruins (pass 2)
# After the approved overworld icon (redvale_places.HOLLOW): daub (w lit, v, u shade) in a timber frame (M lit, L,
# J dark), dark openings (J), bare rafters (M L), on the vale's olive ground; ink outline, the 1 px olive shadow.

def jag(i, seed=0):
    """A deterministic -1..1 wobble for broken edges."""
    return ((i * 37 + seed * 11) % 7) / 3.0 - 1.0


def gable():
    """The standing gable end of the farmhouse, 48x48 (two cells by two): the daub wall with its window and doorway
    (the door hanging), the west corner post and the tie beam; the east corner fallen in, the beam snapped; above, the
    gable's triangle standing only on its west half, the bare rafters crossed over the peak, the east one snapped off
    and hanging; a fallen beam and daub rubble at its foot."""
    c = ob.C(48, 48)
    BREAK = [0, 1, 0, -1, 1, 2, 0, 1, -1, 0, 1, 0, 2, 1, 0, -1, 0, 1, 0, 1, 2, 1, 0, 1]
    # the east corner fallen in: the wall's top broken down along a ragged diagonal
    def standing(x, y):
        return y >= 25 + max(0, (x - 31) * 0.8) + (BREAK[x % 24] if x > 31 else 0)
    for y in range(25, 44):
        for x in range(5, 43):
            if not standing(x, y):
                continue
            k = "v"
            if x + (y - 25) * 1.4 < 24:
                k = "w"
            if y >= 41 or x >= 39:
                k = "u"
            c.set(x, y, k)
    # the gable's triangle: only its west half stands, broken off along a ragged line just past the peak
    for y in range(6, 23):
        for x in range(5, 43):
            left, right = 23 - (x - 4) * 0.9, 23 - (43 - x) * 0.9
            if y < left or y < right:
                continue
            if x > 24 + (y - 7) * 0.3 + BREAK[y] * 1.2:
                continue
            k = "w" if x < 16 + (y - 6) * 0.3 else "v"
            c.set(x, y, k)
    for x in range(3, 36):                                # the tie beam, snapped at the east
        if x <= 33 or x - 33 <= BREAK[x % 24] + 1:
            c.set(x, 23 + (x > 31), "M")
            c.set(x, 24 + (x > 31), "L")
    for y in range(23, 44):                               # the west corner post; the east one a stump
        c.set(4, y, "M"), c.set(5, y, "L")
    for y in range(36, 44):
        c.set(42, y, "L"), c.set(43, y, "J")
    for y in range(25, 44):                               # the door's studs
        c.set(19, y, "M"), c.set(20, y, "L")
        if standing(29, y):
            c.set(29, y, "M"), c.set(30, y, "L")
    for y in range(27, 33):                               # the window, dark, a shutter hanging from its edge
        for x in range(9, 15):
            c.set(x, y, "J")
    for x in range(8, 16):
        c.set(x, 26, "L")
        c.set(x, 33, "M")
    for (x, y) in ((15, 28), (16, 29), (16, 30), (15, 31), (16, 31), (16, 32), (17, 33), (17, 34)):
        c.set(x, y, "M")
    for y in range(30, 44):                               # the doorway, dark
        for x in range(21, 29):
            c.set(x, y, "J")
    for x in range(19, 31):
        c.set(x, 29, "M")
    for y in range(31, 44):                               # the door, hanging askew from its lower hinge
        for x in range(21, 24):
            if y > 31 + (23 - x):
                c.set(x, y, "M" if x != 22 else "L")
    for (x0, y0, w, h) in ((33, 33, 4, 3), (8, 37, 3, 2), (11, 14, 3, 3)):  # the daub fallen off: the lath behind
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if c.get(x, y) in ("w", "v", "u"):
                    c.set(x, y, "J" if (x + y) % 2 else "L")
    c.set(20, 12, "J"), c.set(21, 12, "J"), c.set(20, 13, "J"), c.set(21, 13, "J")  # the gable's vent
    # the bare rafters, crossed over the peak; the east one snapped and hanging into the fallen corner
    def rafter(pts):
        for (x, y) in pts:
            for (xx, yy, k) in ((x, y, "M"), (x, y + 1, "L")):
                if c.get(xx, yy) in (".", "w", "v", "u"):
                    c.set(xx, yy, k)
    rafter([(1 + i * 26 // 29, 27 - i * 25 // 29) for i in range(30)])
    rafter([(46 - i * 26 // 29, 27 - i * 25 // 29) for i in range(30) if 46 - i * 26 // 29 <= 31])
    rafter([(31 + i // 2, 10 + i) for i in range(11)])     # the snapped end, hanging
    # at its foot: a fallen beam (west) and daub rubble (east, where the corner came down)
    for x in range(0, 13):
        c.set(x, 44 + (x > 6), "M")
        c.set(x, 45 + (x > 6), "L")
    for (pat, x, y) in ((["wv", "vu"], 33, 41), (["wwv", "vuu"], 36, 42), (["vu"], 41, 44), (["wv", "uu"], 44, 43),
                        (["LLM"], 37, 39), (["wv", "vu"], 39, 37)):
        c.stamp(pat, x, y)
    c.outline()
    tiles = [sp.ground(671 + i, tufts=2) for i in range(4)]
    m = c.mask()
    for (x, y) in m:                                      # the 1 px shadow, south-east, on the ground
        q = (x + 1, y + 1)
        if q not in m and q[0] < 48 and q[1] < 48:
            tiles[(q[1] // N) * 2 + q[0] // N].set(q[0] % N, q[1] % N, ")")
    rows = c.rows()
    for i, t in enumerate(tiles):
        ox, oy = (i % 2) * N, (i // 2) * N
        t.stamp([r[ox:ox + N] for r in rows[oy:oy + N]], 0, 0)
    return tiles                                          # NW, NE, SW, SE


def farm_wall(v):
    """A stub of the farmhouse's broken walls: (0) a corner post still standing with daub clinging to it, its top
    broken down to the east, the lath showing; (1) a low broken stretch, falling away to the east, a timber leaning on
    it."""
    c = ob.C(24, 24)
    if v == 0:
        for y in range(3, 20):
            c.set(5, y, "M"), c.set(6, y, "L")
        for x in range(7, 18):
            top = 6 + (x - 7) * 0.9 + jag(x, 1)
            for y in range(int(top), 20):
                k = "w" if x < 10 and y < 12 else ("u" if y >= 17 or x > 15 else "v")
                if y == int(top):
                    k = "L" if x % 2 else "J"             # the broken edge: the lath
                c.set(x, y, k)
        for x in range(5, 18):
            c.set(x, 19, "L")
        c.stamp(["wv.", "vuu"], 17, 18)
    else:
        TOP = [9, 9, 8, 9, 10, 10, 11, 11, 10, 12, 13, 14, 14, 13, 15, 16, 16, 17, 16, 17]
        for x in range(2, 22):
            top = TOP[x - 2]
            for y in range(top, 20):
                k = "w" if y < 13 and x < 9 else ("u" if y >= 17 else "v")
                if y == top:
                    k = "L" if x % 3 else "J"
                c.set(x, y, k)
        for y in range(6, 20):
            c.set(2, y, "M"), c.set(3, y, "L")
        for i in range(10):                               # a timber leaning on it
            c.set(13 + i * 6 // 9, 5 + i, "M")
            c.set(14 + i * 6 // 9, 5 + i, "L")
        c.stamp(["wv", "vu"], 19, 18)
    c.outline()
    t = sp.ground(681 + v, tufts=3)
    shade(t, c.mask(), 0, 0)
    t.stamp(c.rows(), 0, 0)
    return t


SLAB = ["wwwv", "wvvu", "vvuu"]                         # a fallen piece of daub panel
PANEL = ["MMMMMMM", "wwwvvvL", "wvvvvuL", "vvvuuuL"]     # a section of wall fallen flat, its timber edge


def farm_rubble(v):
    """The fallen roof and walls: charred rafters (L J), slabs of daub (w v u), a wall panel fallen flat, old thatch
    (straw } and k) on the ground: rough going, and cover (as Chapter 1's rubble)."""
    c = ob.C(24, 24)
    if v == 0:
        for i in range(17):                               # two rafters fallen across each other
            c.set(2 + i, 17 - i * 10 // 16, "L"), c.set(2 + i, 18 - i * 10 // 16, "J")
        for i in range(13):
            c.set(6 + i, 4 + i * 12 // 12, "L"), c.set(7 + i, 4 + i * 12 // 12, "J")
        c.stamp(SLAB, 3, 3)
        c.stamp(SLAB, 15, 15)
        c.stamp(["wv", "vu"], 17, 4)
        c.stamp(["vu"], 9, 20)
    else:
        c.stamp(PANEL, 3, 4)
        for i in range(15):
            c.set(5 + i, 19 - i * 4 // 14, "L"), c.set(5 + i, 20 - i * 4 // 14, "J")
        c.stamp(SLAB, 15, 6)
        c.stamp(["wv", "vu"], 4, 12)
        c.stamp(["wvv", "vuu"], 11, 12)
    c.outline()
    t = sp.ground(691 + v, tufts=2, specks=4)
    for (x, y) in ((2, 21), (5, 10), (12, 11), (17, 22), (20, 12), (9, 15), (14, 2), (21, 1)):  # old thatch, straw
        xx, yy = (x + v * 5) % N, (y + v * 3) % N
        for (dx, dy, k) in ((0, 0, "}"), (1, 0, "k"), (1, -1, "}"), (2, 0, "}")):
            t.set((xx + dx) % N, (yy + dy) % N, k)
    shade(t, c.mask(), 0, 0)
    t.stamp(c.rows(), 0, 0)
    return t


def farm_fence(v):
    """A broken post-and-rail fence across the square: posts (M L), two rails running edge to edge (so a run joins
    up); (1) the top rail snapped and sagging, a post leaning."""
    c = ob.C(24, 24)
    for (y, k) in ((9, "M"), (10, "L"), (15, "M"), (16, "L")):
        for x in range(24):
            if v == 1 and y in (9, 10) and 5 <= x <= 17:
                continue
            c.set(x, y, k)
    if v == 1:
        for i in range(8):                                # the snapped rail, hanging from the west post
            c.set(5 + i, 9 + i * 5 // 7, "M"), c.set(5 + i, 10 + i * 5 // 7, "L")
    posts = (3, 19)
    for px in posts:
        for y in range(5, 21):
            lean = (y - 5) // 6 if (v == 1 and px == 19) else 0
            c.set(px + 2 - lean, y, "M"), c.set(px + 3 - lean, y, "L")
    c.outline()
    t = sp.ground(701 + v, tufts=3)
    shade(t, c.mask(), 0, 0)
    t.stamp(c.rows(), 0, 0)
    return t


# ================================================================ the set
GABLE = ["farmGableNW", "farmGableNE", "farmGableSW", "farmGableSE"]
NEW_TERRAIN = [
    {"id": "hollowTorch", "kind": "blocked", "tile": "hollowTorch0", "animate": ["hollowTorch0", "hollowTorch1"],
     "cloneOf": "deadTree"},
] + [{"id": g, "kind": "blocked", "tile": g, "cloneOf": "ruinWall"} for g in GABLE] + [
    {"id": "farmWall", "kind": "blocked", "tile": "farmWall", "cloneOf": "ruinWall"},
    {"id": "farmRubble", "kind": "rough", "cover": "stone", "tile": "farmRubble", "cloneOf": "rubble"},
    {"id": "farmFence", "kind": "blocked", "tile": "farmFence", "cloneOf": "fence"},
]
REUSED = {"valeRock": "drafts/redvale/battle/braided-spear-tiles/valeRock.json (the Spear's, approved)",
          "hollowTorch0/1": "pass 1's campTorch0/1 as drawn (approved), renamed: there is no camp now"}
ON_VALE_GROUND = ["valeRock", "hollowTorch0", "hollowTorch1", "farmWall", "farmRubble", "farmFence"] + GABLE
PATH_EDGES = [{"side": s, "when": ON_VALE_GROUND, "rows": rv.vale_fringe(s).rows()} for s in "nesw"]


def build():
    S = {}
    for f in (0, 1):
        S["hollowTorch%d" % f] = {"variants": [torch(f)], "note": "a torch burning on its stake, frame %d of 2 "
                                                                   "(blocked)" % f}
    for tid, t, where in zip(GABLE, gable(), ("its peak, west: the gable, the rafters crossed",
                                               "its peak, east: the gable broken away, the rafter snapped",
                                               "its wall, west: the window, the shutter hanging, a fallen beam",
                                               "its wall, east: the doorway, the door hanging, daub rubble")):
        S[tid] = {"variants": [t], "note": "the farmhouse's standing gable end (2x2, blocked): " + where}
    S["farmWall"] = {"variants": [farm_wall(0), farm_wall(1)],
                     "note": "a stub of broken farmhouse wall: a corner post with daub, a low notched stretch (blocked)"}
    S["farmRubble"] = {"variants": [farm_rubble(0), farm_rubble(1)],
                       "note": "the fallen roof and walls: daub, a charred rafter, old thatch (rough, stone cover)"}
    S["farmFence"] = {"variants": [farm_fence(0), farm_fence(1)],
                      "note": "a broken post-and-rail fence, rails edge to edge so a run joins up (blocked)"}
    return S


def kit_all():
    kit = rv.kit_with_drafts(rv.build())
    S = build()
    kit.update({k: {"variants": d["variants"], "edges": d.get("edges", [])} for k, d in S.items()})
    kit["valeRock"] = {"variants": sp.vale_rock(kit), "edges": []}
    kit["path"] = dict(kit["path"], edges=list(kit["path"]["edges"]) + PATH_EDGES)
    return kit, S


# ================================================================ the map
LEGEND = {".": "valeGrass", ",": "valeWeeds", "s": "valeScrub", "D": "deadTree", "G": "valeRidge", "R": "valeRock",
          "=": "path", "t": "hollowTorch", "<": "farmGableNW", ">": "farmGableNE", "[": "farmGableSW",
          "]": "farmGableSE", "W": "farmWall", "u": "farmRubble", "f": "farmFence"}
TILE_OF = dict(rv.TILE_OF, valeRock="valeRock", hollowTorch="hollowTorch0", farmWall="farmWall",
               farmRubble="farmRubble", farmFence="farmFence", **{g: g for g in GABLE})
ROWS = [
    "GGGGGGGGGGGGGGGGGGGG",
    "......t..<>uuGGGGGGG",
    ".,.RD.R.,[]Wu.DGGGGG",
    "...R..RWuu==....GGGG",
    "..R..R.uWff=fs.R.GGG",
    "..R..R..t..=..RRs.GG",
    "..Rs.R..R..=RR.....G",
    "..R..R..R..==...RR..",
    "...t..R..RRR=..RR...",
    "....s..t..===.RR..s.",
    ".D.......==.RRR.....",
    "..s.,.D..=.RR....D..",
    "R......,.=........,.",
    ".R......D==..s......",
    "..RR......=.,...D...",
    "...R......==........",
    "....R..RR..=.....RR.",
    ".D..R.RR.Rt=t.RRR...",
    "...,.R.....=...R....",
    "...........=....,...",
]
W, H = 20, 20
# the starts, in one place: the party in the breach at the south edge; the enemy squares a quarter of the way down
HEROES = [(11, 18), (10, 18), (12, 18), (11, 19), (10, 19), (12, 19)]
ENEMIES = [(12, 2), (12, 3), (9, 3), (8, 3), (7, 4), (13, 4), (14, 4), (16, 5), (3, 6), (4, 4)]
WHERE = ["in the farmhouse's fallen roof, in the gap in its side wall", "in the yard, behind the broken fence",
         "in the rubble before the gable's doorway", "in the smaller ruin's rubble",
         "in the smaller ruin's rubble, west", "in scrub by the broken fence", "beside the rocks east of the yard",
         "in scrub at the cliff's foot", "in scrub between the west ridges", "beside the west ridges"]


def grid():
    assert len(ROWS) == H and all(len(r) == W for r in ROWS), [len(r) for r in ROWS]
    return [[LEGEND[c] for c in r] for r in ROWS]


def terrain(wet_kind):
    terr, cost = bm.terrain_defs()
    terr = dict(terr)
    for t in rv.TERRAIN + sp.NEW_TERRAIN + NEW_TERRAIN:
        terr[t["id"]] = t
    for k in ("rustBog", "rustBogGear"):
        terr[k] = dict(terr[k], kind=wet_kind)
    for t in NEW_TERRAIN:  # each new piece is exactly the terrain it stands in for: its kind and its cover
        assert terr[t["cloneOf"]]["kind"] == t["kind"] and terr[t["cloneOf"]].get("cover") == t.get("cover"), t
    return terr, cost


def checks(wet_kind, reach=1):
    """battlemaps.check() on this map, with the draft terrain (the bog and pools as wet_kind: there are none here) and
    each marker as a foot unit of reach 1 or 3 (stand-ins until the user picks the enemies)."""
    terr, cost = terrain(wet_kind)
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
    """Every square of open ground reachable from the hero starts (nothing walled off by the ridges)."""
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
    return ["every square of ground is reachable from the hero starts" if not cut else
            "  ! cut off from the hero starts: %s" % cut]


# ================================================================ output
def write_tiles(S):
    os.makedirs(OUT_TILES, exist_ok=True)
    for f in os.listdir(OUT_TILES):
        if f.endswith(".json") and f[:-5] not in S:
            os.remove(os.path.join(OUT_TILES, f))
    for tid, d in S.items():
        j = rv.tile_json(tid, d)  # asserts: 24 x 24, opaque, 15 colours at most
        j["source"] = "tools/art-tiles/redvale_hollow.py (draft, not in the kit)"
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
                                "(no monsters, no backdrop yet). tools/art-tiles/redvale_hollow.py writes it"),
                     ("ambush", False), ("size", [W, H]), ("legend", LEGEND)):
            f.write(' %s: %s,\n' % (json.dumps(k), json.dumps(v)))
        f.write(' "newTerrain": [\n' + ",\n".join("  " + json.dumps(t) for t in NEW_TERRAIN) + "\n ],\n")
        f.write(' "newTiles": %s,\n' % json.dumps("drafts/redvale/battle/%s-tiles/" % NAME))
        f.write(' "reusedDrafts": %s,\n' % json.dumps(REUSED))
        f.write(' "edgesFor": %s,\n' % json.dumps({"path": "the vale's olive lip (redvale.vale_fringe) toward " +
                                                    ", ".join(ON_VALE_GROUND) + ", appended after the path's edges"}))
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
    d.text((pad, 6), "Chapter 2, the Breached Hollow, pass 2 (DRAFT, not wired): the battle map, %dx%d in the vale tiles, "
                     "the Spear's boulders, pass 1's torches, and the camp now ruined farmhouses (a standing gable, wall "
                     "stubs, fallen roof, a broken fence), 2x. No monsters drawn." % (W, H), fill=white, font=small)
    d.text((pad, 22), "left: the map. middle: columns and rows from 0, hero starts H1-H6 in the breach at the south edge, "
                      "enemy squares 1-10 a quarter of the way down. right: the user's old map (Hollow.png), shrunk, "
                      "for layout only.", fill=grey, font=small)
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
            lines.append("checks with the bog and pools as %s (none on this map), each square a foot unit, move 6, "
                         "%s reach %d:" % (kind, "melee" if reach == 1 else "ranged", reach))
            res = checks(kind, reach)
            lines += res + ([] if len(res) > 1 else ["  no enemy square reaches a hero on turn 1"])
    print("\n".join(lines))
    for tid, d in S.items():
        print("  %-13s %s" % (tid, " | ".join("%2d colours" % rv.stats(v)[0] for v in d["variants"])))
    print("wrote", write_tiles(S))
    print("wrote", write_json())
    print("wrote", sheet(kit, lines))
