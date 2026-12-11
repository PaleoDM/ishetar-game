"""Exports the Chapter 1 monsters' and the five heroes' 96x96 attack-scene sprites as data the game's art pack renders.

    python3 -I export.py        # writes content/ishetar/art/sprites/<id>-battle.json

Each file holds the palette (key -> "#rrggbb") and the 8 frames as 96 keyed rows each, named in the ENGINE's order
(src/art/keys.ts BATTLE_FRAMES: idle0, idle1, attack0, attack1, attack2, cast0, cast1, hurt).

FACING: the monsters are drawn facing RIGHT (like SF2's enemies on their own sheet). The engine's monsters face LEFT
(toward the heroes, who stand on the left), so every frame is MIRRORED here (a 96-column flip). Data is stored in the
engine's facing; the renderer does no flipping.

FRAME MAPPING (the artists drew idle, attack and, for three of them, cast):
    idle0, idle1 = idle        (no second idle pose was drawn)
    attack0, attack1, attack2 = attack   (the strike key frame is held for the whole lunge)
    cast0, cast1 = cast        (a monster that drew a cast pose); the ch1_* sprites drew only idle and attack, so cast uses the attack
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

# (module, palette name) -> the art id content/ishetar/monsters.json uses. Only the user-approved ch1_*.py sprites (Q-33,
# D-191) are exported; the old `mon` and `pm` drafts (lemure.py, imp.py, ogre.py, ...) stay unexported.
# The club ogre is art id `ogre`; the crossbow and mage ogres are drawn on its body; the dark wisp is the divine wisp's palette twin.
MONSTERS = [
    ("ch1_lemure", "PAL", "lemure"), ("ch1_imp", "PAL", "imp"), ("ch1_spined_devil", "PAL", "spined-devil"),
    ("ch1_death_dog", "PAL", "death-dog"), ("ch1_hell_hound", "PAL", "hellhound"),
    ("ch1_divine_wisp", "PAL", "divine-wisp"), ("ch1_divine_wisp", "PAL_DARK", "divine-wisp-dark"),
    ("ch1_ogre_club", "PAL", "ogre"), ("ch1_ogre_crossbow", "PAL", "ogre-crossbow"), ("ch1_ogre_mage", "PAL", "ogre-mage"),
    ("ch1_vessan", "PAL", "vessan"),
    # the training arena's dummies (the user approved the design): one module, three art ids, each read with
    # training_dummy.poses(kind) (the approved straight-on front as the idle, one attack); the bare body isn't exported
    ("training_dummy", "PAL", "training-dummy-sword", "sword"), ("training_dummy", "PAL", "training-dummy-bow", "bow"),
    ("training_dummy", "PAL", "training-dummy-hat", "hat"),
]
# Chapter 2's enemies (D-364 to D-378): first drafts, approved by default (D-379), drawn from their approved map sprites
# with an SF2 enemy giving the scale and the stance (ch2_kit.py). Facing right, mirrored like Chapter 1's.
CH2_MONSTERS = [
    ("ch2_skeleton_soldier", "skeleton-soldier", "D-364"),
    ("ch2_skeleton_archer", "skeleton-archer", "D-365"),
    ("ch2_zombie", "zombie", "D-366"),
    ("ch2_restless_spirit", "restless-spirit", "D-367"),
    ("ch2_mocking_reflection", "mocking-reflection", "D-368"),
    ("ch2_wraith", "wraith", "D-369"),
    ("ch2_ghoul", "ghoul", "D-370"),
    ("ch2_ghast", "ghast", "D-372"),
    ("ch2_lieutenant", "lieutenant", "D-373"),
    ("ch2_shieldbearer", "shieldbearer", "D-374"),
    ("ch2_torchbearer", "torchbearer", "D-375"),
    ("ch2_erinyes", "erinyes", "D-378"),
]
# The five heroes' attack-scene sprites (D-126, D-137): Lyra, Rooker, Azrael and Thump approved; Vicas's pass 2 kept as is by
# the user ("pretty bad but leave it for now") until the user draws a model. They are drawn the SF2 way, facing LEFT; the
# engine's heroes face RIGHT (they stand on the left), so they are mirrored like the monsters.
HEROES = [("lyra", "lyra"), ("rooker", "rooker"), ("azrael", "azrael"), ("thump", "thump"), ("vicas", "vicas"),
          ("sprigg", "sprigg"),  # Elder Sprigg, Chapter 2's first guest hero: approved as drawn (D-245)
          ("sombra", "sombra-guest")]  # Sombra, Chapter 3's guest, pass 2, a spell caster (D-501, D-502)
DEST = os.path.normpath(os.path.join(HERE, "..", "..", "content", "ishetar", "art", "sprites"))
ENGINE_ORDER = ["idle0", "idle1", "attack0", "attack1", "attack2", "cast0", "cast1", "hurt"]


def source_for(name, drawn):
    """Which drawn pose an engine frame shows. A pose named for the engine frame itself is used for it (the sword
    dummy's wind-up is `attack0`); otherwise the frames share the poses as below."""
    if name in drawn:
        return name
    if name.startswith("idle") or name == "hurt":
        return "idle"
    if name.startswith("attack"):
        return "attack"
    return "cast" if "cast" in drawn else "attack"


def sprite(art_id, mod, drawn, pal, mirror=True):
    frames = {}
    for name in ENGINE_ORDER:
        g = drawn[source_for(name, drawn)]
        assert len(g) == 96 and all(len(r) == 96 for r in g), (art_id, name)
        frames[name] = ["".join(reversed(r)) for r in g] if mirror else ["".join(r) for r in g]  # mirrored to face left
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
    for mod, pal_name, art_id, *kind in MONSTERS:
        m = importlib.import_module(mod)
        left = bool(kind) and kind[0] in getattr(m, "FACES_LEFT", ())   # drawn facing left already: no mirror
        s = sprite(art_id, mod, m.poses(kind[0]) if kind else m.frames(), getattr(m, pal_name), mirror=not left)
        if kind:
            drawn = m.poses(kind[0])
            s["source"] = "tools/art-battle/%s.py, %s (the idle is the straight-on front, the attack faces %s; %s; " \
                          "poses: %s)" % (mod, kind[0], "left" if left else "right",
                                          "not mirrored" if left else "mirrored to face left", ", ".join(drawn))
        path = os.path.join(DEST, "%s-battle.json" % art_id)
        with open(path, "w") as f:
            json.dump(s, f, indent=1)
            f.write("\n")
        print("wrote", path)
    for mod, art_id, d in CH2_MONSTERS:
        m = importlib.import_module(mod)
        s = sprite(art_id, mod, m.frames(), m.PAL)
        s["source"] = "tools/art-battle/%s.py (first draft, approved by default: %s, D-379; drawn facing right, mirrored " \
                      "to face left; poses: %s)" % (mod, d, ", ".join(m.frames()))
        path = os.path.join(DEST, "%s-battle.json" % art_id)
        with open(path, "w") as f:
            json.dump(s, f, indent=1)
            f.write("\n")
        print("wrote", path)
    for mod, art_id in HEROES:
        m = importlib.import_module(mod)
        s = sprite(art_id, mod, m.frames(), m.PAL)
        s["source"] = "tools/art-battle/%s.py (drawn facing left, the SF2 hero view; mirrored to face right)" % mod
        path = os.path.join(DEST, "%s-battle.json" % art_id)
        with open(path, "w") as f:
            json.dump(s, f, indent=1)
            f.write("\n")
        print("wrote", path)


if __name__ == "__main__":
    main()
