"""Exports Chapter 3's approved map sprites and objects (Chapter 3 piece 4; D-401, D-408, D-415, D-424, D-428, D-435, D-441
to D-446, D-478). Nothing is redrawn: the approved scripts' own build() and PAL, in export.py's file format.

    python3 -I export_ch3.py     # writes content/ishetar/art/sprites/<id>-map.json and tiles/objects/<id>.json

The people (npc_<name>.py, from the user's paintings) take the art ids greensong, azirssa, morgana, morty, cyrena, th0l,
gorba, cheeks, sylvarie and solara; the five new creatures (mon_*.py, D-446) redcap, sprite, dryad, faerie-dragon and
quickling. Ambrosia (4x5 tiles, D-444) and Sehanine's shrine (version A, the moon altar, D-445) are town-style objects.
"""
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import export as E  # noqa: E402

PEOPLE = [("npc_greensong", "greensong", "D-401"), ("npc_azirssa", "azirssa", "D-408"), ("npc_morgana", "morgana", "D-415"),
          ("npc_morty", "morty", "D-424"), ("npc_cyrena", "cyrena", "D-428"), ("npc_th0l", "th0l", "D-435"),
          ("npc_sylvarie", "sylvarie", "D-441"), ("npc_solara", "solara", "D-442"), ("npc_gorba", "gorba", "D-443"),
          ("npc_cheeks", "cheeks", "D-478")]
CREATURES = [("mon_redcap", "redcap"), ("mon_sprite", "sprite"), ("mon_dryad", "dryad"), ("mon_faerie_dragon", "faerie-dragon"),
             ("mon_quickling", "quickling")]
OBJECTS_DEST = os.path.normpath(os.path.join(E.DEST, "..", "tiles", "objects"))


def write(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")
    print("wrote", path)


def main():
    os.makedirs(E.DEST, exist_ok=True)
    for mod, art_id, d in PEOPLE:
        m = importlib.import_module(mod)
        write(os.path.join(E.DEST, "%s-map.json" % art_id), E.sprite(art_id, m.build(), m.PAL, "tools/art-map/%s.py (approved, %s)" % (mod, d)))
    for mod, art_id in CREATURES:
        m = importlib.import_module(mod)
        write(os.path.join(E.DEST, "%s-map.json" % art_id), E.sprite(art_id, m.build(), m.PAL, "tools/art-map/%s.py (approved, D-446)" % mod))
    os.makedirs(OBJECTS_DEST, exist_ok=True)
    import obj_ambrosia
    rows = obj_ambrosia.build()
    w, h = obj_ambrosia.W, obj_ambrosia.H
    assert len(rows) == h and all(len(r) == w for r in rows)
    j = obj_ambrosia.json_object(rows)
    write(os.path.join(OBJECTS_DEST, "ambrosia.json"), {"id": "ambrosia", "key": "obj-ambrosia", "width": w, "height": h,
                                                        "source": "tools/art-map/obj_ambrosia.py (approved, pass 2: D-444, D-446)",
                                                        "note": "Ambrosia, the Restful Lily's great tree: 4x5 tiles (96x120), anchored bottom-centre on his square",
                                                        "palette": j["palette"], "rows": rows})
    import obj_sehanine_shrine as S
    rows = S.finish(S.A)
    rows = ["".join(r) for r in rows] if rows and not isinstance(rows[0], str) else rows
    used = sorted({c for r in rows for c in r} - {"."})
    assert len(rows) == 24 and all(len(r) == 24 for r in rows)
    write(os.path.join(OBJECTS_DEST, "sehanine-shrine.json"), {"id": "sehanine-shrine", "key": "obj-sehanine-shrine", "width": 24, "height": 24,
                                                               "source": "tools/art-map/obj_sehanine_shrine.py, version A, the moon altar (approved, D-445)",
                                                               "note": "Sehanine's shrine, the Restful Lily's save shrine (D-411)",
                                                               "palette": {c: "#%06X" % S.PAL[c] for c in used}, "rows": rows})


if __name__ == "__main__":
    main()
