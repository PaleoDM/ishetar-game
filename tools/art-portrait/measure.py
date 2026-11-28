"""Measure a 48x64 portrait (three expressions) against Shining Force II's real portraits.

A check, not a score: each number is printed beside the range the references span (the 23 human or
humanoid faces among the 30 sheets), so a value far outside it is a question to look at.

    python3 -I measure.py out/lyra-portrait.png            # a strip of 3 portraits: neutral, talking, closed
    python3 -I measure.py out/lyra-portrait.png --table    # also return the rows (for present.py)

Metrics, on the neutral portrait unless noted:
  colours        distinct colours (SF2: one palette line, 15 at most)
  colours x3     distinct colours over the three expressions
  L dark/light   luminance (Rec. 601) of the darkest and the lightest colour
  L spread       standard deviation of luminance over all pixels (overall contrast)
  dark share %   pixels in tones darker than L 30 (outlines, lashes, pupils)
  cluster px     mean size of 4-connected same-colour clusters, the dark tones left out
  orphans        clusters of one pixel
  talk px        pixels that change, neutral to talking
  closed px      pixels that change, neutral to eyes closed
"""
import os
import sys
from statistics import median, pstdev

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import sheet  # noqa: E402
import study  # noqa: E402

W, H = 48, 64
NB = ((1, 0), (-1, 0), (0, 1), (0, -1))
KEYS = ["colours", "colours x3", "L dark", "L light", "L spread", "dark share %", "cluster px", "orphans",
        "talk px", "closed px"]


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def grid_of(im):
    px = im.convert("RGB").load()
    return [[px[x, y] for x in range(W)] for y in range(H)]


def diff(a, b):
    return sum(1 for y in range(H) for x in range(W)
               if a[y][x] is not None and b[y][x] is not None and a[y][x] != b[y][x])


def metrics(g3):
    """g3: (neutral, talking, closed) grids of RGB tuples (None = unknown)."""
    g = g3[0]
    cols = {c for r in g for c in r if c}
    allc = {c for gg in g3 for r in gg for c in r if c}
    darks = {c for c in cols if lum(c) < 30}
    pix = [c for r in g for c in r if c]
    sizes = study.clusters(g, lambda x, y: g[y][x] is not None and g[y][x] not in darks)
    return {
        "colours": len(cols),
        "colours x3": len(allc),
        "L dark": lum(min(cols, key=lum)),
        "L light": lum(max(cols, key=lum)),
        "L spread": pstdev([lum(c) for c in pix]),
        "dark share %": 100 * sum(c in darks for c in pix) / len(pix),
        "cluster px": sum(sizes) / len(sizes),
        "orphans": sum(1 for s in sizes if s == 1),
        "talk px": diff(g3[0], g3[1]),
        "closed px": diff(g3[0], g3[2]),
    }


def ref_rows():
    out = []
    for n in sheet.names():
        if n in study.NONHUMAN:
            continue
        nt, tk, cl = study.expressions(n)
        if cl is None:
            continue
        out.append((n, metrics([study.grid(n, nt), study.grid(n, tk), study.grid(n, cl)])))
    return out


def pct(v, p):
    s = sorted(v)
    return s[min(len(s) - 1, max(0, round(p / 100 * (len(s) - 1))))]


def fmt(v):
    return ("%.1f" % v) if isinstance(v, float) and abs(v - round(v)) > 0.05 else "%d" % round(v)


def table(path):
    strip = Image.open(path).convert("RGB")
    g3 = [grid_of(strip.crop((i * W, 0, i * W + W, H))) for i in range(3)]
    ours = metrics(g3)
    refs = ref_rows()
    rows = []
    for k in KEYS:
        v = [m[k] for _, m in refs]
        lo, hi = pct(v, 10), pct(v, 90)
        where = "inside p10-p90" if lo <= ours[k] <= hi else (
            "inside min-max" if min(v) <= ours[k] <= max(v) else "OUTSIDE the refs")
        rows.append((k, fmt(ours[k]), "%s-%s" % (fmt(lo), fmt(hi)), "%s-%s" % (fmt(min(v)), fmt(max(v))),
                     fmt(median(v)), where))
    return rows, len(refs)


def report(path):
    rows, n = table(path)
    print("%s against %d SF2 faces (3 expressions each)" % (os.path.basename(path), n))
    head = "%-13s %7s   %-13s %-13s %7s   %s" % ("metric", "ours", "refs p10-p90", "refs min-max", "median", "")
    print(head)
    print("-" * len(head))
    for r in rows:
        print("%-13s %7s   %-13s %-13s %7s   %s" % r)


def _line_mask(g, cut=70):
    """The drawing's dark lines: pixels darker than L 70 (outlines, lashes, strand lines, brows)."""
    return {(x, y) for y in range(H) for x in range(W) if g[y][x] is not None and lum(g[y][x]) < cut}


def _jac(a, b):
    return len(a & b) / max(1, len(a | b))


def base_overlap(path, name, mirror):
    """Ours against the base: the dark-line IoU per expression, beside the same number for every pair of
    *different* SF2 faces. Inside the pairs' range means no closer to the base than one SF2 character
    is to another."""
    from PIL import ImageOps
    strip = Image.open(path).convert("RGB")
    ours = [grid_of(strip.crop((i * W, 0, i * W + W, H))) for i in range(3)]
    nt, tk, cl = study.expressions(name)
    base = []
    for i in (nt, tk, cl):
        im = sheet.portrait(name, i).convert("RGB")
        base.append(grid_of(ImageOps.mirror(im) if mirror else im))
    faces = [n for n in sheet.names() if n not in study.NONHUMAN and study.expressions(n)[2] is not None]
    masks = {n: _line_mask(study.grid(n, 0)) for n in faces}
    pairs = [_jac(masks[a], masks[b]) for i, a in enumerate(faces) for b in faces[i + 1:]]
    inks = {n: _line_mask(study.grid(n, 0), 30) for n in faces}
    pairs30 = [_jac(inks[a], inks[b]) for i, a in enumerate(faces) for b in faces[i + 1:]]
    # also against the base's own mirror image, the closest an honest flip could be
    print("Base overlap: %s against %s%s (dark-line IoU; 1.00 = the same drawing)" % (
        os.path.basename(path), name, " (mirrored)" if mirror else ""))
    print("  two different SF2 faces, %d pairs: p10-p90 %.2f-%.2f, min-max %.2f-%.2f, median %.2f" % (
        len(pairs), pct(pairs, 10), pct(pairs, 90), min(pairs), max(pairs), median(pairs)))
    print("  ink only (L < 30), %d pairs: p10-p90 %.2f-%.2f, min-max %.2f-%.2f, median %.2f" % (
        len(pairs30), pct(pairs30, 10), pct(pairs30, 90), min(pairs30), max(pairs30), median(pairs30)))
    out = []
    for e, a, b in zip(("neutral", "talking", "closed"), ours, base):
        v = _jac(_line_mask(a), _line_mask(b))
        v30 = _jac(_line_mask(a, 30), _line_mask(b, 30))
        out.append(v)
        print("  %-8s %.2f   ink only %.2f" % (e, v, v30))
    return out, (pct(pairs, 10), pct(pairs, 90))


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--base" in args:
        i = args.index("--base")
        name = args[i + 1]
        mirror = name.endswith(":m")
        name = name.split(":")[0]
        paths = args[:i] + args[i + 2:]
        for p in paths:
            report(p)
            base_overlap(p, name, mirror)
    else:
        for p in args:
            if not p.startswith("--"):
                report(p)
