"""Chapter 1's five battle maps (Q-36), built from the original game's grids (tools/original-ref/grids/*.json) and laid
out by hand after its paintings, with the user's changes on top (story/chapter-1-playtest-notes.md 11, 12, 20, 23, 33,
37, 52). Writes the rows and legend of content/ishetar/encounters/<id>.json and keeps every other field as the content has it
(the units were placed from the original's grids in Q-36). Then checks each map: everyone stands on ground they can enter, every hero can walk to every enemy, and
no enemy can reach a hero on its first turn (its move, 6, plus its longest reach).

    python3 -I battlemaps.py           # write all five and print the checks
    python3 -I battlemaps.py --check   # print the checks only

How each map relates to the original's grid (the terrain-port check compares these cells):
- south-gate (21 x 26): the original's x 5..25, shifted (-5, -5). Rows 15..25 are the original's rows 20..30 cell for
  cell. Rows 0..14 are recomposed (note 12): the town wall with one gate and two towers along the top, then open field,
  where the original had the town's streets, its houses and the gate's towers. Units keep the original's offsets.
- ogre-toll (20 x 24): the original's window x 6..25, y 7..30, offset (6, 7), cell for cell.
- oracles-shrine (24 x 16): the original's columns rearranged so the shrine stands on the far side (note 23):
  ours 0..6 = original 0..6, ours 7..11 = original 16..20, ours 12..20 = original 7..15, ours 21..23 = original 21..23.
  Every row is the original's row.
  Its ground is drawn as the painting's rocky cliff-top (note 52): the grass, flowers and ridge are copies of those
  terrains (cliffGround, cliffScrub, cliffRock), and SHRINE_BRUSH names the grass squares that carry thick scrub.
- hellhound-den (16 x 18): the original's rows 0..9, then two new rows like its row 10, then its rows 10..15
  (ours 12..17). The enemies keep their rows; the party moves down two with the mouth (note 33).
- maple-tree (24 x 16): the original's grid cell for cell, except (22, 0), an open cell no one can reach inside the
  crown, drawn as crown. Its blocked crown, bole, roots and spring are flyers-only ("water" kind), because the
  original's wisps start on three of them and the original let flyers cross anything.
"""
import json
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
REF = os.path.join(ROOT, "tools", "original-ref", "grids")
ENC = os.path.join(ROOT, "content", "ishetar", "encounters")
CONTENT = os.path.join(ROOT, "content", "ishetar")

# one character per terrain id, for every map; the legend records the ones that differ from terrain.json's chars
CHAR = {
    "grass": ".", "grassFlowers": ",", "path": "=", "thicket": "f", "rampart": "#", "gateArch": "A", "wallWalk": "W",
    "towerTop": "T", "pines": "P", "undergrowth": "u", "logW": "l", "logE": "k", "water0": "~", "rock": "R", "highland": "e",
    "ridge": "G", "dais": "o", "stepsH": "-", "stepsV": "|", "ruinWall": "B", "denWall": "X", "denFloor": "c",
    "denRocks": "r", "denFire": "F", "canopy": "C", "roots": "V", "spring": "S", "pond": "w", "mossRocks": "m",
}
for _y in range(2):
    for _x in range(4):
        CHAR["mapleBole%d%d" % (_x, _y)] = str(_y * 4 + _x)
# Phase 6 (note 42): the maple's crown in bands, its lower edge composed cell by cell, its roots, rocks, lantern, stones
CHAR.update({"fieldGrass": "_", "fieldTree": "%"})  # Phase 6: the South Gate's field and its big trees
CHAR.update({"sea": "^", "boulders": "+"})  # Phase 6: the shrine's sea, muted as the painting's
CHAR.update({"cliffGround": "'", "cliffScrub": "*", "cliffRock": "/", "cliffBrush": "?"})  # note 52: the shrine's rocky cliff-top
CHAR.update({"denArch06": "!", "denArch07": "@", "denArch08": "$", "denArch09": "&", "denArchW": "<", "denArchE": ">"})
CHAR.update({"canopyShade": "Q", "mapleRocks": "U", "mapleLantern": "Y", "mapleStones": "Z", "mapleMeadow": ":",
             "mapleFlowers": ";"})
for _x, _c in zip(list(range(0, 10)) + list(range(14, 24)), "abdghijnpqstvxyzDEHI"):
    CHAR["mapleHem%02d" % _x] = _c
for _x, _c in zip((6, 16, 17), "JKL"):
    CHAR["mapleHang%02d" % _x] = _c
for _x, _c in zip((9, 12, 13), "MNO"):
    CHAR["mapleRoots%02d" % _x] = _c
assert len(set(CHAR.values())) == len(CHAR), "one character per terrain id"

# Phase 6: a piece drawn for one square stands in for the terrain the square had, and must be that terrain exactly
# (kind, land effect, label): the art changes, the ground doesn't. check_clones() holds every map to it. The shrine's
# cliff-top (note 52) keeps its squares' kind and land effect but names what is drawn (OWN_LABEL), so the battle panel
# doesn't call rock "Grass".
CLONE_OF = {"sea": "water0", "boulders": "rock", "fieldGrass": "grass", "fieldTree": "thicket", "denArchW": "denWall", "denArchE": "denWall",
            "denArch06": "denFloor", "denArch07": "denFloor", "denArch08": "denFloor", "denArch09": "denFloor", "canopyShade": "canopy", "mapleRocks": "rock", "mapleLantern": "grass", "mapleStones": "grass",
            "mapleMeadow": "grass", "mapleFlowers": "grassFlowers",
            "cliffGround": "grass", "cliffScrub": "grassFlowers", "cliffRock": "ridge", "cliffBrush": "grass"}
CLONE_OF.update({"mapleHem%02d" % _x: "canopy" for _x in list(range(0, 10)) + list(range(14, 24))})
CLONE_OF.update({"mapleHang%02d" % _x: "canopy" for _x in (6, 16, 17)})
CLONE_OF.update({"mapleRoots%02d" % _x: "roots" for _x in (9, 12, 13)})

# Chapter 1 monsters: move type and longest reach (ability range, +1 for an area that spreads round its target)
REACH = {"lemure": 1, "imp": 2, "spined-devil": 2, "ogre": 1, "ogre-crossbow": 3, "ogre-mage": 3, "vessan": 3,
         "divine-wisp": 2, "divine-wisp-dark": 2, "death-dog": 2, "hellhound": 3}
MOVE = 6
# fights the original wrote as an ambush, exempt from the starting gap (note 23): the maple's wisps ring the ritual
AMBUSH = {"maple-tree"}


def ref(name):
    return json.load(open(os.path.join(REF, name + ".json")))


def cls(v):
    return {0: "open", 1: "difficult", 2: "blocked"}[v]


# ================================================================ the South Gate
def south_gate():
    o = ref("south_gate")
    W, H, dx, dy = 21, 26, 5, 5
    g = [["grass"] * W for _ in range(H)]
    # the original's field, cell for cell (its rows 20..30)
    for y in range(15, H):
        for x in range(W):
            v = o["terrain"][y + dy][x + dx]
            g[y][x] = {0: "grass", 1: "thicket", 2: "rock"}[v]
    # the wall along the top: the walk (row 0) over the rampart's face (row 1), one gate between two towers whose flat
    # tops stand a row further out, as the painting's two square towers flank the gate
    for x in range(W):
        g[0][x] = "wallWalk"
        g[1][x] = "rampart"
    for x0 in (4, 12):
        for x in range(x0, x0 + 5):
            g[0][x] = g[1][x] = "towerTop"
            g[2][x] = "rampart"
    g[1][10] = "gateArch"
    # the road out of the gate and down the middle (note 12), over open ground only
    road = [(10, y) for y in range(2, 13)] + [(11, y) for y in range(12, 20)] + [(10, y) for y in range(19, H)]
    for (x, y) in road:
        if g[y][x] == "grass":
            g[y][x] = "path"
    # trees by the wall's corners, as the painting has them below the wall, and a few flowers in the meadow
    for (x, y) in [(0, 3), (1, 3), (0, 4), (20, 3), (19, 3), (20, 4), (0, 9), (0, 10), (1, 10), (20, 11), (19, 12), (20, 12)]:
        g[y][x] = "thicket"
    for (x, y) in [(3, 5), (16, 7), (6, 12), (17, 9), (2, 13), (13, 11), (4, 8)]:
        g[y][x] = "grassFlowers"
    # Phase 6: the field's grass and its big trees, as the painting's (the same terrain, drawn for this field)
    g = [[{"grass": "fieldGrass", "thicket": "fieldTree"}.get(t, t) for t in row] for row in g]
    sh = lambda p: {"x": p["x"] - dx, "y": p["y"] - dy}
    heroes = [sh(p) for p in o["heroStartPositions"]]
    enemies = [dict(sh(e), monster=e["type"].replace("_", "-")) for e in o["enemies"]]
    props = [{"art": "meris", **sh(o["props"][0])}]
    return g, heroes, enemies, props


# ================================================================ the Hunting Paths
def hunting_paths():
    o = ref("hunting_paths")
    x0, y0, W, H = 6, 7, 20, 24
    pond = {(6, 7), (7, 7), (8, 7), (9, 7)} | {(x, y) for x in range(6, 11) for y in (8, 9)} | {(x, 10) for x in range(6, 10)}
    rocks = {(19, 6), (20, 6), (19, 7), (20, 7), (21, 7), (19, 8), (20, 8), (21, 8), (22, 8), (19, 9), (20, 9), (21, 9),
             (22, 9), (19, 18), (20, 18), (19, 19), (20, 19), (21, 19), (19, 20), (20, 20), (21, 20), (19, 21), (20, 21),
             (11, 22), (12, 22), (13, 22), (11, 23), (12, 23), (13, 23), (6, 24), (7, 24), (6, 25)}
    logs = {(21, 10): "logW", (22, 10): "logE", (9, 20): "logW", (10, 20): "logE", (12, 19): "logW", (13, 19): "logE",
            (22, 24): "logW", (23, 24): "logE"}  # each log lies across two cells, its cut end west
    path = {(16, 7), (16, 8), (16, 9), (15, 10), (16, 10), (15, 11), (16, 11), (15, 12), (15, 13), (15, 14), (15, 15),
            (15, 16), (16, 16), (16, 17), (16, 18), (16, 19), (16, 20), (16, 21), (16, 22), (16, 23), (16, 24), (15, 25),
            (15, 26), (15, 27), (15, 28), (16, 28), (15, 29), (16, 29), (15, 30), (16, 30)}
    g = [[None] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            ox, oy = x + x0, y + y0
            v = o["terrain"][oy][ox]
            if v == 2:
                g[y][x] = "water0" if (ox, oy) in pond else "boulders" if (ox, oy) in rocks else "pines"
            elif v == 1:
                g[y][x] = logs.get((ox, oy), "undergrowth")
            else:
                g[y][x] = "path" if (ox, oy) in path else "grass"
    sh = lambda p: {"x": p["x"] - x0, "y": p["y"] - y0}
    kind = {"ogre_brute": "ogre", "ogre_hunter": "ogre-crossbow", "ogre_shaman": "ogre-mage"}
    heroes = [sh(p) for p in o["heroStartPositions"]]
    enemies = [dict(sh(e), monster=kind[e["type"]]) for e in o["enemies"]]
    return g, heroes, enemies, []


# ================================================================ Quetzi's Shrine
SHRINE_BRUSH = [(7, 2), (11, 1), (22, 2), (2, 13), (3, 14), (6, 15), (12, 15), (10, 14), (20, 14), (19, 15), (23, 11),
                (0, 12)]
SHRINE_COLS = list(range(0, 7)) + list(range(16, 21)) + list(range(7, 16)) + [21, 22, 23]


def quetzi_shrine():
    o = ref("quetzi_shrine")
    W, H = 24, 16
    newx = {ox: nx for nx, ox in enumerate(SHRINE_COLS)}
    ns_stairs = {(10, 1), (11, 1), (12, 1), (10, 2), (11, 2), (12, 2), (10, 4), (11, 4), (12, 4), (10, 5), (11, 5),
                 (12, 5), (10, 11), (11, 11), (12, 11), (11, 14), (12, 14), (11, 15), (12, 15)}
    cliffs = lambda ox, oy: oy <= 2 or oy >= 13 and (ox <= 2 or ox >= 15)
    g = [[None] * W for _ in range(H)]
    for y in range(H):
        for nx, ox in enumerate(SHRINE_COLS):
            v = o["terrain"][y][ox]
            if v == 2:
                g[y][nx] = "sea" if y == 0 else "ridge" if cliffs(ox, y) else "ruinWall"
            elif v == 1:
                g[y][nx] = "stepsH" if (ox, y) in ns_stairs else "stepsV"
            else:
                # the dais: the painting's round platform, centred on the original's (12.0, 8.0), radius 3.6
                d = ((ox + 0.5 - 12.0) ** 2 + (y + 0.5 - 8.0) ** 2) ** 0.5
                g[y][nx] = "dais" if d <= 3.6 else "grass"
    # the paving with its diamond inlay inside the west gate and the east one (the painting's x 3-5 and 18-20, rows 7-9;
    # ours 3-5 and 9-11)
    for y in (7, 8, 9):
        for x in (3, 4, 5, 9, 10, 11):
            if g[y][x] == "grass":
                g[y][x] = "dais"
    for (x, y) in [(4, 4), (9, 3), (6, 12), (13, 13), (20, 3), (8, 11), (3, 13), (22, 7)]:
        if g[y][x] == "grass":
            g[y][x] = "grassFlowers"
    # note 52: the painting's rocky cliff-top, not a meadow (the same terrain on every square, drawn for this cliff)
    g = [[{"grass": "cliffGround", "grassFlowers": "cliffScrub", "ridge": "cliffRock"}.get(t, t) for t in row] for row in g]
    # its thick scrub, where the painting's grows: at the feet of the outcrops and beside the ruined walls
    for (x, y) in SHRINE_BRUSH:
        assert g[y][x] == "cliffGround", (x, y)
        g[y][x] = "cliffBrush"
    mv = lambda p: {"x": newx[p["x"]], "y": p["y"]}
    heroes = [mv(p) for p in o["heroStartPositions"]]
    enemies = [dict(mv(e), monster=e["type"].replace("_", "-")) for e in o["enemies"]]
    arts = {"sprite_quetzi_left": "quetzi", "sprite_villager_male_front": "villager-male", "sprite_child_male_front": "young-boy"}
    props = [dict(art=arts[p["sprite"]], **mv(p)) for p in o["props"]]
    return g, heroes, enemies, props


# ================================================================ the Hellhound Den
def hellhound_cave():
    o = ref("hellhound_cave")
    rows = o["terrain"][:10] + [o["terrain"][10]] * 2 + o["terrain"][10:]
    W, H = 16, 18
    g = [[None] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            g[y][x] = {0: "denFloor", 1: "denRocks", 2: "denWall"}[rows[y][x]]
    g[3][7] = "denFire"  # the fire burns at the foot of the back wall, above the hound (the painting's red glow)
    # the cave's mouth (Phase 6): the arch over the passage's top row, springing from the walls either side
    for x in range(6, 10):
        assert g[14][x] == "denFloor"
        g[14][x] = "denArch%02d" % x
    assert g[14][5] == g[14][10] == "denWall"
    g[14][5], g[14][10] = "denArchW", "denArchE"
    heroes = [{"x": p["x"], "y": p["y"] + 2} for p in o["heroStartPositions"]]
    enemies = [{"x": e["x"], "y": e["y"], "monster": e["type"].replace("_", "-")} for e in o["enemies"]]
    return g, heroes, enemies, []


# ================================================================ the Old Maple
# Which of the original's difficult cells are the pond (the painting's water) and which the mossy banks; which of its
# open cells are the island and the meadow's flowers. Read off the painting by hand.
MAPLE_POND = {6: [11], 7: list(range(7, 18)), 8: list(range(6, 18)), 9: list(range(5, 10)) + list(range(14, 18)),
              10: list(range(6, 18)), 11: list(range(8, 16)), 12: list(range(9, 14))}
MAPLE_FLOWERS = [(10, 9), (11, 9), (12, 9), (13, 9), (1, 12), (5, 13), (8, 14), (13, 14), (17, 12), (19, 11),
                 (3, 15), (16, 15), (11, 15), (6, 11), (20, 14)]
MAPLE_STONES = [(4, 12), (4, 13), (3, 14), (4, 14), (2, 15)]


def maple_tree():
    o = ref("maple_tree")
    W, H = 24, 16
    g = [[None] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            v = o["terrain"][y][x]
            if v == 2 or (x, y) == (22, 0):
                if 10 <= x <= 13 and y in (3, 4):
                    g[y][x] = "mapleBole%d%d" % (x - 10, y - 3)
                elif y == 5 and 9 <= x <= 13:
                    g[y][x] = "spring" if x == 11 else "roots" if x == 10 else "mapleRoots%02d" % x
                elif y <= 1:
                    g[y][x] = "canopy"        # the crown's sunlit top
                elif y <= 3:
                    g[y][x] = "canopyShade"   # its middle, in shade
                elif y == 4:
                    g[y][x] = "mapleHem%02d" % x   # its lower edge, one picture cut into cells
                elif (x, y) in ((6, 5), (16, 5), (17, 5)):
                    g[y][x] = "mapleHang%02d" % x  # the three cells where it hangs lower
                else:
                    g[y][x] = "mapleRocks"
            elif v == 1:
                g[y][x] = "pond" if x in MAPLE_POND.get(y, []) else "mossRocks"
            else:
                g[y][x] = "mapleFlowers" if (x, y) in MAPLE_FLOWERS else "mapleMeadow"   # the moss meadow (Phase 6)
    # the painting's lantern, and the flat stones that run from it down toward the meadow's corner (Phase 6), on grass
    g[11][4] = "mapleLantern"
    for (x, y) in MAPLE_STONES:
        assert g[y][x] == "mapleMeadow", (x, y)
        g[y][x] = "mapleStones"
    heroes = [{"x": p["x"], "y": p["y"]} for p in o["heroStartPositions"]]
    enemies = [{"x": e["x"], "y": e["y"], "monster": e["type"].replace("_", "-")} for e in o["enemies"]]
    props = [{"art": "quetzi", "x": 11, "y": 9}]
    return g, heroes, enemies, props


MAPS = {
    "south-gate": south_gate,
    "ogre-toll": hunting_paths,
    "oracles-shrine": quetzi_shrine,
    "hellhound-den": hellhound_cave,
    "maple-tree": maple_tree,
}


# ================================================================ checks
def terrain_defs():
    terr = {t["id"]: t for t in json.load(open(os.path.join(CONTENT, "terrain.json")))}
    mv = json.load(open(os.path.join(CONTENT, "movement.json")))
    return terr, mv["cost"]


def mtype(monster):
    for m in json.load(open(os.path.join(CONTENT, "monsters.json"))):
        if m["id"] == monster:
            return m["moveType"]
    raise KeyError(monster)


def reach_cells(g, start, moveType, terr, cost, budget, block=()):
    H, W = len(g), len(g[0])
    best = {start: 0}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if not (0 <= nx < W and 0 <= ny < H) or (nx, ny) in block:
                continue
            c = cost[moveType][terr[g[ny][nx]]["kind"]]
            if c is None:
                continue
            d = best[(x, y)] + c
            if d <= budget and d < best.get((nx, ny), 1e9):
                best[(nx, ny)] = d
                q.append((nx, ny))
    return best


def check(name, g, heroes, enemies, props):
    terr, cost = terrain_defs()
    out = []
    H, W = len(g), len(g[0])
    for p in heroes + enemies + props:
        k = terr[g[p["y"]][p["x"]]]["kind"]
        mt = mtype(p["monster"]) if "monster" in p else "foot"
        if cost.get(mt, cost["foot"])[k] is None:
            out.append("  ! %s at %d,%d stands on %s" % (p.get("monster", p.get("art", "hero")), p["x"], p["y"], g[p["y"]][p["x"]]))
    hero_cells = {(h["x"], h["y"]) for h in heroes}
    prop_cells = {(p["x"], p["y"]) for p in props}
    worst = None
    for e in enemies:
        mt = mtype(e["monster"])
        moves = reach_cells(g, (e["x"], e["y"]), mt, terr, cost, MOVE, block=hero_cells | prop_cells)
        r = REACH[e["monster"]]
        gap = min(min(abs(hx - mx) + abs(hy - my) for (mx, my) in moves) for (hx, hy) in hero_cells)
        manh = min(abs(h["x"] - e["x"]) + abs(h["y"] - e["y"]) for h in heroes)
        slack = gap - r
        if worst is None or slack < worst[0]:
            worst = (slack, e["monster"], e["x"], e["y"], manh)
        if gap <= r:
            why = " (the original's ambush: the wisps ring the ritual)" if name in AMBUSH else ""
            out.append("  %s %s at %d,%d can reach a hero on its first turn (after its move it is %d away, reach %d)%s" % (
                "~" if name in AMBUSH else "!", e["monster"], e["x"], e["y"], gap, r, why))
    # every hero can walk (unlimited) to a square next to every enemy
    for h in heroes:
        far = reach_cells(g, (h["x"], h["y"]), "foot", terr, cost, 10 ** 6, block=prop_cells)
        for e in enemies:
            near = {(e["x"] + a, e["y"] + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))}
            if not (near & set(far)) and (e["x"], e["y"]) not in far:
                # a flyer hovering over ground no one walks on is fine if a hero can get within 2 (spells, bows)
                ring = {(e["x"] + a, e["y"] + b) for a in range(-2, 3) for b in range(-2, 3) if abs(a) + abs(b) <= 2}
                if not (ring & set(far)):
                    out.append("  ! hero at %d,%d can't get near %s at %d,%d" % (h["x"], h["y"], e["monster"], e["x"], e["y"]))
    head = "%-15s %dx%d  closest enemy: %s at %d,%d, %d squares from a hero; after its first move it is still %d past its reach" % (
        name, W, H, worst[1], worst[2], worst[3], worst[4], worst[0])
    return [head] + out


def encode(g):
    return ["".join(CHAR[t] for t in row) for row in g]


def legend(rows):
    terr = json.load(open(os.path.join(CONTENT, "terrain.json")))
    default = {t["char"]: t["id"] for t in terr if "char" in t}
    inv = {c: t for t, c in CHAR.items()}
    used = sorted({c for r in rows for c in r})
    return {c: inv[c] for c in used if default.get(c) != inv[c]}


OWN_LABEL = {"cliffGround": "Stony", "cliffScrub": "Scrub", "cliffBrush": "Brush", "cliffRock": "Rocks"}


def check_clones(name, g):
    """Every piece drawn for a square (CLONE_OF) has its terrain's kind, land effect and label exactly, or the label
    OWN_LABEL gives it."""
    terr, _ = terrain_defs()
    out = []
    keys = ("kind", "defense", "resilience")
    for tid in sorted({t for row in g for t in row if t in CLONE_OF}):
        a, b = terr[tid], terr[CLONE_OF[tid]]
        label = OWN_LABEL.get(tid, b.get("label"))
        if any(a.get(k) != b.get(k) for k in keys) or a.get("label") != label or len(a.get("animate", [])) != len(b.get("animate", [])):
            out.append("  ! %s is drawn for %s but is not the same terrain" % (tid, CLONE_OF[tid]))
    return out


def write(name, g, heroes, enemies, props):
    """Writes the map's rows and legend only. Everything else in the encounter (the units, their drops, the props,
    the flags) belongs to the content and is left as it is; a unit that no longer matches the original is reported."""
    p = os.path.join(ENC, name + ".json")
    old = json.load(open(p))
    rows = encode(g)
    if old["rows"] == rows and old.get("legend", {}) == legend(rows):
        return
    out = {}
    for k, v in old.items():
        if k == "legend":
            continue
        if k == "rows":
            out["legend"] = legend(rows)
            out["rows"] = rows
        else:
            out[k] = v
    pos = lambda us: sorted((u["x"], u["y"]) for u in us)
    if pos(old["heroStarts"]) != pos(heroes) or pos(old["enemies"]) != pos(enemies) or pos(old.get("props", [])) != pos(props):
        print("  ~ %s: the units in the encounter differ from the original's; left as they are" % name)
    with open(p, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    only_check = "--check" in sys.argv
    for name, fn in MAPS.items():
        g, heroes, enemies, props = fn()
        print("\n".join(check(name, g, heroes, enemies, props) + check_clones(name, g)))
        if not only_check:
            write(name, g, heroes, enemies, props)
