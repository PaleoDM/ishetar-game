"""Exports the Red Vale's attack-scene backdrops (redvale_backdrops.py) as data the game's art pack can render.

    python3 -I export.py            # writes content/ishetar/art/sprites/<id>-backdrop.json, every backdrop drawn
    python3 -I export.py <id> ...   # only those

Each file holds the id, the sizes (256 wide; the backdrop 112 tall and its ground strip 48, as backdrops.ts's W, H
and CUT_GROUND_H), the source, the palette (key -> "#rrggbb", only the keys it uses: the Red Vale tiles' own colours)
and two frames as keyed rows: "backdrop" (112 rows) and "ground" (48 rows), stacked in that order in the attack
scene. Every pixel is filled (no '.'). Exported, not wired: backdrops.ts paints its backdrops itself, so the build
wires these in (an addSheet per frame, and a catalog entry per backdrop).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import redvale_backdrops as RB  # noqa: E402

OUT = os.path.join(RB.ROOT, "content", "ishetar", "art", "sprites")


def main(ids):
    for bid in ids:
        bd, gr = RB.BACKDROPS[bid]()
        rows, grows = bd.rows(), gr.rows()
        assert len(rows) == RB.H and len(grows) == RB.GH and all(len(r) == RB.W and "." not in r for r in rows + grows), bid
        keys = RB.colours(bd, gr)
        data = {
            "id": bid,
            "width": RB.W,
            "height": RB.H,
            "groundHeight": RB.GH,
            "source": "tools/art-backdrops/redvale_backdrops.py (first draft, approved by default, D-379: %s)" % RB.NOTES[bid],
            "palette": {k: "#%06X" % RB.PAL[k] for k in keys},
            "frames": {"backdrop": rows, "ground": grows},
        }
        path = os.path.join(OUT, "%s-backdrop.json" % bid)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
            f.write("\n")
        print(os.path.relpath(path, RB.ROOT), "%d colours" % len(keys))


if __name__ == "__main__":
    main(sys.argv[1:] or list(RB.BACKDROPS))
