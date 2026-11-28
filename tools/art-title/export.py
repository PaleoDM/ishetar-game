"""Exports the user's original "Defenders of Ishetar" title art for the art pack (D-134, Q-22).

    python3 -I export.py        # writes content/ishetar/art/sprites/title-defenders.json

Source (read-only): Archive/Ishetar Web Game/ishetar-game/public/assets/title_screen.png, 1536x1024.
It is fitted to the 256x224 screen with its aspect kept (256x171, centred), and its own black background
fills the bars above and below. The picture is reduced to 64 colours on the 15-bit grid and stored as
keyed rows, like the pack's other pixel data; the art pack draws it as the `title-backdrop`.
"""
import json
import os
import string

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(ROOT, "Archive", "Ishetar Web Game", "ishetar-game", "public", "assets", "title_screen.png")
DEST = os.path.normpath(os.path.join(HERE, "..", "..", "content", "ishetar", "art", "sprites", "title-defenders.json"))
W, H = 256, 224
COLOURS = 64
KEYS = string.ascii_letters + string.digits + "!@%&*+="


def main():
    im = Image.open(SRC).convert("RGB")
    h = round(W * im.height / im.width)  # 171
    fitted = im.resize((W, h), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), (0, 0, 0))
    top = (H - h) // 2
    canvas.paste(fitted, (0, top))
    q = canvas.quantize(colors=COLOURS, method=Image.MEDIANCUT, dither=Image.NONE)
    pal = q.getpalette()[: 3 * COLOURS]
    # snap each colour to the 15-bit grid (5 bits per channel), black stays black
    snapped = []
    for i in range(COLOURS):
        r, g, b = pal[3 * i: 3 * i + 3]
        snapped.append(tuple(min(248, (c + 4) // 8 * 8) for c in (r, g, b)))
    used = sorted(set(q.getdata()))
    assert len(used) <= len(KEYS)
    key_of = {idx: KEYS[n] for n, idx in enumerate(used)}
    rows = ["".join(key_of[q.getpixel((x, y))] for x in range(W)) for y in range(H)]
    palette = {key_of[i]: "#%02X%02X%02X" % snapped[i] for i in used}
    with open(DEST, "w") as f:
        json.dump({"id": "title-defenders", "width": W, "height": H, "source": "Archive/.../title_screen.png (user's art)", "palette": palette, "rows": rows}, f)
        f.write("\n")
    print("wrote", DEST, len(palette), "colours")


if __name__ == "__main__":
    main()
