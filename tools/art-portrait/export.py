"""Exports the approved 48x64 portraits as data the game's art pack renders (Q-21, D-128).

    python3 -I export.py        # writes content/ishetar/art/sprites/<id>-portrait.json

Shipped versions (D-128): Lyra A, Rooker A, Azrael A, Thump (A with the softer blush), Vicas E, Miss Tibbets D, Lady Rowena (pass A, D-165), and Meris, Vessan and Sombra (the hand passes, D-191, Q-33), and Hrothgar and Quetzi (the hand-drawn stand-ins, PM-approved per the user, 2026-11-29).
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
    "lyra": "lyra",
    "azrael": "azrael",
    "rooker": "rooker",
    "thump": "thump",
    "vicas_e": "vicas",
    "miss_tibbets": "miss-tibbets",
    "rowena": "rowena",  # pass A, the Eric pass, with lilac eyes (D-158, D-165); rowena_mitula.py is unused
    # the hand-drawn portraits, approved in D-191 and wired in Q-33: Meris on Sheela, Vessan on Kazin (silver hair),
    # Sombra's hand pass on Slade (sombra.py; sombra_b.py and sombra_pass1.py are unused). The night drafts are unused.
    "meris": "meris",
    "vessan": "vessan",
    "sombra": "sombra",
    # the hand-drawn stand-ins the user asked for "decent" so Chapter 1's art is done (2026-11-29, the exception to
    # D-198): Hrothgar on mirrored Gyan (hrothgar.py; hrothgar_pass1.py, the night draft, is unused), Quetzi on the
    # Wyvern and the Pyrohydra (quetzi.py)
    "hrothgar": "hrothgar",
    "quetzi": "quetzi",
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
