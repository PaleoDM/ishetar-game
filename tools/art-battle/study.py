"""Numbers for the battle-sprite grammar (planning/design/battle-sprite-grammar.md), measured from the
local Shining Force II sheets. Nothing is copied: it prints measurements only.

    python3 -I study.py            # per-sprite table, then per-class-row idle/attack comparisons
"""
import colorsys
import os
import sys
from collections import Counter
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import sheets as S  # noqa: E402

# class rows: (sheet, label, idle frames, dodge, attack frames, cast frames)
ROWS = [
    ("sarah", "priest", [0], [1], [2, 3], []),
    ("sarah", "vicar", [4], [], [5, 6], []),
    ("sarah", "monk", [8, 9], [10], [11, 12], []),
    ("karna", "priest", [0], [1], [2, 3], []),
    ("karna", "monk", [8, 9], [10], [11, 12], []),
    ("frayja", "vicar", [0], [], [1, 2], []),
    ("kazin", "mage", [0], [1], [3], [2]),
    ("kazin", "sorcerer", [4], [5], [7], [6]),
    ("kazin", "wizard", [8], [9], [10, 11], []),
    ("tyrin", "mage", [0], [1], [3], [2]),
    ("bowie", "swordsman", [0, 1], [2], [3, 4], []),
    ("bowie", "hero", [23, 24], [25], [26, 27, 28], []),
    ("elric", "archer", [0, 1], [], [2, 3, 4], []),
    ("jaha", "warrior", [0, 1], [2], [3, 4], []),
    ("jaha", "gladiator", [5, 6], [7], [8, 9], []),
    ("gerhalt", "wolfman", [0, 1], [4], [2, 3], []),
    ("gerhalt", "wolfbaron", [5, 6], [], [7, 8, 9], []),
    ("sheela", "monk", [0, 1], [4], [2, 3], []),
    ("luke", "birdman", [0], [], [1, 2, 3], []),
]


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def grid(name, i):
    im = S.sprite_image(name, i)
    px = im.load()
    return [[px[x, y][:3] if px[x, y][3] else None for x in range(im.width)] for y in range(im.height)]


def shadow_rows(g):
    """Trailing rows that are the drop shadow: mostly black and wider than the feet."""
    n = 0
    for row in reversed(g):
        op = [c for c in row if c]
        if op and sum(c == (0, 0, 0) for c in op) / len(op) >= 0.75:
            n += 1
        else:
            break
    return n


def metrics(g):
    h, w = len(g), len(g[0])
    nb = ((1, 0), (-1, 0), (0, 1), (0, -1))
    at = lambda x, y: g[y][x] if 0 <= x < w and 0 <= y < h else None
    op = [(x, y) for y in range(h) for x in range(w) if g[y][x]]
    cols = Counter(g[y][x] for x, y in op)
    ink = min(cols, key=lum)
    edge = [(x, y) for x, y in op if any(at(x + a, y + b) is None for a, b in nb)]
    sh = shadow_rows(g)
    body = [(x, y) for x, y in op if y < h - sh]
    seen, sizes = set(), []
    for x, y in body:
        if (x, y) in seen or g[y][x] == ink:
            continue
        c, st, n = g[y][x], [(x, y)], 0
        seen.add((x, y))
        while st:
            a, b = st.pop()
            n += 1
            for dx, dy in nb:
                p = (a + dx, b + dy)
                if p not in seen and at(*p) == c and p[1] < h - sh:
                    seen.add(p)
                    st.append(p)
        sizes.append(n)
    # hue families: non-ink colours with saturation > .2 grouped by hue in 30-degree bins; greys apart
    fam = Counter()
    for c in cols:
        if c == ink:
            continue
        hh, ll, ss = colorsys.rgb_to_hls(*(v / 255 for v in c))
        fam["grey" if ss < 0.2 or ll > 0.92 else int(hh * 12) % 12] += 1
    ys = [y for _, y in body]
    xs = [x for x, _ in body]
    return {
        "h": h - sh, "w": max(xs) - min(xs) + 1, "shadow": sh,
        "colours": len(cols), "ink L": round(lum(ink)), "ink": ink,
        "edge ink": 100 * sum(g[y][x] == ink for x, y in edge) / len(edge),
        "ink share": 100 * sum(g[y][x] == ink for x, y in body) / len(body),
        "cluster": sum(sizes) / len(sizes), "orphans": sum(1 for s in sizes if s == 1),
        "area": len(body), "families": len(fam), "max ramp": max(fam.values()),
        "light": max(lum(c) for c in cols),
    }


def light_dir(g):
    """Per colour family, where the lightest tone sits against the darkest: mean (dx, dy) in px."""
    h, w = len(g), len(g[0])
    fams = {}
    for y in range(h):
        for x in range(w):
            c = g[y][x]
            if not c or c == (0, 0, 0):
                continue
            hh, ll, ss = colorsys.rgb_to_hls(*(v / 255 for v in c))
            if ss < 0.15:
                continue
            fams.setdefault(int(hh * 12) % 12, {}).setdefault(c, []).append((x, y))
    out = []
    for f, cs in fams.items():
        if len(cs) < 3:
            continue
        lo, hi = min(cs, key=lum), max(cs, key=lum)
        if len(cs[lo]) < 8 or len(cs[hi]) < 8:
            continue
        mx = lambda pts: (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
        (ax, ay), (bx, by) = mx(cs[hi]), mx(cs[lo])
        out.append((ax - bx, ay - by))
    return out


def head_rows(g):
    """Rows from the top of the head to the shoulder line: the first row at least 1.7x as wide as the
    head's median width (rows 3-10). A rough number, checked by eye for the doc."""
    widths = []
    for row in g:
        xs = [x for x, c in enumerate(row) if c]
        widths.append(max(xs) - min(xs) + 1 if xs else 0)
    top = next(i for i, wd in enumerate(widths) if wd)
    hw = median(widths[top + 3: top + 11])
    for i in range(top + 8, len(widths)):
        if widths[i] >= 1.7 * hw:
            return i - top, hw
    return None, hw


def masks(name, i):
    g = grid(name, i)
    sh = shadow_rows(g)
    h = len(g) - sh
    op = {(x, y - h) for y in range(h) for x in range(len(g[0])) if g[y][x]}
    ink = {(x, y - h) for y in range(h) for x in range(len(g[0])) if g[y][x] == (0, 0, 0)}
    return op, ink


def best_overlap(a, b, search=12):
    """IoU of two silhouettes (feet rows aligned), best over horizontal shifts."""
    best = (0, 0)
    for dx in range(-search * 2, search * 2 + 1):
        sb = {(x + dx, y) for x, y in b}
        j = len(a & sb) / len(a | sb)
        if j > best[0]:
            best = (j, dx)
    return best


def same_pixels(name, i, j):
    """Share of pixels identical between two frames at their best alignment (search +-6 px)."""
    ga, gb = grid(name, i), grid(name, j)
    ha, hb = len(ga), len(gb)
    pa = {(x, y - ha): c for y, r in enumerate(ga) for x, c in enumerate(r) if c}
    pb = {(x, y - hb): c for y, r in enumerate(gb) for x, c in enumerate(r) if c}
    best = 0
    for dx in range(-8, 9):
        for dy in range(-6, 7):
            same = sum(1 for (x, y), c in pa.items() if pb.get((x + dx, y + dy)) == c)
            best = max(best, same / max(len(pa), len(pb)))
    return best


if __name__ == "__main__":
    print("%-8s %-10s %-6s %3s %3s %2s %3s %5s %5s %5s %5s %4s %4s %3s %4s" % (
        "sheet", "row", "frame", "i", "h", "w", "sh", "cols", "edge%", "ink%", "clust", "orph", "fam", "rmp", "area"))
    allm = {}
    for name, label, idle, dodge, att, cast in ROWS:
        for role, idx in (("idle", idle), ("dodge", dodge), ("attack", att), ("cast", cast)):
            for i in idx:
                m = metrics(grid(name, i))
                allm[(name, label, role, i)] = m
                print("%-8s %-10s %-6s %3d %3d %2d %3d %5d %5.1f %5.1f %5.2f %4d %4d %3d %4d" % (
                    name, label, role, i, m["h"], m["w"], m["shadow"], m["colours"], m["edge ink"],
                    m["ink share"], m["cluster"], m["orphans"], m["families"], m["max ramp"], m["area"]))
    print()
    ids = [m for k, m in allm.items() if k[2] == "idle"]
    ats = [m for k, m in allm.items() if k[2] == "attack"]
    for key in ("h", "w", "colours", "edge ink", "ink share", "cluster", "orphans", "area", "max ramp"):
        vi, va = [m[key] for m in ids], [m[key] for m in ats]
        print("%-10s idle median %6.1f (%5.1f-%5.1f)   attack median %6.1f (%5.1f-%5.1f)" % (
            key, median(vi), min(vi), max(vi), median(va), min(va), max(va)))
    print("ink colours:", Counter(m["ink"] for m in allm.values()).most_common(4))
    print()
    print("head (rows to the shoulder line, rough) and light direction (lightest tone minus darkest, px):")
    for name, label, idle, *_ in ROWS:
        g = grid(name, idle[0])
        hr, hw = head_rows(g)
        ld = light_dir(g)
        mdx = median([d[0] for d in ld]) if ld else 0
        mdy = median([d[1] for d in ld]) if ld else 0
        m = allm[(name, label, "idle", idle[0])]
        print("  %-8s %-10s height %2d  head %s rows (%s)  head width %d  light dx %+.1f dy %+.1f (%d families)" % (
            name, label, m["h"], hr, "%.0f%%" % (100 * hr / m["h"]) if hr else "-", hw, mdx, mdy, len(ld)))
    print()
    print("idle vs attack: silhouette IoU at the best shift (feet aligned), size change, idle pair sameness:")
    for name, label, idle, dodge, att, cast in ROWS:
        a = masks(name, idle[0])
        mi = allm[(name, label, "idle", idle[0])]
        parts = []
        for j in att + cast:
            b = masks(name, j)
            iou, dx = best_overlap(a[0], b[0])
            mj = metrics(grid(name, j))
            parts.append("%d: IoU %.2f, w %+d, h %+d" % (j, iou, mj["w"] - mi["w"], mj["h"] - mi["h"]))
        pair = ""
        if len(idle) > 1:
            pair = "  idle %d/%d same pixels %.0f%%" % (idle[0], idle[1], 100 * same_pixels(name, idle[0], idle[1]))
        print("  %-8s %-10s %s%s" % (name, label, "; ".join(parts), pair))
