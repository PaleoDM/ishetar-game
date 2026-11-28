"""Read SF2 map-sprite sheets as palette-keyed text grids (study only: prints, never writes pixels).

usage: python3 -I study.py <sheet.png> [row] [frames...]
"""
import sys
from PIL import Image

KEYS = "#ABCDEFGHIJLMNOPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz0123456789"


def load(path):
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    px = im.load()
    # background: the top-left pixel when the sheet has no alpha
    bg = px[0, 0]
    return im, px, w, h, bg


def frame_colours(px, x0, y0, bg):
    cols = {}
    for y in range(y0, y0 + 24):
        for x in range(x0, x0 + 24):
            c = px[x, y]
            if c[3] == 0 or c == bg:
                continue
            cols[c[:3]] = cols.get(c[:3], 0) + 1
    return cols


def main():
    path = sys.argv[1]
    row = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    frames = [int(a) for a in sys.argv[3:]] or list(range(8))
    im, px, w, h, bg = load(path)
    allc = {}
    for f in frames:
        for c, n in frame_colours(px, f * 24, row * 24, bg).items():
            allc[c] = allc.get(c, 0) + n
    # sort by luminance, darkest first
    order = sorted(allc, key=lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2])
    key = {c: KEYS[i] for i, c in enumerate(order)}
    print("bg", bg)
    for c in order:
        print(f"  {key[c]} = #{c[0]:02x}{c[1]:02x}{c[2]:02x}  ({allc[c]})")
    for f in frames:
        print(f"-- frame {f}")
        print("   " + "".join(str(i % 10) for i in range(24)))
        for y in range(24):
            s = ""
            for x in range(24):
                c = px[f * 24 + x, row * 24 + y]
                s += "." if (c[3] == 0 or c == bg) else key[c[:3]]
            print(f"{y:2d} {s}")


if __name__ == "__main__":
    main()
