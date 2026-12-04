"""Exports the tileset as data the game's art pack can render (not wired in yet; a coder does that).

    python3 -I export.py              # writes content/ishetar/art/tiles/<tile>.json and index.json
    python3 -I export.py --wire-ch2   # the same, with Chapter 2's Red Vale tiles folded into the kit (see CH2 below)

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
    wire = "--wire-ch2" in sys.argv[1:]
    S = tiles.build()
    ch2 = ch2_tiles()
    os.makedirs(DEST, exist_ok=True)
    idx = dict(INDEX)
    idx["tiles"] = list(S.keys())
    idx["animate"] = {"water0": ["water0", "water1"], "water1": ["water1", "water0"],
                      "shallows0": ["shallows0", "shallows1"], "shallows1": ["shallows1", "shallows0"],
                      "sea0": ["sea0", "sea1"], "sea1": ["sea1", "sea0"]}
    allk = set()
    for tid, d in S.items():
        j = tile_json(tid, d)
        if wire and tid == "path":  # the vale's olive lip on the path, after its own edges (redvale.py, the Hollow)
            j["edges"] = j["edges"] + ch2_path_edges()
            # the lip's own colours (redvale.json palette: olive '/', ',', "'"), under the keys its rows use
            j["palette"] = {**j["palette"], **{k: v for k, v in VALE_LIP_PALETTE.items() if any(k in r for e in j["edges"] for r in e["rows"])}}
        allk |= set(j["palette"])
        with open(os.path.join(DEST, tid + ".json"), "w") as f:
            json.dump(j, f, indent=1)
            f.write("\n")
    for tid, j in ch2.items():
        with open(os.path.join(DEST, tid + ".json"), "w") as f:
            json.dump(j, f, indent=1)
            f.write("\n")
    anim = {}
    for a, b in CH2_ANIMATE:
        anim[a], anim[b] = [a, b], [b, a]
    if wire:
        idx["tiles"] += list(ch2)
        idx["animate"].update(anim)
        allk |= {k for j in ch2.values() for k in j["palette"]}
    else:
        idx["chapter2"] = {"about": CH2_ABOUT, "tiles": list(ch2), "animate": anim}
    idx["paletteKeys"] = len(allk)
    with open(os.path.join(DEST, "index.json"), "w") as f:
        json.dump(idx, f, indent=1)
        f.write("\n")
    check_edge_names(set(S) | set(ch2), {**{t: tile_json(t, d) for t, d in S.items()}, **ch2})
    print("wrote %d tiles + index.json to %s (%d palette keys in all)" % (len(S), DEST, len(allk)))
    print("wrote %d Chapter 2 tiles beside them, %s" % (len(ch2), "in the kit (--wire-ch2)" if wire
                                                           else "not in the kit's list (index.json chapter2)"))
    export_objects()
    export_ch2_sprites()


# ================================================================ Chapter 2: the Red Vale (approved drafts)
# The approved drafts, exported as they were approved: the drafts' own JSON (written by the redvale*.py scripts the
# user reviewed), checked and copied, with only `source` changed. Every tile keeps its own palette, as Chapter 1's do.
# Until the build wires them, index.json lists them under `chapter2`, not `tiles`, so the kit (tiles.ts reads `tiles`)
# and its tests are unchanged. Wiring: run this with --wire-ch2 (they join `tiles` and `animate`, and the path gets
# the vale's olive lip), with their ids in keys.ts TILE_INDEX and catalog.json, and their terrain in terrain.json
# (the proposed entries: drafts/redvale/redvale.json `terrain`, and each map's `newTerrain`).
RV = os.path.join(HERE, "drafts", "redvale")
CH2_TILES = [  # (draft path under drafts/redvale/, the approval)
    *[(t + ".json", "D-292") for t in ("valeGrass", "valeWeeds", "valeScrub", "valeForest", "valeRidge", "deadTree",
                                        "rustBog0", "rustBog1", "rustBogGear0", "rustBogGear1", "bogFord")],
    *[("places/village%s.json" % c, "D-292") for c in ("NW", "NE", "SW", "SE")],
    *[("battle/helm-faced-pool-tiles/%s.json" % t, "D-322") for t in ("stillPool0", "stillPool1")],
    *[("battle/braided-spear-tiles/%s.json" % t, "D-322") for t in (
        "rustStreak", "rustStreakNE", "rustStreakSW", "fieldShield", "fieldSword", "warBannerTop", "warBanner",
        "valeRock")],
    *[("battle/breached-hollow-tiles/%s.json" % t, "D-331") for t in (
        "hollowTorch0", "hollowTorch1", "farmGableNW", "farmGableNE", "farmGableSW", "farmGableSE", "farmWall",
        "farmRubble", "farmFence")],
    *[("battle/kareth-varn-tiles/%s.json" % t, "D-339") for t in ("pikeMound", "fieldLances")],
]
CH2_ANIMATE = [("rustBog0", "rustBog1"), ("rustBogGear0", "rustBogGear1"), ("stillPool0", "stillPool1"),
               ("hollowTorch0", "hollowTorch1")]
CH2_ABOUT = ("Chapter 2's Red Vale tiles (approved: D-292, D-322, D-331, D-339), exported beside Chapter 1's but not "
             "in `tiles` yet, so the kit is unchanged until they are wired. Wiring: tools/art-tiles/export.py "
             "--wire-ch2 moves them into `tiles` and `animate` and appends the vale's olive lip to path.json's edges; "
             "then their ids go into keys.ts TILE_INDEX and catalog.json tiles, and their terrain into terrain.json "
             "(proposed in tools/art-tiles/drafts/redvale/redvale.json and each map's newTerrain).")
# The objects: the four overworld places (D-292; Kareth's tall 24x32 version), Pinto's wagon (D-344), Melora's shrine
# (version A, the cradle: D-333) and the village's pieces (D-357), as town objects (tiles/objects/<id>.json, key
# obj-<id>, drawn anchored bottom-centre on their square). Their ids are the ones the layout drafts name.
CH2_OBJECTS = [
    *[("places/%s.json" % o, "D-292") for o in ("helm-faced-pool", "braided-spear", "breached-hollow", "kareth-pike")],
    ("objects/pinto-wagon-object.json", "D-344"),
    ("objects/melora-shrine-cradle-object.json", "D-333"),
    *[("village/objects/%s-object.json" % o, "D-357") for o in (
        "hut-sprigg", "hut-truffle", "hut-toad", "hut-dome-a", "hut-dome-b", "cap-tall", "cap-low", "toadstool-a",
        "toadstool-b", "toadstool-c", "compost-pit", "stall-a", "stall-b", "fungal-horn", "anvil-vegepygmy")],
]


def approved_source(src, d):
    for tail in (" (draft, not in the kit)", " (draft, not wired)"):
        src = src.replace(tail, "")
    return "%s (approved, %s)" % (src, d)


def ch2_tiles():
    out = {}
    for rel, d in CH2_TILES:
        j = json.load(open(os.path.join(RV, rel)))
        tid = j["id"]
        assert tid == os.path.basename(rel)[:-5], rel
        assert j["size"] == N and len(j["variants"]) >= 1, tid
        for rows in j["variants"]:
            assert len(rows) == N and all(len(r) == N for r in rows), tid
            assert "." not in "".join(rows), (tid, "variants are opaque")
            assert len({c for r in rows for c in r}) <= 15, (tid, "15 colours per tile at most")
        for e in j["edges"]:
            assert len(e["rows"]) == N and all(len(r) == N for r in e["rows"]), (tid, e["side"])
        used = {c for rows in j["variants"] + [e["rows"] for e in j["edges"]] for r in rows for c in r if c != "."}
        assert used <= set(j["palette"]), (tid, used - set(j["palette"]))
        out[tid] = {"id": tid, "size": N, "source": approved_source(j["source"], d), "note": j.get("note", ""),
                    "palette": j["palette"], "variants": j["variants"], "edges": j["edges"]}
    return out


VALE_LIP_PALETTE = {"/": "#686028", ",": "#8A7E34", "'": "#ACA04C"}  # redvale.json -> palette, the three the path's lip rows use


def ch2_path_edges():
    """The vale's olive lip on the path, as the approved maps draw it (redvale.kit_with_drafts and the Hollow's kit):
    redvale.PATH_EDGES (toward the vale's ground) and the Hollow's (toward its rocks, torches and ruins). Same art per
    side, so one edge a side, keyed on both lists."""
    import redvale as rv
    import redvale_hollow as rh
    out = []
    for a, b in zip(rv.PATH_EDGES, rh.PATH_EDGES):
        assert a["side"] == b["side"] and a["rows"] == b["rows"], a["side"]
        out.append({"side": a["side"], "when": list(dict.fromkeys(a["when"] + b["when"])), "rows": a["rows"]})
    return out


def check_edge_names(ids, kit):
    """tiles.test.ts: every tile an edge rule names is in the kit (here, Chapter 1's and Chapter 2's together)."""
    for tid, j in kit.items():
        for e in j["edges"]:
            for n in e.get("when", []) + e.get("whenNot", []) + e.get("andS", []):
                assert n in ids, (tid, "edge names", n)
    for e in ch2_path_edges():
        assert set(e["when"]) <= ids, set(e["when"]) - ids


def town_object(j, d):
    """A draft object as a town object (objects.ts: id, key, width, height, palette, rows). A two-cell piece (48 px
    wide) goes on a 72 px sheet with its first cell clear, as the boat and the cave mouth, so the game's bottom-centre
    anchor on the entity's square puts it over that square and the next (the village draft does the same)."""
    oid = j["id"]
    if "width" in j:
        w, h, rows = j["width"], j["height"], j["rows"]
    else:
        (w, h), rows = j["size"], j["rows"]
    assert len(rows) == h and all(len(r) == w for r in rows), oid
    if w == 48:
        rows, w = ["." * 24 + r for r in rows], 72
    used = {c for r in rows for c in r if c != "."}
    assert used <= set(j["palette"]), (oid, used - set(j["palette"]))
    assert len(used) <= 16, (oid, "16 colours per object at most, as the sprites")
    return {"id": oid, "key": "obj-" + oid, "width": w, "height": h, "source": approved_source(j["source"], d),
            "note": j.get("note", ""), "palette": {k: v for k, v in j["palette"].items() if k in used}, "rows": rows}


def ch2_objects():
    out = {}
    for rel, d in CH2_OBJECTS:
        o = town_object(json.load(open(os.path.join(RV, rel))), d)
        out[o["id"]] = o
    return out


def export_ch2_sprites():
    """Kareth Varn on his pike (D-339, pass 2's three-squares-tall sprite): 72x72, three frames (the crows), anchored
    bottom-centre on the pike's square. Not a town object (those have one frame): sprites/kareth-varn-pike-object.json
    keeps the draft's shape (size, palette, frames)."""
    j = json.load(open(os.path.join(RV, "battle", "kareth-varn-pike.json")))
    w, h = j["size"]
    for rows in j["frames"]:
        assert len(rows) == h and all(len(r) == w for r in rows)
    out = {"id": "kareth-varn-pike", "size": [w, h], "source": approved_source(j["source"], "D-339"),
           "note": j.get("note", ""), "palette": j["palette"], "frames": j["frames"]}
    dest = os.path.normpath(os.path.join(DEST, "..", "sprites"))
    path = os.path.join(dest, "kareth-varn-pike-object.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print("wrote", path)


def export_objects():
    """The town's objects (objects.py) -> content/ishetar/art/tiles/objects/<id>.json, each a whole texture sheet
    (key, width, height, palette, rows; '.' transparent). The art pack registers each under its key (objects.ts)."""
    import objects
    dest = os.path.join(DEST, "objects")
    os.makedirs(dest, exist_ok=True)
    built = objects.build()
    ch2 = ch2_objects()
    for oid, j in ch2.items():
        assert oid not in built, (oid, "a Chapter 2 object id is taken")
        with open(os.path.join(dest, oid + ".json"), "w") as f:
            json.dump(j, f, indent=1)
            f.write("\n")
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
        if stale.endswith(".json") and stale[:-5] not in built and stale[:-5] not in ch2:
            os.remove(os.path.join(dest, stale))
    print("wrote %d objects and %d Chapter 2 objects to %s" % (len(built), len(ch2), dest))


if __name__ == "__main__":
    main()
