"""Ambrosia's size pitch (Chapter 3; D-420): three sizes for the awakened Sun Tree in the Restful Lily's gardens,
each as a flat block silhouette standing on the game's own grass tile beside Lyra (approved), at 3x and at 1x.
No finished drawing: a gold canopy and an olive trunk in flat colour with the outline, only to judge the size. He
doesn't walk, so each size is one standing object.

    python3 -I pitch_ambrosia_size.py      ->  ishetar/.snaps/art/map/ambrosia-size-pitch.png (never overwrites)

The sizes, in whole tiles (24 px): A 2 x 3 (48 x 72 px), B 3 x 4 (72 x 96 px), C 4 x 5 (96 x 120 px).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

from present import BG, DIM, F, FM, INK  # noqa: E402
from present_townsfolk import hero, tile  # noqa: E402

SHEETS = os.path.abspath(os.path.join(HERE, "..", "..", ".snaps", "art", "map"))
T = 24
SIZES = [("A", 2, 3), ("B", 3, 4), ("C", 4, 5)]
CANOPY, CANOPY_SHADE, TRUNK, TRUNK_SHADE, OUTLINE = (224, 176, 64), (176, 128, 40), (140, 120, 56), (96, 80, 36), (0, 0, 0)


def silhouette(w, h):
    """A flat block tree, w x h tiles: a rounded canopy over the top 60%, a trunk with a root flare below it.
    Two flat tones each (light on the left half) so the masses read; no detail."""
    W, H = w * T, h * T
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    canopy_h = int(H * 0.6)
    trunk_w = max(8, W // 3)
    tx0 = (W - trunk_w) // 2
    # trunk and root flare, down to the bottom row
    d.rectangle((tx0, canopy_h - 6, tx0 + trunk_w - 1, H - 2), fill=TRUNK)
    d.polygon([(tx0 - W // 8, H - 2), (tx0, H - 2 - H // 10), (tx0, H - 2)], fill=TRUNK)
    d.polygon([(tx0 + trunk_w - 1 + W // 8, H - 2), (tx0 + trunk_w - 1, H - 2 - H // 10), (tx0 + trunk_w - 1, H - 2)],
              fill=TRUNK)
    d.rectangle((tx0 + trunk_w // 2, canopy_h - 6, tx0 + trunk_w - 1, H - 2), fill=TRUNK_SHADE)
    # canopy
    d.ellipse((1, 1, W - 2, canopy_h), fill=CANOPY)
    d.chord((1, 1, W - 2, canopy_h), 270, 90, fill=CANOPY_SHADE)
    d.chord((1, 1, W - 2, canopy_h), 90, 270, fill=CANOPY)
    # the outline, one pixel, round the whole silhouette
    px = im.load()
    solid = {(x, y) for y in range(H) for x in range(W) if px[x, y][3]}
    for (x, y) in list(solid):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if 0 <= q[0] < W and 0 <= q[1] < H and q not in solid:
                px[q] = OUTLINE + (255,)
    return im


def scene(w, h):
    """The tree on grass, two tiles of lawn either side and one above, Lyra one tile to its left on the same row."""
    cols, rows = w + 4, h + 1
    im = Image.new("RGBA", (cols * T, rows * T))
    for j in range(rows):
        for i in range(cols):
            im.alpha_composite(tile("grass", (i + j) % 2), (i * T, j * T))
    im.alpha_composite(silhouette(w, h), (2 * T, T))
    im.alpha_composite(hero("lyra")["down_a"], (1 * T, rows * T - T))
    return im


def grid_lines(im, k):
    """Faint tile lines on a k-times scene, so the tiles can be counted."""
    d = ImageDraw.Draw(im)
    for x in range(0, im.width, T * k):
        d.line((x, 0, x, im.height), fill=(255, 255, 255, 40))
    for y in range(0, im.height, T * k):
        d.line((0, y, im.width, y), fill=(255, 255, 255, 40))
    return im


def main():
    k = 3
    scenes = [(n, w, h, scene(w, h)) for n, w, h in SIZES]
    pad = 24
    widths = [s.width * k for *_, s in scenes]
    W = sum(widths) + pad * (len(scenes) + 1)
    H = 90 + max(s.height * k for *_, s in scenes) + 60 + max(s.height for *_, s in scenes) + 60
    out = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((pad, 14), "Ambrosia: size pitch (D-420). Flat block silhouettes on the game's grass beside Lyra; no drawing.", font=F, fill=INK)
    d.text((pad, 40), "He doesn't walk: each size is one standing object. Faint lines mark the 24 px tiles. 3x above "
           "(about the phone's 2.6x), 1x below.", font=FM, fill=DIM)
    x = pad
    top = 90
    for (n, w, h, s), sw in zip(scenes, widths):
        d.text((x, top - 22), "%s: %d x %d tiles (%d x %d px)" % (n, w, h, w * T, h * T), font=FM, fill=INK)
        big = grid_lines(s.resize((s.width * k, s.height * k), Image.NEAREST), k)
        out.alpha_composite(big, (x, top))
        x += sw + pad
    y1 = top + max(s.height * k for *_, s in scenes) + 40
    x = pad
    d.text((pad, y1 - 22), "1x", font=FM, fill=INK)
    for (n, w, h, s), sw in zip(scenes, widths):
        out.alpha_composite(s, (x, y1))
        d.text((x + s.width + 8, y1), n, font=FM, fill=DIM)
        x += s.width + 40
    os.makedirs(SHEETS, exist_ok=True)
    n = 1
    path = os.path.join(SHEETS, "ambrosia-size-pitch.png")
    while os.path.exists(path):
        n += 1
        path = os.path.join(SHEETS, "ambrosia-size-pitch-%d.png" % n)
    out.save(path)
    print("wrote", path, out.size)


if __name__ == "__main__":
    main()
