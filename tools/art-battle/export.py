"""Exports the Chapter 1 monsters' 96x96 attack-scene sprites as data the game's art pack renders.

    python3 -I export.py        # writes content/ishetar/art/sprites/<id>-battle.json

Each file holds the palette (key -> "#rrggbb") and the 8 frames as 96 keyed rows each, named in the ENGINE's order
(src/art/keys.ts BATTLE_FRAMES: idle0, idle1, attack0, attack1, attack2, cast0, cast1, hurt).

FACING: the monsters are drawn facing RIGHT (like SF2's enemies on their own sheet). The engine's monsters face LEFT
(toward the heroes, who stand on the left), so every frame is MIRRORED here (a 96-column flip). Data is stored in the
engine's facing; the renderer does no flipping.

FRAME MAPPING (the artists drew idle, attack and, for three of them, cast):
    idle0, idle1 = idle        (no second idle pose was drawn)
    attack0, attack1, attack2 = attack   (the strike key frame is held for the whole lunge)
    cast0, cast1 = cast        (imp, divine wisp, Vessan); a monster that drew no cast uses its attack
    hurt = idle                (the cutaway already flashes and shakes the defender on `hurt`)
Modules are imported read-only.
"""
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)

# module -> the art id content/ishetar/monsters.json uses
MONSTERS = {
    "lemure": "lemure", "imp": "imp", "spined_devil": "spined-devil", "death_dog": "death-dog",
    "hellhound": "hellhound", "divine_wisp": "divine-wisp", "ogre": "ogre", "vessan": "vessan",
}
DEST = os.path.normpath(os.path.join(HERE, "..", "..", "content", "ishetar", "art", "sprites"))
ENGINE_ORDER = ["idle0", "idle1", "attack0", "attack1", "attack2", "cast0", "cast1", "hurt"]


def source_for(name, drawn):
    """Which drawn pose an engine frame shows."""
    if name.startswith("idle") or name == "hurt":
        return "idle"
    if name.startswith("attack"):
        return "attack"
    return "cast" if "cast" in drawn else "attack"


def sprite(art_id, mod, drawn, pal):
    frames = {}
    for name in ENGINE_ORDER:
        g = drawn[source_for(name, drawn)]
        assert len(g) == 96 and all(len(r) == 96 for r in g), (art_id, name)
        frames[name] = ["".join(reversed(r)) for r in g]  # mirrored to face left
    used = {ch for rows in frames.values() for r in rows for ch in r if ch != "."}
    missing = used - set(pal)
    assert not missing, (art_id, missing)
    return {
        "id": art_id,
        "size": 96,
        "source": "tools/art-battle/%s.py (drawn facing right, mirrored to face left; poses: %s)" % (mod, ", ".join(drawn)),
        "palette": {k: "#%06X" % v for k, v in pal.items() if k in used},
        "frames": frames,
    }


def main():
    os.makedirs(DEST, exist_ok=True)
    for mod, art_id in MONSTERS.items():
        m = importlib.import_module(mod)
        s = sprite(art_id, mod, m.frames(), m.PAL)
        path = os.path.join(DEST, "%s-battle.json" % art_id)
        with open(path, "w") as f:
            json.dump(s, f, indent=1)
            f.write("\n")
        print("wrote", path)


if __name__ == "__main__":
    main()
