"""Find and read the three 48x64 dialogue portraits on a Shining Force II full sheet.

The sheets are the user's local references in art-reference/sf2/full/ (SEGA's art). This module reads
them at run time, for study and for side-by-side presentation; no SEGA pixels are stored in this
folder or in git.

    python3 -I sheet.py                 # where each sheet's portraits sit
    python3 -I sheet.py sarah 0         # one portrait as a palette-keyed grid (0 neutral, 1 talking, 2 eyes closed)
    python3 -I sheet.py sarah diff      # which pixels change between the three expressions

Most sheets (one ripper, a teal background) put the portraits at x = 2, 52, 102 and y = 2. The
others (a magenta background) place them anywhere; they are found as the 48x64 windows with no
background pixel inside and background all around.
"""
import os
import string
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FULL = os.path.join(ROOT, "art-reference", "sf2", "full")
PW, PH = 48, 64
EXPR = ["neutral", "talking", "eyes closed"]

# Bases that sit on another reference sheet, not in full/: name -> (sheet path under art-reference/sf2,
# the three boxes (x, y): neutral, talking, eyes closed). They can be a portrait's base, but are not among
# names(), so the reference ranges (the 23 faces) are unchanged.
EXTRA = {
    "mitula": (os.path.join("npcs", "npcs.png"), [(2, 289), (52, 289), (102, 289)]),
}


def names():
    return sorted(os.path.splitext(f)[0] for f in os.listdir(FULL) if f.endswith(".png"))


def _load(name):
    if name in EXTRA:
        return Image.open(os.path.join(ROOT, "art-reference", "sf2", EXTRA[name][0])).convert("RGB")
    return Image.open(os.path.join(FULL, name + ".png")).convert("RGB")


def locate(name):
    """The three portrait boxes (x, y), left to right."""
    if name in EXTRA:
        return list(EXTRA[name][1])
    im = _load(name)
    px = im.load()
    W, H = im.size
    bg = px[0, 0]
    # integral image of background pixels
    S = [[0] * (W + 1) for _ in range(H + 1)]
    for y in range(H):
        run = 0
        row, prev = S[y + 1], S[y]
        for x in range(W):
            run += px[x, y] == bg
            row[x + 1] = prev[x + 1] + run

    def bgcount(x0, y0, x1, y1):  # half-open box
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        return S[y1][x1] - S[y0][x1] - S[y1][x0] + S[y0][x0]

    found = []
    for y in range(0, H - PH + 1):
        for x in range(0, W - PW + 1):
            if bgcount(x, y, x + PW, y + PH):
                continue
            # the 1 px ring around the box must be background where it is on the sheet
            ring_area = 0
            ring_bg = 0
            for (a, b, c, d) in ((x - 1, y - 1, x + PW + 1, y), (x - 1, y + PH, x + PW + 1, y + PH + 1),
                                 (x - 1, y, x, y + PH), (x + PW, y, x + PW + 1, y + PH)):
                aa, bb, cc, dd = max(0, a), max(0, b), min(W, c), min(H, d)
                if cc > aa and dd > bb:
                    ring_area += (cc - aa) * (dd - bb)
                    ring_bg += bgcount(a, b, c, d)
            if ring_area and ring_bg == ring_area:
                found.append((x, y))
    # keep non-overlapping boxes, top row first, then left to right
    boxes = []
    for x, y in sorted(found, key=lambda p: (p[1], p[0])):
        if all(abs(x - a) >= PW or abs(y - b) >= PH for a, b in boxes):
            boxes.append((x, y))
    boxes = boxes[:3]
    # A few rips key out a handful of pixels inside a portrait (May's third, Bowie's second). If a row
    # has fewer than three, try the 50 px stride beside the ones found, allowing up to 64 keyed pixels.
    for _ in range(2):
        if len(boxes) >= 3 or not boxes:
            break
        for x, y in list(boxes):
            for nx in (x - 50, x + 50):
                if len(boxes) >= 3 or nx < 0 or nx + PW > W:
                    continue
                if any(abs(nx - a) < PW and abs(y - b) < PH for a, b in boxes):
                    continue
                # the rows can sit a pixel or two apart (May's third is 1 px lower, its last row cut):
                # of the windows with few keyed pixels, take the one closest to its neighbour portrait
                cands = [yy for yy in range(max(0, y - 2), min(H - PH, y + 2) + 1)
                         if bgcount(nx, yy, nx + PW, yy + PH) <= 64]
                if cands:
                    ny = min(cands, key=lambda yy: sum(px[x + i, y + j] != px[nx + i, yy + j]
                                                        for j in range(PH) for i in range(PW)))
                    boxes.append((nx, ny))
    return sorted(boxes, key=lambda p: p[0])


_CACHE = {}


def portrait(name, i):
    """Portrait i (0 neutral, 1 talking, 2 eyes closed) as an RGB image, 48x64."""
    if (name, i) not in _CACHE:
        boxes = locate_cached(name)
        x, y = boxes[i]
        _CACHE[(name, i)] = _load(name).crop((x, y, x + PW, y + PH))
    return _CACHE[(name, i)]


_LOC = {}


def locate_cached(name):
    if name not in _LOC:
        _LOC[name] = locate(name)
    return _LOC[name]


def sheet_bg(name):
    """The sheet's background key (teal or magenta). It is never a portrait colour: neither is on the
    Genesis colour grid. A few rips leave it inside a portrait (May's third, Bowie's second)."""
    return _load(name).getpixel((0, 0))


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def keyed(name, i):
    """A portrait as a palette-keyed grid: keys 0-9a-z... by luminance, darkest first. Returns (rows, pal)."""
    im = portrait(name, i)
    px = im.load()
    cols = sorted({px[x, y] for y in range(PH) for x in range(PW)}, key=lum)
    keys = (string.digits + string.ascii_letters + "!$%&*+=?@^~")[: len(cols)]
    pal = dict(zip(cols, keys))
    rows = ["".join(pal[px[x, y]] for x in range(PW)) for y in range(PH)]
    return rows, {k: c for c, k in pal.items()}


def ruled(rows):
    w = len(rows[0])
    out = ["   " + "".join(str(x // 10) if x % 10 == 0 else " " for x in range(w)),
           "   " + "".join(str(x % 10) for x in range(w))]
    out += ["%2d %s" % (y, r) for y, r in enumerate(rows)]
    return "\n".join(out)


def diff(name):
    a, b, c = (portrait(name, i).load() for i in range(3))
    out = []
    for y in range(PH):
        row = ""
        for x in range(PW):
            t, e = a[x, y] != b[x, y], a[x, y] != c[x, y]
            row += "X" if t and e else "t" if t else "e" if e else "."
        out.append(row)
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        for n in names():
            print("%-9s %s" % (n, locate(n)))
    elif args[1] == "diff":
        print("t = differs in the talking frame, e = in the eyes-closed frame, X = both")
        print(ruled(diff(args[0])))
    else:
        rows, pal = keyed(args[0], int(args[1]))
        print(ruled(rows))
        for k, c in pal.items():
            print("  %s #%02x%02x%02x  L%3d" % (k, c[0], c[1], c[2], lum(c)))
