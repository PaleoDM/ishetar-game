"""Scratch check while drawing: the base (mirrored, as used) beside Lyra's three expressions at 8x and 2x.

    python3 -I cmp.py [out.png]
"""
import os
import sys

from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import pgrid as P  # noqa: E402
import sheet  # noqa: E402
import lyra  # noqa: E402

BASE_NAME = "sarah"


def base_images(mirror=True):
    nt, tk, cl = 0, 1, 2
    out = []
    for i in (nt, tk, cl):
        im = sheet.portrait(BASE_NAME, i).convert("RGB")
        out.append(ImageOps.mirror(im) if mirror else im)
    return out


def main(path):
    ims = lyra.images()
    ly = [ims[e] for e in lyra.EXPRS]
    k = 8
    gap = 8
    W = 4 * (48 * k + gap)
    Hh = 64 * k + gap + 64 * 2 + gap
    sheet_im = Image.new("RGB", (W, Hh), (30, 30, 36))
    tiles = [base_images()[0]] + ly
    for i, t in enumerate(tiles):
        sheet_im.paste(P.preview(t, k), (i * (48 * k + gap), 0))
    small = base_images() + ly
    for i, t in enumerate(small):
        sheet_im.paste(t.resize((96, 128), Image.NEAREST), (i * 104, 64 * k + gap))
        sheet_im.paste(t, (i * 56 + 700, 64 * k + gap))
    sheet_im.save(path)
    print(path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "cmp.png"))
