"""The winged Azrael up-view fix: old and new up A / up B at 8x, 4x and 1x, and on grass.

    python3 -I present_upfix.py <old winged strip.png>   ->  ishetar/.snaps/art/map/azrael-winged-up-fix.png
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import azrael as Z  # noqa: E402
import grid as G  # noqa: E402
from present import BG, DIM, F, FM, FS, INK, patch  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(GAME, ".snaps", "art", "map", "azrael-winged-up-fix.png")


def main(old_strip):
    old = Image.open(old_strip).convert("RGBA")
    wf = Z.build_winged()
    olds = [old.crop((i * 24, 0, i * 24 + 24, 24)) for i in (0, 1)]
    news = [G.to_image(wf[k], Z.PAL) for k in ("up_a", "up_b")]
    W, H = 1700, 800
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    x0 = 32
    d.text((x0, 14), "Winged Azrael, up-view fix: in the back view the wings now sprout from his shoulder blades and lie over his cloak and hair (old: behind him)", fill=INK, font=F)
    d.text((x0, 38), "Only up A and up B changed; the other six winged frames are byte-identical to the approved set.", fill=DIM, font=FS)
    y = 66
    cells = [("old up A", olds[0]), ("old up B", olds[1]), ("new up A", news[0]), ("new up B", news[1])]
    for i, (lab, im) in enumerate(cells):
        x = x0 + i * (192 + 24)
        d.text((x, y), lab + ", 8x", fill=INK, font=FS)
        sheet.alpha_composite(G.preview(im, 8), (x, y + 18))
        sheet.alpha_composite(G.preview(im, 4, grid=False), (x, y + 18 + 192 + 26))
        d.text((x, y + 18 + 192 + 8), "4x", fill=DIM, font=FM)
        sheet.alpha_composite(im, (x + 110, y + 18 + 192 + 26))
        d.text((x + 110, y + 18 + 192 + 8), "1x", fill=DIM, font=FM)
    gx = x0 + 4 * (192 + 24) + 10
    d.text((gx, y), "On 3x3 grass, 1x and 4x: old up A, new up A, new up B", fill=INK, font=FS)
    for i, im in enumerate((olds[0], news[0], news[1])):
        p = patch(im)
        sheet.alpha_composite(p, (gx + i * 84, y + 18))
        sheet.alpha_composite(p.resize((288, 288), Image.NEAREST), (gx + (i % 2) * 300, y + 110 + (i // 2) * 300))
    d.text((gx, y + 100), "old up A (4x)", fill=DIM, font=FM)
    d.text((gx + 300, y + 100), "new up A (4x)", fill=DIM, font=FM)
    d.text((gx, y + 400), "new up B (4x)", fill=DIM, font=FM)
    sheet.save(OUT)
    print("wrote", OUT, sheet.size)


if __name__ == "__main__":
    main(sys.argv[1])
