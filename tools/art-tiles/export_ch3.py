"""Exports Chapter 3's approved tiles into the game (Chapter 3 piece 4; the Chapter 2 way, export.py --wire-ch2).

    python3 -I export_ch3.py

Reads the approved drafts under drafts/ch3/ (the coast road, the four Lily maps with their objects, the Gothic set, the
dungeon's two rooms) and writes, changing none of the drawings:
  - content/ishetar/art/tiles/<tile>.json for every tile the maps use (the drafts' own JSON, with `source` marked),
    and the new ids in tiles/index.json (`tiles` and `animate`);
  - content/ishetar/art/keys.ts TILE_INDEX and catalog.json `tiles` (the next free indices);
  - content/ishetar/terrain.json: each map's `newTerrain` (a copy of its cloneOf's kind and cover, under the new id);
  - content/ishetar/maps/<id>.json for the seven maps (tools/art-tiles/ch3_maps.py builds them from the same drafts).
Re-running it is safe: it only adds what is missing and rewrites the tiles it owns.

The Gothic set (D-499) replaces the approved art: the coast road's Lily icon becomes crLilyGNW..GSE, and Inside Manor's
front wall takes mnWindowOutG on row 16 and mnDoorWG/mnDoorEG at the front door (11-12,16); the back door keeps mnDoorW/E.
"""
import glob
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
D = os.path.join(HERE, "drafts", "ch3")
ART = os.path.join(ROOT, "content", "ishetar", "art")
TILES = os.path.join(ART, "tiles")

TILE_DIRS = ["coast/tiles", "dungeon/tiles", "lily/outdoor", "lily/indoor", "lily/courtyard", "lily/objects", "gothic-try"]
MAPS = {  # game map id -> (draft path, the approval that covers it)
    "coast-road": ("coast/coast-road", "D-416, D-417, D-448"),
    "dungeon-room-1": ("dungeon/room1", "D-421"),
    "dungeon-room-2": ("dungeon/room2", "D-421"),
    "lily-courtyard": ("lily/pass2/courtyard", "D-420, D-448, D-488"),
    "lily-inside-manor": ("lily/pass2/inside-manor", "D-419, D-448, D-489, D-499"),
    "lily-left-outside": ("lily/pass2/left-outside", "D-418, D-448, D-488, D-491"),
    "lily-right-outside": ("lily/pass2/right-outside", "D-418, D-448, D-488"),
}
GOTHIC_COAST = {"crLilyNW": "crLilyGNW", "crLilyN": "crLilyGN", "crLilyNE": "crLilyGNE",
                "crLilySW": "crLilyGSW", "crLilyS": "crLilyGS", "crLilySE": "crLilyGSE"}
# the doors' frames: shut, ajar, half, open (D-491); the animation's tile ids in order
DOOR_FRAMES = [["tmDoor%d" % i, "tmDoorAjar%d" % i, "tmDoorHalf%d" % i, "tmDoorOpen%d" % i] for i in range(4)]


def load(path):
    with open(path) as f:
        return json.load(f)


def dump(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")


def draft_tiles():
    out = {}
    for d in TILE_DIRS:
        for f in sorted(glob.glob(os.path.join(D, d, "*.json"))):
            n = os.path.basename(f)[:-5]
            if n.startswith("_") or "." in n:
                continue
            assert n not in out, n
            out[n] = load(f)
    return out


def gothic_manor(draft):
    """Inside Manor with the Gothic front: new legend characters for the front wall's six windows (row 16) and the front
    door's two squares (11-12,16); every other square, and the back door, as approved."""
    legend, rows = dict(draft["legend"]), [list(r) for r in draft["rows"]]
    inv = {v: k for k, v in legend.items()}
    swaps = {}
    for x in range(len(rows[16])):
        ch = rows[16][x]
        tid = legend[ch]
        if tid == "mnWindowOut":
            swaps[(x, 16)] = "mnWindowOutG"
        elif x in (11, 12) and tid in ("mnDoorW", "mnDoorE"):
            swaps[(x, 16)] = tid + "G"
    assert sum(1 for v in swaps.values() if v == "mnWindowOutG") == 6, swaps
    assert {v for v in swaps.values()} >= {"mnDoorWG", "mnDoorEG"}, swaps
    free = (c for c in "ΓΔΘΛΞΠΣΦΨΩ" if c not in legend)
    for tid in ("mnWindowOutG", "mnDoorWG", "mnDoorEG"):
        ch = next(free)
        legend[ch] = tid
        inv[tid] = ch
    for (x, y), tid in swaps.items():
        rows[y][x] = inv[tid]
    return legend, ["".join(r) for r in rows]


def gothic_coast(draft):
    legend = dict(draft["legend"])
    n = 0
    for ch, tid in legend.items():
        if tid in GOTHIC_COAST:
            legend[ch] = GOTHIC_COAST[tid]
            n += 1
    assert n == 6, n
    return legend


def collect():
    """Every map, ready to write: id -> dict(legend, rows, newTerrain, animate, size, draft)."""
    maps = {}
    for mid, (path, _) in MAPS.items():
        d = load(os.path.join(D, path + ".json"))
        legend, rows = d["legend"], d["rows"]
        terrain = {t["id"]: dict(t) for t in d["newTerrain"]}
        if mid == "coast-road":
            legend = gothic_coast(d)
            for old, new in GOTHIC_COAST.items():
                terrain[new] = {**terrain[old], "id": new, "tile": new}
        if mid == "lily-inside-manor":
            legend, rows = gothic_manor(d)
            for old in ("mnWindowOut", "mnDoorW", "mnDoorE"):
                terrain[old + "G"] = {**terrain[old], "id": old + "G", "tile": old + "G"}
        maps[mid] = {"legend": legend, "rows": rows, "newTerrain": terrain, "animate": d.get("animate", {}),
                     "size": d["size"], "draft": d}
    return maps


def tiles_wanted(maps, kit):
    want = set()
    for m in maps.values():
        used = {m["legend"][c] for r in m["rows"] for c in r}
        for tid in used:
            t = m["newTerrain"].get(tid)
            if t:
                want.add(t["tile"])
        for frames in m["animate"].values():
            want.update(frames)
        for t in m["draft"].get("templeOpens", []):
            want.add(t["terrain"])
    for frames in DOOR_FRAMES:
        want.update(frames)
    # edge rules may name other tiles; the kit needs every one of them (tiles.test.ts)
    todo = list(want)
    while todo:
        tid = todo.pop()
        for e in kit[tid].get("edges", []):
            for k in ("when", "whenNot"):
                for n in e.get(k, []):
                    if n in kit and n not in want:
                        want.add(n)
                        todo.append(n)
    return sorted(want)


def write_tiles(want, kit, index):
    new = []
    for tid in want:
        j = dict(kit[tid])
        for rows in j["variants"]:
            assert len(rows) == 24 and all(len(r) == 24 for r in rows), tid
            assert "." not in "".join(rows), (tid, "variants are opaque")
            assert len({c for r in rows for c in r}) <= 15, (tid, "15 colours per tile at most")
        used = {c for rows in j["variants"] + [e["rows"] for e in j["edges"]] for r in rows for c in r if c != "."}
        assert used <= set(j["palette"]), (tid, used - set(j["palette"]))
        src = re.sub(r" \((?:Chapter 3 )?(?:draft|a Gothic try)[^)]*\)", "", j.get("source", ""))
        j["source"] = "%s (approved, Chapter 3: D-448, D-486, D-488, D-491, D-499)" % src.strip()
        dump(os.path.join(TILES, tid + ".json"), {"id": tid, "size": 24, "source": j["source"], "note": j.get("note", ""),
                                                  "palette": j["palette"], "variants": j["variants"], "edges": j["edges"]})
        if tid not in index["tiles"]:
            index["tiles"].append(tid)
            new.append(tid)
    return new


def write_index(index, maps):
    anim = index["animate"]
    for m in maps.values():
        for frames in m["animate"].values():
            for a, b in zip(frames, frames[1:] + frames[:1]):
                anim[a] = [a, b]
    # the doors swing through their frames as a story beat, not a tile animation: nothing to add
    allk = set()
    for tid in index["tiles"]:
        allk |= set(load(os.path.join(TILES, tid + ".json"))["palette"])
    index["paletteKeys"] = len(allk)
    dump(os.path.join(TILES, "index.json"), index)


def write_keys(new):
    path = os.path.join(ART, "keys.ts")
    s = open(path).read()
    have = set(re.findall(r"^  (\w+): \d+,$", s, re.M))
    nxt = max(int(n) for n in re.findall(r"^  \w+: (\d+),$", s, re.M)) + 1
    lines = []
    for tid in new:
        if tid in have:
            continue
        lines.append("  %s: %d," % (tid, nxt))
        nxt += 1
    if lines:
        head = "  // Chapter 3's tiles (tools/art-tiles/export_ch3.py; D-416 to D-421, D-448, D-486 to D-499): the coast road, the Restful Lily and the dungeon\n"
        s = s.replace("} as const;\nexport type TileName", head + "\n".join(lines) + "\n} as const;\nexport type TileName", 1)
        open(path, "w").write(s)
    return len(lines)


def write_catalog():
    path = os.path.join(ART, "catalog.json")
    cat = load(path)
    s = open(os.path.join(ART, "keys.ts")).read()
    block = s[s.index("export const TILE_INDEX"):s.index("export type TileName")]
    for n, i in re.findall(r"^  (\w+): (\d+),$", block, re.M):
        cat["tiles"].setdefault(n, int(i))
    with open(path) as f:
        raw = f.read()
    indent = 2 if raw.startswith("{\n  ") else 1
    with open(path, "w") as f:
        json.dump(cat, f, indent=indent, ensure_ascii=False)
        f.write("\n")


def write_terrain(maps):
    path = os.path.join(ROOT, "content", "ishetar", "terrain.json")
    terrain = load(path)
    have = {t["id"] for t in terrain}
    base = {t["id"]: t for t in terrain}
    added = 0
    for m in maps.values():
        anim = {}
        for tid, frames in m["animate"].items():
            anim[tid] = [frames[0], frames[0], frames[1], frames[1]]
        used = {m["legend"][c] for r in m["rows"] for c in r} | {t["terrain"] for t in m["draft"].get("templeOpens", [])}
        if m["draft"].get("templeOpens"):  # the doors' in-between frames (D-491), swapped in by the story
            used |= {f for frames in DOOR_FRAMES for f in frames[1:]}
            for frames in DOOR_FRAMES:
                for f in frames[1:]:
                    m["newTerrain"].setdefault(f, {**m["newTerrain"]["tmDoor0"], "id": f, "tile": f})
        for tid, t in m["newTerrain"].items():
            if tid in have or tid not in used:
                continue
            src = base[t["cloneOf"]]
            e = {"id": tid, "kind": t["kind"]}
            for k in ("cover", "defense", "resilience"):
                if k in src:
                    e[k] = src[k]
            e["tile"] = t["tile"]
            if tid in anim:
                e["animate"] = anim[tid]
            terrain.append(e)
            have.add(tid)
            added += 1
    dump_terrain(path, terrain)
    return added


def dump_terrain(path, terrain):
    raw = open(path).read()
    # keep the file's own layout (one terrain per line when it has them)
    if raw.lstrip().startswith("[\n  {") and '\n  {"id"' not in raw:
        dump(path, terrain)
        return
    with open(path, "w") as f:
        f.write("[\n" + ",\n".join("  " + json.dumps(t, ensure_ascii=False) for t in terrain) + "\n]\n")


def main():
    kit = draft_tiles()
    maps = collect()
    want = tiles_wanted(maps, kit)
    index = load(os.path.join(TILES, "index.json"))
    new = write_tiles(want, kit, index)
    write_index(index, maps)
    added_keys = write_keys(new)
    write_catalog()
    added_terrain = write_terrain(maps)
    print("tiles exported %d (%d new in the kit), %d new TILE_INDEX keys, %d new terrain entries"
          % (len(want), len(new), added_keys, added_terrain))
    return maps


if __name__ == "__main__":
    main()
