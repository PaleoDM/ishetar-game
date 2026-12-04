"""Exports Chapter 2's condition icons (conditions.py) as data the game's art pack can render.

    python3 -I export.py        # writes content/ishetar/art/sprites/<id>-icon.json

One file per condition id (spored, mending, snared, fear, shielded, uncanny-dodge), each holding the id, the size (8),
the source, the palette (key -> "#rrggbb", only the keys the icon uses; the colours are ICON_PAL's and the master
palette's, read from the game's files) and one frame, "icon": 8 keyed rows. '.' is transparent; 'o' is the ink, as in
icons.ts. Exported, not wired: icons.ts draws its icons itself, so the build wires these in.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import conditions as CI  # noqa: E402

OUT = os.path.join(CI.ROOT, "content", "ishetar", "art", "sprites")


def main():
    pal = CI.palette()
    for cid in CI.ICONS:
        rows = CI.grid(cid)
        data = {
            "id": cid,
            "size": 8,
            "source": "tools/art-icons/conditions.py (first draft, approved by default, D-379: %s)" % CI.NOTES[cid],
            "palette": {k: "#%06X" % v for k, v in CI.used(rows, pal).items()},
            "frames": {"icon": rows},
        }
        path = os.path.join(OUT, "%s-icon.json" % cid)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
            f.write("\n")
        print(os.path.relpath(path, CI.ROOT))


if __name__ == "__main__":
    main()
