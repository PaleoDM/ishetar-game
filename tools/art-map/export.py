"""Exports the approved 24x24 map sprites as data the game's art pack renders.

    python3 -I export.py        # writes content/ishetar/art/sprites/<id>-map.json

Approved (D-105, D-107, D-109, D-110, D-121, D-122): Lyra (set A), Rooker (set B), Azrael wingless, Azrael winged,
Thump (set B, thump.SHIPPED) and Vicas. The NPCs are drafts and are not exported.

The starting town's townsfolk (D-154 to D-161, Q-24) are approved and exported under their NPC art ids: Hrothgar, Sombra,
Rowena, the Town Guard, the Baker (the woman's design), the Villager Male (npc_baker_male.py, Q-33: Dalrick's sprite at the Shrine), Gertrude, the Young Boy and the
Young Girl. Sombra's and Rowena's later-chapter guest looks (GUEST_PAL in their sources, the same design) are exported
as sombra-guest and rowena-guest.

Monster drafts (a PM-tier call, run of 2026-11-28): every mon_*.py module is exported under the art id
content/ishetar/monsters.json uses (MONSTERS below), and the Shrine Road cave-mouth object to
sprites/cave-mouth-object.json. Modules are imported read-only.

Chapter 2's people (D-245, D-248, D-316): Kareth Varn, Pinto Gambino, Elder Sprigg, and the vegepygmy man, woman, boy,
girl and the thorny, under the art ids in CH2_NPCS. Exported, not yet wired (sprites.ts imports each file by name).

Chapter 2's enemies (CH2_MONSTERS, D-364 to D-378): the first draft of each map sprite counts as approved (D-379); the
ghoul, ghast and lieutenant keep their art ids with their pass 2. The new ones are exported, not yet wired.

The training arena's dummies (mon_training_dummy.py; the user approved the front): training-dummy-sword, -bow and -hat.
They are exported but not wired (no catalog entry, no sprites.ts import); the bare body is not exported.

Chapter 1 (Q-29, D-169, D-171): the user-approved ch1_<id>.py sprites replace the drafts for the lemure, imp, spined devil,
death dog, hell hound, divine wisp and the club ogre (art id `ogre`), and add ogre-crossbow, ogre-mage, divine-wisp-dark,
Vessan, Meris and Quetzi (pass A); Pelor's statue goes to sprites/pelor-statue-object.json (the town shrine's object).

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
import npc_baker  # noqa: E402
import npc_baker_male  # noqa: E402
import npc_gertrude  # noqa: E402
import npc_guard  # noqa: E402
import npc_hrothgar  # noqa: E402
import npc_rowena  # noqa: E402
import npc_sombra  # noqa: E402
import npc_young_boy  # noqa: E402
import npc_young_girl  # noqa: E402
import npc_kareth  # noqa: E402
import npc_pinto  # noqa: E402
import npc_sprigg  # noqa: E402
import npc_thorny  # noqa: E402
import npc_vegepygmy_boy  # noqa: E402
import npc_vegepygmy_girl  # noqa: E402
import npc_vegepygmy_man  # noqa: E402
import npc_vegepygmy_woman  # noqa: E402

# module -> the art id monsters.json uses (the "art" field; Morty has his own id)
MONSTERS = {
    "ch1_hell_hound": "hellhound", "ch1_death_dog": "death-dog", "ch1_divine_wisp": "divine-wisp", "ch1_imp": "imp",
    "ch1_lemure": "lemure", "ch1_spined_devil": "spined-devil", "ch1_ogre_club": "ogre",
    "mon_grue": "grue", "mon_mangler": "mangler", "mon_star_seer": "star-seer",
    "mon_giant_crocodile": "giant-crocodile", "mon_giant_snake": "giant-snake",
    "mon_cursed_sylvari": "cursed-sylvari", "mon_cursed_solara": "cursed-solara", "mon_greensong": "greensong",
    "mon_azirsa_hag": "azirsa-hag", "mon_morgana_hag": "morgana-hag", "mon_morty": "morty", "mon_gargoyle": "gargoyle",
    "mon_hyena": "hyena", "mon_ethereal_scorpion": "ethereal-scorpion", "mon_invisible_stalker": "invisible-stalker",
}

# Chapter 2's enemies (D-364 to D-378): the first draft of each map sprite counts as approved (D-379). The ghoul, ghast and
# Burning Lieutenant are their pass 2 (the old drafts redrawn for the locked designs) under their old art ids.
CH2_MONSTERS = [
    ("mon_skeleton_soldier", "skeleton-soldier", "D-364"), ("mon_skeleton_archer", "skeleton-archer", "D-365"),
    ("mon_zombie", "zombie", "D-366"), ("mon_restless_spirit", "restless-spirit", "D-367"),
    ("mon_mocking_reflection", "mocking-reflection", "D-368"), ("mon_wraith", "wraith", "D-369"),
    ("mon_ghoul", "ghoul", "D-370"), ("mon_ghast", "ghast", "D-372"), ("mon_lieutenant", "lieutenant", "D-373"),
    ("mon_shieldbearer", "shieldbearer", "D-374"), ("mon_torchbearer", "torchbearer", "D-375"),
    ("mon_erinyes", "erinyes", "D-378"),
]

# The approved Chapter 1 map sprites (Q-27, D-169, D-171), drawn to the user's own designs (ch1_<id>.py); they replace the
# PM's mon_* drafts above for the lemure, imp, spined devil, death dog, hell hound, divine wisp and club ogre (art id `ogre`).
# Extra art ids: the crossbow and mage ogres, the dark divine wisp (DARK_PAL), Vessan and Meris, and Quetzi (pass A).
CH1_EXTRA = [
    ("ch1_ogre_crossbow", "ogre-crossbow", "PAL"), ("ch1_ogre_mage", "ogre-mage", "PAL"),
    ("ch1_divine_wisp", "divine-wisp-dark", "DARK_PAL"), ("ch1_vessan", "vessan", "PAL"),
    ("ch1_meris", "meris", "PAL"), ("ch1_quetzi", "quetzi", "PAL"),
    ("ch1_vespa", "vespa", "PAL"),  # D-204: the user approved Keeper Vespa's map sprite
]

# the approved townsfolk (module -> the NPC art id npcs.json uses), and the guest looks (a hero's later-chapter map art)
NPCS = [
    (npc_hrothgar, "hrothgar"), (npc_sombra, "sombra"), (npc_rowena, "rowena"), (npc_guard, "guard"),
    (npc_baker, "baker"), (npc_baker_male, "villager-male"), (npc_gertrude, "gertrude"), (npc_young_boy, "young-boy"), (npc_young_girl, "young-girl"),
]
GUESTS = [(npc_sombra, "sombra-guest"), (npc_rowena, "rowena-guest")]
# Chapter 2's people: Kareth Varn, Pinto Gambino and Elder Sprigg (the first guest hero), approved as drawn (D-245), and
# the vegepygmy village's man, woman, boy and girl and the thorny (D-248; "Man and Woman re perfect too / Thornys are
# perfect", D-316). Truffle and Toad wear the man's and the woman's (D-316, D-357). Exported under these art ids.
CH2_NPCS = [
    (npc_kareth, "kareth"), (npc_pinto, "pinto"), (npc_sprigg, "sprigg"),
    (npc_vegepygmy_man, "vegepygmy-man"), (npc_vegepygmy_woman, "vegepygmy-woman"),
    (npc_vegepygmy_boy, "vegepygmy-boy"), (npc_vegepygmy_girl, "vegepygmy-girl"), (npc_thorny, "thorny"),
]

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
    for m, art_id in NPCS + CH2_NPCS:
        sprites.append(sprite(art_id, m.build(), m.PAL, "tools/art-map/%s.py" % m.__name__))
    for m, art_id in GUESTS:
        sprites.append(sprite(art_id, m.build(), m.GUEST_PAL, "tools/art-map/%s.py, GUEST_PAL" % m.__name__))
    for mod, art_id in MONSTERS.items():
        m = importlib.import_module(mod)
        src = "tools/art-map/%s.py" % mod
        sprites.append(sprite(art_id, m.build(), m.PAL, src if mod.startswith("ch1_") else src + " (draft)"))
    for mod, art_id, d in CH2_MONSTERS:
        m = importlib.import_module(mod)
        sprites.append(sprite(art_id, m.build(), m.PAL, "tools/art-map/%s.py (first draft, approved by default: %s, D-379)"
                              % (mod, d)))
    for mod, art_id, pal in CH1_EXTRA:
        m = importlib.import_module(mod)
        sprites.append(sprite(art_id, m.build(), getattr(m, pal), "tools/art-map/%s.py%s" % (mod, ", DARK_PAL" if pal == "DARK_PAL" else "")))
    # the training arena's wooden dummies (one body, three props; the bare body is the shared base and isn't exported)
    import mon_training_dummy as dummy
    for kind in dummy.EXPORTED:
        sprites.append(sprite(dummy.ART_ID[kind], dummy.build(kind), dummy.PAL, "tools/art-map/mon_training_dummy.py, %s" % kind))
    os.makedirs(DEST, exist_ok=True)
    for s in sprites:
        path = os.path.join(DEST, "%s-map.json" % s["id"])
        with open(path, "w") as f:
            json.dump(s, f, indent=1)
            f.write("\n")
        print("wrote", path)

    export_cave_mouth()
    export_pelor()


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




def export_pelor():
    """Pelor's statue (Q-29): the town shrine's object, one 24x24 cell, the front view with the flame at rest (ch1_pelor.py)."""
    import ch1_pelor  # noqa: E402
    s = sprite("pelor-statue", ch1_pelor.build(), ch1_pelor.PAL, "tools/art-map/ch1_pelor.py, down_a")
    rows = s["frames"]["down0"]
    out = {"id": "pelor-statue", "size": [24, 24], "source": s["source"], "palette": s["palette"], "rows": rows}
    path = os.path.join(DEST, "pelor-statue-object.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
