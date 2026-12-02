"""Exports the approved 48x64 portraits as data the game's art pack renders (Q-21, D-128).

    python3 -I export.py        # writes content/ishetar/art/sprites/<id>-portrait.json

Nothing is shipped from here any more: all thirteen portraits come from shrink.py, D-205 and D-242 (the old modules in this folder are no longer exported).
Each file holds the palette (key -> "#rrggbb") and three frames of 64 keyed rows of 48 characters:
`neutral`, `talking` (mouth only) and `closed` (eyes only, the blink). Modules are imported read-only;
every character key is used by its module's own `frames()`.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)

# module -> the art id content/ishetar/art/catalog.json uses
SHIPPED = {
    # Empty: all thirteen portraits (the five heroes, Miss Tibbets, Rowena, Sombra, Meris, Vessan, Hrothgar, Quetzi and Vespa) now come
    # straight from the user's paintings through shrink.py (D-205, D-242, 2026-12-01). Their old modules here are no longer exported.
}
DEST = os.path.normpath(os.path.join(HERE, "..", "..", "content", "ishetar", "art", "sprites"))


def main():
    import importlib

    os.makedirs(DEST, exist_ok=True)
    for mod, art_id in SHIPPED.items():
        m = importlib.import_module(mod)
        frames = m.frames()
        for name in ("neutral", "talking", "closed"):
            rows = frames[name]
            assert len(rows) == 64 and all(len(r) == 48 for r in rows), (art_id, name)
        used = {ch for f in frames.values() for r in f for ch in r}
        assert used <= set(m.PAL), (art_id, used - set(m.PAL))
        data = {
            "id": art_id,
            "width": 48,
            "height": 64,
            "source": "tools/art-portrait/%s.py" % mod,
            "palette": {k: "#%06X" % v for k, v in m.PAL.items()},
            "frames": {name: list(frames[name]) for name in ("neutral", "talking", "closed")},
        }
        path = os.path.join(DEST, "%s-portrait.json" % art_id)
        with open(path, "w") as f:
            json.dump(data, f, indent=1)
            f.write("\n")
        print("wrote", os.path.relpath(path, os.path.join(HERE, "..", "..")))


if __name__ == "__main__":
    main()
