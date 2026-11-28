"""Measures the SF2-style reference tiles for planning/design/tile-grammar.md.

    python3 -I study.py          # the references
    python3 -I study.py --ours   # the same numbers for our exported tiles

Reads the local references at run time (art-reference/sf2/tiles/) and prints numbers only;
it stores no SEGA pixels. The Stordarth sheet is a 32 px resample of 24 px tiles, so its
cluster sizes are scaled back by 0.75 (per axis) where noted; the PVD building sheet is native 24.
"""
import os
import sys
from collections import Counter
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, "..", "..", "..", "art-reference", "sf2"))
STORD = os.path.join(REF, "tiles", "stordarth-tiles.png")
PVD = os.path.join(REF, "tiles", "pvd-building-tiles.png")

CELLS = {  # Stordarth 32 px cell coords (col, row), picked by eye from a labelled montage
    "forest": (2, 4), "grass": (5, 1), "dirt": (2, 1), "hedge": (2, 6), "water": (6, 30),
    "rock": (1, 21), "rock2": (2, 21), "mound": (1, 18), "roof-red": (3, 50), "roof-brown": (0, 50),
    "brick-tan": (2, 54), "pine": (4, 51), "bush": (1, 53), "cliff": (5, 53),
    "brick-grey": (3, 106), "flagstone": (3, 103),
}


def lum(c):
    r, g, b = c
    return int(0.299 * r + 0.587 * g + 0.114 * b)


def clusters(a):
    """Mean 4-connected same-colour cluster size (px)."""
    h, w = a.shape[:2]
    key = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    seen = np.zeros((h, w), bool)
    sizes = []
    for y in range(h):
        for x in range(w):
            if seen[y, x]:
                continue
            k = key[y, x]
            st = [(y, x)]
            seen[y, x] = True
            n = 0
            while st:
                cy, cx = st.pop()
                n += 1
                for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                    if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx] and key[ny, nx] == k:
                        seen[ny, nx] = True
                        st.append((ny, nx))
            sizes.append(n)
    return np.array(sizes)


def report(name, a, scale=1.0):
    flat = [tuple(p) for p in a.reshape(-1, 3)]
    cnt = Counter(flat)
    tot = len(flat)
    major = [(c, n) for c, n in cnt.most_common() if n / tot >= 0.01]
    ramp = sorted(major, key=lambda cn: lum(cn[0]))
    black = sum(n for c, n in cnt.items() if lum(c) < 24) / tot
    cl = clusters(a)
    base = cnt.most_common(1)[0][1] / tot
    print("%-11s cols %2d (>=1%%: %2d)  base %3d%%  black %3d%%  cluster mean %.1f px  singles %3d%%  ramp L: %s" % (
        name, len(cnt), len(major), base * 100, black * 100, cl.mean() * scale * scale,
        (cl == 1).mean() * 100, " ".join("%d" % lum(c) for c, _ in ramp)))
    return ramp


def stordarth():
    a = np.asarray(Image.open(STORD).convert("RGB")).astype(int)
    print("Stordarth (32 px cells; cluster sizes scaled to 24 px)")
    out = {}
    for k, (cx, cy) in CELLS.items():
        out[k] = report(k, a[cy * 32:(cy + 1) * 32, cx * 32:(cx + 1) * 32], 0.75)
    # repetition: how many distinct cells among the plain-grass cells of the big fields
    return a, out


def repetition(a):
    H, W, _ = a.shape
    g = []
    for cy in range(H // 32):
        for cx in range(W // 32):
            c = a[cy * 32:(cy + 1) * 32, cx * 32:(cx + 1) * 32]
            m = c.reshape(-1, 3).mean(0)
            if m[1] > m[0] + 40 and m[1] > m[2] + 60 and c.reshape(-1, 3).std(0).mean() < 30:
                g.append(c.tobytes())
    print("plain-grass cells: %d, distinct: %d" % (len(g), len(set(g))))


def pvd():
    im = np.asarray(Image.open(PVD).convert("RGB")).astype(int)
    tiles = []
    for ty in range(42, 448 - 24, 27):
        for tx in range(40, 654 - 24, 27):
            t = im[ty + 1:ty + 25, tx + 1:tx + 25]
            if (t.sum(2) == 0).mean() > 0.5:
                continue
            tiles.append(((tx, ty), t))
    print("PVD building tiles (native 24): %d tiles" % len(tiles))
    ncols = [len(set(map(tuple, t.reshape(-1, 3)))) for _, t in tiles]
    print("  colours per tile: median %d, p10-p90 %d-%d" % (
        np.median(ncols), np.percentile(ncols, 10), np.percentile(ncols, 90)))
    allc = Counter(tuple(p) for _, t in tiles for p in t.reshape(-1, 3))
    print("  sheet palette: %d colours; top: %s" % (len(allc), " ".join(
        "#%02x%02x%02x" % c for c, _ in allc.most_common(16))))
    return tiles


def pvd_pick(tiles, names):
    for nm, (tx, ty) in names.items():
        for (x, y), t in tiles:
            if (x, y) == (tx, ty):
                report(nm, t)


def ours():
    """The same numbers for our tiles (variant 1 of each), from the exported JSON."""
    import json
    d = os.path.normpath(os.path.join(HERE, "..", "..", "content", "ishetar", "art", "tiles"))
    idx = json.load(open(os.path.join(d, "index.json")))
    print("Ishetar pass 1 (native 24, variant 1)")
    for tid in idx["tiles"]:
        j = json.load(open(os.path.join(d, tid + ".json")))
        pal = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in j["palette"].items()}
        a = np.array([[pal[c] for c in row] for row in j["variants"][0]], dtype=int)
        report(tid, a)


if __name__ == "__main__":
    if "--ours" in sys.argv:
        ours()
        sys.exit(0)
    a, _ = stordarth()
    repetition(a)
    t = pvd()
    pvd_pick(t, {"pvd-greybrick": (229, 96), "pvd-brownbrick": (202, 258), "pvd-tanpanel": (67, 96),
                 "pvd-water": (148, 231), "pvd-flagstone": (256, 231)})
