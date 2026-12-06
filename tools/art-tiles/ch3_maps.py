"""Writes Chapter 3's seven maps and five fight encounters from the approved drafts (Chapter 3 pieces 6 and 7).

    python3 -I ch3_maps.py

Reads the drafts exactly as export_ch3.py does (its collect(): the Gothic substitutions are in) and writes
  - content/ishetar/maps/<id>.json for coast-road, dungeon-room-1, dungeon-room-2, lily-courtyard, lily-inside-manor,
    lily-left-outside and lily-right-outside: the draft's legend and rows, a spot and a location for every join, the
    approved objects, the people at their squares (D-495, D-496 and the build spec's Scene 3), the one-square examine spots
    (D-473, D-485) and the temple doors' three patches (D-491);
  - content/ishetar/encounters/<id>.json for the five fights, from ch3_positions.FIGHTS (D-492, D-493, D-495, D-496):
    the map's own terrain is the battlefield (D-397).
Re-running rewrites only those files. The people's lines are not here: they are in tools/ch3_story.py.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_ch3 as X  # noqa: E402
import ch3_positions as P  # noqa: E402

ROOT = X.ROOT
OUT = os.path.join(ROOT, "content", "ishetar")
JOIN_TARGET = {
    "the temple above (Left Outside)": "lily-left-outside",
    "dungeon room 2": "dungeon-room-2",
    "dungeon room 1": "dungeon-room-1",
    "dungeon-room1": "dungeon-room-1",
}
NAMES = {
    "coast-road": "Coast Road",
    "dungeon-room-1": "Sylvarie's Hall",
    "dungeon-room-2": "Solara's Sanctum",
    "lily-courtyard": "The Restful Lily: Courtyard",
    "lily-inside-manor": "The Restful Lily: Manor",
    "lily-left-outside": "The Restful Lily: Temple Yard",
    "lily-right-outside": "The Restful Lily: Tower",
}
MUSIC = {"coast-road": "coast-road", "dungeon-room-1": "lily-dungeon", "dungeon-room-2": "lily-dungeon",
         "lily-courtyard": "restful-lily", "lily-inside-manor": "restful-lily", "lily-left-outside": "restful-lily",
         "lily-right-outside": "restful-lily"}
DOOR_CHARS = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫"

# --- the people (squares: D-495, D-496, the build spec's Scene 3 and 8) ----------------------------------------------------
SB1 = {"not": {"flag": "all_hags_defeated"}}  # everyone but the hags and the sisters is there until the epilogue's reset
PEOPLE = {
    "lily-inside-manor": [
        ("morgana", "morgana", 10, 11, "down", {"all": [{"chapterAtLeast": 3}, {"notFlag": "morgana_defeated"}]}),
        ("gorba", "gorba", 19, 14, "left", SB1),
        ("spa-attendant", "spa-attendant", 8, 11, "down", SB1),
    ],
    "lily-courtyard": [
        ("cyrena", "cyrena", 11, 6, "down", None),
        ("cheeks", "cheeks", 14, 14, "left", None),
        ("sylvarie-epilogue", "sylvarie", 9, 8, "right", {"flag": "all_hags_defeated"}),
        ("solara-epilogue", "solara", 13, 8, "left", {"flag": "all_hags_defeated"}),
        ("gorba-epilogue", "gorba", 4, 9, "right", {"flag": "all_hags_defeated"}),
        ("th0l-epilogue", "th0l", 6, 9, "right", {"flag": "all_hags_defeated"}),
        ("saeth-epilogue", "saeth", 16, 9, "left", {"flag": "all_hags_defeated"}),
        ("spa-attendant-epilogue", "spa-attendant", 18, 9, "left", {"flag": "all_hags_defeated"}),
    ],
    "lily-left-outside": [
        ("greensong", "greensong", 14, 10, "down", {"all": [{"chapterAtLeast": 3}, {"notFlag": "greensong_defeated"}]}),
        ("th0l", "th0l", 3, 16, "up", SB1),
        ("saeth", "saeth", 6, 13, "left", SB1),
    ],
    "lily-right-outside": [
        ("azirssa", "azirssa", 13, 14, "down", {"all": [{"chapterAtLeast": 3}, {"notFlag": "azirssa_defeated"}]}),
        ("morty", "morty", 14, 14, "left", SB1),
        ("manservant", "manservant", 10, 7, "down", SB1),
    ],
    "dungeon-room-1": [
        ("sylvarie", "sylvarie", 9, 4, "down", {"notFlag": "fight1_won"}),
        ("sylvarie-lying", "sylvarie", 9, 4, "down", {"all": [{"flag": "fight1_won"}, {"notFlag": "fight2_won"}]}),
    ],
    "dungeon-room-2": [
        ("solara", "solara", 9, 4, "down", None),
        ("sylvarie-room-2", "sylvarie", 10, 18, "up", {"flag": "sylvarie_in_room_2"}),
    ],
}
# the one-square examine spots (interactables.json: their squares), each with the entity ids its events listen to
SPOTS = {
    "lily-inside-manor": {"lily-ledger": [(8, 12)], "lily-luggage": [(2, 6)], "lily-easel": [(21, 2)]},
    "lily-courtyard": {"lily-plaque": [(13, 1)], "lily-offering-bowl": [(8, 8)], "lily-dial": [(11, 18)]},
    "lily-left-outside": {"lily-statue": [(5, 14)], "lily-temple-doors": [(7, 11), (8, 11), (7, 12), (8, 12)], "lily-shed": [(22, 1)]},
    "lily-right-outside": {"lily-brazier": [(9, 6)], "lily-crates": [(14, 6)], "lily-cabinet": [(12, 3)]},
}


def spot_id(base, i, n):
    return base if n == 1 else "%s-%d" % (base, i + 1)


def build_map(mid, m, ex):
    d = m["draft"]
    legend, rows = dict(m["legend"]), list(m["rows"])
    patches, spots, locations, entities = [], {}, [], []
    # the temple's doors: ajar, half, then open (D-491), each a patch keyed to a flag the story sets in turn
    if d.get("templeOpens"):
        inv = {v: k for k, v in legend.items()}
        chars = iter(DOOR_CHARS)
        frames = {}
        for i, f in enumerate(X.DOOR_FRAMES):
            for stage, tid in zip(("ajar", "half", "open"), f[1:]):
                if tid not in inv:
                    ch = next(chars)
                    legend[ch] = tid
                    inv[tid] = ch
                frames[(i, stage)] = inv[tid]
        for stage, flag in (("ajar", "temple_door_ajar"), ("half", "temple_door_half"), ("open", "temple_open")):
            patches.append({"when": {"flag": flag}, "at": {"x": 7, "y": 11}, "rows": [frames[(0, stage)] + frames[(1, stage)], frames[(2, stage)] + frames[(3, stage)]]})
    for j in d.get("joins", []):
        to = JOIN_TARGET.get(j["to"], j["to"].split(" (")[0])
        a = j["arrive"]
        spots["from-" + to] = {"x": a["x"], "y": a["y"], "facing": a["facing"]}
        locations.append({"id": "to-" + to, "at": {"x": j["at"]["x"], "y": j["at"]["y"]}, "w": j["at"].get("w", 1), "h": j["at"].get("h", 1)})
    if mid == "lily-courtyard":
        spots["shrine-front"] = {"x": 2, "y": 9, "facing": "left"}
        spots["epilogue"] = {"x": 11, "y": 10, "facing": "up"}  # where the party stands after the third hag (D-490)
    extra = {"lily-left-outside": [("shed-front", 22, 2, "up")], "lily-right-outside": [("cabinet-front", 12, 4, "up")],
             "lily-inside-manor": [("easel-front", 21, 3, "up")]}
    for sid, x, y, face in extra.get(mid, []):  # where the party stands after a hag's fight, at her talisman (D-494)
        spots[sid] = {"x": x, "y": y, "facing": face}
    first = next(iter(spots.values())) if spots else None
    if mid == "coast-road":
        spots["start"] = dict(spots["from-ishetar-town"])
    elif first and "start" not in spots:
        spots["start"] = dict(first)  # QA and the dev checkpoints start here: the first way in
    for e in d.get("entities", []):
        if e["kind"] == "object" and e["art"] in ("ambrosia", "sehanine-shrine"):
            ent = {"id": e["id"], "kind": "object", "art": e["art"], "at": e["at"]}
            if e.get("footprint"):
                ent["footprint"] = e["footprint"]
            entities.append(ent)
    for base, squares in SPOTS.get(mid, {}).items():
        for i, (x, y) in enumerate(squares):
            ent = {"id": spot_id(base, i, len(squares)), "kind": "spot", "at": {"x": x, "y": y}}
            if base == "lily-temple-doors":
                ent["when"] = {"notFlag": "temple_open"}  # open, the doors are a way in (D-491)
            entities.append(ent)
    for eid, npc, x, y, face, when in PEOPLE.get(mid, []):
        ent = {"id": eid, "kind": "npc", "npc": npc, "at": {"x": x, "y": y}, "facing": face}
        if when:
            ent["when"] = when
        if eid == "sylvarie-lying":
            ent["pose"] = "lying"  # on her side, as Quetzi and Meris were drawn (D-480)
        entities.append(ent)
    used = {c for r in rows for c in r} | {c for p in patches for r in p["rows"] for c in r}
    legend = {k: v for k, v in legend.items() if k in used}  # the draft's legend lists tiles the Gothic set replaced
    out = {"id": mid, "name": NAMES[mid], "kind": "hub", "music": MUSIC[mid], "legend": legend, "rows": rows}
    if patches:
        out["patches"] = patches
    out["entities"] = entities
    out["locations"] = locations
    out["spots"] = spots
    return out


# --- the five fights ------------------------------------------------------------------------------------------------------------
FIGHT_OF = {"fight1": "dungeon-room-1", "fight2": "dungeon-room-2", "greensong": "lily-left-outside",
            "azirssa": "lily-right-outside", "morgana": "lily-inside-manor"}
ENC = {"fight1": ("sylvarie-hall", "Sylvarie's Hall"), "fight2": ("solara-sanctum", "Solara's Sanctum"),
       "greensong": ("greensong-yard", "Greensong's Garden"), "azirssa": ("azirssa-tower", "Azirssa's Tower"),
       "morgana": ("morgana-manor", "Morgana's Manor")}
MONSTER = {"mocking-reflection": "ch3-mocking-reflection", "divine-wisp": "ch3-divine-wisp"}
BACKDROP = {"fight1": "hollow", "fight2": "hollow", "greensong": "field", "azirssa": "field", "morgana": "hollow"}
WITCH = {"sylvarie", "solara", "greensong", "azirssa", "morgana"}
PARTY5 = ["vicas", "azrael", "lyra", "thump", "rooker"]


def build_encounter(fid, maps):
    f = P.FIGHTS[fid]
    name, title = ENC[fid]
    m = maps[FIGHT_OF[fid]]
    hag = fid in ("greensong", "azirssa", "morgana")
    lvl = 6 if hag else 5
    enemies = []
    for e in f["enemies"]:
        row = {"monster": MONSTER.get(e["monster"], e["monster"]), "x": e["x"], "y": e["y"]}
        if hag and e["monster"] not in WITCH:
            row["tag"] = "creatures"
            row["offstage"] = True  # her creatures fade in as Quetzi's shadows did (D-230, D-494)
        enemies.append(row)
    # D-463: about 1.5 drops a fight (1.5 over the enemies that roll, D-211, D-393); Solara's reward is the rune, so she rolls none
    rolling = [e for e in enemies if e["monster"] != "solara"]
    for e in enemies:
        e["dropChance"] = 0 if e["monster"] == "solara" else round(1.5 / len(rolling), 3)
    enc = {"id": name, "name": title, "music": "hag-battle" if hag else "lily-dungeon", "backdrop": BACKDROP[fid],
           "legend": m["legend"], "rows": m["rows"],
           "heroStarts": [{"x": x, "y": y} for x, y in f["heroes"]],
           "party": [{"hero": h, "level": lvl} for h in PARTY5] + [{"hero": "sombra", "level": 5}],
           "enemies": enemies}
    # the map's own patches matter on one battlefield: the temple's doors stand open (D-495)
    if fid == "greensong":
        rows = [list(r) for r in enc["rows"]]
        for p in m.get("patches", []):
            if p["when"]["flag"] == "temple_open":
                for dy, r in enumerate(p["rows"]):
                    for dx, ch in enumerate(r):
                        rows[p["at"]["y"] + dy][p["at"]["x"] + dx] = ch
        enc["rows"] = ["".join(r) for r in rows]
    return enc


def dump(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


def main():
    ex = X.collect()
    maps = {}
    for mid, m in ex.items():
        maps[mid] = build_map(mid, m, ex)
        dump(os.path.join(OUT, "maps", mid + ".json"), maps[mid])
    for fid in P.FIGHTS:
        enc = build_encounter(fid, maps)
        dump(os.path.join(OUT, "encounters", enc["id"] + ".json"), enc)
    print("maps %d, encounters %d" % (len(maps), len(P.FIGHTS)))


if __name__ == "__main__":
    main()
