"""Q-36 review images: each Chapter 1 battle map beside the user's painted original, written to
ishetar/.snaps/art/battlemaps/<id>-vs-original.png (outside git), and a 1x copy (<id>-vs-original-1x.png) for the
master review sheet.

    python3 -I sidebyside.py ORIGINAL_DIR [id ...]

ORIGINAL_DIR is the original game's folder (its public/assets/maps/*.png are read for display only). Ours is drawn
from the exported tiles with the units' map sprites in place (heroes, enemies, props), at 2x. The painting is cropped
to the window this map keeps (battlemaps.py) and scaled to the same height.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402
from kit import N, sprite_image  # noqa: E402
import mock  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, ".snaps", "art", "battlemaps")
SPR = os.path.join(ROOT, "content", "ishetar", "art", "sprites")
CATALOG = json.load(open(os.path.join(ROOT, "content", "ishetar", "art", "catalog.json")))
MONSTERS = {m["id"]: m for m in json.load(open(os.path.join(ROOT, "content", "ishetar", "monsters.json")))}
# painting, window (x0, y0, x1, y1) in the original's cells, and a note on what changed
ORIG = {
    "south-gate": ("south_gate", (5, 5, 26, 31), "ours: 21x26. The wall, its gate and towers moved up to the top (note 12); the field below is the original's rows 20-30."),
    "ogre-toll": ("hunting_paths", (6, 7, 26, 31), "ours: 20x24, the original's window x 6-25, y 7-30 (notes 11, 20)."),
    "oracles-shrine": ("quetzi_shrine", (0, 0, 24, 16), "ours: 24x16. The shrine and its people moved to the far side (note 23); the painting is the original's layout."),
    "hellhound-den": ("hellhound_cave", (0, 0, 16, 16), "ours: 16x18, two rows deeper (note 33); the painting is the original's 16x16."),
    "maple-tree": ("maple_tree", (0, 0, 24, 16), "ours: 24x16, the original's grid; the pond is wadeable (difficult), not a wall (note 37)."),
}


FACING = {  # (heroes, enemies) facing per map, as the original set them
    "south-gate": ("down", "up"), "ogre-toll": ("up", "down"), "oracles-shrine": ("right", "left"),
    "hellhound-den": ("up", "down"), "maple-tree": ("left", "down"),
}


def sprite_for(art, facing):
    p = os.path.join(SPR, art + "-map.json")
    if not os.path.exists(p):
        return None
    j = json.load(open(p))
    return sprite_image(j["frames"][facing + "0"], j["palette"])


def render(name, S):
    g, m = mock.load_map(name)
    im = mock.render_map(S, g).convert("RGBA")
    hf, ef = FACING[name]
    party = [p["hero"] for p in m.get("party", [])] or ["vicas", "azrael", "lyra", "thump", "rooker"]
    things = [(party[i % len(party)], p, hf, False) for i, p in enumerate(m["heroStarts"])]
    things += [(MONSTERS[e["monster"]]["art"], e, ef, False) for e in m["enemies"]]
    things += [(p["art"], p, "down", True) for p in m.get("props", [])]
    for art, p, facing, lying in things:
        s = sprite_for(art, facing)
        if s is None:
            continue
        if lying:
            s = s.rotate(90, expand=True)
        im.alpha_composite(s, (p["x"] * N, p["y"] * N))
    return im


def main(orig_dir, names):
    os.makedirs(OUT, exist_ok=True)
    S = mock.load_exported()
    for name in names:
        src, (x0, y0, x1, y1), note = ORIG[name]
        ours = render(name, S)
        ours = ours.resize((ours.width * 2, ours.height * 2), Image.NEAREST)
        paint = Image.open(os.path.join(orig_dir, "public", "assets", "maps", src + ".png")).convert("RGBA")
        cw = paint.width / json.load(open(os.path.join(ROOT, "tools", "original-ref", "grids", src + ".json")))["gridWidth"]
        paint = paint.crop((int(x0 * cw), int(y0 * cw), int(x1 * cw), int(y1 * cw)))
        h = ours.height
        paint = paint.resize((int(paint.width * h / paint.height), h), Image.LANCZOS)
        pad = 12
        canvas = Image.new("RGBA", (ours.width + paint.width + pad * 3, h + pad * 2 + 18), (24, 20, 32, 255))
        canvas.alpha_composite(ours, (pad, pad + 18))
        canvas.alpha_composite(paint, (ours.width + pad * 2, pad + 18))
        d = ImageDraw.Draw(canvas)
        d.text((pad, 4), "%s (ours, 2x) | the original's painting  --  %s" % (name, note), fill=(230, 230, 230))
        out = os.path.join(OUT, "%s-vs-original.png" % name)
        canvas.convert("RGB").save(out)
        print("wrote", out, canvas.size)
        # the same pair at 1x, for the master review sheet (tools/art-review/status.json shows it unscaled)
        one = render(name, S)
        p1 = paint.resize((int(paint.width * one.height / paint.height), one.height), Image.LANCZOS)
        small = Image.new("RGBA", (one.width + p1.width + 6, one.height), (24, 20, 32, 255))
        small.alpha_composite(one, (0, 0))
        small.alpha_composite(p1, (one.width + 6, 0))
        small.convert("RGB").save(os.path.join(OUT, "%s-vs-original-1x.png" % name))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or list(ORIG))
