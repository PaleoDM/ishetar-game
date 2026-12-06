"""Exports Chapter 3's approved attack-scene sprites (Chapter 3 piece 4; D-448): the five creatures (the Redcap, the Sprite,
the Dryad, the Faerie Dragon, the Quickling) and the five witches from the user's paintings (Sylvarie, Solara, Greensong,
Azirssa, Morgana). Nothing is redrawn: each ch3_<id>.py's own frames() and PAL, in export.py's file format (drawn facing right,
mirrored to face left; the frame mapping is export.py's).

    python3 -I export_ch3.py     # writes content/ishetar/art/sprites/<id>-battle.json
"""
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import export as E  # noqa: E402

CH3 = [("ch3_redcap", "redcap", "D-446, D-448"), ("ch3_sprite", "sprite", "D-446, D-448"), ("ch3_dryad", "dryad", "D-446, D-448"),
       ("ch3_faerie_dragon", "faerie-dragon", "D-446, D-448"), ("ch3_quickling", "quickling", "D-446, D-448"),
       ("ch3_sylvarie", "sylvarie", "D-448"), ("ch3_solara", "solara", "D-448"), ("ch3_greensong", "greensong", "D-448"),
       ("ch3_azirssa", "azirssa", "D-448"), ("ch3_morgana", "morgana", "D-448")]


def main():
    for mod, art_id, d in CH3:
        m = importlib.import_module(mod)
        s = E.sprite(art_id, mod, m.frames(), m.PAL)
        s["source"] = "tools/art-battle/%s.py (approved, %s; drawn facing right, mirrored to face left; poses: %s)" % (mod, d, ", ".join(m.frames()))
        path = os.path.join(E.DEST, "%s-battle.json" % art_id)
        with open(path, "w") as f:
            json.dump(s, f, indent=1)
            f.write("\n")
        print("wrote", path)


if __name__ == "__main__":
    main()
