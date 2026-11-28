"""Study board: every battle sprite on chosen sheets, cropped, numbered and upscaled on a flat ground,
standing on a common feet line per sheet. Writes out/board-<names>.png (scratch, outside git).

    python3 -I board.py sarah karna frayja 3
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import sheets as S  # noqa: E402


def board(names, k=3, only=None):
    rows = []
    for n in names:
        ims = [(s["i"], S.sprite_image(n, s["i"])) for s in S.sprites(n) if only is None or s["i"] in only]
        rows.append((n, ims))
    W = max(sum(im.width * k + 12 for _, im in ims) for _, ims in rows) + 20
    H = sum(max(im.height for _, im in ims) * k + 30 for _, ims in rows) + 10
    out = Image.new("RGBA", (W, H), (96, 104, 112, 255))
    d = ImageDraw.Draw(out)
    y = 6
    for n, ims in rows:
        h = max(im.height for _, im in ims) * k
        x = 10
        for i, im in ims:
            big = im.resize((im.width * k, im.height * k), Image.NEAREST)
            out.alpha_composite(big, (x, y + 16 + h - big.height))
            d.text((x, y), "%s %d (%dx%d)" % (n, i, im.width, im.height), fill=(255, 255, 255, 255))
            x += big.width + 12
        y += h + 30
    p = os.path.join(HERE, "out", "board-%s.png" % "-".join(names))
    out.save(p)
    print(p, out.size)


if __name__ == "__main__":
    a = sys.argv[1:]
    k = int(a[-1]) if a and a[-1].isdigit() else 3
    names = [x for x in a if not x.isdigit()]
    board(names, k)
