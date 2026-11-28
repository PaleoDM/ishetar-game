"""Measure a 96x96 attack-scene sprite against Shining Force II's battle sprites (the class rows in
study.ROWS). A check, not a score: each number sits beside the range the references span.

    python3 -I measure.py lyra          # the hero module's frames, then the reskin overlap check

Per frame: colours, edge ink % (silhouette edge pixels that are ink), ink share %, mean cluster size
and single-pixel dabs (ink left out), darkest and lightest luminance, height, width, area.

The overlap check: each frame against its own base frame, beside pairs of *different* SF2 characters'
frames of the same kind (idle with idle, attack with attack). Both use the same alignment: feet rows
together and the best horizontal shift, so the base gets every chance to match. A reskin inside the
pairs' range is no closer to its base than one SF2 character is to another.
"""
import importlib
import os
import sys
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import study as T  # noqa: E402

KEYS = ["colours", "edge ink", "ink share", "cluster", "orphans", "L dark", "L light", "h", "w", "area"]
# the same skeleton under another palette is not a different character
SAME = [{"sarah", "karna", "sheela"}, {"kazin", "tyrin"}, {"sarah", "frayja"}, {"karna", "frayja"}]


def grid_of(g, pal):
    return [[B.hexrgb(pal[k]) if k != "." else None for k in row] for row in g]


def crop(gr):
    ys = [y for y, r in enumerate(gr) if any(r)]
    xs = [x for r in gr for x, c in enumerate(r) if c]
    return [r[min(xs):max(xs) + 1] for r in gr[min(ys):max(ys) + 1]]


def metrics(gr):
    m = T.metrics(gr)
    cols = {c for r in gr for c in r if c}
    m["L dark"] = min(T.lum(c) for c in cols)
    m["L light"] = max(T.lum(c) for c in cols)
    return m


def ref_metrics():
    out = []
    for name, label, idle, dodge, att, cast in T.ROWS:
        for i in idle + att + cast:
            m = metrics(T.grid(name, i))
            out.append(m)
    return out


def pct(v, p):
    s = sorted(v)
    return s[min(len(s) - 1, max(0, round(p / 100 * (len(s) - 1))))]


def masks_of(gr):
    h = len(gr)
    op = {(x, y - h) for y, r in enumerate(gr) for x, c in enumerate(r) if c}
    ink = {(x, y - h) for y, r in enumerate(gr) for x, c in enumerate(r) if c == (0, 0, 0)}
    return op, ink


def iou_pair(a, b, search=24):
    """Silhouette and ink IoU at the shift that best matches the silhouettes (feet rows together)."""
    (oa, ia), (ob, ib) = a, b
    best = (-1, 0)
    for dx in range(-search, search + 1):
        so = {(x + dx, y) for x, y in ob}
        j = len(oa & so) / len(oa | so)
        if j > best[0]:
            best = (j, dx)
    dx = best[1]
    si = {(x + dx, y) for x, y in ib}
    return best[0], len(ia & si) / max(1, len(ia | si))


def pair_ranges(kind):
    sprites = []
    for name, label, idle, dodge, att, cast in T.ROWS:
        for i in (idle[:1] if kind == "idle" else att + cast):
            sprites.append((name, masks_of(T.grid(name, i))))
    sil, ink, near = [], [], {}
    for i, (na, ma) in enumerate(sprites):
        for j, (nb, mb) in enumerate(sprites[i + 1:], i + 1):
            if na == nb or any({na, nb} <= s for s in SAME):
                continue
            a, b = iou_pair(ma, mb)
            sil.append(a)
            ink.append(b)
            for k in (i, j):
                if a > near.get(k, (-1, 0))[0]:
                    near[k] = (a, b)
    return sil, ink, list(near.values())


def report(modname):
    m = importlib.import_module(modname)
    fr = m.frames()
    refs = ref_metrics()
    lines = []
    out = lines.append
    out("%s: %d frames; references: %d SF2 battle sprites (idle, attack and cast frames of %d class rows)" % (
        modname, len(fr), len(refs), len(T.ROWS)))
    head = "%-10s %-26s %-13s %-13s %s" % ("metric", "ours: " + " / ".join(fr), "refs p10-p90", "refs min-max", "median")
    out(head)
    out("-" * len(head))
    ours = {k: metrics(crop(grid_of(g, m.PAL))) for k, g in fr.items()}
    for key in KEYS:
        r = [x[key] for x in refs]
        vals = " / ".join(("%.1f" % ours[k][key]) if isinstance(ours[k][key], float) else str(ours[k][key]) for k in fr)
        out("%-10s %-26s %5.1f-%-7.1f %5.1f-%-7.1f %.1f" % (key, vals, pct(r, 10), pct(r, 90), min(r), max(r), median(r)))
    out("")
    bases = getattr(m, "BASE_FRAMES", None)
    if bases is None:   # an original design: the check is against the SF2 enemy shown beside it for size
        bases = m.REF_FRAMES
        out("Overlap with the size reference (an original design, not a base; 1.00 = identical; feet together, best horizontal shift):")
    else:
        out("Base overlap (1.00 = identical; feet together, best horizontal shift):")
    cache = {}
    for k, g in fr.items():
        sheet, i = bases[k]
        # the range matches the kind of the base frame (a cast drawn on an idle body is an idle frame)
        idles = {(n, i) for n, _, idle, *_ in T.ROWS for i in idle}
        kind = "idle" if (sheet, i) in idles else "attack"
        if kind not in cache:
            cache[kind] = pair_ranges(kind)
        sil, ink, near = cache[kind]
        a, b = iou_pair(masks_of(crop(grid_of(g, m.PAL))), masks_of(T.grid(sheet, i)))
        ns, ni = [n[0] for n in near], [n[1] for n in near]
        out("  %-7s vs %s %-3d silhouette %.2f  ink %.2f" % (k, sheet.replace("../enemies/", ""), i, a, b))
    for kind, (sil, ink, near) in cache.items():
        ns, ni = [n[0] for n in near], [n[1] for n in near]
        out("  SF2 %-6s frames, two different characters (%d pairs): silhouette p10-p90 %.2f-%.2f, ink %.2f-%.2f;"
            " each frame's closest other character: silhouette %.2f-%.2f (max %.2f), ink %.2f-%.2f (max %.2f)" % (
                kind, len(sil), pct(sil, 10), pct(sil, 90), pct(ink, 10), pct(ink, 90),
                pct(ns, 10), pct(ns, 90), max(ns), pct(ni, 10), pct(ni, 90), max(ni)))
    return lines


if __name__ == "__main__":
    print("\n".join(report(sys.argv[1] if len(sys.argv) > 1 else "lyra")))
