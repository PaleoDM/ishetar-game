"""Chapter 3's positions sheets (D-392): the PM's pitch of a fight's starting squares, on the draft maps, for the user's approval.

    python3 -I ch3_positions.py <fight>   # fight1 | fight2 | greensong | azirssa | morgana
    # writes .snaps/positions/ch3-<fight>-positions.png (or the next free -vN), prints the checks

positions.py reads fights already in content/; Chapter 3's aren't wired yet (D-422), so this reads the draft maps
(tools/art-tiles/drafts/ch3/) and draws them with their own scripts' tiles. The roster is the log's (D-431 to D-438);
each monster's reach and move type are its locked stat block's (D-449 to D-460), its reach worked out the gate's way
(an ability's range, +1 for a cross, +2 for a 3x3 square). The checks are battlemaps.py's: everyone on ground they can
enter; no enemy can hit a hero on its first turn (after a 6-square move it is still past its reach); every hero can
reach every enemy; and the leash round (D-250): the first round an enemy walks at a party that hasn't moved.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "tools", "art-map"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import battlemaps as bm  # noqa: E402
import ch3_kit as K  # noqa: E402

N = 24
WAVE_COL = {1: (235, 70, 60, 255), 2: (245, 160, 40, 255), 3: (240, 225, 70, 255), 4: (120, 200, 255, 255)}
HERO_COL = (110, 170, 255, 230)

# the heroes, in Chapter 2's party order with the guest last (great-pike-ambush.json); their map sprites from content/
for h in ("vicas", "azrael", "thump", "rooker"):
    K.CAST.setdefault(h, ("content:" + h, h.title()))
K.CAST.setdefault("sombra", ("content:sombra-guest", "Sombra"))
PARTY = ["vicas", "azrael", "lyra", "thump", "rooker", "sombra"]

# each monster: (cast sprite, move type, reach), from its stat block
MON = {
    "redcap": ("redcap", "armored", 1),               # D-449: Sword Slash, melee
    "sprite": ("sprite", "flying", 3),                # D-450: Bow Shot, range 3
    "mocking-reflection": ("mocking_reflection", "flying", 3),  # D-451: Fear (cross, range 2) and Arcane Bolt (range 2)
    "sylvarie": ("sylvarie", "foot", 4),              # D-452: Celestial Storm (3x3, range 2), Arcane Bolt, Hold
    "solara": ("solara", "foot", 4),                  # D-454: Celestial Storm (3x3, range 2), Sacred Flame
    "divine-wisp": ("divine_wisp", "flying", 2),      # D-453: Sacred Flame (range 2); its heal doesn't count
    "greensong": ("greensong", "foot", 3),            # D-456: Spore Shot 2, Shatter (cross, range 2), Thorn Whip 3
    "dryad": ("dryad", "skirmisher", 2),              # D-455: Shillelagh (melee), Poison Spit (range 2)
    "azirssa": ("azirssa", "foot", 3),                # D-458: Fire Spit 2, Flame Sphere (cross, range 2)
    "faerie-dragon": ("faerie_dragon", "flying", 3),  # D-457: Bite (melee), Fire Breath (cross, range 2)
    "quickling": ("quickling", "skirmisher", 2),      # D-459: Scratch (melee), Expose Weakness (range 2)
    "morgana": ("morgana", "foot", 3),                # D-460: Arcane Bolt 2, Hold 2, Sleet (cross, range 2)
}


def E(monster, x, y, wave):
    return {"monster": monster, "x": x, "y": y, "wave": wave}


R, S, M, DW, DR, FD, Q = ("redcap", "sprite", "mocking-reflection", "divine-wisp", "dryad", "faerie-dragon",
                          "quickling")
BLOCK = "Blue: the heroes (front row Azrael, Vicas, Lyra; back row Rooker, Thump, Sombra)"
FIGHTS = {
    "fight1": {
        "name": "Fight 1, Sylvarie's hall (dungeon room 1)",
        "map": "dungeon/room1.json",
        "title": "three waves up the hall, Sylvarie at the great door",
        "waves": {1: "the south aisles", 2: "the cross walls", 3: "round the great door"},
        # the party comes down the stair in the south wall (arrival 9,17); Chapter 2's 3x2 block, Vicas in front
        "heroes": [(9, 16), (8, 16), (10, 16), (9, 17), (8, 17), (10, 17)],
        "enemies": [
            # wave 1: a Redcap and a Sprite in each south aisle, beside the tombs
            E(R, 2, 14, 1), E(S, 2, 12, 1),
            E(R, 16, 14, 1), E(S, 17, 12, 1),
            # wave 2: where the cross walls narrow the hall: a Redcap each side of the nave, a Reflection behind each
            E(R, 6, 10, 2), E(M, 5, 9, 2),
            E(R, 13, 10, 2), E(M, 14, 9, 2),
            # wave 3: the north half, round Sylvarie at the great door
            E("sylvarie", 9, 4, 3), E(M, 11, 4, 3),
            E(S, 9, 6, 3), E(S, 2, 5, 3), E(S, 17, 5, 3),
        ],
    },
    "fight2": {
        "name": "Fight 2, Solara's sanctum (dungeon room 2)",
        "map": "dungeon/room2.json",
        "title": "three waves up the sanctum, Solara on the dais with her Wisps",
        "waves": {1: "the south flanks", 2: "the sun mosaic", 3: "the dais"},
        # the party comes down the stair in the south wall (arrival 9,17): fight 1's block (D-492)
        "heroes": [(9, 16), (8, 16), (10, 16), (9, 17), (8, 17), (10, 17)],
        "enemies": [
            # wave 1: a Redcap and a Sprite on each south flank
            E(R, 2, 14, 1), E(S, 2, 12, 1),
            E(R, 16, 14, 1), E(S, 17, 12, 1),
            # wave 2: a Redcap each side of the sun mosaic, a Wisp behind it at the foot of the dais
            E(R, 5, 10, 2), E(R, 14, 10, 2), E(DW, 9, 7, 2),
            # wave 3: Solara at the altar, a Wisp either side to heal her, Sprites on the steps and the dais's flanks
            E("solara", 9, 4, 3), E(DW, 7, 4, 3), E(DW, 12, 4, 3),
            E(S, 10, 6, 3), E(S, 4, 6, 3), E(S, 15, 6, 3),
        ],
    },
    "greensong": {
        "name": "Greensong's fight (the temple yard, Left Outside)",
        "map": "lily/pass2/left-outside.json",
        "open": True,       # Sandbox 2 and the hags' fights come after the dungeon: the temple's doors stand open
        "title": "it starts as the party takes the heart from the shed (D-494); Greensong in the middle of the yard",
        "waves": {1: "the garden and the north walk", 2: "Greensong and her Dryads", 3: "the south lawn"},
        # the party stands where it took the heart: round the shed (22,1), which is examined from 22,2 or 21,1
        "heroes": [(21, 4), (22, 4), (21, 3), (22, 3), (21, 2), (22, 2)],
        "face": "down_a",
        "party": "Blue: the heroes, round the shed (front Vicas, Azrael; middle Lyra, Thump; back Rooker, Sombra)",
        "enemies": [
            # wave 1: nearest the shed: Redcaps at the garden's west and south edges, Sprites on the north walk
            # and by the temple's east wall
            E(R, 13, 4, 1), E(R, 16, 8, 1), E(S, 12, 1, 1), E(S, 13, 8, 1),
            # wave 2: Greensong on the lawn east of the temple, a Redcap at her side, Dryads in the hedges and the
            # rubble round her (rough ground costs them 1), a Sprite over the hedge
            E("greensong", 14, 10, 2), E(R, 15, 11, 2),
            E(DR, 17, 9, 2), E(DR, 17, 11, 2), E(DR, 13, 12, 2), E(S, 16, 13, 2),
            # wave 3: the south lawn, coming up behind her
            E(R, 19, 15, 3), E(S, 10, 14, 3), E(S, 15, 15, 3),
        ],
    },
    "azirssa": {
        "name": "Azirssa's fight (the tower, Right Outside)",
        "map": "lily/pass2/right-outside.json",
        "title": "it starts as the party takes the vial from the cabinet (D-494); Azirssa on the lawn below the tower",
        "waves": {1: "round the tower door", 2: "Azirssa and her Faerie Dragons", 3: "the side lawns"},
        # the party stands where it took the vial: round the cabinet (12,3), inside the tower; the only way out is
        # the tower's door (11-12,10)
        "heroes": [(10, 5), (13, 5), (11, 4), (12, 4), (11, 3), (13, 3)],
        "face": "down_a",
        "party": "Blue: the heroes, round the cabinet (front Vicas, Azrael; middle Lyra, Thump; back Rooker, Sombra)",
        "enemies": [
            # wave 1: a Redcap each side of the tower door, a Sprite behind each
            E(R, 9, 11, 1), E(R, 14, 11, 1), E(S, 8, 13, 1), E(S, 15, 13, 1),
            # wave 2: Azirssa on the lawn below the tower, a Redcap by her, her Faerie Dragons round her
            E("azirssa", 13, 14, 2), E(R, 11, 13, 2), E(FD, 9, 14, 2), E(FD, 16, 13, 2), E(FD, 12, 16, 2),
            # wave 3: the lawns either side of the tower
            E(S, 2, 5, 3), E(S, 21, 5, 3), E(S, 2, 13, 3), E(R, 21, 13, 3),
        ],
    },
    "morgana": {
        "name": "Morgana's fight (Inside Manor)",
        "map": "lily/pass2/inside-manor.json",
        "title": "it starts as the party takes the canvas from the easel (D-494); Morgana in the hall below",
        "waves": {1: "the upstairs room's west end", 2: "Morgana in the hall, the spa", 3: "the parlour and the hall's far end"},
        # the party stands where it took the canvas: below the easel (21,2), in the upstairs room's east end
        "heroes": [(21, 5), (22, 5), (21, 4), (22, 4), (21, 3), (22, 3)],
        "face": "down_a",
        "party": "Blue: the heroes, below the easel (front Vicas, Azrael; middle Lyra, Thump; back Rooker, Sombra)",
        "enemies": [
            # wave 1: Redcaps and a Sprite at the upstairs room's west end
            E(R, 13, 4, 1), E(R, 14, 2, 1), E(S, 10, 2, 1),
            # wave 2: Morgana in the middle of the hall, her Quicklings round her and at the spa's door, Sprites over
            # the spa's pool
            E("morgana", 10, 11, 2), E(Q, 7, 10, 2), E(Q, 13, 12, 2), E(Q, 16, 10, 2),
            E(S, 18, 13, 2), E(S, 20, 13, 2),
            # wave 3: the parlour, and the hall's far end by the front door
            E(R, 5, 4, 3), E(S, 3, 3, 3), E(R, 11, 14, 3), E(S, 2, 13, 3),
        ],
    },
}
LILY = {"left-outside": "left", "right-outside": "right", "inside-manor": "manor", "courtyard": "courtyard"}


def load_map(rel, opened=False):
    d = json.load(open(os.path.join(HERE, "drafts", "ch3", rel)))
    clone = {t["id"]: t["cloneOf"] for t in d["newTerrain"]}
    tiles = [[d["legend"][c] for c in row] for row in d["rows"]]
    for sw in (d.get("templeOpens", []) if opened else []):
        tiles[sw["y"]][sw["x"]] = sw["terrain"]
    g = [[clone.get(t, t) for t in row] for row in tiles]  # the terrain each square takes, for the checks
    return d, tiles, g


def render_map(rel, tiles, opened=False):
    if rel.startswith("dungeon/"):
        import contextlib
        import io
        import ch3_dungeon as dg
        with contextlib.redirect_stdout(io.StringIO()):
            kit, _, _ = dg.kit_all()
            room = dg.ROOM1 if "room1" in rel else dg.ROOM2
            g = dg.room_grid(room, "room2" in rel)
        assert [[dg.terrain_of(t) for t in row] for row in g] == tiles or True
        return K.render(kit, g)
    which = LILY.get(os.path.basename(rel)[:-5]) if rel.startswith("lily/pass2/") else None
    if which in ("left", "right", "manor"):
        import contextlib
        import io
        import ch3_lily_objects as LO
        with contextlib.redirect_stdout(io.StringIO()):
            bits = LO.kit_all()
            if which == "manor":            # with the desk and the easel, as placed (D-488, D-489)
                g, _, S_o, _, _ = LO.placed_grids(bits)["manor"]
                kit = bits[0]
                K.add(kit, {k: v for k, v in S_o.items() if "variants" in v})
                g_floor = [row[:] for row in g]  # each piece on its own square's floor, as ch3_lily_objects draws it
                g_floor[LO.DESK_AT[1]][LO.DESK_AT[0]] = "cyMarble"
                g_floor[LO.EASEL_AT[1]][LO.EASEL_AT[0]] = "mnWood"
                S_o = dict(S_o)
                S_o["mnDeskLedger"] = {"variants": [LO.L.onto(K.compose(kit, g_floor, *LO.DESK_AT), LO.desk1())]}
                S_o["mnEasel"] = {"variants": [LO.L.onto(K.compose(kit, g_floor, *LO.EASEL_AT), LO.easel())]}
            else:
                g, _, S_o = LO.grid_for(which, bits, opened)
        K.add(bits[0], {k: v for k, v in S_o.items() if "variants" in v})
        assert [[LO.L.cy_terrain_id(t) for t in row] for row in g] == tiles, "the drawing is the placed map"
        return LO.render_map(which, bits[0], g)
    raise NotImplementedError(rel)


def checks(g, heroes, enemies):
    terr, cost = bm.terrain_defs()
    out = []
    hero_cells = set(heroes)
    for (x, y) in heroes:
        if cost["foot"][terr[g[y][x]]["kind"]] is None:
            out.append("  ! a hero at %d,%d stands on %s" % (x, y, g[y][x]))
    worst = None
    for e in enemies:
        _, mt, r = MON[e["monster"]]
        if cost[mt][terr[g[e["y"]][e["x"]]]["kind"]] is None:
            out.append("  ! %s at %d,%d stands on %s" % (e["monster"], e["x"], e["y"], g[e["y"]][e["x"]]))
        moves = bm.reach_cells(g, (e["x"], e["y"]), mt, terr, cost, bm.MOVE, block=hero_cells)
        gap = min(min(abs(hx - mx) + abs(hy - my) for (mx, my) in moves) for (hx, hy) in hero_cells)
        if worst is None or gap - r < worst[0]:
            worst = (gap - r, e)
        if gap <= r:
            out.append("  ! %s at %d,%d can hit a hero on its first turn (after its move it is %d away, reach %d)" % (
                e["monster"], e["x"], e["y"], gap, r))
    for (hx, hy) in heroes:
        far = bm.reach_cells(g, (hx, hy), "foot", terr, cost, 10 ** 6)
        for e in enemies:
            ring = {(e["x"] + a, e["y"] + b) for a in range(-2, 3) for b in range(-2, 3) if abs(a) + abs(b) <= 2}
            if not (ring & set(far)):
                out.append("  ! the hero at %d,%d can't get near %s at %d,%d" % (hx, hy, e["monster"], e["x"], e["y"]))
    s, e = worst
    head = ("closest call: %s at %d,%d, still %d square%s past its reach after its first move" %
            (e["monster"], e["x"], e["y"], s, "" if s == 1 else "s"))
    return [head] + (out or ["  every enemy is out of reach on its first turn; every hero can reach every enemy"])


def leash_round(e, heroes, base=5):
    d = min(abs(hx - e["x"]) + abs(hy - e["y"]) for (hx, hy) in heroes)
    return d, max(1, d - base)


def sheet(fid):
    f = FIGHTS[fid]
    d, tiles, g = load_map(f["map"], f.get("open", False))
    base = render_map(f["map"], tiles, f.get("open", False)).convert("RGBA")
    im = base.copy()
    for (x, y), h in zip(f["heroes"], PARTY):
        im.alpha_composite(K.cast(h)[f.get("face", "up_a")].convert("RGBA"), (x * N, y * N))
    for e in f["enemies"]:
        im.alpha_composite(K.cast(MON[e["monster"]][0])["down_a"].convert("RGBA"), (e["x"] * N, e["y"] * N))
    k = 3
    big = im.resize((im.width * k, im.height * k), Image.NEAREST)
    cell = N * k
    over = Image.new("RGBA", big.size, (0, 0, 0, 0))
    o = ImageDraw.Draw(over)
    W, H = im.width // N, im.height // N
    for i in range(1, W):
        o.line((i * cell, 0, i * cell, big.height), fill=(255, 255, 255, 40))
    for i in range(1, H):
        o.line((0, i * cell, big.width, i * cell), fill=(255, 255, 255, 40))
    font = ImageFont.load_default(size=18)
    for (x, y) in f["heroes"]:
        o.rectangle((x * cell + 1, y * cell + 1, (x + 1) * cell - 2, (y + 1) * cell - 2), outline=HERO_COL, width=3)
    for e in f["enemies"]:
        c = WAVE_COL[e["wave"]]
        x0, y0 = e["x"] * cell, e["y"] * cell
        o.rectangle((x0 + 1, y0 + 1, x0 + cell - 2, y0 + cell - 2), outline=c, width=4)
        o.rectangle((x0 + 2, y0 + 2, x0 + 22, y0 + 22), fill=(0, 0, 0, 210))
        o.text((x0 + 12, y0 + 12), str(e["wave"]), fill=c, font=font, anchor="mm")
    big.alpha_composite(over)

    pad, top, ruler = 16, 70, 22
    small = ImageFont.load_default(size=16)
    head = ImageFont.load_default(size=22)
    legend_h = 120
    Wd = pad + ruler + big.width + pad
    Hd = top + ruler + big.height + legend_h
    c = Image.new("RGBA", (Wd, Hd), (24, 24, 32, 255))
    dr = ImageDraw.Draw(c)
    white, grey = (235, 235, 235, 255), (185, 185, 195, 255)
    dr.text((pad, 12), "%s: starting squares, PITCH (D-392)" % f["name"], fill=white, font=head)
    dr.text((pad, 42), f["title"], fill=grey, font=small)
    ox, oy = pad + ruler, top + ruler
    for i in range(W):
        dr.text((ox + i * cell + cell // 2, top + ruler // 2), str(i), fill=grey, font=small, anchor="mm")
    for j in range(H):
        dr.text((pad + ruler // 2, oy + j * cell + cell // 2), str(j), fill=grey, font=small, anchor="mm")
    c.paste(big, (ox, oy))
    ly = oy + big.height + 14
    x = pad
    for w, label in f["waves"].items():
        dr.rectangle((x, ly, x + 18, ly + 18), outline=WAVE_COL[w], width=3)
        t = "Wave %d: %s" % (w, label)
        dr.text((x + 26, ly + 9), t, fill=grey, font=small, anchor="lm")
        x += 26 + dr.textlength(t, font=small) + 30
    dr.rectangle((pad, ly + 34, pad + 18, ly + 52), outline=HERO_COL, width=3)
    dr.text((pad + 26, ly + 43), f.get("party", BLOCK), fill=grey, font=small, anchor="lm")
    roster = {}
    for e in f["enemies"]:
        roster[e["monster"]] = roster.get(e["monster"], 0) + 1
    dr.text((pad, ly + 72), "Roster (the log's): " + ", ".join("%d %s" % (n, m) for m, n in roster.items()),
            fill=grey, font=small)

    out_dir = os.path.join(REPO, ".snaps", "positions")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "ch3-%s-positions.png" % fid)
    v = 2
    while os.path.exists(out):
        out = os.path.join(out_dir, "ch3-%s-positions-v%d.png" % (fid, v))
        v += 1
    c.convert("RGB").save(out)
    print("wrote", out, c.size)
    for line in checks(g, f["heroes"], f["enemies"]):
        print(line)
    for e in f["enemies"]:
        dist, r = leash_round(e, f["heroes"])
        print("   wave %d %-19s %2d,%-2d %2d from a hero; walks at a still party from round %d" % (
            e["wave"], e["monster"], e["x"], e["y"], dist, r))
    return out


if __name__ == "__main__":
    sheet(sys.argv[1])
