"""A portrait kit, built from what Lyra's pass taught: a character is a stack of parts (back hair, face,
ears, clothes, beard, hat...), each a shape drawn from polygons and ellipses, cel-shaded by one rule
(light from the top-left: a lit rim on the upper-left edges, a shadow band on the lower-right edges,
the far side a tone darker) and outlined against whatever is behind it. Features are stamps from a
shared library (FEATURES), pasted per expression. Hand touches go last, as patches.

A character module builds a Portrait and calls its methods; present.py and measure.py use it like
lyra.py. Shapes are this project's own drawings; the SF2 base only sets where the eyes, mouth and
chin sit and how big the head is (sheet.py, study.py).
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import pgrid as P  # noqa: E402

W, H = 48, 64
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ISH = os.path.join(ROOT, "ishetar")
ARCH = os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets")


# ---------------------------------------------------------------- shapes (sets of (x, y))
def poly(*pts):
    im = Image.new("1", (W, H), 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=1, outline=1)
    px = im.load()
    return {(x, y) for y in range(H) for x in range(W) if px[x, y]}


def ellipse(cx, cy, rx, ry):
    im = Image.new("1", (W, H), 0)
    ImageDraw.Draw(im).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=1, outline=1)
    px = im.load()
    return {(x, y) for y in range(H) for x in range(W) if px[x, y]}


def rect(x0, y0, x1, y1):
    return {(x, y) for y in range(max(0, y0), min(H, y1 + 1)) for x in range(max(0, x0), min(W, x1 + 1))}


def spans(d):
    """{row: (a, b)} or {row: [(a, b), ...]} -> shape."""
    out = set()
    for y, v in d.items():
        for a, b in (v if isinstance(v, list) else [v]):
            out |= {(x, y) for x in range(a, b + 1)}
    return out


def mirror_x(shape):
    return {(W - 1 - x, y) for x, y in shape}


def line_pts(p, q):
    (x0, y0), (x1, y1) = p, q
    n = max(abs(x1 - x0), abs(y1 - y0))
    return [(round(x0 + (x1 - x0) * t / n), round(y0 + (y1 - y0) * t / n)) for t in range(n + 1)] if n else [tuple(p)]


def polyline(*pts):
    out = []
    for a, b in zip(pts, pts[1:]):
        out += line_pts(a, b)
    return out


# ---------------------------------------------------------------- the portrait
class Part:
    def __init__(self, name, shape, ramp, edge="#", rim=1, shade=2, far=True, cx=None, far_frac=0.22, flat=None):
        """ramp: (light, mid, dark) keys, light first. edge: the outline key. rim / shade: widths of the
        lit rim (upper-left edges) and the shadow band (lower-right edges). far: the side away from the
        light (right of cx) a tone darker. flat: one key for the whole part (no shading)."""
        self.name, self.shape, self.ramp, self.edge = name, set(shape), ramp, edge
        self.rim, self.shade, self.far, self.cx, self.far_frac, self.flat = rim, shade, far, cx, far_frac, flat


class Portrait:
    def __init__(self, key, name, pal, backdrop, base_sheet, base_mirror, refs, lines):
        self.KEY, self.NAME, self.PAL = key, name, pal
        self.BACKDROP = P.backdrop(backdrop)
        self.BASE_SHEET, self.BASE_MIRROR = base_sheet, base_mirror
        self.REFS, self.LINES = refs, lines
        self.OUT = os.path.join(HERE, "out")
        self.EXPRS = ["neutral", "talking", "closed"]
        self.parts = []
        self.lines_ = []      # (points, key, part name or None)
        self.patches = []     # (rows dict) applied after shading, before features
        self.common = []      # stamps for every expression: (stamp, x, y)
        self.expr = {"neutral": [], "talking": [], "closed": []}
        self.dots = []        # (x, y, key)

    def add(self, *a, **k):
        p = Part(*a, **k)
        self.parts.append(p)
        return p

    def line(self, pts, key, part=None):
        self.lines_.append((list(pts), key, part))

    def patch(self, rows):
        self.patches.append(rows)

    def stamp(self, st, x, y, exprs=None):
        if exprs is None:
            self.common.append((st, x, y))
        else:
            for e in exprs:
                self.expr[e].append((st, x, y))

    # ---- rendering
    def base_grid(self):
        owner = [[-1] * W for _ in range(H)]
        for i, p in enumerate(self.parts):
            for x, y in p.shape:
                if 0 <= x < W and 0 <= y < H:
                    owner[y][x] = i
        g = [["."] * W for _ in range(H)]
        for i, p in enumerate(self.parts):
            pts = [(x, y) for (x, y) in p.shape if 0 <= x < W and 0 <= y < H and owner[y][x] == i]
            if not pts:
                continue
            mine = {(x, y) for x, y in pts}
            xs = [x for x, _ in pts]
            cx = p.cx if p.cx is not None else (min(xs) + max(xs)) / 2
            wid = max(xs) - min(xs) + 1
            for x, y in pts:
                if p.flat:
                    g[y][x] = p.flat
                    continue
                lit = any((x - k, y - k) not in p.shape or (x - k, y) not in p.shape and k == 1
                          for k in range(1, p.rim + 1)) if p.rim else False
                dark = any((x + k, y + k) not in p.shape for k in range(1, p.shade + 1)) if p.shade else False
                t = 1
                if dark:
                    t = 2
                elif lit:
                    t = 0
                if p.far and x > cx + wid * p.far_frac and t < 2:
                    t += 1
                g[y][x] = p.ramp[min(t, len(p.ramp) - 1)]
        # lines inside parts
        for pts, key, pname in self.lines_:
            for x, y in pts:
                if not (0 <= x < W and 0 <= y < H):
                    continue
                if pname is None or (owner[y][x] >= 0 and self.parts[owner[y][x]].name == pname):
                    g[y][x] = key
        # outlines: a part's pixel is an edge where it touches background or a part behind it
        out = [row[:] for row in g]
        for y in range(H):
            for x in range(W):
                i = owner[y][x]
                if i < 0 or not self.parts[i].edge:
                    continue
                for dx, dy in NB4:
                    a, b = x + dx, y + dy
                    if b < 0:
                        continue      # the frame's top cuts the crown: no line there
                    if not (0 <= a < W and b < H):
                        continue
                    j = owner[b][a]
                    if j < i:
                        out[y][x] = self.parts[i].edge
                        break
        g = out
        for x, y, k in self.dots:
            g[y][x] = k
        rows = ["".join(r) for r in g]
        for pr in self.patches:
            rows = P.patch(rows, pr)
        return rows

    def compose(self, expr):
        g = self.base_grid()
        for st, x, y in self.common:
            g = P.paste(g, st, x, y)
        for st, x, y in self.expr[expr]:
            g = P.paste(g, st, x, y)
        return g

    def frames(self):
        return {e: P.fill_bg(self.compose(e), self.BACKDROP) for e in self.EXPRS}

    def images(self):
        return {e: P.to_image(g, self.PAL) for e, g in self.frames().items()}

    def main(self):
        os.makedirs(self.OUT, exist_ok=True)
        ims = self.images()
        strip = Image.new("RGB", (48 * 3, 64))
        for i, e in enumerate(self.EXPRS):
            strip.paste(ims[e], (48 * i, 0))
        strip.save(os.path.join(self.OUT, "%s-portrait.png" % self.KEY))
        fr = self.frames()
        cols = {c for g in fr.values() for r in g for c in r}
        print("%s: %d colours; talking changes %d px, eyes closed %d px" % (
            self.NAME, len(cols), P.diff_count(fr["neutral"], fr["talking"]), P.diff_count(fr["neutral"], fr["closed"])))
        if len(cols) > 15:
            print("  WARNING: more than 15 colours")

    def ascii(self, expr="neutral"):
        return P.ruled(P.fill_bg(self.compose(expr), self.BACKDROP), expr)


# ---------------------------------------------------------------- the feature library
def S(text):
    return P.stamp(text)


def eye_pair(kind, x_l, x_r, y, iris=("G", "g"), white="W", shade="M", lash="#", lower="h", crease="e"):
    """Neutral eyes as two stamps (left, right) and their closed versions. kind: 'calm' | 'wide' |
    'sharp' | 'old' | 'glow' | 'beast'. Keys are substituted: D/L iris dark/light, W white, M white's
    shade, # lash, h lower lid, c crease."""
    T = {
        "calm": ("""
...ccccc..
..#######.
.#########
##MDW##DM#
.#WDW##DW.
..WLLLLLM.
...hLLLh..
....hhh...""", """
..ccccc..
.#######.
#########
#MDW##DM#
.WDW##DW#
.MLLLLLW.
..hLLLh..
...hhh..."""),
        "wide": ("""
..#####...
.#######..
##WDDW##..
#WDW##DW#.
#WD####W#.
.WLL##LW..
..hLLLh...
...hhh....""", """
...#####..
..#######.
..##WDDW##
.#WDW##DW#
.#WD####W#
..WL##LLW.
...hLLLh..
....hhh..."""),
        "sharp": ("""
..........
.c######..
##########
#WMDW##D#.
.#WDL##L#.
..hLLLLh..
...hhhh...
..........""", """
..........
..######c.
##########
.#D##WDMW#
.#L##LDW#.
..hLLLLh..
...hhhh...
.........."""),
        "old": ("""
..cccccc..
.ccccccc..
.########.
#WWD##DW#.
.WWDLLDW..
..hcccch..
...cccc...
..........""", """
..cccccc..
..ccccccc.
.########.
.#WD##DWW#
..WDLLDWW.
..hcccch..
...cccc...
.........."""),
        "glow": ("""
..........
..######..
.########.
#WWWWWWW#.
.#WWWWW#..
..LLLLLL..
...hhhh...
..........""", """
..........
..######..
.########.
.#WWWWWWW#
..#WWWWW#.
..LLLLLL..
...hhhh...
.........."""),
        "beast": ("""
..........
..#####...
.#######..
#DDLLDD#..
#DL##LD#..
#DL##LD#..
.#DLLD#...
..####....""", """
..........
...#####..
..#######.
..#DDLLDD#
..#DL##LD#
..#DL##LD#
...#DLLD#.
....####..."""),
    }
    CL = {
        "default": ("""
...ccccc..
..sssssss.
.sSSSSSSss
.sSSSSSSSs
##sSSSSSs#
.h##sss##.
..h.###...
..........""", """
..ccccc...
.sssssss..
ssSSSSSSs.
sSSSSSSSs.
#sSSSSSs##
.##sss##h.
...###.h..
.........."""),
        "beast": ("""
..........
..sssss...
.sSSSSSs..
sSSSSSSs..
#SSSSSS#..
.######...
..........
..........""", """
..........
...sssss..
..sSSSSSs.
..sSSSSSSs
..#SSSSSS#
...######.
..........
.........."""),
    }
    lt, rt = T[kind]
    cl_l, cl_r = CL["beast" if kind == "beast" else "default"]

    tr = str.maketrans({"D": iris[0], "L": iris[1], "W": white, "M": shade, "#": lash, "h": lower, "c": crease})

    def sub(t):
        return S(t.translate(tr))
    return (sub(lt), x_l, y), (sub(rt), x_r, y), (sub(cl_l), x_l, y), (sub(cl_r), x_r, y)


def closed_skin(st, skin_l, skin_m):
    """Closed-eye stamps are drawn in S/s; recolour to the character's skin keys."""
    return [r.replace("S", "\x01").replace("s", skin_m).replace("\x01", skin_l) for r in st]
