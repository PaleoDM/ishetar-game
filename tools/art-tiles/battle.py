"""Chapter 1's battle maps (Q-36): the pieces that make each of the five battles read like the user's painted
original (the original game's public/assets/maps/*.png, read for placement, colour and mood only, never sampled).

    python3 -I battle.py           # prints each piece's colour count
    python3 -I tiles.py pines 0    # one variant as rows (tiles.build() adds these)

The South Gate: the wall walk and the flat tops of the two gate towers (lavender stone, as painted), over the
town's own rampart face and gate arch. The Hunting Paths: the pine forest, its dark undergrowth and the fallen logs.
Quetzi's Shrine: the round dais of dark flagstones with its ring of pale blocks, the worn steps, the broken walls.
The Hellhound Den: the red-brown floor, the boulder-and-bone ledges, the fire in its rock niche. The Old Maple: the
red crown, the bole and its roots, the spring that falls from them, the shallow pond (wadeable: difficult ground,
as the original's grid has it) and the mossy banks.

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
                t.set(x, y, "c")
    return t


def ruin_ground(v):
    """The shrine's grass under the broken walls: the base green with a few tufts, placed by hand."""
    t = grid(["d24"] * 24)
    tufts = [(2, 1, 0), (13, 2, 1), (20, 4, 2), (6, 20, 3), (16, 21, 0), (1, 14, 2)] if v == 0 else \
            [(9, 1, 1), (18, 2, 0), (3, 3, 3), (12, 20, 2), (18, 19, 1), (0, 20, 0)]
    for (x, y, k) in tufts:
        put(t, tl.TUFTS[k], x, y)
    return t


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
    """The den's floor (open): dusty red-brown earth with grit; the fourth variant has a few gnawed bones."""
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
    return t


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


ROCKS = {  # boulders lit from the upper left: q p o, with an ink outline and a dark foot
    "b": [".#####.", "#qqqpp#", "#qpppo#", "#ppppo#", "#poooo#", ".#####."],
    "s": [".###.", "#qqp#", "#ppo#", ".###."],
    "L": ["..######..", ".#qqqqpp#.", "#qqqppppo#", "#qpppppoo#", "#ppppooon#", ".#pooooon#", "..#######."],
}


def den_rocks(v):
    """A ledge of fallen boulders and bones on the den floor (difficult)."""
    t = den_floor(v)
    if v == 0:
        stamp_all(t, ROCKS, [("L", 2, 3), ("s", 15, 4), ("b", 12, 12), ("s", 4, 16), ("s", 19, 18)])
        stamp_all(t, BONE, [("rib", 15, 10)])
    else:
        stamp_all(t, ROCKS, [("b", 13, 2), ("s", 3, 5), ("L", 6, 13), ("s", 18, 11)])
        stamp_all(t, BONE, [("femur", 1, 20)])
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


# ================================================================ the Old Maple
# The crown: LEAF clumps from coast.py placed back to front (deep, mid, lit) over a deep red ground; the bole and its
# roots in the wood ramp (J L M N O) with moss (c d e); the pond in a teal ramp (0 1 2 3) over a sandy bottom (k l).

LEAF_B = [  # a big clump of maple leaves, a gold glint (P) where the sun catches it
    "...CCBB....",
    ".CCPCBBAA..",
    "CCCBBBBAAz.",
    "CBBBBAAAAzz",
    "BBBBAAAAzzy",
    ".BAAAAAzzy.",
    "..AAAzzzy..",
    "....zyy....",
]
LEAF_S = [  # a small clump
    ".CCB..",
    "CCBBA.",
    "BBBAAz",
    ".BAAzy",
    "..zzy.",
]
CLUMPS = {"L": LEAF, "B": LEAF_B, "S": LEAF_S}
# four crowns, each three layers placed back to front: deep (in shade), mid, lit; (shape, x, y)
CROWNS = [
    ([("B", 0, 14), ("L", 13, 15), ("S", 9, 3)],
     [("L", 2, 7), ("B", 12, 8), ("S", 17, 0), ("L", 5, 16)],
     [("B", 1, 0), ("L", 14, 2), ("S", 8, 10), ("L", 3, 13), ("S", 17, 17)]),
    ([("L", 6, 16), ("B", 11, 2), ("S", 0, 5)],
     [("B", 0, 9), ("L", 13, 11), ("S", 7, 0), ("L", 15, 17)],
     [("L", 3, 1), ("S", 17, 6), ("B", 5, 12), ("S", 0, 18), ("L", 14, 0)]),
    ([("S", 2, 2), ("B", 12, 15), ("L", 4, 17)],
     [("L", 13, 3), ("B", 0, 8), ("S", 17, 11), ("L", 8, 15)],
     [("B", 6, 0), ("L", 1, 12), ("S", 13, 9), ("L", 15, 16), ("S", 0, 3)]),
    ([("B", 3, 10), ("L", 14, 0), ("S", 17, 17)],
     [("S", 0, 0), ("L", 9, 5), ("B", 12, 13), ("L", 0, 16)],
     [("L", 2, 3), ("B", 12, 1), ("S", 6, 11), ("L", 3, 16), ("S", 18, 9)]),
]


def canopy(v):
    """The Old Maple's crown (blocks walkers; the wisps fly through it, as in the original)."""
    t = grid(["A24"] * 24)
    specks(t, [(4, 4, "z"), (19, 7, "z"), (11, 19, "z"), (22, 21, "y"), (1, 11, "z"), (15, 13, "y")])
    for layer, tr in zip(CROWNS[v], (MID, None, None)):
        for (k, x, y) in layer:
            put(t, [r.translate(tr) if tr else r for r in CLUMPS[k]], x, y)
    return t


def canopy_hem():
    """Where the crown ends above open ground: its underside in shade, leaf tips hanging over the edge."""
    tips = [3, 4, 2, 3, 5, 4, 2, 2, 3, 4, 3, 2, 4, 5, 3, 2, 3, 4, 2, 3, 4, 3, 2, 3]
    return side("s", lambda i: ["#"] + ["y"] * tips[i] + ["z"])


class Wide:
    """A keyed canvas w cells by h cells, cut into tiles (the bole of the Old Maple is 4 by 2)."""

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
    """A run spec of any width ("J N O M14 L2 J"), for the bole's hand-written rows."""
    return "".join(tok[0] * (int(tok[1:]) if len(tok) > 1 else 1) for tok in spec.split())


# The bole, 96 x 48 (four cells by two), as hand-written rows: (y, x where the row starts, the row as runs). Three
# limbs rise into the crown and meet in a massive trunk, lit on the west (N O), body M with bark grooves (L J), shade
# L J on the east; at its foot it splits into great roots that sweep out over the bank, leaving a dark cleft between
# them where the spring rises (the spring tile below). Everything else is the crown behind.
_LIMBS = [
    (0, [(14, "J N O M L J"), (41, "J N O M M L J"), (72, "J N M M L J")]),
    (1, [(15, "J N O M L J"), (41, "J N O M M L J"), (71, "J N M M L J")]),
    (2, [(16, "J N O M M L J"), (40, "J N O M M M L J"), (69, "J N M M M L J")]),
    (3, [(17, "J N O M M L J"), (40, "J N O M M M L J"), (68, "J N M M M L J")]),
    (4, [(18, "J N O N M M L J"), (39, "J N O N M M M L J"), (66, "J L N M M M L J")]),
    (5, [(19, "J N O N M M L J"), (39, "J N O N M M M L J"), (65, "J L N M M M L J")]),
    (6, [(20, "J N O N M M M L J"), (38, "J N O N M M M M L J"), (63, "J L N M M M M L J")]),
    (7, [(21, "J N O N M M M L J J"), (37, "J J N O N M M M M L J J"), (61, "J J L N M M M M L J")]),
]
_TRUNK = [  # 54 wide, from x 21: lit west band, grooved body, shaded east band
    "JNOONNMMLMMMJMMMNMMMLJMMMMNMMMLMMMMJMMMNMMMLLMMMLLLJJ",
    "JNOONMMMLMMMJMMNMMMMLJMMMNNMMMLMMMJMMMMNMMMLLMMMLLJLJ",
    "JNOONMMLMMMMJMMNMMMLLJMMMNMMMMLMMMJMMMMNMMMLMMMMLLJLJ",
    "JNOONNMMLMMMJMMMNMMMLJMMMMNMMMLMMMMJMMMNMMMLLMMMLLLJJ",
]
_ROOTS = [  # (y, [(x, row)]): the foot flares, then splits round the cleft (x 34..44) into a west and an east root
    (32, [(19, "J N O O N N M M L M M M J M M M N M M M L J M M M M N M M M L M M M M J M M M N M M M L L M M M L L L J J J")]),
    (33, [(17, "J N O O N N M M M L M M M J M M N M M M L J M M M M N M M M L M M M J M M M M N M M M L L M M M L L L J J J")]),
    (34, [(15, "J N O O N N M M M M L M M M J M M N M M M L J J M M M N M M M L M M M J M M M M N M M M L L M M M M L L L J J J")]),
    (35, [(13, "J N O O N N M M M M L M M M J M M N M M M L J J J J M M N M M M L M M M J M M M M N M M M L L M M M M L L L L J J J")]),
    (36, [(11, "J N O O N N M M M M L M M M J M M N M M M L J J"), (44, "J J M M N M M M L M M M J M M M M N M M M L L M M M M M L L L L J J J")]),
    (37, [(9, "J N O O N N M M M M L M M M J M M N M M L J J"), (45, "J J M N M M M L M M M J M M M M N M M M L L M M M M M M L L L L J J J")]),
    (38, [(7, "J N O O N N M M M M L M M J M M N M M L J J"), (46, "J J N M M M L M M M J M M M M N M M M L L M M M M M M M L L L L J J")]),
    (39, [(5, "J N O O N N M M M L M M J M M N M L J J"), (47, "J J N M M L M M M J M M M M N M M M L L M M M M M M M M L L L J J")]),
    (40, [(4, "J N O N N M M M L M M J M N M L J J"), (48, "J J N M L M M M J M M M N M M M L L M M M M M M M M M L L L J J")]),
    (41, [(3, "J N O N M M M L M J M N M L J J"), (50, "J J N L M M J M M M N M M L L M M M M M M M M M M L L J J")]),
    (42, [(2, "J N O N M M L M J M N L J J"), (52, "J J L M J M M N M M L L M M M M M M M M M M M L L J J")]),
    (43, [(2, "J N N M M L J M L J J"), (55, "J J L M M N M L L M M M M M M M M M M M M L J J")]),
    (44, [(1, "J N N M L J L J J"), (58, "J J L N M L L M M M M M M M M M M M M L L J J")]),
    (45, [(1, "J N M L J J J"), (61, "J J L M L M M M M M M M M M M M M L L J J")]),
    (46, [(1, "J M L J J"), (65, "J J L L M M M M M M M M M M L L J J")]),
    (47, [(2, "J J J"), (69, "J J J L L L L L L L L L J J J J")]),
]


# the trunk's west and east edge on each row, read off the painting's bole by hand: wide at the fork where the limbs
# meet, waisted below it, flaring again to the roots
_SPAN = {8: (22, 71), 9: (24, 69), 10: (26, 67), 11: (27, 66), 12: (27, 66), 13: (27, 67), 14: (27, 67), 15: (27, 67),
         16: (26, 68), 17: (26, 68), 18: (26, 68), 19: (26, 69), 20: (25, 69), 21: (25, 69), 22: (25, 70), 23: (25, 70),
         24: (24, 71), 25: (24, 71), 26: (24, 71), 27: (23, 72), 28: (23, 72), 29: (22, 73), 30: (21, 74), 31: (20, 75)}


def _bole_rows():
    rows = [(y, [(x, seg(r)) for (x, r) in segs]) for (y, segs) in _LIMBS]
    for y in range(8, 32):  # the bark's grooves are a hand-chosen cycle of four rows, cut to the row's span with both
        x0, x1 = _SPAN[y]   # of its edge bands kept (lit west, shaded east)
        w = x1 - x0
        bark = _TRUNK[(y // 3) % 4]
        rows.append((y, [(x0, bark[: w // 2] + bark[len(bark) - (w - w // 2):])]))
    return rows + [(y, [(x, seg(r)) for (x, r) in segs]) for (y, segs) in _ROOTS]


def bole_piece():
    """The Old Maple's bole (4x2 cells): the crown behind it, the twisting trunk in front, limbs into the crown."""
    w = Wide(4, 2, "y")
    for cy in range(2):
        for cx in range(4):
            c = canopy((cx + 2 * cy) % 3)
            for y in range(N):
                for x in range(N):
                    w.g[cy * N + y][cx * N + x] = c.g[y][x]
    for (y, segs) in _bole_rows():
        for (x, row) in segs:
            assert x + len(row) <= 96, (y, x, len(row))
            w.put([row], x, y)
    # moss on the roots' backs, a knot in the bole, a few red leaves caught on the roots
    for (x, y, k) in [(22, 37, "c"), (23, 37, "d"), (24, 37, "d"), (12, 41, "c"), (13, 41, "d"), (66, 39, "c"),
                      (67, 39, "d"), (80, 44, "c"), (81, 44, "d"), (42, 18, "J"), (43, 18, "J"), (42, 19, "L"),
                      (30, 40, "B"), (60, 42, "A"), (50, 30, "B")]:
        w.g[y][x] = k
    return w


ROOTS = [  # two roots coming down the bank in S-curves (J N O M L J, lit on the west), moss between, tips in the pond
    "ddJNOMLJddcddJNOMLJddedd",
    "dcJNOMLJdddddJNOMLJdcddd",
    "dddJNOMLJdeddcJNOMLJdddc",
    "ddcJNOMLJddddcJNOMLJdddd",
    "dddeJNOMLJddddcJNOMLJddd",
    "ddddJNOMLJdcddcJNOMLJdcd",
    "cdddJNOMLJddeddcJNOMLJdd",
    "dddJNOMLJddddddcJNOMLJdd",
    "ddcJNOMLJdcdddddJNOMLJdd",
    "ddJNOMLJddddedddJNOMLJdc",
    "dcJNOMLJdddcdddcJNOMLJdd",
    "ccJLMLJcccdcccccJLMLJccc",
    "JcJJLJJJcJJJcJJcJJLJJJcJ",
    "00JLLJ0000000000JLLJ0000",
    "110JJ011111111110JJ01111",
    "111001111112111110011111",
    "111111111111111111111211",
    "112111111211111111111111",
    "111111111111111121111111",
    "111111211111111111111111",
    "111111111111211111111121",
    "121111111111111111211111",
    "111111121111111111111111",
    "111111111111111211111111",
]


def roots(v):
    """The maple's roots at the water's edge (blocked): thick roots coming down the bank, moss between, their tips
    under the water."""
    t = T.of(ROOTS)
    if v:
        t = T.of([r[::-1] for r in ROOTS[:13]] + ROOTS[13:])
    return t


SPRING = [  # the spring pouring out of the cleft between the roots, white where it breaks, a splash in the pond
    "JJ3333JJ",
    "J3HI3H3J",
    "J33H3I3J",
    "J3H33H3J",
    "J3I3H33J",
    "J33H3I3J",
    "J3H33H3J",
    "J3I3H33J",
    "J33H3H3J",
    "J3H3I33J",
    "0J3H33J0",
    "03I3H3I0",
    "1I3IH3I1",
    "1HIIIIH1",
    "13IHI3I1",
    "113I3H11",
    "1113H111",
    "11113111",
]


def spring():
    """The spring (blocked): water pouring from between the maple's roots, white where it falls."""
    t = T.of(ROOTS)
    put(t, SPRING, 8, 3)
    specks(t, [(6, 15, "3"), (17, 14, "3"), (5, 18, "2"), (18, 17, "2")])
    return t


LILY = {
    "pad": [".cd.", "cdde", "dde.", ".dc."],
    "pad2": ["cd.", "dde", ".dc"],
    "bloom": [".W.", "WSW", ".d."],
    "ripple": ["2333", "1..."],
    "stone": ["kl", "jk"],
}


def pond(v):
    """The maple's pond: clear shallow water over a sandy bottom (difficult, cost 2: wadeable, as the original's
    grid has it). Lily pads, a bloom, the bottom's sand showing through in pale patches."""
    t = T("1")
    # the sandy bottom showing through (2), deeper hollows (0)
    patches = [(3, 4, 6), (14, 2, 5), (8, 13, 7), (17, 15, 5), (2, 19, 4)] if v == 0 else [(6, 2, 6), (15, 9, 5), (2, 12, 5), (11, 18, 7)]
    for (x, y, w) in patches:
        for dy, (a, b) in enumerate([(1, w - 1), (0, w), (1, w - 1)]):
            for xx in range(x + a, x + b):
                t.set(xx, y + dy, "2")
    for (x, y) in ([(20, 6), (21, 6), (10, 20), (11, 20)] if v == 0 else [(19, 19), (20, 19), (4, 7), (5, 7)]):
        t.set(x, y, "0")
    if v == 0:
        stamp_all(t, LILY, [("pad", 5, 8), ("bloom", 6, 7), ("pad2", 17, 3), ("ripple", 12, 10), ("pad2", 15, 19), ("ripple", 3, 16), ("stone", 21, 13)])
    else:
        stamp_all(t, LILY, [("pad2", 2, 3), ("ripple", 14, 4), ("pad", 16, 12), ("bloom", 17, 11), ("ripple", 7, 15), ("stone", 4, 20), ("pad2", 9, 8)])
    specks(t, [(8, 3, "3"), (19, 9, "3"), (4, 22, "3")] if v == 0 else [(12, 2, "3"), (22, 15, "3"), (2, 9, "3")])
    return t


def pond_shore(s):
    """Where the pond meets land: a lip of pale wet stones and moss on the water's side."""
    def f(i):
        stone = i % 7 in (1, 2, 3)
        return (["d", "q" if i % 7 == 2 else "p", "k", "2"] if stone else ["c", "d", "k", "2"])
    return side(s, f)


MOSS = {
    "rock": [".####.", "#ddwv#", "#dwvu#", "#vuut#", ".####."],
    "big": [".######.", "#dddwwv#", "#ddwvvu#", "#wvvvuu#", "#vuuutt#", ".######."],
    "tuft": ["f.f", "efe", ".e."],
    "bloom": [".W.", "WPW", ".e."],
}


def moss_rocks(v):
    """The mossy banks round the pond (difficult): moss-grown stones on yellow-green moss."""
    t = grid(["e24"] * 24)
    if v == 0:
        stamp_all(t, MOSS, [("big", 1, 2), ("rock", 13, 1), ("tuft", 19, 8), ("rock", 9, 10), ("big", 15, 14), ("tuft", 4, 13), ("bloom", 3, 19), ("rock", 8, 19)])
        specks(t, [(12, 6, "d"), (22, 3, "f"), (20, 21, "d"), (1, 10, "f")])
    else:
        stamp_all(t, MOSS, [("rock", 2, 3), ("big", 12, 4), ("bloom", 20, 2), ("tuft", 6, 10), ("big", 2, 15), ("rock", 15, 16), ("tuft", 20, 20)])
        specks(t, [(9, 1, "f"), (22, 11, "d"), (11, 21, "f"), (8, 14, "d")])
    return t


# ---------------------------------------------------------------- the set

BOLE_IDS = [["mapleBole%d%d" % (cx, cy) for cx in range(4)] for cy in range(2)]
POND_SIDE = ["pond", "spring", "roots"]


def build():
    S = {}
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
    S["stepsH"] = {"variants": [steps(0, True), steps(1, True)], "edges": tl.edges_grass_fringe(), "note": "worn pale steps, treads running east-west (difficult)"}
    S["stepsV"] = {"variants": [steps(0, False), steps(1, False)], "edges": tl.edges_grass_fringe(), "note": "worn pale steps, treads running north-south (difficult)"}
    S["ruinWall"] = {"variants": [ruin_wall(0), ruin_wall(1)], "note": "a broken wall of fitted tan blocks on the grass (blocked)"}
    S["denFloor"] = {"variants": [den_floor(0), den_floor(1), den_floor(2), den_floor(3)],
                     "note": "the hellhound den's floor: red-brown earth and grit, gnawed bones, a skull"}
    S["denRocks"] = {"variants": [den_rocks(0), den_rocks(1)], "note": "fallen boulders and bones on the den floor (difficult)"}
    rim = [{"side": "s", "whenNot": ["denWall", "denFire"], "rows": den_face().rows()}] + \
          [{"side": d, "whenNot": ["denWall", "denFire"], "rows": den_rim(d).rows()} for d in "new"]
    S["denWall"] = {"variants": [den_wall(0), den_wall(1)], "edges": rim,
                    "note": "the den's rock: near-black, a warm lit face where floor lies below, a rim where it lies beside"}
    S["denFire"] = {"variants": [den_fire()], "note": "the hellhound's fire in a niche at the foot of the den's back wall (blocked)"}
    hem = [{"side": "s", "whenNot": ["canopy"] + [i for r in BOLE_IDS for i in r] + ["roots", "spring"], "rows": canopy_hem().rows()}]
    S["canopy"] = {"variants": [canopy(0), canopy(1), canopy(2), canopy(3)], "edges": hem,
                   "note": "the Old Maple's red crown (walkers can't enter; the wisps fly through it)"}
    w = bole_piece()
    for cy in range(2):
        for cx in range(4):
            S[BOLE_IDS[cy][cx]] = {"variants": [w.cell(cx, cy)],
                                   "note": "the Old Maple's bole, cell %d,%d of 4x2: the trunk in front of the crown" % (cx, cy)}
    S["roots"] = {"variants": [roots(0), roots(1)], "note": "the maple's roots arching out of the bank into the pond (blocked)"}
    S["spring"] = {"variants": [spring()], "note": "the spring falling from between the maple's roots (blocked)"}
    S["pond"] = {"variants": [pond(0), pond(1)],
                 "edges": [{"side": s, "whenNot": POND_SIDE, "rows": pond_shore(s).rows()} for s in "nesw"],
                 "note": "the maple's pond: clear shallow water over sand, lily pads (difficult: wadeable, cost 2)"}
    S["mossRocks"] = {"variants": [moss_rocks(0), moss_rocks(1)], "note": "moss-grown stones on the pond's banks (difficult)"}
    return S


if __name__ == "__main__":
    for k, d in build().items():
        print("%-12s %s" % (k, [tl.stats(v) for v in d["variants"]]))
