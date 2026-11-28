"""Measure a 24x24 map sprite against Shining Force II's real map sprites.

A check, not a score: each number is printed beside the range the references span, so a value far
outside it is a question to look at, not a verdict.

    python3 -I measure.py <sprite.png> [more.png ...]      # strips of 24x24 frames, alpha or magenta key
    python3 -I measure.py --refs                            # the reference ranges alone
    python3 -I measure.py --study                           # per-character numbers for the grammar
    python3 -I measure.py <sprite.png> --base karna:0       # also: how much of a reskin's base survives

Metrics, per 24x24 frame:
  colours      distinct opaque colours, the outline colour included
  edge ink %   share of the silhouette's edge pixels (opaque, touching transparency) in the outline colour
  ink share %  share of all opaque pixels in the outline colour (SF2 also draws its inner lines in it)
  cluster px   mean size of 4-connected same-colour clusters, outline colour left out
  orphans      non-outline pixels with no 4-neighbour of their own colour
  L dark/light luminance (Rec. 601, 0-255) of the darkest and the lightest colour
  opaque px    figure area, the drop shadow included

The references are studied as numbers only; nothing from them is copied into our art.
"""
import os
import sys
from statistics import median

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
REF_DIR = os.path.join(ROOT, "art-reference", "sf2", "map-sprites")
# vehicles and the NPC sheet (a different rip with its own palette) are not hero sprites
SKIP = {"caravan", "raft", "town-folk"}
MAGENTA = (255, 0, 255)
N = 24
DIRS = ["up", "up", "right", "right", "left", "left", "down", "down"]


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def load_frames(path):
    """Every 24x24 cell of a sheet, as rows of RGB tuples (None = transparent). Empty cells dropped."""
    im = Image.open(path).convert("RGBA")
    px = im.load()
    out = []
    for cy in range(im.height // N):
        for cx in range(im.width // N):
            f = []
            for y in range(N):
                row = []
                for x in range(N):
                    r, g, b, a = px[cx * N + x, cy * N + y]
                    row.append(None if a < 128 or (r, g, b) == MAGENTA else (r, g, b))
                f.append(row)
            if any(c for row in f for c in row):
                out.append(f)
    return out


def load_frames_from(im):
    """Like load_frames, from an in-memory image."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "s.png")
        im.save(path)
        return load_frames(path)


def metrics(f):
    cols = {c for row in f for c in row if c}
    ink = min(cols, key=lum)
    opaque = [(x, y) for y in range(N) for x in range(N) if f[y][x]]

    def at(x, y):
        return f[y][x] if 0 <= x < N and 0 <= y < N else None

    nb = ((1, 0), (-1, 0), (0, 1), (0, -1))
    edge = [(x, y) for x, y in opaque if any(at(x + dx, y + dy) is None for dx, dy in nb)]
    edge_ink = sum(f[y][x] == ink for x, y in edge) / max(1, len(edge))
    ink_share = sum(f[y][x] == ink for x, y in opaque) / max(1, len(opaque))

    seen, sizes = set(), []
    for x, y in opaque:
        if (x, y) in seen or f[y][x] == ink:
            continue
        c, stack, n = f[y][x], [(x, y)], 0
        seen.add((x, y))
        while stack:
            a, b = stack.pop()
            n += 1
            for dx, dy in nb:
                p = (a + dx, b + dy)
                if p not in seen and at(*p) == c:
                    seen.add(p)
                    stack.append(p)
        sizes.append(n)
    orphans = sum(1 for s in sizes if s == 1)
    ys = [y for _, y in opaque]
    xs = [x for x, _ in opaque]
    return {
        "colours": len(cols),
        "edge ink %": 100 * edge_ink,
        "ink share %": 100 * ink_share,
        "cluster px": sum(sizes) / max(1, len(sizes)),
        "orphans": orphans,
        "L dark": lum(ink),
        "L light": max(lum(c) for c in cols),
        "opaque px": len(opaque),
        "height": max(ys) - min(ys) + 1,
        "width": max(xs) - min(xs) + 1,
    }


KEYS = ["colours", "edge ink %", "ink share %", "cluster px", "orphans", "L dark", "L light",
        "opaque px", "height", "width"]


def ref_frames():
    out = []
    for fn in sorted(os.listdir(REF_DIR)):
        name, ext = os.path.splitext(fn)
        if ext != ".png" or name in SKIP:
            continue
        for i, f in enumerate(load_frames(os.path.join(REF_DIR, fn))):
            out.append((name, i // 8, i % 8, f))
    return out


def pct(vals, p):
    s = sorted(vals)
    return s[min(len(s) - 1, max(0, round(p / 100 * (len(s) - 1))))]


def ref_ranges():
    rows = [metrics(f) for *_, f in ref_frames()]
    return {k: [r[k] for r in rows] for k in KEYS}, len(rows)


def fmt(v):
    return "%5.1f" % v if isinstance(v, float) and v != int(v) else "%5d" % v


def report(paths):
    ranges, n = ref_ranges()
    print("References: %d frames from %s (every class row, all 8 frames)\n" % (n, REF_DIR))
    for path in paths:
        frames = load_frames(path)
        ms = [metrics(f) for f in frames]
        print(os.path.basename(path), "(%d frames)" % len(frames))
        head = "%-12s %18s   %-13s %-13s %6s   %s" % ("metric", "ours (min-max)", "refs p10-p90", "refs min-max", "median", "where ours sits")
        print(head)
        print("-" * len(head))
        for k in KEYS:
            ours = [m[k] for m in ms]
            r = ranges[k]
            lo, hi, a, b = pct(r, 10), pct(r, 90), min(r), max(r)
            mean = sum(ours) / len(ours)
            inside = sum(lo <= v <= hi for v in ours)
            outside = sum(v < a or v > b for v in ours)
            note = "%d/%d frames in p10-p90" % (inside, len(ours))
            if outside:
                note += ", %d outside the refs' whole range" % outside
            print("%-12s %5.1f (%s-%s)   %s-%s   %s-%s   %s   %s" % (
                k, mean, fmt(min(ours)).strip(), fmt(max(ours)).strip(), fmt(lo), fmt(hi), fmt(a), fmt(b),
                fmt(median(r)), note))
        print()


def _masks(f):
    op = {(x, y) for y in range(N) for x in range(N) if f[y][x]}
    ink = {(x, y) for x, y in op if f[y][x] == min({c for r in f for c in r if c}, key=lum)}
    return op, ink


def _jac(a, b):
    return len(a & b) / max(1, len(a | b))


def base_overlap(path, name, row):
    """A reskin against its base, frame by frame: silhouette IoU and ink IoU, beside the same numbers
    for pairs of *different* SF2 characters. A reskin that sits inside the pairs' range is no closer
    to its base than one SF2 character is to another."""
    ours = load_frames(path)
    base = load_frames(os.path.join(REF_DIR, name + ".png"))[row * 8: row * 8 + 8]
    names = ["sarah", "karna", "frayja", "janet", "kazin", "chaz", "taya", "sheela", "tyrin", "bowie"]
    sheets = {n: load_frames(os.path.join(REF_DIR, n + ".png"))[:8] for n in names}
    sil, ink = [], []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            for f in range(8):
                (oa, ia), (ob, ib) = _masks(sheets[a][f]), _masks(sheets[b][f])
                sil.append(_jac(oa, ob))
                ink.append(_jac(ia, ib))
    print("Base overlap: %s against %s row %d (1.00 = identical)" % (os.path.basename(path), name, row))
    print("  two different SF2 characters, 45 pairs x 8 frames: silhouette IoU p10-p90 %.2f-%.2f (min-max %.2f-%.2f), "
          "ink IoU p10-p90 %.2f-%.2f (min-max %.2f-%.2f)" % (
              pct(sil, 10), pct(sil, 90), min(sil), max(sil), pct(ink, 10), pct(ink, 90), min(ink), max(ink)))
    for i, (a, b) in enumerate(zip(ours, base)):
        (oa, ia), (ob, ib) = _masks(a), _masks(b)
        print("  frame %d (%-5s)  silhouette IoU %.2f   ink IoU %.2f" % (i, DIRS[i], _jac(oa, ob), _jac(ia, ib)))
    print()


def study():
    """Numbers per character (base class row) for the grammar doc."""
    frames = ref_frames()
    by = {}
    for name, row, i, f in frames:
        by.setdefault((name, row), [None] * 8)[i] = f
    print("%-10s %3s | %-23s | %-23s | %-23s | %s" % ("char", "row", "down w x h, top", "right w x h", "up w x h", "colours/row, shadow w r23/r22"))
    for (name, row), fs in sorted(by.items()):
        if any(f is None for f in fs):
            continue

        def box(f):
            pts = [(x, y) for y in range(N) for x in range(N) if f[y][x]]
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            return max(xs) - min(xs) + 1, max(ys) - min(ys) + 1, min(ys), max(ys)

        def run(f, y):
            best = cur = 0
            for x in range(N):
                cur = cur + 1 if f[y][x] == (0, 0, 0) else 0
                best = max(best, cur)
            return best
        cols = {c for f in fs for r in f for c in r if c}
        d, r, u = box(fs[6]), box(fs[2]), box(fs[0])
        print("%-10s %3d | %2dx%2d top %d bot %2d     | %2dx%2d top %d bot %2d     | %2dx%2d top %d bot %2d     | %2d   %2d/%2d" % (
            name, row, d[0], d[1], d[2], d[3], r[0], r[1], r[2], r[3], u[0], u[1], u[2], u[3],
            len(cols), run(fs[6], 23), run(fs[6], 22)))


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args == ["--refs"]:
        ranges, n = ref_ranges()
        print("References: %d frames" % n)
        for k in KEYS:
            r = ranges[k]
            print("%-12s p10-p90 %s-%s   min-max %s-%s   median %s" % (
                k, fmt(pct(r, 10)), fmt(pct(r, 90)), fmt(min(r)), fmt(max(r)), fmt(median(r))))
    elif args == ["--study"]:
        study()
    elif "--base" in args:
        i = args.index("--base")
        name, row = args[i + 1].split(":")
        paths = args[:i] + args[i + 2:]
        report(paths)
        for p in paths:
            base_overlap(p, name, int(row))
    else:
        report(args)
