"""Review sheet for a hero's map-sprite reskin: the hero and the SF2 base at 8x, 4x and 1x, the hero on
the grass patch, the approved design at 1x, 4x and 8x with its source art, and the measure.py table
with the base-overlap check.

    python3 -I present_hero.py rooker      ->  ishetar/.snaps/art/map/rooker-map-pass1.png

Each hero is one entry in HEROES. The base frames and the design sources are read at run time and
only shown for comparison; the sheet lives in .snaps/ (outside git).
"""
import contextlib
import importlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import base as B  # noqa: E402
import grid as G  # noqa: E402
import measure as M  # noqa: E402
from present import BG, DIM, F, FM, FS, INK, LABELS, mono, patch, strip_of  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(GAME, ".."))
OLD = os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets")

HEROES = {
    "rooker": {
        "module": "rooker", "base": ("sir-astral", 0), "base_name": "Sir Astral",
        "ref": os.path.join(GAME, ".snaps", "art", "ref-rooker.png"),
        "portrait": os.path.join(OLD, "Character Portraits", "Rooker Portrait.png"),
        "sprites": [os.path.join(OLD, "Character Sprites", "Rooker %s.png" % d) for d in ("South", "East", "North", "West")],
        "title": "Rooker map sprite, reskin pass 1 (24x24, SF2 order). Base body: Shining Force II Sir Astral, class row 0 (pose, proportions, walk timing only)",
        "note": "Repainted: floppy light-blue star hat with its tip drooping the other way, long grey hair and beard, white staring eyes over grey bags, navy star robe, bony casting hands with gold nails and a ring; the staff is gone.",
    },
    "azrael": {
        "module": "azrael", "base": ("bowie", 0), "base_name": "Bowie",
        "ref": os.path.join(GAME, ".snaps", "art", "ref-azrael.png"),
        "portrait": os.path.join(OLD, "Character Portraits", "Azrael Portrait.png"),
        "sprites": [os.path.join(OLD, "Character Sprites", "Azrael %s.png" % d) for d in ("South", "East", "North", "West")],
        "title": "Azrael map sprite, reskin pass 1, no wings (24x24, SF2 order). Base body: Shining Force II Bowie, class row 0 (pose, proportions, walk timing only)",
        "note": "Repainted: spiky bright-blue hair, red eyes, pale skin, dark segmented armour with a gold buckle on a brown belt, a dark cloak with the hood down, a cyan psychic blade held low in the other hand. Wings come later (level 6, on Luke).",
    },
}


def crop_alpha(im):
    return im.crop(im.getchannel("A").getbbox())


def main(hero):
    h = HEROES[hero]
    mod = importlib.import_module(h["module"])
    fr = mod.build()
    frames = [G.to_image(fr[k], mod.PAL) for k in mod.ORDER]
    name, row = h["base"]
    base = [B.base_image(name, row, f) for f in range(8)]
    hs, bs = strip_of(frames), strip_of(base)
    tmp = os.path.join(HERE, "out", "%s-map.png" % hero)
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    hs.save(tmp)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        M.report([tmp])
        M.base_overlap(tmp, name, row)
    table = buf.getvalue().rstrip().split("\n")

    W, H = 1660, 1700
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    x0 = 32
    d.text((x0, 14), h["title"], fill=INK, font=F)
    d.text((x0, 38), h["note"], fill=DIM, font=FS)
    y = 66
    for title, im in (("%s, pass 1: 8x" % hero.capitalize(), hs), ("Base: %s r%d (SEGA, reference only, not shipped): 8x" % (h["base_name"], row), bs)):
        d.text((x0, y), title, fill=INK, font=FS)
        y += 18
        sheet.alpha_composite(G.preview(im, 8), (x0, y))
        for i, lab in enumerate(LABELS):
            d.text((x0 + i * 192 + 4, y + 194), lab, fill=DIM, font=FM)
        y += 192 + 22
    d.text((x0, y), "4x: %s (left), base (right)" % hero.capitalize(), fill=INK, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(hs, 4, grid=False), (x0, y))
    sheet.alpha_composite(G.preview(bs, 4, grid=False), (x0 + 768 + 32, y))
    y += 96 + 16

    top = y
    d.text((x0, y), "1x: %s, base" % hero.capitalize(), fill=INK, font=FS)
    sheet.alpha_composite(G.preview(hs, 1, grid=False), (x0, y + 22))
    sheet.alpha_composite(G.preview(bs, 1, grid=False), (x0 + 200, y + 22))
    d.text((x0, y + 60), "On 3x3 grass (an original stand-in tile): 1x and 4x", fill=INK, font=FS)
    p = patch(frames[6])
    sheet.alpha_composite(p, (x0, y + 82))
    sheet.alpha_composite(p.resize((288, 288), Image.NEAREST), (x0 + 90, y + 82))
    sheet.alpha_composite(patch(frames[3]), (x0, y + 162))
    d.text((x0, y + 238), "right B, 1x", fill=DIM, font=FM)

    dx = x0 + 420
    d.text((dx, y), "Design: the first-pass reference (ref-%s) at 1x, 4x, 8x; the old game's sprites and the player's portrait" % hero, fill=INK, font=FS)
    ref = Image.open(h["ref"]).convert("RGBA")
    pane = Image.new("RGBA", ref.size, (200, 204, 210, 255))
    pane.alpha_composite(ref)
    sheet.alpha_composite(pane, (dx, y + 22))
    sheet.alpha_composite(pane.resize((256, 256), Image.NEAREST), (dx + 76, y + 22))
    sheet.alpha_composite(pane.resize((512, 512), Image.NEAREST), (dx + 344, y + 22))
    sx = dx + 344 + 512 + 16
    for i, sp in enumerate(h["sprites"]):
        im = crop_alpha(Image.open(sp).convert("RGBA"))
        im = im.resize((im.width * 160 // im.height, 160), Image.LANCZOS)
        cell = Image.new("RGBA", (im.width + 8, 168), (200, 204, 210, 255))
        cell.alpha_composite(im, (4, 4))
        sheet.alpha_composite(cell, (sx + (i % 2) * 120, y + 22 + (i // 2) * 176))
    por = Image.open(h["portrait"]).convert("RGBA").resize((232, 232), Image.LANCZOS)
    sheet.alpha_composite(por, (sx, y + 22 + 352 + 8))
    sheet.alpha_composite(G.preview(frames[6], 4, grid=False), (dx + 76, y + 290))
    d.text((dx + 76, y + 392), "%s down A, 4x" % hero.capitalize(), fill=DIM, font=FM)
    sheet.alpha_composite(frames[6], (dx, y + 100))
    d.text((dx, y + 128), "%s, 1x" % hero.capitalize(), fill=DIM, font=FM)

    ty = top + 400
    d.text((x0, ty), "measure.py (a check, not a score)", fill=INK, font=FS)
    mf = mono()
    lines = table[2:]
    for i, line in enumerate(lines):
        d.text((x0, ty + 20 + i * 15), line, fill=INK, font=mf)
    bottom = max(ty + 20 + len(lines) * 15 + 20, top + 22 + 352 + 8 + 232 + 20)
    sheet = sheet.crop((0, 0, W, min(H, bottom)))
    out = os.path.join(GAME, ".snaps", "art", "map", "%s-map-pass1.png" % hero)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    print("wrote", out, sheet.size)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "rooker")
