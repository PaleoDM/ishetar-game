"""The Ishetar Coast (D-188): the Chapter 1 world map's pieces, so `maps/world-map.json` reads like the user's
painted original (Archive/Ishetar Web Game/ishetar-game/public/assets/maps/travel.jpg, read for placement,
colour and mood only, never sampled).

    python3 -I coast.py            # prints each piece's colour count
    python3 -I tiles.py ridge 0    # one variant as rows (tiles.build() adds these)

Tiles: the grey rocky shore and its rocks, the ridge (a raised rock spine with a cliff face where open ground
lies below), the dry highland ground and its hills, the den's cave mouth cut into a hill (note 47), and three 2x2 tile pieces: the town of Ishetar, the Hunting
Paths' palisade fort and the Old Maple. One object: the signpost.

Drawn by hand (planning/design/portrait-grammar.md section 10, as it applies to tiles): every mass is a
hand-written row, either literal or as runs ("j8 k l3" = eight j, one k, three l), and every mark is a
hand-made stamp at a hand-chosen coordinate. No rng, no scatter, no formula shading. The tileset grammar
holds (planning/design/tile-grammar.md): ground in the middle values with no ink, blocked features and
objects outlined like the sprites, lit from the upper left, at most 15 colours a tile and 16 an object,
edges as overlays keyed on the neighbour's tile id.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import N, T, PAL  # noqa: E402
import tiles as tl  # noqa: E402
import objects as ob  # noqa: E402

WET = ["water0", "water1", "shallows0", "shallows1"]


def runs(spec, width=N):
    """'j8 k l3' -> 'jjjjjjjjklll' (a key with no count is one pixel)."""
    out = "".join(tok[0] * (int(tok[1:]) if len(tok) > 1 else 1) for tok in spec.split())
    assert len(out) == width, (spec, len(out))
    return out


def grid(specs):
    return T.of([runs(s) for s in specs])


def stamp_all(t, stamps, marks):
    for (k, x, y) in marks:
        pat = stamps[k]
        assert 0 <= x and x + len(pat[0]) <= N and 0 <= y and y + len(pat) <= N, (k, x, y)  # marks never cross a seam
        t.stamp(pat, x, y)
    return t


def specks(t, pts):
    for (x, y, c) in pts:
        t.set(x, y, c)
    return t


# ---------------------------------------------------------------- the dry highland and its hills

DRY = {
    "v": ["l.k", "kik", ".i."],     # a straw tuft, blades lit at the tip
    "w": [".l.l", "kkik", ".i.."],  # a wider tuft
    "s": [".l", "ki", "i."],        # a single bent blade
    "g": [".d", "cd", "c."],        # a green sprig that still holds on
}


def highland(v):
    """Dry upland ground (base j): straw tufts lit at the tip, a green sprig, a few specks."""
    t = T("j")
    if v == 0:
        stamp_all(t, DRY, [("v", 2, 2), ("w", 13, 4), ("s", 19, 11), ("v", 6, 12), ("g", 15, 17), ("s", 3, 19), ("v", 21, 20)])
        specks(t, [(9, 1, "k"), (17, 1, "i"), (22, 6, "k"), (10, 9, "i"), (1, 8, "k"), (12, 13, "k"), (9, 20, "i"), (16, 22, "k"), (6, 16, "i"), (22, 15, "k")])
    else:
        stamp_all(t, DRY, [("w", 5, 4), ("v", 16, 2), ("g", 11, 10), ("s", 20, 9), ("s", 2, 14), ("v", 14, 16), ("v", 7, 20), ("w", 19, 20)])
        specks(t, [(1, 1, "k"), (10, 2, "i"), (22, 4, "k"), (8, 8, "k"), (16, 8, "i"), (3, 9, "i"), (22, 13, "i"), (10, 15, "k"), (2, 22, "k"), (13, 22, "i")])
    return t


# A hill: one mound on the highland ground, lit on its west face (l, k), shaded on its east face (j) behind a crease
# (i), with a darker rim (i, h) round its east side and its foot. The light catches the crest (m).
HILL_A = ["j24", "j24", "j24",
          "j8 k l3 i2 j10",
          "j6 k l2 m l2 k i j2 i j7",
          "j4 k l6 k2 i j4 i j5",
          "j3 k l5 k3 l k i j4 i j4",
          "j2 k l4 k7 i j2 k j2 i j3",
          "j2 k l3 k3 l2 k4 i j5 i j2",
          "j k l2 k8 l k2 i j3 k j i j2",
          "j k l k5 l2 k5 i j6 i j",
          "j k k10 l k3 i j2 k j2 i j",
          "j k k5 l k8 i j5 i j",
          "j k k2 j k11 i j5 i j",
          "j k k3 j2 k9 i j2 k j2 i j",
          "j k k5 j2 k8 i j4 h j",
          "j2 k k6 j2 k6 i j3 h j2",
          "j3 i k13 i j2 h j3",
          "j4 i2 k10 i2 h2 j4",
          "j6 i12 h j5",
          "j24", "j24", "j24", "j24"]

# Two mounds: a taller one behind on the right, a smaller one in front on the left.
HILL_B = ["j24", "j24", "j24",
          "j13 k l2 i i j6",
          "j11 k l2 m l i j2 i j4",
          "j10 k l4 k2 i j2 i j3",
          "j9 k l3 k4 i j k j i j2",
          "j9 k l2 k3 l k2 i j3 i j",
          "j9 k l k7 i j k j i j",
          "j9 k k8 i j3 h j",
          "j5 k l2 i i k9 i j2 h j",
          "j3 k l4 k i j i k7 i j h j2",
          "j2 k l4 k2 i j2 i i6 h2 j3",
          "j k l3 k5 i j2 i j10",
          "j k l2 k6 i j k j i j9",
          "j k l k5 l k2 i j2 i j9",
          "j k k3 j2 k4 i j2 h j9",
          "j2 i k5 j2 k i j h j10",
          "j3 i2 k6 i h j11",
          "j5 i6 h j12",
          "j24", "j24", "j24", "j24"]

# A broad low rise with folds across its lit face.
HILL_C = ["j24", "j24", "j24", "j24", "j24", "j24",
          "j7 k l4 i j2 i j8",
          "j4 k l3 m l2 k2 i j4 i j5",
          "j2 k l4 k7 i j2 k j2 i j3",
          "j k l3 k5 l k3 i j6 i j2",
          "j k l2 k11 i j4 k j i j",
          "j k k5 j2 k6 i j6 h j",
          "j k k7 j2 k5 i j2 k j2 h j",
          "j2 i k9 j2 k2 i j4 h j2",
          "j3 i3 k10 i i2 h2 j3",
          "j6 i12 h j5",
          "j24", "j24", "j24", "j24", "j24", "j24", "j24", "j24"]


def hills(v):
    t = grid([HILL_A, HILL_B, HILL_C][v])
    marks = [
        [("w", 18, 0), ("v", 1, 20), ("v", 12, 21), ("s", 20, 20)],
        [("w", 4, 1), ("v", 16, 15), ("s", 21, 18), ("v", 11, 21), ("g", 1, 20)],
        [("w", 2, 1), ("v", 14, 1), ("s", 21, 3), ("v", 3, 18), ("w", 13, 19), ("s", 20, 17)],
    ][v]
    stamp_all(t, DRY, marks)
    specks(t, [[(3, 7, "k"), (21, 4, "i"), (9, 22, "k")], [(3, 7, "k"), (20, 1, "i"), (17, 22, "k")], [(9, 3, "i"), (19, 22, "k"), (8, 21, "i")]][v])
    return t


# ---------------------------------------------------------------- the den's cave mouth (note 47)
# The user's pick of three drafts (option 3): one square, the hellhound den's mouth cut into one of our tan hills, the
# mountain terrain this map already has, as the user's Shining Force II reference has its mouth cut into the mountain
# itself. A broad mound fills the square, lit on its west face (k, l) and shaded on its east (i, h); the arch at its foot,
# its inside the cave dark (U) and ink; the ridges over the arch in the hill's own light (l, m), as the reference's grey
# ridges curve over its arch; a short strip of grass in front. It is ground (open), so it draws under the hero.
# Hand-written runs and hand-chosen spans: the arch is a list of half-widths per row, and its rings follow those spans
# out a pixel each.
ARCH_TOP = 7
ARCH_HW = [2, 4, 5, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7]   # rows 7..20, centred between x 11 and 12; row 21 is the threshold


def arch_cells(grow=0):
    """The pixels of the opening (grow=0), or of the ring `grow` pixels outside it, which also rises over the crown."""
    cells = set()
    for i, w in enumerate(ARCH_HW):
        for x in range(12 - w - grow, 12 + w + grow):
            cells.add((x, ARCH_TOP + i))
    for g in range(1, grow + 1):
        w0 = ARCH_HW[0] + grow - g
        for x in range(12 - w0, 12 + w0):
            cells.add((x, ARCH_TOP - g))
    return cells


DEN_HILL = [
    "j24",
    "j7 k l6 i2 j8",
    "j5 k l4 m l3 k i j2 i j5",
    "j4 k l5 k4 l k i j3 i j3",
    "j3 k l4 k8 l k i j2 i j2",
    "j2 k l3 k12 i j2 i j2",
    "j k l3 k5 l k9 i j i j",
    "j k l2 k16 i j2 i",
    "k l2 k18 i j i",
    "k l k19 i j h",
    "k l k19 i i h",
    "k2 k19 i i h",
    "k k20 i i h",
    "k k20 i h h",
    "k k20 i h h",
    "k k20 i h h",
    "k k19 i i h h",
    "i k19 i i h h",
    "i k18 i i h3",
    "i2 k17 i h4",
    "i3 i17 h4",
]


def den_mouth():
    """The hellhound den's mouth on the world map (open): a tan hill with the arch at its foot, grass in front."""
    t = grid(DEN_HILL + ["j24"] * (N - len(DEN_HILL)))
    rings = [(4, lambda x, y: "k"), (3, lambda x, y: "m" if (x + y) % 3 == 0 else "l"), (2, lambda x, y: "k"), (1, lambda x, y: "h")]
    for grow, key in rings:   # outermost ring first, each inner one over it
        for (x, y) in arch_cells(grow) - arch_cells(grow - 1):
            if 0 <= x < N and 0 <= y <= 20:
                t.set(x, y, key(x, y))
    for (x, y) in arch_cells():
        t.set(x, y, "#" if y > ARCH_TOP + 1 or 10 <= x <= 13 else "U")
    for x in range(5, 19):
        t.set(x, 21, "h")      # the threshold
    for (x, y) in [(3, 4), (20, 6), (2, 12), (21, 15)]:   # a fold or two on the hill's flanks
        t.set(x, y, "i")
    for x in range(N):
        if t.get(x, 21) not in ("h", "#"):
            t.set(x, 21, "i")  # the hill's foot either side
    for y in range(22, N):     # the short strip of grass in front
        for x in range(N):
            t.set(x, y, "d")
    specks(t, [(3, 23, "e"), (19, 23, "c"), (20, 23, "e"), (12, 23, "c"), (8, 23, "e")])
    return t


# ---------------------------------------------------------------- the ridge

BOSS = {
    "S": [".kj.", "kjji", "jjih", ".ihh"],                       # a small rock boss, lit top-left
    "L": [".kjj.", "kjjji", "jjjih", "jjihh", ".hhh."],          # a larger one
    "t": [".e", "dc"],                                           # grass in a crack
}


def ridge(v):
    """The ridge's top: broken brown rock (base i) with lit bosses, dark cracks and a little grass in them."""
    t = T("i")
    if v == 0:
        stamp_all(t, BOSS, [("L", 2, 2), ("S", 14, 1), ("L", 8, 9), ("S", 18, 10), ("S", 3, 16), ("L", 13, 16), ("S", 20, 19), ("t", 21, 5), ("t", 1, 9)])
        specks(t, [(11, 3, "U"), (11, 4, "U"), (12, 5, "h"), (12, 6, "U"), (13, 7, "U"), (5, 12, "U"), (6, 12, "h"), (7, 13, "U"), (8, 13, "U"),
                   (9, 14, "h"), (17, 14, "U"), (18, 15, "U"), (18, 16, "h"), (19, 17, "U"), (16, 6, "j"), (6, 7, "j"), (22, 13, "j")])
    else:
        stamp_all(t, BOSS, [("L", 15, 3), ("S", 4, 4), ("S", 9, 11), ("L", 18, 11), ("L", 2, 15), ("S", 12, 18), ("t", 1, 1), ("t", 20, 8)])
        specks(t, [(8, 2, "U"), (9, 3, "U"), (9, 4, "h"), (10, 5, "U"), (4, 9, "U"), (5, 10, "U"), (6, 10, "h"), (14, 8, "U"), (15, 9, "h"), (16, 9, "U"),
                   (21, 17, "U"), (22, 18, "U"), (7, 19, "U"), (8, 20, "h"), (12, 2, "j"), (2, 11, "j"), (15, 14, "j")])
    return t


def ridge_lip(side, grassy):
    """A lip where the ridge meets lower ground on its north, west or east: lit (k, j) facing north and west, dark
    (U, h) facing east; where grass lies alongside, its blades grow over the foot first (the grass fringe profile)."""
    rim = {"n": ["k", "j"], "w": ["k", "j"], "e": ["U", "h"]}[side]

    def f(i):
        keys = []
        if grassy:
            d = tl.LIP[i]
            keys = ["d"] * d
            keys[d - 1] = "c"
            if d >= 3:
                keys[d - 2] = "e" if i % 2 else "d"
        return keys + rim
    return tl.side_rows(side, f)


RIDGE_FACE = [  # rows 13 to 23: the crest catches the light, then the cliff's strata and cracks, then an ink foot
    "..k.....kk......k....k..",
    "kkklkkkkkklkkkkkkkllkkkk",
    "jjjjjjhjjjjjjjjhjjjjjjhj",
    "jjijjjhjjjijjjjhjjjijjhi",
    "jiijjhhjjiijjjhhjjiijjhi",
    "iiijjhijjiiijjhijjiiijhi",
    "iihjjhiijihijjhiijihijhh",
    "ihhijhiiihhhijhiihihhihh",
    "hhhiihhihhhhhihhhhhhhhhh",
    "UhhhhUhhhUhhhhUhhhhUhhhU",
    "########################",
]


def ridge_face():
    return T.of(["." * N] * 13 + RIDGE_FACE)


# ---------------------------------------------------------------- the grey rocky shore

PEB = {
    "a": [".qq.", "qrqp", "qqpo", ".oo."],      # a lit cobble
    "b": ["rq", "qo"],                          # a small stone
    "c": [".q", "qo"],
    "k": ["oo..", "..oo"],                      # a crack in the bedrock
    "K": ["o.", "o.", ".o"],
    "P": [".oooo.", "oEEFGq", ".oqqq."],        # a tide pool
}


def shore(v):
    """Grey shore rock (base p): lit cobbles with a shadow below-right, cracks in the bedrock, specks; one variant
    holds a tide pool."""
    t = T("p")
    if v == 0:
        stamp_all(t, PEB, [("a", 3, 3), ("b", 11, 2), ("b", 20, 7), ("a", 15, 13), ("c", 2, 11), ("b", 6, 16), ("c", 10, 20), ("b", 19, 20), ("k", 12, 8), ("K", 6, 9)])
        specks(t, [(8, 5, "q"), (17, 3, "o"), (22, 12, "q"), (1, 7, "o"), (13, 18, "q"), (4, 22, "o"), (9, 15, "o"), (18, 9, "q"), (22, 22, "o")])
    elif v == 1:
        stamp_all(t, PEB, [("b", 4, 2), ("a", 13, 4), ("c", 20, 1), ("b", 8, 11), ("a", 17, 16), ("b", 2, 18), ("c", 11, 21), ("c", 21, 10), ("k", 2, 7), ("K", 13, 13)])
        specks(t, [(9, 6, "o"), (19, 8, "q"), (6, 14, "q"), (1, 12, "o"), (15, 20, "o"), (22, 4, "o"), (7, 22, "q"), (16, 10, "o")])
    else:
        stamp_all(t, PEB, [("P", 8, 9), ("a", 17, 3), ("b", 3, 4), ("b", 18, 15), ("c", 4, 17), ("b", 11, 19), ("c", 21, 21), ("K", 20, 8)])
        specks(t, [(10, 3, "q"), (1, 11, "o"), (15, 8, "o"), (8, 14, "q"), (22, 12, "q"), (16, 22, "o"), (2, 22, "q"), (13, 15, "o")])
    return t


def shore_wet(side):
    """Where water touches the shore: the rock is darker and wet (o), in a broken band 1 to 3 px deep."""
    return tl.side_rows(side, lambda i: ["o", "o" if i % 3 != 1 else ".", "o" if i % 5 == 0 else "."])


def boulder(t, spans):
    """Paint a boulder from hand-written interior spans [(y, x, keys)], then return its mask."""
    m = set()
    for (y, x, keys) in spans:
        for dx, c in enumerate(keys):
            t.set(x + dx, y, c)
            m.add((x + dx, y))
    return m


SHORE_ROCKS = [
    [  # a broad flat-topped boulder split by a crack, and a small stone at its foot
        [(4, 7, "srrq"), (5, 5, "rsrrrrq"), (6, 4, "rrrrrrrqq"), (7, 3, "rrrrrrrrqqp"), (8, 2, "rrrrrrrrqqqpp"),
         (9, 2, "qqqqqqqqqqqpo"), (10, 2, "qqqqqnqqqqppo"), (11, 2, "qqqqqqnqqqppoo"), (12, 2, "pqqqqqnqqqppoo"),
         (13, 3, "pqqqqqnqqpooo"), (14, 3, "ppqqqqqqppoon"), (15, 4, "oppppppooon"), (16, 6, "ooooooo")],
        [(13, 18, "rrq"), (14, 17, "rsrqp"), (15, 17, "qqqpo"), (16, 17, "pqppo"), (17, 18, "ooo")],
    ],
    [  # two boulders side by side, the right one taller
        [(7, 3, "srrq"), (8, 2, "rrrrqq"), (9, 1, "rrrrrqqp"), (10, 1, "rrrrqqqpp"), (11, 1, "qqqqqqqpo"),
         (12, 1, "qqqnqqqpo"), (13, 1, "pqqqnqppo"), (14, 2, "ppqqppoo"), (15, 3, "oooooon")],
        [(2, 15, "srq"), (3, 13, "rrsrrq"), (4, 12, "rrrrrrqq"), (5, 12, "rrrrrrqqqp"), (6, 12, "rrrrrqqqqp"),
         (7, 12, "qqqqqqqqpp"), (8, 12, "qqqqnqqqpo"), (9, 12, "qqqqqnqppo"), (10, 12, "pqqqqnqppo"), (11, 13, "pqqqqppoo"),
         (12, 13, "oppppooon"), (13, 15, "ooooo")],
    ],
]
MOSS = [[(8, 5, "d"), (9, 5, "e"), (6, 6, "d")], [(15, 3, "d"), (16, 3, "e"), (4, 8, "d"), (14, 4, "d")]]


def shore_rock(v):
    """Grey boulders on the shore, outlined in ink like the rock tile, with a contact shadow and loose stones."""
    t = T("p")
    mask = set()
    for spans in SHORE_ROCKS[v]:
        mask |= boulder(t, spans)
    specks(t, MOSS[v])
    tl.outline(t, mask)
    if v == 0:
        specks(t, [(13, 17, "o"), (14, 17, "o"), (7, 18, "o"), (8, 18, "o"), (9, 18, "o"), (10, 18, "o"), (11, 18, "o"), (12, 18, "o"), (19, 19, "o"), (20, 19, "o")])
        stamp_all(t, PEB, [("b", 2, 20), ("c", 13, 21), ("b", 20, 2)])
    else:
        specks(t, [(5, 17, "o"), (6, 17, "o"), (7, 17, "o"), (8, 17, "o"), (9, 17, "o"), (17, 15, "o"), (18, 15, "o"), (19, 15, "o"), (20, 15, "o")])
        stamp_all(t, PEB, [("a", 16, 18), ("b", 4, 20), ("c", 21, 21), ("b", 9, 2)])
    return t


# ---------------------------------------------------------------- 48x48 pieces split into four tiles

class Big:
    """A 48x48 keyed canvas (two cells by two) that is cut into four 24x24 tiles."""

    def __init__(self, fill):
        self.g = [[fill] * 48 for _ in range(48)]
        self.mask = set()

    def put(self, rows, x, y, solid=True):
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c != ".":
                    self.g[y + dy][x + dx] = c
                    if solid:
                        self.mask.add((x + dx, y + dy))

    def dot(self, pts):
        for (x, y, c) in pts:
            self.g[y][x] = c

    def outline(self, ink="#"):
        """The sprites' rule: a 1 px ink line on every ground pixel 4-adjacent to the drawn pieces."""
        edge = [(x, y) for y in range(48) for x in range(48) if (x, y) not in self.mask and
                any((x + dx, y + dy) in self.mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        for (x, y) in edge:
            self.g[y][x] = ink

    def quarter(self, qx, qy):
        return T.of(["".join(self.g[qy * 24 + y][qx * 24:(qx + 1) * 24]) for y in range(24)])


def rle(specs, w):
    return [runs(s, w).replace("_", ".") for s in specs]


# The town of Ishetar: a thatched cottage and a round hut behind, a house with a chimney in front, two wheat fields,
# smoke from both chimneys, all on the grey shore. Thatch (O N M L), cream walls (w v), oak doors (J L).
COTTAGE = rle([
    "_4 O13 _4", "_3 O N13 M _3", "_2 O N15 M _2", "_2 N M15 L _2", "_ O N17 M _", "_ N3 M N6 M N5 M N M _",
    "N M19 L", "O N19 M", "N4 M N7 M N7 M", "L21",
    "_ v19 _", "_ w3 J2 w9 J2 w2 v _", "_ w3 J2 w3 J3 w3 J2 w2 v _", "_ w8 J L J w7 v _", "_ w8 J L J w7 v _",
    "_ v w7 J L J w6 v2 _", "_ v8 J3 v8 _"], 21)
ROUND_HUT = rle([
    "_9 O _9", "_8 O N M _8", "_7 O N2 M L _7", "_6 O N3 M2 L _6", "_5 O N4 M3 L _5", "_4 O N5 M4 L _4",
    "_3 N M10 L2 _3", "_2 O N8 M5 L _2", "_ O N9 M6 L _", "_ N M14 L2 _", "O N10 M7 L", "N11 M7 L", "L19",
    "_ v17 _", "_ w7 J3 w5 v2 _", "_ w7 J L J w5 v2 _", "_ w7 J L J w4 v3 _", "_ v w6 J L J w4 v3 _", "_2 v6 J3 v6 _2"], 19)
HOUSE = rle([
    "_3 O11 _3", "_2 O N11 M _2", "_ N M13 L _", "_ O N6 M N6 M _", "O N15 M", "N M15 L", "L17",
    "_ v15 _", "_ w2 J2 w3 J3 w2 J2 v _", "_ w2 J2 w3 J L J w2 J2 v _", "_ w7 J L J w4 v _", "_ v w6 J L J w3 v2 _", "_ v7 J3 v5 _"], 17)
CHIMNEY = ["rrr", "qpo", "qpo", "qpo", "qoo", "qpo", "qpo", "qoo"]
WHEAT = rle(["L16", "O N O2 N O2 N O2 N O2 N O2", "N M N2 M N2 M N2 M N2 M N2", "M L M2 L M2 L M2 L M2 L M2", "L16"] * 1 +
            ["O2 N O2 N O2 N O2 N O2 N O", "N2 M N2 M N2 M N2 M N2 M N", "M2 L M2 L M2 L M2 L M2 L M", "L16"] * 2, 16)
WHEAT_SMALL = rle(["L8", "O N O2 N O2 N", "N M N2 M N2 M", "M L M2 L M2 L", "L8", "O2 N O2 N O2", "N2 M N2 M N2", "M2 L M2 L M2", "L8"], 8)
TOWN_PATH = rle(["_ k3 _16", "k6 j k8 _5", "_3 k9 j k7", "_9 k11", "_14 k6"], 20)


def town():
    b = Big("p")
    # ground: shore stones and cracks, hand-placed
    for (k, x, y) in [("a", 2, 2), ("b", 9, 1), ("c", 24, 1), ("b", 44, 3), ("b", 1, 27), ("c", 19, 45), ("a", 42, 36), ("b", 2, 45), ("k", 25, 44), ("K", 46, 22)]:
        b.put(PEB[k], x, y, solid=False)
    b.dot([(13, 3, "q"), (22, 6, "o"), (39, 1, "o"), (47, 12, "q"), (24, 24, "o"), (1, 40, "q"), (18, 44, "o"), (35, 46, "q"), (45, 30, "o")])
    b.put(WHEAT, 2, 30, solid=False)
    b.put(WHEAT_SMALL, 39, 26, solid=False)
    b.put(TOWN_PATH, 28, 41, solid=False)
    # buildings, back to front, then the chimneys in front of their roofs
    b.put(COTTAGE, 1, 8)
    b.put(ROUND_HUT, 27, 3)
    b.put(CHIMNEY[:7], 15, 3)
    b.put(HOUSE, 21, 28)
    b.put(CHIMNEY, 23, 21)
    b.outline()
    # smoke, hand-placed wisps drifting up and east (no ink: smoke has no edge)
    b.dot([(16, 2, "r"), (17, 1, "s"), (18, 1, "r"), (18, 0, "s"), (19, 0, "s"), (20, 1, "r"),
           (24, 20, "r"), (24, 19, "s"), (25, 18, "s"), (25, 19, "r"), (24, 17, "r"), (25, 16, "s"), (26, 16, "s"), (26, 15, "r"),
           (25, 14, "r"), (26, 13, "s"), (25, 12, "s")])
    return b


# The Hunting Paths' palisade fort: sharpened stakes (O tips, N lit, M, L, J gaps) round a trodden yard (k, j) with a
# hide tent (w v u), a plank gate between two taller posts, and the ogres' red pennant.
def stakes(w, rows):
    """A run of stakes, w px wide: each stake is three columns (lit, body, gap) from the row patterns given."""
    return ["".join(p[i % 3] for i in range(w)) for p in rows]


NORTH_WALL = stakes(40, ["O..", "ON.", "NML", "NML", "LLJ", "NML", "NML", "LLJ"])
SOUTH_WALL = stakes(40, ["O..", "ON.", "NML", "NML", "LLJ", "NML", "NML", "NML", "LLJ", "NML", "JJJ"])
WEST_WALL = ["ONM", "NML", "LLJ"] * 8
EAST_WALL = ["NMJ", "MLJ", "LJJ"] * 8
GATE = rle(["J10", "J M L M L M L M L J", "J M L M L M L M L J", "J M L M L M L M L J", "J10",
            "J M L M L M L M L J", "J M L M L M L M L J", "J10", "J M L M L M L M L J", "J M L M L M L M L J", "J10"], 10)
POST = ["O.", "ON", "NM", "NM", "LJ", "NM", "NM", "NM", "LJ", "NM", "NM", "NM", "NM", "LJ", "NM", "NM"]
TENT = rle(["_6 w2 v2 _6", "_5 w3 v3 _5", "_4 w4 v3 u _4", "_3 w5 v4 u _3", "_2 w5 J2 v3 u2 _2",
            "_ w5 J # # J v3 u2 _", "w6 J # # J v4 u2", "v6 J # # J u6"], 16)
PENNANT = ["AAAAz", "AAAz.", "Az..."]
YARD = rle(["k34"] * 19, 34)


def fort():
    b = Big("d")
    for (x, y, c) in [(2, 3, "c"), (3, 2, "e"), (19, 2, "c"), (31, 4, "e"), (44, 9, "c"), (45, 20, "e"), (1, 18, "c"), (2, 30, "e"),
                      (46, 33, "c"), (1, 45, "c"), (14, 46, "e"), (33, 46, "c"), (40, 2, "c"), (10, 5, "e"), (46, 44, "e")]:
        b.dot([(x, y, c)])
    b.put(YARD, 7, 15, solid=False)
    b.dot([(10, 18, "j"), (14, 27, "j"), (21, 30, "j"), (33, 18, "j"), (37, 25, "j"), (28, 28, "j"), (9, 31, "j"), (38, 31, "j"),
           (12, 22, "j"), (35, 29, "j")])
    b.dot([(x, 15, "j") for x in range(7, 41)] + [(7, y, "j") for y in range(15, 34)])   # the stakes' shadow on the yard
    b.put(NORTH_WALL, 4, 7)
    b.put(WEST_WALL[:22], 4, 14)
    b.put(EAST_WALL[:22], 41, 14)
    b.put(TENT, 16, 16)
    b.put(SOUTH_WALL, 4, 34)
    b.put(GATE, 19, 34)
    b.put(POST, 17, 30)
    b.put(POST, 29, 30)
    b.put(["J"] * 5, 30, 25)
    b.put(PENNANT, 31, 25)
    b.outline()
    return b


# ---------------------------------------------------------------- the old maple (2x2 tiles) and the signpost (an object)

LEAF = [  # one clump of maple leaves, lit top-left (C B), body A, shade z, deep y
    "..CCBB...",
    ".CCBBBAA.",
    "CCBBBAAAz",
    "BBBBAAAzz",
    ".BAAAAzzy",
    "..AAzzzy.",
    "...zzyy..",
]
MID = str.maketrans({"C": "B", "B": "A", "A": "z", "z": "y"})
DEEP = str.maketrans({"C": "A", "B": "z", "A": "z", "z": "y"})

TRUNK = [  # two limbs into the crown, a twisting bole, roots spreading over the grass
    "....LJ....JL....",
    "....LMJ..JML....",
    ".....LMJJML.....",
    ".....LMMMMJ.....",
    "......MMMLJ.....",
    "......NMMLJ.....",
    ".....NMMLLJ.....",
    ".....NMMLJJ.....",
    ".....NMLLJ......",
    "......NMLJJ.....",
    "......NMMLJ.....",
    ".....NMMMLJ.....",
    ".....NMMLLJ.....",
    ".....NMLMLJ.....",
    "....NMMLJMLJ....",
    "....NMMLJMLJ....",
    "...NMMLJJMMLJ...",
    "..NMMLJ..NMLJ...",
    ".NMLJ.....NMLJ..",
    "NMLJ.......NLJJ.",
]
SHADOW = [
    ".....cccccccccccccccccc......",
    "..ccccbbbbbbbbbbbbbbbbbccc...",
    ".cccbbbbbbbbbbbbbbbbbbbbbccc.",
    "ccbbbbbbbbbbbbbbbbbbbbbbbbbcc",
    ".cccbbbbbbbbbbbbbbbbbbbbbccc.",
    "...cccccbbbbbbbbbbbbbccccc...",
]


def maple():
    """The Old Maple as a 2x2 tile piece on grass (it blocks all four cells): an autumn crown of lit leaf clumps
    placed by hand back to front, a twisting bole, its shadow and a few fallen leaves."""
    b = Big("d")
    b.dot([(1, 2, "c"), (45, 3, "e"), (2, 38, "e"), (44, 36, "c"), (1, 46, "c"), (46, 46, "e"), (3, 33, "c"), (43, 44, "c")])
    b.put(SHADOW, 9, 41, solid=False)
    deep = [(30, 23), (38, 19), (22, 25), (13, 24), (4, 20), (38, 11), (5, 13)]
    mid = [(2, 15), (10, 18), (20, 19), (30, 17), (37, 15), (7, 9), (34, 7), (16, 12), (26, 11), (12, 22), (28, 22)]
    lit = [(11, 4), (19, 1), (27, 3), (4, 9), (14, 8), (22, 6), (31, 9), (8, 13), (18, 14)]
    for layer, tr in ((deep, DEEP), (mid, MID), (lit, None)):
        rows = [r.translate(tr) if tr else r for r in LEAF]
        for (x, y) in layer:
            b.put(rows, x, y)
    # close the gaps inside the crown with the deep red so no grass shows through it
    for y in range(48):
        xs = [x for (x, yy) in b.mask if yy == y]
        if xs:
            b.put(["".join("y" if (x, y) not in b.mask else b.g[y][x] for x in range(min(xs), max(xs) + 1))], min(xs), y)
    b.put([TRUNK[i] for i in (0, 1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19)], 16, 27)
    b.outline()
    b.dot([(12, 42, "A"), (29, 46, "A"), (36, 43, "A"), (7, 44, "A"), (22, 46, "B"), (33, 42, "B")])   # fallen leaves
    b.dot([(22, 2, "P"), (14, 5, "P"), (30, 4, "P"), (7, 10, "P")])                                    # sun on the topmost leaves
    return b


SIGNPOST = [
    "........................",
    "........................",
    "........................",
    "...........NM...........",
    "...........NM...........",
    "....ONNNNNNNNNNNNNN.....",
    "....MMJMMJJMJMMMMMMM....",
    "....MMMJMJMMJJMMMMML....",
    "....LLLLLLLLLLLLLLL.....",
    "...........NL...........",
    "...........NL...........",
    "....NNNNNNNNNNNNNNN.....",
    "...NMMJMMJMJJMMMMMM.....",
    "...MMMMJJMMJMMJMMML.....",
    "....LLLLLLLLLLLLLLL.....",
    "...........ML...........",
    "...........ML...........",
    "...........ML...........",
    "...........ML...........",
    "...........ML...........",
    "...........ML...........",
    "...........ML...........",
    "........................",
    "........................",
]


def signpost():
    """A wooden signpost, 24x24: two arrow boards with carved letters (J) on an oak post, ink outline, a tuft and a
    shadow at the foot. For the Old Maple and the Red Vale Pass."""
    c = ob.C(24, 24)
    c.stamp(SIGNPOST, 0, 0)
    c.outline()
    c.stamp(["..bbbb", ".bbbb.", "......"], 11, 22)
    for (x, y, k) in [(9, 21, "c"), (10, 20, "e"), (10, 21, "c"), (14, 21, "c"), (14, 20, "e"), (15, 21, "e")]:
        c.set(x, y, k)
    return c


QUETZI_RUINS = [  # an empty two-step plinth, its top cracked and a corner fallen off; fallen blocks round it, moss
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    ".........#####..........",
    "........#xxwwv#.###.....",
    "........#wwvvu##xwv#....",
    ".......###########u#....",
    ".......#xxwwwvv#vu##....",
    ".......#wdvvvvu#ut#.....",
    ".....##############.....",
    ".....#xxxwwwwwwvvuu#....",
    ".....#wwvvvv#vvvvut#....",
    ".....#uuuuu#uuuuttt#....",
    "..####################..",
    ".#xwv#............#xv#..",
    ".#wcu#.....###....#ut#..",
    ".#vut#....#xwv#....##...",
    "..###.....#vut#.........",
    "...........###..........",
    "........................",
    "........................",
]


def quetzi_ruins():
    """Quetzi's shrine on the world map, one cell (Q-36, playtest note 22): small ancient ruins, an empty stepped
    plinth with its top cracked and a corner fallen, blocks scattered round it, moss in the joints. Warm weathered
    stone, low to the ground: no sun, no pillar, nothing of the Dawn Father's."""
    c = ob.C(24, 24)
    c.stamp(QUETZI_RUINS, 0, 0)
    return c


OBJECTS = {
    "signpost": (signpost, "a wooden signpost with two arrow boards (the Old Maple and the Red Vale Pass)"),
    "quetzi-ruins": (quetzi_ruins, "Quetzi's shrine: small ancient ruins in one cell, an empty broken plinth and fallen stones"),
}


# ---------------------------------------------------------------- the set

def build():
    fringe = tl.edges_grass_fringe()
    wet = [{"side": s, "when": WET, "rows": shore_wet(s).rows()} for s in "nesw"]
    S = {}
    S["shore"] = {"variants": [shore(0), shore(1), shore(2)], "edges": fringe + wet,
                  "note": "the grey rocky shore: lit cobbles, cracks, a tide pool; wet where water lies, a grass lip where grass does"}
    S["shoreRock"] = {"variants": [shore_rock(0), shore_rock(1)], "edges": fringe + wet,
                      "note": "grey boulders on the shore, ink outline (blocked)"}
    lips = []
    for s in "nwe":
        lips.append({"side": s, "when": tl.GRASSY, "rows": ridge_lip(s, True).rows()})
        lips.append({"side": s, "whenNot": tl.GRASSY + ["ridge"], "rows": ridge_lip(s, False).rows()})
    S["ridge"] = {"variants": [ridge(0), ridge(1)],
                  "edges": lips + [{"side": "s", "whenNot": ["ridge"], "rows": ridge_face().rows()}],
                  "note": "a raised spine of broken brown rock: a lit lip on the north and west, a dark one on the east, a cliff face where its south neighbour isn't ridge"}
    S["highland"] = {"variants": [highland(0), highland(1)], "edges": fringe,
                     "note": "dry upland ground: straw tufts on bare earth, a grass lip where grass lies"}
    S["denMouth"] = {"variants": [den_mouth()], "edges": fringe,
                     "note": "the hellhound den's mouth (note 47): an arch at the foot of a tan hill, grass in front (open)"}
    S["hills"] = {"variants": [hills(0), hills(1), hills(2)], "edges": fringe,
                  "note": "dry hills on the highland: one or two mounds per tile, lit on the west face (blocked)"}
    t = town()
    for (tid, qx, qy) in (("townNW", 0, 0), ("townNE", 1, 0), ("townSW", 0, 1), ("townSE", 1, 1)):
        S[tid] = {"variants": [t.quarter(qx, qy)], "edges": wet,
                  "note": "a quarter of the town of Ishetar's map icon (2x2: %s): cottages, a round hut, chimney smoke, wheat" % "townNW townNE / townSW townSE"}
    f = fort()
    for (tid, qx, qy) in (("fortNW", 0, 0), ("fortNE", 1, 0), ("fortSW", 0, 1), ("fortSE", 1, 1)):
        S[tid] = {"variants": [f.quarter(qx, qy)],
                  "note": "a quarter of the Hunting Paths' palisade fort (2x2: fortNW fortNE / fortSW fortSE): stakes, a hide tent, the gate, a red pennant"}
    mp = maple()
    for (tid, qx, qy) in (("mapleNW", 0, 0), ("mapleNE", 1, 0), ("mapleSW", 0, 1), ("mapleSE", 1, 1)):
        S[tid] = {"variants": [mp.quarter(qx, qy)],
                  "note": "a quarter of the Old Maple (2x2: mapleNW mapleNE / mapleSW mapleSE): an autumn crown on a twisting bole"}
    return S


if __name__ == "__main__":
    for k, d in build().items():
        print("%-10s %s" % (k, [tl.stats(v) for v in d["variants"]]))
    for oid, (fn, _) in OBJECTS.items():
        cv = fn()
        keys = {ch for r in cv.rows() for ch in r if ch != "."}
        assert keys <= set(PAL), (oid, keys - set(PAL))
        print("%-10s %dx%d %2d colours" % (oid, cv.w, cv.h, len(keys)))
