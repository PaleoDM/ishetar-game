"""Scratch: sprites at kx with a row/column ruler every 4 px (labels every 8), for reading measurements
by eye. Writes out/ruler-<tag>.png.

    python3 -I ruler.py tag sarah:8 kazin:0 ...       # SF2 sprites by sheet:index
    python3 -I ruler.py tag path/to/frame.png ...     # or our own frames
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import sheets as S  # noqa: E402


def ruled(im, k=5, label=""):
    w, h = im.size
    big = Image.new("RGBA", (w * k + 30, h * k + 30), (96, 104, 112, 255))
    big.alpha_composite(im.resize((w * k, h * k), Image.NEAREST), (26, 26))
    d = ImageDraw.Draw(big)
    for x in range(0, w + 1, 4):
        c = (30, 32, 36, 255) if x % 8 == 0 else (70, 74, 80, 255)
        d.line([(26 + x * k, 26), (26 + x * k, 26 + h * k)], fill=c)
        if x % 8 == 0:
            d.text((26 + x * k + 1, 14), str(x), fill=(255, 255, 255, 255))
    for y in range(0, h + 1, 4):
        c = (30, 32, 36, 255) if y % 8 == 0 else (70, 74, 80, 255)
        d.line([(26, 26 + y * k), (26 + w * k, 26 + y * k)], fill=c)
        if y % 8 == 0:
            d.text((2, 26 + y * k - 5), str(y), fill=(255, 255, 255, 255))
    d.text((26, 2), label, fill=(255, 255, 0, 255))
    return big


if __name__ == "__main__":
    tag, specs = sys.argv[1], sys.argv[2:]
    k = 5
    ims = []
    for sp in specs:
        if ":" in sp and not sp.endswith(".png"):
            n, i = sp.split(":")
            ims.append(ruled(S.sprite_image(n, int(i)), k, sp))
        else:
            ims.append(ruled(Image.open(sp).convert("RGBA"), k, os.path.basename(sp)))
    W = sum(im.width + 10 for im in ims)
    H = max(im.height for im in ims)
    out = Image.new("RGBA", (W, H), (60, 64, 70, 255))
    x = 0
    for im in ims:
        out.alpha_composite(im, (x, 0))
        x += im.width + 10
    p = os.path.join(HERE, "out", "ruler-%s.png" % tag)
    out.save(p)
    print(p, out.size)
