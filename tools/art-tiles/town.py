"""The town of Ishetar's tiles (Q-23): the shore, the docks, the farm, the round square, the gates and the
building materials, so the original layout (D-140 to D-142) can be rebuilt in our tileset.

    python3 -I tiles.py            # builds these with the rest (tiles.build() adds town.build())
    python3 -I tiles.py thatch 0   # prints one variant as rows

Original drawing, by the same grammar as tiles.py (planning/design/tile-grammar.md): ground in the middle
values with no ink, built surfaces as courses with bevels, lit from the upper left, at most 15 colours a tile,
variants that meet at every seam, edges as overlays keyed by the neighbour's tile id.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import N, T, rng, scatter  # noqa: E402
import tiles as tl  # noqa: E402

GRASS_ONLY = ["grass", "grassFlowers", "forest", "tree", "rock", "fence"]   # what a plaza kerb faces (not its corners)
WET = ["water0", "water1", "shallows0", "shallows1"]
DEEP = ["water0", "water1"]
PLAZA = ["plaza", "plazaNW", "plazaNE", "plazaSW", "plazaSE"]
KERB_ON = GRASS_ONLY + ["path", "sand", "soil", "wheat", "crops", "holy", "rubble"]
RAMPARTY = ["rampart", "gateArch", "doorRampart"]


# ---------------------------------------------------------------- shore

def sand(seed, shells=2):
    """Pale beach sand: about 88% base, grains, two or three lit pebbles, a shell or two."""
    r = rng(seed)
    t = T("l")
    for _ in range(24):
        x, y = r.randrange(N), r.randrange(N)
        t.set(x, y, r.choice("kkkkmm"))
    for (x, y) in scatter(r, 3, 2, 2, 7):
        t.stamp(r.choice([["mk", "kj"], ["m", "j"], ["mk"]]), x, y)
    for (x, y) in scatter(r, shells, 2, 2, 9, margin=1):
        t.stamp(r.choice([["Sx", "xv"], [".S", "Sv"]]), x, y)
    return t


def wet_sand(side):
    """On sand where water lies: a darker damp band, 2-3 px, ragged."""
    return tl.side_rows(side, lambda i: ["j", "k", "k" if i % 3 else "l"][: 3 if i % 4 else 2])


def shallows(frame, seed):
    """Lighter, sun-shot water over sand: the sea's edge. Frame 1 slides the ripples, as water() does."""
    r = rng(seed)
    t = T("G")
    for _ in range(20):
        x, y = r.randrange(N), r.randrange(N)
        t.set(x, y, "F")
    pts = scatter(r, 6, 6, 2, 6, margin=1)
    for i, (x, y) in enumerate(pts):
        ln = r.randint(3, 5)
        d = 1 if i % 2 == 0 else -1
        sx = max(1, min(N - 1 - ln, x + (d if frame else 0)))
        for dx in range(ln):
            t.set(sx + dx, y, "H")
            t.set(sx + dx, y + 1, "F")
        t.set(sx + (ln - 1 if frame else 0), y, "I")
    for (x, y) in scatter(r, 2, 1, 1, 7, taken=[(x + 3, y + 1) for x, y in pts]):
        t.set(x, y, "I" if frame == (x % 2) else "H")
    return t


def foam(side, frame):
    """Shallows meeting land: a lace of foam that shifts a pixel between frames."""
    def f(i):
        j = i + frame
        return ["I" if j % 5 != 2 else "H", "I" if j % 3 == 0 else "H", "H" if j % 4 == 1 else "."]
    return tl.side_rows(side, f)


def deep_blend(side):
    """Shallows meeting the deep sea: the deep blue dithers in, so the two read as one sea."""
    return tl.side_rows(side, lambda i: ["F", "F" if i % 2 else "G", "F" if i % 4 == 0 else "."])


# ---------------------------------------------------------------- docks

def dock(seed):
    """Boards 4 px wide running north-south (the pier runs east-west into the sea); staggered butt joints, nails."""
    r = rng(seed)
    t = T("N")
    for x in range(N):
        b = x % 4
        for y in range(N):
            t.set(x, y, "O" if b == 0 else ("L" if b == 3 else "N"))
    for k in range(6):
        jy = (k * 7 + 3 + seed) % 20 + 2
        for dx in range(4):
            t.set(k * 4 + dx, jy, "J")
        t.set(k * 4 + 1, jy + 1, "M")
        for _ in range(2):  # grain
            gx, gy = k * 4 + r.choice((1, 2)), r.randrange(N)
            for dy in range(r.randint(2, 4)):
                if t.get(gx, gy + dy) == "N":
                    t.set(gx, gy + dy, "M")
    return t


def dock_face():
    """South side over water: the deck's front beam, the shadow under it and the piles going into the water."""
    def f(i):
        p = i % 12
        if p in (2, 3, 4, 5):
            post = {2: "M", 3: "L", 4: "L", 5: "J"}[p]
            return [post, post, post, "J", "L", "M"]
        return ["F" if i % 5 else "G", "E", "D", "J", "L", "M"]
    return tl.side_rows("s", f)


def dock_edge(side):
    if side == "n":
        return tl.side_rows("n", lambda i: ["J", "O"])
    if side == "w":
        return tl.side_rows("w", lambda i: ["J", "M", "O" if i % 6 == 2 else "N"])
    return tl.side_rows("e", lambda i: ["J", "L"])


# ---------------------------------------------------------------- the farm

def soil(seed):
    """Ploughed earth: furrows 4 px apart (lit ridge, body, shade, the furrow's dark), with clods."""
    r = rng(seed)
    t = T("i")
    for y in range(N):
        c = "kjih"[y % 4]
        for x in range(N):
            t.set(x, y, c)
    for _ in range(22):
        x, y = r.randrange(N), r.randrange(N)
        if y % 4 in (1, 2):
            t.set(x, y, r.choice("kjjh"))
    for _ in range(5):  # breaks in the furrow line
        x, y = r.randrange(N), r.randrange(6) * 4 + 3
        t.set(x, y, "i")
    return t


def wheat(seed):
    """Ripe grain in rows 6 px apart: bright heads over gold stalks, a dark gap of earth between rows."""
    r = rng(seed)
    t = T("Q")
    for y0 in range(0, N, 6):
        for x in range(N):
            h = r.choice((0, 0, 1))
            col = ["P" if (x + y0) % 2 == 0 else "Q", "Q" if x % 3 else "P", "Q" if x % 4 else "R", "R" if x % 2 else "Q", "R", "i"]
            if h:
                col = ["Q"] + col[:5]
            if x % 5 == 2:
                col[5] = "L"
            for dy, c in enumerate(col):
                t.set(x, y0 + dy, c)
        for x in range(0, N, 3):  # a few bent heads catch the light
            if r.random() < 0.35:
                t.set(x + r.choice((0, 1)), y0, "S")
    return t


CABBAGE = [".ed.", "efdd", "eddc", ".cc."]


def crops(seed):
    """Leafy greens in rows 8 px apart on dark tilled earth (odd rows offset half a plant)."""
    r = rng(seed)
    t = soil(seed + 300)
    for x in range(N):
        for y in range(N):
            if t.get(x, y) == "k":
                t.set(x, y, "j")
    for ri, y0 in enumerate((1, 9, 17)):
        off = 0 if ri % 2 == 0 else 3
        for j in range(4):
            x0 = off + j * 6
            t.stamp(CABBAGE, x0, y0, wrap=True)
            t.set(x0 + 1, y0 + 4, "h", wrap=True)
            t.set(x0 + 2, y0 + 4, "h", wrap=True)
            if r.random() < 0.5:
                t.set(x0 + 1, y0 + 1, "g", wrap=True)
            if r.random() < 0.3:
                t.set(x0 + 2, y0 + 2, "c", wrap=True)
    return t


FENCE_POST = [
    ".JJ.",
    "JONJ",
    "JNMJ",
    "JNLJ",
    "JNLJ",
    "JNLJ",
    "JNLJ",
    "JNLJ",
    "JMLJ",
    "JJJJ",
]


def fence(seed):
    """Grass with one squat post at the centre; rails reach toward any fence neighbour (the edges)."""
    t = tl.grass(seed, tufts=4, specks=7, glints=1)
    for y in range(9, 18):
        t.set(14, y, "b")
    for x in range(11, 15):
        t.set(x, 17, "b")
    t.stamp(FENCE_POST, 10, 7)
    return t


def fence_rail(side):
    t = T(".")
    if side in ("e", "w"):
        xs = range(14, N) if side == "e" else range(0, 10)
        for x in xs:
            for (y, c) in ((8, "J"), (9, "N"), (10, "L"), (11, "J"), (13, "J"), (14, "N"), (15, "L"), (16, "J")):
                t.set(x, y, c)
            t.set(x, 12, "b")
            t.set(x, 17, "b")
    else:
        ys = range(0, 7) if side == "n" else range(17, N)
        for y in ys:
            for (x, c) in ((10, "J"), (11, "N"), (12, "L"), (13, "J")):
                t.set(x, y, c)
            t.set(14, y, "b")
    return t


# ---------------------------------------------------------------- the round square

R_OUT, R_KERB = 60.0, 55.5          # the square is 5x5 tiles: a circle of radius 60 px about its centre (60, 60)
GRASS_UNDER = None


def _grass_px():
    global GRASS_UNDER
    if GRASS_UNDER is None:
        GRASS_UNDER = [tl.grass(1), tl.grass(2)]
    return GRASS_UNDER


def kerb_key(px, py, d):
    """A ring of dressed kerb stones about 5 px wide, joints every ~6 px of arc, lit on the outer rim."""
    ang = math.atan2(py - 60, px - 60)
    arc = (ang + math.pi) * R_OUT
    depth = R_OUT - d
    if arc % 7 < 1.0 and depth > 1:
        return "o"
    if depth < 1:
        return "o"
    if depth < 2:
        return "s" if (py < 60 or px < 60) else "r"
    if depth < 3.5:
        return "r" if (py < 60 or px < 60) else "q"
    return "p"


def plaza_piece(bx, by, grass_i=0, inside="."):
    """The pixels of block (bx, by) of the 5x5 square: grass outside the circle, the kerb on it, `inside` within."""
    g = _grass_px()[grass_i]
    t = T(".")
    for y in range(N):
        for x in range(N):
            px, py = bx * N + x + 0.5, by * N + y + 0.5
            d = math.hypot(px - 60, py - 60)
            if d > R_OUT:
                t.set(x, y, g.get(x, y))
            elif d > R_KERB:
                t.set(x, y, kerb_key(px, py, d))
            elif inside != ".":
                t.set(x, y, inside.get(x, y))
    return t


def plaza_corner(bx, by, gi):
    return plaza_piece(bx, by, gi, inside=tl.cobble(111))


def straight_kerb(side):
    """A plaza tile facing grass or earth: the kerb ring's straight run (it matches the circle's flat top)."""
    def f(i):
        return ["o", "s" if i % 7 else "o", "r" if i % 7 else "o", "q", "p"]
    return tl.side_rows(side, f)


# ---------------------------------------------------------------- the town wall and its gates

def rampart(seed, moss=False):
    """Grey fieldstone, cooler than the houses' limestone: courses 6 high, blocks 8 wide, joints offset 4."""
    r = rng(seed)
    t = T("p")
    for ci in range(4):
        y0 = ci * 6
        off = 0 if ci % 2 == 0 else 4
        for j in range(3):
            x0 = off + j * 8
            tone = r.choice("pppqo")
            lit = "r" if tone in "pq" else "q"
            shd = "o" if tone in "pq" else "n"
            for dy in range(6):
                for dx in range(8):
                    if dy == 5 or dx == 7:
                        c = "n"
                    elif dy == 0 or dx == 0:
                        c = lit
                    elif dy == 4 or dx == 6:
                        c = shd
                    else:
                        c = tone
                    t.set(x0 + dx, y0 + dy, c, wrap=True)
            if r.random() < 0.5:
                t.set(x0 + r.randint(2, 5), y0 + r.randint(1, 3), shd, wrap=True)
    if moss:
        for x in range(N):
            if r.random() < 0.4:
                t.set(x, 23 - (1 if r.random() < 0.3 else 0), r.choice("cdb"))
    return t


def battlement():
    """The wall's top where open ground lies north: merlons 5 px with 3 px crenels, a dark walk line under them."""
    def f(i):
        if i % 8 < 5:
            return ["n", "s" if i % 8 == 0 else "r", "r" if i % 8 < 2 else "q", "q", "o", "n"]
        return ["n", "o", "o", "n", "o", "n"]
    return tl.side_rows("n", f)


def rampart_side(side):
    return tl.side_rows(side, lambda i: ["n", "q"] if side == "w" else ["n", "o"])


def arrow_slit():
    t = T(".")
    for y in range(7, 17):
        t.set(11, y, "U"); t.set(12, y, "n")
        t.set(10, y, "r"); t.set(13, y, "o")
    for x in range(10, 14):
        t.set(x, 6, "r"); t.set(x, 17, "o")
    t.set(11, 6, "s")
    return t


def gate_arch():
    """The gate through the town wall, face on: a tall round arch of lit voussoirs with a keystone, the raised
    portcullis's iron grille and spikes in the crown, the dark passage framing daylight on the road beyond, and
    the cobbled threshold you walk over. The battlements stop at its shoulders (gate_cap)."""
    t = rampart(171)
    cx, cy, ra, rr = 11.5, 9.0, 7.6, 10.2
    for y in range(N):
        for x in range(N):
            px, py = x + 0.5, y + 0.5
            if py <= cy:
                d = math.hypot(px - cx, py - cy)
                inside, ring = d <= ra, ra < d <= rr
            else:
                d = 0
                inside, ring = 4 <= x <= 19, x in (1, 2, 3, 20, 21, 22)
            if inside:
                if y >= 20:  # the threshold: big lit setts
                    c = "q" if (x + (y % 2) * 2) % 4 else "o"
                    if y == 20:
                        c = "n"
                    elif (x + y) % 5 == 0 and c == "q":
                        c = "r"
                elif 8 <= x <= 15 and 10 <= y:  # daylight on the road beyond the passage
                    c = "l" if 10 <= x <= 13 and y < 17 else "k"
                    if y == 10:
                        c = "j"
                    elif (x * 7 + y * 3) % 11 == 0:
                        c = "j"
                elif y >= 16:
                    c = "o" if x in (6, 7, 16, 17) else "n"
                else:
                    c = "U"
                    if x in (4, 19) or (x in (5, 18) and y > 6):
                        c = "n"
                t.set(x, y, c)
            elif ring:
                if py <= cy:
                    a = math.degrees(math.atan2(py - cy, px - cx)) + 180  # 0..180 over the top, left to right
                    joint = (a % 20) < 3.2
                    if joint:
                        c = "n"
                    elif d > rr - 0.9:
                        c = "o"
                    elif d < ra + 1.0:
                        c = "x" if a < 100 else "q"
                    else:
                        c = "s" if a < 100 else "r"
                else:
                    c = {1: "o", 2: "s", 3: "r", 20: "q", 21: "p", 22: "o"}[x]
                    if y % 5 == 4:
                        c = "n" if x in (2, 3, 20, 21) else c
                t.set(x, y, c)
    # the raised portcullis: an iron grille in the crown, its spiked bottom rail just showing
    for y in range(2, 8):
        for x in range(6, 18):
            if t.get(x, y) == "U" and (x % 2 == 0 or y in (3, 6)):
                t.set(x, y, "o" if y != 6 else "p")
    for x in range(6, 18, 2):
        t.set(x, 7, "q")
        t.set(x, 8, "o")
    for (x, y, c) in ((10, 0, "n"), (11, 0, "S"), (12, 0, "x"), (13, 0, "n"), (11, 1, "x"), (12, 1, "r"), (11, 2, "r"), (12, 2, "q")):
        t.set(x, y, c)  # keystone
    return t


def gate_cap():
    """The battlements for the gate tile: only at its shoulders, so the arch's crown shows."""
    full = battlement()
    t = T(".")
    for y in range(N):
        for x in list(range(0, 1)) + list(range(23, N)):
            t.set(x, y, full.get(x, y))
    return t


# ---------------------------------------------------------------- roofs (each meets the others with a visible edge)

def roof_courses(seed, ramp, tw=4, th=4, weather=0.12):
    """Tiles in courses th high, each tw wide, offset half a tile per course; lit at the top-left."""
    dark, shd, body, lit, hi = ramp
    r = rng(seed)
    t = T(body)
    for ci in range(N // th):
        y0 = ci * th
        off = 0 if ci % 2 == 0 else tw // 2
        for j in range(N // tw):
            x0 = off + j * tw
            w = r.random() < weather
            b = shd if w else body
            for dy in range(th):
                for dx in range(tw):
                    if dy == th - 1:
                        c = dark if dx in (0, tw - 1) else shd
                    elif dx == tw - 1:
                        c = shd
                    elif dy == 0 and dx <= 1:
                        c = hi if (dx == 0 and not w) else lit
                    elif dx == 0:
                        c = lit if not w else body
                    else:
                        c = b
                    t.set(x0 + dx, y0 + dy, c, wrap=True)
    return t


def thatch(seed):
    """Weathered straw in thick layers 6 high: combed strands (lit, mid, shade), each layer's lower lip rounded over
    a deep shadow, a few loose straws. No tile grid. Kept browner than the wheat so a roof never reads as a field."""
    r = rng(seed)
    t = T("N")
    for y0 in range(0, N, 6):
        for x in range(N):
            lip = 4 if (x * 5 + y0) % 7 else 5
            for dy in range(6):
                if dy >= lip:
                    c = "L" if dy == 5 else "M"
                elif dy == lip - 1:
                    c = "N" if x % 2 else "M"
                elif (x * 3 + dy) % 4 == 0:
                    c = "O"
                elif (x + dy) % 4 == 2:
                    c = "M"
                else:
                    c = "N"
                t.set(x, y0 + dy, c)
        for _ in range(3):
            t.set(r.randrange(N), y0 + r.randint(0, 2), r.choice("OOQ"))
    return t


def slate(seed):
    """Blue slates, 6 wide and 4 high in courses offset 3, lit on the top-left; a few darker weathered ones."""
    return roof_courses(seed, ("K", "V", "Y", "Z", "Z"), tw=6, th=4, weather=0.15)


def shingle(seed):
    """Dark wooden shingles: courses 4 high, each a lit butt edge over split boards 3 px wide with dark gaps,
    and the shadow of the course above; boards staggered course to course."""
    r = rng(seed)
    t = T("L")
    for ci in range(6):
        y0 = ci * 4
        off = (ci * 2) % 3
        for x in range(N):
            k = (x + off) % 3
            for dy in range(4):
                if dy == 0:
                    c = "J"                     # shadow under the course above
                elif dy == 1:
                    c = "N" if k == 0 else "M"  # the lit butt end
                else:
                    c = "J" if k == 2 else ("M" if k == 0 else "L")
                t.set(x, y0 + dy, c)
        for _ in range(3):  # a split or a pale board
            x = r.randrange(N)
            t.set(x, y0 + 2, r.choice("JN"))
            t.set(x, y0 + 3, r.choice("JM"))
    return t


def roof_holy(seed):
    """Pelor's shrine: pale stone tiles cut as fish scales (rounded butts, offset each course) with dark gaps
    under each scale, so it reads as roof, not wall; a few gilded scales."""
    r = rng(seed)
    t = T("w")
    for ci in range(6):
        y0 = ci * 4
        off = 0 if ci % 2 == 0 else 3
        for j in range(4):
            x0 = off + j * 6
            gilt = r.random() < 0.04
            for dy in range(4):
                for dx in range(6):
                    if dy == 3:
                        c = "u" if dx in (0, 5) else "v"
                    elif dy == 2 and dx in (0, 5):
                        c = "u"
                    elif dx == 5:
                        c = "v"
                    elif dy == 0 and dx in (1, 2):
                        c = "S"
                    elif dx == 0 or dy == 0:
                        c = "x"
                    else:
                        c = "w"
                    if gilt and c in ("w", "x"):
                        c = "P" if c == "x" else "Q"
                    t.set(x0 + dx, y0 + dy, c, wrap=True)
    return t


ROOF_EDGE_KEYS = {
    # id: (ridge n, eave s, verge w, verge e) as functions of i
    "thatch": (lambda i: ["L", "O" if i % 3 else "Q", "Q" if i % 2 else "N", "M", "L"], lambda i: ["#" if i % 3 else ".", "J" if i % 3 else "#", "L" if i % 2 else "M", "M" if i % 4 == 1 else "."],
               lambda i: ["J", "O"], lambda i: ["J", "L"]),
    "slate": (lambda i: ["K", "Z" if i % 4 == 1 else "Y", "Y" if i % 4 != 3 else "V", "V", "K"], lambda i: ["#", "K", "V"],
              lambda i: ["K", "Z" if i % 4 == 0 else "Y"], lambda i: ["K", "V"]),
    "shingle": (lambda i: ["J", "O" if i % 4 == 1 else "N", "M", "L", "J"], lambda i: ["#", "J", "L"],
                lambda i: ["J", "N"], lambda i: ["J", "L"]),
    "roofHoly": (lambda i: ["R", "P" if i % 4 == 1 else "Q", "Q", "R", "u"], lambda i: ["#", "R", "Q" if i % 6 else "P"],
                 lambda i: ["R", "P" if i % 4 == 0 else "Q"], lambda i: ["R", "Q"]),
}


def roof_edges(tid):
    n, s, w, e = ROOF_EDGE_KEYS[tid]
    out = []
    for side, f in (("n", n), ("s", s), ("w", w), ("e", e)):
        out.append({"side": side, "whenNot": [tid], "rows": tl.side_rows(side, f).rows()})
    return out


# ---------------------------------------------------------------- walls

def timber(seed, brace=False, post=False):
    """Cream plaster between dark oak beams: a head beam and a sill, half posts at both sides that make one
    post where two tiles meet; variants add a brace or a middle post."""
    r = rng(seed)
    t = T("w")
    for _ in range(14):
        x, y = r.randint(2, 21), r.randint(3, 20)
        t.set(x, y, r.choice("xxv"))
    for x in range(N):
        t.set(x, 0, "M"); t.set(x, 1, "L"); t.set(x, 2, "J")
        t.set(x, 21, "M"); t.set(x, 22, "L"); t.set(x, 23, "J")
    for y in range(N):
        t.set(0, y, "L"); t.set(1, y, "J")
        t.set(22, y, "M"); t.set(23, y, "L")
    if post:
        for y in range(3, 21):
            t.set(11, y, "M"); t.set(12, y, "L"); t.set(13, y, "J")
    if brace:
        for k in range(18):
            x, y = 3 + k, 20 - k
            t.set(x, y, "L"); t.set(x + 1, y, "J"); t.set(x - 1, y, "M") if x - 1 >= 2 else None
    return t


def plank(seed, moss=False):
    """Weathered grey-brown boards 4 px wide, upright; butt joints staggered, knots, salt-bleached streaks."""
    r = rng(seed)
    t = T("u")
    for x in range(N):
        b = x % 4
        for y in range(N):
            t.set(x, y, "v" if b == 0 else ("t" if b == 3 else "u"))
    for k in range(6):
        jy = (k * 9 + seed) % 18 + 3
        for dx in range(3):
            t.set(k * 4 + dx, jy, "t")
            t.set(k * 4 + dx, jy + 1, "v")
        kx, ky = k * 4 + r.choice((1, 2)), r.randrange(N)
        t.set(kx, ky, "t")
        if r.random() < 0.6:
            sx, sy = k * 4 + 1, r.randrange(N - 4)
            for dy in range(r.randint(2, 4)):
                t.set(sx, sy + dy, "w")
    for x in range(N):  # a batten across the middle
        t.set(x, 11, "v"); t.set(x, 12, "t")
    if moss:
        for x in range(N):
            if r.random() < 0.45:
                t.set(x, 23, r.choice("cdb"))
    return t


def marble(seed):
    """Pelor's shrine: cream ashlar in 12 x 6 blocks with a pale pilaster in the middle of each tile."""
    r = rng(seed)
    t = T("w")
    for ci in range(4):
        y0 = ci * 6
        off = 0 if ci % 2 == 0 else 6
        for j in range(3):
            x0 = off + j * 12
            for dy in range(6):
                for dx in range(12):
                    if dy == 5 or dx == 11:
                        c = "v"
                    elif dy == 0 or dx == 0:
                        c = "x"
                    else:
                        c = "w"
                    t.set(x0 + dx, y0 + dy, c, wrap=True)
    for _ in range(6):
        x, y = r.randrange(N), r.randrange(N)
        if t.get(x, y) == "w":
            t.set(x, y, "x")
    for y in range(N):  # the pilaster
        for x, c in ((8, "u"), (9, "S"), (10, "x"), (11, "x"), (12, "w"), (13, "w"), (14, "v"), (15, "u")):
            t.set(x, y, c)
    for x in range(8, 16):  # capital and base
        t.set(x, 2, "Q" if 9 <= x <= 14 else "R"); t.set(x, 3, "R")
        t.set(x, 21, "x"); t.set(x, 22, "v")
    return t


def window_of(frame="t", lit="x", shut="M", glass=("E", "H", "G", "D"), sill="u"):
    """The house window (tiles.window) in another wall's materials."""
    e, h, g, d = glass
    rows = [
        "..ffffffff..",
        ".fLllllllLf.",
        ".fMfEEEEfMf.",
        ".fMfEHGEfMf.",
        ".fMfEGEDfMf.",
        ".fMfffffMf..",
        ".fffuuuufff.",
    ]
    t = T(".")
    m = {"f": frame, "l": lit, "M": shut, "L": "L", "E": e, "H": h, "G": g, "D": d, "u": sill}
    t.stamp(["".join(m.get(c, c) for c in row) for row in rows], 6, 7)
    return t


def oculus():
    """The shrine's round window: a gold-ringed disc of sunlit glass."""
    t = T(".")
    for y in range(N):
        for x in range(N):
            d = math.hypot(x + 0.5 - 12, y + 0.5 - 11)
            if d <= 3.2:
                t.set(x, y, "P" if (x + y) % 3 else "S")
            elif d <= 4.3:
                t.set(x, y, "Q" if x + y < 23 else "R")
            elif d <= 5.2:
                t.set(x, y, "u")
    return t


def cap_of(keys):
    """A wall's top where open ground lies north (as tiles.wall_cap, in other materials)."""
    a, b, c, d = keys
    return tl.side_rows("n", lambda i: [a, b, c, d if i % 12 else a, a])


def eave(keys=("t", "u")):
    a, b = keys
    return tl.side_rows("n", lambda i: [a, a if i % 2 else b, b if i % 2 == 0 else "."])


def wall_edges(tid, cap, eave_keys, win, under=None):
    under = under or [tid]
    return [{"side": "n", "whenNot": tl.WALLY, "rows": cap.rows()},
            {"side": "n", "when": tl.ROOFS, "rows": eave(eave_keys).rows()},
            {"side": "n", "when": tl.ROOFS, "andS": under, "rows": win.rows()}]


# ---------------------------------------------------------------- doors (one for each wall)

def plank_door(t, x0, x1, y0, keys=("J", "L", "M", "N"), bands=(), ring=(15, 14)):
    dark, sh, body, lit = keys
    for y in range(y0, N):
        for x in range(x0, x1 + 1):
            p = (x - x0) % 4
            t.set(x, y, lit if p == 0 else (sh if p == 3 else body))
        t.set(x0, y, dark); t.set(x1, y, dark)
    for x in range(x0, x1 + 1):
        t.set(x, y0, dark)
    for by in bands:
        for x in range(x0 + 1, x1):
            t.set(x, by, "o"); t.set(x, by + 1, "n")
        for x in range(x0 + 2, x1, 4):
            t.set(x, by, "r")
    rx, ry = ring
    t.set(rx, ry - 1, "P"); t.set(rx - 1, ry, "Q"); t.set(rx + 1, ry, "Q"); t.set(rx, ry + 1, "R"); t.set(rx, ry, dark)
    return t


def door_timber():
    t = timber(181)
    for y in range(3, 21):
        t.set(5, y, "J"); t.set(18, y, "J")
    t = plank_door(t, 6, 17, 5, bands=(9, 17))
    for x in range(5, 19):
        t.set(x, 4, "J"); t.set(x, 3, "L")
    for x in range(6, 18):
        t.set(x, 23, "v")
    return t


def door_plank():
    t = plank(191)
    t = plank_door(t, 6, 17, 6, keys=("J", "J", "L", "M"))
    for k in range(10):  # a Z brace
        t.set(7 + k, 19 - k, "M"); t.set(8 + k, 19 - k, "J")
    for x in range(6, 18):
        t.set(x, 5, "t"); t.set(x, 23, "U")
    return t


def door_holy():
    """Bronze-gold double doors under a round arch, studded, in the cream wall."""
    t = marble(201)
    cx, cy = 11.5, 9.5
    for y in range(3, N):
        for x in range(3, 21):
            px, py = x + 0.5, y + 0.5
            d = math.hypot(px - cx, py - cy)
            inside = (d <= 6.6) if py < cy else (5 <= x <= 18)
            frame = (d <= 8.6) if py < cy else (x in (3, 4, 19, 20))
            if inside:
                c = "R" if x in (5, 11, 12, 18) else ("P" if x in (6, 13) else "Q")
                if y in (12, 19) and x not in (11, 12):
                    c = "R"
                t.set(x, y, c)
            elif frame:
                t.set(x, y, "S" if px < cx and py < cy + 1 else ("x" if px < cx else "v"))
    for (x, y) in ((8, 15), (15, 15), (8, 21), (15, 21), (8, 8), (15, 8)):
        t.set(x, y, "S")
    t.set(11, 2, "P"); t.set(12, 2, "Q"); t.set(11, 1, "Q")  # gold keystone
    for x in range(5, 19):
        t.set(x, 23, "v")
    return t


def door_rampart():
    """A guard house door: dark oak with iron bands in a round-headed stone frame."""
    t = rampart(211)
    cx, cy = 11.5, 10.5
    for y in range(4, N):
        for x in range(4, 20):
            px, py = x + 0.5, y + 0.5
            d = math.hypot(px - cx, py - cy)
            inside = (d <= 5.6) if py < cy else (6 <= x <= 17)
            frame = (d <= 7.4) if py < cy else (x in (4, 5, 18, 19))
            if inside:
                p = (x - 6) % 4
                c = "M" if p == 0 else ("J" if p == 3 else "L")
                if y in (10, 18):
                    c = "n" if x % 4 else "q"
                t.set(x, y, c)
            elif frame:
                t.set(x, y, "r" if px < cx else "o")
    t.set(15, 14, "P"); t.set(15, 15, "R")
    return t


# ---------------------------------------------------------------- the set

def build():
    S = {}
    fringe = tl.edges_grass_fringe()
    S["sand"] = {"variants": [sand(301), sand(302), sand(303, shells=1)],
                 "edges": fringe + [{"side": s, "when": WET, "rows": wet_sand(s).rows()} for s in "nesw"],
                 "note": "pale beach sand with grains, pebbles and shells; damp where water lies, a grass lip where grass does"}
    for f in (0, 1):
        S["shallows%d" % f] = {
            "variants": [shallows(f, 311), shallows(f, 312)],
            "edges": [{"side": s, "when": DEEP, "rows": deep_blend(s).rows()} for s in "nesw"] +
                     [{"side": s, "whenNot": tl.WATERY, "rows": foam(s, f).rows()} for s in "nesw"],
            "note": "frame %d of 2: light sunlit water at the shore; foam on land, the deep blue dithering in" % f}
    S["dock"] = {"variants": [dock(321), dock(322)],
                 "edges": [{"side": "n", "when": WET, "rows": dock_edge("n").rows()},
                           {"side": "s", "when": WET, "rows": dock_face().rows()},
                           {"side": "w", "when": WET, "rows": dock_edge("w").rows()},
                           {"side": "e", "when": WET, "rows": dock_edge("e").rows()}],
                 "note": "pier boards running north-south; over water, a front beam with piles and a deck end"}
    S["soil"] = {"variants": [soil(331), soil(332)], "edges": fringe, "note": "ploughed furrows, 4 px apart"}
    S["wheat"] = {"variants": [wheat(341), wheat(342)], "edges": fringe, "note": "ripe grain in rows: bright heads, gold stalks, dark gaps"}
    S["crops"] = {"variants": [crops(351), crops(352)], "edges": fringe, "note": "rows of leafy greens on tilled earth"}
    S["fence"] = {"variants": [fence(361), fence(362)],
                  "edges": [{"side": s, "when": ["fence"], "rows": fence_rail(s).rows()} for s in "nesw"],
                  "note": "a post on grass; rails join it to each fence neighbour, so runs and corners draw themselves"}
    # the round square: plaza is cobble with a kerb; the four corner pieces carry the circle; the plaza tiles next to a
    # corner piece carry the rest of the arc (keyed on that neighbour), so a 5x5 block reads as a true circle
    arcs = [("w", "plazaNW", 1, 0), ("n", "plazaNW", 0, 1), ("e", "plazaNE", 3, 0), ("n", "plazaNE", 4, 1),
            ("w", "plazaSW", 1, 4), ("s", "plazaSW", 0, 3), ("e", "plazaSE", 3, 4), ("s", "plazaSE", 4, 3)]
    S["plaza"] = {"variants": [tl.cobble(111), tl.cobble(112), tl.cobble(113)],
                  "edges": [{"side": s, "when": KERB_ON, "rows": straight_kerb(s).rows()} for s in "nesw"] +
                           [{"side": s, "when": [c], "rows": plaza_piece(bx, by, (bx + by) % 2).rows()} for (s, c, bx, by) in arcs],
                  "note": "the square's cobbles (the same setts as cobble, so roads run in); a kerb ring where it meets ground"}
    for cid, (bx, by) in (("plazaNW", (0, 0)), ("plazaNE", (4, 0)), ("plazaSW", (0, 4)), ("plazaSE", (4, 4))):
        S[cid] = {"variants": [plaza_corner(bx, by, (bx + by) // 4 % 2)],
                  "note": "a corner of the 5x5 round square: grass outside the kerb ring, cobbles inside"}
    cap_rampart = battlement()
    S["rampart"] = {"variants": [rampart(221), rampart(222), rampart(223, moss=True)],
                    "edges": [{"side": "n", "whenNot": tl.WALLY, "rows": cap_rampart.rows()},
                              {"side": "n", "when": tl.ROOFS, "rows": eave(("n", "o")).rows()},
                              {"side": "n", "when": tl.ROOFS, "rows": arrow_slit().rows()},
                              {"side": "w", "whenNot": RAMPARTY + tl.ROOFS, "rows": rampart_side("w").rows()},
                              {"side": "e", "whenNot": RAMPARTY + tl.ROOFS, "rows": rampart_side("e").rows()}],
                    "note": "the town wall: grey fieldstone, battlements on top; under a roof it is a tower with an arrow slit"}
    S["gateArch"] = {"variants": [gate_arch()],
                     "edges": [{"side": "n", "whenNot": tl.WALLY, "rows": gate_cap().rows()},
                               {"side": "n", "when": tl.ROOFS, "rows": eave(("n", "o")).rows()}],
                     "note": "the gate through the town wall (north and south gates): an arch, the raised portcullis, a cobbled threshold"}
    S["thatch"] = {"variants": [thatch(231), thatch(232)], "edges": roof_edges("thatch"), "note": "straw thatch in layers (the fishermen's cottages)"}
    S["slate"] = {"variants": [slate(241), slate(242)], "edges": roof_edges("slate"), "note": "blue slate (the gate towers and guard houses, the library)"}
    S["shingle"] = {"variants": [shingle(251), shingle(252)], "edges": roof_edges("shingle"), "note": "dark wooden shingles (the smithy, the tavern)"}
    S["roofHoly"] = {"variants": [roof_holy(261), roof_holy(262)], "edges": roof_edges("roofHoly"), "note": "pale stone tiles with a gold ridge (Pelor's shrine)"}
    S["timber"] = {"variants": [timber(271), timber(272, brace=True), timber(273, post=True)],
                   "edges": wall_edges("timber", cap_of(("J", "M", "L", "J")), ("J", "v"), window_of(frame="J", lit="N", sill="v"), ["timber"]),
                   "note": "cream plaster between oak beams; a brace or a middle post in two variants"}
    S["plank"] = {"variants": [plank(281), plank(282), plank(283, moss=True)],
                  "edges": wall_edges("plank", cap_of(("t", "w", "v", "t")), ("t", "U"), window_of(frame="t", lit="v", sill="t"), ["plank"]),
                  "note": "weathered grey-brown boards (the fishermen's cottages)"}
    S["marble"] = {"variants": [marble(291)],
                   "edges": wall_edges("marble", cap_of(("R", "P", "Q", "R")), ("u", "v"), oculus(), ["marble"]),
                   "note": "cream ashlar with a pilaster per tile; a gold-ringed round window under the roof (Pelor's shrine)"}
    door_e = lambda cap, ek: [{"side": "n", "whenNot": tl.WALLY, "rows": cap.rows()}, {"side": "n", "when": tl.ROOFS, "rows": eave(ek).rows()}]
    S["doorTimber"] = {"variants": [door_timber()], "edges": door_e(cap_of(("J", "M", "L", "J")), ("J", "v")), "note": "a plank door in a timber frame"}
    S["doorPlank"] = {"variants": [door_plank()], "edges": door_e(cap_of(("t", "w", "v", "t")), ("t", "U")), "note": "a braced board door (the cottages)"}
    S["doorHoly"] = {"variants": [door_holy()], "edges": door_e(cap_of(("R", "P", "Q", "R")), ("u", "v")), "note": "the shrine's arched gold doors"}
    S["doorRampart"] = {"variants": [door_rampart()], "edges": door_e(cap_rampart, ("n", "o")), "note": "a guard house door: oak and iron in a stone arch"}
    return S


if __name__ == "__main__":
    S = build()
    for k, d in S.items():
        print(k, [tl.stats(v) for v in d["variants"]])
