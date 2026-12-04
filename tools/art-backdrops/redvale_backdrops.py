"""The Red Vale's attack-scene backdrops, first drafts (the art conveyor's item 5; approved by default, D-379): one for
each Chapter 2 battle map, 256x112 with the 48 px ground strip under it (planning/design/style-guide.md: banded sky,
ridged hills, the fighters' ground), so the attack scenes stand where the map's fight is.

    python3 -I redvale_backdrops.py            # writes .snaps/art/backdrops/red-vale-backdrops.png, the review sheet
    python3 -I redvale_backdrops.py <id>       # the same, for one backdrop

Drawn the way Chapter 1's own backdrop is (content/ishetar/art/backdrops.ts, cliff(): Quetzi's Shrine's cliff-top in its
battle map's colours): flat bands with a short ordered-dither seam between them, as SNES skies did; the big shapes
(the crater's wall, its rim, the pines, the channels, the pools) are polygons and polylines whose points are placed by
hand; the small things (dead trees, scrub, boulders, the banner, the ruin, the torches, the lances) are stamps drawn by
hand and placed one by one; only the ground's tufts and specks are a seeded scatter, as cliff()'s are. The colours
are the Red Vale tiles' own (tools/art-tiles/redvale.py VPAL, imported read-only), so each backdrop matches its map;
the look is the user's concept art's (art-reference/red-vale/concept.webp, read for colour and mood only): a crater
valley of tan fluted cliffs, dull yellow-olive ground, braided rust-red channels, bare dead trees and low scrub, pines
massed on the north-east rim. By day, as the vale's tiles are drawn.

The backdrops, by battle map (tools/art-tiles/drafts/redvale/battle/):
  red-vale      fight 1, the ambush at Kareth Varn's place (red-vale-ambush.json): the vale floor, a channel of the
                rust bog across it, dead trees and scrub, the crater's wall behind and the pines on its rim
  helm-pool     the Helm-Faced Pool (helm-faced-pool.json): still dark pools ringed by boulders in the basin
  braided-spear the Braided Spear (braided-spear.json): open ground with the two dry rust streaks, the tattered red
                banner on its pole, a fallen shield
  hollow        the Breached Hollow (breached-hollow.json): the crater's cliff close behind, ridges of boulders, the
                ruined farmhouse's gable, two torches
  great-pike    Kareth Varn's map, fight 5 (kareth-varn.json): the crater's back wall close, the field of broken
                lances, blighted weeds, the rust's streak. The pike and Kareth are left out: whether he hangs there
                during the fight is the story's to say.
Nothing of the story beyond what the battle maps already show.
"""
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "art-tiles"))
import redvale as RV  # noqa: E402  (read-only: the vale's palette)

SNAPS = os.path.join(ROOT, ".snaps", "art", "backdrops")
W, H, GH = 256, 112, 48
PAL = dict(RV.VPAL)

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def bayer(x, y):
    return (BAYER[y & 3][x & 3] + 0.5) / 16


class Canvas:
    def __init__(self, w, h, k="."):
        self.w, self.h = w, h
        self.g = [[k] * w for _ in range(h)]

    def px(self, x, y, k, where=None):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h and (where is None or self.g[y][x] in where):
            self.g[y][x] = k

    def at(self, x, y):
        return self.g[y][x] if 0 <= x < self.w and 0 <= y < self.h else None

    def rows(self):
        return ["".join(r) for r in self.g]


def bands(c, x0, x1, stops, keys, seam=3):
    """Banded vertical fill, as backdrops.ts's bands(): keys[i] covers rows stops[i]..stops[i+1], with ordered-dither
    seams `seam` rows tall."""
    for y in range(stops[0], stops[-1]):
        i = 0
        while i < len(stops) - 2 and y >= stops[i + 1]:
            i += 1
        nxt = min(len(keys) - 1, i + 1)
        into = stops[i + 1] - y
        for x in range(x0, x1):
            k = keys[i]
            if into <= seam and nxt != i and bayer(x, y) < 1 - (into - 0.5) / seam:
                k = keys[nxt]
            c.px(x, y, k)


def lerp_line(pts):
    """A polyline's y at every whole x (the points placed by hand, left to right)."""
    out = {}
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for x in range(int(x0), int(x1) + 1):
            t = 0 if x1 == x0 else (x - x0) / (x1 - x0)
            out[x] = round(y0 + (y1 - y0) * t)
    return out


def poly(pts):
    """The pixels inside a polygon (pixel centres, even-odd)."""
    ys = [p[1] for p in pts]
    inside = set()
    for y in range(int(min(ys)), int(max(ys)) + 1):
        cy = y + 0.5
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= cy < y1) or (y1 <= cy < y0):
                xs.append(x0 + (cy - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(int(round(a)), int(round(b))):
                inside.add((x, y))
    return inside


def fill(c, pix, k, where=None):
    for x, y in pix:
        c.px(x, y, k, where)


def line(c, pts, k, where=None):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(int(n) + 1):
            c.px(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), k, where)


def stamp(c, rows, x, y, where=None):
    """Literal rows ('.' skips), placed by hand with their top-left at (x, y)."""
    for dy, r in enumerate(rows):
        for dx, k in enumerate(r):
            if k != ".":
                c.px(x + dx, y + dy, k, where)


def flip(rows):
    return [r[::-1] for r in rows]


# ================================================================ the sky
# A dull, dusty day: muted blue overhead paling to a warm haze at the crater's rim, with thin streaks of cloud.
SKY_STOPS = [0, 12, 24, 36, 60]
SKY = ["Z", "r", "s", "x"]
# streaks of cloud: (x, y, length); each a lit top over its grey underside, placed by hand
CLOUDS = [(18, 9, 38), (30, 12, 22), (150, 6, 46), (168, 10, 30), (206, 16, 26), (96, 20, 30)]


def sky(c, stops=SKY_STOPS):
    bands(c, 0, W, stops, SKY)
    for x, y, n in CLOUDS:
        for i in range(n):
            taper = min(i, n - 1 - i)
            c.px(x + i, y, "I")
            if taper >= 3:
                c.px(x + i, y - 1, "I")
            if 2 <= taper:
                c.px(x + i, y + 1, "r" if y < 14 else "w")


# ================================================================ the crater's wall
# The wall's top edge and its foot, placed by hand left to right. Lit from the upper left. The face is fluted, as the
# concept's cliffs are: a row of buttresses split by gullies (GULLIES: the x where each gully meets the rim and the
# foot, so they fan), each buttress lit down its left side and shaded down its right, its top bulging a little above
# the gullies' notches in the rim; a few short ledges cross single buttresses; the foot darkens into fallen rock.
WALL = [(0, 16), (20, 18), (38, 24), (56, 28), (74, 36), (94, 41), (116, 43), (138, 42), (158, 38), (176, 31),
        (194, 26), (214, 22), (236, 20), (256, 19)]
FOOT = [(0, 62), (40, 61), (90, 60), (140, 60), (200, 61), (256, 62)]
GULLIES = [(-4, -6), (9, 5), (24, 18), (35, 31), (51, 47), (66, 63), (86, 84), (104, 103), (127, 127), (149, 151),
           (166, 169), (186, 190), (203, 208), (221, 227), (240, 247), (260, 266)]
# ledges: (gully index of the buttress, fraction down the face, length): short, one buttress each
LEDGES = [(1, 0.35, 7), (3, 0.6, 9), (5, 0.3, 10), (7, 0.5, 12), (9, 0.4, 12), (11, 0.55, 11), (13, 0.3, 9)]


def wall(c, top=WALL, foot=FOOT, gullies=GULLIES, ledges=LEDGES, far=False):
    """The crater's wall: tan buttresses between `top` and `foot`, fluted by gullies, its rim lit with the vale's olive
    lip on it. `far` fades it a step toward the sky's haze (the farther walls)."""
    t, f = lerp_line(top), lerp_line(foot)
    lit, mid, shade, deep = ("w", "v", "u", "t") if far else ("k", "j", "i", "h")
    tops = {}
    for (xa, xba), (xb, xbb) in zip(gullies, gullies[1:]):
        # the buttress between two gullies: its top bulges up to 2 px over the notches
        for x in range(max(0, xa), min(W, xb)):
            u = (x - xa) / max(1, xb - xa)
            bulge = round(1.4 * (1 - (2 * u - 1) ** 2))
            tops[x] = t[x] - bulge + (1 if u < 0.08 or u > 0.92 else 0)
    for x in range(W):
        tt = tops.get(x, t[x])
        for y in range(tt, f[x] + 1):
            c.px(x, y, mid)
    for (xa, xba), (xb, xbb) in zip(gullies, gullies[1:]):
        for x in range(max(0, min(xa, xba)), min(W, max(xb, xbb))):
            for y in range(tops.get(x, t[x]), f[x] + 1):
                d = (y - t[x]) / max(1, f[x] - t[x])
                # where this buttress spans at row y (its gullies slant)
                l = xa + (xba - xa) * d
                r = xb + (xbb - xb) * d
                if not (l <= x < r):
                    continue
                u = (x - l) / max(1, r - l)
                k = mid
                if u < 0.3:
                    k = lit
                elif u > 0.78:
                    k = shade
                if d > 0.82 and k == lit:
                    k = mid
                elif d > 0.82:
                    k = shade
                if y - tops.get(x, t[x]) < 1:
                    k = lit if u < 0.75 else mid
                c.px(x, y, k)
    # the gullies: a dark cleft from the notch in the rim to the foot
    for xt, xb in gullies:
        x0 = min(W - 1, max(0, xt))
        y0 = t[x0]
        y1 = f[min(W - 1, max(0, xb))]
        for y in range(y0, y1 + 1):
            x = round(xt + (xb - xt) * (y - y0) / max(1, y1 - y0))
            c.px(x, y, deep)
            if y > y0 + 3:
                c.px(x + 1, y, deep if bayer(x, y) < 0.3 else shade)
    # short ledges across single buttresses: a dark seam with a lit lip under it
    for i, frac, n in ledges:
        (xa, xba), (xb, xbb) = gullies[i], gullies[i + 1]
        mx = (xa + xb) // 2
        x0 = mx - n // 2
        for x in range(x0, x0 + n):
            if not 0 <= x < W:
                continue
            y = round(t[x] + (f[x] - t[x]) * frac)
            c.px(x, y, shade)
            c.px(x, y + 1, lit)
    # the rim: the vale's olive lip along the tops, its blades lit
    for x in range(W):
        tt = tops.get(x, t[x])
        c.px(x, tt - 1, ",")
        if (x * 7) % 5:
            c.px(x, tt - 2, "'")
        if (x * 13) % 7 == 0:
            c.px(x, tt - 3, "'")
    # the talus at the foot: fallen rock, dark at the very foot
    for x in range(W):
        for y in range(f[x] - 3, f[x] + 1):
            if bayer(x, y) < (0.3 if y < f[x] - 1 else 0.7):
                c.px(x, y, deep)


# Pines massed on the rim (the north-east woods): (x, height), placed by hand; each a stacked cone, lit on its left.
PINES = [(176, 14), (183, 18), (190, 15), (196, 21), (203, 17), (209, 23), (216, 19), (222, 25), (229, 20),
         (236, 24), (243, 21), (250, 26), (256, 22)]


def pines(c, top=WALL, ps=PINES):
    t = lerp_line(top)
    for x0, h in ps:
        base = t[min(W - 1, x0)] - 1
        for dy in range(h):
            y = base - dy
            half = max(0, round((h - dy) * 0.32 + (1 if dy % 4 == 1 else 0)))
            for dx in range(-half, half + 1):
                k = "b"
                if dx < -half // 2 and dy % 4 != 0:
                    k = "c"
                elif dx > half // 3:
                    k = "a"
                c.px(x0 + dx, y, k)
        c.px(x0, base - h, "a")


# ================================================================ the vale floor
FLOOR_STOPS = [58, 64, 74, 90, 112]
FLOOR = ["'", "'", ",", ","]


def floor(c, stops=FLOOR_STOPS, seed=1):
    """The vale floor from the wall's foot to the strip: hazed pale far off, the vale's olive up close, with tufts
    and specks that grow as they come nearer (a seeded scatter, as cliff()'s ground)."""
    bands(c, 0, W, stops, FLOOR, 2)
    r = random.Random(seed)
    y0 = stops[0] + 4
    for y in range(y0, H):
        depth = (y - y0) / (H - y0)
        step = max(5, round(16 - depth * 9))
        for x in range(0, W, step):
            px = x + r.randrange(step)
            if r.random() > 0.14 + depth * 0.2:
                continue
            if c.at(px, y) not in ("}", "'", ","):
                continue
            if depth < 0.3:
                c.px(px, y, "'" if c.at(px, y) == "," else ",")
            else:
                c.px(px, y, "'")
                if depth > 0.55:
                    c.px(px - 1, y + 1, "/")
                    c.px(px + 1, y + 1, "/")


def channel(c, centre, widths, seed=3, glints=True):
    """A channel of the rust bog across the floor: `centre` a polyline placed by hand, `widths` its width at each
    point (thin far, wide near). Rust-red water with a dark far bank and a lit near lip, a few still glints on it,
    and the stain bleeding into the olive on both banks."""
    cy = lerp_line(centre)
    wd = lerp_line(list(zip([p[0] for p in centre], widths)))
    r = random.Random(seed)
    for x in range(int(centre[0][0]), int(centre[-1][0]) + 1):
        if x not in cy:
            continue
        top = cy[x] - wd[x] // 2
        bot = top + wd[x]
        for y in range(top, bot + 1):
            c.px(x, y, "|")
        c.px(x, top, "`")
        if wd[x] >= 3:
            c.px(x, top + 1, "`" if bayer(x, top + 1) < 0.5 else "|")
        c.px(x, bot, "?")
        # the stain on the banks
        for dy in (-1, -2):
            if bayer(x, top + dy) < (0.7 if dy == -1 else 0.3):
                c.px(x, top + dy, '"')
        for dy in (1, 2):
            if bayer(x, bot + dy) < (0.8 if dy == 1 else 0.35):
                c.px(x, bot + dy, '"')
    if glints:
        for _ in range(int((centre[-1][0] - centre[0][0]) / 9)):
            x = r.randrange(int(centre[0][0]) + 2, int(centre[-1][0]) - 4)
            if x not in cy or wd[x] < 3:
                continue
            y = cy[x] + r.randrange(-max(0, wd[x] // 2 - 2), max(1, wd[x] // 2 - 1))
            for i in range(2 + wd[x] // 3):
                c.px(x + i, y, "?", where=("|",))


def still_pool(c, pts, seed=5, mist=()):
    """A still pool (the Helm-Faced Pool's: the overworld icon's dark slate water, not the rust bog), its outline a
    polygon placed by hand: dark water, the far bank's shadow lying across its top, the sky's pale light in long
    flat streaks toward the near side, a few glints, and a rim of small wet stones where it meets the land. `mist`:
    (x, y, length) wisps lying over it, placed by hand."""
    inside = poly(pts)
    fill(c, inside, "$")
    cols = {}
    for x, y in inside:
        lo, hi = cols.get(x, (y, y))
        cols[x] = (min(lo, y), max(hi, y))
    r = random.Random(seed)
    for x, (lo, hi) in cols.items():
        for y in range(lo, min(hi, lo + 2) + 1):
            c.px(x, y, "!")
        if hi - lo > 4 and bayer(x, lo + 2) < 0.5:
            c.px(x, lo + 2, "!")
    ys = sorted({y for _, y in inside})
    for y in ys[3::2]:
        row = sorted(x for x, yy in inside if yy == y)
        depth = (y - ys[0]) / max(1, ys[-1] - ys[0])
        x = row[0] + r.randrange(2, 8)
        while x < row[-1] - 3:
            n = r.randrange(3, 6 + int(depth * 10))
            k = "&" if depth > 0.55 and r.random() < 0.5 else "%"
            for i in range(n):
                c.px(x + i, y, k, where=("$",))
            x += n + r.randrange(4, 14)
    for _ in range(len(inside) // 90):
        x, y = r.choice(sorted(inside))
        if c.at(x, y) == "$" and c.at(x + 1, y) == "$":
            c.px(x, y, "*")
    for x, y, n in mist:
        for i in range(n):
            taper = min(i, n - 1 - i)
            if taper > 1 or bayer(x + i, y) < 0.5:
                c.px(x + i, y, "~" if taper > 2 else "&")
            if taper > 3 and bayer(x + i, y - 1) < 0.5:
                c.px(x + i, y - 1, "&")
    # the rim: small wet stones on the land round the water, lit on top
    for x, y in sorted(inside):
        for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
            q = (x + dx, y + dy)
            if q in inside or c.at(*q) in (None, "$", "!", "%", "&", "*", "~"):
                continue
            k = "=" if (q[0] + q[1]) % 3 else "^"
            if dy == -1:
                k = "-"
            c.px(q[0], q[1], k)


def green(rows):
    """Scrub stamps in the woods' green (the map's corner brush is Chapter 1's bushes)."""
    return [r.translate(str.maketrans({">": "e", "<": "d", ";": "c", ":": "b"})) for r in rows]


# ================================================================ stamps (drawn by hand)
# Dead trees: bare, the trunk lit on its left (u) and shaded (t), the twigs dark
TREE_FAR = [
    "t..t.t",
    ".t.tt.",
    "..tt..",
    "t.ut..",
    ".tut..",
    "..ut..",
    "..ut..",
]
TREE_MID = [
    "..t.....t.....",
    "...t..t.t..t..",
    "t...t.t.t.t...",
    ".t..tt.ttt....",
    "..tt..ut.t..t.",
    "......ut..tt..",
    ".....tutt.....",
    "......ut......",
    "......ut......",
    "......ut......",
    "......ut......",
    ".....uutt.....",
]
TREE_NEAR = [
    "....t.........t.....",
    ".t...t...t...t...t..",
    "..t..t..t...t...t...",
    "...tt...t..t..tt....",
    "....t..ut.t..t......",
    ".....tut..tt........",
    "t.....ut.tt.....tt..",
    ".tt...utt.....tt....",
    "...tt.ut....tt......",
    ".....tut..tt........",
    "......uttt..........",
    "......ut............",
    "......ut............",
    "......ut............",
    "......ut............",
    "......ut............",
    ".....uutt...........",
    "....uuttt...........",
]
# Low scrub: lit on its upper left (> <), dark under (; :)
SCRUB_S = [
    ".><.",
    "><<;",
    ";;::",
]
SCRUB_M = [
    "..>><..",
    ".><<<;.",
    "><<;;;:",
    ";;;;:::",
]
SCRUB_L = [
    "...>>.<>..",
    "..><<<<<;.",
    ".><<<;<;;;",
    "><<;;;;;;:",
    ";;;;;;::::",
]
# Boulders: the vale's grey rock, lit on its upper left, its shadow on the ground
ROCK_S = [
    ".~^.",
    "~^@=",
    "^@=-",
    ".--)",
]
ROCK_M = [
    "..~~^..",
    ".~^^@@.",
    "~^@@@==",
    "^@@@==-",
    ".==---+",
    "..)))).",
]
ROCK_L = [
    "...~~~^...",
    "..~^^^@@..",
    ".~^^@@@@=.",
    "~^^@@@@===",
    "^@@@@====-",
    "@@@====---",
    ".===----+.",
    "..))))))..",
]


# The Breached Hollow's ruined farmhouse (the map's pass 2, after the overworld icon): its gable end still standing,
# daub lit on the left, the timber frame dark, the rafters crossed over the peak, a dark window and doorway with the
# door hanging; the east half fallen to a ragged edge and a heap of rubble
GABLE = [
    "..........h...h.............",
    "...........h.h..............",
    "............h...............",
    "...........hwh..............",
    "..........hwwvh.............",
    ".........hwwwvvh............",
    "........hwwwwvvvh...........",
    ".......hwwwwwvvvvh..........",
    "......hiiiiiiiiiiih.........",
    ".....hwwwwwwwwvvvvv.........",
    ".....iwwUUUwwwwvvvu.........",
    ".....iwwUUUwwwwvvu..........",
    ".....iwwiiiwwwwvvvu.........",
    ".....iwwwwwwiUUUvvu.........",
    ".....iwwwwwwiUUUvvvu........",
    ".....iwwwwwwiUUhvvvu........",
    ".....iwwwwwwiUUhvvu.........",
    ".....ivwwwwwiUUUhvvu........",
    ".....ivvwwwwiUUUhvvvu.......",
    ".....ivvvvvviUUUivvvvu.vu...",
    "....uivvvvvviUUUivvvvvuvvu..",
    "...uvvuvvuvvuuuuuvuvvuvvvvu.",
    "..))))))))))))))))))))))))))",
]
# the smaller ruin west of it, down to two wall stubs and rubble
STUBS = [
    "..hw.......",
    "..iwv...hw.",
    "..iwv...iwv",
    "..iwvu..iwv",
    ".uivvuv.ivv",
    "uvuvuvuvuvu",
    ")))))))))))",
]
# the broken yard fence: posts lit on the left, rails, a gap where one fell
FENCE = [
    "u......u......u.............u......u",
    "uiiiiiiuiiiiiiu..i..........uiiiiiiu",
    "ut.....ut.....ut...i........ut.....ut",
    "uiiiiiiuiiiiii.......i......uiiiiiiu",
    "ut.....ut.....ut............ut.....ut",
]
# a torch on its post: the flame (yellow core, orange, a red edge), the pitch-wrapped head, the post lit on its left
TORCH = [
    "..9..",
    ".989.",
    ".8P8.",
    "78P87",
    ".777.",
    ".UUU.",
    "..ut.",
    "..ut.",
    "..ut.",
    "..ut.",
    "..ut.",
    "..ut.",
    ".uutt",
]
TORCH_FAR = [
    ".9.",
    "8P8",
    ".7.",
    ".U.",
    ".u.",
    ".u.",
    ".u.",
    "uut",
]


def trail(c, pts, widths):
    """A worn trail: `pts` its centre from far to near, placed by hand, `widths` its width there; tan earth with its
    darker edges and a few pale specks."""
    cy = {}
    for (x0, y0, w0), (x1, y1, w1) in zip([p + (w,) for p, w in zip(pts, widths)], [p + (w,) for p, w in zip(pts[1:], widths[1:])]):
        for y in range(y0, y1 + 1):
            t = 0 if y1 == y0 else (y - y0) / (y1 - y0)
            cy[y] = (x0 + (x1 - x0) * t, w0 + (w1 - w0) * t)
    for y, (x, w) in cy.items():
        l, r = round(x - w / 2), round(x + w / 2)
        for xx in range(l, r + 1):
            c.px(xx, y, "k")
        c.px(l, y, "j")
        c.px(r, y, "j")
        if w > 6:
            c.px(l - 1, y, "j" if bayer(l - 1, y) < 0.5 else "/")
        if (x * 7 + y * 3) % 11 == 0:
            c.px(round(x), y, "l")


# The Braided Spear's tattered red banner on its pole (the map's warBanner, after the overworld icon): the crossbar,
# the cloth lit on its left and shaded on its right, torn through and ragged at the foot, the pole on down to the earth
BANNER = [
    "......u.......",
    "uuuuuuuuuttttt",
    ".AAAAAuzzzzzy.",
    ".AAAAAAzzzzzy.",
    ".AAyAAAzzzzzy.",
    ".AAAyAAzzyzzy.",
    ".AAAAAAzzzzzy.",
    ".AAAAAAzzzzy..",
    ".AAA.AAzzzzzy.",
    ".AAAAAAzz.zzy.",
    ".AAAAAAzzzzzy.",
    ".AA.AAAzzz.y..",
    ".A..AAuzz..y..",
    ".A...Aut.z....",
    "......ut......",
    "......ut......",
    "......ut......",
    "......ut......",
    "......ut......",
    "......ut......",
    "......ut......",
    "......ut......",
    "......ut......",
    "......ut......",
    "......ut......",
    "......ut......",
    "......ut......",
    ".....uutt.....",
    "...))))))))...",
]
# the battle's leavings lying in the grass: a round shield face up (its boss lit), a sword
SHIELD_FLAT = [
    "..-===-..",
    ".=^^@@==.",
    "-=^@~@==-",
    ".-==@==-.",
    "..)))))..",
]
SWORD_FLAT = [
    ".t.......",
    "tit~~~~^^",
    ".t...))))",
]


def streak(c, far, near, wf, wn):
    """A dry rust streak across the floor (the Spear's: a stain on the earth, not bog): a band whose centre runs from
    `far` to `near`, placed by hand, `wf` wide far off and `wn` near; the stain mottled with rust in its middle,
    its edges bleeding into the olive."""
    (x0, y0), (x1, y1) = far, near
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        cx = x0 + (x1 - x0) * t
        w = wf + (wn - wf) * t
        l, r = round(cx - w / 2), round(cx + w / 2)
        for x in range(l - 2, r + 3):
            u = (x - l) / max(1, r - l)
            if x < l or x > r:
                if bayer(x, y) < 0.35:
                    c.px(x, y, '"', where=(",", "'", "/", "}"))
                continue
            k = '"'
            if 0.25 < u < 0.75 and bayer(x, y) < 0.45:
                k = "|"
            c.px(x, y, k, where=(",", "'", "/", "}", '"', "|"))


# The Great Pike's field of broken cavalry lances (the map's fieldLances): (foot x, foot y, lean, length, rag),
# placed by hand; each a shaft stuck in the earth at a slant, splintered at its top, some with a rag of pennon
LANCES = [
    (20, 76, -5, 13, True), (34, 72, 3, 10, False), (52, 79, 6, 15, False), (64, 70, -2, 8, True),
    (84, 82, -7, 17, False), (98, 74, 4, 11, True), (150, 78, 5, 14, False), (166, 71, -3, 9, False),
    (180, 84, 8, 18, True), (196, 75, -4, 12, False), (214, 81, 6, 15, True), (232, 73, 2, 10, False),
    (246, 86, -6, 19, False), (8, 92, 5, 20, False), (120, 70, -2, 7, False), (136, 76, 3, 10, True),
    (110, 80, -4, 13, False), (44, 88, 4, 16, True), (204, 90, -5, 17, False), (74, 68, 2, 8, False),
    (226, 68, -2, 8, True),
]


def lances(c, items=LANCES):
    for fx, fy, lean, n, rag in items:
        tx, ty = fx + lean, fy - n
        line(c, [(fx, fy), (tx, ty)], "u")
        line(c, [(fx + 1, fy), (tx + 1, ty)], "t")
        c.px(tx, ty - 1, "w")
        c.px(tx + (1 if lean > 0 else -1), ty, "w")
        c.px(fx - 1, fy + 1, ")")
        c.px(fx, fy + 1, ")")
        c.px(fx + 1, fy + 1, ")")
        if rag:
            d = 1 if lean >= 0 else -1
            for i, (dx, dy) in enumerate(((1, 2), (2, 2), (3, 3), (1, 3), (2, 3), (1, 4), (3, 4))):
                c.px(tx + d * dx - (lean * (dy + 2)) // max(1, n), ty + dy, "A" if i < 3 else "z")


# dead weeds gone to seed round the pike's foot: bleached heads on dry stalks
WEEDS = [
    "w.x..w",
    "}.}.}.",
    ".}}}..",
]


def place(c, items):
    for rows, x, y in items:
        stamp(c, rows, x, y)


# ================================================================ the ground strip
def ground(seed=7, stain=(), trail=None):
    """The 48 px strip the fighters stand on: the vale's olive up close (the floor's nearest band carried on), tufts
    of dry grass lit at the tip with their roots in shade, specks, a few small stones lit on top with their shadow.
    `stain`: (x0, x1) runs where the rust's stain crosses the strip. `trail`: (x0, x1 at the top, x0, x1 at the
    bottom), the worn trail carried on from the backdrop, widening as it comes nearer."""
    c = Canvas(W, GH)
    bands(c, 0, W, [0, 24, GH], [",", "/"], 3)
    if trail:
        a0, a1, b0, b1 = trail
        for y in range(GH):
            t = y / (GH - 1)
            l, rr = round(a0 + (b0 - a0) * t), round(a1 + (b1 - a1) * t)
            for x in range(l, rr + 1):
                c.px(x, y, "k")
            c.px(l, y, "j")
            c.px(l - 1, y, "j" if bayer(l - 1, y) < 0.5 else "/")
            c.px(rr, y, "j")
            c.px(rr + 1, y, "/" if bayer(rr + 1, y) < 0.5 else ",")
    for x0, x1 in stain:
        for y in range(GH):
            for x in range(x0 + y // 3, x1 + y // 3):
                if bayer(x, y) < 0.6:
                    c.px(x, y, '"')
    r = random.Random(seed)
    for y in range(1, GH - 1):
        depth = y / GH
        step = max(6, round(14 - depth * 6))
        for x in range(0, W, step):
            px = x + r.randrange(step)
            if r.random() > 0.12 + depth * 0.16:
                continue
            if c.at(px, y) in ("k", "j") or c.at(px + 2, y) in ("k", "j"):
                c.px(px, y, "l" if c.at(px, y) == "k" else c.at(px, y))
                continue
            if r.random() < 0.8:
                # a tuft: two or three blades lit at the tips, the roots dark
                c.px(px, y, "'")
                c.px(px + 2, y, "'")
                if depth > 0.4:
                    c.px(px + 1, y - 1, "'")
                c.px(px + 1, y + 1, "/")
                c.px(px, y + 1, ")" if depth > 0.5 else "/")
            else:
                c.px(px, y, "^")
                c.px(px + 1, y, "@")
                c.px(px, y + 1, ")")
                c.px(px + 1, y + 1, ")")
    return c


# ================================================================ the backdrops
def red_vale():
    """Fight 1, the ambush at Kareth Varn's place: the vale floor with a channel of the rust bog across it, a thin
    far channel braiding off it, dead trees and scrub, the crater's wall behind with the pines on its rim."""
    c = Canvas(W, H)
    sky(c)
    wall(c)
    pines(c)
    floor(c)
    # the far channel, thin, under the wall; a braid running down from it to the near one round an island of scrub
    channel(c, [(-2, 68), (26, 66), (52, 69), (80, 71), (104, 69), (126, 66), (150, 65), (176, 67), (200, 66)],
            [2, 2, 2, 3, 2, 2, 2, 2, 1], 11)
    channel(c, [(146, 66), (152, 69), (160, 73), (168, 77), (176, 80)], [1, 2, 2, 3, 3], 12, glints=False)
    # the near channel, wide, meandering across the floor before the fighters
    channel(c, [(-2, 84), (20, 82), (44, 85), (70, 90), (100, 92), (128, 89), (150, 84), (172, 80), (196, 78),
                (222, 79), (258, 82)], [5, 5, 5, 6, 6, 6, 5, 5, 5, 5, 5], 13)
    place(c, [
        (TREE_FAR, 40, 57), (TREE_FAR, 134, 55), (flip(TREE_FAR), 206, 58),
        (TREE_MID, 70, 61), (flip(TREE_MID), 178, 63),
        (TREE_NEAR, 8, 80), (flip(TREE_NEAR), 226, 84),
        (SCRUB_S, 22, 66), (SCRUB_S, 112, 64), (SCRUB_S, 160, 70), (SCRUB_S, 246, 67),
        (SCRUB_M, 92, 73), (SCRUB_M, 196, 74), (SCRUB_M, 140, 94),
        (SCRUB_L, 44, 96), (SCRUB_L, 170, 100),
        (ROCK_S, 120, 75), (ROCK_M, 210, 94),
    ])
    return c, ground(7)


def helm_pool():
    """The Helm-Faced Pool: rock-ringed still pools in a basin on the vale floor, boulders round them, green brush at
    the corners; the crater's wall farther off, hazed, with the pines on its rim. No channel: the pools aren't the bog."""
    c = Canvas(W, H)
    sky(c)
    top = [(x, y + 10) for x, y in WALL]
    wall(c, top=top, far=True)
    pines(c, top=top)
    floor(c, seed=2)
    # the far pools, joined by a narrow channel of still water, and the near one off to the right
    still_pool(c, [(14, 74), (30, 70), (56, 69), (78, 71), (88, 74), (80, 79), (56, 81), (30, 80), (16, 78)], 21,
               mist=[(22, 72, 30), (50, 75, 22)])
    still_pool(c, [(86, 75), (100, 74), (106, 75), (100, 77), (88, 77)], 22)
    still_pool(c, [(104, 72), (126, 68), (160, 67), (188, 69), (200, 73), (190, 78), (160, 81), (124, 80), (106, 77)],
               23, mist=[(118, 70, 40), (150, 74, 34)])
    still_pool(c, [(150, 96), (172, 90), (206, 87), (240, 88), (258, 90), (258, 108), (230, 106), (190, 104),
                   (160, 102)], 24, mist=[(176, 93, 44), (214, 97, 40)])
    place(c, [
        (ROCK_S, 10, 69), (ROCK_M, 26, 64), (ROCK_S, 60, 64), (ROCK_M, 84, 67), (ROCK_S, 92, 78), (ROCK_M, 120, 61),
        (ROCK_S, 146, 62), (ROCK_M, 186, 64), (ROCK_S, 200, 75), (ROCK_M, 48, 78), (ROCK_S, 140, 79),
        (ROCK_L, 140, 88), (ROCK_M, 168, 84), (ROCK_L, 228, 79), (ROCK_M, 152, 100), (ROCK_S, 204, 103),
        (ROCK_M, 4, 74), (ROCK_S, 36, 80), (ROCK_M, 70, 78), (ROCK_S, 104, 66), (ROCK_M, 170, 62), (ROCK_S, 196, 66),
        (ROCK_L, 110, 78), (ROCK_M, 184, 79), (ROCK_S, 246, 84), (ROCK_M, 136, 99), (ROCK_L, 176, 101),
        (TREE_FAR, 236, 60), (TREE_MID, 98, 79),
        (green(SCRUB_M), 4, 84), (green(SCRUB_L), 20, 96), (green(SCRUB_S), 2, 104), (green(SCRUB_M), 214, 64),
        (SCRUB_S, 70, 92), (SCRUB_M, 110, 98), (SCRUB_S, 66, 62),
    ])
    return c, ground(9)


# the Hollow's cliff is nearer, so its buttresses are broader and less even
HOLLOW_GULLIES = [(-6, -9), (14, 9), (26, 22), (49, 44), (63, 60), (90, 88), (101, 100), (131, 131), (156, 158),
                  (167, 170), (194, 199), (220, 226), (233, 240), (262, 270)]
HOLLOW_LEDGES = [(0, 0.45, 12), (2, 0.3, 14), (3, 0.62, 9), (5, 0.4, 16), (7, 0.25, 14), (7, 0.6, 18), (9, 0.5, 16),
                 (10, 0.35, 12), (12, 0.55, 18)]


def hollow():
    """The Breached Hollow: the crater's cliff close behind along the north, long low ridges of boulders curving
    through the hollow, the ruined farmhouse's standing gable with the smaller ruin's stubs and the broken yard
    fence, the worn trail from the breach up to its door, torches at the ridges' ends, dead trees."""
    c = Canvas(W, H)
    sky(c, [0, 10, 18, 26, 40])
    top = [(x, max(6, y - 10)) for x, y in WALL]
    foot = [(x, y + 4) for x, y in FOOT]
    wall(c, top=top, foot=foot, gullies=HOLLOW_GULLIES, ledges=HOLLOW_LEDGES)
    floor(c, [62, 68, 78, 92, 112], seed=4)
    # the trail from the breach (near, at the strip) winding up to the farmhouse's door
    trail(c, [(125, 84), (122, 90), (118, 95), (122, 101), (129, 107), (131, 112)], [3, 4, 6, 8, 10, 12])
    place(c, [
        (TREE_FAR, 176, 60), (flip(TREE_MID), 226, 62), (TREE_MID, 20, 60),
        (STUBS, 86, 76),
        (GABLE, 109, 61),
        (FENCE, 100, 85),
        # the ridges of boulders: one curving down the west, one round the east, a short one from the cliff's foot,
        # and two across the near with the breach between them
        (ROCK_M, 0, 68), (ROCK_L, 4, 73), (ROCK_M, 12, 79), (ROCK_L, 16, 84), (ROCK_M, 26, 89), (ROCK_L, 30, 94),
        (ROCK_S, 40, 97),
        (ROCK_M, 50, 66), (ROCK_S, 60, 69), (ROCK_M, 66, 72), (ROCK_S, 76, 75),
        (ROCK_S, 168, 70), (ROCK_M, 176, 69), (ROCK_L, 186, 70), (ROCK_M, 198, 73), (ROCK_L, 206, 76),
        (ROCK_M, 218, 80), (ROCK_S, 228, 83),
        (ROCK_M, 238, 66), (ROCK_L, 246, 70),
        (ROCK_L, 50, 100), (ROCK_M, 60, 98), (ROCK_L, 70, 101), (ROCK_M, 82, 99), (ROCK_L, 92, 102), (ROCK_M, 104, 104),
        (ROCK_M, 146, 104), (ROCK_L, 156, 100), (ROCK_M, 168, 98), (ROCK_L, 178, 101), (ROCK_M, 190, 98),
        (ROCK_L, 200, 101), (ROCK_M, 212, 97), (ROCK_L, 222, 99), (ROCK_M, 236, 96), (ROCK_L, 244, 99),
        (TORCH_FAR, 148, 72), (TORCH_FAR, 46, 64), (TORCH_FAR, 234, 61),
        (TORCH, 106, 92), (TORCH, 142, 92),
        (SCRUB_S, 150, 80), (SCRUB_M, 236, 86), (SCRUB_S, 70, 84), (SCRUB_M, 4, 102),
    ])
    return c, ground(11, trail=(124, 138, 118, 150))


def braided_spear():
    """The Braided Spear: an old battlefield of open olive ground, the two dry rust streaks crossing it, the
    tattered red banner on its pole, a fallen shield and sword in the grass, brush at the corners and a boulder; the
    crater's wall behind with the pines on its rim."""
    c = Canvas(W, H)
    sky(c)
    top = [(x, y + 4) for x, y in WALL]
    wall(c, top=top)
    pines(c, top=top)
    floor(c, seed=6)
    streak(c, (34, 62), (150, 112), 4, 26)
    streak(c, (232, 63), (-10, 100), 3, 18)
    place(c, [
        (TREE_FAR, 60, 58), (flip(TREE_FAR), 200, 60),
        (green(SCRUB_L), 222, 66), (green(SCRUB_M), 240, 72), (green(SCRUB_M), 2, 98), (SCRUB_M, 170, 98),
        (SCRUB_S, 96, 70), (SCRUB_S, 30, 82), (SCRUB_S, 186, 78),
        (ROCK_L, 14, 76), (ROCK_S, 206, 88),
        (SHIELD_FLAT, 150, 86), (SWORD_FLAT, 74, 92), (SHIELD_FLAT, 44, 70), (SWORD_FLAT, 186, 70),
        (BANNER, 116, 60),
    ])
    return c, ground(13, stain=((142, 168),))


# the back wall is the Hollow's buttresses, mirrored
PIKE_GULLIES = sorted((W - xt, W - xb) for xt, xb in HOLLOW_GULLIES)


def great_pike():
    """Kareth Varn's map, fight 5: the crater's back wall close behind, the field of broken lances stuck in the
    earth with rags of pennon, the ground blighted to dead weeds, the rust's streak bleeding from the far end, dead
    trees and boulders. The pike and Kareth are left out: whether he hangs there in the fight is the story's to say."""
    c = Canvas(W, H)
    sky(c, [0, 10, 20, 30, 46])
    top = [(x, max(8, y - 6)) for x, y in WALL]
    foot = [(x, y + 2) for x, y in FOOT]
    wall(c, top=top, foot=foot, gullies=PIKE_GULLIES, ledges=HOLLOW_LEDGES)
    floor(c, [60, 66, 76, 90, 112], seed=8)
    streak(c, (128, 63), (232, 98), 4, 14)
    lances(c)
    place(c, [
        (WEEDS, 90, 66), (WEEDS, 120, 64), (WEEDS, 146, 68), (WEEDS, 170, 64), (WEEDS, 104, 72), (WEEDS, 60, 86),
        (WEEDS, 200, 92), (WEEDS, 26, 100),
        (TREE_MID, 36, 58), (flip(TREE_NEAR), 220, 76),
        (ROCK_M, 72, 90), (ROCK_L, 190, 100), (ROCK_S, 140, 84),
        (SHIELD_FLAT, 106, 96), (SWORD_FLAT, 160, 92),
        (SCRUB_S, 244, 66), (SCRUB_M, 4, 74),
    ])
    return c, ground(17)


BACKDROPS = {
    "red-vale": red_vale,
    "helm-pool": helm_pool,
    "hollow": hollow,
    "braided-spear": braided_spear,
    "great-pike": great_pike,
}
NOTES = {
    "red-vale": "fight 1, the ambush at Kareth Varn's place: the vale floor, braided channels of the rust bog, dead "
                "trees and scrub, the crater's fluted wall with the pines on its rim",
    "helm-pool": "the Helm-Faced Pool: still dark pools ringed by boulders in the basin, mist on the water, green brush "
                 "at the corners, the crater's wall hazed farther off",
    "hollow": "the Breached Hollow: the crater's cliff close behind, low ridges of boulders, the ruined farmhouse's "
              "standing gable with the smaller ruin's stubs and the broken fence, the trail from the breach to its "
              "door, torches",
    "braided-spear": "the Braided Spear: open olive ground crossed by the two dry rust streaks, the tattered red banner "
                     "on its pole, a fallen shield and sword, brush at the corners",
    "great-pike": "Kareth Varn's map, fight 5: the crater's back wall close behind, the field of broken lances with "
                  "rags of pennon, dead weeds, the rust's streak; the pike and Kareth left out",
}


# ================================================================ the review sheet
def rgb(k):
    v = PAL[k]
    return (v >> 16, v >> 8 & 255, v & 255)


def colours(*cs):
    return sorted({k for c in cs for r in c.g for k in r if k != "."})


def sheet(ids, path):
    """Each backdrop with its ground strip under it as the attack scene stacks them, at 2x, with a hero and a
    Chapter 2 enemy standing on it (their exported idle frames), then at 1x; its colour count beside it."""
    import json
    from PIL import Image, ImageDraw
    spr = os.path.join(ROOT, "content", "ishetar", "art", "sprites")

    def sprite(name):
        d = json.load(open(os.path.join(spr, name), encoding="utf-8"))
        p = {k: (int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16)) for k, v in d["palette"].items()}
        return d["frames"]["idle0"], p

    hero, hp = sprite("lyra-battle.json")
    foe, fp = sprite("zombie-battle.json")
    S = 2
    pad = 10
    im = Image.new("RGB", (W * S + W + pad * 3 + 180, (H + GH) * S * len(ids) + pad * (len(ids) + 1) + 20), (40, 40, 48))
    d = ImageDraw.Draw(im)
    d.text((pad, 4), "Red Vale attack-scene backdrops, first drafts: backdrop + ground strip at 2x with Lyra and the zombie; 1x", fill=(230, 230, 230))
    for n, cid in enumerate(ids):
        bd, gr = BACKDROPS[cid]()
        oy = 20 + pad + n * ((H + GH) * S + pad)
        full = Image.new("RGB", (W, H + GH))
        for y, r in enumerate(bd.rows() + gr.rows()):
            for x, k in enumerate(r):
                full.putpixel((x, y), rgb(k) if k != "." else (255, 0, 255))
        scene = full.copy()
        for rows, p, x0 in ((hero, hp, 30), (foe, fp, 256 - 30 - len(foe[0]))):
            y0 = H + 30 - len(rows)
            for y, r in enumerate(rows):
                for x, k in enumerate(r):
                    if k != "." and 0 <= y0 + y < H + GH:
                        scene.putpixel((x0 + x, y0 + y), p[k])
        im.paste(scene.resize((W * S, (H + GH) * S), Image.NEAREST), (pad, oy))
        im.paste(full, (W * S + pad * 2, oy))
        d.text((W * S + W + pad * 3, oy), "%s\n%d colours" % (cid, len(colours(bd, gr))), fill=(230, 230, 230))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    return path


if __name__ == "__main__":
    ids = sys.argv[1:] or list(BACKDROPS)
    print(sheet(ids, os.path.join(SNAPS, "red-vale-backdrops.png" if len(ids) > 1 else "%s.png" % ids[0])))
