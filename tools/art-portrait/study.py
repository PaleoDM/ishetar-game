"""Measure Shining Force II's 48x64 dialogue portraits, for planning/design/portrait-grammar.md.

    python3 -I study.py             # every table in the grammar doc
    python3 -I study.py masks       # writes the hand-labelled material masks to .snaps/art/portrait/study-masks.png

Two kinds of numbers:
  - automatic, over every sheet (29 characters; Zynk has only two portraits): colours, the Genesis
    colour grid, dark tones, cluster sizes, which pixels change between the expressions, where the
    eyes and mouth sit;
  - hand-labelled, for 10 characters whose colours were sorted into materials by looking at each
    colour's pixels on its own (LABELS below): ramps per material, the outline, hair clusters and the
    background.

It reads the local reference sheets at run time and stores none of their pixels.
"""
import os
import sys
from statistics import median

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import sheet  # noqa: E402

W, H = sheet.PW, sheet.PH
NB = ((1, 0), (-1, 0), (0, 1), (0, -1))
SNAPS = os.path.join(HERE, "..", "..", ".snaps", "art", "portrait")

# Not faces in the usual sense: a golem, a turtle, a phoenix, a rat, a robot, two bird-men.
NONHUMAN = {"claude", "kiwi", "peter", "slade", "zynk", "luke", "skreech"}

# Hand labels: each colour of the neutral portrait sorted into a material by its pixels.
# A colour listed under two materials is shared (SF2 reuses tones across materials).
LABELS = {
    "sarah": {
        "outline": "000044 220000", "hair": "002288 0066cc 88aaee", "skin": "662200 aa4400 ee8866 eeccaa",
        "eye": "880000 cc2222 88ccee eeeeee", "cloth": "cc2222", "bg": "cc2222 ee8866 eeccaa",
        "sparkle": "eeeeee",
    },
    "karna": {
        "outline": "000000 442266", "hair": "442266 8866aa ccaaee", "skin": "442200 cc8844 eeaa66 eeccaa",
        "eye": "cc4400 eeeeee", "blush": "ee8866", "cloth": "448800 aacc66", "jewel": "aa2200 cc8800",
        "bg": "", "sparkle": "eeeeee",
    },
    "taya": {
        "outline": "220000", "hair": "884400 cc8822 eecc00 eeee88", "skin": "884400 cc8844 eeaa66 eecc88",
        "eye": "000000 ccaacc eeeeee", "blush": "ee8844", "jewel": "0044cc cc2200", "bg": "ee44aa eeeeee",
        "sparkle": "eeeeee",
    },
    "bowie": {
        "outline": "4a0008", "hair": "6b2408 944910 b56d10 de9218 ffdb5a", "skin": "de6d39 ffb69c ffdbbd",
        "eye": "000000 006de7 94b6f7 ffffff", "cloth": "006de7 94b6f7 ffffff", "bg": "006de7 94b6f7 ffffff 00b642",
        "sparkle": "ffffff",
    },
    "may": {
        "outline": "4a2408", "hair": "944910 de9218 ffdb18 ffff9c", "skin": "b56d31 ffb67b ffdb9c",
        "eye": "000000 219221 6bdb4a ffffff", "blush": "ff925a", "cloth": "9492d6", "bg": "ff495a ffb67b",
        "sparkle": "ffffff",
    },
    "janet": {
        "outline": "220000", "hair": "2288aa 88cccc", "skin": "884422 ee8866 eeccaa", "eye": "448800 eeeeee",
        "hat": "440022 cc2266 ee66aa eecc22", "bg": "22aa66 eeeeee 2288aa", "sparkle": "eeeeee",
    },
    "sheela": {
        "outline": "210000 000000", "hair": "6b2408 944910 b56d10 de925a", "skin": "de6d39 ffb67b ffdbbd",
        "eye": "b5b6f7 ffffff", "bg": "006da5 94b6f7 ffffff", "sparkle": "ffffff",
    },
    "rick": {
        "outline": "220000", "hair": "884400 aa6622 cc6600 cc8844", "skin": "884400 cc8844 eeaa88 eeccaa",
        "eye": "000000 0088aa aaaacc eeeeee", "blush": "ee8866", "cloth": "aa2200 440000", "bg": "00ee44 eeeeee",
        "sparkle": "eeeeee",
    },
    "chester": {
        "outline": "002200 442200", "hair": "224422 446622 668822 aacc66", "skin": "aa6622 cc8844 eeaa66 eeccaa",
        "eye": "000000 eeeeee", "cloth": "888888 aaaacc eeeeee", "bg": "6688ee aaaacc", "sparkle": "eeeeee",
    },
    "elric": {
        "outline": "000000", "hair": "4466aa aaaacc eeeeee", "skin": "442200 aa4422 cc8844 eeaa88 eecc88",
        "eye": "aa2200 eeeeee", "hat": "002200 004400 66aa22", "bg": "aaaaee", "sparkle": "eeeeee",
    },
}
STUDY10 = list(LABELS)


def hexs(c):
    return "%02x%02x%02x" % c


def lum(c):
    return sheet.lum(c)


_G = {}


def grid(name, i):
    """Rows of RGB tuples; None where the rip left the sheet's background key inside the portrait."""
    if (name, i) not in _G:
        px = sheet.portrait(name, i).load()
        bg = sheet.sheet_bg(name)
        _G[(name, i)] = [[None if px[x, y] == bg else px[x, y] for x in range(W)] for y in range(H)]
    return _G[(name, i)]


def changed(ga, gb, x, y):
    return ga[y][x] is not None and gb[y][x] is not None and ga[y][x] != gb[y][x]


def expressions(name):
    """(neutral, talking, closed) portrait indices. The closed frame's changes start higher (the eyes)."""
    n = len(sheet.locate_cached(name))
    if n < 3:
        return 0, 1, None
    g = [grid(name, i) for i in range(3)]

    def top(j):
        ys = [y for y in range(H) for x in range(W) if changed(g[0], g[j], x, y)]
        return min(ys) if ys else 99
    return (0, 1, 2) if top(2) <= top(1) else (0, 2, 1)


def diff_box(name, a, b):
    ga, gb = grid(name, a), grid(name, b)
    pts = [(x, y) for y in range(H) for x in range(W) if changed(ga, gb, x, y)]
    if not pts:
        return 0, None
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return len(pts), (min(xs), min(ys), max(xs), max(ys))


def clusters(g, keep):
    """Sizes of 4-connected same-colour clusters among pixels where keep(x, y) is true."""
    seen, sizes = set(), []
    for y in range(H):
        for x in range(W):
            if (x, y) in seen or not keep(x, y):
                continue
            c, stack, n = g[y][x], [(x, y)], 0
            seen.add((x, y))
            while stack:
                a, b = stack.pop()
                n += 1
                for dx, dy in NB:
                    p = (a + dx, b + dy)
                    if 0 <= p[0] < W and 0 <= p[1] < H and p not in seen and keep(*p) and g[p[1]][p[0]] == c:
                        seen.add(p)
                        stack.append(p)
            sizes.append(n)
    return sizes


GEN_LEVELS = [{0x00, 0x22, 0x44, 0x66, 0x88, 0xaa, 0xcc, 0xee},
              {0x00, 0x21, 0x24, 0x49, 0x4a, 0x6b, 0x6d, 0x92, 0x94, 0xb5, 0xb6, 0xdb, 0xde, 0xff}]


def genesis_ok(c):
    return any(all(v in lv for v in c) for lv in GEN_LEVELS) or c == (0xf5, 0xf5, 0xf5)


def bg_mask(name, g):
    """Background: flood fill from the frame's border through the labelled background colours."""
    bgc = {tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in LABELS[name]["bg"].split()}
    m = [[False] * W for _ in range(H)]
    # seeds on the top and side edges only: the bottom edge is the neck and collar, which can share tones
    stack = [(x, y) for y in range(H) for x in range(W)
             if (x in (0, W - 1) or y == 0) and g[y][x] in bgc]
    for x, y in stack:
        m[y][x] = True
    while stack:
        a, b = stack.pop()
        for dx, dy in NB:
            x, y = a + dx, b + dy
            if 0 <= x < W and 0 <= y < H and not m[y][x] and g[y][x] in bgc:
                m[y][x] = True
                stack.append((x, y))
    return m


def material_set(name, mat):
    return {tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in LABELS[name].get(mat, "").split()}


def eye_metrics(name):
    """From the closed-eyes diff, above the mouth's changed rows (some closed frames also smile): the eye
    band (rows), each eye's box, and the gap between them."""
    nt, tk, cl = expressions(name)
    if cl is None:
        return None
    ga, gb = grid(name, nt), grid(name, cl)
    _, mb = diff_box(name, nt, tk)
    pts = [(x, y) for y in range(H) for x in range(W) if changed(ga, gb, x, y) and y < mb[1]]
    xs = sorted({x for x, _ in pts})
    # split into the two eyes at the widest gap in the changed columns
    gaps = [(xs[i + 1] - xs[i], i) for i in range(len(xs) - 1)]
    g, i = max(gaps) if gaps else (0, 0)
    if g < 2:
        left = right = pts
    else:
        cut = xs[i]
        left = [p for p in pts if p[0] <= cut]
        right = [p for p in pts if p[0] > cut]

    def box(ps):
        return min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)
    return box(left), box(right), len(pts)


def chin_row(name):
    """The chin: below the mouth's changed box, the first dark (outline-tone) pixel down the mouth's centre column."""
    nt, tk, cl = expressions(name)
    n, b = diff_box(name, nt, tk)
    if not b:
        return None
    g = grid(name, nt)
    cols = sorted({c for row in g for c in row if c}, key=lum)
    dark = set(cols[:2])
    cx = (b[0] + b[2]) // 2
    for y in range(b[3] + 1, H):
        if g[y][cx] in dark:
            return y
    return None


def strand_boxes(g, colour, m):
    """Each 4-connected cluster of one colour (outside the background): (width, height, pixels)."""
    seen, out = set(), []
    for y in range(H):
        for x in range(W):
            if (x, y) in seen or g[y][x] != colour or m[y][x]:
                continue
            stack, pts = [(x, y)], []
            seen.add((x, y))
            while stack:
                a, b = stack.pop()
                pts.append((a, b))
                for dx, dy in NB:
                    p = (a + dx, b + dy)
                    if 0 <= p[0] < W and 0 <= p[1] < H and p not in seen and g[p[1]][p[0]] == colour and not m[p[1]][p[0]]:
                        seen.add(p)
                        stack.append(p)
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            out.append((max(xs) - min(xs) + 1, max(ys) - min(ys) + 1, len(pts)))
    return out


def pct(v, p):
    s = sorted(v)
    return s[min(len(s) - 1, max(0, round(p / 100 * (len(s) - 1))))]


def rng(v):
    return "%s-%s (median %s)" % (fmt(min(v)), fmt(max(v)), fmt(median(v)))


def fmt(x):
    return ("%.1f" % x) if isinstance(x, float) and x != int(x) else "%d" % x


def report():
    names = sheet.names()
    faces = [n for n in names if n not in NONHUMAN]
    print("# Palette and tones, every sheet (neutral portrait)")
    print("%-8s %4s %5s %6s %8s %7s %6s %7s %7s" % ("char", "cols", "3expr", "genesis", "darkest", "L<30 %", "Lmax", "clust", "orphans"))
    rows = []
    for n in names:
        g = grid(n, 0)
        cols = {c for r in g for c in r if c}
        allc = set(cols)
        for i in range(1, len(sheet.locate_cached(n))):
            allc |= {c for r in grid(n, i) for c in r if c}
        dk = min(cols, key=lum)
        darks = {c for c in cols if lum(c) < 30}
        dshare = sum(c in darks for r in g for c in r) / (W * H)
        sizes = clusters(g, lambda x, y: g[y][x] is not None and g[y][x] not in darks)
        r = dict(n=n, cols=len(cols), allc=len(allc), gen=all(genesis_ok(c) for c in allc), dark=hexs(dk),
                 dshare=100 * dshare, lmax=max(lum(c) for c in cols), clust=sum(sizes) / len(sizes),
                 orph=sum(1 for s in sizes if s == 1), ndark=len(darks))
        rows.append(r)
        print("%-8s %4d %5d %6s %8s %6.1f %6d %7.1f %7d" % (n, r["cols"], r["allc"], "yes" if r["gen"] else "NO",
                                                             r["dark"], r["dshare"], r["lmax"], r["clust"], r["orph"]))
    hum = [r for r in rows if r["n"] in faces]
    print("\nfaces only (%d): colours %s; over 3 expressions %s; dark-tone share %% %s; mean cluster px %s; orphans %s"
          % (len(hum), rng([r["cols"] for r in hum]), rng([r["allc"] for r in hum]), rng([r["dshare"] for r in hum]),
             rng([r["clust"] for r in hum]), rng([r["orph"] for r in hum])))
    print("pure black (#000000) is the darkest tone on %d of %d sheets; a tinted near-black on the rest: %s" % (
        sum(r["dark"] == "000000" for r in rows), len(rows), ", ".join("%s %s" % (r["n"], r["dark"]) for r in rows if r["dark"] != "000000")))
    print("tones darker than L 30 per portrait: %s" % rng([r["ndark"] for r in rows]))

    print("\n# Expressions: which pixels change (neutral -> talking, neutral -> eyes closed)")
    print("%-8s %-24s %-24s %s" % ("char", "talking px, box", "closed px, box", "order on sheet"))
    tk_n, cl_n, tk_w, tk_h, both = [], [], [], [], 0
    for n in names:
        nt, tk, cl = expressions(n)
        if cl is None:
            print("%-8s (two portraits only)" % n)
            continue
        a, ba = diff_box(n, nt, tk)
        b, bb = diff_box(n, nt, cl)
        order = ["neutral", "", ""]
        order[tk], order[cl] = "talking", "closed"
        print("%-8s %4d x%2d-%2d y%2d-%2d      %4d x%2d-%2d y%2d-%2d      %s" % (n, a, ba[0], ba[2], ba[1], ba[3], b, bb[0], bb[2], bb[1], bb[3], ", ".join(order)))
        if n in faces:
            tk_n.append(a)
            cl_n.append(b)
            tk_w.append(ba[2] - ba[0] + 1)
            tk_h.append(ba[3] - ba[1] + 1)
            # does the closed frame also touch the mouth's rows?
            if bb[3] >= ba[1]:
                both += 1
    print("\nfaces: talking changes %s px in a box %s wide x %s tall; eyes-closed changes %s px; "
          "%d of %d closed frames also reach the mouth's rows (a smile with the closed eyes)" % (
              rng(tk_n), rng(tk_w), rng(tk_h), rng(cl_n), both, len(tk_n)))

    print("\n# Framing (faces): eye band, eye size, mouth and chin rows")
    print("%-8s %-10s %-15s %-15s %-6s %-6s" % ("char", "eye rows", "left eye wxh", "right eye wxh", "mouth", "chin"))
    eye_top, eye_bot, mouth_c, chins, eye_w, eye_h, between = [], [], [], [], [], [], []
    for n in faces:
        em = eye_metrics(n)
        if not em:
            continue
        (l, r, _) = em
        nt, tk, cl = expressions(n)
        _, mb = diff_box(n, nt, tk)
        ch = chin_row(n)
        top = min(l[1], r[1])
        bot = max(l[3], r[3])
        g = grid(n, 0)
        print("%-8s %2d-%2d      %2dx%-2d at x%2d     %2dx%-2d at x%2d     %2d-%2d  %-6s" % (
            n, top, bot, l[2] - l[0] + 1, l[3] - l[1] + 1, l[0], r[2] - r[0] + 1, r[3] - r[1] + 1, r[0], mb[1], mb[3],
            ch if ch is not None else "-"))
        eye_top.append(top)
        eye_bot.append(bot)
        mouth_c.append((mb[1] + mb[3]) / 2)
        if ch:
            chins.append(ch)
        if l != r:
            eye_w += [l[2] - l[0] + 1, r[2] - r[0] + 1]
            eye_h += [l[3] - l[1] + 1, r[3] - r[1] + 1]
            between.append(r[0] - l[2] - 1)
    print("\nfaces: eye band from row %s to row %s; eye centre at %.0f%% of the frame's height (median); "
          "closed-eye change box per eye %s wide x %s tall, %s px apart; mouth centre row %s; chin row %s" % (
              rng(eye_top), rng(eye_bot), 100 * median([(a + b) / 2 for a, b in zip(eye_top, eye_bot)]) / H,
              rng(eye_w), rng(eye_h), rng(between), rng(mouth_c), rng(chins)))

    print("\n# Hand-labelled (10 characters): ramps, outline, hair clusters, background")
    print("%-8s %5s %5s %5s %6s %8s %8s %9s %9s %s" % ("char", "hair", "skin", "eye", "bg col", "bg area%", "bg dith%", "hair clu", "hair orph", "outline colours"))
    hair_t, skin_t, bg_area, bg_cols, hclu, edge_out = [], [], [], [], [], []
    extra = []
    for n in STUDY10:
        g = grid(n, 0)
        hair = material_set(n, "hair") - material_set(n, "outline")
        skin = material_set(n, "skin") - material_set(n, "outline")
        eye = material_set(n, "eye")
        bgc = material_set(n, "bg")
        m = bg_mask(n, g)
        area = sum(m[y][x] for y in range(H) for x in range(W))
        # dither: background pixels whose 4 neighbours (in the background) are all another colour (a checker cell)
        dith = 0
        for y in range(H):
            for x in range(W):
                if not m[y][x]:
                    continue
                nbs = [(x + dx, y + dy) for dx, dy in NB if 0 <= x + dx < W and 0 <= y + dy < H and m[y + dy][x + dx]]
                if len(nbs) >= 3 and all(g[b][a] != g[y][x] for a, b in nbs):
                    dith += 1
        hsizes = clusters(g, lambda x, y: g[y][x] in hair and not m[y][x])
        outl = material_set(n, "outline")
        # outline on the figure's edge: figure pixels touching the background
        edge = [(x, y) for y in range(H) for x in range(W) if not m[y][x] and any(
            0 <= x + dx < W and 0 <= y + dy < H and m[y + dy][x + dx] for dx, dy in NB)]
        eo = sum(g[y][x] in outl for x, y in edge) / len(edge) if edge else None
        outline_share = sum(g[y][x] in outl for y in range(H) for x in range(W)) / (W * H)
        top_bg = sum(m[0][x] for x in range(W)) / W
        # the hair's lightest tone: its clusters are the highlight strands
        hl = max(hair, key=lum) if hair else None
        hs = [s for s in strand_boxes(g, hl, m)] if hl else []
        long_ = sum(1 for (w_, h_, n_) in hs if n_ >= 3 and (h_ >= 2 * w_ or w_ >= 2 * h_))
        skin_d = 0
        skin_n = 0
        for y in range(H):
            for x in range(W):
                if g[y][x] in skin and not m[y][x]:
                    skin_n += 1
                    nbs = [g[y + dy][x + dx] for dx, dy in NB if 0 <= x + dx < W and 0 <= y + dy < H]
                    if len(nbs) == 4 and len(set(nbs)) == 1 and nbs[0] != g[y][x] and nbs[0] in skin:
                        skin_d += 1
        extra.append((n, 100 * outline_share, 100 * top_bg, len(hs), sum(n_ for *_, n_ in hs) / max(1, len(hs)), long_,
                      100 * skin_d / max(1, skin_n)))
        hair_t.append(len(hair))
        skin_t.append(len(skin))
        bg_area.append(100 * area / (W * H))
        bg_cols.append(len(bgc))
        hclu.append(sum(hsizes) / max(1, len(hsizes)))
        if eo is not None:
            edge_out.append(100 * eo)
        print("%-8s %5d %5d %5d %6d %8.1f %8.1f %9.1f %9d  %s%s" % (
            n, len(hair), len(skin), len(eye), len(bgc), 100 * area / (W * H), 100 * dith / max(1, area),
            sum(hsizes) / max(1, len(hsizes)), sum(1 for s in hsizes if s == 1), LABELS[n]["outline"],
            ("  (edge pixels in the outline tones: %.0f%%)" % (100 * eo)) if eo is not None else "  (no background)"))
    print("\n10 characters: hair tones %s, skin tones %s (outline not counted); background colours %s, area %% %s; "
          "mean hair cluster %s px; figure edge in outline tones %% %s" % (
              rng(hair_t), rng(skin_t), rng(bg_cols), rng(bg_area), rng(hclu), rng(edge_out)))
    print("\n%-8s %9s %9s %10s %9s %9s %9s" % ("char", "outline%", "top bg%", "hl strands", "hl mean", "hl long", "skin dith%"))
    for n, o, t, k, mn, lg, sd in extra:
        print("%-8s %9.1f %9.1f %10d %9.1f %9d %9.1f" % (n, o, t, k, mn, lg, sd))
    print("10 characters: outline tones are %s %% of the pixels; the top row is background for %s %%; the hair's lightest tone "
          "makes %s clusters (mean %s px), %s of them long strands (3+ px, twice as long as wide)" % (
              rng([e[1] for e in extra]), rng([e[2] for e in extra]), rng([e[3] for e in extra]),
              rng([e[4] for e in extra]), rng([e[5] for e in extra])))
    print("\nRamps, light to dark (L), outline last:")
    for n in STUDY10:
        for mat in ("hair", "skin"):
            cs = sorted(material_set(n, mat), key=lum, reverse=True)
            print("  %-7s %-5s %s" % (n, mat, "  ".join("%s L%d" % (hexs(c), lum(c)) for c in cs)))
    print("\nShared tones (one colour in two materials):")
    for n in STUDY10:
        seen = {}
        for mat, hs in LABELS[n].items():
            if mat in ("sparkle",):
                continue
            for h in hs.split():
                seen.setdefault(h, []).append(mat)
        sh = ["%s=%s" % (h, "+".join(m)) for h, m in seen.items() if len(m) > 1]
        print("  %-7s %s" % (n, ", ".join(sh) or "-"))


def masks():
    """The labelled materials painted flat over each study portrait, for checking the labels by eye."""
    tint = {"bg": (40, 200, 90), "hair": (240, 120, 40), "skin": (250, 210, 170), "outline": (255, 0, 200),
            "eye": (60, 140, 255)}
    k = 3
    im = Image.new("RGB", (5 * (2 * W * k + 12), 2 * (H * k + 16)), (24, 24, 28))
    d = ImageDraw.Draw(im)
    for i, n in enumerate(STUDY10):
        g = grid(n, 0)
        m = bg_mask(n, g)
        lab = Image.new("RGB", (W, H))
        px = lab.load()
        sets = {mat: material_set(n, mat) for mat in tint}
        for y in range(H):
            for x in range(W):
                c = g[y][x]
                if m[y][x]:
                    px[x, y] = tint["bg"]
                    continue
                v = int(lum(c) * 0.3) + 20
                px[x, y] = (v, v, v)
                for mat in ("outline", "eye", "hair", "skin"):
                    if c in sets[mat]:
                        px[x, y] = tint[mat]
                        break
        x0, y0 = (i % 5) * (2 * W * k + 12), (i // 5) * (H * k + 16)
        im.paste(sheet.portrait(n, 0).resize((W * k, H * k), Image.NEAREST), (x0, y0 + 14))
        im.paste(lab.resize((W * k, H * k), Image.NEAREST), (x0 + W * k + 2, y0 + 14))
        d.text((x0, y0 + 1), n, fill=(255, 255, 255))
    os.makedirs(SNAPS, exist_ok=True)
    out = os.path.join(SNAPS, "study-masks.png")
    im.save(out)
    print(out)


if __name__ == "__main__":
    if sys.argv[1:] == ["masks"]:
        masks()
    else:
        report()
