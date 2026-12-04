"""Chapter 2's Kareth Varn map, pass 3 (DRAFT, not wired into the game): one map for two uses.

    python3 -I redvale_kareth.py     # writes drafts/redvale/battle/kareth-varn.json, the new tile drafts in
                                     # drafts/redvale/battle/kareth-varn-tiles/, the pike sprite in
                                     # drafts/redvale/battle/kareth-varn-pike.json, and
                                     # .snaps/art/battle/kareth-varn-pass3.png, and prints the checks

The user's locks: first the party walks this map with no fight and talks to Kareth; later fight 5 happens on it, at
his release ("Varn is not the enemy": the user's words; "it will be devils and undead that spawn upon his release").
Pass 2, the user's one change: "Mark Varn one square shorter on his map": the pike sprite three squares tall, not four;
everything else as pass 1. Pass 3, the map and its art unchanged (pass 2's, approved), only fight 5's starts added, in
the user's words: "the party will start at the spike and enemies will spawn in from around the edges in the bottom
3rd, ala the maple fight" (the maple fight's enemies are offstage and charge in). Kareth hangs high on a tall pike ("20 feet in the air", the first lock) at the far end;
the party arrives at the bottom and walks up to him. Crows flap round him and peck at him. The mood is the source of the Vale's undead, in the Red
Vale's tiles and palette, by day. Designed from scratch (art-reference's Varn.png is not used: the user's call).

The map, 20 x 20 as the other site fights: the crater's back wall along the north; the pike in front of it at the
middle of the far end, on a low mound with shattered lances, its sprite rising over the wall's squares (no one can
stand there, so he never hides a hero); round its foot the ground blighted, the grass gone to dead weeds, and the
rust's stain bleeding away from its foot south-east in a streak; below that the field of broken
cavalry lances (the overworld icon's), with the Spear's fallen swords and shields, dead trees, boulders and scrub; a
worn trail from the south edge up to the square before the pike, where the party stands to talk to him. Room round
the pike: an open stretch of weeds and debris (all open ground) about seven squares across.

Pieces: the approved vale set (redvale.py) and the Spear's approved pieces (its streak, swords, shields and boulders),
as drawn; two new tiles: fieldLances, broken lances stuck in the earth at angles, one with a rag of pennon (open, as
the Spear's fallen swords); and pikeMound, the pike's foot, a low mound of earth with two shattered lances (blocked,
as the dead tree). And the new sprite: Kareth on his pike, 72x72 (three cells wide, three tall; pass 1's was four tall), in his
approved map sprite's palette with his face and figure exactly as drawn there (tools/art-map/npc_kareth.py, down_a:
gripping the shaft above his head, the pike behind him), set 40 px up a long rusted shaft (pass 1: 64 px), after
the approved overworld icon of the Great Pike (redvale_places.kareth); three frames: two crows flapping round him and
one on his pauldron pecking at him. It is anchored bottom-centre on the pike's square, as the objects are.

The walk up: the party, six with the first guest (H6), starts at the south edge on the trail (H1-H6, as pass 1). Fight
5: the party round the pike (F1-F6, F1 on the square before it), and ten candidate spawn squares (1-10, the most we'd
use) round the edges of the bottom third, the left, bottom and right edges: where fight 5's devils and undead come in
(offstage, then charging, as the maple fight's); the real count is set later with the monsters, none designed yet. The checks: every square of ground reachable, the walk up the trail to the pike, the
room round it, and that nothing walkable lies under the tall sprite.
"""
import json
import os
import re
import sys
from collections import deque

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "art-map"))
from kit import N, to_image  # noqa: E402
import objects as ob  # noqa: E402
import redvale as rv  # noqa: E402
import redvale_spear as sp  # noqa: E402  (the approved streak, swords, shields, boulders; ground, stamp, canvas)
import battlemaps as bm  # noqa: E402  (its terrain only; nothing here writes content/)
import npc_kareth as K  # noqa: E402  (his approved map sprite, read only)

NAME = "kareth-varn"
OUT_JSON = os.path.join(rv.DRAFTS, "battle", NAME + ".json")
OUT_TILES = os.path.join(rv.DRAFTS, "battle", NAME + "-tiles")
OUT_SPRITE = os.path.join(rv.DRAFTS, "battle", NAME + "-pike.json")
OUT_PNG = os.path.join(rv.ROOT, ".snaps", "art", "battle", NAME + "-pass3.png")

# ================================================================ Kareth on his pike: the sprite
SW, SH = 72, 72            # three cells wide (room for the crows), three tall (pass 1: four, 96; the user's call)
CX = 36                    # the shaft's column: his map sprite's x 12, in the middle cell
TOP = 7                    # his map sprite's frame is laid at y 7: the blade's tip at y 8, a crow perched on it
FOOT = SH - 4              # the shaft's last row, in the mound (y 20 of the pike's square, as pass 1's)

# The crows: steel-dark bodies (d, his palette's darkest grey) in their own ink outline, so they read as crows against
# him and against the ground; the beak in ink. Each a layer in front of him (its ink ring over what it touches).
CROW_FLY = [
    ["d.......d", "dd.....dd", ".dd...dd.", "..dddddd#", "...dd...."],             # wings up
    ["dd......dd", ".dddddddd#", "...dd....."],                                     # wings level
    ["..dddddd#", ".dd.dd.dd", "dd.....dd"],                                        # wings down
]
CROW_PERCH = [
    [".dd.....", "#ddd....", ".ddddd..", "..dddddd", "...dddd.", "....d..."],      # head up, on the blade's tip
    ["........", "...dddd.", "..dddddd", ".dddddd.", "#dd.d...", "#...d..."],      # head down: pecking at his fists
]


def flip(rows):
    return [r[::-1] for r in rows]


# frame -> [(crow rows, x, y)]: one circling west, one hovering east, one perched on the pike's tip pecking at his
# fists (the feet on the blade's point)
CROWS = [
    [(CROW_FLY[0], 9, 22), (flip(CROW_FLY[2]), 52, 12), (CROW_PERCH[0], 32, 2)],
    [(CROW_FLY[1], 11, 21), (flip(CROW_FLY[0]), 53, 9), (CROW_PERCH[1], 32, 2)],
    [(CROW_FLY[2], 13, 23), (flip(CROW_FLY[1]), 51, 12), (CROW_PERCH[0], 32, 2)],
]


def crow(rows, x, y):
    c = ob.C(SW, SH)
    c.stamp(rows, x, y)
    c.outline()
    return c


def pike_sprite(frame):
    c = ob.C(SW, SH)
    body = K.FRAMES["down_a"]                             # his map sprite, outlined: the pike's head, his figure
    c.stamp(body[:21], 24, TOP)
    for y in range(TOP + 21, FOOT + 1):                   # the long shaft below his feet, rusted as his, a px
        c.set(CX, y, "r" if y % 3 == 0 else "n")          # thicker toward its foot (r its shaded side)
        c.set(CX - 1, y, "#"), c.set(CX + 1, y, "#")
        if y >= TOP + 26:
            c.set(CX + 1, y, "r"), c.set(CX + 2, y, "#")
    for (rows, x, y) in CROWS[frame]:
        c.stamp(crow(rows, x, y).rows(), 0, 0)
    return c


# ================================================================ the new tiles
# Lances in the wood (M lit, L; N the splintered ends), steel heads (q p), a rag of pennon in the rust (? | `), stuck
# in earth (j i); the vale's ground (sp.ground); ink outline; the 1 px olive shadow.
def lance(length, broken=True, pennon=False, head=False):
    """One lance, drawn upright on its own canvas (2 px wide): steel head or splintered top, the shaft, a rag."""
    rows = []
    if head:
        rows += [".q.", "qqp", ".q.", ".p."]
    elif broken:
        rows += ["N..", "NM.", ".ML"]
    for i in range(length):
        rows.append(".ML")
    if pennon:
        rows[len(rows) - length + 1] = ".ML?|"
        rows[len(rows) - length + 2] = ".ML|`"
        rows[len(rows) - length + 3] = ".ML`."
    return [r.ljust(5, ".") for r in rows]


def lean(rows, slope):
    """Shear a lance so it leans: each row up from its foot steps `slope` px sideways per 4 rows."""
    h = len(rows)
    w = len(rows[0]) + abs(slope) * (h // 4 + 1)
    out = []
    for i, r in enumerate(rows):
        dx = (h - 1 - i) * abs(slope) // 4
        dx = dx if slope > 0 else (w - len(r)) - dx
        out.append(("." * dx + r).ljust(w, "."))
    return out


LANCE_SETS = [
    [(lean(lance(11, pennon=True), 1), 2, 1), (lean(lance(8), -1), 12, 7), (lean(lance(6, head=False), 2), 15, 3)],
    [(lean(lance(9, head=True), -1), 3, 2), (lean(lance(12), 1), 11, 0), (lean(lance(5), -2), 15, 10)],
    [(lean(lance(13, pennon=True), -1), 8, 0), (lean(lance(7), 2), 2, 8)],
]


def field_lances(v):
    """Broken cavalry lances stuck in the field at angles, a heap of earth at each foot."""
    c = ob.C(24, 24)
    for (rows, x, y) in LANCE_SETS[v]:
        c.stamp(rows, x, y)
        h = len(rows)
        foot = [i for i, ch in enumerate(rows[-1]) if ch != "."]
        c.stamp(["jji"], x + foot[0] - 1, y + h - 1)       # the earth heaped where it went in
    c.outline()
    t = sp.ground(711 + v, tufts=3)
    m = c.mask()
    for (x, y) in m:                                      # the 1 px shadow, south-east
        q = (x + 1, y + 1)
        if q not in m and q[0] < N and q[1] < N:
            t.set(q[0], q[1], ")")
    t.stamp(c.rows(), 0, 0)
    return t


def pike_mound():
    """The pike's foot: a low mound of turned earth (k lit, j, i shade), two shattered lances stuck in it apart (the
    overworld icon's), on the vale's ground. The pike's shaft comes down into its middle (the sprite)."""
    c = ob.C(24, 24)
    for y in range(13, 22):
        for x in range(24):
            dx, dy = (x + 0.5 - 12) / 9.5, (y + 0.5 - 19.5) / 6.0
            if dx * dx + dy * dy > 1 or y < 13:
                continue
            l = -dx - dy * 0.8
            c.set(x, y, "k" if l > 0.6 else "j" if l > -0.3 else "i")
    c.stamp(["jij", "i.i"], 11, 17)                       # where the shaft went in
    c.stamp(lean(lance(6), -1), 2, 7)
    c.stamp(lean(lance(5, head=True), 1), 16, 6)
    c.outline()
    t = sp.ground(721, tufts=2, specks=4)
    m = c.mask()
    for (x, y) in m:
        q = (x + 1, y + 1)
        if q not in m and q[0] < N and q[1] < N:
            t.set(q[0], q[1], ")")
    t.stamp(c.rows(), 0, 0)
    return t


NEW_TERRAIN = [
    {"id": "fieldLances", "kind": "open", "tile": "fieldLances", "cloneOf": "valeGrass"},
    {"id": "pikeMound", "kind": "blocked", "tile": "pikeMound", "cloneOf": "deadTree"},
]


def build():
    return {"fieldLances": {"variants": [field_lances(v) for v in range(3)],
                            "note": "broken cavalry lances stuck in the field at angles, one with a rag of pennon "
                                    "(open ground, as the Spear's fallen swords)"},
            "pikeMound": {"variants": [pike_mound()],
                          "note": "the pike's foot: a low mound of turned earth, two shattered lances in it (blocked); "
                                  "the pike sprite stands on it"}}


def kit_all():
    kit = rv.kit_with_drafts(rv.build())
    approved = sp.build(kit)                              # the Spear's approved pieces, as drawn
    S = build()
    for d in (approved, S):
        kit.update({k: {"variants": v["variants"], "edges": v.get("edges", [])} for k, v in d.items()})
    return kit, S


# ================================================================ the map
LEGEND = {".": "valeGrass", ",": "valeWeeds", "s": "valeScrub", "D": "deadTree", "G": "valeRidge", "R": "valeRock",
          "=": "path", "r": "rustStreak", "h": "rustStreakSW", "l": "rustStreakNE", "o": "fieldShield",
          "+": "fieldSword", "L": "fieldLances", "P": "pikeMound"}
TILE_OF = dict(rv.TILE_OF, valeRock="valeRock", rustStreak="rustStreak", rustStreakSW="rustStreakSW",
               rustStreakNE="rustStreakNE", fieldShield="fieldShield", fieldSword="fieldSword",
               fieldLances="fieldLances", pikeMound="pikeMound")
ROWS = [
    "GGGGGGGGGGGGGGGGGGGG",
    "GGGGGGGGGGGGGGGGGGGG",
    "GGGG.,GGGGGGGG,.GGGG",
    "GGD.,,,,,,Prh,,,D.GG",
    "G.,,,L,,,L=lrh,,+..G",
    "G.s,,,o,,,=,lrh,s..G",
    "..R,L,,,,,=,,lrh,...",
    ".s...,,L,.=.,,lrh.s.",
    "...D..L...=..L.lrh..",
    ".RR...s...=...s.lrh.",
    "....L..R..=..R...lrh",
    "..s.....o.=.......lr",
    ".D..R..L..=.L..R..Dl",
    "....s.....=.....+...",
    ".L....R..==..R....L.",
    "..R.s...L=......sR..",
    "...D....=..L..D.....",
    ".s......=.......s...",
    ".......==...........",
    ".......=............",
]
W, H = 20, 20
PIKE = (10, 3)                                            # the pike's square; the party talks to him from (10, 4)
TALK = (10, 4)
HEROES = [(7, 19), (8, 18), (6, 19), (8, 19), (9, 18), (6, 18)]   # the walk up: H1-H6 at the south edge, on the trail
# Fight 5, at his release: the party round the pike (F1 on the square before it, where they talked to him; the sprite
# draws nothing over the squares beside the pike on its own row), and ten candidate spawn squares round the edges of the
# bottom third (rows 13-19): three up the west edge, four along the south (the trail's mouth and the walk-up starts left
# clear between them), three up the east edge
FIGHT = [(10, 4), (9, 4), (11, 4), (9, 3), (11, 3), (10, 5)]
SPAWNS = [(0, 13), (0, 15), (0, 17), (2, 19), (5, 19), (12, 19), (16, 19), (19, 17), (19, 15), (19, 13)]
SPAWN_EDGE = ["west edge"] * 3 + ["south edge"] * 4 + ["east edge"] * 3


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
    for t in sp.NEW_TERRAIN + NEW_TERRAIN:  # each piece is exactly the terrain it stands in for: its kind and cover
        assert terr[t["cloneOf"]]["kind"] == t["kind"] and terr[t["cloneOf"]].get("cover") == t.get("cover"), t
    return terr, cost


def walkable(wet_kind):
    terr, cost = terrain(wet_kind)
    g = grid()
    return lambda x, y: 0 <= x < W and 0 <= y < H and cost["foot"][terr[g[y][x]]["kind"]] is not None


def steps(ok, start):
    """Squares walked from start, each square 1 (the walk on the field: no terrain costs)."""
    best = {start: 0}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n not in best and ok(*n):
                best[n] = best[(x, y)] + 1
                q.append(n)
    return best


def checks():
    out = []
    for wet in ("water",):  # no bog on this map: its walking rule changes nothing
        ok = walkable(wet)
        seen = steps(ok, HEROES[0])
        cut = [(x, y) for y in range(H) for x in range(W) if ok(x, y) and (x, y) not in seen]
        out.append("%s" % ("every square of ground is reachable from the hero starts" if not cut
                                          else "! cut off from the hero starts: %s" % cut,))
        for (x, y) in HEROES:
            assert ok(x, y), ("a hero starts on", x, y)
        out.append("  the walk from H1 (%d,%d) to the square before the pike (%d,%d): %d squares"
                   % (HEROES[0] + TALK + (seen[TALK],)))
        near = [(x, y) for (x, y) in seen if abs(x - PIKE[0]) + abs(y - PIKE[1]) <= 4]
        out.append("  room round the pike: %d squares of ground within 4 of it, %d within 6"
                   % (len(near), len([p for p in seen if abs(p[0] - PIKE[0]) + abs(p[1] - PIKE[1]) <= 6])))
    ok = walkable("rough")
    # the sprite draws over the rows above its square (on its own row the hero wins the tie: checks.ts)
    up, side = SH // N - 1, SW // N // 2
    under = [(x, y) for x in range(PIKE[0] - side, PIKE[0] + side + 1) for y in range(PIKE[1] - up, PIKE[1])
             if ok(x, y)]
    out.append("under the pike sprite (%dx%d on %d,%d: columns %d-%d, rows %d-%d above it): %s" % (
        (SW, SH) + PIKE + (PIKE[0] - side, PIKE[0] + side, PIKE[1] - up, PIKE[1] - 1) +
        ("nothing walkable, the pike's own square blocked" if not under and not ok(*PIKE) else
         "! walkable: %s" % under,)))
    # pass 1's sprite was four tall: the squares it covered that this one no longer does, and what they are
    freed = [(x, PIKE[1] - 3) for x in range(PIKE[0] - side, PIKE[0] + side + 1)] if up < 3 else []
    if freed:
        g = grid()
        out.append("  no longer under the sprite (pass 1's fourth row): %s, %s" % (
            ", ".join("(%d,%d)" % p for p in freed),
            "all %s: blocked as terrain, not because of the sprite" % g[freed[0][1]][freed[0][0]]
            if all(g[y][x] == g[freed[0][1]][freed[0][0]] and not ok(x, y) for (x, y) in freed)
            else "! " + ", ".join("%s %s" % (g[y][x], "walkable" if ok(x, y) else "blocked") for (x, y) in freed)))
    return out


def fight_checks(reach):
    """battlemaps.check() on fight 5's starts: F1-F6 as the heroes, each spawn square a foot unit of move 6 and reach 1
    or 3 (stand-ins until the user picks the monsters), the rust streak as the open ground it is."""
    terr, cost = terrain("water")
    saved = (bm.terrain_defs, bm.mtype, dict(bm.REACH))
    bm.terrain_defs = lambda: (terr, cost)
    bm.mtype = lambda monster: "foot"
    bm.REACH["marker"] = reach
    try:
        out = bm.check(NAME, grid(), [{"x": x, "y": y} for (x, y) in FIGHT],
                       [{"x": x, "y": y, "monster": "marker"} for (x, y) in SPAWNS], [])
    finally:
        bm.terrain_defs, bm.mtype = saved[0], saved[1]
        bm.REACH.clear(), bm.REACH.update(saved[2])
    num = {(x, y): i + 1 for i, (x, y) in enumerate(SPAWNS)}
    return [re.sub(r"marker at (\d+),(\d+)", lambda m: "spawn %d at %s,%s" % (num[(int(m[1]), int(m[2]))], m[1], m[2]),
                   line) for line in out]


def fight_ground():
    """Every F start and spawn square on walkable ground, none on another marker or under the pike's sprite."""
    ok = walkable("water")
    bad = ["F%d" % (i + 1) for i, p in enumerate(FIGHT) if not ok(*p)] + \
          ["spawn %d" % (i + 1) for i, p in enumerate(SPAWNS) if not ok(*p)]
    assert len(set(FIGHT + SPAWNS)) == len(FIGHT) + len(SPAWNS) and not set(SPAWNS) & set(HEROES)
    assert all(13 <= y <= 19 and (x in (0, W - 1) or y == H - 1) for (x, y) in SPAWNS), "a spawn off the bottom third's edges"
    up = SH // N - 1
    under = [p for p in FIGHT if abs(p[0] - PIKE[0]) <= SW // N // 2 and PIKE[1] - up <= p[1] < PIKE[1]]
    seen = steps(ok, FIGHT[0])
    lone = [p for p in FIGHT + SPAWNS if p not in seen]
    return ["fight 5: F1-F6 and spawns 1-10 all on walkable ground, none under the sprite, all joined to the pike's "
            "square before it" if not (bad or under or lone) else "! fight 5: %s" % (bad + under + lone)]


# ================================================================ output
def write_tiles(S):
    os.makedirs(OUT_TILES, exist_ok=True)
    for f in os.listdir(OUT_TILES):
        if f.endswith(".json") and f[:-5] not in S:
            os.remove(os.path.join(OUT_TILES, f))
    for tid, d in S.items():
        j = rv.tile_json(tid, d)  # asserts: 24 x 24, opaque, 15 colours at most
        j["source"] = "tools/art-tiles/redvale_kareth.py (draft, not in the kit)"
        with open(os.path.join(OUT_TILES, tid + ".json"), "w") as f:
            json.dump(j, f, indent=1)
            f.write("\n")
    return OUT_TILES


def write_sprite(frames):
    used = sorted({ch for c in frames for r in c.rows() for ch in r if ch != "."})
    assert set(used) <= set(K.PAL), set(used) - set(K.PAL)
    out = {"id": "kareth-pike", "size": [SW, SH], "frames": [c.rows() for c in frames],
           "source": "tools/art-tiles/redvale_kareth.py (draft, not wired)",
           "note": "Kareth Varn on his pike, %dx%d (%d cells wide, %d tall), anchored bottom-centre on the pike's "
                   "square; his face, figure and palette are his approved map sprite's (npc_kareth.py, down_a). "
                   "Three frames, looped: the crows flapping and pecking." % (SW, SH, SW // N, SH // N),
           "palette": {k: "#%06X" % K.PAL[k] for k in used}}
    with open(OUT_SPRITE, "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    json.load(open(OUT_SPRITE))
    return OUT_SPRITE


def write_json():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        f.write("{\n")
        for k, v in (("id", NAME),
                     ("status", "DRAFT, not loaded by the game: the map, the pike, the walk-up's hero starts, and "
                                "fight 5's hero starts and candidate spawn squares (no monsters: fight 5's devils and "
                                "undead are not designed yet). tools/art-tiles/redvale_kareth.py writes it"),
                     ("ambush", False), ("size", [W, H]), ("legend", LEGEND)):
            f.write(' %s: %s,\n' % (json.dumps(k), json.dumps(v)))
        f.write(' "newTerrain": [\n' + ",\n".join("  " + json.dumps(t) for t in NEW_TERRAIN) + "\n ],\n")
        f.write(' "newTiles": %s,\n' % json.dumps("drafts/redvale/battle/%s-tiles/" % NAME))
        f.write(' "reusedDrafts": %s,\n' % json.dumps(
            {"rustStreak, rustStreakSW, rustStreakNE, fieldShield, fieldSword, valeRock":
             "drafts/redvale/battle/braided-spear-tiles/ (the Spear's, approved)"}))
        f.write(' "pike": %s,\n' % json.dumps({"x": PIKE[0], "y": PIKE[1], "sprite": "drafts/redvale/battle/%s-pike.json"
                                               % NAME, "talkFrom": {"x": TALK[0], "y": TALK[1]}}))
        f.write(' "rows": [\n' + ",\n".join("  " + json.dumps(r) for r in ROWS) + "\n ],\n")
        f.write(' "heroStarts": [' + ", ".join(json.dumps({"x": x, "y": y}) for (x, y) in HEROES) + "],\n")
        f.write(' "fight5": {\n  "note": %s,\n' % json.dumps(
            "the fight at his release: the party starts round the pike; the enemies spawn in round the edges of the "
            "bottom third (offstage, then charging, as the maple fight's). Ten candidate squares, the most we'd use; "
            "the real count is set with the monsters"))
        f.write('  "heroStarts": [' + ", ".join(json.dumps({"x": x, "y": y}) for (x, y) in FIGHT) + "],\n")
        f.write('  "spawnCandidates": [\n' + ",\n".join("   " + json.dumps({"n": i + 1, "x": x, "y": y, "where": w})
                                                       for i, ((x, y), w) in enumerate(zip(SPAWNS, SPAWN_EDGE)))
                + "\n  ]\n }\n}\n")
    json.load(open(OUT_JSON))
    return OUT_JSON


def sprite_image(c):
    from PIL import Image
    im = Image.new("RGBA", (c.w, c.h), (0, 0, 0, 0))
    for y, r in enumerate(c.rows()):
        for x, ch in enumerate(r):
            if ch != ".":
                v = K.PAL[ch]
                im.putpixel((x, y), ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255))
    return im


def render_map(kit, sprite):
    from PIL import Image
    g = [[TILE_OF.get(t, t) for t in row] for row in grid()]
    im = Image.new("RGBA", (W * N, H * N), rv.BG + (255,))
    for y in range(H):
        for x in range(W):
            im.paste(to_image(rv.compose(kit, g, x, y, 0).rows(), rv.VPAL), (x * N, y * N))
    im.alpha_composite(sprite, (PIKE[0] * N + N // 2 - SW // 2, (PIKE[1] + 1) * N - SH))
    return im


MARK = {"H": ((40, 110, 220, 150), (170, 210, 255, 255)),     # the walk-up's starts: blue
        "F": ((30, 150, 80, 170), (170, 245, 190, 255)),      # fight 5's party: green
        "S": ((190, 40, 140, 170), (255, 175, 225, 255))}     # fight 5's spawn squares: magenta (apart from the rust)
PIKE_COL, TALK_COL = (230, 200, 60), (245, 245, 245)


def sheet(kit, frames, lines):
    from PIL import Image, ImageDraw, ImageFont
    k = 2
    sprites = [sprite_image(c) for c in frames]
    base = render_map(kit, sprites[0])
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
    for (x, y), lab, col in ((PIKE, "P", PIKE_COL), (TALK, "", TALK_COL)):
        o.rectangle((x * cell + 2, y * cell + 2, (x + 1) * cell - 2, (y + 1) * cell - 2), outline=col + (255,), width=3)
        if lab:
            o.text(((x + 0.5) * cell, (y + 0.5) * cell + 12), lab, fill=col + (255,), font=small, anchor="mm")
    for marks, fmt, (fill, line) in ((HEROES, "H%d", MARK["H"]), (FIGHT, "F%d", MARK["F"]), (SPAWNS, "%d", MARK["S"])):
        for n, (x, y) in enumerate(marks, 1):
            o.rectangle((x * cell + 6, y * cell + 6, (x + 1) * cell - 6, (y + 1) * cell - 6), fill=fill, outline=line,
                        width=2)
            o.text(((x + 0.5) * cell, (y + 0.5) * cell), fmt % n, fill=(255, 255, 255, 255), font=font, anchor="mm")
    marked.alpha_composite(over)
    close = []
    for s in sprites:                                     # each frame in place on the map, a 5x5 square crop, 2x
        im = render_map(kit, s).crop(((PIKE[0] - 2) * N, 0, (PIKE[0] + 3) * N, 5 * N))
        close.append(im.resize((im.width * 2, im.height * 2), Image.NEAREST))
    m, top, pad = 34, 40, 16
    cw = sum(c.width for c in close) + pad * (len(close) - 1)
    Wd = pad + big.width + pad + m + big.width + m + pad + cw + pad
    Ht = top + m + big.height + m + 20 + 16 * (len(lines) + 1) + pad
    c = Image.new("RGBA", (Wd, Ht), rv.BG + (255,))
    d = ImageDraw.Draw(c)
    white, grey = (230, 230, 230, 255), (175, 175, 185, 255)
    d.text((pad, 6), "Chapter 2, Kareth Varn's map: the walk up to him, and the fight at his release. Pass 3 (DRAFT, "
                     "not wired): fight 5's starts added; the map and the pike as pass 2 (approved). %dx%d, 2x."
                     % (W, H), fill=white, font=small)
    d.text((pad, 22), "left: the map (the sprite's frame 1). middle: columns and rows from 0, with the walk-up's starts, "
                      "fight 5's starts and its candidate spawn squares (the key, right). right: the pike's three "
                      "frames (the crows), in place on the map, 2x.", fill=grey, font=small)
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
    sx = x0 + big.width + m + pad
    for i, im in enumerate(close):
        d.text((sx + im.width // 2, y0 - 6), "frame %d" % (i + 1), fill=white, font=small, anchor="ms")
        c.paste(im, (sx, y0))
        sx += im.width + pad
    kx, ky = x0 + big.width + m + pad, y0 + close[0].height + 40          # the key, under the frames
    d.text((kx, ky), "key (middle grid)", fill=white, font=small)
    key = [(MARK["H"], "H1", ["H1-H6: the walk up to him. The party's starts at the south edge, on the trail (as pass 1)."]),
           (MARK["F"], "F1", ["F1-F6: fight 5, at his release. The party's starts round the pike; F1 on T."]),
           (MARK["S"], "1", ["1-10: fight 5's candidate spawn squares, round the edges of the bottom third (rows 13-19):",
                             "west 1-3, south 4-7, east 8-10. Ten is the most we'd use; the real count is set with",
                             "the monsters. The enemies come in offstage and charge, as the maple fight's."]),
           (((0, 0, 0, 0), PIKE_COL + (255,)), "P", ["P: the pike's square (blocked)."]),
           (((0, 0, 0, 0), TALK_COL + (255,)), "", ["T (white outline): the square before the pike, where the party "
                                                    "talks to him."])]
    ky += 24
    for (fill, line), lab, text in key:
        sw = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sw)
        if lab in ("P", ""):
            sd.rectangle((2, 2, cell - 3, cell - 3), outline=line, width=3)
        else:
            sd.rectangle((6, 6, cell - 7, cell - 7), fill=fill, outline=line, width=2)
            sd.text((cell / 2, cell / 2), lab, fill=(255, 255, 255, 255), font=font, anchor="mm")
        tile = big.crop((9 * cell, 9 * cell, 10 * cell, 10 * cell))       # on a square of the map's grass
        tile.alpha_composite(sw)
        c.paste(tile, (kx, ky))
        for i, t in enumerate(text):
            d.text((kx + cell + 12, ky + 6 + 17 * i), t, fill=white if i == 0 else grey, font=small)
        ky += max(cell, 17 * len(text) + 6) + 12
    ty = top + m + big.height + m
    for i, line in enumerate(lines):
        d.text((pad, ty + 16 * i), line, fill=grey, font=small)
    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
    c.save(OUT_PNG)
    return OUT_PNG


if __name__ == "__main__":
    kit, S = kit_all()
    frames = [pike_sprite(f) for f in range(3)]
    lines = checks() + fight_ground()
    for reach in (1, 3):
        lines.append("fight 5, F1-F6 against the spawn squares, each a foot unit, move 6, %s reach %d:"
                     % ("melee" if reach == 1 else "ranged", reach))
        res = fight_checks(reach)
        lines += ["  " + res[0].strip()] + res[1:] + ([] if len(res) > 1 else
                                                     ["  nothing reaches the party on turn 1"])
    print("\n".join(lines))
    for tid, d in S.items():
        print("  %-12s %s" % (tid, " | ".join("%2d colours" % rv.stats(v)[0] for v in d["variants"])))
    print("  kareth-pike  %dx%d, %d frames, %d colours" % (SW, SH, len(frames), len(
        {ch for c in frames for r in c.rows() for ch in r if ch != "."})))
    print("wrote", write_tiles(S))
    print("wrote", write_sprite(frames))
    print("wrote", write_json())
    print("wrote", sheet(kit, frames, lines))
