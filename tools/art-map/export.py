"""Exports the approved 24x24 map sprites as data the game's art pack renders.

    python3 -I export.py        # writes content/ishetar/art/sprites/<id>-map.json

Approved (D-105, D-107, D-109, D-110): Lyra (set A), Rooker (set B), Azrael wingless, Azrael winged.
Thump and Vicas are drafts and are not exported.

Each file holds the palette (key -> "#rrggbb") and the 8 frames as 24 keyed rows each, named in
the ENGINE's frame order (src/art/keys.ts MAP_FRAMES: down0, down1, up0, up1, left0, left1, right0, right1).
The artists' scripts use the SF2 sheet order (up, right, left, down; A and B), so the names are mapped here.
'.' is transparent; '#' is the ink key (it has a palette entry). Left frames are the mirrored right frames,
as the scripts build them.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import azrael  # noqa: E402
import lyra  # noqa: E402
import rooker  # noqa: E402

DEST = os.path.normpath(os.path.join(HERE, "..", "..", "content", "ishetar", "art", "sprites"))

ENGINE_ORDER = ["down0", "down1", "up0", "up1", "left0", "left1", "right0", "right1"]
FROM = {
    "down0": "down_a", "down1": "down_b", "up0": "up_a", "up1": "up_b",
    "left0": "left_a", "left1": "left_b", "right0": "right_a", "right1": "right_b",
}


def sprite(art_id, frames, pal, source):
    for k, rows in frames.items():
        assert len(rows) == 24 and all(len(r) == 24 for r in rows), (art_id, k)
    used = {ch for rows in frames.values() for r in rows for ch in r if ch != "."}
    missing = used - set(pal)
    assert not missing, (art_id, missing)
    return {
        "id": art_id,
        "size": 24,
        "source": source,
        "palette": {k: "#%06X" % v for k, v in pal.items()},
        "frames": {name: frames[FROM[name]] for name in ENGINE_ORDER},
    }


def main():
    sprites = [
        sprite("lyra", lyra.build("A"), lyra.palette("A"), "tools/art-map/lyra.py, set A"),
        sprite("rooker", rooker.build("B"), rooker.PAL, "tools/art-map/rooker.py, set B"),
        sprite("azrael", azrael.build(), azrael.PAL, "tools/art-map/azrael.py, wingless"),
        sprite("azrael-winged", azrael.build_winged(), azrael.PAL, "tools/art-map/azrael.py, Wings of Dawn"),
    ]
    os.makedirs(DEST, exist_ok=True)
    for s in sprites:
        path = os.path.join(DEST, "%s-map.json" % s["id"])
        with open(path, "w") as f:
            json.dump(s, f, indent=1)
            f.write("\n")
        print("wrote", path)


if __name__ == "__main__":
    main()
