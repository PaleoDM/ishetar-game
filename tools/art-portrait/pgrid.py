"""Grid toolkit for 48x64 portraits: keyed text grids to pixels, stamps, ruled ASCII and previews.

A portrait is a list of 64 strings of 48 keys, one key per pixel:
  '.'  background, filled at render time by a banded backdrop (see backdrop())
  any other key: a palette colour
Stamps are small grids pasted over a portrait: '.' keeps what is under it.
"""
from PIL import Image, ImageDraw

W, H = 48, 64


def parse(text, w=W, h=None):
    """Rows from a triple-quoted block. A leading 'NN ' row number is ignored; '|' marks the right edge."""
    rows = []
    for line in text.strip("\n").split("\n"):
        line = line.strip()
        if not line:
            continue
        head, _, rest = line.partition(" ")
        if head.isdigit() and rest:
            line = rest
        rows.append(line.rstrip("|"))
    for i, r in enumerate(rows):
        if len(r) != w:
            raise ValueError("row %d is %d wide, want %d: %r" % (i, len(r), w, r))
    if h is not None and len(rows) != h:
        raise ValueError("%d rows, want %d" % (len(rows), h))
    return rows


def stamp(text):
    """A stamp: rows of any equal width."""
    rows = [l.strip() for l in text.strip("\n").split("\n") if l.strip()]
    w = len(rows[0])
    for i, r in enumerate(rows):
        if len(r) != w:
            raise ValueError("stamp row %d is %d wide, want %d: %r" % (i, len(r), w, r))
    return rows


def paste(base, st, x0, y0):
    g = [list(r) for r in base]
    for j, r in enumerate(st):
        for i, ch in enumerate(r):
            if ch == ".":
                continue
            x, y = x0 + i, y0 + j
            if 0 <= x < W and 0 <= y < H:
                g[y][x] = ch
    return ["".join(r) for r in g]


def patch(base, edits):
    """Edits as {row: [(x, keys), ...]}: write keys from x on that row ('.' in keys keeps the pixel)."""
    g = [list(r) for r in base]
    for y, segs in edits.items():
        for x, s in segs:
            for i, ch in enumerate(s):
                if ch != ".":
                    g[y][x + i] = ch
    return ["".join(r) for r in g]


def backdrop(bands):
    """A 48x64 field of keys from horizontal bands [(first_row, key), ...] top to bottom, with a
    one-row 50% checker at each seam (SF2's dithered band edge)."""
    out = []
    for y in range(H):
        k = bands[0][1]
        nxt = None
        for i, (r, key) in enumerate(bands):
            if y >= r:
                k = key
                nxt = bands[i + 1] if i + 1 < len(bands) else None
        row = []
        for x in range(W):
            if nxt and y == nxt[0] - 1 and (x + y) % 2 == 0:
                row.append(nxt[1])
            else:
                row.append(k)
        out.append("".join(row))
    return out


def fill_bg(rows, bg):
    return ["".join(bg[y][x] if ch == "." else ch for x, ch in enumerate(r)) for y, r in enumerate(rows)]


def to_image(rows, pal):
    im = Image.new("RGB", (len(rows[0]), len(rows)))
    px = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch not in pal:
                raise KeyError("key %r at %d,%d is not in the palette" % (ch, x, y))
            v = pal[ch]
            px[x, y] = ((v >> 16) & 255, (v >> 8) & 255, v & 255)
    return im


def preview(im, k, grid=True, every=4):
    """Upscaled copy with a faint pixel grid (darker every `every` px)."""
    w, h = im.size
    big = im.convert("RGB").resize((w * k, h * k), Image.NEAREST)
    if grid and k >= 6:
        d = ImageDraw.Draw(big)
        for x in range(w + 1):
            d.line([(x * k, 0), (x * k, h * k)], fill=(40, 40, 48) if x % every else (0, 0, 0))
        for y in range(h + 1):
            d.line([(0, y * k), (w * k, y * k)], fill=(40, 40, 48) if y % every else (0, 0, 0))
    return big


def ruled(rows, label=""):
    w = len(rows[0])
    out = [label] if label else []
    out.append("   " + "".join(str(x // 10) if x % 10 == 0 else " " for x in range(w)))
    out.append("   " + "".join(str(x % 10) for x in range(w)))
    out += ["%2d %s" % (y, r) for y, r in enumerate(rows)]
    return "\n".join(out)


def diff_count(a, b):
    return sum(1 for ra, rb in zip(a, b) for ca, cb in zip(ra, rb) if ca != cb)


def fill_cols(rows, key, cols, y0):
    """Hand-drawn strands for hair and beards, which run down the frame: `cols` maps x to a column string
    whose first character is row y0. Every pixel keyed `key` in `rows` takes its column's tone; a '|' in a
    column string is a reading aid and is dropped, and a string may run past the frame's foot."""
    g = [list(r) for r in rows]
    cs = {x: s.replace("|", "") for x, s in cols.items()}
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch == key:
                s = cs.get(x)
                if s is None or not (0 <= y - y0 < len(s)):
                    raise ValueError("no strand tone for %r at %d,%d" % (key, x, y))
                r[x] = s[y - y0]
    return ["".join(r) for r in g]


def dither(rows, keys):
    """Hand-placed dither: each key in `keys` maps to a pair (a, b) and becomes a 50% checker of the two,
    a on even (x + y), b on odd. SF2 shades skin, cloth and backdrop seams this way."""
    if not keys:
        return rows
    return ["".join(keys[ch][(x + y) % 2] if ch in keys else ch for x, ch in enumerate(r))
            for y, r in enumerate(rows)]


def grid(text, w=W, h=H):
    """Rows written in groups (spaces are dropped), each line optionally led by its row number. One run
    'k~' per row may stand for as many 'k' as the row needs to reach the width."""
    rows = []
    for line in text.strip("\n").split("\n"):
        line = line.strip()
        if not line:
            continue
        head, _, rest = line.partition(" ")
        if head.isdigit() and rest:
            line = rest
        s = line.replace(" ", "")
        if "~" in s:
            i = s.index("~")
            k = s[i - 1]
            s = s[:i - 1] + k * (w - (len(s) - 2)) + s[i + 1:]
        if len(s) != w:
            raise ValueError("row %d is %d wide, want %d: %r" % (len(rows), len(s), w, s))
        rows.append(s)
    if h is not None and len(rows) != h:
        raise ValueError("%d rows, want %d" % (len(rows), h))
    return rows


def leaf(rows, root, tip, width, tones, where=None, serrate=0, tip_key=None, tip_from=0.8, bulge=0.35):
    """One hand-placed leaf, frond or spike, painted over `rows`: a midrib from `root` to `tip` (x, y; may
    lie outside the frame), `width` the half-width at its widest (at `bulge` of the way out), tapering to
    the tip. `tones` maps 'lit', 'shade', 'rib', 'edge' (the lit side's rim) and 'ink' (the shaded side's
    rim) to keys; the light comes from the top-left. `serrate` > 0 notches the edges every that many px
    (fern pinnae). `tip_key` repaints the inner pixels past `tip_from` of the length. `where(key)` limits
    painting to pixels whose current key passes (e.g. only the backdrop). Placed back to front by hand."""
    import math
    ax, ay = root
    bx, by = tip
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    px_, py_ = -uy, ux
    inside = {}
    for y in range(H):
        for x in range(W):
            vx, vy = x - ax, y - ay
            t = (vx * ux + vy * uy) / L
            if t < 0 or t > 1:
                continue
            d = vx * px_ + vy * py_
            prof = (0.5 + 0.5 * t / bulge) if t < bulge else (1 - t) / (1 - bulge)
            w = width * prof
            if serrate and int(t * L) % serrate == 0:
                w *= 0.55
            if abs(d) <= w + 0.25:
                inside[(x, y)] = (t, d)
    g = [list(r) for r in rows]
    for (x, y), (t, d) in inside.items():
        if where is not None and not where(g[y][x]):
            continue
        edge = any((x + dx, y + dy) not in inside for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        nx, ny = (px_, py_) if d >= 0 else (-px_, -py_)
        lit = -(nx + ny) > 0
        if edge:
            k = tones["edge"] if lit else tones["ink"]
        elif abs(d) < 0.55:
            k = tones["rib"]
        else:
            k = tones["lit"] if lit else tones["shade"]
            if tip_key and t >= tip_from:
                k = tip_key
        g[y][x] = k
    return ["".join(r) for r in g]
