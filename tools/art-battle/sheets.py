"""Find Shining Force II's battle sprites on the local reference sheets and read them as data, for study
and for each reskin's provenance record. It reads `art-reference/sf2/full/*.png` at run time; no SEGA
pixels are stored in this folder.

    python3 -I sheets.py                    # list every sprite found: sheet, index, box, height, colours
    python3 -I sheets.py sarah              # one sheet's sprites
    python3 -I sheets.py --catalog          # out/catalog-<sheet>.png: each sheet with its sprites numbered

A sheet is a flat background (teal or magenta) with portraits, map sprites, text and the battle sprites.
A battle sprite is one 8-connected blob of non-background pixels, after small gaps (a weapon held apart
from the hand, an effect spark) are bridged. Portraits are dropped (solid rectangles), and so are map
sprites and captions (too short).
"""
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
REF = os.path.join(ROOT, "art-reference", "sf2", "full")
N = 96
FEET = 91  # the lowest opaque row: the figure stands on BATTLE_FEET_Y (92), as the placeholders do


def load(name):
    return Image.open(os.path.join(REF, name + ".png")).convert("RGB")


def bg_colour(im):
    w, h = im.size
    px = im.load()
    border = [px[x, 0] for x in range(w)] + [px[x, h - 1] for x in range(w)]
    border += [px[0, y] for y in range(h)] + [px[w - 1, y] for y in range(h)]
    return Counter(border).most_common(1)[0][0]


def _blobs(im, bg, bridge=2):
    w, h = im.size
    px = im.load()
    fg = [[px[x, y] != bg for x in range(w)] for y in range(h)]
    seen = [[False] * w for _ in range(h)]
    out = []
    for y0 in range(h):
        for x0 in range(w):
            if not fg[y0][x0] or seen[y0][x0]:
                continue
            stack, pts = [(x0, y0)], []
            seen[y0][x0] = True
            while stack:
                x, y = stack.pop()
                pts.append((x, y))
                for dy in range(-bridge, bridge + 1):
                    for dx in range(-bridge, bridge + 1):
                        a, b = x + dx, y + dy
                        if 0 <= a < w and 0 <= b < h and fg[b][a] and not seen[b][a]:
                            seen[b][a] = True
                            stack.append((a, b))
            out.append(pts)
    return out


_CACHE = {}


def sprites(name):
    """The battle sprites on a sheet, top to bottom then left to right: dicts with box and pixels."""
    if name in _CACHE:
        return _CACHE[name]
    im = load(name)
    bg = bg_colour(im)
    px = im.load()
    found = []
    for pts in _blobs(im, bg):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        w, h = x1 - x0 + 1, y1 - y0 + 1
        fill = len(pts) / (w * h)
        if h < 40 or w <= 24 or h > 110 or w > 110:
            continue  # captions, map sprites, the speech panels
        if fill > 0.9:
            continue  # portraits are solid rectangles
        cols = Counter(px[x, y] for x, y in pts)
        if len(cols) > 40:
            continue  # the portrait blocks and the speech panels
        found.append({"sheet": name, "box": (x0, y0, x1, y1), "w": w, "h": h, "pts": pts,
                      "colours": len(cols), "bg": bg})
    # reading order: rows of sprites (tops within 20 px), then left to right
    found.sort(key=lambda s: (s["box"][1] // 1, s["box"][0]))
    rows, cur = [], []
    for s in found:
        if cur and s["box"][1] - cur[0]["box"][1] > 24:
            rows.append(cur)
            cur = []
        cur.append(s)
    if cur:
        rows.append(cur)
    out = [s for r in rows for s in sorted(r, key=lambda s: s["box"][0])]
    for i, s in enumerate(out):
        s["i"] = i
    _CACHE[name] = out
    return out


def sprite_image(name, i):
    """Sprite i as a tight RGBA image (background keyed out)."""
    s = sprites(name)[i]
    im = load(name)
    px = im.load()
    x0, y0, x1, y1 = s["box"]
    out = Image.new("RGBA", (x1 - x0 + 1, y1 - y0 + 1), (0, 0, 0, 0))
    o = out.load()
    for x, y in s["pts"]:
        r, g, b = px[x, y]
        o[x - x0, y - y0] = (r, g, b, 255)
    return out


def frame(name, i, cx=None):
    """Sprite i in a 96x96 frame: lowest row on FEET, centred on its own box (or on column cx)."""
    im = sprite_image(name, i)
    f = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    x = (N - im.width) // 2 if cx is None else cx - im.width // 2
    f.alpha_composite(im, (x, FEET + 1 - im.height))
    return f


def keyed(im):
    """An RGBA frame as keyed text: '.' transparent, then one letter per colour, darkest first."""
    px = im.load()
    cols = Counter(px[x, y][:3] for y in range(im.height) for x in range(im.width) if px[x, y][3])
    lum = lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
    order = sorted(cols, key=lum)
    keys = "#" + "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    km = {c: keys[i] for i, c in enumerate(order)}
    rows = ["".join(km[px[x, y][:3]] if px[x, y][3] else "." for x in range(im.width)) for y in range(im.height)]
    return rows, {km[c]: "#%02X%02X%02X" % c for c in order}


def catalog(name):
    im = load(name).convert("RGBA")
    k = 2
    big = im.resize((im.width * k, im.height * k), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for s in sprites(name):
        x0, y0, x1, y1 = s["box"]
        d.rectangle([x0 * k, y0 * k, x1 * k + 1, y1 * k + 1], outline=(255, 255, 0, 255))
        d.text((x0 * k + 2, y0 * k + 2), "%d" % s["i"], fill=(255, 255, 0, 255))
        d.text((x0 * k + 2, y1 * k - 10), "%dx%d" % (s["w"], s["h"]), fill=(255, 255, 255, 255))
    out = os.path.join(HERE, "out", "catalog-%s.png" % name)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    big.save(out)
    return out


def names():
    return sorted(os.path.splitext(f)[0] for f in os.listdir(REF) if f.endswith(".png"))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--catalog":
        for n in args[1:] or names():
            print(catalog(n))
    else:
        for n in args or names():
            for s in sprites(n):
                print("%-8s %2d  box %-20s %3dx%-3d colours %2d" % (n, s["i"], s["box"], s["w"], s["h"], s["colours"]))
