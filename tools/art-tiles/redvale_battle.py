"""Chapter 2's first fight, a generic Red Vale ambush (DRAFT, not wired into the game), pass 1, for the user's review.

    python3 -I redvale_battle.py     # writes drafts/redvale/battle/red-vale-ambush.json and
                                     # .snaps/art/battle/red-vale-ambush-pass1.png, and prints the checks

A warm-up ambush on the way from the vegepygmy village to Kareth's pike: generic vale ground, no landmark and no
story element. 22 x 18 (Chapter 1's maps run 16 x 18 to 24 x 16 and 21 x 26). The party, six with the first guest,
starts on the path at the south edge, walking north to a ford over a channel of the rust bog; six numbered enemy
squares wait to the north in cover (scrub, dead trees, the foot of the ridge, across the ford). Pass 1a, the user's
calls on pass 1: the heroes at the bottom and the enemies at the top, and a sixth hero start (H6) for the guest. No monsters are drawn: which enemies fight here is
the user's call. The bog's kind is undecided, so the map works either way: the channel has two fords.

The tiles are the approved Red Vale set as drawn (redvale.py), with no battle copies: they are already drawn at the
battle's 24 px, and Chapter 1's own maps use the overland ridge, path and pines as they are; cliffGround and its kin
exist only to match the shrine's painting, and this map has none. Its checks are battlemaps.py's own (check()), run
against these markers with the draft terrain added: everyone on ground they can enter, every hero can reach every
enemy, and which squares reach a hero on turn 1 (allowed here: it is an ambush, as the maple fight is).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import N, to_image  # noqa: E402
import redvale as rv  # noqa: E402
import battlemaps as bm  # noqa: E402  (its checks only; nothing here writes content/)

NAME = "red-vale-ambush"
OUT_JSON = os.path.join(rv.DRAFTS, "battle", NAME + ".json")
OUT_PNG = os.path.join(rv.ROOT, ".snaps", "art", "battle", NAME + "-pass1.png")
LEGEND = {".": "valeGrass", ",": "valeWeeds", "s": "valeScrub", "D": "deadTree", "G": "valeRidge", "~": "rustBog",
          "g": "rustBogGear", "x": "bogFord", "=": "path"}
ROWS = [
    "GGGGG......=....s..,..",
    "GGGGG.,..,.=......D...",
    "GGGGG...s.==...s......",
    "GGG.....s.=...D.D..,..",
    "...~~~~~~.=...........",
    "~~~~~~~~~~x~~~~.......",
    "~~~......~x~~~~~~~x~~~",
    "..........=....~~~x~~~",
    ".D...,....=..,......~~",
    "......D...=........~~~",
    "....s.....=....D......",
    "..,......==.........s.",
    ".....s...=......s.....",
    "GG.....,.=.....~~~~...",
    "GGG..D...=....~~g~~...",
    "GGG......=.s...~~~....",
    "GG...,...=.......,D...",
    "G........=...s........",
]
# the party, six with the first guest (H6), on and beside the path at the south edge (the user's call on pass 1);
# the enemy squares, numbered, in cover north of them (no monsters: the user's call)
HEROES = [(9, 16), (8, 16), (10, 16), (9, 17), (8, 17), (10, 17)]
ENEMIES = [(8, 3), (15, 2), (3, 3), (5, 1), (15, 9), (6, 8)]
WHERE = ["in scrub across the ford", "in scrub by a dead tree, north-east", "at the foot of the ridge, north-west",
         "at the foot of the ridge, by the path's north end", "by a dead tree on the near bank, east",
         "by a dead tree on the near bank, west"]


def grid():
    assert len(ROWS) == 18 and all(len(r) == 22 for r in ROWS), [len(r) for r in ROWS]
    return [[LEGEND[c] for c in r] for r in ROWS]


def checks(bog_kind, reach=1):
    """battlemaps.check() on this map, with the draft terrain (the bog as bog_kind) and each marker as a foot unit of
    melee reach 1 (the stand-in until the user picks the enemies)."""
    terr, cost = bm.terrain_defs()
    terr = dict(terr)
    for t in rv.TERRAIN:
        terr[t["id"]] = dict(t, kind=bog_kind) if t["id"] in ("rustBog", "rustBogGear") else t
    saved = (bm.terrain_defs, bm.mtype, dict(bm.REACH), set(bm.AMBUSH))
    bm.terrain_defs = lambda: (terr, cost)
    bm.mtype = lambda monster: "foot"
    bm.REACH["marker"] = reach
    bm.AMBUSH.add(NAME)
    try:
        heroes = [{"x": x, "y": y} for (x, y) in HEROES]
        enemies = [{"x": x, "y": y, "monster": "marker"} for (x, y) in ENEMIES]
        out = bm.check(NAME, grid(), heroes, enemies, [])
    finally:
        bm.terrain_defs, bm.mtype = saved[0], saved[1]
        bm.REACH.clear(), bm.REACH.update(saved[2])
        bm.AMBUSH.clear(), bm.AMBUSH.update(saved[3])
    import re
    num = {(x, y): i + 1 for i, (x, y) in enumerate(ENEMIES)}
    return [re.sub(r"marker at (\d+),(\d+)", lambda m: "enemy %d at %s,%s" % (num[(int(m[1]), int(m[2]))], m[1], m[2]),
                   line).replace(" (the original's ambush: the wisps ring the ritual)", " (allowed: an ambush)")
            for line in out]


def write_json():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    j = {"id": NAME, "status": "DRAFT, not loaded by the game: the map, the hero starts and numbered enemy squares only "
                               "(no monsters, no backdrop yet). tools/art-tiles/redvale_battle.py writes it",
         "ambush": True, "legend": LEGEND, "rows": ROWS,
         "heroStarts": [{"x": x, "y": y} for (x, y) in HEROES],
         "enemyMarkers": [{"n": i + 1, "x": x, "y": y, "where": w} for i, ((x, y), w) in enumerate(zip(ENEMIES, WHERE))]}
    with open(OUT_JSON, "w") as f:
        f.write("{\n")
        for k in ("id", "status", "ambush", "legend"):
            f.write(' %s: %s,\n' % (json.dumps(k), json.dumps(j[k])))
        f.write(' "rows": [\n' + ",\n".join("  " + json.dumps(r) for r in ROWS) + "\n ],\n")
        f.write(' "heroStarts": [' + ", ".join(json.dumps(h) for h in j["heroStarts"]) + "],\n")
        f.write(' "enemyMarkers": [\n' + ",\n".join("  " + json.dumps(e) for e in j["enemyMarkers"]) + "\n ]\n}\n")
    json.load(open(OUT_JSON))
    return OUT_JSON


def render_map():
    from PIL import Image
    kit = rv.kit_with_drafts(rv.build())
    g = [[rv.TILE_OF[t] for t in row] for row in grid()]
    im = Image.new("RGBA", (22 * N, 18 * N), rv.BG + (255,))
    for y in range(18):
        for x in range(22):
            im.paste(to_image(rv.compose(kit, g, x, y, 0).rows(), rv.VPAL), (x * N, y * N))
    return im


def sheet(reach_lines):
    from PIL import Image, ImageDraw, ImageFont
    k = 2
    base = render_map()
    big = base.resize((base.width * k, base.height * k), Image.NEAREST)
    cell = N * k
    # the numbered-grid copy: a faint grid, column and row numbers, the hero starts (H) and the enemy squares (1..6)
    marked = big.copy()
    over = Image.new("RGBA", big.size, (0, 0, 0, 0))
    o = ImageDraw.Draw(over)
    for i in range(1, 22):
        o.line((i * cell, 0, i * cell, big.height), fill=(255, 255, 255, 56))
    for i in range(1, 18):
        o.line((0, i * cell, big.width, i * cell), fill=(255, 255, 255, 56))
    font = ImageFont.load_default(size=20)
    small = ImageFont.load_default(size=14)
    for n, (x, y) in enumerate(HEROES, 1):
        box = (x * cell + 6, y * cell + 6, (x + 1) * cell - 6, (y + 1) * cell - 6)
        o.rectangle(box, fill=(40, 110, 220, 150), outline=(170, 210, 255, 255), width=2)
        o.text(((x + 0.5) * cell, (y + 0.5) * cell), "H%d" % n, fill=(255, 255, 255, 255), font=font, anchor="mm")
    for n, (x, y) in enumerate(ENEMIES, 1):
        box = (x * cell + 6, y * cell + 6, (x + 1) * cell - 6, (y + 1) * cell - 6)
        o.rectangle(box, fill=(200, 40, 40, 150), outline=(255, 190, 170, 255), width=2)
        o.text(((x + 0.5) * cell, (y + 0.5) * cell), str(n), fill=(255, 255, 255, 255), font=font, anchor="mm")
    marked.alpha_composite(over)
    m, top, pad = 34, 40, 16
    W = pad + big.width + pad + m + big.width + m + pad
    H = top + m + big.height + m + 20 + 16 * (len(reach_lines) + 2) + pad
    c = Image.new("RGBA", (W, H), rv.BG + (255,))
    d = ImageDraw.Draw(c)
    white, grey = (230, 230, 230, 255), (175, 175, 185, 255)
    d.text((pad, 6), "Chapter 2, fight 1: a generic Red Vale ambush (DRAFT, not wired), 22x18 in the approved vale "
                     "tiles, 2x, bog frame 0. No monsters drawn.", fill=white, font=small)
    d.text((pad, 22), "left: the map. right: columns and rows from 0, hero starts H1-H6 on the path at the south edge, enemy squares "
                      "1-6 in cover to the north.", fill=grey, font=small)
    c.paste(big, (pad, top + m))
    x0, y0 = pad + big.width + pad + m, top + m
    c.paste(marked, (x0, y0))
    for i in range(22):
        cx = x0 + i * cell + cell // 2
        d.text((cx, y0 - 6), str(i), fill=white, font=small, anchor="ms")
        d.text((cx, y0 + big.height + 6), str(i), fill=white, font=small, anchor="mt")
    for i in range(18):
        cy = y0 + i * cell + cell // 2
        d.text((x0 - 6, cy), str(i), fill=white, font=small, anchor="rm")
        d.text((x0 + big.width + 6, cy), str(i), fill=white, font=small, anchor="lm")
    ty = top + m + big.height + m
    for i, line in enumerate(reach_lines):
        d.text((pad, ty + 16 * i), line, fill=grey, font=small)
    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
    c.save(OUT_PNG)
    return OUT_PNG


if __name__ == "__main__":
    lines = []
    for kind in ("water", "rough"):
        for reach in (1, 3):
            lines.append("checks with the bog as %s, each square a foot unit, move 6, %s reach %d:" % (
                kind, "melee" if reach == 1 else "ranged", reach))
            res = checks(kind, reach)
            lines += res + ([] if len(res) > 1 else ["  no enemy square reaches a hero on turn 1"])
    print("\n".join(lines))
    print("wrote", write_json())
    print("wrote", sheet(lines))
