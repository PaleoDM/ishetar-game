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
