"""Chapter 1's battle maps (Q-36): the pieces that make each of the five battles read like the user's painted
original (the original game's public/assets/maps/*.png, read for placement, colour and mood only, never sampled).

    python3 -I battle.py           # prints each piece's colour count
    python3 -I tiles.py pines 0    # one variant as rows (tiles.build() adds these)

The South Gate: the wall walk and the flat tops of the two gate towers (lavender stone, as painted), over the
town's own rampart face and gate arch. The Hunting Paths: the pine forest, its dark undergrowth and the fallen logs.
Quetzi's Shrine: the round dais of dark flagstones with its ring of pale blocks, the worn steps, the broken walls,
the muted sea, and the rocky cliff-top it stands on (note 52): dry olive ground, scrub and grey rock outcrops.
The Hellhound Den: the red-brown floor, the boulder-and-bone ledges, the fire in its rock niche. The Old Maple's
pieces are in maple.py (Phase 6, note 42), and build() adds them.

Drawn by hand (planning/design/portrait-grammar.md section 10, as it applies to tiles): every mass is a
hand-written row, either literal or as runs ("j8 k l3" = eight j, one k, three l), and every mark is a
hand-made stamp at a hand-chosen coordinate. No rng, no scatter, no formula shading. The tileset grammar
holds (planning/design/tile-grammar.md): ground in the middle values with no ink, blocked features outlined
like the sprites, lit from the upper left, at most 15 colours a tile, edges as overlays keyed on the
neighbour's tile id.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import N, T  # noqa: E402
import tiles as tl  # noqa: E402
from coast import runs, grid, stamp_all, specks, LEAF, MID, DEEP  # noqa: E402


def rows_of(specs, w=N):
    return [runs(s, w).replace("_", ".") for s in specs]


def put(t, rows, x, y):
    """Stamp literal rows ('.' skips); marks may not cross the tile's edge."""
    assert 0 <= x and x + len(rows[0]) <= N and 0 <= y and y + len(rows) <= N, (x, y, len(rows[0]), len(rows))
    t.stamp(rows, x, y)
    return t


def side(side_, keys_fn):
    return tl.side_rows(side_, keys_fn)


# ================================================================ the South Gate: wall walk and tower tops
# The painting shows the wall and its two square towers from above: pale lavender coping round a paved walk.
# Coping Z (lit) Y V K (shade); paving r (lit) q p o (joint).

def _slab_course(offset, h, w=12):
    """One course of flagstones w wide and h tall, as rows: a joint row, then each slab lit on its top and left,
    shaded on its bottom and right. `offset` slides the course (running bond)."""
    top = "o" + "r" * (w - 2) + "q"
    mid = "o" + "r" + "q" * (w - 3) + "p"
    bot = "o" + "p" * (w - 1)
    rows = ["o" * w, top] + [mid] * (h - 3) + [bot]
    rep = N // w
    out = []
    for r in rows:
        line = r * rep
        out.append(line[-offset:] + line[:-offset] if offset else line)
    return out


def wall_walk(v):
    """The wall walk from above: the outer parapet's coping along the top (crenels every 8 px), its shadow, then
    two courses of flagstones. The rampart below draws its own battlements under it."""
    t = grid(["Z7 K Z7 K Z7 K", "Y7 K Y7 K Y7 K", "Y7 K Y7 K Y7 K", "V7 K V7 K V7 K", "K24"] + ["q24"] * 19)
    course = _slab_course(0, 9) + _slab_course(6, 10)
    for i, r in enumerate(course):
        t.g[5 + i] = list(r)
    if v == 0:
        specks(t, [(4, 9, "p"), (5, 9, "p"), (17, 16, "p"), (18, 17, "p"), (9, 20, "c"), (10, 20, "c"), (3, 2, "Z")])
    else:
        specks(t, [(14, 8, "p"), (2, 19, "p"), (3, 19, "p"), (20, 10, "c"), (21, 21, "p"), (11, 1, "Z")])
    return t


def tower_top(v):
    """A gate tower's flat top: big flagstones (12 px) in two courses; the rims come as edges."""
    t = T("q")
    course = _slab_course(6 if v else 0, 12) + _slab_course(0 if v else 6, 12)
    for i, r in enumerate(course):
        t.g[i] = list(r)
    if v == 0:
        specks(t, [(7, 6, "p"), (8, 7, "p"), (19, 17, "p"), (15, 4, "s")])
    else:
        specks(t, [(3, 15, "p"), (4, 15, "p"), (16, 7, "p"), (9, 19, "s"), (21, 3, "c")])
    return t


def tower_rim(s):
    """The tower's parapet where it ends: lit coping on the west, shaded on the east."""
    if s == "w":
        return side("w", lambda i: ["K", "Z" if i % 8 else "V", "Y", "V", "K"])
    return side("e", lambda i: ["K", "V" if i % 8 else "K", "Y", "Z" if i % 8 else "Y", "K"])


# ================================================================ the South Gate's field: big trees and its grass
# Phase 6: the painting's field has big single trees, crowns two to four squares across, where the original's grid
# has its difficult clusters. One tile draws them all: a crown's inside, and edges that round it off with a lobe and an
# ink line on any side where the next square isn't tree, so a cluster of squares draws as one big crown and a lone
# square as a small round tree. Lit on its north and west rims, shaded on its south and east with its shadow on the
# grass, as the sprites are lit.
CROWN_CLUMP = {  # leaf clumps, lit on their top-left (e f), body d c, shade b
    "A": ["..eef...", ".effedd.", "eeedddc.", "eddddccb", ".dccccb.", "..cbbb.."],
    "B": [".eef..", "efedd.", "eddccb", ".dccb.", "..bb.."],
    "C": [".ee.", "eddc", ".cb."],
}
CROWN_BACK = [  # the crown's inside on the torus, so its variants meet: dark clumps (c d) over the deep green b
    ("B", 0, 1), ("B", 7, 0), ("B", 14, 2), ("B", 20, 0), ("B", 3, 7), ("B", 10, 8), ("B", 17, 7),
    ("B", 0, 13), ("B", 7, 14), ("B", 13, 13), ("B", 20, 12), ("B", 4, 19), ("B", 11, 19), ("B", 17, 19),
]
CROWN_TOP = [  # the lit clumps of each variant, inside the tile, and a few ink crevices
    ([("A", 2, 2), ("A", 12, 9), ("B", 3, 15), ("C", 16, 2), ("C", 17, 17)], [(9, 6), (10, 7), (6, 13), (19, 13), (13, 20)]),
    ([("A", 9, 1), ("B", 1, 8), ("A", 12, 14), ("C", 3, 2), ("C", 4, 18)], [(7, 5), (16, 9), (17, 10), (9, 12), (4, 15)]),
    ([("B", 1, 1), ("A", 7, 6), ("B", 15, 1), ("C", 16, 13), ("A", 1, 15)], [(13, 4), (6, 11), (14, 12), (10, 18), (20, 8)]),
]
CROWN_DARK = str.maketrans("fedcb", "dcbba")  # the back clumps sit a step deeper in shade


def crown_inside(v):
    """A big tree's crown where it continues on every side (rough: Trees, defense 1)."""
    t = T("b")
    for (k, x, y) in CROWN_BACK:
        rows = [r.translate(CROWN_DARK) for r in CROWN_CLUMP[k]]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                t.stamp(rows, x + ox, y + oy, wrap=False)
    clumps, ink = CROWN_TOP[v]
    for (k, x, y) in clumps:
        put(t, CROWN_CLUMP[k], x, y)
    for (x, y) in ink:
        t.set(x, y, "#")
    return t


# how far in the crown's edge sits from the square's side, along the side: a lobe per square, so a big crown's outline
# is scalloped as the painting's are; deeper on the south and east, where its shadow falls on the grass
LOBE_NW = [10, 7, 5, 4, 3, 2, 2, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 2, 2, 3, 4, 5, 7, 10]
LOBE_SE = [11, 8, 6, 5, 4, 4, 3, 3, 3, 2, 2, 2, 2, 2, 2, 3, 3, 3, 4, 4, 5, 6, 8, 11]


def crown_rim(side_):
    """The crown's edge on one side, as an overlay: the grass outside, the ink line, then the lit rim (north, west)
    or the shaded underside (south, east), with the crown's shadow on the grass outside the line."""
    t = T(".")
    lit = side_ in "nw"
    prof = LOBE_NW if lit else LOBE_SE
    for i in range(N):
        d = prof[i]
        col = ["d"] * d + ["#"] + (["e", "e" if i % 5 else "f"] if lit else ["a", "b"])
        if not lit:
            for j in range(max(0, d - 2), d):  # the shadow on the grass, just outside the line
                col[j] = "c"
        for depth, k in enumerate(col):
            if side_ == "n":
                t.set(i, depth, k)
            elif side_ == "s":
                t.set(i, N - 1 - depth, k)
            elif side_ == "w":
                t.set(depth, i, k)
            else:
                t.set(N - 1 - depth, i, k)
    return t


# The field's grass (Phase 6): the painting's field is streaked with longer, darker grass in short upright rows, dotted
# with pale stones, here and there a rock or a patch of worn earth. Six variants, every mark placed by hand and kept
# inside the square, so any two meet.
FIELD = {
    "streak": ["e", "c", "c", "c", "b"],                     # a run of longer grass, lit at the tip, dark at the root
    "streak2": ["e", "c", "c", "c", "c", "c", "b"],
    "pair": ["e.e", "c.c", "cec", "c.c", "b.b"],
    "pebble": ["r", "p"],                                      # a pale grey stone, lit on top
    "pebble2": ["rq", "pp"],
    "rock": [".rq.", "rqqp", "qppo", ".bb."],                  # a small rock on the grass (ground: no ink)
    "worn": ["..kkj...", ".kkjkkj.", "kjkkkkkj", ".kkjkk..", "..dkk..."],   # worn earth where feet cross
    "clover": [".e.e.", "ecece", ".cec.", "..c.."],
}
FIELD_LAYOUT = [
    [("streak", 3, 2), ("streak2", 15, 1), ("pair", 9, 11), ("streak", 20, 14), ("streak", 4, 17), ("pebble", 12, 4),
     ("pebble2", 6, 13)],
    [("streak2", 6, 3), ("streak", 18, 2), ("streak", 12, 12), ("pair", 2, 16), ("streak2", 19, 15), ("pebble2", 13, 3),
     ("pebble", 22, 10)],
    [("pair", 15, 2), ("streak", 4, 5), ("rock", 9, 13), ("streak", 19, 13), ("streak", 2, 17), ("pebble", 9, 3),
     ("pebble2", 16, 20)],
    [("streak", 9, 1), ("streak2", 20, 4), ("worn", 3, 9), ("streak", 14, 13), ("pair", 5, 17), ("pebble", 17, 9)],
    [("clover", 2, 2), ("streak", 13, 3), ("streak2", 19, 9), ("streak", 7, 12), ("streak", 16, 17), ("pebble2", 3, 18),
     ("pebble", 22, 2)],
    [("streak2", 2, 1), ("pair", 11, 4), ("streak", 20, 2), ("streak", 5, 14), ("clover", 15, 15), ("pebble2", 18, 11)],
]
FIELD_SPECKS = [[(7, 7, "e"), (17, 6, "c"), (1, 12, "c"), (22, 19, "e"), (11, 17, "c")],
                [(10, 8, "c"), (16, 9, "e"), (1, 4, "e"), (21, 21, "c"), (14, 17, "c")],
                [(2, 10, "e"), (13, 7, "c"), (7, 20, "c"), (22, 3, "c"), (13, 21, "e")],
                [(13, 6, "c"), (2, 20, "c"), (11, 19, "e"), (22, 12, "c"), (7, 3, "e")],
                [(9, 6, "c"), (20, 16, "c"), (1, 9, "e"), (11, 21, "c"), (17, 1, "c")],
                [(15, 9, "c"), (8, 6, "e"), (22, 13, "c"), (9, 16, "c"), (18, 21, "e")],
]


def field_grass(v):
    """The South Gate's field (open: Grass), streaked and stony as the painting's."""
    t = T("d")
    for (k, x, y) in FIELD_LAYOUT[v]:
        put(t, FIELD[k], x, y)
    specks(t, FIELD_SPECKS[v])
    return t


# ================================================================ the Hunting Paths: pines, undergrowth, logs
# A pine in three-quarter view, two tiers of needles: lit d e on the west, c in the middle, b a in the shade,
# an ink outline and a dark trunk foot. 9 wide, 14 tall.
PINE = [
    "....#....",
    "...#e#...",
    "..#dcb#..",
    ".#ddcbb#.",
    ".#dccbb#.",
    "#ddccbbb#",
    "#d#ccb#b#",
    ".#dccbb#.",
    "#ddccbbb#",
    "#edccbbb#",
    "#dcccbba#",
    "#c#cb#a##",
    ".##aJa##.",
    "...###...",
]
# a younger pine, one tier, for the gaps
PINE_S = [
    "...#...",
    "..#e#..",
    ".#dcb#.",
    ".#dcb#.",
    "#ddcbb#",
    "#dccbb#",
    "#c#b#a#",
    ".##J##.",
]


def pines(v):
    """The dense pine forest (blocked): a dark floor (a, b) under three or four pines placed back to front."""
    t = grid(["a24"] * 24)
    specks(t, [(2, 3, "b"), (11, 1, "b"), (20, 6, "b"), (6, 20, "b"), (16, 22, "b"), (22, 15, "b")])
    if v == 0:
        for (pat, x, y) in ((PINE, 1, 0), (PINE, 14, 1), (PINE_S, 9, 6), (PINE, 6, 10), (PINE_S, 17, 15)):
            put(t, pat, x, y)
    elif v == 1:
        for (pat, x, y) in ((PINE_S, 2, 1), (PINE, 9, 0), (PINE, 15, 6), (PINE, 1, 9), (PINE_S, 11, 15)):
            put(t, pat, x, y)
    else:
        for (pat, x, y) in ((PINE, 4, 0), (PINE_S, 16, 0), (PINE, 13, 8), (PINE_S, 1, 12), (PINE, 6, 10)):
            put(t, pat, x, y)
    return t


FERN = {
    "f": ["d...d", ".dcd.", "cdcdc", "..c.."],     # a fern's fan, lit at the frond tips
    "g": [".d.", "dcd", ".c."],                     # a small sprig
    "n": ["c.c", ".a."],                            # needles fallen in a cross
    "s": ["ee", "dc"],                              # a shaft of light on a leaf
}


# Phase 6 (the audit): the painting's rocks on the Hunting Paths are piles of big grey boulders, a pile two or three
# squares across, not gravel. Drawn as the South Gate's trees are: a packed pile of boulders inside, and edges that
# round it off with an ink line where the next square isn't rock, so each cluster of squares is one pile.
ROCK_LUMP = {  # boulders in the pile, lit on the upper left (s r), body q, shade p o, crevices n and ink
    "A": [".nnnnn..", "nssrrqn.", "nsrrrqqn", "nrrrqqqpn", "nqqqqppn", ".nqpppon", "..nnnnnn."],
    "B": [".nnnn.", "nssrqn", "nsrrqpn", "nrqqpn", ".npon", "..nnn."],
    "C": [".nnn.", "nsrqn", "nqqpn", ".nnn."],
}
ROCK_BACK = [("B", 0, 0), ("B", 7, 1), ("B", 14, 0), ("B", 19, 2), ("B", 3, 6), ("B", 10, 7), ("B", 17, 8),
             ("B", 0, 12), ("B", 6, 13), ("B", 13, 12), ("B", 19, 14), ("B", 3, 18), ("B", 10, 19), ("B", 16, 18)]
ROCK_TOP = [[("A", 2, 2), ("A", 12, 9), ("C", 15, 1), ("B", 3, 14), ("C", 16, 17)],
            [("A", 9, 1), ("B", 1, 7), ("A", 11, 13), ("C", 3, 18)],
            [("B", 1, 1), ("A", 7, 6), ("C", 17, 2), ("A", 1, 14), ("C", 16, 15)]]
ROCK_DARK = str.maketrans("srqpo", "rqpoo")  # the boulders behind sit a step deeper in the pile's shade


def boulders(v):
    """A pile of big grey boulders where it continues on every side (blocked: Rock)."""
    t = T("o")
    for (k, x, y) in ROCK_BACK:
        rows = [r.translate(ROCK_DARK) for r in ROCK_LUMP[k]]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                t.stamp(rows, x + ox, y + oy)
    for (k, x, y) in ROCK_TOP[v]:
        put(t, ROCK_LUMP[k], x, y)
    for (x, y, k) in [[(6, 3, "d"), (7, 3, "e"), (5, 4, "c")], [(11, 2, "d"), (12, 2, "e")], [(9, 7, "d"), (10, 7, "c")]][v]:
        t.set(x, y, k)   # moss on a crown
    return t


def rock_rim(side_):
    """The pile's edge on one side: the meadow outside, the ink line, a lit rim (north, west) or the pile's shaded foot
    (south, east) with its shadow on the grass."""
    t = T(".")
    lit = side_ in "nw"
    prof = LOBE_NW if lit else LOBE_SE
    for i in range(N):
        d = prof[i]
        col = ["d"] * d + ["#"] + (["s", "r" if i % 4 else "s"] if lit else ["n", "o"])
        if not lit:
            for j in range(max(0, d - 2), d):
                col[j] = "b"
        for depth, k in enumerate(col):
            if side_ == "n":
                t.set(i, depth, k)
            elif side_ == "s":
                t.set(i, N - 1 - depth, k)
            elif side_ == "w":
                t.set(depth, i, k)
            else:
                t.set(N - 1 - depth, i, k)
    return t


def undergrowth(v):
    """Shaded forest floor under the pines (difficult): dark green (b) with ferns, sprigs and fallen needles."""
    t = grid(["b24"] * 24)
    if v == 0:
        stamp_all(t, FERN, [("f", 2, 2), ("g", 13, 1), ("n", 19, 5), ("f", 9, 9), ("g", 20, 12), ("n", 3, 14),
                            ("f", 15, 17), ("g", 5, 20), ("s", 21, 20), ("n", 11, 21)])
        specks(t, [(7, 6, "a"), (17, 9, "a"), (1, 19, "a"), (22, 2, "c"), (12, 15, "a")])
    else:
        stamp_all(t, FERN, [("g", 3, 1), ("f", 16, 3), ("n", 9, 6), ("f", 4, 11), ("g", 18, 11), ("s", 13, 13),
                            ("n", 20, 18), ("f", 9, 18), ("g", 1, 20)])
        specks(t, [(12, 2, "a"), (1, 8, "a"), (22, 9, "a"), (16, 22, "a"), (7, 16, "c")])
    return t


LOG = [  # a fallen pine across two cells: the cut end's rings lit on the west, bark M L J, moss and a branch stub on top
    "_ #40 _",
    "# O N N O # M6 d2 M8 c d M8 L4 M5 #",
    "# N O O N # L M5 L M3 L2 M6 L M8 L3 M3 L J #",
    "# N O O N # L3 J L4 J L5 J L4 J L6 J L3 J L4 #",
    "# O N N O # J L2 J L J3 L2 J L3 J2 L J3 L2 J L2 J L3 J3 L J2 #",
    "_ # O N # J35 # _",
    "_ _ #38 _ _",
]
STUB = ["#J#", "#M#", "#L#"]  # a snapped branch standing up from the log


def log_piece():
    """A fallen pine log lying across two cells of undergrowth (difficult): logW is its cut end, logE its crown end."""
    w = Wide(2, 1, "b")
    for cx, v in ((0, 0), (1, 1)):
        u = undergrowth(v)
        for y in range(N):
            for x in range(N):
                w.g[y][cx * N + x] = u.g[y][x]
    w.put([seg(r).replace("_", ".") for r in LOG], 3, 9)
    w.put(STUB, 30, 6)
    for (x, y, k) in [(46, 11, "c"), (46, 13, "d"), (45, 15, "c"), (2, 16, "a"), (24, 17, "a"), (40, 17, "a")]:
        w.g[y][x] = k
    return w


# ================================================================ Quetzi's Shrine: dais, steps, broken walls
# The dais is dark slate flagstones (n o p) with a pale diamond inlay (r s); its ring is pale blocks (x w v u t).

def dais(v):
    """The shrine's round dais (open): dark flagstones in a 12 px grid, a pale diamond inlaid across them."""
    t = grid(["o24"] * 24)
    for y in range(N):
        for x in range(N):
            if x % 12 == 0 or y % 12 == 0:
                t.set(x, y, "n")
            elif x % 12 == 1 or y % 12 == 1:
                t.set(x, y, "p")
    # the inlay: a diamond centred on the tile, its lines drawn by hand pixel by pixel
    pts = []
    for i in range(0, 12):
        pts += [(12 - i, i), (11 + i, i), (12 - i, 23 - i), (11 + i, 23 - i)]
    for (x, y) in pts:
        if 0 <= x < N and 0 <= y < N:
            t.set(x, y, "r" if (x + y) % 2 == 0 else "q")
    if v == 0:
        specks(t, [(5, 5, "p"), (18, 17, "p"), (17, 5, "n"), (6, 18, "s")])
    else:
        specks(t, [(4, 16, "p"), (19, 6, "p"), (15, 19, "n"), (8, 3, "s"), (20, 20, "c")])
    return t


def dais_ring(s):
    """The ring of pale fitted blocks round the dais, on any side where the dais ends."""
    def f(i):
        joint = i % 8 == 0
        return ["#", "t" if joint else "x", "t" if joint else "w", "t" if joint else "v", "t" if joint else "u", "#", "n"]
    return side(s, f)


def steps(v, horizontal):
    """Worn pale steps (difficult): four treads, each lit along its front lip and shadowed under it."""
    t = T("w")
    for y in range(N):
        k = y % 6
        row = {0: "x", 1: "w", 2: "w", 3: "v", 4: "u", 5: "t"}[k]
        for x in range(N):
            t.set(x, y, row)
    for y in range(N):  # a joint down each tread, staggered
        jx = 7 if (y // 6) % 2 == 0 else 16
        if y % 6 not in (5,):
            t.set(jx, y, "u")
    marks = [(3, 2, "v"), (4, 2, "v"), (19, 9, "v"), (11, 14, "u"), (12, 14, "v"), (21, 20, "c"), (2, 21, "c")]
    if v:
        marks = [(13, 3, "v"), (5, 8, "u"), (6, 8, "v"), (20, 15, "v"), (9, 20, "c"), (10, 21, "c"), (17, 2, "c")]
    specks(t, marks)
    if not horizontal:  # the same treads turned to run north-south (the dais's west and east stairs)
        t = T.of(["".join(t.g[x][N - 1 - y] for x in range(N)) for y in range(N)])
    return t


RUIN = {  # tan blocks lit on top (x) and west (w), shaded v u, ink outline
    "big": ["#########", "#xxxxxxw#", "#wwwwwwv#", "#wvvvvvu#", "#vuuuuut#", "#########"],
    "small": ["######", "#xxxw#", "#wvvu#", "#vuut#", "######"],
    "tall": ["#####", "#xxw#", "#wvv#", "#wvu#", "#vvu#", "#vut#", "#####"],
}


def ruin_wall(v):
    """A broken wall of fitted blocks on the shrine's dry ground (blocked)."""
    t = ruin_ground(v)
    if v == 0:
        stamp_all(t, RUIN, [("big", 1, 6), ("big", 9, 6), ("small", 17, 7), ("tall", 3, 11), ("big", 8, 11), ("small", 16, 12)])
    else:
        stamp_all(t, RUIN, [("tall", 2, 3), ("big", 7, 5), ("small", 15, 6), ("big", 2, 12), ("small", 11, 12), ("tall", 18, 13)])
    for y in range(18, 20):  # the blocks' shadow on the ground
        for x in range(2, 22):
            if t.get(x, y) not in ("#", "x", "w", "v", "u", "t"):
                t.set(x, y, ")")
    return t


def ruin_ground(v):
    """The cliff-top's dry ground under the broken walls (note 52: no grass), a few tufts and stones placed by hand."""
    t = T("]")
    marks = [("tuft", 2, 1), ("tuft2", 13, 2), ("blade", 20, 4), ("stone", 6, 20), ("tuft", 16, 21), ("blade", 1, 14)] if v == 0 else \
            [("tuft2", 9, 1), ("tuft", 18, 2), ("stone", 3, 2), ("blade", 12, 20), ("tuft", 18, 20), ("blade", 0, 20)]
    stamp_all(t, CLIFF, marks)
    return t


# ================================================================ Quetzi's Shrine: the sea below the cliffs
# Phase 6: the painting's sea is a muted slate teal under an overcast sky, rolling white crests breaking toward the
# cliffs, not the town's bright blue. Two frames, as the water's: each crest slides a pixel, alternate ones opposite.
SEA_CRESTS = [  # (x, y, length) of each crest, hand-placed; a crest is foam over its lit underside, a dark trough below
    [(2, 3, 6), (13, 2, 7), (7, 9, 8), (18, 8, 5), (1, 15, 5), (11, 14, 7)],
    [(5, 2, 7), (16, 4, 6), (1, 8, 5), (10, 10, 8), (17, 14, 5), (4, 15, 6)],
]


def sea(frame, v):
    """The open sea (water: flyers only), deep slate teal with rolling white crests."""
    t = T("$")
    for (x, y) in [(4, 0), (15, 0), (9, 6), (21, 5), (3, 12), (20, 11), (8, 19), (17, 20), (12, 22), (1, 21)]:
        put(t, ["!!!"], min(x, N - 3), y)
    for i, (x, y, n) in enumerate(SEA_CRESTS[v]):
        sx = x + ((1 if i % 2 == 0 else -1) if frame else 0)
        sx = max(0, min(N - n, sx))
        put(t, ["*" * n], sx, y)
        put(t, ["&" * n], sx, y + 1)
        put(t, ["%" * n], sx, y + 2)
        t.set(sx + (n - 1 if frame else 0), y, "I")
    return t


def sea_surf(side_):
    """Where the sea meets the land: surf breaking white over the dark wet rock at the cliffs' foot."""
    if side_ == "s":
        prof = [3, 4, 4, 3, 2, 3, 4, 5, 4, 3, 3, 2, 3, 4, 4, 3, 2, 3, 4, 5, 4, 3, 3, 2]
        return tl.side_rows("s", lambda i: ["!", "o" if i % 3 else "n"] + ["*"] * prof[i] + ["&", "%"])
    return tl.side_rows(side_, lambda i: ["!", "*" if i % 4 == 1 else "&"])


# ================================================================ Quetzi's Shrine: the cliff-top (note 52)
# The painting's shrine stands on a dry rocky cliff-top, not a meadow: weathered olive earth with dry tufts, loose grey
# stones and flat slabs of bedrock or old paving flush with it; dark olive scrub; grey outcrops of flat-topped slabs.
# Three pieces, each drawn for the squares of one terrain and a copy of it (battlemaps.py CLONE_OF): the ground for the
# grass, the scrub for the flowers, the outcrops for the ridge. Ground ( ) [ ] { } on base ], no ink (the grammar's
# ground); scrub : ; < >; rock + - = @ ^ ~, with ink on the outcrops only, lit from the upper left.
CLIFF = {
    "tuft": ["}.}", "{}{", ".[."],                          # a dry tuft, lit at the blade tips, dark at the root
    "tuft2": [".}.}", "{{}{", ".[.["],                      # a wider one
    "blade": [".}", "{[", "[."],                            # a single bent blade
    "dark": ["...[[[[...", ".[[[[[[[[.", "[[[[)[[[[[", "[[[[[[[[[.", ".[[[[[[[..", "...[[[...."],   # dry grass in shade
    "dark2": ["..[[[..", ".[[[[[[", "[[[)[[[", ".[[[[[.", "..[[..."],
    "lite": ["..{{{{...", ".{{{{{{{.", "{{{}{{{{{", ".{{{{{{..", "...{{...."],   # dry grass in the sun
    "lite2": [".{{{..", "{{{{{{", ".{{}{.", "..{{.."],
    "stone": ["^@.", "@=)", ".))"],                         # a loose grey stone, lit on top, its shadow on the earth
    "stone2": [".^^@.", "^~^@=", "@^@=-", ".@=-)", "..)))"],
    "rock": ["..^^@...", ".^~~^@=.", "^~^^@@==", "@^@@@=-=", ".=@==--)", "..))))))"],   # a big stone half sunk in the earth
    "pebs": ["^@...", "=)..^", "...@)"],                    # two pebbles
    "crack": ["(...", ".((.", "...("],                     # a crack in the dry earth
    "streak": ["}", "{", "{", "["],                       # a run of dry grass, lit at the tip, dark at the root
    "streak2": ["}", "{", "{", "{", "["],
    "pair": ["}.}", "{.{", "{}{", "[.["],
    "sprig": [".>.", "><;", ".;."],                         # a scrub sprig that holds on
    "moss": [".;<;.", ";<><;", ".;;:."],                    # a cushion of moss
    "bush": ["..>>>...", ".>><<<;.", ">><<<<;;", "<<<<;;;:", ".;;;;::.", "..)))))."],      # olive scrub, its shadow
    "bush2": [".>>>..", ">><<;.", "<<<;;:", ".;;::)", "..))))"],
    "clump": [".>>.", "><;:", ".:)."],
    "shrub": ["...::::....", "..:>>><:...", ".:>>><<<::.", ":>><<<<<;<:", ":><<<<<;;;:", ":<<<<;;;;;:", ".:;;;;;;::.",
              "..:::::::..", "...)))))))."],                # a big scrub bush, rimmed in its deepest green, its shadow
    "shrub2": ["..::::..", ".:>><<:.", ":>><<<;:", ":><<<;;:", ":<<;;;;:", ".::;;::.", "..)))))."],
}
CLIFF_GROUND = [  # six variants: dry grass over the earth in short upright runs, a tuft, a stone or a half-sunk rock, a
    # crack, a patch in the sun or the shade, a scrub bush; every mark placed by hand inside the square, so any two meet
    ([("streak", 3, 2), ("streak2", 15, 1), ("pair", 9, 11), ("streak", 20, 14), ("tuft", 4, 17), ("blade", 13, 4),
      ("crack", 16, 19)],
     [(12, 3, "{"), (21, 9, "["), (1, 12, "{"), (9, 20, "["), (22, 2, "{"), (7, 8, "{")]),
    ([("streak2", 6, 3), ("streak", 18, 2), ("lite2", 11, 12), ("pair", 2, 16), ("streak2", 19, 15), ("blade", 13, 3)],
     [(7, 10, "["), (20, 9, "{"), (1, 21, "{"), (22, 22, "["), (10, 21, "{"), (3, 13, "[")]),
    ([("pair", 15, 2), ("streak", 4, 5), ("rock", 8, 12), ("streak", 19, 13), ("streak2", 2, 17), ("blade", 20, 20)],
     [(9, 2, "{"), (1, 9, "["), (22, 9, "{"), (13, 21, "["), (6, 22, "{"), (11, 7, "[")]),
    ([("streak", 9, 1), ("streak2", 20, 4), ("dark2", 3, 9), ("streak", 14, 13), ("pair", 5, 17), ("stone", 17, 8)],
     [(2, 2, "{"), (13, 7, "["), (21, 21, "["), (1, 14, "{"), (11, 20, "{"), (22, 13, "[")]),
    ([("tuft", 2, 2), ("streak", 13, 3), ("streak2", 19, 9), ("bush2", 6, 11), ("streak", 16, 17), ("blade", 3, 18)],
     [(1, 9, "["), (11, 10, "{"), (9, 6, "["), (12, 21, "{"), (22, 2, "["), (21, 21, "{")]),
    ([("streak2", 2, 1), ("pair", 11, 4), ("streak", 20, 2), ("streak", 5, 14), ("moss", 15, 15), ("pebs", 17, 10),
      ("crack", 3, 9)],
     [(11, 11, "{"), (21, 7, "["), (1, 21, "{"), (20, 21, "["), (9, 20, "["), (8, 9, "{")]),
]
CLIFF_SCRUB = [  # the flowers' squares: olive scrub where the painting's dark bushes grow among the stones
    [("dark2", 13, 1), ("shrub2", 3, 3), ("bush2", 15, 10), ("clump", 6, 16), ("streak", 18, 18), ("stone", 2, 19)],
    [("lite2", 2, 3), ("shrub2", 12, 2), ("bush", 3, 12), ("clump", 17, 15), ("blade", 20, 20), ("streak", 14, 18)],
]
CLIFF_BRUSH = [  # the painting's thick scrub at the feet of the rocks and the ruins, on squares battlemaps.py names
    [("shrub", 1, 1), ("shrub2", 13, 7), ("shrub2", 3, 14), ("clump", 17, 18), ("streak", 20, 2), ("streak2", 12, 17)],
    [("shrub2", 2, 2), ("shrub", 11, 1), ("shrub", 6, 12), ("clump", 18, 12), ("streak", 2, 18), ("pair", 19, 19)],
]


def cliff_ground(v):
    """The cliff-top's dry ground (open: Grass): olive earth mottled with dry grass in sun and shade, tufts, a few loose
    or half-sunk stones, here and there a worn slab of old paving."""
    t = T("]")
    marks, pts = CLIFF_GROUND[v]
    stamp_all(t, CLIFF, marks)
    specks(t, pts)
    return t


def cliff_scrub(v):
    """The cliff-top's scrub (open: Flowers): dark olive bushes on the dry ground, lit on their upper left."""
    t = T("]")
    stamp_all(t, CLIFF, CLIFF_SCRUB[v])
    specks(t, [[(10, 12, "{"), (21, 13, "["), (1, 9, "{"), (11, 21, "[")], [(9, 7, "{"), (21, 4, "["), (1, 21, "{"), (10, 17, "[")]][v])
    return t


def cliff_brush(v):
    """Thick olive scrub on the cliff-top's ground (open: Grass), placed by hand at the feet of the outcrops and ruins."""
    t = T("]")
    stamp_all(t, CLIFF, CLIFF_BRUSH[v])
    specks(t, [[(9, 12, "{"), (21, 21, "["), (1, 21, "{")], [(9, 9, "{"), (21, 6, "["), (14, 21, "{")]][v])
    return t


# The outcrops: the painting's grey rock, a packed mass of big angular rocks of every size, tilted and overlapping, each
# lit on its top and its upper-left rim, its lower-right side in shade, deep crevices between and a little moss in them.
# The rocks behind sit two steps deeper and wrap round the square, so the squares of a mass meet as one heap; the mass's
# own edge (the rims) carries the outline.
OUTCROP = {
    "R1": ["......+++++....", "....++~~^^^++..", "..++~~^^^^^^@+.", ".+~^^^^^^^^@@@+", "+~^^^^^^^^^@@=+", "+^^^^^^^^@@@==+",
           "+^^^^^@@@@@===+", "+@^@@@@@@@===-+", ".+=@@==@===--+.", "..++=-==--+++..", "....+++++++...."],
    "R2": ["..++++.....", ".+~^^^+++..", "+~^^^^^^@+.", "+^^^^^^@@=+", "+^^^^@@@==+", ".+@@@@@==-+", ".+==@==--+.",
           "..+-=--++..", "...++++...."],
    "R3": ["...+++...", ".++~^^++.", "+~^^^^@@+", "+^^^@@@=+", "+@@@@==-+", ".+=-=-++.", "..++++..."],
    "R4": [".+++..", "+~^@+.", "+^@=-+", ".+=-+.", "..++.."],
}
OUTCROP_BACK = [("R2", 0, 0), ("R3", 9, 1), ("R2", 16, 0), ("R3", 3, 8), ("R2", 11, 7), ("R4", 20, 9), ("R2", 0, 15),
                ("R3", 9, 15), ("R2", 16, 14), ("R4", 5, 21), ("R4", 14, 22)]
OUTCROP_TOP = [
    ([("R1", 0, 1), ("R3", 14, 0), ("R2", 12, 9), ("R4", 3, 13), ("R3", 5, 16), ("R4", 18, 19)],
     [(14, 8), (11, 12), (2, 12), (17, 18)], [(13, 1, ";"), (14, 7, "<"), (1, 12, ";"), (12, 21, "<")]),
    ([("R2", 1, 0), ("R4", 12, 2), ("R1", 8, 6), ("R3", 0, 11), ("R4", 2, 19), ("R3", 15, 16)],
     [(11, 5), (7, 12), (14, 17), (20, 4)], [(11, 4, ";"), (12, 1, "<"), (7, 18, ";"), (22, 15, "<")]),
    ([("R3", 2, 1), ("R2", 11, 1), ("R4", 18, 5), ("R1", 1, 9), ("R2", 13, 13)],
     [(10, 3), (16, 11), (4, 20), (21, 21)], [(10, 2, "<"), (9, 9, ";"), (18, 22, ";"), (22, 3, "<")]),
]
OUTCROP_DARK = str.maketrans("~^@=-", "@=--+")


def cliff_rock(v):
    """A grey rock outcrop where it continues on every side (blocked: Ridge)."""
    t = T("+")
    for (k, x, y) in OUTCROP_BACK:
        rows = [r.translate(OUTCROP_DARK) for r in OUTCROP[k]]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                t.stamp(rows, x + ox, y + oy)
    slabs, ink, moss = OUTCROP_TOP[v]
    for (k, x, y) in slabs:
        put(t, OUTCROP[k], x, y)
    for (x, y) in ink:  # the deepest crevices take the sprites' ink
        t.set(x, y, "#")
    specks(t, moss)
    return t


# where the outcrop ends: how far in its edge sits from the square's side, uneven, with a notch where two squares meet
# so a long run reads as slabs side by side, not a wall and not a row of round stones
RIM = {
    "n": [4, 3, 2, 2, 1, 1, 1, 0, 0, 1, 2, 2, 1, 1, 0, 0, 0, 1, 1, 2, 1, 1, 2, 4],
    "w": [4, 2, 1, 1, 0, 0, 1, 2, 2, 1, 0, 0, 0, 1, 1, 0, 0, 1, 2, 1, 1, 0, 2, 4],
    "e": [4, 3, 2, 1, 1, 2, 2, 1, 0, 0, 1, 1, 2, 2, 1, 0, 0, 1, 1, 2, 2, 1, 2, 4],
    "s": [5, 3, 3, 2, 2, 3, 2, 1, 1, 2, 3, 3, 2, 1, 1, 1, 2, 2, 1, 1, 2, 2, 3, 5],
}


def cliff_rock_rim(side_):
    """The outcrop's edge where the next square isn't rock: the dry ground outside, the ink line, then a lit rim (north,
    west), a shaded one (east), or its front face in shade (south), with its shadow on the ground (south, east)."""
    t = T(".")
    for i in range(N):
        d = RIM[side_][i]
        inner = {"n": ["~" if i % 5 else "^", "^"], "w": ["~" if i % 4 else "^", "^"], "e": ["+", "-"],
                 "s": ["+", "-", "=" if i % 3 else "-", "-"]}[side_]
        col = ["]"] * d + ["#"] + inner
        if side_ in "se" and d:
            col[d - 1] = ")"   # the shadow on the ground, just outside the line
        for depth, k in enumerate(col):
            if side_ == "n":
                t.set(i, depth, k)
            elif side_ == "s":
                t.set(i, N - 1 - depth, k)
            elif side_ == "w":
                t.set(depth, i, k)
            else:
                t.set(N - 1 - depth, i, k)
    return t


def cliff_shadow():
    """The outcrop's shadow on the ground just south of its face (an edge on the ground under it)."""
    prof = [2, 2, 3, 3, 2, 2, 2, 3, 2, 2, 1, 2, 2, 3, 3, 2, 2, 2, 3, 2, 2, 1, 2, 2]
    return tl.side_rows("n", lambda i: [")"] * prof[i] + (["["] if i % 3 == 0 else []))


def cliff_rock_wet():
    """The outcrop's top where the sea lies north of it: the rock runs straight to the drop, dark and wet."""
    return tl.side_rows("n", lambda i: ["+", "-" if i % 3 else "+", "=" if i % 4 == 2 else "."])


CLIFF_LIP = [3, 3, 4, 3, 2, 3, 3, 4, 4, 3, 2, 3, 3, 3, 4, 3, 3, 2, 3, 4, 3, 3, 2, 3]


def cliff_lip():
    """The ground's edge where the sea lies north of it: a crumbling lip of rock above the drop, its rim catching the
    light, a dry blade over it here and there."""
    def f(i):
        d = CLIFF_LIP[i]
        keys = ["+", "-"] + ["="] * (d - 2) + ["^" if i % 4 else "@"]
        if i % 7 == 3:
            keys.append("}")
        return keys
    return tl.side_rows("n", f)


def dry_fringe(side_):
    """The dry ground's ragged lip over a step's end, as the grass lip is over paths (the grass fringe's profile)."""
    def f(i):
        d = tl.LIP[i]
        keys = ["]"] * d
        keys[d - 1] = "["
        if d >= 3:
            keys[d - 2] = "{" if i % 2 else "]"
        if i % 6 == 1:
            keys[0] = "}"
        return keys
    return tl.side_rows(side_, f)


CLIFF_IDS = ["cliffGround", "cliffScrub", "cliffBrush"]


# ================================================================ the Hellhound Den
# Red-brown floor: i (base), h (dark), j (grit), z (the hellfire's red cast); bones x w v; rock o p q n.
BONE = {
    "femur": ["#x#####x#", "xwxxxxxwx", "#w#####w#"],
    "skull": [".###.", "#xxw#", "#x#x#", "#wwv#", ".#v#."],
    "rib": ["x.x.x", "w.w.w", ".v.v."],
    "grit": [".j", "jh"],
    "clod": ["hh", "h."],
}


def den_floor(v):
    """The den's floor (open): grey-brown dust with grit and the fire's red cast; the fourth variant has gnawed bones."""
    t = grid(["i24"] * 24)
    marks = [
        [("grit", 3, 3), ("clod", 15, 2), ("grit", 20, 9), ("clod", 6, 12), ("grit", 12, 17), ("clod", 19, 20), ("grit", 2, 20)],
        [("clod", 2, 2), ("grit", 18, 3), ("grit", 9, 10), ("clod", 14, 13), ("grit", 4, 17), ("clod", 16, 18)],
        [("grit", 7, 1), ("clod", 20, 5), ("grit", 2, 9), ("clod", 11, 11), ("grit", 18, 15), ("grit", 6, 19)],
        [("rib", 4, 14), ("grit", 3, 4), ("clod", 18, 16), ("grit", 11, 20), ("grit", 15, 6)],
    ][v]
    stamp_all(t, BONE, marks)
    specks(t, [[(9, 6, "z"), (17, 13, "z"), (5, 17, "h")], [(21, 12, "z"), (13, 2, "j"), (7, 21, "z")],
               [(14, 3, "z"), (3, 14, "h"), (21, 21, "z")], [(20, 2, "z"), (10, 12, "h"), (22, 22, "j")]][v])
    return T.of([r.translate(DUST) for r in t.rows()])


# Phase 6: the painting's den floor is grey-brown dust, the hellfire's red cast in it, not orange earth
DUST = str.maketrans("ijh", "uvt")


def den_wall(v):
    """The den's rock (blocked): near-black, the cave's dark beyond the torchless chamber, with a few faint lumps."""
    t = grid(["U24"] * 24)
    lumps = [[(3, 4), (15, 2), (9, 11), (19, 13), (5, 18), (14, 20)], [(7, 2), (18, 6), (2, 12), (12, 15), (20, 20), (8, 21)]][v]
    for (x, y) in lumps:
        put(t, [".t.", "tnU"], x, y)
    return t


DEN_FACE = [  # where floor lies below: the rock's lit face over an ink foot, warm grey-brown (t u v w)
    "U#UU##U#UUU#U##UU#UU#U#U",
    "#tu#tuut#tuu#ttu#tuut#tu",
    "tuvutuvvutuvuttuvvuttuvu",
    "uvwvuvwwvuvwvuuvwwvuuvwv",
    "uvvvuvvwvuvvvutuvwvuuvvv",
    "tuvutuvvutuuvuttuvvutuvu",
    "ttuutuuvuttuuuttuuvuttuu",
    "UttuUtuutUttuUttuutUttuU",
    "UUttUUttUUUttUUUttUUUtUU",
    "UUUUUUUUUUUUUUUUUUUUUUUU",
    "########################",
]


def den_face():
    t = T(".")
    put(t, DEN_FACE, 0, 13)
    return t


def den_rim(s):
    return side(s, lambda i: ["#", "v" if i % 5 == 2 else "u", "t", "U" if i % 3 else "t"])


# Phase 6: the painting's den has single big boulders, dark and round, a square or more across, not heaps of stones.
BOULDER_D = {  # dark cool grey, a little light on the upper left (q p), body o, shade n U, ink outline, contact shadow
    "big": [
        ".......########.......",
        ".....##ppqqppooo##....",
        "....#ppqqqqpppoooo#...",
        "...#pqqqqqppppooooo#..",
        "..#ppqqqpppppoooooon#.",
        "..#pqqpppppoooooooon#.",
        ".#ppppppppoooooooonnn#",
        ".#pppppppoooooooonnnn#",
        "#ppppppooooooooonnnnn#",
        "#opppoooooooooonnnnnU#",
        "#oooooooooooonnnnnnnU#",
        "#ooooooooonnnnnnnnnUU#",
        ".#oooonnnnnnnnnnnUUU#.",
        ".#nnnnnnnnnnnnnUUUUU#.",
        "..##nnnnnnnnUUUUUU##..",
        "....##############....",
        "....tttttttttttttt....",
    ],
}


def den_rocks(v):
    """Boulders on the den floor (difficult): one big round boulder a square across, gnawed bones beside it."""
    t = den_floor(v)
    if v == 0:
        put(t, BOULDER_D["big"], 1, 2)
        stamp_all(t, BONE, [("rib", 2, 20)])
    elif v == 1:
        put(t, BOULDER_D["big"], 2, 5)
    else:
        put(t, BOULDER_D["big"], 0, 0)
        stamp_all(t, BONE, [("skull", 17, 17)])
    return t


# The cave's mouth (Phase 6): the painting's arch over the passage out, a band of pale rock springing from columns on
# both sides, stalactites hanging under it, the passage floor in its shade. Four cells over the passage's top row and
# the two wall cells it springs from are one picture; the columns down the passage, the arch's crown on the floor
# above and its shade on the floor below are edges, keyed on these cells.
ARCH_FLOOR = ["denArch%02d" % x for x in range(6, 10)]
ARCH_WALL = ["denArchW", "denArchE"]
def fit(spec, w):
    """A hand-written run spec cut or stretched to width w at its end (its last run carries on, so a row's runs needn't
    be counted to the pixel)."""
    out = "".join(t[0] * (int(t[1:]) if len(t) > 1 else 1) for t in spec.split())
    return (out + out[-1] * w)[:w]


def _arch_left():
    """The arch's west half, 72 x 24 (x 0-23 the west wall cell, 24-71 two floor cells), as hand-written runs: a thick
    lumpy band of pale rock across the top, springing from a ribbed column on the wall cell's inner side; its dark
    underside; stalactites hanging under it over the floor ('.')."""
    band = [  # rows 0-9: the band, light along its top, its lumps lit on their upper left, the column under its west end
        "U11 t1 u2 v3 w4 v2 w5 x1 w3 v3 w6 v2 w4 x1 w2 v4 w5 v3 w3 x1 w4 v3 w3",
        "U10 t1 u2 v2 w3 v3 u1 v2 w4 v3 u2 v2 w5 v3 u1 v2 w4 v4 u1 v3 w3 v2 u1 v3 w4 v2 u1",
        "U10 t1 u1 v2 w2 v2 u3 v3 w2 v2 u4 v3 w3 v2 u3 v3 w2 v3 u3 v2 w3 v2 u3 v3 w2 v2",
        "U10 t1 u1 v2 w2 v1 u2 t1 u3 v3 u2 t1 u3 v3 w1 v1 u3 t1 u2 v3 u3 t1 u3 v3 w1 v1 u3 t1 u2 v3 u2",
        "U11 t1 u1 v2 w1 v1 u2 t2 u2 v2 u2 t2 u3 v2 u2 t2 u3 v2 u2 t2 u2 v2 u3 t2 u2 v2 u2 t2 u2 v2 u2",
        "U11 t1 u2 v1 w1 v1 u2 t1 u4 t1 u3 t2 u4 t1 u3 t2 u3 t1 u4 t2 u3 t1 u3 t2 u4 t1 u3 t2 u3",
        "U12 t1 u1 v1 w1 v2 u1 t2 u2 t3 u2 t3 u2 t2 U1 t2 u2 t3 u2 t2 U1 t2 u2 t3 u2 t2 U1 t2 u2 t3 u2",
        "U12 t1 u2 v1 w1 v2 u2 t1 U2 t2 U1 t2 U2 t1 U2 t2 U1 t2 U2 t1 U2 t2 U1 t2 U2 t1 U2 t2 U1 t2 U2",
        "U12 t1 u2 v1 w1 v2 u2 t1 U2 U50",
        "U12 t1 u2 v1 w1 v2 u2 t1 U2 .50",
    ]
    rows = [list(fit(r, 72)) for r in band]
    for y in range(10, N):  # the column, x 12-23, down to the cell's foot
        rows.append(list(fit(COLUMN, 72)))
    for y in range(9, N):   # its ribs
        rows[y][15] = "t" if y % 4 else "u"
        rows[y][19] = "t" if y % 3 == 0 else rows[y][19]
    for (x, k) in [(24, "m"), (28, "L"), (33, "s"), (37, "L"), (42, "m"), (46, "s"), (50, "L"), (55, "m"), (60, "s"),
                   (63, "L"), (68, "m")]:   # stalactites under the band, hand-placed
        for dy, r in enumerate(TOOTH[k]):
            for dx, c in enumerate(r):
                if c != "." and x + dx < 72:
                    rows[8 + dy][x + dx] = c
    return ["".join(r) for r in rows]


COLUMN = "U12 t1 u2 v1 w1 v2 u2 t1 U2 .50"   # x 12-23: the arch's column on the wall cell's inner side, its face in shade
TOOTH = {  # stalactites: L long, m middle, s short; lit (p q) down the west side, dark (n) on the east
    "L": ["Uqon", "Upon", "Upon", ".pn.", ".pn.", ".on.", ".on.", "..n.", "..n."],
    "m": ["Uqon", "Upon", ".pn.", ".on.", ".on.", "..n."],
    "s": ["qon", "pon", ".n.", ".n."],
}
ARCH_LEFT = _arch_left()
ARCH = [r + r[::-1] for r in ARCH_LEFT]  # 144 x 24: wall, four floor cells, wall; '.' is the floor or rock under it


def den_arch():
    """The arch's six cells, cut from one picture over the den's floor (and its rock, in the wall cells)."""
    rows = ARCH
    cells = []
    for i in range(6):
        if i in (0, 5):
            base = den_wall(i // 5)
        else:
            base = den_floor((i + 1) % 4)
            for y in range(12):  # the passage floor in the arch's shade, deepest under it
                for x in range(N):
                    if y < 9 or (x + y) % 3 == 0:
                        base.set(x, y, "t")
        for y in range(N):
            for x in range(N):
                k = rows[y][i * N + x]
                if k != ".":
                    base.set(x, y, k)
        cells.append(base)
    return cells


def den_column(side_):
    """A rock column down the passage's side (an edge on the cave wall where floor lies beside it): the arch's column
    carried down (its x 12-23), ribs and all, as the painting's passage is lined."""
    t = T(".")
    col = fit(COLUMN, N)
    for y in range(N):
        row = list(col)
        row[15] = "t" if y % 4 else "u"
        row[19] = "t" if y % 3 == 0 else row[19]
        for x in range(12, N):
            t.set(x if side_ == "e" else N - 1 - x, y, row[x])
    return t


def arch_crown():
    """The arch's crown seen above the passage (an edge on the floor cell north of it): the pale band's top."""
    t = T(".")
    prof = [3, 3, 4, 4, 4, 5, 5, 5, 5, 5, 4, 4, 4, 4, 5, 5, 5, 5, 4, 4, 4, 3, 3, 3]
    for x in range(N):
        d = prof[x]
        for j in range(d):
            y = N - 1 - j
            t.set(x, y, "u" if j == 0 else "v" if j < d - 1 else "w" if x % 4 else "x")
        t.set(x, N - 1 - d, "t")
    for (x, y) in [(5, 21), (13, 22), (19, 21)]:
        t.set(x, y, "w")
    return t


def arch_shade():
    """The arch's shade on the passage floor just inside it (an edge on the floor cell south of it)."""
    t = T(".")
    prof = [5, 4, 4, 5, 6, 5, 4, 4, 5, 5, 6, 5, 4, 5, 5, 4, 4, 5, 6, 5, 5, 4, 4, 5]
    for x in range(N):
        for y in range(prof[x]):
            t.set(x, y, "t")
        if (x * 7) % 5 == 0:
            t.set(x, prof[x], "t")
    return t


DEN_BACK = [  # the back wall's dark rock above the niche, faint warm lumps, the niche's deeper dark (U, then #)
    "UUUUUUUUUUUUUUUUUUUUUUUU",
    "UUUtUUUUUUUtUUUUUtUUUUUU",
    "UUtutUUUUUtutUUUtutUUUUU",
    "UtuvutUUUtuvutUtuvutUUUU",
    "UtuvvutUUtuuvttuuvutUUUU",
    "UUtuutUUttUUUtuutUtUtUUU",
    "UUUttUUU##########UttutU",
    "UUUUUU##############ttUU",
    "UUUU#################UUU",
    "UUU##################UUU",
    "UU####################UU",
    "UU####################UU",
    "U######################U",
    "U######################U",
    "U######################U",
    "U######################U",
] + ["#" * 24] * 8


FIRE = [  # embers on the hearth stones, flames rising from them, gold and white at the core
    "......B.......",
    ".....BC....B..",
    "..B..BCB..BC..",
    "..BC.ACPB.BCB.",
    ".BCPBACPCBACB.",
    ".ACPPCSPPCPCA.",
    "zACPSSSSPPCAz.",
    "zAACPSSPCCAAz.",
    "yzAACCCCAAzzy.",
    "#ypyzyzyzyzp#.",
    "#qp#pq#pqp#qp#",
    ".#o#oo#ooo#oo#",
]


def den_fire():
    """The hellhound's fire, burning in a niche at the foot of the den's back wall (blocked)."""
    t = T.of(DEN_BACK)
    put(t, FIRE, 5, 10)
    specks(t, [(3, 14, "y"), (20, 13, "y"), (2, 20, "z"), (21, 19, "z"), (19, 21, "y")])
    return t


# ================================================================ the Old Maple: maple.py (Phase 6, note 42)

# a keyed canvas cut into cells, for the pieces that span more than one (the fallen logs)
class Wide:
    """A keyed canvas w cells by h cells, cut into tiles (a fallen log is 2 by 1)."""

    def __init__(self, cw, ch, fill):
        self.cw, self.ch = cw, ch
        self.g = [[fill] * (cw * N) for _ in range(ch * N)]

    def put(self, rows, x, y):
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c != ".":
                    self.g[y + dy][x + dx] = c

    def cell(self, cx, cy):
        return T.of(["".join(self.g[cy * N + y][cx * N:(cx + 1) * N]) for y in range(N)])


def seg(spec):
    """A run spec of any width ("J N O M14 L2 J"), for the logs' hand-written rows."""
    return "".join(tok[0] * (int(tok[1:]) if len(tok) > 1 else 1) for tok in spec.split())


# ---------------------------------------------------------------- the set


def build():
    S = {}
    surf = [{"side": d, "whenNot": ["sea0", "sea1"], "rows": sea_surf(d).rows()} for d in "nesw"]
    S["sea0"] = {"variants": [sea(0, 0), sea(0, 1)], "edges": surf,
                 "note": "the open sea below Quetzi's Shrine, muted slate teal with white crests (frame 0 of 2)"}
    S["sea1"] = {"variants": [sea(1, 0), sea(1, 1)], "edges": surf, "note": "the open sea, frame 1 of 2"}
    S["boulders"] = {"variants": [boulders(v) for v in range(len(ROCK_TOP))],
                     "edges": [{"side": d, "whenNot": ["boulders"], "rows": rock_rim(d).rows()} for d in "nwse"],
                     "note": "the Hunting Paths' rocks: a pile of big grey boulders, rounded off where the pile ends (blocked: Rock)"}
    S["fieldGrass"] = {"variants": [field_grass(v) for v in range(len(FIELD_LAYOUT))],
                       "note": "the South Gate's field: grass streaked with longer grass, pale stones, a rock, worn earth (open: Grass)"}
    S["fieldTree"] = {"variants": [crown_inside(v) for v in range(len(CROWN_TOP))],
                      "edges": [{"side": d, "whenNot": ["fieldTree"], "rows": crown_rim(d).rows()} for d in "nwse"],
                      "note": "the South Gate's big trees: a crown's inside, rounded off where the next square isn't tree (rough: Trees)"}
    S["wallWalk"] = {"variants": [wall_walk(0), wall_walk(1)],
                     "note": "the town wall's walk from above: lavender coping with crenels, flagstones (the South Gate battle)"}
    S["towerTop"] = {"variants": [tower_top(0), tower_top(1)],
                     "edges": [{"side": s, "whenNot": ["towerTop"], "rows": tower_rim(s).rows()} for s in "we"],
                     "note": "a gate tower's flat top: big flagstones, a lavender parapet where it ends west or east"}
    S["pines"] = {"variants": [pines(0), pines(1), pines(2)],
                  "note": "dense pine forest: pines in three-quarter view, ink outline, a dark floor (blocked)"}
    grassy = tl.GRASSY + ["path", "grassFlowers"]
    lip = [{"side": s, "when": grassy, "rows": tl.grass_fringe(s).rows()} for s in "nesw"]
    S["undergrowth"] = {"variants": [undergrowth(0), undergrowth(1)], "edges": lip,
                        "note": "shaded forest floor with ferns (difficult); the meadow's lip where grass lies"}
    lp = log_piece()
    S["logW"] = {"variants": [lp.cell(0, 0)], "edges": lip, "note": "a fallen pine log, its cut end (difficult; logW logE)"}
    S["logE"] = {"variants": [lp.cell(1, 0)], "edges": lip, "note": "a fallen pine log, its crown end (difficult; logW logE)"}
    ring = [{"side": s, "whenNot": ["dais", "stepsH", "stepsV"], "rows": dais_ring(s).rows()} for s in "nesw"]
    S["dais"] = {"variants": [dais(0), dais(1)], "edges": ring,
                 "note": "Quetzi's shrine: the round dais's dark flagstones and pale diamond; a ring of pale blocks where it ends"}
    dry = [{"side": s, "when": CLIFF_IDS, "rows": dry_fringe(s).rows()} for s in "nesw"]
    S["stepsH"] = {"variants": [steps(0, True), steps(1, True)], "edges": tl.edges_grass_fringe() + dry,
                   "note": "worn pale steps, treads running east-west (difficult); the dry ground's lip where it lies"}
    S["stepsV"] = {"variants": [steps(0, False), steps(1, False)], "edges": tl.edges_grass_fringe() + dry,
                   "note": "worn pale steps, treads running north-south (difficult); the dry ground's lip where it lies"}
    S["ruinWall"] = {"variants": [ruin_wall(0), ruin_wall(1)], "note": "a broken wall of fitted tan blocks on the cliff-top's dry ground (blocked)"}
    # note 52: the cliff-top the shrine stands on, in place of the grass, the flowers and the ridge
    sea_lip = {"side": "n", "when": ["sea0", "sea1"], "rows": cliff_lip().rows()}
    under_rock = {"side": "n", "when": ["cliffRock"], "rows": cliff_shadow().rows()}
    S["cliffGround"] = {"variants": [cliff_ground(v) for v in range(len(CLIFF_GROUND))], "edges": [sea_lip, under_rock],
                        "note": "Quetzi's Shrine's cliff-top: dry olive earth, mats of dry grass, tufts, loose stones, a slab of bedrock "
                                "or old paving; a lip of rock where the sea lies below, an outcrop's shadow (open: Grass)"}
    S["cliffScrub"] = {"variants": [cliff_scrub(v) for v in range(len(CLIFF_SCRUB))], "edges": [sea_lip, under_rock],
                       "note": "the cliff-top's dark olive scrub among the stones (open: Flowers)"}
    not_rock = ["cliffRock", "sea0", "sea1"]
    S["cliffBrush"] = {"variants": [cliff_brush(v) for v in range(len(CLIFF_BRUSH))], "edges": [sea_lip, under_rock],
                       "note": "the cliff-top's thick olive scrub, placed by hand at the feet of its rocks and ruins (open: Grass)"}
    S["cliffRock"] = {"variants": [cliff_rock(v) for v in range(len(OUTCROP_TOP))],
                      "edges": [{"side": "n", "when": ["sea0", "sea1"], "rows": cliff_rock_wet().rows()}] +
                               [{"side": d, "whenNot": not_rock, "rows": cliff_rock_rim(d).rows()} for d in "nwse"],
                      "note": "the cliff-top's grey rock outcrops: flat-topped slabs, rounded off where the next square isn't rock (blocked: Ridge)"}
    S["denFloor"] = {"variants": [den_floor(0), den_floor(1), den_floor(2), den_floor(3)],
                     "edges": [{"side": "s", "when": ARCH_FLOOR, "rows": arch_crown().rows()},
                               {"side": "n", "when": ARCH_FLOOR, "rows": arch_shade().rows()}],
                     "note": "the hellhound den's floor: red-brown earth and grit, gnawed bones; the cave mouth's arch and shade"}
    S["denRocks"] = {"variants": [den_rocks(0), den_rocks(1), den_rocks(2)],
                     "note": "single big boulders and bones on the den floor (difficult)"}
    rock = ["denWall", "denFire"] + ARCH_WALL
    passage = ["denFloor"] + ARCH_FLOOR
    rim = [{"side": "s", "whenNot": rock, "rows": den_face().rows()}] + \
          [{"side": d, "whenNot": rock, "rows": den_rim(d).rows()} for d in "new"] + \
          [{"side": d, "when": passage, "rows": den_column(d).rows()} for d in "ew"]
    S["denWall"] = {"variants": [den_wall(0), den_wall(1)], "edges": rim,
                    "note": "the den's rock: near-black, a warm lit face where floor lies below, a rim where it lies beside, "
                            "a column down the passage out"}
    arch = den_arch()
    for i, tid in enumerate(ARCH_FLOOR):
        S[tid] = {"variants": [arch[i + 1]], "note": "the den's cave mouth: the arch over the passage, cell %d of 4 (open: Den floor)" % (i + 1)}
    S["denArchW"] = {"variants": [arch[0]], "note": "the den's cave mouth: the arch springing from the passage's west wall (blocked)"}
    S["denArchE"] = {"variants": [arch[5]], "note": "the den's cave mouth: the arch springing from the passage's east wall (blocked)"}
    S["denFire"] = {"variants": [den_fire()], "note": "the hellhound's fire in a niche at the foot of the den's back wall (blocked)"}
    import maple  # Phase 6 (note 42): the Old Maple's crown, trunk, roots, spring, pond, banks, rocks, lantern, stones
    S.update(maple.build())
    return S


if __name__ == "__main__":
    for k, d in build().items():
        print("%-12s %s" % (k, [tl.stats(v) for v in d["variants"]]))
