"""Tiny grid toolkit for 24x24 map sprites: keyed text grids -> pixels, outline, shadow, mirror,
ruled ASCII views and upscaled previews. No dependencies beyond PIL.

A frame is a list of 24 strings, one character per pixel:
  '.'  transparent
  '#'  ink (the outline colour), drawn by hand for inner lines, eyes and part edges
  any other key: a palette colour
"""
from PIL import Image, ImageDraw

N = 24


def norm(rows):
    """Pad / check a frame: 24 rows of 24 chars."""
    rows = [r.rstrip() for r in rows]
    if len(rows) != N:
        raise ValueError("frame has %d rows, want %d" % (len(rows), N))
    out = []
    for i, r in enumerate(rows):
        if len(r) > N:
            raise ValueError("row %d is %d wide: %r" % (i, len(r), r))
        out.append(r.ljust(N, "."))
    return out


def parse(text):
    """A frame from a triple-quoted block. Rows may carry a 'NN ' row-number prefix (ignored)."""
    rows = []
    for line in text.strip("\n").split("\n"):
        line = line.strip()
        if not line:
            continue
        if line[:2].isdigit() and line[2:3] == " ":
            line = line[3:]
        rows.append(line)
    return norm(rows)


def outline(rows, ink="#"):
    """SF2-style 1 px ink ring: every transparent pixel 4-adjacent to an opaque one."""
    g = [list(r) for r in rows]
    add = []
    for y in range(N):
        for x in range(N):
            if g[y][x] != ".":
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x + dx, y + dy
                if 0 <= a < N and 0 <= b < N and rows[b][a] not in ".":
                    add.append((x, y))
                    break
    for x, y in add:
        g[y][x] = ink
    return ["".join(r) for r in g]


def shadow(rows, spans, ink="#"):
    """Drop shadow: ink spans {y: (x0, x1)} painted only where the frame is transparent."""
    g = [list(r) for r in rows]
    for y, (x0, x1) in spans.items():
        for x in range(x0, x1 + 1):
            if g[y][x] == ".":
                g[y][x] = ink
    return ["".join(r) for r in g]


def mirror(rows):
    return [r[::-1] for r in rows]


def shift(rows, dx=0, dy=0):
    g = [["."] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            a, b = x - dx, y - dy
            if 0 <= a < N and 0 <= b < N:
                g[y][x] = rows[b][a]
    return ["".join(r) for r in g]


def paste(base, patch, x0=0, y0=0):
    """Overlay a patch (list of strings); '.' in the patch keeps the base, '_' erases."""
    g = [list(r) for r in base]
    for j, r in enumerate(patch):
        for i, ch in enumerate(r):
            if ch == ".":
                continue
            x, y = x0 + i, y0 + j
            if 0 <= x < N and 0 <= y < N:
                g[y][x] = "." if ch == "_" else ch
    return ["".join(r) for r in g]


def to_image(rows, pal):
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    px = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == ".":
                continue
            if ch not in pal:
                raise KeyError("key %r at %d,%d is not in the palette" % (ch, x, y))
            v = pal[ch]
            px[x, y] = ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255)
    return im


def strip(frames, pal):
    im = Image.new("RGBA", (N * len(frames), N), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        im.alpha_composite(to_image(f, pal), (i * N, 0))
    return im


def preview(im, k, bg=(96, 104, 112, 255), grid=True):
    """Upscaled copy on a flat background, with a faint pixel grid (darker every 4 px)."""
    w, h = im.size
    base = Image.new("RGBA", (w, h), bg)
    base.alpha_composite(im)
    big = base.resize((w * k, h * k), Image.NEAREST)
    if grid and k >= 6:
        d = ImageDraw.Draw(big)
        for x in range(0, w + 1):
            c = (60, 64, 70, 255) if x % 4 else (30, 32, 36, 255)
            d.line([(x * k, 0), (x * k, h * k)], fill=c)
        for y in range(0, h + 1):
            c = (60, 64, 70, 255) if y % 4 else (30, 32, 36, 255)
            d.line([(0, y * k), (w * k, y * k)], fill=c)
    return big


def ascii(rows, label=""):
    """Ruled view: x ruler on top (tens and units), row numbers on the left."""
    out = []
    if label:
        out.append(label)
    out.append("   " + "".join(str(x // 10) if x % 10 == 0 else " " for x in range(N)))
    out.append("   " + "".join(str(x % 10) for x in range(N)))
    for y, r in enumerate(rows):
        out.append("%2d %s" % (y, r))
    return "\n".join(out)


def ascii_side(frames, labels):
    """Several ruled frames side by side."""
    blocks = [ascii(f).split("\n") for f in frames]
    head = "   " + "  ".join(("%-24s" % l)[:24] for l in labels)
    lines = [head]
    for i in range(len(blocks[0])):
        lines.append("  ".join(b[i] if j == 0 else b[i][3:] for j, b in enumerate(blocks)))
    return "\n".join(lines)
