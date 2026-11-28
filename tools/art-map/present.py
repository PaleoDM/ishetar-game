"""Presentation sheet for the map-sprite reskin: the base frames, Lyra's frames and the approved Lyra
design at 1x, 4x and 8x, the measure.py table, and Lyra on a 3x3 grass patch at 1x and 4x.

    python3 -I present.py      ->  ishetar/.snaps/art/map/lyra-map-reskin-pass1.png

The base frames are read from the local reference sheet at run time and only shown for comparison;
the sheet lives in .snaps/ (outside git).
"""
import contextlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import base as B  # noqa: E402
import grid as G  # noqa: E402
import lyra as L  # noqa: E402
import measure as M  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(GAME, ".snaps", "art", "map", "lyra-map-reskin-pass1.png")
DESIGN = os.path.join(GAME, ".snaps", "art", "ref-lyra.png")  # the approved reference (D-091), 64x64
BASE = ("karna", 0)
BG, INK, DIM = (88, 94, 104, 255), (236, 236, 228, 255), (170, 176, 186, 255)
LABELS = ["up A", "up B", "right A", "right B", "left A", "left B", "down A", "down B"]


def font(n):
    try:
        return ImageFont.load_default(size=n)
    except TypeError:
        return ImageFont.load_default()


F, FS, FM = font(18), font(13), font(12)


def mono():
    for p in ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, 12)
    return FM


def grass_tile():
    """An original 24x24 grass tile in the SF2 manner: flat mid green, a few dark tufts, lit blade tips."""
    g, gd, gl = (72, 152, 56, 255), (40, 104, 40, 255), (120, 192, 80, 255)
    im = Image.new("RGBA", (24, 24), g)
    px = im.load()
    tufts = [(3, 4), (14, 2), (8, 11), (19, 9), (2, 17), (12, 19), (20, 18), (16, 13)]
    for x, y in tufts:
        for dx, dy, c in ((0, 0, gd), (-1, -1, gd), (1, -1, gd), (0, -1, gl), (-1, -2, gl), (1, -2, gl)):
            px[(x + dx) % 24, (y + dy) % 24] = c
    return im


def patch(sprite):
    im = Image.new("RGBA", (72, 72))
    t = grass_tile()
    for j in range(3):
        for i in range(3):
            im.alpha_composite(t, (i * 24, j * 24))
    im.alpha_composite(sprite, (24, 24))
    return im


def strip_of(frames):
    im = Image.new("RGBA", (24 * len(frames), 24))
    for i, f in enumerate(frames):
        im.alpha_composite(f, (i * 24, 0))
    return im


def main():
    fr = L.build()
    lyra = [G.to_image(fr[k], L.PAL) for k in L.ORDER]
    base = [B.base_image(BASE[0], BASE[1], f) for f in range(8)]
    ls, bs = strip_of(lyra), strip_of(base)
    tmp = os.path.join(HERE, "out", "lyra-map.png")
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    ls.save(tmp)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        M.report([tmp])
        M.base_overlap(tmp, BASE[0], BASE[1])
    table = buf.getvalue().rstrip().split("\n")

    W, H = 1600, 1560
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    x0 = 32
    d.text((x0, 16), "Lyra map sprite, reskin pass 1 (24x24, SF2 order). Base body: Shining Force II Karna, class row 0 (pose, proportions, walk timing only)", fill=INK, font=F)
    d.text((x0, 40), "Everything that makes a character is repainted: copper bob and long elf ears, white surcoat with the gold sun over grey mail, slim gold pauldrons, belt, boots, the sun-headed morningstar, an 11-colour palette.", fill=DIM, font=FS)

    y = 70
    for title, im in (("Lyra, pass 1: 8x", ls), ("Base: Karna r0 (SEGA, reference only, not shipped): 8x", bs)):
        d.text((x0, y), title, fill=INK, font=FS)
        y += 18
        sheet.alpha_composite(G.preview(im, 8), (x0, y))
        for i, lab in enumerate(LABELS):
            d.text((x0 + i * 192 + 4, y + 194), lab, fill=DIM, font=FM)
        y += 192 + 22

    d.text((x0, y), "4x: Lyra (left), base (right)", fill=INK, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(ls, 4, grid=False), (x0, y))
    sheet.alpha_composite(G.preview(bs, 4, grid=False), (x0 + 768 + 32, y))
    y += 96 + 16

    # 1x strips, the grass patch, and the approved design at 1x / 4x / 8x
    top = y
    d.text((x0, y), "1x: Lyra, base", fill=INK, font=FS)
    sheet.alpha_composite(G.preview(ls, 1, grid=False), (x0, y + 22))
    sheet.alpha_composite(G.preview(bs, 1, grid=False), (x0 + 200, y + 22))
    d.text((x0, y + 60), "On 3x3 grass (an original stand-in tile): 1x and 4x", fill=INK, font=FS)
    p = patch(lyra[6])
    sheet.alpha_composite(p, (x0, y + 82))
    sheet.alpha_composite(p.resize((288, 288), Image.NEAREST), (x0 + 90, y + 82))
    pb = patch(lyra[3])
    sheet.alpha_composite(pb, (x0, y + 162))

    dx = x0 + 420
    d.text((dx, y), "Approved design (ref-lyra, D-091): 1x, 4x, 8x", fill=INK, font=FS)
    des = Image.open(DESIGN).convert("RGBA")
    pane = Image.new("RGBA", (64, 64), (200, 204, 210, 255))
    pane.alpha_composite(des)
    sheet.alpha_composite(pane, (dx, y + 22))
    sheet.alpha_composite(pane.resize((256, 256), Image.NEAREST), (dx + 76, y + 22))
    sheet.alpha_composite(pane.resize((512, 512), Image.NEAREST), (dx + 344, y + 22))
    sheet.alpha_composite(G.preview(lyra[6], 4, grid=False), (dx + 76, y + 290))
    sheet.alpha_composite(G.preview(lyra[6], 8, grid=False), (dx + 870, y + 22))
    sheet.alpha_composite(G.preview(lyra[6], 1, grid=False), (dx, y + 100))
    d.text((dx + 870, y + 220), "Lyra down A, 8x", fill=DIM, font=FM)
    d.text((dx + 76, y + 392), "Lyra down A, 4x", fill=DIM, font=FM)
    d.text((dx, y + 128), "Lyra, 1x", fill=DIM, font=FM)
    d.text((x0 + 76, y + 200), "right B, 1x", fill=DIM, font=FM)

    # the measure.py table
    ty = top + 390
    d.text((x0, ty), "measure.py (a check, not a score)", fill=INK, font=FS)
    mf = mono()
    for i, line in enumerate(table[2:]):
        d.text((x0, ty + 20 + i * 15), line, fill=INK, font=mf)
    bottom = ty + 20 + len(table) * 15
    sheet = sheet.crop((0, 0, W, min(H, max(bottom + 20, top + 560))))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sheet.save(OUT)
    print("wrote", OUT, sheet.size)


if __name__ == "__main__":
    main()
