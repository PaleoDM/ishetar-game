"""Vessan's attack-scene sprite (96x96, facing right toward the heroes, front three-quarters): the boss of B3, an
original design (D-103) after his approved map sprite (`tools/art-map/npc_vessan.py`) and his old portrait: a gaunt
celestial left alone so long he rotted. Dead pale-blue skin, long dark hair, pointed ears, eyes of light, a broken
tarnished halo, a tattered charcoal robe with a gold collar and rot stains, one hand raised and glowing. His humanoid
form only. Grammar: planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I vessan.py                    # writes out/vessan-battle.png (idle, attack, cast)
    python3 -I vessan.py idle 30 20 80 60   # ruled ASCII of a box of one frame
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import mkit as K  # noqa: E402
from mkit import ell, capsule  # noqa: E402

# 12 colours, ink included, on the Mega Drive's 8 levels, after the map sprite. Shared tones: the hair is the
# robe's two dark steps; the eyes' white is the glow's core (the highlight); the tarnished gold is the halo and
# the collar; the rot is one mossy tone for the stains and the halo's tarnish.
PAL = {
    "#": 0x000000,  # ink
    "h": 0x222244,  # hair; the robe's deepest
    "H": 0x444466,  # hair, lit; the robe's shadow
    "R": 0x666688,  # robe, charcoal
    "Q": 0x8888AA,  # robe, lit
    "s": 0x446688,  # skin shade, the hollows of his face
    "S": 0x88AACC,  # skin, a dead pale blue
    "T": 0xCCCCEE,  # skin, lit
    "L": 0x88CCEE,  # the glow
    "E": 0xEEEEEE,  # his eyes of light, the glow's core (the highlight)
    "Y": 0xAA8844,  # tarnished gold: the broken halo, the collar
    "y": 0x666644,  # tarnish and rot
}
ROBE = ["#", "h", "H", "R", "Q"]
SKIN = ["#", "s", "S", "T"]
REF_FRAMES = {"idle": (K.ENEMIES + "necromancer", 0), "attack": (K.ENEMIES + "necromancer", 3),
              "cast": (K.ENEMIES + "necromancer", 0)}


def halo(cx, cy, r, gap, blaze=False):
    """The broken halo behind his head: a tarnished gold ring with a gap broken out of it and tarnish on it; in the
    cast it blazes white and blue."""
    p = B.new()
    for x, y in ell(cx, cy, r + 1.2, r * 0.9 + 1.2) - ell(cx, cy, r - 1.2, r * 0.9 - 1.2):
        a = math.degrees(math.atan2(y + 0.5 - cy, x + 0.5 - cx))
        if gap[0] < a < gap[1]:
            continue
        if blaze:
            k = "E" if (y + 0.5 - cy) < 0 or (x + y) % 2 else "L"
        else:
            k = "Y" if (y + 0.5 - cy) < r * 0.2 else "y"
            if K.h(x, y, 31) % 5 == 0:
                k = "y"
        p[y][x] = k
    return p


def hair(poly, strands, lit=True):
    """Long dark hair in locks: the mass, then locks parted by ink and lit on their crests, tapering at the tips."""
    p = B.new()
    pts = K.P(*poly)
    K.shade(p, pts, ["#", "h", "H"], R=3, bias=0.05)
    for path in strands:
        pp = []
        for a, b in zip(path, path[1:]):
            pp += B.line_pts(*[int(v) for v in a], *[int(v) for v in b])
        for i, (x, y) in enumerate(pp):
            if (x, y) in pts or i > 1:
                p[y][x] = "#"
                if lit and B.inside(x - 1, y) and i < len(pp) * 0.7:
                    p[y][x - 1] = "H"
    return p


def head(hx, hy, glare=False):
    """The gaunt head, turned toward the heroes: a long narrow skull, hollow cheeks, a narrow chin, the pointed ear
    out through the hair, eyes of light in shadowed sockets."""
    p = B.new()
    K.lit_spike(p, (hx - 4, hy), (hx - 11, hy - 6), 2.2, "T", "S", "s")             # the ear
    K.shade(p, ell(hx, hy, 5.5, 8) | ell(hx + 3, hy + 5, 3.5, 3.5) | ell(hx + 4, hy + 8, 2, 1.5), SKIN, R=3, bias=-0.15)
    K.dab(p, [(hx + 1, hy + 2), (hx + 1, hy + 3), (hx + 2, hy + 4), (hx + 5, hy + 3)], "s")   # the hollows
    K.ink(p, [(hx, hy - 2), (hx + 3, hy - 1)])                                      # the brow's shadow
    K.ink(p, [(hx + 5, hy - 1), (hx + 7, hy - 2)])
    K.dab(p, [(hx + 1, hy), (hx + 2, hy), (hx + 6, hy)], "s")                       # the sockets
    K.dab(p, [(hx + 2, hy), (hx + 6, hy)], "E")                                     # the eyes of light
    if glare:
        K.dab(p, [(hx + 3, hy), (hx + 7, hy), (hx + 1, hy)], "L")
    K.ink(p, [(hx + 8, hy + 1), (hx + 8, hy + 2)])                                  # the nose's edge
    K.ink(p, [(hx + 4, hy + 5), (hx + 7, hy + 5)])                                  # the thin mouth
    return p


def robe(poly, hem_y, folds, lean=0, stains=6, seed=0, panel=None):
    """The tattered robe: shaded charcoal, folds falling from the shoulders (a dark crease, a lit crest), a ragged
    hem torn into strips and points, rot stains; `panel` is the darker robe showing where the cloak hangs open at
    the front, its cloak edge lit."""
    p = B.new()
    pts = K.P(*poly)
    xs = [x for x, y in pts if y >= hem_y - 1]
    for x in range(min(xs), max(xs) + 1):                # the torn hem
        n = K.h(x // 2, 5, seed) % 5
        for j in range(n):
            pts.add((x, hem_y + j))
    pts = {q for q in pts if q[1] <= 90}
    K.shade(p, pts, ROBE, R=6, bias=0.05)
    if panel:
        pp = K.P(*panel) & pts
        K.shade(p, pp, ["#", "h", "H"], R=2, bias=0.1, where=set("hHRQ"))
        for y in range(91):
            row = [x for x, yy in pp if yy == y]
            if row and (min(row) - 1, y) in pts:
                p[y][min(row) - 1] = "Q" if y % 5 else "R"
    for fx, y0 in folds:
        for y in range(y0, 91):
            x = int(fx + lean * (90 - y) / 60)
            if (x, y) in pts and (x + 1, y) in pts:
                p[y][x] = "h" if y < 80 else "#"
                if (x - 1, y) in pts and p[y][x - 1] != "#":
                    p[y][x - 1] = "Q" if (y // 2) % 2 == 0 else "R"
    sp = sorted(pts)
    for i in range(stains):                               # rot stains, spreading from the hem
        x, y = sp[K.h(i, 7, seed) % len(sp)]
        if y > 50:
            K.dab(p, [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1), (x + 2, y + 1)], "y", where=set("HRQ"))
    return p


def collar(cx, cy, w):
    """His hood, down and bunched behind the neck, and the tarnished gold trim running down the robe's front in a V."""
    p = B.new()
    K.shade(p, ell(cx - 5, cy - 1, w * 0.65, 4), ROBE, R=3, bias=0.1)
    K.ink(p, [(cx - 9, cy), (cx - 3, cy + 1)], "h")
    tr = B.new()
    for a0, b0 in (((cx - 1, cy - 1), (cx + 3, cy + 7)), ((cx + 3, cy + 7), (cx + 8, cy - 1))):
        K.ink(tr, [a0, b0], "Y")
    for x, y in B.opaque(tr):
        p[y][x] = "Y"
        if B.inside(x + 1, y) and p[y][x + 1] == ".":
            p[y][x + 1] = "y"
    return p


def arm(pts, radii, bias=0.0):
    p = B.new()
    K.shade(p, K.chain(pts, radii), SKIN, R=2, bias=bias)
    return p


def sleeve(poly, bias=0.0):
    p = B.new()
    pts = K.P(*poly)
    K.shade(p, pts, ROBE, R=3, bias=bias)
    return p


def hand(x, y, up=True):
    """A long-fingered hand, open: the palm and four thin fingers, up or forward."""
    p = B.new()
    K.shade(p, ell(x, y, 2.2, 2.6), SKIN, R=2, bias=0.1)
    for i, dx in enumerate((-2, -1, 1, 2)):
        if up:
            K.ink(p, [(x + dx, y - 2), (x + dx + (dx // 2), y - 6 + abs(dx) // 2)], "S")
        else:
            K.ink(p, [(x + 2, y + dx), (x + 7 - abs(dx) // 2, y + dx + dx // 2)], "S")
    return p


def glow(g, x, y, r=4):
    """The glow in his hand: a soft ring of blue round a white core, motes in it (laid without a ring)."""
    for px, py in ell(x, y, r, r):
        d = math.hypot(px + 0.5 - x, py + 0.5 - y) / r
        if g[py][px] == "." and d > 0.55 and (px + py) % 2 == 0:
            g[py][px] = "L"
        elif d <= 0.5 and g[py][px] in ".S":
            g[py][px] = "E" if d < 0.3 else "L"
    for dx, dy in ((r + 2, -r), (-r - 1, -r - 2), (r, r + 2)):
        if B.inside(x + dx, y + dy) and g[y + dy][x + dx] == ".":
            g[y + dy][x + dx] = "E"
    return g


def feet(g, pts):
    for x, y in pts:
        for dx in range(4):
            if g[y][x + dx] in ".#":
                g[y][x + dx] = "S" if dx < 3 else "s"
        g[y - 1][x + 1] = g[y - 1][x + 1] if g[y - 1][x + 1] != "." else "#"
    return g


def idle():
    parts = [
        halo(50, 15, 12, (-62, -22)),
        hair([(46, 13), (52, 10), (57, 12), (59, 16), (56, 18), (51, 17), (49, 23), (48, 31), (47, 41), (45, 47),
              (42, 45), (41, 35), (42, 25), (44, 17)], [[(47, 17), (44, 30), (43, 43)], [(49, 20), (46, 34), (46, 45)]]),
        robe([(44, 33), (57, 33), (61, 38), (62, 46), (62, 58), (63, 72), (65, 86), (34, 86), (36, 72), (37, 58), (38, 46), (40, 38)],
             86, [(41, 47), (46, 41), (50, 52), (53, 43)], lean=-2, panel=[(56, 38), (61, 41), (64, 91), (55, 91)]),
        arm([(64, 48), (66, 60)], [2.4, 2.0], bias=-0.1),
        collar(51, 35, 11),
        head(53, 22),
        hair([(48, 13), (53, 11), (58, 13), (60, 17), (55, 16), (51, 18), (50, 26), (49, 34), (47, 39), (46, 30), (47, 22)],
             [[(52, 13), (50, 24), (48, 36)], [(55, 13), (53, 18)]]),
        sleeve([(44, 36), (37, 37), (30, 45), (27, 54), (30, 58), (33, 52), (36, 48), (42, 44)]),
        arm([(33, 45), (31, 33)], [2.6, 2.0]),
        hand(31, 30, up=True),
        hand(66, 62, up=False),
    ]
    g = K.compose(*parts)
    glow(g, 31, 27, 4)
    feet(g, [(42, 90), (55, 90)])
    K.floor_shadow(g, 49, 46, rows=2)
    return g


def attack():
    # vessan-strike: he lunges, the front hand thrust at the heroes in claws of light, the other swept back, the
    # robe and the hair streaming behind him
    parts = [
        halo(58, 19, 11, (-50, -10)),
        hair([(52, 15), (58, 13), (64, 15), (66, 19), (62, 22), (57, 21), (52, 26), (44, 32), (34, 36), (36, 30),
              (42, 22), (47, 17)], [[(52, 18), (42, 26), (35, 33)], [(55, 19), (46, 28), (39, 34)], [(50, 16), (40, 22)]]),
        sleeve([(52, 38), (44, 40), (34, 46), (30, 52), (34, 54), (40, 49), (50, 44)], bias=-0.1),
        arm([(42, 44), (33, 49)], [2.4, 2.0], bias=-0.1),
        robe(K.sk([(48, 36), (65, 36), (68, 46), (68, 60), (70, 74), (72, 86), (24, 86), (28, 80), (35, 66), (42, 50)], 4, 36, 86),
             86, [(45, 48), (52, 44), (57, 52), (34, 70)], lean=4, seed=2, panel=[(63, 40), (68, 43), (72, 91), (64, 91)]),
        collar(58, 37, 11),
        head(61, 24, glare=True),
        hair([(56, 15), (61, 13), (66, 15), (68, 19), (63, 18), (59, 20), (57, 28), (55, 36), (53, 30), (55, 24)],
             [[(60, 15), (57, 26), (55, 34)], [(63, 15), (61, 20)]]),
        sleeve([(64, 37), (72, 36), (78, 38), (76, 44), (70, 46), (64, 44)]),
        arm([(74, 40), (82, 38)], [2.4, 2.0]),
        hand(83, 38, up=False),
    ]
    g = K.compose(*parts)
    glow(g, 31, 50, 3)
    claws = B.new()                                  # the claws of light he strikes with
    for dy, ln in ((-3, 5), (0, 7), (3, 5)):
        for i in range(ln):
            x, y = 88 + i, 38 + dy + (i // 4) * (1 if dy > 0 else (-1 if dy < 0 else 0))
            if B.inside(x, y):
                claws[y][x] = "E" if i < ln - 2 else "L"
    B.layer(g, claws)
    feet(g, [(64, 90), (38, 90)])
    K.floor_shadow(g, 50, 56, rows=2)
    return g


def cast():
    # vessan-judgment and vessan-nova: both arms raised in a V, the sleeves fallen back, the halo blazing, light
    # gathering in both hands
    parts = [
        halo(50, 17, 12, (-62, -22), blaze=True),
        hair([(46, 13), (52, 10), (57, 12), (59, 16), (56, 18), (51, 17), (49, 23), (48, 31), (47, 41), (45, 47),
              (42, 45), (41, 35), (42, 25), (44, 17)], [[(47, 17), (44, 30), (43, 43)], [(49, 20), (46, 34), (46, 45)]]),
        robe([(44, 33), (57, 33), (61, 38), (62, 46), (62, 58), (63, 72), (65, 86), (34, 86), (36, 72), (37, 58), (38, 46), (40, 38)],
             86, [(41, 47), (46, 41), (50, 52), (53, 43)], lean=-2, panel=[(56, 38), (61, 41), (64, 91), (55, 91)], seed=1),
        collar(51, 35, 11),
        head(53, 22, glare=True),
        hair([(48, 13), (53, 11), (58, 13), (60, 17), (55, 16), (51, 18), (50, 26), (49, 34), (47, 39), (46, 30), (47, 22)],
             [[(52, 13), (50, 24), (48, 36)], [(55, 13), (53, 18)]]),
        sleeve([(44, 35), (36, 30), (32, 32), (34, 38), (41, 42)]),
        sleeve([(58, 35), (66, 30), (70, 33), (67, 38), (60, 41)]),
        arm([(35, 32), (31, 24)], [2.4, 2.0]),
        arm([(67, 32), (72, 24)], [2.4, 2.0]),
        hand(31, 21, up=True),
        hand(72, 21, up=True),
    ]
    g = K.compose(*parts)
    glow(g, 31, 17, 4)
    glow(g, 72, 17, 4)
    rays = B.new()                                     # the light of judgment round the halo
    for i in range(10):
        a = math.radians(i * 36 + 18)
        if -150 < math.degrees(a) - 360 < -30 or 200 < math.degrees(a) < 340:
            x0, y0 = 50 + math.cos(a) * 15, 17 + math.sin(a) * 13
            x1, y1 = 50 + math.cos(a) * 19, 17 + math.sin(a) * 15.5
            K.ink(rays, [(x0, y0), (x1, y1)], "L")
    for x, y in B.opaque(rays):
        if g[y][x] == ".":
            g[y][x] = rays[y][x]
    feet(g, [(42, 90), (55, 90)])
    K.floor_shadow(g, 49, 46, rows=2)
    return g


def frames():
    return {"idle": idle(), "attack": attack(), "cast": cast()}


if __name__ == "__main__":
    K.run("vessan", frames, PAL, refs=[REF_FRAMES["idle"], REF_FRAMES["attack"]])
