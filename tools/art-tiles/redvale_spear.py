"""Chapter 2's first Red Vale site fight, the Braided Spear: the battle map, pass 1 (DRAFT, not wired into the game).

    python3 -I redvale_spear.py      # writes drafts/redvale/battle/braided-spear.json, the new pieces' tile drafts in
                                     # drafts/redvale/battle/braided-spear-tiles/, and
                                     # .snaps/art/battle/braided-spear-pass2.png, and prints the checks

An old battlefield on the vale floor, laid out after the user's old map (art-reference/red-vale/battle-maps/Spear.png)
as a layout and mood guide only, redrawn in the vale's tiles: open olive ground strewn with the battle's leavings, two
rust streaks running diagonally across it (north-west to east, and west to south-east), a tattered red banner on its
pole in the middle, brush in the corners (the north-east woods, the east edge, the south-west), a boulder in the
south-west. 20 x 20 (the reference is square; Chapter 1's maps run 16 x 18 to 24 x 16 and 21 x 26).

The streaks are a dry rust stain on the earth, not bog: the reference's streaks are flat ground, the bog reads as
wide standing water with its mud lip, and a stain the units walk over as open ground needs no fords, so the map plays
the same whichever way the bog's rule goes (there is no bog on this map). Each streak is a band about a square wide
running at 45 degrees, edge to edge, drawn across three pieces so it runs smooth instead of in steps.

New pieces, drawn here, each the terrain of a square it stands in for (as Chapter 1's battle copies are):
  rustStreak, rustStreakSW, rustStreakNE   open, as valeGrass: the streak crossing a square corner to corner, and
               the squares either side of it holding its edge in a corner
  fieldShield  open, as valeGrass: a round shield lying face up; one split, a piece gone; one with a sword under it
  fieldSword   open, as valeGrass: a sword lying in the grass (either way); one snapped, its point lying apart
  warBannerTop, warBanner   blocked, as deadTree: the tattered red banner on its pole (the overworld icon's banner,
               redrawn at battle size), two squares tall: the crossbar and the cloth's head over the foot of the pole
  valeRock     blocked, as rock: Chapter 1's rock tile with its grass in the vale's olive (the boulder)
Everything else is the approved vale set as drawn (redvale.py). No relics, no monsters, nothing of the story beyond the
battlefield itself: the field holds no spear, so nothing on it can be taken for the relic.

The party, six with the first guest (H6), starts at the south edge; ten numbered enemy squares wait in cover about a
quarter of the way down (pass 2, the user's call on pass 1: down from the top edge to about row 5; three scrub clumps
and a dead tree added there for cover). No monsters are drawn: which enemies fight here is the user's call. Its checks are
battlemaps.py's own (check()), imported, never run as a script: everyone on ground they can enter, every hero can reach
every enemy, and which squares reach a hero on turn 1 (none should: it is not an ambush).
"""
import json
import math
import os
import random
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import N, T, to_image  # noqa: E402
import tiles as tl  # noqa: E402
import objects as ob  # noqa: E402
import redvale as rv  # noqa: E402
import battlemaps as bm  # noqa: E402  (its checks only; nothing here writes content/)

NAME = "braided-spear"
OUT_JSON = os.path.join(rv.DRAFTS, "battle", NAME + ".json")
OUT_TILES = os.path.join(rv.DRAFTS, "battle", NAME + "-tiles")
OUT_PNG = os.path.join(rv.ROOT, ".snaps", "art", "battle", NAME + "-pass2.png")  # pass 1's sheet is kept
REF = os.path.normpath(os.path.join(rv.ROOT, "..", "art-reference", "red-vale", "battle-maps", "Spear.png"))
STAIN = rv.STAIN


def ground(seed, tufts=3, specks=6, glints=0):
    """The vale's olive ground under a piece, as the dead tree's: Chapter 1's grass with few tufts, recoloured."""
    return rv.recolour(tl.grass(seed, tufts=tufts, specks=specks, glints=glints), rv.OLIVE)


def stamp(t, canvas, x, y, shadow=True):
    """A piece (an ob.C with its ink outline) laid on the ground at x, y; its 1 px shadow falls south-east."""
    m = {(x + px, y + py) for (px, py) in canvas.mask()}
    if shadow:
        for (px, py) in m:
            q = (px + 1, py + 1)
            if q not in m and 0 <= q[0] < N and 0 <= q[1] < N:
                t.set(q[0], q[1], ")")
    for (px, py) in m:
        assert 0 <= px < N and 0 <= py < N, ("off the tile", px, py)
    t.stamp(canvas.rows(), x, y)
    return t


def canvas(rows, pad=1):
    """Literal rows on a canvas with room for the ink, then the ink outline."""
    w, h = max(len(r) for r in rows) + 2 * pad, len(rows) + 2 * pad
    c = ob.C(w, h)
    c.stamp(rows, pad, pad)
    c.outline()
    return c


# ================================================================ the streaks
# The rust's stain dried into the earth: the bog's own reds with the water gone (no sheen, no wavelets, no bubbles):
# the rust base (|), browner dry patches (the stain key "), a dark crust in flecks (`), a few lit grains (?), rimmed in
# the brown stain where it meets the olive, with flecks of it caught out in the grass and tufts poking through its edge.
# Each streak runs at 45 degrees, north-west to south-east, edge to edge of the map: one band, the same for every
# square, centred on the diagonal of its core squares (rustStreak), so the band crosses each core square corner to
# corner and spills into the corners of the squares beside it: the square east of a core square (north of the next one)
# holds it in its south-west corner (rustStreakSW), the square south of it in its north-east corner (rustStreakNE). The
# band's two edges are ragged on a 48 px period along the diagonal, so every square of a streak meets its neighbours.
TAU = 2 * math.pi
# the band's reach from the diagonal, in steps of x - y (a step is 0.7 px across the band): about 10 px each side
EDGE_UP = [round(14 + 2.8 * math.sin(TAU * t / 48 + 0.7) + 1.7 * math.sin(TAU * 3 * t / 48 + 2.1) +
                 0.8 * math.sin(TAU * 7 * t / 48 + 0.3)) for t in range(48)]
EDGE_DN = [round(14 + 2.6 * math.sin(TAU * 2 * t / 48 + 1.3) + 1.8 * math.sin(TAU * 5 * t / 48 + 0.4) +
                 0.8 * math.sin(TAU * 9 * t / 48 + 1.9)) for t in range(48)]
OLIVE_TUFTS = [[r.translate(rv.OLIVE) for r in p] for p in tl.TUFTS]


def in_band(X, Y):
    """X, Y from the top-left corner of a core square (any of them: the band repeats every 24 px down the diagonal)."""
    t, e = (X + Y) % 48, X - Y
    return -EDGE_DN[t] <= e <= EDGE_UP[t]


def stain_body(v):
    r = random.Random(4100 + v)
    t = T("|")
    for _ in range(4):  # browner dry patches
        cx, cy, rx, ry = r.randint(4, 19), r.randint(4, 19), r.uniform(2.0, 4.0), r.uniform(1.2, 2.2)
        for y in range(N):
            for x in range(N):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1 and r.random() < 0.8:
                    t.set(x, y, STAIN)
    for _ in range(9):  # the dark crust
        x, y = r.randint(1, 21), r.randint(1, 22)
        t.set(x, y, "`")
        if r.random() < 0.5:
            t.set(x + 1, y, "`")
    for _ in range(5):  # lit grains
        x, y = r.randint(1, 22), r.randint(1, 22)
        if t.get(x, y) == "|":
            t.set(x, y, "?")
    return t


def streak(dx, dy, v):
    """The square at dx, dy squares from a core square (0, 0 the core; 1, 0 east: rustStreakSW; 0, 1 south:
    rustStreakNE): the vale's grass, with the band laid over it."""
    t = rv.vale_grass(v)
    body = stain_body(v + 3 * (dx + 2 * dy))
    for y in range(N):
        for x in range(N):
            X, Y = x + N * dx, y + N * dy
            if not in_band(X, Y):
                tt, e = (X + Y) % 48, X - Y
                if (e == EDGE_UP[tt] + 2 and tt % 11 == 3) or (e == -EDGE_DN[tt] - 2 and tt % 13 == 7):
                    t.set(x, y, STAIN)  # a fleck caught out in the grass
                continue
            rim = any(not in_band(X + a, Y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            near = any(not in_band(X + a, Y + b) for a in (-2, 0, 2) for b in (-2, 0, 2))
            if rim:
                k = STAIN
            elif near and t.get(x, y) in ("/", "'"):
                k = t.get(x, y)  # the grass's tufts poking through the stain's edge
            else:
                k = body.get(x, y)
                tt, e = (X + Y) % 48, X - Y
                if (e == EDGE_UP[tt] - 1 and tt % 5 == 1) or (e == -EDGE_DN[tt] + 1 and tt % 6 == 2):
                    k = "`"  # the crust darkest at the dried rim
            t.set(x, y, k)
    return t


# ================================================================ the leavings: shields and swords
# The bog gear's language (redvale.py): iron rim q p o, the planks of a shield's face M (N lit, L shade, J seams), the
# boss's iron, all inside the sprites' 1 px ink. Lying flat on the olive with a 1 px shadow; rust spots on the blades.
def shield(broken=False):
    w, h = 19, 15
    c = ob.C(w, h)
    cx, cy, rx, ry = 9.0, 7.0, 8.5, 6.5

    def inside(x, y, k=0.0):
        return ((x - cx) / (rx - k)) ** 2 + ((y - cy) / (ry - k)) ** 2 <= 1

    for y in range(h):
        for x in range(w):
            if not inside(x, y):
                continue
            lit = (x - cx) / rx + (y - cy) / ry
            if broken and x > cx + 1 and y > cy - 1 and (x - cx) + 1.3 * (y - cy) > 6.5:
                continue  # a piece gone from the rim, south-east
            if not inside(x, y, 1.3):
                c.set(x, y, "q" if lit < -0.4 else ("o" if lit > 0.6 else "p"))
            elif x in (5, 13):
                c.set(x, y, "J")
            else:
                c.set(x, y, "N" if lit < -0.55 else ("L" if lit > 0.45 else "M"))
    c.stamp([".###.", "#rqp#", "#qpo#", ".###."], 7, 5)  # the boss
    if broken:  # the split, from the gap to the boss
        for (x, y) in ((12, 9), (11, 8)):
            c.set(x, y, "#")
    c.outline()
    return c


def sword_rows():
    """Lying north-west to south-east: pommel, grip (L, J), the guard across, the blade (r its lit edge), rust."""
    g = [["."] * 18 for _ in range(18)]
    for (x, y, k) in [(0, 0, "o"), (1, 0, "o"), (1, 1, "L"), (2, 1, "J"), (2, 2, "L"), (3, 2, "J"),
                      (6, 1, "q"), (5, 2, "q"), (3, 3, "p"), (4, 3, "p"), (2, 4, "p"), (1, 5, "o")]:
        g[y][x] = k
    for k in range(4, 16):
        g[k][k], g[k][k + 1] = ("|" if k in (7, 13) else "q"), "r"
    g[16][16], g[16][17], g[17][17] = "q", "p", "p"
    return ["".join(r) for r in g]


def sword(mirror=False, snapped=False):
    rows = sword_rows()
    if snapped:  # broken off below the rust spot; the point lies a little apart
        rows = rows[:9] + ["." * 18] * 3 + rows[12:]
        rows[8] = "........qp........"
    if mirror:
        rows = [r[::-1] for r in rows]
    return canvas(rows)


def field_shield(v):
    if v < 2:
        t = ground(611 + v)
        stamp(t, shield(broken=(v == 1)), 2, 4)
    else:  # a sword lying under a shield, its hilt out to the north-east
        t = ground(613)
        s, sh = sword(mirror=True), shield()
        m = {(4 + x, y) for (x, y) in s.mask()} | {(1 + x, 8 + y) for (x, y) in sh.mask()}
        for (x, y) in m:
            if (x + 1, y + 1) not in m and x + 1 < N and y + 1 < N:
                t.set(x + 1, y + 1, ")")
        t.stamp(s.rows(), 4, 0)
        t.stamp(sh.rows(), 1, 8)
    return t


def field_sword(v):
    t = ground(621 + v)
    stamp(t, sword(mirror=(v == 1), snapped=(v == 2)), 2, 2)
    return t


# ================================================================ the banner
# The overworld icon's tattered red banner (redvale_places.braided_spear) at battle size: a turned knob and crossbar
# (the wood M, N lit, L shade, J dark), the cloth hanging from the bar in loops (A lit, z, y dark folds and its right
# edge), torn ragged at its foot and torn up the middle so the pole shows between two tails (as on the icon), a slit
# through it near its head, over the pole (M, L) planted in a mound of earth (i j). Two squares tall, as a banner over
# a man should be: drawn on 24 x 48 and cut in two.
CLOTH_FOOT = {4: 28, 5: 33, 6: 30, 7: 35, 8: 32, 9: 29, 10: 26, 11: 24, 12: 25, 13: 27, 14: 31, 15: 28, 16: 33, 17: 30,
              18: 27, 19: 25}
CLOTH_FOLD = "AAAAzzyzAAzzzyyy"  # x 4..19: the light from the west, the folds catching it, the far edge in shadow
SLIT = [(8, 13, "#"), (8, 14, "#"), (9, 15, "#"), (9, 16, "#"), (10, 17, "#"), (9, 13, "y"), (9, 14, "y"),
        (10, 16, "y"), (7, 15, "A"), (8, 16, "A"), (9, 17, "A")]


def banner():
    c = ob.C(24, 48)
    for y in range(2, 45):  # the pole
        c.set(11, y, "M")
        c.set(12, y, "L")
    c.stamp(["NM", "ML"], 11, 0)  # its knob
    for x in range(3, 21):  # the crossbar
        c.set(x, 5, "M")
        c.set(x, 6, "L")
    c.stamp([".N", "NM", "ML", ".J"], 1, 4)  # the bar's turned ends
    c.stamp(["M.", "ML", "LJ", "J."], 21, 4)
    for x, foot in CLOTH_FOOT.items():
        for y in range(7, foot + 1):
            k = CLOTH_FOLD[x - 4]
            if y == 7:
                k = "y"                          # the bar's shadow on the cloth's head
            elif y > 22 and k == "A" and (x + y) % 3:
                k = "z"                          # the lower cloth darker, worn
            if y >= foot - 1:
                k = "y" if k != "A" else "z"     # the frayed ends
            c.set(x, y, k)
    for x in (5, 9, 14, 18):  # the cloth's loops over the bar
        c.set(x, 5, "z")
    for (x, y, k) in SLIT:
        c.set(x, y, k)
    c.stamp(["..jj..", ".jiiij", "jiiiii"], 9, 43)  # the mound the pole is planted in
    for y in (43, 44):
        c.set(11, y, "M")
        c.set(12, y, "L")
    c.outline()
    return c


def war_banner():
    c = banner()
    rows = c.rows()
    m = c.mask()
    top, foot = ground(631, tufts=2), ground(632, tufts=3)
    for (x, y) in [(x, 46) for x in range(14, 20)] + [(x, 45) for x in range(18, 21)] + [(x, 47) for x in range(15, 18)]:
        if (x, y) not in m:
            foot.set(x, y - 24, ")")         # the pole's shadow, south-east, as the dead tree's
    top.stamp(rows[:24], 0, 0)
    foot.stamp(rows[24:], 0, 0)
    return top, foot


# ================================================================ the boulder
def vale_rock(kit):
    return [rv.recolour(v, rv.OLIVE) for v in kit["rock"]["variants"]]


# ================================================================ the set
NEW_TERRAIN = [
    {"id": "rustStreak", "kind": "open", "tile": "rustStreak", "cloneOf": "valeGrass"},
    {"id": "rustStreakSW", "kind": "open", "tile": "rustStreakSW", "cloneOf": "valeGrass"},
    {"id": "rustStreakNE", "kind": "open", "tile": "rustStreakNE", "cloneOf": "valeGrass"},
    {"id": "fieldShield", "kind": "open", "tile": "fieldShield", "cloneOf": "valeGrass"},
    {"id": "fieldSword", "kind": "open", "tile": "fieldSword", "cloneOf": "valeGrass"},
    {"id": "warBannerTop", "kind": "blocked", "tile": "warBannerTop", "cloneOf": "deadTree"},
    {"id": "warBanner", "kind": "blocked", "tile": "warBanner", "cloneOf": "deadTree"},
    {"id": "valeRock", "kind": "blocked", "tile": "valeRock", "cloneOf": "rock"},
]


def build(kit):
    top, foot = war_banner()
    S = {}
    S["rustStreak"] = {"variants": [streak(0, 0, v) for v in range(2)],
                       "note": "a streak of the rust's stain dried into the vale's earth (the bog's reds, no water), "
                               "running corner to corner north-west to south-east; placed by hand in a diagonal run, "
                               "with rustStreakSW east of each square and rustStreakNE south of it"}
    S["rustStreakSW"] = {"variants": [streak(1, 0, v) for v in range(2)],
                         "note": "the vale's grass with the rust streak's edge in its south-west corner: the square "
                                 "east of each rustStreak (north of the next)"}
    S["rustStreakNE"] = {"variants": [streak(0, 1, v) for v in range(2)],
                         "note": "the vale's grass with the rust streak's edge in its north-east corner: the square "
                                 "south of each rustStreak (west of the next)"}
    S["fieldShield"] = {"variants": [field_shield(v) for v in range(3)],
                        "note": "a round shield lying face up in the grass; one split, a piece of its rim gone; one with a "
                                "sword under it, the hilt out to the north-east"}
    S["fieldSword"] = {"variants": [field_sword(v) for v in range(3)],
                       "note": "a sword lying in the grass, rust on its blade (either way); one snapped, its point apart"}
    S["warBannerTop"] = {"variants": [top], "note": "the tattered red banner's head: knob, crossbar, the cloth (blocked)"}
    S["warBanner"] = {"variants": [foot], "note": "the tattered red banner's foot: the cloth's torn tails over its pole, "
                                                  "planted in a mound of earth (blocked); warBannerTop stands north of it"}
    S["valeRock"] = {"variants": vale_rock(kit), "note": "Chapter 1's rock with its grass in the vale's olive (blocked)"}
    return S


# ================================================================ the map
LEGEND = {".": "valeGrass", ",": "valeWeeds", "s": "valeScrub", "f": "valeForest", "D": "deadTree", "r": "rustStreak",
          "h": "rustStreakSW", "l": "rustStreakNE", "o": "fieldShield", "+": "fieldSword", "T": "warBannerTop",
          "B": "warBanner", "R": "valeRock"}
ROWS = [
    "ss...ss...lrhs.sffff",
    "s..o....D..lrh..sfff",
    ".....+......lrh..sff",
    "..,....o.....lrh..sf",
    "..ss....ss..s.lrho.s",
    ".+s....D.s..ss.lrh.s",
    "h.....o.........lrh.",
    "rh..........+.,..lrh",
    "lrh.+...........o.lr",
    ".lrh......T........l",
    "..lrh.....B..o.....s",
    ".+.lrh............fs",
    "....lrh..........sff",
    "..o..lrh.....+....sf",
    "s.....lrh..,.......s",
    "fs...+.lrh......o...",
    "ff....o.lrh.........",
    "s...R....lrh.....,..",
    "...RR.....lrh.....+.",
    "...........lrh......",
]
W, H = 20, 20
HEROES = [(8, 18), (7, 18), (9, 18), (8, 19), (7, 19), (9, 19)]
ENEMIES = [(19, 5), (18, 4), (13, 5), (12, 4), (9, 5), (8, 4), (6, 5), (3, 4), (2, 5), (2, 4)]
WHERE = ["in scrub at the foot of the north-east woods", "beside the north-east woods' scrub",
         "in scrub west of the north streak", "in scrub west of the north streak", "in scrub, north of the banner",
         "in scrub, north of the banner", "by the dead tree, north-west of the banner", "in scrub, west",
         "in scrub, west", "in scrub, west"]


def grid():
    assert len(ROWS) == H and all(len(r) == W for r in ROWS), [len(r) for r in ROWS]
    g = [[LEGEND[c] for c in r] for r in ROWS]
    for (x, y) in [(x, y) for y in range(H) for x in range(W) if g[y][x] == "warBanner"]:
        assert g[y - 1][x] == "warBannerTop", "the banner's head stands north of its foot"
    at = lambda x, y: g[y][x] if 0 <= x < W and 0 <= y < H else None  # noqa: E731
    for (x, y) in [(x, y) for y in range(H) for x in range(W) if g[y][x] == "rustStreak"]:
        assert at(x + 1, y) in ("rustStreakSW", None) and at(x, y + 1) in ("rustStreakNE", None), (x, y)
        assert at(x + 1, y + 1) in ("rustStreak", None), ("a streak runs on to the map's edge", x, y)
    for (x, y) in [(x, y) for y in range(H) for x in range(W) if g[y][x] == "rustStreakSW"]:
        assert at(x - 1, y) in ("rustStreak", None) or at(x, y + 1) == "rustStreak", (x, y)
    for (x, y) in [(x, y) for y in range(H) for x in range(W) if g[y][x] == "rustStreakNE"]:
        assert at(x, y - 1) in ("rustStreak", None) or at(x + 1, y) == "rustStreak", (x, y)
    return g


def terrain():
    terr, cost = bm.terrain_defs()
    terr = dict(terr)
    for t in rv.TERRAIN + NEW_TERRAIN:
        terr[t["id"]] = t
    for t in NEW_TERRAIN:  # each new piece is exactly the terrain it stands in for
        assert terr[t["cloneOf"]]["kind"] == t["kind"] and "cover" not in terr[t["cloneOf"]], t
    return terr, cost


def checks(bog_kind, reach=1):
    """battlemaps.check() on this map, with the draft terrain (the bog as bog_kind: the map has none, so it can't
    matter) and each marker as a foot unit of reach 1 or 3 (stand-ins until the user picks the enemies)."""
    terr, cost = terrain()
    for k in ("rustBog", "rustBogGear"):
        terr[k] = dict(terr[k], kind=bog_kind)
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


# ================================================================ output
def kit_all():
    kit = rv.kit_with_drafts(rv.build())
    S = build(kit)
    kit.update({k: {"variants": d["variants"], "edges": d.get("edges", [])} for k, d in S.items()})
    return kit, S


def write_tiles(S):
    os.makedirs(OUT_TILES, exist_ok=True)
    for f in os.listdir(OUT_TILES):
        if f.endswith(".json") and f[:-5] not in S:
            os.remove(os.path.join(OUT_TILES, f))
    for tid, d in S.items():
        j = rv.tile_json(tid, d)  # asserts: 24 x 24, opaque, 15 colours at most
        j["source"] = "tools/art-tiles/redvale_spear.py (draft, not in the kit)"
        with open(os.path.join(OUT_TILES, tid + ".json"), "w") as f:
            json.dump(j, f, indent=1)
            f.write("\n")
    return OUT_TILES


def write_json():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    j = {"id": NAME, "status": "DRAFT, not loaded by the game: the map, the hero starts and numbered enemy squares only "
                               "(no monsters, no backdrop yet). tools/art-tiles/redvale_spear.py writes it",
         "ambush": False, "size": [W, H], "legend": LEGEND, "newTerrain": NEW_TERRAIN,
         "newTiles": "drafts/redvale/battle/%s-tiles/" % NAME}
    with open(OUT_JSON, "w") as f:
        f.write("{\n")
        for k in ("id", "status", "ambush", "size", "legend"):
            f.write(' %s: %s,\n' % (json.dumps(k), json.dumps(j[k])))
        f.write(' "newTerrain": [\n' + ",\n".join("  " + json.dumps(t) for t in NEW_TERRAIN) + "\n ],\n")
        f.write(' "newTiles": %s,\n' % json.dumps(j["newTiles"]))
        f.write(' "rows": [\n' + ",\n".join("  " + json.dumps(r) for r in ROWS) + "\n ],\n")
        f.write(' "heroStarts": [' + ", ".join(json.dumps({"x": x, "y": y}) for (x, y) in HEROES) + "],\n")
        f.write(' "enemyMarkers": [\n' + ",\n".join("  " + json.dumps({"n": i + 1, "x": x, "y": y, "where": w})
                                                    for i, ((x, y), w) in enumerate(zip(ENEMIES, WHERE))) + "\n ]\n}\n")
    json.load(open(OUT_JSON))
    return OUT_JSON


def render_map(kit):
    from PIL import Image
    g = [[rv.TILE_OF.get(t, t) for t in row] for row in grid()]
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
    d.text((pad, 6), "Chapter 2, the Braided Spear, pass 2 (DRAFT, not wired): the battle map, %dx%d in the vale tiles plus the new "
                     "pieces (rust streaks, shields, swords, the banner, a boulder), 2x. No monsters drawn." % (W, H),
           fill=white, font=small)
    d.text((pad, 22), "left: the map. middle: columns and rows from 0, hero starts H1-H6 at the south edge, enemy squares "
                      "1-10 in cover a quarter of the way down. right: the user's old map (Spear.png), shrunk, for comparison only.",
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
    lines = []
    for kind in ("water", "rough"):
        for reach in (1, 3):
            lines.append("checks with the bog as %s (none on this map), each square a foot unit, move 6, %s reach %d:" % (
                kind, "melee" if reach == 1 else "ranged", reach))
            res = checks(kind, reach)
            lines += res + ([] if len(res) > 1 else ["  no enemy square reaches a hero on turn 1"])
    print("\n".join(lines))
    for tid, d in S.items():
        print("  %-13s %s" % (tid, " | ".join("%2d colours" % rv.stats(v)[0] for v in d["variants"])))
    print("wrote", write_tiles(S))
    print("wrote", write_json())
    print("wrote", sheet(kit, lines))
