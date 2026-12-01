"""Exports the tileset as data the game's art pack can render (not wired in yet; a coder does that).

    python3 -I export.py     # writes content/ishetar/art/tiles/<tile>.json and index.json

Each <tile>.json holds the palette (key -> "#RRGGBB", only the keys it uses), its variants (24 keyed
rows each, interchangeable at every seam) and its edge overlays ('.' is transparent). index.json holds
the rules that pick a variant and decide which edges to draw, so the engine and mock.py agree.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import N, PAL  # noqa: E402
import tiles  # noqa: E402

DEST = os.path.normpath(os.path.join(HERE, "..", "..", "content", "ishetar", "art", "tiles"))

INDEX = {
    "size": N,
    "source": "tools/art-tiles (pass 1, original drawing; see tools/art-tiles/README.md)",
    "variantHash": {
        "about": "Pick variant v of a cell (x, y) with n variants. Same in every frame, so water0 variant k animates to water1 variant k.",
        "js": "let h = (x * 374761393 + y * 668265263) >>> 0; h = Math.imul(h ^ (h >>> 13), 1274126177) >>> 0; v = ((h ^ (h >>> 16)) >>> 0) % n;",
    },
    "edges": {
        "about": "After the variant, draw each of the tile's edges whose rule holds, in file order, on top ('.' transparent).",
        "neighbour": "the TILE id (terrain.json 'tile', so waterWalk counts as water0) of the cell on that side: n = (x, y-1), s = (x, y+1), w = (x-1, y), e = (x+1, y)",
        "offMap": "a neighbour off the map counts as the same tile as this cell (map borders get no edges)",
        "when": "draw if the neighbour is in the list",
        "whenNot": "draw if the neighbour is not in the list",
        "andS": "also require the south neighbour to be in the list (the house window)",
        "animated": "an animated cell uses its current frame's tile id for its own art; neighbours are compared by their frame-0 tile id (water0)",
    },
}


def tile_json(tid, d):
    variants = [v.rows() for v in d["variants"]]
    edges = []
    for e in d.get("edges", []):
        out = {"side": e["side"]}
        for k in ("when", "whenNot", "andS"):
            if k in e:
                out[k] = e[k]
        out["rows"] = e["rows"]
        edges.append(out)
    used = {c for rows in variants + [e["rows"] for e in edges] for r in rows for c in r if c != "."}
    for rows in variants:
        assert len(rows) == N and all(len(r) == N for r in rows), tid
        assert "." not in "".join(rows), (tid, "variants are opaque")
        assert len({c for r in rows for c in r}) <= 15, (tid, "15 colours per tile at most")
    for e in edges:
        assert len(e["rows"]) == N and all(len(r) == N for r in e["rows"]), (tid, e["side"])
    return {
        "id": tid,
        "size": N,
        "source": "tools/art-tiles/tiles.py",
        "note": d.get("note", ""),
        "palette": {k: "#%06X" % PAL[k] for k in sorted(used)},
        "variants": variants,
        "edges": edges,
    }


def main():
    S = tiles.build()
    os.makedirs(DEST, exist_ok=True)
    idx = dict(INDEX)
    idx["tiles"] = list(S.keys())
    idx["animate"] = {"water0": ["water0", "water1"], "water1": ["water1", "water0"],
                      "shallows0": ["shallows0", "shallows1"], "shallows1": ["shallows1", "shallows0"],
                      "sea0": ["sea0", "sea1"], "sea1": ["sea1", "sea0"]}
    allk = set()
    for tid, d in S.items():
        j = tile_json(tid, d)
        allk |= set(j["palette"])
        with open(os.path.join(DEST, tid + ".json"), "w") as f:
            json.dump(j, f, indent=1)
            f.write("\n")
    idx["paletteKeys"] = len(allk)
    with open(os.path.join(DEST, "index.json"), "w") as f:
        json.dump(idx, f, indent=1)
        f.write("\n")
    print("wrote %d tiles + index.json to %s (%d palette keys in all)" % (len(S), DEST, len(allk)))
    export_objects()


def export_objects():
    """The town's objects (objects.py) -> content/ishetar/art/tiles/objects/<id>.json, each a whole texture sheet
    (key, width, height, palette, rows; '.' transparent). The art pack registers each under its key (objects.ts)."""
    import objects
    dest = os.path.join(DEST, "objects")
    os.makedirs(dest, exist_ok=True)
    built = objects.build()
    for oid, d in built.items():
        cv = d["canvas"]
        rows = cv.rows()
        assert len(rows) == cv.h and all(len(r) == cv.w for r in rows), oid
        used = sorted({c for r in rows for c in r if c != "."})
        assert len(used) <= 16, (oid, "16 colours per object at most, as the sprites")
        j = {"id": oid, "key": "obj-" + oid, "width": cv.w, "height": cv.h, "source": "tools/art-tiles/objects.py",
             "note": d["note"], "palette": {k: "#%06X" % PAL[k] for k in used}, "rows": rows}
        with open(os.path.join(dest, oid + ".json"), "w") as f:
            json.dump(j, f, indent=1)
            f.write("\n")
    for stale in os.listdir(dest):
        if stale.endswith(".json") and stale[:-5] not in built:
            os.remove(os.path.join(dest, stale))
    print("wrote %d objects to %s" % (len(built), dest))


if __name__ == "__main__":
    main()
