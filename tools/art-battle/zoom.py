"""Scratch: one frame of a hero, cropped and upscaled with a ruled grid (labels every 8 px).

    python3 -I zoom.py lyra idle 34 14 74 56 [k]   ->  out/zoom.png
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import bgrid as B  # noqa: E402

if __name__ == "__main__":
    mod, fr = sys.argv[1], sys.argv[2]
    x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
    k = int(sys.argv[7]) if len(sys.argv) > 7 else 8
    m = importlib.import_module(mod)
    g = m.frames()[fr]
    pal = dict(m.PAL, **getattr(m, "PREVIEW", {}))
    im = B.to_image(g, pal).crop((x0, y0, x1 + 1, y1 + 1))
    big = B.preview(im, k, grid=False)
    out = Image.new("RGBA", (big.width + 24, big.height + 14), (40, 42, 46, 255))
    out.alpha_composite(big, (24, 14))
    d = ImageDraw.Draw(out)
    for x in range(x0, x1 + 2):
        if x % 4 == 0:
            X = 24 + (x - x0) * k
            d.line([(X, 14), (X, out.height)], fill=(20, 20, 24, 255) if x % 8 == 0 else (70, 72, 78, 255))
            if x % 8 == 0:
                d.text((X + 1, 2), str(x), fill=(255, 255, 255, 255))
    for y in range(y0, y1 + 2):
        if y % 4 == 0:
            Y = 14 + (y - y0) * k
            d.line([(24, Y), (out.width, Y)], fill=(20, 20, 24, 255) if y % 8 == 0 else (70, 72, 78, 255))
            if y % 8 == 0:
                d.text((2, Y - 5), str(y), fill=(255, 255, 255, 255))
    out.save(os.path.join(HERE, "out", "zoom.png"))
    print(out.size)
