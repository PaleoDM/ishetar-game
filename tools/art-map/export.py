"""Exports the approved 24x24 map sprites as data the game's art pack renders.

    python3 -I export.py        # writes content/ishetar/art/sprites/<id>-map.json

Approved (D-105, D-107, D-109, D-110, D-121, D-122): Lyra (set A), Rooker (set B), Azrael wingless, Azrael winged,
Thump (set B, thump.SHIPPED) and Vicas. The NPCs are drafts and are not exported.

Monster drafts (a PM-tier call, run of 2026-11-28): every mon_*.py module is exported under the art id
content/ishetar/monsters.json uses (MONSTERS below), and the Shrine Road cave-mouth object to
sprites/cave-mouth-object.json. Modules are imported read-only.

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
import thump  # noqa: E402
import vicas  # noqa: E402
import importlib  # noqa: E402

# module -> the art id monsters.json uses (the "art" field; Morty has his own id)
MONSTERS = {
    "mon_hellhound": "hellhound", "mon_death_dog": "death-dog", "mon_divine_wisp": "divine-wisp", "mon_imp": "imp",
    "mon_lemure": "lemure", "mon_spined_devil": "spined-devil", "mon_ogre": "ogre",
    "mon_grue": "grue", "mon_mangler": "mangler", "mon_star_seer": "star-seer", "mon_ghoul": "ghoul", "mon_ghast": "ghast",
    "mon_lieutenant": "lieutenant", "mon_giant_crocodile": "giant-crocodile", "mon_giant_snake": "giant-snake",
    "mon_cursed_sylvari": "cursed-sylvari", "mon_cursed_solara": "cursed-solara", "mon_greensong": "greensong",
    "mon_azirsa_hag": "azirsa-hag", "mon_morgana_hag": "morgana-hag", "mon_morty": "morty", "mon_gargoyle": "gargoyle",
    "mon_hyena": "hyena", "mon_ethereal_scorpion": "ethereal-scorpion", "mon_invisible_stalker": "invisible-stalker",
}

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
        sprite("thump", thump.build(), thump.PAL, "tools/art-map/thump.py, set %s" % thump.SHIPPED),
        sprite("vicas", vicas.build(), vicas.PAL, "tools/art-map/vicas.py"),
    ]
    for mod, art_id in MONSTERS.items():
        m = importlib.import_module(mod)
        sprites.append(sprite(art_id, m.build(), m.PAL, "tools/art-map/%s.py (draft)" % mod))
    os.makedirs(DEST, exist_ok=True)
    for s in sprites:
        path = os.path.join(DEST, "%s-map.json" % s["id"])
        with open(path, "w") as f:
            json.dump(s, f, indent=1)
            f.write("\n")
        print("wrote", path)

    export_cave_mouth()


def export_cave_mouth():
    """The Shrine Road den's cave mouth: 48x48 keyed rows in the tile palette (obj_cave_mouth.py)."""
    sys.path.insert(0, os.path.join(HERE, "..", "art-tiles"))
    import obj_cave_mouth  # noqa: E402
    rows = obj_cave_mouth.build()
    assert len(rows) == 48 and all(len(r) == 48 for r in rows)
    used = {ch for r in rows for ch in r if ch != "."}
    pal = obj_cave_mouth.kit.PAL
    assert used <= set(pal), used - set(pal)
    out = {"id": "cave-mouth", "size": [48, 48], "source": "tools/art-map/obj_cave_mouth.py (draft)",
           "palette": {k: "#%06X" % pal[k] for k in sorted(used)}, "rows": rows}
    path = os.path.join(DEST, "cave-mouth-object.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
