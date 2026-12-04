"""Exports Chapter 2's new ability effects (ch2_fx.py) as data the game's art pack can render.

    python3 -I export.py            # writes content/ishetar/art/sprites/<id>-fx.json for every effect, and
                                    # content/ishetar/art/sprites/spirit-guardians-overlay.json
    python3 -I export.py <id> ...   # only those effects (and the overlay with spirit-guardians)

An effect's file holds the id, the size (its frames are square: 32 or 48, as fx.ts's FX_SIZE), the source, the
palette (key -> "#rrggbb", only the keys it uses: master palette colours) and four frames, "0" to "3", as keyed rows
('.' transparent), played in order over the target as fx.ts's sheets are. The overlay's file is the same with size
24 (one battle-map tile) and two frames, "0" and "1": the zone draws the first. Exported, not wired: fx.ts and
overlays.ts draw their own, so the build wires these in (an fx catalog entry per effect, the ability's "fx", and
the spirit-guardians zone's overlay).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ch2_fx as FX  # noqa: E402

OUT = os.path.join(FX.ROOT, "content", "ishetar", "art", "sprites")


def write(name, eid, size, pal, frames, note):
    keys = sorted({k for f in frames for r in f for k in r} - {"."})
    assert all(len(f) == size and all(len(r) == size for r in f) for f in frames), eid
    data = {
        "id": eid,
        "size": size,
        "source": "tools/art-fx/ch2_fx.py (first draft, approved by default, D-379: %s)" % note,
        "palette": {k: "#%06X" % FX.C[pal[k]] for k in keys},
        "frames": {str(i): f for i, f in enumerate(frames)},
    }
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
        fh.write("\n")
    print(os.path.relpath(path, FX.ROOT), "%d px, %d frames, %d colours" % (size, len(frames), len(keys)))


def main(ids):
    for eid in ids:
        size, pal, frames = FX.EFFECTS[eid]()
        write("%s-fx.json" % eid, eid, size, pal, frames, FX.NOTES[eid])
        if eid in FX.OVERLAYS:
            size, pal, frames = FX.OVERLAYS[eid]()
            write("%s-overlay.json" % eid, eid, size, pal, frames, FX.NOTES[eid + " overlay"])


if __name__ == "__main__":
    main(sys.argv[1:] or list(FX.EFFECTS))
