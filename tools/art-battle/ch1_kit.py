"""Shared helpers for Q-30, Chapter 1's monsters redrawn as 96x96 attack-scene sprites to the user's own designs
(Archive/Ishetar Web Game/Art Assets/Monster Sprites/, the front and three-quarter views). Each monster is
ch1_<id>.py; ch1_present.py writes its review sheet.

The method (portrait-grammar.md section 10, battle-sprite-grammar.md): the SF2 enemy's own battle frames give the
pose and the proportions, and are shown beside ours; nothing is generated. Every mass is a hand-placed shape (a
polygon or an ellipse whose points are chosen by hand, filled flat in one tone), every lump, crease, highlight and
claw is placed by hand as a shape, a line or a keyed patch, and the ink ring is SF2's 1 px outline. No shading by
formula, no texture fills.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402

OUT = os.path.join(HERE, "out")
ENEMIES = "../enemies/"


def lump(g, cx, cy, rx, ry, base, lit, seam, where=None, shade=None):
    """One lump placed by hand: its body in `base`, a lit cap where its top edge is (the same ellipse 1 px up and in,
    less the ellipse itself 1 px down), a band of `shade` above its lower rim if given, and a seam in `seam` along
    that rim. A later lump laid over an earlier one cuts it, so packed lumps read as cobbled flesh."""
    body = B.ellipse_pts(cx, cy, rx, ry)
    B.fill(g, body, base, where)
    cap = B.ellipse_pts(cx, cy - 1, max(1, rx - 1), max(1, ry - 1)) - B.ellipse_pts(cx, cy + 1, rx, ry)
    B.fill(g, cap, lit, where)
    if shade:
        band = body - B.ellipse_pts(cx, cy - 2, rx, ry)
        B.fill(g, band, shade, where)
    low = body - B.ellipse_pts(cx, cy - 1, rx, ry)
    B.fill(g, low, seam, where)
    return g


def patch(g, x0, y0, text):
    """A keyed patch drawn by hand: '.' keeps what is there, '_' clears it."""
    rows = [r for r in text.strip("\n").split("\n")]
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == ".":
                continue
            x, y = x0 + i, y0 + j
            if B.inside(x, y):
                g[y][x] = "." if ch == "_" else ch
    return g


def run(name, frames, pal):
    """The command line: no arguments writes out/ch1-<name>-battle.png (the poses side by side); a pose name and a
    box (x0 y0 x1 y1) prints that box as ruled ASCII."""
    fr = frames()
    if len(sys.argv) > 1:
        g = fr[sys.argv[1]]
        box = [int(a) for a in sys.argv[2:6]] or [0, 0, B.N - 1, B.N - 1]
        print(B.ascii(g, *box))
        return
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "ch1-%s-battle.png" % name)
    B.strip([B.to_image(g, pal) for g in fr.values()]).save(p)
    print("wrote", p, "(poses: %s)" % ", ".join(fr))
