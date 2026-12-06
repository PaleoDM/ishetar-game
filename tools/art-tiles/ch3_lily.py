"""Chapter 3's Restful Lily (D-405, D-418 to D-420): its tiles and its four maps (DRAFTS, not wired into the game).

    python3 -I ch3_lily.py tiles    # drafts/ch3/lily/outdoor/*.json, .snaps/art/ch3/lily-outdoor-tiles-pass2.png
    python3 -I ch3_lily.py left     # drafts/ch3/lily/left-outside.json, .snaps/art/ch3/lily-left-outside-pass2.png
    python3 -I ch3_lily.py right    # drafts/ch3/lily/right-outside.json, .snaps/art/ch3/lily-right-outside-pass2.png
    python3 -I ch3_lily.py courtyard-tiles   # drafts/ch3/lily/courtyard/*.json, .snaps/art/ch3/lily-courtyard-tiles-pass2.png
    python3 -I ch3_lily.py courtyard         # drafts/ch3/lily/courtyard.json, .snaps/art/ch3/lily-courtyard-pass1.png

The Lily is a square of four maps, 24 x 20 each (D-405): Left Outside (the temple) | Right Outside (the tower) over
Courtyard | Inside Manor. This file holds the two yards first (D-418): the grounds too perfect (striped lawns, trimmed
hedges, flower beds in bloom), the low brick wall round the outer edges, the hedge between the yards with its gate;
the temple ruined and crumbling, walked into once it opens, roofless; the tower's round base of dark stone, roofless
and always open, its stair scenery.

Drawn as the dungeon and the coast road are: hand-written rows and stamps at hand-chosen coordinates. The temple is
the dungeon's own masonry (ch3_dungeon.py: its slabs, ashlar faces, mirrors and rubble), recoloured from the dungeon's
cold light into old pale stone in daylight, so the temple and the crypt under it read as one building. The tower's
ring follows a rule: a round wall seen from the south and above, its top, its outer face on the south and its inner
face on the north, shaded by the way each faces.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ch3_kit as K  # noqa: E402
from ch3_kit import N, T, fill  # noqa: E402
import objects as ob  # noqa: E402  (the keyed canvas C, read only)
import tiles as tl  # noqa: E402  (read only: side_rows)
import ch3_dungeon as dg  # noqa: E402  (the dungeon's stone drawings, recoloured here)

PASS = 2          # the outdoor tiles and the two yards (pass 1 kept in drafts/ch3/lily/pass1/)
SOURCE = "tools/art-tiles/ch3_lily.py (Chapter 3 draft, pass %d; D-405, D-418)" % PASS
OUT = os.path.join(K.DRAFTS, "lily")
TS = K.tr(dict(zip("αβγδεζηθι", "ДЛПФШЭЫЬЯ")))     # the dungeon's stone -> the temple's pale stone in daylight
TSK = "ДЛПФШЭЫЬЯ"                                   # the same ramp, by index (0 abyss .. 4 the floor's base .. 8)
S = dg.S                                             # the dungeon's (and the tower's) dark cool stone


def tm(t):
    return K.recolour(t, TS)


def mirror_x(t):
    return T.of([r[::-1] for r in t.rows()])


def onto(base, c, ox=0, oy=0):
    """A canvas cell composited onto a tile ('.' shows the tile)."""
    t = base.copy()
    for y in range(N):
        for x in range(N):
            k = c.get(ox + x, oy + y)
            if k not in (".", None):
                t.set(x, y, k)
    return t


def shadow_on(c, keys_from, key, dx=2, dy=1):
    """A shadow down and to the right of what's drawn (outline included), where the canvas is still empty."""
    m = c.mask()
    for (x, y) in sorted(m):
        for (sx, sy) in ((x + dx, y + dy), (x + dx - 1, y + dy)):
            if c.get(sx, sy) == "." and (sx, sy) not in m:
                c.set(sx, sy, key)


# ================================================================ the lawn, mown in stripes (too perfect)
# Stripes twelve pixels wide running north to south, light then dark, the same in every square so they run on across
# the yard; a few blades only.
LAWN_SPECKS = [[(3, 4, "f"), (8, 15, "d"), (15, 6, "d"), (19, 19, "f"), (5, 21, "d"), (21, 10, "f")],
               [(2, 11, "d"), (10, 3, "f"), (14, 17, "d"), (20, 5, "d"), (7, 20, "f"), (17, 12, "f")],
               [(5, 7, "d"), (11, 18, "f"), (16, 2, "f"), (22, 15, "d"), (1, 1, "d"), (13, 9, "d")]]


def stripe(x):
    return "τ" if x % N < 12 else "σ"


def lawn(v=0):
    t = T("τ")
    fill(t, "σ", 12, 0, N, N)
    for (x, y, c) in LAWN_SPECKS[v]:
        t.set(x, y, c)
    return t


def outside(x, y):
    """The world's own wild grass beyond the wall: darker, unmown."""
    h = K.hsh(x, y, 41)
    return "c" if h % 9 == 0 else "e" if h % 13 == 0 else "d"


# ================================================================ the gravel paths
PATH_SPECKS = [[(3, 3, "v"), (9, 7, "x"), (16, 4, "u"), (20, 12, "v"), (6, 16, "v"), (13, 20, "x"), (19, 19, "u"),
                (11, 12, "v")],
               [(5, 2, "x"), (12, 5, "v"), (21, 7, "v"), (2, 12, "u"), (15, 14, "v"), (8, 20, "v"), (18, 22, "x")],
               [(2, 6, "v"), (10, 2, "u"), (17, 9, "x"), (7, 13, "v"), (21, 17, "v"), (13, 21, "u"), (4, 19, "x")]]


def path(v=0):
    t = T("w")
    for (x, y, c) in PATH_SPECKS[v]:
        t.set(x, y, c)
    return t


def path_edge(side):
    """Where the path meets the lawn: a neat cut edge, the lawn's lip shading the gravel on the north and west."""
    return tl.side_rows(side, lambda i: ["u", "v"] if side in "nw" else ["v"])


# ================================================================ flower beds in bloom, edged in clipped box
# Pass 2: lush, the bed a mass of blooms over dark leaves with almost no soil showing, in two schemes (roses: pink-red
# with white; gold: yellow with violet), each bed edged with a low clipped box border.
BED = {"rose": ("W", "A", "S", "s"), "gold": ("P", "Q", "X", "V")}   # main bloom lit, shade; the accent lit, shade
HEAD = [".L.", "LCS", ".S."]                                       # a bloom: petals lit upper left, its heart


def bed(v=0, scheme="rose"):
    L, D, l, d = BED[scheme]
    t = T("c")
    for y in range(N):
        for x in range(N):
            h = K.hsh(x, y, v, 31)
            if h % 3 == 0:
                t.set(x, y, "b")
            elif h % 11 == 0:
                t.set(x, y, "a")
    for row in range(8):                                            # a bloom every 4 columns and 3 rows, every
        for col in range(6):                                        # other row shifted 2, each nudged a pixel
            cx = col * 4 + (2 if row % 2 else 0) + K.hsh(col, row, v, 33) % 2
            cy = row * 3 + K.hsh(col, row, v, 34) % 2
            acc = K.hsh(col, row, v, 37) % 4 == 0
            lit, sh = (l, d) if acc else (L, D)
            for dy, r in enumerate(HEAD):
                for dx, ch in enumerate(r):
                    if ch != ".":
                        t.set(cx + dx, cy + dy, sh if ch == "S" else lit, wrap=True)
    return t


BOX = {"n": ["b", "d", "d", "c", "a"], "s": ["a", "b", "c", "d", "d"], "w": ["b", "d", "c", "a"], "e": ["a", "c", "c", "b"]}


def bed_edge(side):
    """The bed's low clipped box border: its outer edge, its flat top (lit on the north and west), the shade it casts
    on the blooms; the south border shows its little face."""
    def keys(i):
        ks = list(BOX[side])
        if i % 6 == 4:                                              # the clipping's faint grain
            ks = [("c" if k == "d" else k) for k in ks]
        return ks
    return tl.side_rows(side, keys)


# ================================================================ the trimmed hedges, and the gate between the yards
def clipped(v=0, seed=23):
    """Clipped leaves seen from above: small even tufts in close rows, each lit on its upper left (trimmed)."""
    t = T("c")
    for row in range(8):
        for col in range(6):
            cx = col * 4 + (2 if row % 2 else 0) + K.hsh(col, row, v, seed) % 2
            cy = row * 3 + K.hsh(col, row, v, seed + 1) % 2
            t.set(cx, cy, "d", wrap=True)
            t.set(cx + 1, cy, "d", wrap=True)
            t.set(cx + 1, cy + 1, "b", wrap=True)
            if K.hsh(col, row, v, seed + 2) % 5 == 0:
                t.set(cx, cy, "e", wrap=True)
    return t


def hedge(v=0):
    """A clipped hedge's flat top (pass 2: an even clipped grain, not noise); its edges come from its neighbours."""
    return clipped(v)


def hedge_face():
    """The hedge's south face where open ground lies south of it: the top's clipped front edge catching the light,
    then the face in shade, darkest at its foot."""
    t = T()
    for x in range(N):
        t.set(x, 10, "#")
        t.set(x, 11, "e" if x % 4 else "d")
        for y in range(12, N):
            h = K.hsh(x, y, 29)
            c = "b" if y < 21 else "a"
            if y < 21 and h % 6 == 0:
                c = "c"
            elif h % 5 == 0:
                c = "a"
            t.set(x, y, c)
        t.set(x, 23, "#")
    return t


def hedge_rim(side):
    return tl.side_rows(side, lambda i: {"n": ["#", "e" if i % 4 else "d"], "w": ["#", "d"], "e": ["#", "b"]}[side])


# ---------------------------------------------------------------- the low clipped hedges lining the paths (pass 2)
# Knee high, so a unit can step through (rough, plant cover). One square holds a run's middle: its top between
# columns LX0..LX1 where it runs north to south, rows LY0..LY1 where it runs east to west, its face below. The square
# is drawn as a cross, every arm joined; each side whose neighbour is not a low hedge lays lawn over its arm (west and
# east first, then north and south). Its four corners are drawn for the junctions (a run turning, a T), so a corner
# or a T needs no neighbour but its own four.
LX0, LX1 = 6, 17            # the north-south top's columns (ink at 5 and 18)
LY0, LY1 = 6, 12            # the east-west top's rows (ink above at 5); ink at 13; the face 14-18; the foot's ink 19


def lh_face(x, y):
    if y in (13, 19):
        return "#"
    if y == 14:
        return "e" if x % 4 else "d"
    if y == 18:
        return "a"
    return "c" if K.hsh(x, y, 43) % 5 == 0 else "b"


def lh_lawn(x, y, shade=()):
    return "d" if (x, y) in shade else stripe(x)


def low_hedge(v=0):
    top = clipped(v, 47)
    t = T()
    for y in range(N):
        for x in range(N):
            west, east = x < LX0, x > LX1
            if not (west or east):                                  # the north-south arm: top, its rims
                c = "e" if x == LX0 and (y < LY0 or y > 19) else "b" if x == LX1 and (y < LY0 or y > 19) else \
                    top.get(x, y)
            elif y < LY0 - 1:                                       # the north corners: lawn, the arm's ink
                c = "#" if x in (LX0 - 1, LX1 + 1) else lh_lawn(x, y, {(LX1 + 2, yy) for yy in range(N)})
            elif y == LY0 - 1:
                c = "#"
            elif y == LY0:
                c = "e"
            elif y <= LY1:
                c = top.get(x, y)
            elif y <= 19:                                           # the east-west arm's face
                c = lh_face(x, y)
            else:                                                   # the south corners
                c = "#" if x in (LX0 - 1, LX1 + 1) else lh_lawn(x, y, {(xx, 20) for xx in range(N)})
            t.set(x, y, c)
    return t


def lh_edge(side):
    """Lawn over the arm on a side with no low hedge beyond it; '.' keeps what the other sides drew."""
    t = T(".")
    for y in range(N):
        for x in range(N):
            c = "."
            if side == "w" and x <= LX0:
                c = stripe(x) if x < LX0 - 1 else "#" if x == LX0 - 1 else "e"
            elif side == "e" and x >= LX1:
                c = "b" if x == LX1 else "#" if x == LX1 + 1 else "d" if x == LX1 + 2 and y > 5 else stripe(x)
            elif side == "n" and y <= LY0:
                c = stripe(x) if y < LY0 - 1 else ("#" if LX0 - 1 <= x <= LX1 + 1 else ".") if y == LY0 - 1 else \
                    ("e" if LX0 <= x <= LX1 else ".")
            elif side == "s" and y >= LY1 + 1:
                if y <= 19:
                    c = lh_face(x, y) if LX0 <= x <= LX1 else ("#" if y in (13, 19) and x in (LX0 - 1, LX1 + 1)
                                                                else ".")
                elif LX0 - 1 <= x <= LX1 + 1:
                    c = "d" if y == 20 and x > LX0 else stripe(x)
            t.set(x, y, c)
    return t


GATE_POST = [".o.", "ono", ".n.", "nnn", "non", "non", "non", "non", "nnn"]


def gate_leaf(t, x0, x1, y0):
    """An iron gate leaf swung open against the hedge's end, seen from the front: spear-tipped bars, two rails,
    a scroll along the top."""
    for x in range(x0, x1):
        t.set(x, y0 + 1, "n")
        t.set(x, y0 + 7, "n")
        if (x - x0) % 2 == 0:
            t.set(x, y0, "o")
            for y in range(y0 + 1, y0 + 8):
                t.set(x, y, "n")
        if (x - x0) % 4 == 1:
            t.set(x, y0 + 3, "o")
            t.set(x + 1, y0 + 2, "o")
    for x in range(x0, x1):
        if t.get(x, y0 + 8) not in ("n", "o"):
            t.set(x, y0 + 8, "u")                                   # its shadow on the gravel


def gate():
    """The gate in the hedge between the yards (the yard is to the west here): the gravel path through the gap, the
    iron posts at its north and south, both leaves swung open toward the yard."""
    t = path(1)
    for (x, y) in ((20, 0), (20, 14)):
        t.stamp(GATE_POST, x, y)
    gate_leaf(t, 9, 20, 0)
    gate_leaf(t, 9, 20, 14)
    return t


# ================================================================ the low brick wall round the outer edges
# Knee high: a brick cap seen from above, then (where the wall runs east to west) its brick face; the world's wild
# grass outside it, the lawn inside, the wall's shadow on the lawn's east and south of it.
def brick_face(x, y):
    """The face's courses (rows 9-17): a lit top row and a body row each brick, then a mortar joint; staggered."""
    k = (y - 9) % 3
    course = (y - 9) // 3
    if k == 2 or (x + 3 * (course % 2)) % 6 == 0:
        return "Ч"
    return "Ъ" if k == 0 else "Щ"


def cap_n(x, y):
    return {6: "Ъ", 7: "Щ" if x % 6 else "Ч", 8: "Ч"}[y]


def cap_w(x, y, x0):
    k = x - x0
    return "Ъ" if k == 0 else "Ч" if k == 3 or y % 6 == 0 else "Щ"


def wall(kind):
    """kind: n, w, e, nw, ne (which edges of the map the wall runs along)."""
    t = T()
    for y in range(N):
        for x in range(N):
            c = stripe(x)
            if kind == "n":
                c = outside(x, y) if y < 5 else "#" if y == 5 else cap_n(x, y) if y < 9 else \
                    brick_face(x, y) if y < 18 else "#" if y == 18 else "d" if y < 21 else c
            elif kind == "w":
                c = outside(x, y) if x < 4 else "#" if x in (4, 9) else cap_w(x, y, 5) if x < 9 else \
                    "d" if x < 12 else c
            elif kind == "e":
                c = outside(x, y) if x > 19 else "#" if x in (14, 19) else cap_w(x, y, 15) if x > 14 else c
            elif kind == "nw":
                if y < 5 or x < 4:
                    c = outside(x, y)
                elif y == 5 or x == 4:
                    c = "#"
                elif x < 9:
                    c = cap_w(x, y, 5) if y > 8 else cap_n(x, y)
                elif y < 9:
                    c = cap_n(x, y)
                elif x == 9:
                    c = "#"
                elif y < 18:
                    c = brick_face(x, y)
                elif y == 18:
                    c = "#"
                elif y < 21 or x < 12:
                    c = "d"
            elif kind == "ne":
                if y < 5 or x > 19:
                    c = outside(x, y)
                elif y == 5 or x == 19:
                    c = "#"
                elif x > 14:
                    c = cap_w(x, y, 15) if y > 8 else cap_n(x, y)
                elif y < 9:
                    c = cap_n(x, y)
                elif x == 14:
                    c = "#"
                elif y < 18:
                    c = brick_face(x, y)
                elif y == 18:
                    c = "#"
                elif y < 21:
                    c = "d"
            t.set(x, y, c)
    return t


# ================================================================ topiary on the lawn, and fallen stone
def topiary(kind):
    """A clipped topiary on the lawn: a ball on a short stem, or a cone; lit from the upper left, outlined, its
    shadow on the lawn."""
    c = ob.C(N, N)
    if kind == "ball":
        cx, cy, r = 11.5, 9.5, 7.5
        for y in range(N):
            for x in range(N):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if d <= r:
                    dl = math.hypot(x + 0.5 - (cx - 2.5), y + 0.5 - (cy - 3)) / r
                    c.set(x, y, "e" if dl < 0.35 else "d" if dl < 0.8 else "c" if dl < 1.15 else "b")
        for y in range(17, 21):
            c.set(11, y, "i")
            c.set(12, y, "h")
    else:
        for y in range(1, 20):
            half = (y - 1) * 0.42 + 0.5
            for x in range(N):
                u = x + 0.5 - 12
                if abs(u) <= half:
                    band = (y + int(u * 0.6)) % 5 == 0
                    c.set(x, y, "b" if band else "e" if u < -half * 0.45 else "d" if u < half * 0.2 else "c")
        for y in range(20, 22):
            c.set(11, y, "i")
            c.set(12, y, "h")
    c.outline()
    shadow_on(c, None, "d", dx=2, dy=1)
    return onto(lawn(0), c)


BLOCKS = [[(3, 3, 7, 5), (13, 7, 6, 4), (5, 13, 8, 5), (16, 16, 5, 4), (12, 2, 3, 2)],
          [(4, 8, 8, 5), (15, 3, 6, 4), (14, 14, 7, 5), (3, 17, 5, 3), (10, 19, 3, 2)]]


def blocks(v, ground, shade):
    """Fallen blocks of the temple's stone, each lit on its top and left, outlined, its shadow on the ground."""
    c = ob.C(N, N)
    for (x, y, w, h) in BLOCKS[v]:
        sub = ob.C(N, N)
        for yy in range(h):
            for xx in range(w):
                k = "Ы" if yy == 0 and xx < w - 1 else "Ф" if yy == h - 1 else "Ш" if xx == w - 1 else \
                    "Ы" if xx == 0 else "Э"
                sub.set(x + xx, y + yy, k)
        sub.set(x + w - 1, y, "Ш")                                    # a chipped corner
        sub.outline()
        for (xx, yy) in sub.mask():
            c.set(xx, yy, sub.get(xx, yy))
    shadow_on(c, None, shade, dx=1, dy=1)
    return onto(ground, c)


def rubble_lawn(v):
    """Blocks fallen from the temple, lying on the lawn (the glamour keeps the grass perfect round them)."""
    return blocks(v, lawn(v), "d")


def rubble_floor(v):
    """Fallen masonry on the temple's floor, broken mirror glass among it."""
    t = blocks(v, tm(dg.floor(v + 1)), "Ф")
    for (x, y, ch) in dg.SHARDS[v]:
        if t.get(x, y) in ("Ш", "Э", "Ф"):
            t.set(x, y, dg.LEG[ch])
    return t


# ================================================================ the temple: old pale stone, ruined, roofless
# The dungeon's masonry in daylight. Its walls: tops (two whole, one crumbled), faces two squares tall (plain, a
# crumbled cap, shattered windows, broken and cracked mirrors), the faded portrait of the two sisters (2 x 2) in the
# north wall's inner face; the floor (dusty slabs, glass shards, fallen masonry), the star emblem in the floor (2 x 2),
# the stair down (2 x 2) in its north-west corner; the doorway in the front, its doors shut or open.
TOPLIGHT = K.tr({"Л": "Ф", "Ш": "Э", "Э": "Ы"})


def wall_top(v):
    """A wall's top in daylight: the same masonry as the floor, a step brighter (it faces the sky); worn, chipped."""
    t = K.recolour(tm(dg.floor_structure()), TOPLIGHT)
    for (x, y, k) in [[(5, 5, "Ш"), (17, 3, "Ш"), (9, 17, "Ш"), (20, 19, "Ф")],
                      [(3, 8, "Ф"), (6, 4, "Ш"), (15, 15, "Ш"), (11, 20, "Ш"), (19, 6, "Ш")]][v]:
        t.set(x, y, k)
    return t


BITE = [(2, 8, 13), (3, 6, 15), (4, 5, 16), (5, 5, 17), (6, 6, 17), (7, 7, 16), (8, 9, 15), (9, 11, 13)]


def wall_top_broken():
    """A wall's top crumbled away: a ragged hollow where blocks have fallen out of it (its north-west sides in
    shadow, its south-east sides catching the light), a loose block in it, a crack running on."""
    t = wall_top(1)
    rows = {y: (x0, x1) for (y, x0, x1) in BITE}
    for (y, x0, x1) in BITE:
        for x in range(x0, x1):
            above = rows.get(y - 1)
            below = rows.get(y + 1)
            if x == x0 or above is None or not above[0] <= x < above[1]:
                k = "Л"
            elif x == x1 - 1 or below is None or not below[0] <= x < below[1]:
                k = "Ы"
            else:
                k = "Ф" if (x * 3 + y) % 5 else "Ш"
            t.set(x, y, k)
    for (x, y, k) in ((9, 4, "Ы"), (10, 4, "Ы"), (11, 4, "Э"), (9, 5, "Э"), (10, 5, "Ш"), (11, 5, "Ф")):
        t.set(x, y, k)
    for (x, y) in ((14, 10), (15, 11), (15, 12), (16, 13), (17, 14), (17, 15)):
        t.set(x, y, "Л")
    return t


CRUMBLE = [3, 3, 2, 4, 6, 7, 7, 5, 4, 2, 2, 3, 5, 8, 9, 9, 8, 6, 4, 3, 2, 2, 3, 3]   # the cap's broken line, a column


def face_crumbled():
    """A face whose cap has crumbled: blocks gone along its top (the broken core showing, its edge catching the
    light), a long crack down it."""
    c = dg.face_canvas(N)
    for x in range(N):
        top = CRUMBLE[x]
        for y in range(0, top):
            c.set(x, y, dg.S[2] if y < top - 1 else dg.S[1])
        c.set(x, top, dg.S[6])
    for (x, y) in [(15, 9), (15, 10), (14, 11), (14, 12), (14, 13), (13, 14), (13, 15), (13, 16), (12, 17), (12, 18),
                   (12, 19), (11, 20), (11, 21), (12, 22), (12, 23), (12, 24), (11, 25), (11, 26), (10, 27)]:
        c.set(x, y, dg.S[0])
        if c.get(x - 1, y) in (dg.S[3], dg.S[4]):
            c.set(x - 1, y, dg.S[5])
    hi, lo = dg.face_cells(c)[0]
    return tm(hi), tm(lo)


def window():
    """A tall arched window in the facade, its glass shattered: the dark inside, jagged leaded glass at its edges, a
    broken mullion, shards on its sill."""
    c = dg.face_canvas(N)
    cx = 12
    for y in range(4, 40):
        for x in range(4, 20):
            inner = (y >= 12 and 6 <= x <= 17) or (y < 12 and math.hypot(x + 0.5 - cx, y + 0.5 - 12) <= 6)
            frame = (y >= 12 and 4 <= x <= 19) or (y < 12 and math.hypot(x + 0.5 - cx, y + 0.5 - 12) <= 8)
            if inner and y < 38:
                c.set(x, y, dg.S[0] if (x + y) % 4 else dg.S[1])
            elif frame and y < 38:
                c.set(x, y, dg.S[6] if x < cx else dg.S[3])
    for y in range(38, 41):
        for x in range(3, 21):
            c.set(x, y, dg.S[7] if y == 38 else dg.S[4] if y == 39 else dg.S[2])
    for y in range(14, 38):                                           # the mullion, snapped half way
        if y < 20 or y > 29:
            c.set(11, y, dg.S[5])
            c.set(12, y, dg.S[3])
    glass = [(6, 12, ["kl", "k.", "lk", "k."]), (16, 12, [".k", "lk", ".k"]), (6, 30, ["k.", "kl", "kmk"]),
             (15, 33, [".lk", "kkk"]), (8, 6, ["kk", "k."]), (14, 6, ["lk"]), (13, 22, ["m"]), (9, 20, ["k", "l"])]
    for (x, y, rows) in glass:
        for dy, r in enumerate(rows):
            for dx, ch in enumerate(r):
                if ch != ".":
                    c.set(x + dx, y + dy, dg.LEG[ch])
    for (x, ch) in ((6, "m"), (9, "k"), (14, "l"), (17, "m")):
        c.set(x, 38, dg.LEG[ch])
    hi, lo = dg.face_cells(c)[0]
    return tm(hi), tm(lo)


PORTRAIT_FIGURES = [  # the two sisters, faded past knowing: (cx, head row) and the gown's tones
    (18, 14, "q", "p"), (30, 14, "v", "u")]


def portrait():
    """The faded portrait of the two sisters, hung in the north wall's inner face: a gilt frame gone dull, the paint
    faded and flaking, two figures side by side, nothing of their faces left to know them by."""
    c = dg.face_canvas(48)
    x0, y0, x1, y1 = 8, 4, 40, 38
    for y in range(y0, y1):
        for x in range(x0, x1):
            edge = min(x - x0, x1 - 1 - x, y - y0, y1 - 1 - y)
            if edge == 0:
                c.set(x, y, "#")
            elif edge < 3:
                lit = (x - x0 < 3) or (y - y0 < 3)
                c.set(x, y, "Q" if lit and edge == 1 else "R" if edge == 1 else "й" if not lit else "R")
            else:
                h = K.hsh(x, y, 5)
                c.set(x, y, "w" if h % 5 else "v")
    for (fx, hy, g1, g2) in PORTRAIT_FIGURES:
        for y in range(hy, y1 - 3):
            if y < hy + 4:
                half = 2.0
                col = "x"
            elif y < hy + 6:
                half = 1.0
                col = "x"
            else:
                half = 2.5 + (y - hy - 6) * 0.28
                col = g1
            for x in range(int(fx - half), int(fx + half) + 1):
                if abs(x + 0.5 - fx) <= half + 0.01:
                    k = col if x + 0.5 < fx + half * 0.4 else (g2 if col != "x" else "w")
                    c.set(x, y, k)
    for (x, y) in [(12, 9), (13, 9), (26, 21), (27, 22), (33, 28), (15, 31), (22, 12), (35, 10), (11, 25), (29, 32)]:
        c.set(x, y, "w")                                              # flaking paint, the canvas showing
    for (x, y) in [(20, 6), (21, 7), (21, 8), (22, 9), (23, 10), (23, 11)]:
        c.set(x, y, "u")                                              # a crack in the paint
    cells = dg.cut(c)
    return [tm(cells[(0, 0)]), tm(cells[(1, 0)]), tm(cells[(0, 1)]), tm(cells[(1, 1)])]


def door(opened):
    """The temple's doorway, 2 x 2 in the facade, its arch long fallen. Shut: two heavy weathered doors, iron bands,
    an iron bar across them, locked. Open: the doors swung back against the jambs, the slabs running through."""
    if opened:
        cells = []
        for i in range(4):
            t = tm(dg.floor(i + 2))
            side = 0 if i % 2 == 0 else N - 4
            for y in range(N):
                for x in range(side, side + 4):
                    k = x - side if i % 2 == 0 else side + 3 - x
                    t.set(x, y, "#" if k == 3 else "u" if k == 2 else "t" if (y + (i // 2) * N) % 12 else "n")
            cells.append(t)
        return cells
    c = ob.C(48, 48)
    for y in range(48):
        for x in range(48):
            if x in (0, 47) or y == 0 or x == 24:
                c.set(x, y, "#")
                continue
            plank = (x if x < 24 else x - 24) % 6
            k = "v" if plank == 1 else "u" if plank in (2, 3) else "t"
            if y in (8, 9, 36, 37):
                k = "o" if y in (8, 36) else "n"                      # iron bands
            if y >= 46:
                k = "t"
            c.set(x, y, k)
    for x in range(4, 44):                                            # the bar across, its lock at the middle
        c.set(x, 22, "p")
        c.set(x, 23, "o")
        c.set(x, 24, "n")
    c.stamp([".nnnn.", "nppppn", "npnnpn", "nppppn", ".nnnn."], 21, 20)
    for (x, y) in ((4, 12), (19, 12), (28, 12), (43, 12), (4, 31), (19, 31), (28, 31), (43, 31)):
        c.set(x, y, "p")                                              # studs
    cells = dg.cut(c)
    return [cells[(0, 0)], cells[(1, 0)], cells[(0, 1)], cells[(1, 1)]]


def star():
    """The star emblem inlaid in the floor, 2 x 2: an eight-pointed star of tarnished silver in a sunk ring, dusty,
    cracked across."""
    base = {(cx, cy): tm(dg.floor(v)) for (cx, cy), v in (((0, 0), 0), ((1, 0), 2), ((0, 1), 6), ((1, 1), 1))}
    c = ob.C(48, 48)
    cx, cy = 24, 24
    for y in range(48):
        for x in range(48):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            if 19 <= r <= 21.5:
                c.set(x, y, "ш" if r > 20.5 else "щ" if dy < 0 else "ш")
            elif r < 19:
                frac = (a / (math.pi / 4)) % 1.0
                tip = 17.5 * (1 - abs(frac - 0.5) * 2) + 7 * (abs(frac - 0.5) * 2)
                if r <= tip:
                    facet = (int((a + math.pi) / (math.pi / 8)) % 2 == 0)
                    lit = dx + dy < 0
                    c.set(x, y, "ы" if (lit and facet) else "щ" if lit or facet else "ш")
    c.set(24, 24, "Ы")
    for (x, y) in [(31, 8), (30, 9), (30, 10), (29, 11), (28, 12), (28, 13), (27, 14), (26, 15)]:
        c.set(x, y, "Л")                                              # cracked across
    for (x, y) in [(15, 18), (33, 30), (20, 35), (36, 17), (12, 29)]:
        c.set(x, y, "Ы")                                              # dust settled in it
    out = []
    for cyy in range(2):
        for cxx in range(2):
            out.append(onto(base[(cxx, cyy)], c, cxx * N, cyy * N))
    return out


def stairs_down():
    """The stair down to the crypt, 2 x 2 in the floor's north-west corner: treads descending north into the dark,
    each lower one darker; the west wall's shadow over it, a stone rim along its east side."""
    c = ob.C(48, 48)
    tones = [0, 1, 1, 2, 3, 4, 5, 5]
    for i in range(8):
        y0 = i * 6
        t = tones[i]
        for y in range(y0, y0 + 6):
            for x in range(48):
                if y == y0:
                    k = max(0, t - 2)
                elif y == y0 + 1:
                    k = min(8, t + 1)
                else:
                    k = t
                if x < 4:
                    k = max(0, k - 2 + x // 2)
                c.set(x, y, TSK[k])
    for y in range(48):                                               # the rim along the east side
        c.set(42, y, "#")
        for x in range(43, 48):
            c.set(x, y, TSK[6] if x == 43 else TSK[5] if x < 46 else TSK[4])
    for x in range(0, 42):
        c.set(x, 0, TSK[0])
    cells = dg.cut(c)
    return [cells[(0, 0)], cells[(1, 0)], cells[(0, 1)], cells[(1, 1)]]


def shards(v):
    """Slabs strewn with mirror glass: glinting shards, dust."""
    t = tm(dg.floor(v + 3))
    pts = [[(4, 5, "m"), (5, 5, "k"), (11, 9, "l"), (18, 4, "m"), (19, 5, "k"), (7, 16, "l"), (14, 19, "m"),
            (15, 19, "k"), (20, 14, "l"), (2, 21, "m")],
           [(6, 3, "l"), (13, 7, "m"), (14, 8, "k"), (21, 10, "m"), (3, 13, "k"), (10, 15, "m"), (11, 15, "l"),
            (17, 20, "m"), (5, 20, "l")]][v]
    for (x, y, ch) in pts:
        t.set(x, y, dg.LEG[ch])
    for (x, y) in [(8, 8), (16, 12), (3, 9), (20, 21)]:
        t.set(x, y, "Ы")
    return t


# ================================================================ the tower's round base (a set piece, 10 x 10)
# A ring of dark stone seen from the south and above: its footprint centred at (120, 132) px, 108 out and 84 in, its
# wall 24 px tall. Each pixel shows the frontmost stone in its column: the ring's top where the wall reaches full
# height, else a face (the outer face on the south, the inner on the north), lit as it turns to the west. The doorway
# a gap in the south arc (two squares). The spiral stair a round stone drum in the middle, its treads radiating round
# a newel (scenery).
TW_CX, TW_CY, TW_RO, TW_RI, TW_H = 120, 132, 108, 84, 24
TW_DOOR = (96, 144)
ST_CX, ST_CY, ST_R, ST_H = 120, 134, 19, 22


def tower_canvas():
    W = H = 240
    c = ob.C(W, H)
    kind = {}

    def ring(x, y):
        r = math.hypot(x + 0.5 - TW_CX, y + 0.5 - TW_CY)
        if not TW_RI <= r <= TW_RO:
            return False
        return not (TW_DOOR[0] <= x < TW_DOOR[1] and y > TW_CY)

    def drum(x, y):
        return math.hypot(x + 0.5 - ST_CX, y + 0.5 - ST_CY) <= ST_R

    floor_tiles = {}
    for Y in range(H):
        for X in range(W):
            hit = None
            for z in range(TW_H, -1, -1):
                if ring(X, Y + z):
                    hit = z
                    break
            sh = None
            for z in range(ST_H, -1, -1):
                if drum(X, Y + z):
                    sh = z
                    break
            if sh is not None and (hit is None or Y + sh > Y + hit):
                gx, gy = X + 0.5 - ST_CX, Y + sh + 0.5 - ST_CY
                if sh == ST_H:                                        # the drum's top: treads round the newel
                    a = math.atan2(gy, gx)
                    r = math.hypot(gx, gy)
                    sector = int((a + math.pi) / (math.pi / 6))
                    if r < 4.5:
                        k = S[2] if gx + gy > 0 else S[5]
                    else:
                        edge = ((a + math.pi) / (math.pi / 6)) % 1.0 < 0.18
                        k = S[1] if edge else S[5] if sector % 2 == 0 else S[4]
                else:
                    nx = gx / ST_R
                    k = S[max(1, min(6, round(3.5 - nx * 1.8)))]
                    if sh % 4 == 0:
                        k = S[1]
                c.set(X, Y, k)
                kind[(X, Y)] = "stair"
                continue
            if hit is not None:
                gx, gy = X + 0.5 - TW_CX, Y + hit + 0.5 - TW_CY
                r = math.hypot(gx, gy)
                if hit == TW_H:                                       # the ring's top: blocks, lit rims
                    a = math.atan2(gy, gx)
                    s = a * r
                    k = S[3]
                    if r > TW_RO - 2.5:
                        k = S[5] if gy < 0 else S[2]
                    elif r < TW_RI + 2.5:
                        k = S[2] if gy < 0 else S[5]
                    elif int(s) % 15 == 0 or int(r) % 12 == 0:
                        k = S[2]
                else:
                    outer = r > (TW_RO + TW_RI) / 2
                    nx = gx / r if outer else -gx / r
                    tone = 3.6 - nx * 1.6 - (0.0 if outer else 0.8)
                    course = hit // 6
                    a = math.atan2(gy, gx)
                    s = a * r + course * 7
                    k = S[max(1, min(6, round(tone)))]
                    if hit % 6 == 0 or int(s) % 14 == 0:
                        k = S[max(0, max(1, min(6, round(tone))) - 2)]
                    elif hit % 6 == 5:
                        k = S[max(1, min(6, round(tone) + 1))]
                    if hit < 2:
                        k = S[1]
                c.set(X, Y, k)
                kind[(X, Y)] = "wall"
                continue
            r = math.hypot(X + 0.5 - TW_CX, Y + 0.5 - TW_CY)
            if r < TW_RI or (TW_DOOR[0] <= X < TW_DOOR[1] and Y > TW_CY and r <= TW_RO + 1):
                cell = (X // N, Y // N)
                if cell not in floor_tiles:
                    floor_tiles[cell] = dg.floor((cell[0] * 3 + cell[1] * 5) % 7)
                k = floor_tiles[cell].get(X % N, Y % N)
                for d in range(1, 5):                                  # the wall's shadow on the floor below it
                    if kind.get((X, Y - d)) in ("wall", "stair"):
                        k = S[max(0, S.index(k) - 1)] if k in S else k
                        break
                c.set(X, Y, k)
                kind[(X, Y)] = "floor"
    solid = {p for p, v in kind.items() if v in ("wall", "stair")}
    for (X, Y) in [(x, y) for y in range(H) for x in range(W)]:      # ink round the ring and the drum
        if (X, Y) not in solid and any((X + dx, Y + dy) in solid for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            if kind.get((X, Y)) is None or kind.get((X, Y)) == "floor" and any(
                    kind.get((X + dx, Y + dy)) == "stair" for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                c.set(X, Y, "#")
                kind[(X, Y)] = "ink"
    for (X, Y) in [(x, y) for y in range(H) for x in range(W)]:      # the ring's shadow on the lawn, south-east
        if kind.get((X, Y)) is None:
            for (dx, dy) in ((-2, -1), (-3, -1), (-1, -2)):
                if kind.get((X + dx, Y + dy)) in ("wall", "ink") and Y > TW_CY:
                    c.set(X, Y, "d")
                    kind[(X, Y)] = "shade"
                    break
    return c, kind


def floor_px(c, p):
    """The plain floor's key at p (the tower's floor tile for p's square), to tell a plain floor square."""
    cx, cy = p[0] // N, p[1] // N
    return dg.floor((cx * 3 + cy * 5) % 7).get(p[0] % N, p[1] % N)


def tower_cells():
    """The set piece cut into 10 x 10 squares: each square blocked (stone over most of it), floor, or lawn; its
    tile (identical squares share one id). Returns {(cx, cy): (tile id or None for plain lawn, terrain)} and tiles."""
    c, kind = tower_canvas()
    out, tiles, seen = {}, {}, {}
    for cy in range(10):
        for cx in range(10):
            px = [(x, y) for y in range(cy * N, cy * N + N) for x in range(cx * N, cx * N + N)]
            solid = sum(1 for p in px if kind.get(p) in ("wall", "stair", "ink"))
            flo = sum(1 for p in px if kind.get(p) == "floor")
            lawn_px = len(px) - solid - flo
            if solid == 0 and flo == 0 and all(kind.get(p) is None for p in px):
                out[(cx, cy)] = (None, "grass")
                continue
            terr = "wall" if solid > 0.42 * len(px) else ("floor" if flo >= lawn_px else "grass")
            if flo == len(px) and not any(c.get(*p) != floor_px(c, p) for p in px):
                out[(cx, cy)] = ("twFloor", "floor")
                continue
            t = onto(lawn(0), c, cx * N, cy * N)
            key = tuple(t.rows())
            if key not in seen:
                tid = "twTower%d%d" % (cx, cy)
                seen[key] = tid
                tiles[tid] = (t, terr)
            out[(cx, cy)] = (seen[key], terr)
    return out, tiles


# ================================================================ the set
HEDGES = ["lyHedge", "lyGateE", "lyGateW"]
LOWHEDGE = ["lyLowHedge"]
BEDS = ["lyBed", "lyBedGold"]
PATHS = ["lyPath", "lyGateE", "lyGateW",
         "lyArchW", "lyArchE", "lyArchTopW", "lyArchTopE"]   # the arch in the front wall (ch3_manor.py)
TM_WALLS = ["tmTop", "tmTopBroken", "tmFaceHi", "tmFaceLo", "tmFaceCrumbledHi", "tmFaceCrumbledLo", "tmWindowHi",
            "tmWindowLo", "tmMirrorBrokenHi", "tmMirrorBrokenLo", "tmMirrorCrackedHi", "tmMirrorCrackedLo"] + \
           ["tmPortrait%d" % i for i in range(4)] + ["tmDoor%d" % i for i in range(4)]
TM_FLOORS = ["tmFloor", "tmShards", "tmRubble"] + ["tmStar%d" % i for i in range(4)] + \
            ["tmStairs%d" % i for i in range(4)] + ["tmDoorOpen%d" % i for i in range(4)]


def build():
    S_ = {}
    S_["lyLawn"] = {"variants": [lawn(v) for v in range(3)],
                    "note": "the Lily's lawn, mown in stripes, too perfect (D-418) (open)"}
    S_["lyPath"] = {"variants": [path(v) for v in range(3)],
                    "edges": [{"side": s, "whenNot": PATHS + TM_FLOORS, "rows": path_edge(s).rows()} for s in "nwes"],
                    "note": "a raked gravel path, its edges cut neat (open)"}
    box = [{"side": s, "whenNot": BEDS, "rows": bed_edge(s).rows()} for s in "wens"]
    S_["lyBed"] = {"variants": [bed(v, "rose") for v in range(3)], "edges": box,
                   "note": "a flower bed in full bloom, roses (pink-red, a little white), edged in clipped box (open, "
                           "as flowers)"}
    S_["lyBedGold"] = {"variants": [bed(v, "gold") for v in range(3)], "edges": box,
                       "note": "a flower bed in full bloom, gold (yellow, a little violet), edged in clipped box (open, "
                               "as flowers)"}
    S_["lyLowHedge"] = {"variants": [low_hedge(0), low_hedge(1)],
                        "edges": [{"side": s, "whenNot": LOWHEDGE + (HEDGES if s in "we" else []),
                                   "rows": lh_edge(s).rows()} for s in "wens"],
                        "note": "a low clipped hedge lining the paths, knee high: it runs on into each neighbouring low "
                                "hedge (and, east or west, into the tall hedge), lawn round it elsewhere (rough, plant "
                                "cover)"}
    S_["lyHedge"] = {"variants": [hedge(0), hedge(1)],
                     "edges": [{"side": "n", "whenNot": HEDGES, "rows": hedge_rim("n").rows()},
                               {"side": "w", "whenNot": HEDGES, "rows": hedge_rim("w").rows()},
                               {"side": "e", "whenNot": HEDGES, "rows": hedge_rim("e").rows()},
                               {"side": "s", "whenNot": HEDGES, "rows": hedge_face().rows()}],
                     "note": "a clipped hedge, its flat top and, where open ground lies south, its face (blocked)"}
    g = gate()
    S_["lyGateE"] = {"variants": [g], "edges": [{"side": s, "when": ["lyLawn"], "rows": path_edge(s).rows()}
                                                for s in "we"],
                     "note": "the gate in the hedge between the yards, on Left Outside's east side: iron posts, both "
                             "leaves swung open toward the yard (open)"}
    S_["lyGateW"] = {"variants": [mirror_x(g)], "edges": S_["lyGateE"]["edges"],
                     "note": "the same gate, seen from Right Outside (its west side) (open)"}
    for k in ("n", "w", "e", "nw", "ne"):
        S_["lyWall" + k.upper()] = {"variants": [wall(k)],
                                    "note": "the low brick wall round the grounds (%s): its cap, %sthe wild grass "
                                            "outside, the lawn inside (blocked)"
                                            % ({"n": "north edge", "w": "west edge", "e": "east edge",
                                                "nw": "north-west corner", "ne": "north-east corner"}[k],
                                               "its face, " if "n" in k else "")}
    S_["lyTopiaryBall"] = {"variants": [topiary("ball")], "note": "a clipped topiary ball on the lawn (blocked)"}
    S_["lyTopiaryCone"] = {"variants": [topiary("cone")], "note": "a clipped topiary cone on the lawn (blocked)"}
    S_["lyRubble"] = {"variants": [rubble_lawn(0), rubble_lawn(1)],
                      "note": "blocks fallen from the temple, lying on the lawn (rough, stone cover)"}
    # the temple
    lips = [{"side": s, "whenNot": TM_WALLS, "rows": [r.translate(TS) for r in dg.top_lip(s).rows()]} for s in "nwes"]
    face_lips = [{"side": s, "whenNot": TM_WALLS, "rows": [r.translate(TS) for r in dg.top_lip(s).rows()]}
                 for s in "we"]
    shadows = [{"side": s, "when": TM_WALLS, "rows": [r.translate(TS) for r in dg.floor_shadow(s).rows()]}
               for s in "nw"]
    S_["tmTop"] = {"variants": [wall_top(0), wall_top(1)], "edges": lips,
                   "note": "the top of the temple's wall, old pale stone (blocked)"}
    S_["tmTopBroken"] = {"variants": [wall_top_broken()], "edges": lips,
                         "note": "the wall's top crumbled away, a ragged bite into its core (blocked)"}
    p = [dg.face_plain(v) for v in range(3)]
    S_["tmFaceHi"] = {"variants": [tm(h) for h, _ in p], "edges": face_lips,
                      "note": "the temple's face, upper half: ashlar courses, weathered (blocked)"}
    S_["tmFaceLo"] = {"variants": [tm(lo) for _, lo in p], "edges": face_lips,
                      "note": "the temple's face, lower half (blocked)"}
    hi, lo = face_crumbled()
    S_["tmFaceCrumbledHi"] = {"variants": [hi], "edges": face_lips,
                              "note": "a face whose cap has crumbled away, cracked down (the broken roofline)"}
    S_["tmFaceCrumbledLo"] = {"variants": [lo], "edges": face_lips, "note": "the crumbled face, lower half"}
    hi, lo = window()
    S_["tmWindowHi"] = {"variants": [hi], "edges": face_lips, "note": "a shattered window in the facade, upper half"}
    S_["tmWindowLo"] = {"variants": [lo], "edges": face_lips, "note": "the shattered window, lower half: its sill"}
    for state, nm in (("cracked", "Cracked"), ("broken", "Broken")):
        hi, lo = dg.mirror(state)
        S_["tmMirror%sHi" % nm] = {"variants": [tm(hi)], "edges": face_lips,
                                   "note": "a %s mirror set in the temple's wall, upper half" % state}
        S_["tmMirror%sLo" % nm] = {"variants": [tm(lo)], "edges": face_lips, "note": "the mirror, lower half"}
    for i, t in enumerate(portrait()):
        S_["tmPortrait%d" % i] = {"variants": [t], "edges": face_lips if i in (0, 2) else face_lips,
                                  "note": "the faded portrait of the two sisters (2 x 2) in the north wall's inner "
                                          "face, cell %d (NW NE SW SE) (blocked)" % i}
    for i, t in enumerate(door(False)):
        S_["tmDoor%d" % i] = {"variants": [t], "note": "the temple's doorway shut: its doors barred and locked (2 x 2), "
                                                       "cell %d (blocked until the story opens it)" % i}
    for i, t in enumerate(door(True)):
        S_["tmDoorOpen%d" % i] = {"variants": [t], "note": "the doorway open: its doors swung back, the slabs running "
                                                           "through (2 x 2), cell %d (open)" % i}
    S_["tmFloor"] = {"variants": [tm(dg.floor(v)) for v in range(7)], "edges": shadows,
                     "note": "the temple's floor: worn slabs, dust (open)"}
    S_["tmShards"] = {"variants": [shards(0), shards(1)], "edges": shadows,
                      "note": "the floor strewn with broken mirror glass (open)"}
    S_["tmRubble"] = {"variants": [rubble_floor(0), rubble_floor(1)], "edges": shadows,
                      "note": "fallen masonry and glass on the temple's floor (rough, stone cover)"}
    for i, t in enumerate(star()):
        S_["tmStar%d" % i] = {"variants": [t], "edges": shadows,
                              "note": "the star emblem in the floor (2 x 2), cell %d (open)" % i}
    for i, t in enumerate(stairs_down()):
        S_["tmStairs%d" % i] = {"variants": [t], "note": "the stair down to the crypt (2 x 2), cell %d (open; the "
                                                         "northern pair is the way down to dungeon room 1)" % i}
    # the tower
    cells, tiles = tower_cells()
    S_["twFloor"] = {"variants": [dg.floor(v) for v in range(7)],
                     "note": "the tower's floor: dark worked slabs (open); the squares with the ring's shadow are the "
                             "set piece's own"}
    for tid, (t, terr) in tiles.items():
        S_[tid] = {"variants": [t], "note": "the tower's round base (10 x 10 set piece), its square %s,%s: %s" %
                   (tid[-2], tid[-1], {"wall": "stone (blocked)", "floor": "floor (open)", "grass": "lawn (open)"}[terr])}
    return S_, cells


CLONE = {"lyLawn": "grass", "lyPath": "path", "lyBed": "grassFlowers", "lyBedGold": "grassFlowers",
         "lyLowHedge": "undergrowth", "lyHedge": "fence", "lyGateE": "gateArch",
         "lyGateW": "gateArch", "lyTopiaryBall": "tree", "lyTopiaryCone": "tree", "lyRubble": "rubble",
         "tmFloor": "floor", "tmShards": "floor", "tmRubble": "rubble"}


def clone_of(tid, cells):
    if tid in CLONE:
        return CLONE[tid]
    if tid.startswith("lyWall"):
        return "wall"
    if tid.startswith(("tmStar", "tmStairs", "tmDoorOpen")):
        return "floor"
    if tid in TM_WALLS:
        return "wall"
    if tid == "twFloor":
        return "floor"
    if tid.startswith("twTower"):
        terr = {t: v for (t, v) in cells.values() if t}[tid]
        return terr
    raise KeyError(tid)


def terrain_entries(S_, cells):
    terr, _ = K.terrain_defs()
    out = []
    for tid in S_:
        c = clone_of(tid, cells)
        e = {"id": tid, "tile": tid, "cloneOf": c, "kind": terr[c]["kind"]}
        if "cover" in terr[c]:
            e["cover"] = terr[c]["cover"]
        out.append(e)
    return out


def write_terrain(S_, cells):
    ents = terrain_entries(S_, cells)
    used = "".join(r for d in S_.values() for v in d["variants"] for r in v.rows())
    out = {"status": "DRAFT, proposed terrain for the Lily's outdoor tiles (not in terrain.json): every entry a copy of "
                     "the Chapter 1 terrain in cloneOf (its kind and cover). tools/art-tiles/ch3_lily.py writes it",
           "palette": {k: "#%06X" % v for k, v in K.NEW.items() if k in used}, "terrain": ents}
    path_ = os.path.join(OUT, "outdoor", "_terrain.json")
    os.makedirs(os.path.dirname(path_), exist_ok=True)
    with open(path_, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    K.clone_check(ents)
    return path_


def kit_all():
    S_, cells = build()
    kit = K.add(K.base_kit(), S_)
    return kit, S_, cells



# ================================================================ the maps: Left Outside and Right Outside (24 x 20)
LEGEND = {
    ".": "lyLawn", "=": "lyPath", "b": "lyBed", "B": "lyBedGold", "h": "lyLowHedge", "H": "lyHedge", "G": "lyGateE", "g": "lyGateW", "o": "lyTopiaryBall",
    "c": "lyTopiaryCone", "R": "lyRubble", "1": "lyWallNW", "2": "lyWallNE", "n": "lyWallN", "w": "lyWallW",
    "e": "lyWallE", "T": "tmTop", "t": "tmTopBroken", "F": "tmFaceHi", "f": "tmFaceLo", "E": "tmFaceCrumbledHi",
    "C": "tmFaceCrumbledLo", "V": "tmWindowHi", "v": "tmWindowLo", "M": "tmMirrorBrokenHi", "m": "tmMirrorBrokenLo",
    "K": "tmMirrorCrackedHi", "k": "tmMirrorCrackedLo", "_": "tmFloor", "x": "tmShards", "r": "tmRubble",
}
PIECES = {
    "portrait": [["tmPortrait0", "tmPortrait1"], ["tmPortrait2", "tmPortrait3"]],
    "stairs": [["tmStairs0", "tmStairs1"], ["tmStairs2", "tmStairs3"]],
    "star": [["tmStar0", "tmStar1"], ["tmStar2", "tmStar3"]],
    "doorShut": [["tmDoor0", "tmDoor1"], ["tmDoor2", "tmDoor3"]],
    "doorOpen": [["tmDoorOpen0", "tmDoorOpen1"], ["tmDoorOpen2", "tmDoorOpen3"]],
}

LEFT = {
    "rows": [
        "1nnnnnnnnnnnnnnnnnnnnnnH",
        "w......................H",
        "w..TTtTTTTtTT..o.BB.o..H",
        "w..TMFK##MEMT..........H",
        "w..Tmfk##mCmT..bbbbbb..H",
        "w..T##_r_x__T..bbbbbb..H",
        "w..T##_##_x_T..........H",
        "w..T_x_##__rT..o.BB.o..H",
        "w..T__r____xT..........H",
        "w..T_x______T.....hhhhhH",
        "w..TtTT__TtTT.....=====G",
        "w..EVFM##MFVE....h==hhhH",
        "w..Cvfm##mfvCR...h==h..H",
        "wR.....==hhhhhhhhh==h..H",
        "w......=============...H",
        "w......=============...H",
        "w......hhh==hhhhhhhh...H",
        "w.BBB..o.h==h.o..BBB...H",
        "w.BBB....h==h....BBB...H",
        "wHHHHHHHHH==HHHHHHHHHHHH",
    ],
    "stamps": [("portrait", 7, 3), ("stairs", 4, 5), ("star", 7, 6), ("door", 7, 11)],
    "joins": [
        {"to": "lily-courtyard", "kind": "the path south through the hedge (the Courtyard's north opening, x 10-11)",
         "at": {"x": 10, "y": 19, "w": 2, "h": 1}, "arrive": {"x": 10, "y": 18, "facing": "up"}},
        {"to": "lily-right-outside", "kind": "the hedge gate (Right Outside's 0,10)",
         "at": {"x": 23, "y": 10, "w": 1, "h": 1}, "arrive": {"x": 22, "y": 10, "facing": "left"}},
        {"to": "dungeon-room1", "kind": "the temple's stair down (dungeon room 1's stair up)",
         "at": {"x": 4, "y": 5, "w": 2, "h": 1}, "arrive": {"x": 4, "y": 6, "facing": "down"}},
    ],
}
RIGHT = {
    "rows": [
        "Hnnnnnnnnnnnnnnnnnnnnnn2",
        "H......##########......e",
        "H.o....##########....o.e",
        "H......##########......e",
        "H.bb...##########...bb.e",
        "H.bb...##########...bb.e",
        "H......##########......e",
        "H.o....##########....o.e",
        "H......##########......e",
        "Hhhhh..##########..hhhhe",
        "g====..##########......e",
        "Hhh==h....h==h....h..hhe",
        "H..==hhhhhh==hhhhhh....e",
        "H..==========..........e",
        "H..==========..........e",
        "H..hhhhhhhh==hhhhhhhh..e",
        "H.BBB..o..h==h..o..BBB.e",
        "H.BBB.....h==h.....BBB.e",
        "H.c.......h==h.......c.e",
        "HHHHHHHHHHH==HHHHHHHHHHe",
    ],
    "stamps": [("tower", 7, 1)],
    "joins": [
        {"to": "lily-left-outside", "kind": "the hedge gate (Left Outside's 23,10)",
         "at": {"x": 0, "y": 10, "w": 1, "h": 1}, "arrive": {"x": 1, "y": 10, "facing": "right"}},
        {"to": "lily-inside-manor", "kind": "the path south to the manor's back door (Inside Manor's x 11-12)",
         "at": {"x": 11, "y": 19, "w": 2, "h": 1}, "arrive": {"x": 11, "y": 18, "facing": "up"}},
    ],
}


def yard_grid(yard, cells, door_open=False):
    g = []
    for r in yard["rows"]:
        assert len(r) == 24, (r, len(r))
        g.append([LEGEND.get(ch, "?") for ch in r])
    assert len(g) == 20
    for (piece, x0, y0) in yard["stamps"]:
        if piece == "tower":
            for (cx, cy), (tid, _) in cells.items():
                assert yard["rows"][y0 + cy][x0 + cx] == "#", (piece, x0 + cx, y0 + cy)
                g[y0 + cy][x0 + cx] = tid or "lyLawn"
            continue
        rows = PIECES[("doorOpen" if door_open else "doorShut") if piece == "door" else piece]
        for dy, row in enumerate(rows):
            for dx, tid in enumerate(row):
                assert yard["rows"][y0 + dy][x0 + dx] == "#", (piece, x0 + dx, y0 + dy)
                g[y0 + dy][x0 + dx] = tid
    assert not any("?" in row for row in g), [(x, y) for y, row in enumerate(g) for x, t in enumerate(row) if t == "?"]
    return g


# ================================================================ the tiles sheet
def tiles_sheet(kit, S_, cells):
    lyra, syl, sol = K.cast("lyra"), K.cast("sylvarie"), K.cast("solara")
    tower_ids = ["twFloor"] + sorted(t for t in S_ if t.startswith("twTower"))
    groups = [
        ("The grounds: the striped lawn, gravel, flower beds in bloom (roses, gold), the low clipped hedge (one square "
         "drawn as a cross: its neighbours lay lawn over the arms it doesn't need), the tall clipped hedge, the gate "
         "between the yards (from each side), topiary, stone fallen from the temple",
         [(t, t) for t in ("lyLawn", "lyPath", "lyBed", "lyBedGold", "lyLowHedge", "lyHedge", "lyGateE", "lyGateW",
                           "lyTopiaryBall", "lyTopiaryCone", "lyRubble")]),
        ("The low brick wall round the outer edges", [(t, t) for t in ("lyWallNW", "lyWallN", "lyWallNE", "lyWallW",
                                                                       "lyWallE")]),
        ("The temple's walls: tops (whole, crumbled), faces (plain, a crumbled cap, a shattered window, a cracked and "
         "a broken mirror), upper over lower",
         [(t, t) for t in ("tmTop", "tmTopBroken", "tmFaceHi", "tmFaceLo", "tmFaceCrumbledHi", "tmFaceCrumbledLo",
                           "tmWindowHi", "tmWindowLo", "tmMirrorCrackedHi", "tmMirrorCrackedLo", "tmMirrorBrokenHi",
                           "tmMirrorBrokenLo")]),
        ("The temple: the portrait of the two sisters, the doorway shut and open, the star emblem, the stair down "
         "(each 2 x 2)",
         [("tmPortrait%d" % i, "tmPortrait%d" % i) for i in range(4)] + [("tmDoor%d" % i, "tmDoor%d" % i)
                                                                          for i in range(4)] +
         [("tmDoorOpen%d" % i, "tmDoorOpen%d" % i) for i in range(4)] + [("tmStar%d" % i, "tmStar%d" % i)
                                                                          for i in range(4)] +
         [("tmStairs%d" % i, "tmStairs%d" % i) for i in range(4)]),
        ("The temple's floor: dusty slabs, broken mirror glass, fallen masonry",
         [(t, t) for t in ("tmFloor", "tmShards", "tmRubble")]),
        ("The tower's round base: its %d squares (a 10 x 10 set piece; plain lawn squares are the lawn's own)"
         % len(tower_ids), [(t, t[7:] or t) for t in tower_ids]),
    ]
    P = {"1": "lyWallNW", "n": "lyWallN", "w": "lyWallW", "H": "lyHedge", "G": "lyGateE", ".": "lyLawn",
         "=": "lyPath", "h": "lyLowHedge", "b": "lyBed", "B": "lyBedGold", "o": "lyTopiaryBall", "c": "lyTopiaryCone"}
    patch = [[P[ch] for ch in r] for r in ["1nnnnnnH", "wo.bb.cH", "w..bb..H", "whhhhhhH", "w======G", "whh==hhH",
                                           "wBh==hBH", "w.h==h.H"]]
    joins = [[P[ch] for ch in r] for r in [".......", ".h.hhh.", "....h..", ".hh.h..", "..h.hhh", "..h.h..",
                                           "......."]]
    left_s = yard_grid(LEFT, cells)
    left_o = yard_grid(LEFT, cells, True)
    temple_s = [row[1:14] for row in left_s[1:15]]
    temple_o = [row[1:14] for row in left_o[1:15]]
    right = yard_grid(RIGHT, cells)
    tower = [row[5:19] for row in right[0:13]]
    assemblies = [
        ("The grounds: the wall's north-west corner, striped lawn, beds in bloom, topiary, the gravel path lined with "
         "low hedges, turning south, and the gate in the tall hedge. Lyra on the path.", patch,
         [(lyra["down_a"], 3, 4)], None),
        ("How the low hedge joins: alone, in a row, round a corner, a T (each square knows only its four "
         "neighbours).", joins, [], None),
        ("The temple, shut (as the party first finds it): its broken tops, the facade's shattered windows and broken "
         "mirrors round the barred doors, fallen stone on the lawn; inside, the portrait between the mirrors, the "
         "star, the stair down, glass and rubble.", temple_s, [(lyra["up_a"], 7, 13)], None),
        ("The temple, open (once the story opens it): the doors swung back, the way in. Lyra inside by the star, "
         "Sylvarie in the doorway.", temple_o, [(lyra["down_a"], 9, 6), (syl["up_a"], 7, 11)], None),
        ("The tower's round base, roofless and always open: the ring of dark stone, the doorway in its south side, "
         "the spiral stair in the middle (scenery). Lyra inside, Solara at the door.", tower,
         [(lyra["down_a"], 4, 4), (sol["up_a"], 6, 11)], None),
    ]
    cols = max(K.stats(v)[0] for d in S_.values() for v in d["variants"])
    notes = [
        "Drafts in tools/art-tiles/drafts/ch3/lily/outdoor/ (%d tiles, %d of them the tower's squares); the terrain "
        "each would take is in its _terrain.json, every one a copy of a Chapter 1 terrain (its kind and cover): the "
        "lawn as grass, gravel as path, beds as flowers, the low hedges as undergrowth (rough, plant cover), the tall "
        "hedges as a fence, the gate as a gate arch, topiary as a "
        "tree, fallen stone as rubble, the low wall and the temple's walls as wall, the temple's floor, star, stair "
        "and open doorway as floor; the tower's squares as wall, floor or grass by what covers most of each."
        % (len(S_), len([t for t in S_ if t.startswith("twTower")])),
        "Colours per tile: at most %d (the limit is 15)." % cols,
        "The temple is the dungeon's own masonry (its slabs, ashlar faces, mirrors and rubble) recoloured into old pale "
        "stone in daylight (new keys, step for step with the dungeon's), so the temple and the crypt below read as "
        "one building. Its mirrors keep the dungeon's silver frames and glass.",
        "Roofless (D-418): the temple's walls show their tops and their south faces (the north wall's inner face with "
        "the portrait and mirrors; the facade's outer face); its doorway has lost its arch, so when open it is a way "
        "straight through. The tower likewise: the ring's top, its outer face on the south, its inner face on the "
        "north.",
    ]
    guesses = [
        "Pass 2, the formal garden (D-418's striped lawns, trimmed hedges, flowers, topiary, and nothing else: no "
        "fountains, statues or benches): the beds a mass of blooms with almost no soil, edged in clipped box; low "
        "clipped hedges lining the gravel paths; beds and topiary set out in mirrored pairs. The world's own wild "
        "grass shows outside the low wall.",
        "Two bed schemes, roses (pink-red, a little white) and gold (yellow, a little violet), so the pairs read as "
        "planned at 1x. The flowers are no one kind in particular.",
        "The low hedges knee high: a unit steps through them (rough, plant cover, as undergrowth), so they line the "
        "paths without walling the yards into lanes. The tall hedges between the yards and along the Courtyard stay "
        "blocked.",
        "The low wall: red brick, knee high, a brick cap; where it runs north to south only its cap shows (3/4 view).",
        "The hedge gate: wrought iron, two leaves standing open toward each yard.",
        "The temple ruined: crumbled wall tops and caps, a long crack, shattered windows and broken or cracked "
        "mirrors in the facade, its arch fallen, blocks lying on the lawn; inside dust, broken glass and rubble. The "
        "glamour keeps the grounds perfect but not the temple.",
        "Shut, the doors are weathered timber with iron bands and a barred lock: 'locked' is the guess at how its way "
        "in is shut until the story opens it.",
        "The portrait: a dull gilt frame, two figures side by side, faded past knowing (no faces, no colours to "
        "guess wrong); its size and place (the middle of the north wall, between the mirrors) are guesses.",
        "The star emblem: an eight-pointed star of tarnished silver in a sunk ring, cracked across. Its points and "
        "metal are guesses.",
        "The stair down: in the temple's north-west corner (the table map's top left), descending north.",
        "The tower: dark cool stone, the dungeon's own grey (its silver room's), round; roofless only its base "
        "shows, so its tapering height shows on the coast road's icon, not here. Its stair is a stone drum of "
        "treads round a newel, in the middle; no partition walls inside (the table map's are left out so the floor "
        "stays one room to fight in).",
    ]
    path_ = os.path.join(K.SNAPS, "lily-outdoor-tiles-pass%d.png" % PASS)
    return K.tiles_sheet(path_, "Chapter 3, the Restful Lily: its outdoor tiles, pass %d (DRAFT, not wired)" % PASS,
                         ["D-405, D-418: the two yards north of the manor. The grounds too perfect: neat lawns, trimmed "
                          "hedges, flowers in bloom; the low brick wall round the outer edges, the hedge gate joining "
                          "the yards. The temple a bit ruined and crumbling (old pale stone, broken roofline, shattered "
                          "windows, broken mirrors; inside dust, mirror glass, the faded portrait of the two sisters, "
                          "the star emblem, the way down). The tower a tapering obelisk of dark stone, round at the "
                          "base. Neither has a ceiling. Every tile at 3x with its 1x beside it; then the pieces "
                          "together, with the cast."], kit, groups, assemblies, notes, guesses, width=1900)


CHARS = ("!$%&*+-:;<>?@^`|~0123456789ABDIJLNOPQSUWXYZadhijklpqsuyz" + "αβγδεζηθικλμνξοπρστυφχψω" +
         "абвгдежзийклмнопрстуфхцчшщъыьэюя")   # (the tower's set piece needs many)


def encode(g):
    """Rows and a legend (char -> terrain id): the hand rows' own characters first, then a fresh one for each piece."""
    ids = []
    for row in g:
        for t in row:
            if t not in ids:
                ids.append(t)
    pref = {v: k for k, v in LEGEND.items()}
    legend, used = {}, set()
    for tid in ids:
        ch = pref.get(tid)
        if ch is None or ch in used:
            ch = next(c for c in CHARS if c not in used and c not in pref.values())
        legend[ch] = tid
        used.add(ch)
    inv = {v: k for k, v in legend.items()}
    return ["".join(inv[t] for t in row) for row in g], legend


def map_terrain(g, S_, cells):
    ents = {e["id"]: e for e in terrain_entries(S_, cells)}
    ids = []
    for row in g:
        for t in row:
            if t not in ids:
                ids.append(t)
    return [ents[i] for i in ids]


def yard_checks(name, g, yard, S_, cells, interior=()):
    extra = map_terrain(g, S_, cells)
    a = yard["joins"][0]["arrive"]
    lines, seen = K.walk_check(g, extra, name, start=(a["x"], a["y"]))
    if interior:
        cut = [c for c in [(x, y) for y in range(20) for x in range(24)] if c not in seen and
               K.terrain_defs(extra)[1]["foot"][K.terrain_defs(extra)[0][g[c[1]][c[0]]]["kind"]] is not None]
        assert set(cut) <= set(interior), sorted(set(cut) - set(interior))
        lines[1] = ("  with its doors shut, the temple's inside (%d squares) is closed off until the story opens it; "
                    "every other square a unit can stand on reaches every other, on foot" % len(cut))
    for move in ("armored", "flying"):
        more, seen_m = K.walk_check(g, extra, "", move=move, start=(a["x"], a["y"]))
        if interior and more[1].strip().startswith("!"):
            assert {c for c in seen if c not in seen_m} == set(), move
            more[1] = "  outside the shut temple, every square reaches every other"
        lines.append("  " + more[1].strip().replace("on foot", "for %s units" % move) +
                     (" (%s units)" % move if interior else ""))
    terr, _ = K.terrain_defs(extra)
    for cover in ("stone", "plants"):
        rough = [(x, y) for y in range(20) for x in range(24) if terr[g[y][x]]["kind"] == "rough" and
                 terr[g[y][x]].get("cover") == cover]
        if rough:
            lines.append("  rough, %s cover: %d squares: %s" % (cover, len(rough), " ".join("%d,%d" % p for p in rough)))
    for j in yard["joins"][1:]:
        b = j["arrive"]
        n = K.steps_between(g, extra, (a["x"], a["y"]), (b["x"], b["y"]))
        lines.append("  from %s's arrival (%d,%d) to %s's (%d,%d): %s" %
                     (yard["joins"][0]["to"], a["x"], a["y"], j["to"], b["x"], b["y"],
                      "%d squares on foot" % n if n is not None else "closed until the temple opens"))
    for j in yard["joins"]:
        r = j["at"]
        cs = [(r["x"] + i, r["y"] + k) for i in range(r["w"]) for k in range(r["h"])]
        ok = all(c in seen for c in cs)
        lines.append("  the join to %s (%s): %s" % (j["to"], " ".join("%d,%d" % c for c in cs),
                                                    "walkable, joined to the yard" if ok else
                                                    "inside the temple: reached once it opens"))
    for e in extra:
        assert terr[e["cloneOf"]]["kind"] == e["kind"] and terr[e["cloneOf"]].get("cover") == e.get("cover"), e
    lines.append("  every piece is a copy of a Chapter 1 terrain (its kind and cover): %d entries" % len(extra))
    return lines


def write_yard(name, g, yard, S_, cells, opened=None):
    rows, legend = encode(g)
    d = {"id": "lily-" + name, "status": "DRAFT, not loaded by the game: the map, its joins and arrival squares only "
                                         "(no NPCs, no fight starts: those come with the fight packages). "
                                         "tools/art-tiles/ch3_lily.py writes it",
         "size": [24, 20], "legend": legend, "newTerrain": map_terrain(g, S_, cells),
         "newTiles": "drafts/ch3/lily/outdoor/", "rows": rows, "joins": yard["joins"]}
    if opened is not None:
        d["templeOpens"] = [{"x": x, "y": y, "terrain": opened[y][x]} for y in range(20) for x in range(24)
                            if opened[y][x] != g[y][x]]
        d["newTerrain"] = map_terrain(g, S_, cells) + [e for e in map_terrain(opened, S_, cells)
                                                         if e["id"] not in {t for row in g for t in row}]
    out = os.path.join(OUT, name + ".json")
    with open(out, "w") as f:
        f.write("{\n")
        keys = list(d)
        for i, k in enumerate(keys):
            v = d[k]
            sep = "," if i < len(keys) - 1 else ""
            if k in ("rows", "newTerrain", "joins", "templeOpens"):
                f.write(' %s: [\n%s\n ]%s\n' % (json.dumps(k), ",\n".join("  " + json.dumps(x, ensure_ascii=False)
                                                                          for x in v), sep))
            else:
                f.write(' %s: %s%s\n' % (json.dumps(k), json.dumps(v, ensure_ascii=False), sep))
        f.write("}\n")
    json.load(open(out))
    return out


def yard_sheet(name, title, kit, g, yard, lines, people, crop_at, notes, guesses, extra=()):
    base = K.render(kit, g)
    marks = []
    for j in yard["joins"]:
        r = j["at"]
        marks.append((r["x"], r["y"], r["w"], r["h"], "", (120, 220, 255)))
        a = j["arrive"]
        marks.append((a["x"], a["y"], 1, 1, "A", (250, 226, 130)))
    crop = K.lineup_on(base, *crop_at, people)
    key = ["Blue outline: a join to the next map (its squares are walkable; walking onto them takes the party on).",
           "A (gold): the arrival square when the party comes in by that join.",
           "Legend (the draft's own characters; terrain ids are the tile ids): " +
           ", ".join("%s %s" % (k, v) for k, v in encode(g)[1].items())]
    path_ = os.path.join(K.SNAPS, "lily-%s-pass%d.png" % (name, PASS))
    sub = ["Left: the map at 2x. Right: the same with its columns and rows from 0, its joins and arrival squares. "
           "Below: 1x; the cast standing on it for scale (not where anyone stands: NPC places and fight starts are "
           "not drawn)" + ("; the temple open, at 1x." if extra else ".")]
    return K.map_sheet(path_, title, sub, base, 24, 20, marks, key,
                       (crop, "The cast on the map, 3x, for scale only"), notes, guesses, lines, extra=list(extra))


def do_left():
    kit, S_, cells = kit_all()
    g = yard_grid(LEFT, cells)
    o = yard_grid(LEFT, cells, True)
    interior = [(x, y) for y in range(5, 11) for x in range(4, 12)]
    lines = yard_checks("Left Outside, the temple shut", g, LEFT, S_, cells, interior)
    lines += yard_checks("Left Outside, the temple open", o, LEFT, S_, cells)
    print("\n".join(lines))
    print("wrote", write_yard("left-outside", g, LEFT, S_, cells, o))
    lyra, syl, sol = K.cast("lyra"), K.cast("sylvarie"), K.cast("solara")
    people = [(lyra["down_a"], 3, 7), (syl["up_a"], 5, 4), (sol["down_a"], 9, 6)]
    notes = [
        "Left Outside (D-405, D-418): the temple's yard, the square's north-west map. The low brick wall along its "
        "north and west (the grounds' outer edges); the hedge along its east with the gate to Right Outside at 23,10; "
        "the hedge along its south with the path through to the Courtyard at 10-11.",
        "The temple stands in the yard's west half (10 x 11 squares, roofless): its north wall's inner face carries "
        "the portrait of the two sisters between broken and cracked mirrors; inside, the star emblem in the floor, "
        "the stair down in the north-west corner (the join to dungeon room 1, whose own stair comes up here), dust, "
        "glass and rubble. Its facade faces south: shattered windows and broken mirrors either side of the doorway, "
        "crumbled corners, blocks fallen on the lawn.",
        "Shut, the doors are barred (blocked) and the temple's inside is closed off; open, the doorway's four squares "
        "are floor and the way in runs straight from the path (the JSON's templeOpens lists the four swaps).",
        "For the fight: the yard's east half stays open ground (lawn and beds, both open) round four topiaries, "
        "joined to the path; the temple's walls and the tall hedge make lanes. The low hedges lining the paths are "
        "rough with plant cover (a unit steps through); rubble on the lawn and the temple floor gives stone cover. "
        "Nothing is water; nothing only a flyer can reach.",
        "Pass 2 (sent back for D-418's 'too perfect' garden): the beds lush and in bloom, edged in clipped box; low "
        "clipped hedges lining the gravel paths; a parterre in the east half (the rose bed between two gold ones, a "
        "topiary at each corner) and mirrored beds and topiary either side of the path south. The paths, the joins "
        "and the temple are as pass 1 had them. Pass 1 is kept in drafts/ch3/lily/pass1/.",
    ]
    guesses = [
        "Where the temple stands, and its size: the yard's west half, so the east half stays open ground for the "
        "fight; its door faces south to the path.",
        "The yards' inner edges are clipped hedges (the hedge between the yards, and one along the Courtyard's side "
        "with a gap for the path); only the square's outer edges have the brick wall (D-418).",
        "The temple's walls show broken mirrors and windows on the facade (the table map has mirrors on its side "
        "walls, which a top-down view can't show).",
        "The garden's dressing uses only what D-418 names (striped lawns, trimmed hedges, flowers, topiary): no "
        "fountains, statues or benches. The low hedges knee high and rough (plant cover), so they line the paths "
        "without closing the lawn off.",
    ]
    title = "Chapter 3, the Restful Lily, Left Outside, pass %d (DRAFT, not wired): 24 x 20, the temple shut" % PASS
    print("wrote", yard_sheet("left-outside", title, kit, g, LEFT, lines, people, (1, 2, 13, 12), notes, guesses,
                              extra=[(K.render(kit, o), "1x, the temple open (its doors swung back)")]))


def do_right():
    kit, S_, cells = kit_all()
    g = yard_grid(RIGHT, cells)
    lines = yard_checks("Right Outside", g, RIGHT, S_, cells)
    print("\n".join(lines))
    print("wrote", write_yard("right-outside", g, RIGHT, S_, cells))
    lyra, syl, sol = K.cast("lyra"), K.cast("sylvarie"), K.cast("solara")
    people = [(lyra["down_a"], 5, 4), (syl["up_a"], 6, 10), (sol["down_a"], 9, 7)]
    notes = [
        "Right Outside (D-405, D-418): the tower's yard, the square's north-east map. The low brick wall along its "
        "north and east; the hedge along its west with the gate to Left Outside at 0,10; the hedge along its south "
        "with the path through to the manor's back door (Inside Manor) at 11-12.",
        "The tower's round base stands in the middle (a 10 x 10 set piece at 7,1): roofless and always open, its "
        "doorway in its south side at 11-12,9-10, the path running from it to the back door; the spiral stair a "
        "stone drum in the middle (scenery, blocked). Inside, a ring of floor round the stair, two to three squares "
        "deep.",
        "For the fight: the lawn round the tower (beds and topiary at its sides), the path, and the tower's inside "
        "joined to it by the doorway only. The low hedges lining the paths are rough with plant cover (a unit steps "
        "through); nothing is water; nothing only a flyer can reach.",
        "Pass 2 (sent back for D-418's 'too perfect' garden): the beds lush and in bloom, edged in clipped box; low "
        "clipped hedges lining the gravel paths and boxing the lawns south of the tower; beds and topiary mirrored "
        "either side of the path to the back door. The paths, the joins and the tower are as pass 1 had them. Pass 1 "
        "is kept in drafts/ch3/lily/pass1/.",
    ]
    guesses = [
        "The tower in the middle of its yard with its door facing the manor (the path from the back door runs "
        "straight to it).",
        "Each square of the ring is blocked where stone covers most of it, else floor or lawn; the squares where "
        "the ring's rim only clips a corner stay open.",
        "No partition walls inside the tower (the table map has some): one round room to fight in.",
        "The garden's dressing uses only what D-418 names (striped lawns, trimmed hedges, flowers, topiary): no "
        "fountains, statues or benches. The low hedges knee high and rough (plant cover).",
    ]
    title = "Chapter 3, the Restful Lily, Right Outside, pass %d (DRAFT, not wired): 24 x 20, the tower" % PASS
    print("wrote", yard_sheet("right-outside", title, kit, g, RIGHT, lines, people, (5, 0, 14, 13), notes,
                              guesses))

# ================================================================ the Courtyard (D-420): Cyrena's spring, Ambrosia's garden
# Closed in by the manor's walls (west, south and east, the east wall's door into Inside Manor) and a white colonnade
# along the north, its opening the path from Left Outside's hedge gap. The spring in the north half and the garden in
# the south, as the user's sketch has them: a turquoise pool sunk in white marble, steps down into it, columns round
# it; then lawn, beds and low hedges, Ambrosia at the garden's heart (his own object, D-444) and the open lawn before
# him. The courtyard's lawn, beds and low hedges are the yards' own tiles.
CY_PASS = 1
CY_TILES_PASS = 2           # the courtyard's tiles: pass 2 redraws the spring's steam as wisps (the map stays pass 1)
CY_OUT = os.path.join(OUT, "courtyard")
VEINS = [[(4, 6, 9), (12, 15, 8)], [(13, 5, 7), (5, 16, 9)], [(6, 11, 11)], [(14, 4, 6), (4, 7, 6), (11, 17, 8)]]


def marble(v=0):
    """Polished white marble, one slab a square (so the floor shows the battle grid), a small teal diamond inlaid
    where four slabs meet, a few grey veins."""
    t = T("s")
    for y in range(N):
        for x in range(N):
            if x == N - 1 or y == N - 1:
                t.set(x, y, "r")
            elif x == 0 or y == 0:
                t.set(x, y, "I")
    for k, (sx, sy, n) in enumerate(VEINS[v]):
        x, y = sx, sy
        for i in range(n):
            if not (2 < x < N - 3 and 2 < y < N - 3):
                break
            t.set(x, y, "q" if K.hsh(x, y, v, 51) % 4 == 0 else "r")
            x += 1
            y += K.hsh(i, k, v, 53) % 3 - 1
    for (cx, cy) in ((0, 0), (N, 0), (0, N), (N, N)):                 # the inlays, a quarter in each corner
        for y in range(N):
            for x in range(N):
                d = abs(x + 0.5 - cx) + abs(y + 0.5 - cy)
                if d <= 3.5:
                    t.set(x, y, "Ц" if d <= 1.5 else "Й" if d <= 2.5 else "И")
    return t


def marble_edge(side):
    """Where the marble meets the lawn: a low kerb, its little face on the south."""
    return tl.side_rows(side, lambda i: {"s": ["q", "r", "r", "I"], "n": ["q", "I"], "w": ["q", "I"], "e": ["q"]}[side])


def contact_shadow():
    """Inside Manor: the marble's contact shadow under a wall's face (or a wall's end)."""
    return tl.side_rows("n", lambda i: ["q", "r"] + (["r"] if i % 2 else []))


def colonnade_shadow():
    """The colonnade's shade along the promenade south of it."""
    return tl.side_rows("n", lambda i: ["q", "r", "r"] + (["r"] if i % 12 in range(3, 9) else []))


# ---------------------------------------------------------------- the manor's walls: cream tops, teal-trimmed
def mn_top(v=0):
    """The manor wall's top: cream coping blocks (12 px), each lit on its upper left edge."""
    t = T("Ж")
    for y in range(N):
        for x in range(N):
            kx, ky = (x + 6 * v) % 12, y % 12
            if kx == 11 or ky == 11:
                t.set(x, y, "З")
            elif kx == 0 or ky == 0:
                t.set(x, y, "Б")
    return t


def mn_lip(side):
    """The wall top's teal-trimmed coping where it meets the courtyard; on the south, the wall's end face."""
    if side != "s":
        return tl.side_rows(side, lambda i: {"n": ["#", "Ц", "Й", "Й", "И"], "w": ["#", "Ц", "Й", "И"],
                                             "e": ["#", "И", "Й", "И"]}[side])
    t = T(".")
    for x in range(N):
        t.set(x, 12, "#")
        t.set(x, 13, "Ц")
        for y in range(14, 21):
            t.set(x, y, "З" if x > 19 else "Б" if x < 3 else "Ж")
        t.set(x, 18, "Й")
        t.set(x, 21, "И")
        t.set(x, 22, "И")
        t.set(x, 23, "#")
    return t


def mn_door(half):
    """The door through the east wall into Inside Manor: the marble running through, a teal runner on it (2 squares
    tall, its fringed ends north and south)."""
    t = marble(0 if half == "n" else 1)
    y0, y1 = (6, 23) if half == "n" else (0, 17)
    for y in range(y0, y1 + 1):
        for x in range(2, 22):
            edge = x in (2, 21) or y in ((y0,) if half == "n" else (y1,))
            c = "И" if edge else "Й"
            if not edge and (x in (4, 19) or ((x + y) % 6 == 0 and 6 < x < 17)):
                c = "Ц"
            t.set(x, y, c)
    for x in range(2, 22, 2):                                        # the fringe
        t.set(x, y0 - 1 if half == "n" else y1 + 1, "Ц")
    return t


# ---------------------------------------------------------------- the white colonnade (north), and the free columns
CAP = ["################",
       "#IIIIIIIIIIIIIr#",
       "#ssssssssssssrq#",
       "################",
       "..#IIsssssssr#..",
       "...#Isssssrq#..."]
SHAFT = "#IsIsssrq#"                                                 # ten wide, cols 7-16: fluted, lit on the left
BASE = ["...#Isssssrq#...",
        "..#IIsssssssr#..",
        ".##############.",
        ".#IIIIIIIIIIIr#.",
        ".#ssssssssssrq#.",
        ".##############."]


def backdrop(t, y0, y1, shade_rows=()):
    """The hedge beyond the colonnade (Left Outside's), seen between the columns: dark leaves."""
    for y in range(y0, y1):
        for x in range(N):
            h = K.hsh(x, y, 59)
            c = "a" if y in shade_rows else "c" if h % 6 == 0 else "a" if h % 5 == 0 else "b"
            t.set(x, y, c)


def beam(t):
    """The entablature along the colonnade's top: its upper face (seen from above), its frieze with a teal band."""
    for x in range(N):
        t.set(x, 0, "r")
        t.set(x, 1, "I")
        t.set(x, 2, "r" if x % 12 == 11 else "s")
        t.set(x, 3, "#")
        t.set(x, 4, "s")
        t.set(x, 5, "И")
        t.set(x, 6, "Ц" if x % 3 == 1 else "Й")
        t.set(x, 7, "И")
        t.set(x, 8, "r")
        t.set(x, 9, "#")


def put_rows(t, rows, x0, y0):
    for dy, r in enumerate(rows):
        for dx, c in enumerate(r):
            if c != "." and 0 <= y0 + dy < N:
                t.set(x0 + dx, y0 + dy, c)


def shaft(t, y0, y1):
    for y in range(y0, y1):
        put_rows(t, [SHAFT], 7, y)


def colonnade(part):
    t = T()
    if part in ("colHi", "spanHi"):
        backdrop(t, 10, N, shade_rows=(10, 11))
        beam(t)
        if part == "colHi":
            put_rows(t, CAP, 4, 10)
            shaft(t, 16, N)
    else:
        backdrop(t, 0, 19, shade_rows=(16, 17, 18))
        if part == "colLo":
            shaft(t, 0, 13)
            put_rows(t, BASE, 4, 13)
        for x in range(N):
            t.set(x, 19, "I")
            t.set(x, 20, "s")
            t.set(x, 21, "q")
            t.set(x, 22, "q" if x % 12 == 11 else "r")
            t.set(x, 23, "q")
    return t


def colonnade_end(part, side):
    """Where the colonnade stops at the opening: its end, inked."""
    t = T(".")
    x = N - 1 if side == "e" else 0
    for y in range(N):
        if part in ("colHi", "spanHi") and y <= 9 or part in ("colLo", "spanLo") and y >= 19:
            t.set(x, y, "#")
    return t


def column(part):
    """A free-standing white marble column round the spring, two squares tall: its capital and upper shaft over its
    base and lower shaft; its shadow on the marble to the lower right."""
    t = marble(2 if part == "hi" else 3)
    if part == "hi":
        for y in range(10, N):
            for x in (17, 18):
                t.set(x, y, "r")
        put_rows(t, CAP, 4, 3)
        shaft(t, 9, N)
    else:
        for y in range(0, 21):
            for x in (17, 18):
                t.set(x, y, "r")
        for y in (20, 21):
            for x in range(8, 20):
                t.set(x, y, "r")
        shaft(t, 0, 14)
        put_rows(t, BASE, 4, 14)
    return t


# ---------------------------------------------------------------- the spring: turquoise water, steam, the steps
DASHES = [[(3, 3, 4, "т"), (14, 6, 3, "т"), (7, 11, 5, "т"), (18, 15, 4, "т"), (2, 19, 3, "т"), (12, 21, 4, "т"),
           (10, 1, 3, "м"), (20, 9, 3, "м"), (5, 15, 2, "м")],
          [(6, 2, 3, "т"), (17, 4, 5, "т"), (2, 9, 4, "т"), (12, 13, 3, "т"), (19, 19, 4, "т"), (8, 20, 3, "т"),
           (14, 9, 2, "м"), (3, 16, 3, "м"), (21, 1, 2, "м")],
          [(9, 4, 4, "т"), (1, 7, 3, "т"), (16, 10, 4, "т"), (5, 14, 5, "т"), (14, 18, 3, "т"), (20, 22, 3, "т"),
           (12, 7, 3, "м"), (2, 21, 2, "м"), (19, 14, 2, "м")]]
WISPS = [[(7, 21, 0.0)], [(14, 20, 2.4)], [], [], []]   # pass 2: a wisp (its base, its phase) in two squares of five


def pool(frame, v=0):
    """Cyrena's spring: clear turquoise, calm, the house's short ripples drifting east; curls of steam rising and
    swaying (two frames)."""
    t = T("н")
    for (x, y, n, c) in DASHES[v % 3]:
        dx = 0 if c == "м" else frame
        for i in range(n):
            t.set(x + dx + i, y, ("к" if i == n - 1 else c) if c == "т" else c, wrap=True)
    for (wx, wy, ph) in WISPS[v]:
        wisp(t, wx, wy, ph, frame)
    return t


def wisp(t, x0, y0, ph, frame):
    """Pass 2: a soft pale wisp of steam lifting off the water: a smear where it leaves the surface, then a thin
    curling line rising and leaning east, fading at the top; in frame 1 it has lifted and drifted on."""
    for dx in (-1, 0, 1, 2):
        t.set(x0 + dx, y0, "к", wrap=True)
    for i in range(1, 15):
        y = y0 - i - 2 * frame
        x = x0 + round(1.7 * math.sin(i * 0.42 + ph + frame * 0.9) + i * 0.18 + frame)
        if i >= 11 and i % 2:
            continue
        t.set(x, y, "I" if 2 <= i < 5 else "к", wrap=True)
        if i < 9:
            t.set(x + 1, y, "к", wrap=True)


def pool_edge(side):
    """The pool's rim: on the north its inner face (white marble in shade, a teal mosaic band) above the waterline
    and its shadow on the water; west a lip and the lip's shade on the water; east and south the lip."""
    if side == "n":
        return tl.side_rows("n", lambda i: ["I", "r", "#", "r", "И", "Й" if i % 3 else "Ц", "И", "r", "q", "м", "м"])
    return tl.side_rows(side, lambda i: {"w": ["I", "r", "#", "м", "м"], "e": ["r", "q", "#"],
                                         "s": ["r", "I", "#"]}[side])


def steps():
    """White marble steps down into the spring from the south: three treads, each a step darker going down, each with
    a dark drop and a lit nosing; the lowest under the water."""
    t = T("s")
    for y in range(N):
        for x in range(N):
            if y < 5:
                c = "к" if (x + 3 * y) % 11 == 0 else "т"               # the lowest tread, under the water
            elif y == 5:
                c = "м"
            elif y == 6:
                c = "к"                                                # the waterline on the next
            elif y < 11:
                c = "r" if (x * 3 + y) % 7 == 0 else "q"               # wet marble
            elif y == 11:
                c = "p"
            elif y == 12:
                c = "I"
            elif y < 17:
                c = "s" if (x + 2 * y) % 9 == 0 else "r"
            elif y == 17:
                c = "q"
            elif y == 18:
                c = "I"
            else:
                c = "s" if y < N - 1 else "r"                          # the top tread, at the floor's level
            t.set(x, y, c)
    return t


def steps_side(side):
    return tl.side_rows(side, lambda i: ["#", "q"] if i >= 7 else ["м", "м"])


# ---------------------------------------------------------------- Ambrosia's shade on the lawn
SHADE = K.tr({"τ": "л", "σ": "п", "f": "d"})
LEAVES = [[(4, 6, "P"), (17, 13, "Q"), (9, 20, "P")], [(13, 3, "Q"), (6, 15, "P"), (20, 19, "P")],
          [(2, 11, "P"), (15, 8, "P"), (11, 22, "Q")]]


def shade(v=0):
    """The lawn in Ambrosia's shade: the stripes a step darker, a few of his golden leaves fallen on it."""
    t = K.recolour(lawn(v), SHADE)
    for (x, y, c) in LEAVES[v]:
        t.set(x, y, c)
        t.set(x + 1, y, "Q" if c == "P" else "R")
    return t


def shade_edge(side):
    """The shade's soft edge: dithered into the sunlit lawn."""
    t = T(".")
    for i in range(N):
        for d, keep in ((0, i % 2 == 0), (1, i % 2 == 1), (2, i % 4 == 0)):
            if not keep:
                continue
            x, y = {"n": (i, d), "s": (i, N - 1 - d), "w": (d, i), "e": (N - 1 - d, i)}[side]
            t.set(x, y, stripe(x))
    return t


CY_ANIM = {"cyPool0": "cyPool1"}
COLONNADE = ["cyColHi", "cySpanHi", "cyColLo", "cySpanLo"]
MN_WALLS = ["mnTop"] + COLONNADE
GREEN = ["lyLawn", "cyShade", "lyLowHedge"]
# Inside Manor's wall faces (ch3_manor.py draws them): a wall top with a face south of it draws no end face; the
# marble under a face gets its contact shadow
MN_FACES = ["mnFace", "mnWindow", "mnPortrait0", "mnPortrait1", "mnPortrait2", "mnFaceOut", "mnWindowOut", "mnWindowOutG"]
POOL = ["cyPool0", "cySteps"]


def build_courtyard():
    S_ = {}
    S_["mnTop"] = {"variants": [mn_top(0), mn_top(1)],
                   "edges": [{"side": s, "whenNot": MN_WALLS + (MN_FACES if s == "s" else []), "rows": mn_lip(s).rows()}
                             for s in "wens"],
                   "note": "the top of the manor's wall, cream, its coping trimmed in teal where it meets the "
                           "courtyard; where a doorway lies south of it, the wall's end face (blocked)"}
    S_["mnDoorN"] = {"variants": [mn_door("n")], "note": "the door through the manor's wall into Inside Manor, its "
                                                           "north square: the marble, a teal runner (open)"}
    S_["mnDoorS"] = {"variants": [mn_door("s")], "note": "the door, its south square (open)"}
    for part, tid, what in (("colHi", "cyColHi", "a column, upper: the beam and its frieze, the capital"),
                            ("spanHi", "cySpanHi", "between columns, upper: the beam, the hedge beyond"),
                            ("colLo", "cyColLo", "a column, lower: the shaft and base on the step"),
                            ("spanLo", "cySpanLo", "between columns, lower: the hedge beyond, the step")):
        S_[tid] = {"variants": [colonnade(part)],
                   "edges": [{"side": s, "whenNot": COLONNADE + ["mnTop"], "rows": colonnade_end(part, s).rows()}
                             for s in "we"],
                   "note": "the white colonnade along the courtyard's north side, %s (blocked)" % what}
    S_["cyMarble"] = {"variants": [marble(v) for v in range(4)],
                      "edges": [{"side": "n", "when": ["cyColLo", "cySpanLo"], "rows": colonnade_shadow().rows()}] +
                               [{"side": s, "when": GREEN, "rows": marble_edge(s).rows()} for s in "wens"] +
                               [{"side": "n", "when": MN_FACES + ["mnTop"], "rows": contact_shadow().rows()}],
                      "note": "polished white marble in big slabs, the spring's floor and the walks (open)"}
    S_["cyColumnHi"] = {"variants": [column("hi")], "note": "a white marble column round the spring, upper (blocked)"}
    S_["cyColumnLo"] = {"variants": [column("lo")], "note": "the column, lower: its base, its shadow (blocked)"}
    pe = [{"side": s, "whenNot": POOL, "rows": pool_edge(s).rows()} for s in "wens"]
    S_["cyPool0"] = {"variants": [pool(0, v) for v in range(5)], "edges": pe,
                     "note": "Cyrena's spring: turquoise water over white marble, steam rising, frame 0 (water)"}
    S_["cyPool1"] = {"variants": [pool(1, v) for v in range(5)], "edges": pe, "note": "the spring, frame 1"}
    S_["cySteps"] = {"variants": [steps()],
                     "edges": [{"side": s, "when": ["cyPool0"], "rows": steps_side(s).rows()} for s in "we"],
                     "note": "white marble steps down into the spring (rough, stone, as steps)"}
    S_["cyShade"] = {"variants": [shade(v) for v in range(3)],
                     "edges": [{"side": s, "whenNot": ["cyShade"], "rows": shade_edge(s).rows()} for s in "nwes"],
                     "note": "the lawn in Ambrosia's shade, his golden leaves fallen on it (open, as grass)"}
    return S_


CY_CLONE = {"mnTop": "wall", "mnDoorN": "floor", "mnDoorS": "floor", "cyColHi": "wall", "cySpanHi": "wall",
            "cyColLo": "wall", "cySpanLo": "wall", "cyMarble": "floor", "cyColumnHi": "wall", "cyColumnLo": "wall",
            "cyPool0": "spring", "cySteps": "stepsV", "cyShade": "grass"}


def cy_terrain_id(tid):
    return "cyPool" if tid in ("cyPool0", "cyPool1") else tid


def cy_terrain_entries(S_c):
    terr, _ = K.terrain_defs()
    out = []
    for tid in S_c:
        if tid in CY_ANIM.values():
            continue
        c = CY_CLONE[tid]
        e = {"id": cy_terrain_id(tid), "tile": tid, "cloneOf": c, "kind": terr[c]["kind"]}
        if "cover" in terr[c]:
            e["cover"] = terr[c]["cover"]
        if tid in CY_ANIM:
            e["animate"] = [tid, CY_ANIM[tid]]
        out.append(e)
    return out


def cy_write_terrain(S_c):
    ents = cy_terrain_entries(S_c)
    used = "".join(r for d in S_c.values() for v in d["variants"] for r in v.rows())
    out = {"status": "DRAFT, proposed terrain for the Courtyard's tiles (not in terrain.json): every entry a copy of "
                     "the Chapter 1 terrain in cloneOf (its kind and cover). tools/art-tiles/ch3_lily.py writes it",
           "palette": {k: "#%06X" % v for k, v in K.NEW.items() if k in used}, "terrain": ents}
    path_ = os.path.join(CY_OUT, "_terrain.json")
    os.makedirs(CY_OUT, exist_ok=True)
    with open(path_, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    K.clone_check(ents)
    return path_


def cy_kit():
    kit, S_, cells = kit_all()
    S_c = build_courtyard()
    K.add(kit, S_c)
    return kit, S_, cells, S_c


CY_LEGEND = {"W": "mnTop", "Q": "mnDoorN", "q": "mnDoorS", "K": "cyColHi", "N": "cySpanHi", "k": "cyColLo",
             "n": "cySpanLo", "_": "cyMarble", "I": "cyColumnHi", "i": "cyColumnLo", "~": "cyPool0", "-": "cySteps",
             ".": "lyLawn", "b": "lyBed", "B": "lyBedGold", "h": "lyLowHedge", "z": "cyShade", "#": "lyLawn",
             "%": "cyShade", "$": "cyMarble"}
AMBROSIA_AT = (11, 15)
AMBROSIA_FOOT = [(dx, dy) for dy in range(-4, 0) for dx in range(-2, 3)] + [(-1, 0), (1, 0)]
SHRINE_AT = (1, 9)
COURTYARD = {
    "rows": [
        "WKNKNKNKNK__KNKNKNKNKNKW",
        "Wknknknknk__knknknknknkW",
        "W______________________W",
        "W___I_~~~~~~~~~~~_I____W",
        "Wbb_i_~~~~~~~~~~~_i_bb_W",
        "Wbb___~~~~~~~~~~~___bb_W",
        "Wbb_I_~~~~~~~~~~~_I_bb_W",
        "W___i_~~~-----~~~_i____W",
        "W______________________W",
        "W$_____________________Q",
        "W______________________q",
        "W.hhhhhh.#####.hhhhhh..W",
        "W.h.BB.h.#####.h.BB.h..W",
        "W.h.BB.h.%%%%%zh.BB.h..W",
        "W.h....hz%%%%%zh....h..W",
        "W.hh..hhzz%%%zzhh..hh..W",
        "W.......zzzzzzzz.......W",
        "W.bbb.....zzzzz...bbb..W",
        "W.bbb.............bbb..W",
        "WWWWWWWWWWWWWWWWWWWWWWWW",
    ],
    "joins": [
        {"to": "lily-left-outside", "kind": "the opening in the colonnade, north through the hedge gap (Left "
                                            "Outside's 10-11,19)",
         "at": {"x": 10, "y": 0, "w": 2, "h": 1}, "arrive": {"x": 10, "y": 1, "facing": "down"}},
        {"to": "lily-inside-manor", "kind": "the door in the manor's wall (Inside Manor's west wall, 0,9-10)",
         "at": {"x": 23, "y": 9, "w": 1, "h": 2}, "arrive": {"x": 22, "y": 9, "facing": "left"}},
    ],
    "entities": [
        {"id": "ambrosia", "kind": "object", "art": "ambrosia", "at": {"x": AMBROSIA_AT[0], "y": AMBROSIA_AT[1]},
         "footprint": [{"dx": dx, "dy": dy} for (dx, dy) in AMBROSIA_FOOT],
         "source": "tools/art-map/obj_ambrosia.py, pass 2, 4 x 5 squares (D-444, D-446)"},
        {"id": "sehanine-shrine", "kind": "object", "art": "sehanine-shrine", "at": {"x": SHRINE_AT[0],
                                                                                    "y": SHRINE_AT[1]},
         "source": "tools/art-map/obj_sehanine_shrine.py, version A, the moon altar (D-445); the Lily's save shrine "
                   "(D-411)"},
    ],
}


def cy_grid():
    rows = COURTYARD["rows"]
    assert len(rows) == 20 and all(len(r) == 24 for r in rows), [len(r) for r in rows]
    g = [[CY_LEGEND[ch] for ch in r] for r in rows]
    solid = {(AMBROSIA_AT[0] + dx, AMBROSIA_AT[1] + dy) for (dx, dy) in AMBROSIA_FOOT} | {AMBROSIA_AT, SHRINE_AT}
    marked = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch in "#$%"}
    assert marked == solid, (sorted(marked - solid), sorted(solid - marked))
    return g, solid


def cy_render(kit, g, frame=0):
    im = K.render(kit, g, CY_ANIM, frame)
    K.place_object(im, K.sehanine_shrine(), *SHRINE_AT)
    K.place_object(im, K.ambrosia(), *AMBROSIA_AT)
    return im


def cy_checks(g, solid, S_c, S_, cells):
    ents = {e["id"]: e for e in terrain_entries(S_, cells)}
    ents.update({e["id"]: e for e in cy_terrain_entries(S_c)})
    used = []
    for row in g:
        for t in row:
            if cy_terrain_id(t) not in used:
                used.append(cy_terrain_id(t))
    extra = [ents[u] for u in used] + [{"id": "_object", "kind": "blocked"}]
    tg = [[("_object" if (x, y) in solid else cy_terrain_id(t)) for x, t in enumerate(row)] for y, row in enumerate(g)]
    a = COURTYARD["joins"][0]["arrive"]
    lines, seen = K.walk_check(tg, extra, "Courtyard", start=(a["x"], a["y"]))
    lines[0] += " (with Ambrosia and the shrine standing: %d squares solid)" % len(solid)
    for move in ("armored", "flying"):
        more, _ = K.walk_check(tg, extra, "", move=move, start=(a["x"], a["y"]))
        lines.append("  " + more[1].strip().replace("on foot", "for %s units" % move))
    terr, _ = K.terrain_defs(extra)
    for cover in ("stone", "plants"):
        rough = [(x, y) for y in range(20) for x in range(24) if terr[tg[y][x]]["kind"] == "rough" and
                 terr[tg[y][x]].get("cover") == cover]
        if rough:
            lines.append("  rough, %s cover: %d squares: %s" % (cover, len(rough), " ".join("%d,%d" % p for p in rough)))
    water = [(x, y) for y in range(20) for x in range(24) if terr[tg[y][x]]["kind"] == "water"]
    lines.append("  water (the spring): %d squares; a flyer crosses it, no one on foot stands in it" % len(water))
    b = COURTYARD["joins"][1]["arrive"]
    n = K.steps_between(tg, extra, (a["x"], a["y"]), (b["x"], b["y"]))
    lines.append("  from Left Outside's arrival (%d,%d) to Inside Manor's (%d,%d): %d squares on foot" %
                 (a["x"], a["y"], b["x"], b["y"], n))
    for j in COURTYARD["joins"]:
        r = j["at"]
        cs = [(r["x"] + i, r["y"] + k) for i in range(r["w"]) for k in range(r["h"])]
        lines.append("  the join to %s (%s): %s" % (j["to"], " ".join("%d,%d" % c for c in cs),
                                                    "walkable, joined to the courtyard" if all(c in seen for c in cs)
                                                    else "! not joined"))
    # hides-hero, as campaign/checks.ts has it: no art taller than its square over a square the party can stand on
    for (nm, at, im) in (("Ambrosia", AMBROSIA_AT, K.ambrosia()), ("the shrine", SHRINE_AT, K.sehanine_shrine())):
        left = (at[0] * N + N // 2 - im.width // 2) // N
        right = -(-(at[0] * N + N // 2 + im.width // 2) // N) - 1
        top = ((at[1] + 1) * N - im.height) // N
        bad = [(x, y) for y in range(top, at[1]) for x in range(left, right + 1) if (x, y) not in solid]
        lines.append("  %s's art (%dx%d) stands over squares %d-%d, %d-%d: %s" %
                     (nm, im.width, im.height, left, right, top, at[1],
                      "every square it draws over is blocked (it can't hide the hero)" if not bad else
                      "! it draws over walkable squares: " + " ".join("%d,%d" % c for c in bad)))
    clones = K.clone_check(extra[:-1])
    lines.append("  every new piece is a copy of a Chapter 1 terrain (its kind and cover): %d entries" % len(clones))
    return lines, extra, tg


def cy_write_map(g, extra):
    rows, legend = cy_encode(g)
    d = {"id": "lily-courtyard",
         "status": "DRAFT, not loaded by the game: the map, its joins and arrival squares, and the two standing "
                   "objects (Ambrosia, Sehanine's shrine) with the squares they block; no NPCs, no fight starts. "
                   "tools/art-tiles/ch3_lily.py writes it",
         "size": [24, 20], "legend": legend, "newTerrain": [e for e in extra if e["id"] != "_object"],
         "newTiles": ["drafts/ch3/lily/courtyard/", "drafts/ch3/lily/outdoor/"],
         "animate": {cy_terrain_id(k): [k, v] for k, v in CY_ANIM.items()}, "rows": rows,
         "joins": COURTYARD["joins"], "entities": COURTYARD["entities"]}
    out = os.path.join(OUT, "courtyard.json")
    with open(out, "w") as f:
        f.write("{\n")
        keys = list(d)
        for i, k in enumerate(keys):
            v = d[k]
            sep = "," if i < len(keys) - 1 else ""
            if k in ("rows", "newTerrain", "joins", "entities"):
                f.write(' %s: [\n%s\n ]%s\n' % (json.dumps(k), ",\n".join("  " + json.dumps(x, ensure_ascii=False)
                                                                          for x in v), sep))
            else:
                f.write(' %s: %s%s\n' % (json.dumps(k), json.dumps(v, ensure_ascii=False), sep))
        f.write("}\n")
    json.load(open(out))
    return out


def cy_encode(g):
    """Rows and a legend (char -> terrain id), from the hand rows' own characters."""
    tg = [[cy_terrain_id(t) for t in row] for row in g]
    pref = {}
    for ch, tid in CY_LEGEND.items():
        if ch not in "#$%":
            pref.setdefault(cy_terrain_id(tid), ch)
    inv = pref
    return ["".join(inv[t] for t in row) for row in tg], {v: k for k, v in inv.items() if any(k in r for r in tg)}


def cy_tiles_sheet(kit, S_c, g):
    lyra, syl, sol = K.cast("lyra"), K.cast("sylvarie"), K.cast("solara")
    groups = [
        ("The manor's walls round the courtyard: the wall top, cream, its coping trimmed in teal where it meets the "
         "courtyard; the door through to Inside Manor (two squares, a teal runner)",
         [(t, t) for t in ("mnTop", "mnDoorN", "mnDoorS")]),
        ("The white colonnade along the north side: a column and the span between columns, upper over lower (the "
         "hedge beyond shows between them)", [(t, t) for t in ("cyColHi", "cySpanHi", "cyColLo", "cySpanLo")]),
        ("Cyrena's spring: white marble, a free-standing column (upper, lower), the turquoise pool (frames 0 and 1, "
         "the steam rising), the steps down into it",
         [(t, t) for t in ("cyMarble", "cyColumnHi", "cyColumnLo", "cyPool0", "cyPool1", "cySteps")]),
        ("Ambrosia's garden: the lawn in his shade, his golden leaves fallen on it (the beds, low hedges and lawn "
         "are the yards' own tiles)", [("cyShade", "cyShade")]),
    ]
    spring = [row[0:24] for row in g[0:11]]
    garden = [row[0:24] for row in g[9:20]]
    assemblies = [
        ("The spring (the courtyard's north half): the colonnade with its opening to Left Outside, the marble "
         "promenade, the pool with its steps and four columns, rose beds either side; frames 0 and 1. Lyra at the "
         "steps, Sylvarie on the promenade.", spring,
         [(lyra["up_a"], 11, 8), (syl["down_a"], 7, 2)], CY_ANIM),
        ("Ambrosia's garden (the south half): the cross walk from the manor's door (east) to Sehanine's shrine "
         "(west), the hedged parterres with their gold beds, Ambrosia at the heart with his shade, the open lawn "
         "before him, rose beds in the corners. Lyra on the lawn before him, Solara on the walk.", garden,
         [(K.sehanine_shrine(), SHRINE_AT[0], SHRINE_AT[1] - 9), (K.ambrosia(), AMBROSIA_AT[0], AMBROSIA_AT[1] - 9),
          (lyra["up_a"], 11, 8), (sol["down_a"], 16, 1)], None),
    ]
    cols = max(K.stats(v)[0] for d in S_c.values() for v in d["variants"])
    notes = [
        "Drafts in tools/art-tiles/drafts/ch3/lily/courtyard/ (%d tiles); the terrain each would take is in its "
        "_terrain.json, every one a copy of a Chapter 1 terrain: the manor's wall, the colonnade and the columns as "
        "wall, marble and the door as floor, the pool as the spring (water, animated, two frames), its steps as "
        "steps (rough, stone cover), the shade as grass." % len(S_c),
        "Colours per tile: at most %d (the limit is 15). New keys in ch3_kit.py: the spring's four turquoises and "
        "the two shaded lawn stripes." % cols,
        "The manor's wall top is drawn for Inside Manor too (its indoor tiles come next and add the walls' faces). "
        "The courtyard's walls run north to south, or have the courtyard to their north, so only their tops show "
        "(3/4 view); the east wall's end face shows north of the door.",
        "Ambrosia and the shrine are their own objects (tools/art-map), placed on the map, never redrawn here.",
    ]
    guesses = [
        "The pool sunk in white marble with a teal mosaic band on its inner face; its water calm in the house's own "
        "style (short ripples). Pass 2 (sent back: the steam read as dots): the steam as soft pale wisps, each "
        "leaving the surface in a smear and curling up thin, leaning east and fading; in frame 1 each has lifted "
        "and drifted on.",
        "The marble cool white, one slab a square with a small teal diamond where four meet (a bathhouse floor), so "
        "the manor's teal and cream read against it; the temple's stone is warm, the manor's cool.",
        "The colonnade's columns plain and fluted with a simple capital, its beam carrying a teal band; the yards' "
        "hedge shows between the columns.",
        "The door into Inside Manor two squares wide, a teal runner on its marble (D-419's teal rugs).",
    ]
    path_ = os.path.join(K.SNAPS, "lily-courtyard-tiles-pass%d.png" % CY_TILES_PASS)
    return K.tiles_sheet(path_, "Chapter 3, the Restful Lily: the Courtyard's tiles, pass %d (DRAFT, not wired)" %
                         CY_TILES_PASS,
                         ["D-420: an open-air courtyard closed in by the manor's walls and a white colonnade. Cyrena's "
                          "spring: turquoise water, rising steam, white marble steps down into it, columns around it. "
                          "Ambrosia's garden: lush lawn, flower beds, trimmed hedges, an open patch of lawn for the "
                          "sun salutation, Ambrosia at its heart (4 x 5, D-444), his canopy shading the lawn. Every "
                          "tile at 3x with its 1x beside it; then the pieces together, with the cast."],
                         kit, groups, assemblies, notes, guesses, width=1900)


def do_courtyard():
    kit, S_, cells, S_c = cy_kit()
    g, solid = cy_grid()
    lines, extra, tg = cy_checks(g, solid, S_c, S_, cells)
    print("\n".join(lines))
    print("wrote", cy_write_map(g, extra))
    lyra, syl, sol = K.cast("lyra"), K.cast("sylvarie"), K.cast("solara")
    base = cy_render(kit, g)
    people = [(lyra["down_a"], 5, 8), (syl["up_a"], 6, 13), (sol["down_a"], 9, 5)]
    marks = []
    for j in COURTYARD["joins"]:
        r = j["at"]
        marks.append((r["x"], r["y"], r["w"], r["h"], "", (120, 220, 255)))
        a = j["arrive"]
        marks.append((a["x"], a["y"], 1, 1, "A", (250, 226, 130)))
    for (x, y) in sorted(solid):
        marks.append((x, y, 1, 1, "x", (255, 150, 120)))
    crop = K.lineup_on(base, 3, 6, 14, 12, people)
    rows, legend = cy_encode(g)
    key = ["Blue outline: a join to the next map (its squares are walkable; walking onto them takes the party on).",
           "A (gold): the arrival square when the party comes in by that join.",
           "x (red): a square blocked by a standing object: Ambrosia (at 11,15, his art 4 x 5) and Sehanine's shrine "
           "(1,9). Their terrain underneath is the lawn's shade and marble.",
           "Legend (the draft's own characters; terrain ids are the tile ids): " +
           ", ".join("%s %s" % (k, v) for k, v in legend.items())]
    notes = [
        "The Courtyard (D-405, D-420): the square's south-west map. The manor's walls close it in on the west, south "
        "and east (the east wall's door at 23,9-10 is the way into Inside Manor); the white colonnade runs along the "
        "north, its opening at 10-11 the path from Left Outside's hedge gap.",
        "Cyrena's spring fills the north half, as the user's sketch has it: a turquoise pool (11 x 5) sunk in white "
        "marble, its steps down from the south, four columns round it, rose beds in marble at either side, the "
        "promenade along the colonnade.",
        "Ambrosia's garden fills the south half: the cross walk from the manor's door, two hedged parterres with gold "
        "beds, Ambrosia at the heart (11,15) with his shade, the open lawn before him for the sun salutation, rose "
        "beds in the corners.",
        "For a fight: the walks and the lawn are open; the pool is water (a flyer crosses it); its steps and the low "
        "hedges are rough with cover; Ambrosia, the columns and the colonnade block.",
        "Ambrosia is 4 squares wide and the game anchors an object at its square's middle, so he overhangs half a "
        "square either side: his art covers x 9.5-13.5. He's placed at 11,15 and blocks every square his art "
        "draws over (x 9-13 above his bottom row, the trunk's three squares on it), as the hides-hero check needs.",
    ]
    guesses = [
        "Sehanine's shrine (D-440: in the Courtyard; where it stands is the plan's blank): at the west end of the "
        "cross walk, facing the manor's door down the walk, so it's the first thing seen coming in from the manor.",
        "The spring north and the garden south, as the user's sketch has them; Ambrosia centred in the garden with "
        "the sun-salutation lawn before him (south).",
        "The garden's dressing uses only what D-420 names (lawn, flower beds, trimmed hedges): no topiary, "
        "fountains, statues or benches.",
        "The pool as water, as the Chapter 1 spring is (no one wades in it); its steps rough.",
        "The colonnade two squares deep and blocked; its opening is the only way north.",
    ]
    title = "Chapter 3, the Restful Lily, the Courtyard, pass %d (DRAFT, not wired): 24 x 20" % CY_PASS
    path_ = os.path.join(K.SNAPS, "lily-courtyard-pass%d.png" % CY_PASS)
    sub = ["Left: the map at 2x. Right: the same with its columns and rows from 0, its joins, arrival squares and the "
           "squares the objects block. Below: 1x; the cast standing on it for scale (not where anyone stands: NPC "
           "places and fight starts are not drawn); frame 1 at 1x (the spring's steam)."]
    print("wrote", K.map_sheet(path_, title, sub, base, 24, 20, marks, key,
                               (crop, "The cast on the map, 3x, for scale only"), notes, guesses, lines,
                               extra=[(cy_render(kit, g, 1), "1x, frame 1 (the spring's second frame)")]))


def do_courtyard_tiles():
    kit, S_, cells, S_c = cy_kit()
    for tid, d in S_c.items():
        K.tile_json(tid, d, SOURCE.replace("pass %d" % PASS, "pass %d" % CY_TILES_PASS).replace("D-418", "D-420"))
    print("wrote", K.write_tiles(S_c, os.path.join("lily", "courtyard"),
                                 SOURCE.replace("pass %d" % PASS, "pass %d" % CY_TILES_PASS).replace("D-418", "D-420")),
          "(%d tiles)" % len(S_c))
    print("wrote", cy_write_terrain(S_c))
    worst = max((K.stats(v)[0], tid) for tid, d in S_c.items() for v in d["variants"])
    print("most colours in a tile:", worst)
    g, _ = cy_grid()
    print("wrote", cy_tiles_sheet(kit, S_c, g))


if __name__ == "__main__":
    what = sys.argv[1] if sys.argv[1:] else "tiles"
    kit, S_, cells = kit_all()
    if what == "tiles":
        for tid, d in S_.items():
            K.tile_json(tid, d, SOURCE)
        print("wrote", K.write_tiles(S_, os.path.join("lily", "outdoor"), SOURCE), "(%d tiles)" % len(S_))
        print("wrote", write_terrain(S_, cells))
        worst = max((K.stats(v)[0], tid) for tid, d in S_.items() for v in d["variants"])
        print("most colours in a tile:", worst)
        print("wrote", tiles_sheet(kit, S_, cells))
    elif what == "left":
        do_left()
    elif what == "right":
        do_right()
    elif what == "courtyard-tiles":
        do_courtyard_tiles()
    elif what == "courtyard":
        do_courtyard()
