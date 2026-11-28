"""Grid toolkit for 96x96 attack-scene sprites: keyed grids, the reskin's underpainting from a base
sprite, hand-typed patches, strokes and fills, the SF2 outline, and previews.

A frame is a list of 96 lists of one-character keys:
  '.'  transparent
  '#'  ink (pure black: the outline, inner lines, the drop shadow)
  any other key: a colour in the hero's palette

Patches are text blocks pasted at an offset: '.' keeps what is under it, '_' erases to transparent,
and any other key paints. Everything is plain Python and PIL; run the hero scripts with `python3 -I`.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

N = 96
FEET = 91  # lowest opaque row (the figure stands on BATTLE_FEET_Y = 92)
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def new():
    return [["."] * N for _ in range(N)]


def copy(g):
    return [r[:] for r in g]


def rows(g):
    return ["".join(r) for r in g]


def inside(x, y):
    return 0 <= x < N and 0 <= y < N


# ------------------------------------------------------------------ the base (underpainting)

def from_base(sheet, i, keymap, ox, oy, g=None):
    """Lay SF2 sprite i of a sheet into g at (ox, oy), each base colour turned into a hero key by
    keymap {'#RRGGBB': key}. A colour missing from the map is an error, so nothing slips through
    in the base's own colours."""
    import sheets as S
    im = S.sprite_image(sheet, i)
    px = im.load()
    g = g or new()
    for y in range(im.height):
        for x in range(im.width):
            r, gg, b, a = px[x, y]
            if not a:
                continue
            hx = "#%02X%02X%02X" % (r, gg, b)
            if hx not in keymap:
                raise KeyError("%s %d: base colour %s at %d,%d has no key" % (sheet, i, hx, x, y))
            k = keymap[hx]
            if k is not None and inside(ox + x, oy + y):
                g[oy + y][ox + x] = k
    return g


def base_colours(sheet, i):
    """The base sprite's colours, darkest first, with counts (to write a keymap)."""
    import sheets as S
    from collections import Counter
    im = S.sprite_image(sheet, i)
    px = im.load()
    c = Counter("#%02X%02X%02X" % px[x, y][:3] for y in range(im.height) for x in range(im.width) if px[x, y][3])
    lum = lambda h: 0.299 * int(h[1:3], 16) + 0.587 * int(h[3:5], 16) + 0.114 * int(h[5:7], 16)
    return sorted(c.items(), key=lambda kv: lum(kv[0]))


# ------------------------------------------------------------------ patches and strokes

def parse(text):
    """A patch from a triple-quoted block. A leading 'NN ' row number is ignored; rows keep their width."""
    out = []
    for line in text.strip("\n").split("\n"):
        line = line.rstrip()
        s = line.lstrip()
        if len(s) > 3 and s[:2].strip().isdigit() and s[2] == " ":
            s = s[3:]
        out.append(s)
    return out


def paste(g, patch, x0, y0):
    if isinstance(patch, str):
        patch = parse(patch)
    for j, r in enumerate(patch):
        for i, ch in enumerate(r):
            if ch in ". ":
                continue
            x, y = x0 + i, y0 + j
            if inside(x, y):
                g[y][x] = "." if ch == "_" else ch
    return g


def put(g, pts, k):
    for x, y in pts:
        if inside(x, y):
            g[y][x] = k
    return g


def line_pts(x0, y0, x1, y1):
    pts = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            return pts
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def line(g, x0, y0, x1, y1, k, where=None):
    for x, y in line_pts(x0, y0, x1, y1):
        if inside(x, y) and (where is None or g[y][x] in where):
            g[y][x] = k
    return g


def poly_pts(pts):
    """Pixels whose centres fall inside the polygon (even-odd rule)."""
    out = set()
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(N, int(max(ys)) + 1)):
        cy = y + 0.5
        xs = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            if (ay <= cy < by) or (by <= cy < ay):
                xs.append(ax + (cy - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(max(0, int(round(a))), min(N, int(round(b)))):
                out.add((x, y))
    return out


def ellipse_pts(cx, cy, rx, ry):
    out = set()
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1 and inside(x, y):
                out.add((x, y))
    return out


def fill(g, pts, k, where=None):
    for x, y in pts:
        if inside(x, y) and (where is None or g[y][x] in where):
            g[y][x] = k
    return g


def recolor(g, mapping, pts=None):
    it = pts if pts is not None else [(x, y) for y in range(N) for x in range(N)]
    for x, y in it:
        if inside(x, y) and g[y][x] in mapping:
            g[y][x] = mapping[g[y][x]]
    return g


def erase(g, pts):
    return fill(g, pts, ".")


def keys_at(g, keys):
    return {(x, y) for y in range(N) for x in range(N) if g[y][x] in keys}


def opaque(g):
    return {(x, y) for y in range(N) for x in range(N) if g[y][x] != "."}


def shift(g, dx, dy):
    out = new()
    for y in range(N):
        for x in range(N):
            a, b = x - dx, y - dy
            if inside(a, b):
                out[y][x] = g[b][a]
    return out


def mirror(g):
    return [r[::-1] for r in g]


def region(g, x0, y0, x1, y1):
    """A rectangular piece of g (inclusive box) as a patch, for moving parts between frames."""
    return ["".join(g[y][x0:x1 + 1]) for y in range(y0, y1 + 1)]


# ------------------------------------------------------------------ SF2 finishing passes

def outline(g, ink="#", colour_only=False):
    """SF2's 1 px black ring: every transparent pixel 4-adjacent to an opaque one becomes ink.
    colour_only rings only colour (not ink), so an existing outline is not doubled."""
    add = []
    for y in range(N):
        for x in range(N):
            if g[y][x] != ".":
                continue
            for dx, dy in NB4:
                a, b = x + dx, y + dy
                if inside(a, b) and g[b][a] != "." and not (colour_only and g[b][a] == ink):
                    add.append((x, y))
                    break
    for x, y in add:
        g[y][x] = ink
    return g


def edge_ink(g, ink="#"):
    """Turn every opaque pixel touching transparency into ink (closes the outline on the figure itself)."""
    hit = []
    for y in range(N):
        for x in range(N):
            if g[y][x] in ".#":
                continue
            for dx, dy in NB4:
                a, b = x + dx, y + dy
                if not inside(a, b) or g[b][a] == ".":
                    hit.append((x, y))
                    break
    for x, y in hit:
        g[y][x] = ink
    return g


def part(g, a_keys, b_keys, ink="#"):
    """A 1 px ink line where material a meets material b (drawn on a's side), as SF2 parts pieces."""
    hit = []
    for y in range(N):
        for x in range(N):
            if g[y][x] not in a_keys:
                continue
            for dx, dy in NB4:
                a, b = x + dx, y + dy
                if inside(a, b) and g[b][a] in b_keys:
                    hit.append((x, y))
                    break
    for x, y in hit:
        g[y][x] = ink
    return g


def despeckle(g, keys, ink="#"):
    """Single pixels of the given keys with no 4-neighbour of their own key become the majority neighbour."""
    from collections import Counter
    out = copy(g)
    for y in range(N):
        for x in range(N):
            k = g[y][x]
            if k not in keys:
                continue
            nbs = [g[y + dy][x + dx] for dx, dy in NB4 if inside(x + dx, y + dy)]
            if k in nbs:
                continue
            c = Counter(n for n in nbs if n != ".")
            if c:
                out[y][x] = c.most_common(1)[0][0]
    return out


def shadow(g, y0, spans, ink="#"):
    """Drop shadow: ink spans [(x0, x1), ...] on rows y0, y0+1, ... painted only where transparent."""
    for j, (a, b) in enumerate(spans):
        for x in range(a, b + 1):
            if inside(x, y0 + j) and g[y0 + j][x] == ".":
                g[y0 + j][x] = ink
    return g


def texture(g, pts, fn):
    """Repaint pts by fn(x, y, current_key) -> key (or None to keep)."""
    for x, y in list(pts):
        if inside(x, y):
            k = fn(x, y, g[y][x])
            if k is not None:
                g[y][x] = k
    return g


# ------------------------------------------------------------------ output

def hexrgb(v):
    if isinstance(v, str):
        v = int(v.lstrip("#"), 16)
    return ((v >> 16) & 255, (v >> 8) & 255, v & 255)


def to_image(g, pal):
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    px = im.load()
    for y in range(N):
        for x in range(N):
            ch = g[y][x]
            if ch == ".":
                continue
            if ch not in pal:
                raise KeyError("key %r at %d,%d is not in the palette" % (ch, x, y))
            px[x, y] = hexrgb(pal[ch]) + (255,)
    return im


def strip(ims):
    out = Image.new("RGBA", (N * len(ims), N), (0, 0, 0, 0))
    for i, im in enumerate(ims):
        out.alpha_composite(im, (i * N, 0))
    return out


def preview(im, k, bg=(96, 104, 112, 255), grid=False):
    w, h = im.size
    base = Image.new("RGBA", (w, h), bg)
    base.alpha_composite(im)
    big = base.resize((w * k, h * k), Image.NEAREST)
    if grid and k >= 4:
        d = ImageDraw.Draw(big)
        for x in range(0, w + 1, 4):
            c = (30, 32, 36, 255) if x % 8 == 0 else (66, 70, 76, 255)
            d.line([(x * k, 0), (x * k, h * k)], fill=c)
        for y in range(0, h + 1, 4):
            c = (30, 32, 36, 255) if y % 8 == 0 else (66, 70, 76, 255)
            d.line([(0, y * k), (w * k, y * k)], fill=c)
    return big


def ascii(g, x0=0, y0=0, x1=N - 1, y1=N - 1):
    """Ruled text of a box (inclusive): x ruler on top, row numbers on the left."""
    out = ["    " + "".join(str(x // 10 % 10) if x % 10 == 0 else " " for x in range(x0, x1 + 1)),
           "    " + "".join(str(x % 10) for x in range(x0, x1 + 1))]
    for y in range(y0, y1 + 1):
        out.append("%3d %s" % (y, "".join(g[y][x0:x1 + 1])))
    return "\n".join(out)


def bbox(g):
    pts = opaque(g)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def is_edge_ink(g, x, y):
    if g[y][x] != "#":
        return False
    return any(not inside(x + a, y + b) or g[y + b][x + a] == "." for a, b in NB4)


def flat(g, pts, k):
    """Fill a region with one key, inner ink included; the silhouette's own ink ring stays."""
    for x, y in pts:
        if inside(x, y) and g[y][x] != "." and not is_edge_ink(g, x, y):
            g[y][x] = k
    return g


def layer(g, part, ring=True):
    """Lay a separately drawn part (a full 96x96 grid) over g, with its own 1 px ink ring so a line of
    ink always parts it from what is behind (SF2 draws its weapons as separate sprites)."""
    if ring:
        part = outline(copy(part))
    for y in range(N):
        for x in range(N):
            if part[y][x] != ".":
                g[y][x] = part[y][x]
    return g


def rod(g, x0, y0, x1, y1, body, lit, side=-1):
    """A 2 px shaft: the body tone along the line, the lit tone beside it on the lit side (side=-1
    puts it left/up). Outline it with layer()."""
    for x, y in line_pts(x0, y0, x1, y1):
        if inside(x, y):
            g[y][x] = body
    steep = abs(y1 - y0) >= abs(x1 - x0)
    for x, y in line_pts(x0, y0, x1, y1):
        a, b = (x + side, y) if steep else (x, y + side)
        if inside(a, b):
            g[b][a] = lit
    return g


def mail_key(t, x, y):
    """Mail rings for tone t (1 light, 2 mid, 3 dark): 2x2 cells, offset every other ring row."""
    r = y % 2
    c = (x + (y // 2) % 2) % 2
    if t == 1:
        return ("W" if c == 0 else "v") if r == 0 else ("v" if c == 0 else "m")
    if t == 2:
        return ("v" if c == 0 else "m") if r == 0 else ("m" if c == 0 else "M")
    return ("m" if c == 0 else "M") if r == 0 else "M"


def tones_to_mail(g, keys=("1", "2", "3")):
    for y in range(N):
        for x in range(N):
            if g[y][x] in keys:
                g[y][x] = mail_key(keys.index(g[y][x]) + 1, x, y)
    return g


def leftovers(g, pal):
    """Pixels still in a key the palette doesn't have (base keys a region missed): {key: [(x, y), ...]}."""
    out = {}
    for y in range(N):
        for x in range(N):
            if g[y][x] != "." and g[y][x] not in pal:
                out.setdefault(g[y][x], []).append((x, y))
    return out


def settle(g, pal):
    """Each leftover pixel takes the most common palette key among its 8 neighbours (ink if none).
    For a handful of strays only; returns how many were settled so the count shows in the build."""
    from collections import Counter
    n = 0
    for _ in range(3):
        for k, pts in leftovers(g, pal).items():
            for x, y in pts:
                c = Counter(g[y + b][x + a] for a in (-1, 0, 1) for b in (-1, 0, 1)
                            if (a or b) and inside(x + a, y + b) and g[y + b][x + a] in pal and g[y + b][x + a] != ".")
                g[y][x] = c.most_common(1)[0][0] if c else "#"
                n += 1
    return n


def grow(g, pts, n, k, limit=None):
    """Grow a region n px (4-connected) into transparent pixels and ink, painting key k; returns the
    grown region. limit (a set) bounds the growth. Used to loosen a costume past the base's outline."""
    region = {(x, y) for x, y in pts if inside(x, y) and g[y][x] != "."}
    for _ in range(n):
        ring = set()
        for x, y in region:
            for a, b in NB4:
                q = (x + a, y + b)
                if inside(*q) and q not in region and g[q[1]][q[0]] in ".#" and (limit is None or q in limit):
                    ring.add(q)
        for x, y in ring:
            g[y][x] = k
        region |= ring
    return region


def lean(g, pivot, top, dx, x_min=0, x_max=N - 1):
    """Change the lean: rows above `pivot` slide sideways, 0 at the pivot rising to dx at row `top`
    (dx < 0 leans toward the enemy). Only columns x_min..x_max move. The ring is re-closed after."""
    out = copy(g)
    for y in range(0, pivot):
        s = int(round(dx * min(1.0, (pivot - y) / max(1, pivot - top))))
        if not s:
            continue
        row = g[y]
        new = row[:]
        for x in range(x_min, x_max + 1):
            new[x] = "."
        for x in range(x_min, x_max + 1):
            if row[x] != ".":
                a = x + s
                if 0 <= a < N:
                    new[a] = row[x]
        out[y] = new
    return outline(out, colour_only=True)


def move(g, pts, dx, dy):
    """Move a part (the pixels at pts) by (dx, dy); what it uncovers becomes transparent."""
    vals = {(x, y): g[y][x] for x, y in pts if inside(x, y) and g[y][x] != "."}
    for x, y in vals:
        g[y][x] = "."
    for (x, y), k in vals.items():
        if inside(x + dx, y + dy):
            g[y + dy][x + dx] = k
    return outline(g, colour_only=True)


def shear(g, y0, y1, dx, x_min=0, x_max=N - 1):
    """Swing a limb: rows y0..y1 slide sideways, 0 at y0 rising to dx at y1 (columns x_min..x_max only),
    so a leg stays joined at the hip while its foot moves. The ring is re-closed after."""
    out = copy(g)
    for y in range(y0, min(N, y1 + 1)):
        s = int(round(dx * (y - y0) / max(1, y1 - y0)))
        if not s:
            continue
        row = g[y]
        new = row[:]
        for x in range(x_min, x_max + 1):
            new[x] = "."
        for x in range(x_min, x_max + 1):
            if row[x] != "." and 0 <= x + s < N:
                new[x + s] = row[x]
        out[y] = new
    return outline(out, colour_only=True)


def flare(g, xc, y0, y1, dx):
    """Widen cloth below y0: each row duplicates column xc, 0 times at y0 rising to |dx| at y1; dx > 0
    pushes the part right of xc outward, dx < 0 the part left of it. The hem flares, no slit opens."""
    for y in range(y0, min(N, y1 + 1)):
        n = int(round(abs(dx) * (y - y0) / max(1, y1 - y0)))
        if not n:
            continue
        row = g[y]
        if dx > 0:
            g[y] = (row[:xc] + [row[xc]] * n + row[xc:])[:N]
        else:
            g[y] = (["."] * N + row[:xc + 1])[-(xc + 1) - n:][n:] if False else (row[n:xc + 1] + [row[xc]] * n + row[xc + 1:])
    return outline(g, colour_only=True)


def reshadow(g, spans, y0=88):
    """Drop the old shadow (ink under the feet touching no colour) and lay a new one."""
    for _ in range(2):
        low = [(x, y) for x in range(N) for y in range(84, N) if g[y][x] == "#" and not any(
            inside(x + a, y + b) and g[y + b][x + a] not in ".#" for a, b in NB4)]
        erase(g, low)
    return shadow(g, y0, spans)


def trim_front(g, y0, y1, xa, xb):
    """Cut a hem's forward flare: on rows y0..y1 everything left of a line from xa to xb goes."""
    for y in range(y0, y1 + 1):
        e = int(round(xa + (xb - xa) * (y - y0) / max(1, y1 - y0)))
        for x in range(0, e):
            g[y][x] = "."
    return outline(g, colour_only=True)


def segment(x0, y0, x1, y1, keys):
    """A limb segment from (x0, y0) to (x1, y1) on a new part, as wide as `keys` (one key per step
    across, lit side first). Layer it so its ink ring parts it from what it crosses."""
    import math
    part = new()
    n = max(1, int(math.ceil(max(abs(x1 - x0), abs(y1 - y0)))))
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1
    px, py = -dy / ln, dx / ln  # across the limb
    if px > 0 or (px == 0 and py > 0):
        px, py = -px, -py  # the lit side faces up/left
    half = (len(keys) - 1) / 2
    for i in range(n * 2 + 1):
        t = i / (n * 2)
        cx, cy = x0 + dx * t, y0 + dy * t
        for j, k in enumerate(keys):
            o = j - half
            x, y = int(round(cx + px * o)), int(round(cy + py * o))
            if inside(x, y):
                part[y][x] = k
    return part


def connected(g, chain, need=0.9):
    """Does a joint chain (shoulder, elbow, ..., fist) run through the figure? Each segment is sampled
    pixel by pixel; it counts as connected if at least `need` of the samples are opaque."""
    pts = []
    for (ax, ay), (bx, by) in zip(chain, chain[1:]):
        pts += line_pts(int(ax), int(ay), int(bx), int(by))
    hit = sum(1 for x, y in pts if inside(x, y) and g[y][x] != ".")
    return hit / max(1, len(pts)) >= need, hit / max(1, len(pts))
