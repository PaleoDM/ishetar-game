"""Shared helpers for the Chapter 2-4 monsters' map sprites (mon_<id>.py): layers, edits, the walk's B frames and
the command line. The Chapter 1 monsters carry their own copies of these; this file only gathers them.

A raw layer is a 24-row grid of palette keys with its inner ink ('#') drawn by hand and no outline. `stack()`
outlines each layer on its own and lays it over the ones before it, so a part in front gets its own ink ring.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")
ORDER = ["up_a", "up_b", "right_a", "right_b", "left_a", "left_b", "down_a", "down_b"]
E = "." * 24


def rows(n, *lines):
    """A layer whose first drawn row is n."""
    return G.norm([E] * n + list(lines) + [E] * (24 - n - len(lines)))


def stack(*layers):
    out = [E] * 24
    for l in layers:
        out = G.paste(out, G.outline(G.norm(l)))
    return out


def touch(grid, edits):
    g = [list(r) for r in G.norm(grid)]
    for (x, y), k in edits.items():
        g[y][x] = k
    return ["".join(r) for r in g]


def cut(grid, y0, y1=24):
    """Rows y0..y1-1 cleared."""
    g = G.norm(grid)
    return g[:y0] + [E] * (y1 - y0) + g[y1:]


def legs(grid, y0, lines, dy=0):
    """The raw layer above row y0 shifted dy (the bob), and new rows laid from row y0 + dy down."""
    top = G.shift(cut(grid, y0), 0, dy)
    return G.paste(cut(top, y0 + dy), list(lines), 0, y0 + dy)


def finish(frames, shadow):
    out = {k: G.shadow(v, shadow) if shadow else v for k, v in frames.items()}
    out["left_a"] = G.mirror(out["right_a"])
    out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


def cli(name, build, pal):
    fr = build()
    if sys.argv[1:]:
        for k in sys.argv[1:]:
            print(G.ascii(fr[k], k))
        return
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "mon-%s-map.png" % name)
    G.strip([fr[k] for k in ORDER], pal).save(p)
    print("wrote", p, "(SF2 order: " + ", ".join(ORDER) + ")")


def _h(x, y, seed):
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return ((v * 2654435761) & 0xFFFFFFFF) / 0xFFFFFFFF


def mottle(grid, key, to, rate, seed=1, where=None):
    """Break a flat area: interior pixels of `key` (all four neighbours the same material, not ink or empty) become
    `to` where a fixed hash of (x, y, seed) falls under `rate`, and `where(x, y)` allows it. Deterministic."""
    g = [list(r) for r in G.norm(grid)]
    src = G.norm(grid)
    for y in range(1, 23):
        for x in range(1, 23):
            if src[y][x] != key or (where and not where(x, y)):
                continue
            if all(src[y + dy][x + dx] not in ".#" for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                if _h(x, y, seed) < rate:
                    g[y][x] = to
    return ["".join(r) for r in g]


def sym(n, *halves):
    """A front or back layer drawn as left halves (columns 0-12, 13 keys each), mirrored about column 12."""
    return rows(n, *[h + h[1:12][::-1] for h in halves])


def light(grid, mats):
    """The light from the upper left, as a system: for each (mid, lit, shade), a mid pixel whose right or lower
    neighbour is ink or empty takes the shade, one whose left or upper neighbour is takes the light, and a pixel
    edged on both sides (a 1 px part) stays mid."""
    src = G.norm(grid)
    g = [list(r) for r in src]

    def edge(x, y):
        return not (0 <= x < 24 and 0 <= y < 24) or src[y][x] in ".#"
    for mid, lit, shade in mats:
        for y in range(24):
            for x in range(24):
                if src[y][x] != mid:
                    continue
                d = edge(x + 1, y) or edge(x, y + 1)
                l = edge(x - 1, y) or edge(x, y - 1)
                if d and not l:
                    g[y][x] = shade
                elif l and not d:
                    g[y][x] = lit
    return ["".join(r) for r in g]


def bob(grid, y0, y1, dy):
    """Rows y0..y1-1 moved dy (the upper body's bob over still legs); the rows they leave are cleared."""
    g = G.norm(grid)
    band = [E] * 24
    for y in range(y0, y1):
        band[y] = g[y]
    rest = g[:y0] + [E] * (y1 - y0) + g[y1:]
    return G.paste(rest, G.shift(band, 0, dy))


def paste_rows(grid, y0, layer):
    """Rows from y0 down replaced by the same rows of another layer."""
    g = G.norm(grid)
    lay = G.norm(layer)
    return g[:y0] + lay[y0:]


def streaks(grid, key, cols, y0, y1, to="#", step=1, wave=0):
    """Fold or strand lines: pixels of `key` in the given columns, rows y0..y1-1 (every `step`th row), become `to`.
    With `wave`, each line steps a column aside every `wave` rows, so hair waves instead of ruling straight."""
    g = [list(r) for r in G.norm(grid)]
    for y in range(y0, y1, step):
        for x in cols:
            x = x + ((y - y0) // wave) % 2 if wave else x
            if 0 <= x < 24 and g[y][x] == key:
                g[y][x] = to
    return ["".join(r) for r in g]
