"""The positions sheet (D-392): a fight's map with today's enemy starts beside the PM's pitch, for the user's approval.

    python3 -I positions.py <encounter-id>   # writes .snaps/positions/<encounter-id>-positions.png (or the next free -vN), prints the checks

The pitch is in positions_pitches.py: the same roster, each enemy with its square and its wave. Once the user locks a pitch, the PM writes
its squares into the encounter file, and the fight's test pins them (Chapter 2: src/engine/chapter2Fights.test.ts).

The map is drawn with the approved Red Vale tiles (tools/art-tiles/redvale.py) and the game's own map sprites
(content/ishetar/art/sprites/<id>-map.json, frame down0). Heroes stand on the encounter's hero starts, in party order.
On the pitch, each enemy's square is outlined in its wave's colour. The checks are battlemaps.py's own (everyone on
ground they can enter, every hero can reach every enemy), plus the leash round (D-250): an enemy starts walking at the
party in the first round where a hero is within 5 + the round squares, if the party hasn't moved.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from kit import N, to_image, sprite_image  # noqa: E402
import redvale as rv  # noqa: E402
import battlemaps as bm  # noqa: E402
from positions_pitches import PITCH  # noqa: E402

CONTENT = os.path.join(REPO, "content", "ishetar")
WAVE_COL = {1: (235, 70, 60, 255), 2: (245, 160, 40, 255), 3: (240, 225, 70, 255), 4: (120, 200, 255, 255)}
def monster_reach(monster):
    """The gate's own measure (src/campaign/checks.ts monsterReach): the longest damaging or debuffing reach, an area's included."""
    ab = {a["id"]: a for a in json.load(open(os.path.join(CONTENT, "abilities.json")))}
    m = next(x for x in json.load(open(os.path.join(CONTENT, "monsters.json"))) if x["id"] == monster)
    best = 0
    for aid in m["abilities"]:
        a = ab.get(aid)
        if not a or a["verb"] not in ("damage", "debuff"):
            continue
        best = max(best, a["range"] if a["shape"] == "single" else a["range"] + 1 if a["shape"] == "cross" else a["range"] + 2)
    return best


def sprite(art):
    j = json.load(open(os.path.join(CONTENT, "art", "sprites", art + "-map.json")))
    return sprite_image(j["frames"]["down0"], j["palette"])


def art_of(monster):
    for m in json.load(open(os.path.join(CONTENT, "monsters.json"))):
        if m["id"] == monster:
            return m.get("art", monster)
    raise KeyError(monster)


SITE = {"helm-faced-pool": "redvale_pools", "braided-spear": "redvale_spear", "breached-hollow": "redvale_hollow",
        "great-pike-release": "redvale_kareth"}


def render_terrain(enc):
    """The approved tiles, from the map's own tool when it has one (a site's rocks, pool, farmhouse and so on)."""
    if enc["id"] in SITE:
        import importlib
        mod = importlib.import_module(SITE[enc["id"]])
        kit = mod.kit_all()[0]
        tile_of = getattr(mod, "TILE_OF", rv.TILE_OF)
    else:
        kit, tile_of = rv.kit_with_drafts(rv.build()), rv.TILE_OF
    grid = [[enc["legend"][c] for c in row] for row in enc["rows"]]
    g = [[tile_of.get(t, t) for t in row] for row in grid]
    H, W = len(g), len(g[0])
    im = Image.new("RGBA", (W * N, H * N), rv.BG + (255,))
    for y in range(H):
        for x in range(W):
            im.paste(to_image(rv.compose(kit, g, x, y, 0).rows(), rv.VPAL), (x * N, y * N))
    return im, grid


def panel(base, enc, enemies, waves, k=2):
    """The map at k x with heroes and enemies drawn, a faint grid, and (for the pitch) each enemy outlined by wave."""
    im = base.copy()
    for (hs, p) in zip(enc["heroStarts"], enc["party"]):
        im.alpha_composite(sprite(p["hero"]), (hs["x"] * N, hs["y"] * N))
    for e in enemies:
        im.alpha_composite(sprite(art_of(e["monster"])), (e["x"] * N, e["y"] * N))
    big = im.resize((im.width * k, im.height * k), Image.NEAREST)
    cell = N * k
    over = Image.new("RGBA", big.size, (0, 0, 0, 0))
    o = ImageDraw.Draw(over)
    for i in range(1, im.width // N):
        o.line((i * cell, 0, i * cell, big.height), fill=(255, 255, 255, 40))
    for i in range(1, im.height // N):
        o.line((0, i * cell, big.width, i * cell), fill=(255, 255, 255, 40))
    font = ImageFont.load_default(size=15)
    for (hs, p) in zip(enc["heroStarts"], enc["party"]):
        o.rectangle((hs["x"] * cell + 1, hs["y"] * cell + 1, (hs["x"] + 1) * cell - 2, (hs["y"] + 1) * cell - 2), outline=(110, 170, 255, 230), width=2)
    if waves:
        for e in enemies:
            c = WAVE_COL[e["wave"]]
            x0, y0 = e["x"] * cell, e["y"] * cell
            o.rectangle((x0 + 1, y0 + 1, x0 + cell - 2, y0 + cell - 2), outline=c, width=3)
            o.rectangle((x0 + 1, y0 + 1, x0 + 17, y0 + 17), fill=(0, 0, 0, 200))
            o.text((x0 + 9, y0 + 9), str(e["wave"]), fill=c, font=font, anchor="mm")
    big.alpha_composite(over)
    return big


def leash_round(e, heroes, base=5):
    d = min(abs(h["x"] - e["x"]) + abs(h["y"] - e["y"]) for h in heroes)
    return d, max(1, d - base)


def checks(name, grid, heroes, enemies):
    saved = dict(bm.REACH)
    bm.REACH.update({e["monster"]: monster_reach(e["monster"]) for e in enemies})
    bm.AMBUSH.add(name)
    try:
        return bm.check(name, grid, heroes, [{"x": e["x"], "y": e["y"], "monster": e["monster"]} for e in enemies], [])
    finally:
        bm.REACH.clear(), bm.REACH.update(saved)
        bm.AMBUSH.discard(name)


def main(eid):
    enc = json.load(open(os.path.join(CONTENT, "encounters", eid + ".json")))
    pitch = PITCH[eid]
    today = enc["enemies"]
    from collections import Counter
    assert Counter(e["monster"] for e in today) == Counter(e["monster"] for e in pitch["enemies"]), "the pitch must keep the roster"
    assert len({(e["x"], e["y"]) for e in pitch["enemies"]}) == len(pitch["enemies"]), "two enemies on one square"
    base, grid = render_terrain(enc)
    left = panel(base, enc, today, False)
    right = panel(base, enc, pitch["enemies"], True)
    small = ImageFont.load_default(size=16)
    head = ImageFont.load_default(size=20)
    pad, gap, top = 16, 28, 64
    W = pad + left.width + gap + right.width + pad
    legend_h = 40
    H = top + left.height + legend_h + pad
    c = Image.new("RGBA", (W, H), rv.BG + (255,))
    d = ImageDraw.Draw(c)
    white, grey = (235, 235, 235, 255), (180, 180, 190, 255)
    d.text((pad, 10), "%s: enemy starting positions (D-392)" % enc["name"], fill=white, font=head)
    d.text((pad, top - 24), "TODAY", fill=white, font=head)
    d.text((pad + left.width + gap, top - 24), "PITCH: " + pitch["title"], fill=white, font=head)
    c.paste(left, (pad, top))
    c.paste(right, (pad + left.width + gap, top))
    x = pad + left.width + gap
    ly = top + right.height + 12
    for w, label in pitch["waves"].items():
        d.rectangle((x, ly, x + 16, ly + 16), outline=WAVE_COL[w], width=3)
        d.text((x + 24, ly + 8), "Wave %d: %s" % (w, label), fill=grey, font=small, anchor="lm")
        x += 24 + d.textlength("Wave %d: %s" % (w, label), font=small) + 28
    d.text((pad, ly + 8), "Blue squares: the heroes' starts (unchanged). Same roster, same map.", fill=grey, font=small, anchor="lm")
    os.makedirs(os.path.join(REPO, ".snaps", "positions"), exist_ok=True)
    # never overwrite a sheet: an approved one is the record the log points at, so a new draft takes the next free -vN
    out = os.path.join(REPO, ".snaps", "positions", eid + "-positions.png")
    v = 2
    while os.path.exists(out):
        out = os.path.join(REPO, ".snaps", "positions", "%s-positions-v%d.png" % (eid, v))
        v += 1
    c.convert("RGB").save(out)
    print("wrote", out, c.size)
    for label, ens in (("today", today), ("pitch", pitch["enemies"])):
        print("--", label)
        for line in checks(eid, grid, enc["heroStarts"], ens):
            print(line)
        rounds = Counter()
        for e in ens:
            dist, r = leash_round(e, enc["heroStarts"])
            rounds[r] += 1
        print("   walks at the party from round (if the party stands still):", dict(sorted(rounds.items())))
    for e in pitch["enemies"]:
        dist, r = leash_round(e, enc["heroStarts"])
        print("   pitch wave %d %-17s %2d,%-2d  %-10s %2d from a hero, round %d" % (e["wave"], e["monster"], e["x"], e["y"], grid[e["y"]][e["x"]], dist, r))


if __name__ == "__main__":
    main(sys.argv[1])
