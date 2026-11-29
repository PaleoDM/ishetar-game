"""The town's objects (Q-23): props that stand on a cell, drawn with the sprites' rule (1 px black outline,
lit from the upper left) in the tileset's palette. Exported by export.py to content/ishetar/art/tiles/objects/.

    python3 -I objects.py          # prints each object's size and colour count
    python3 -I objects.py --png    # also writes out/obj-<id>.png for the review sheet

Objects are anchored bottom-centre on their cell (src/engine/scenes/FieldScene.ts). A 24 px wide object covers its
cell; a taller one rises into the cell above. A two-cell object (the boat) is a 72 px sheet with the first cell
clear, as the cave mouth is, so an entity at (x, y) covers cells x and x+1.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import PAL  # noqa: E402


class C:
    """A w x h keyed canvas; '.' is transparent."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = [["."] * w for _ in range(h)]

    def get(self, x, y):
        return self.g[y][x] if 0 <= x < self.w and 0 <= y < self.h else None

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = c

    def stamp(self, rows, x, y):
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c != ".":
                    self.set(x + dx, y + dy, c)

    def mask(self):
        return {(x, y) for y in range(self.h) for x in range(self.w) if self.g[y][x] != "."}

    def outline(self, m=None, ink="#"):
        m = m if m is not None else self.mask()
        for y in range(self.h):
            for x in range(self.w):
                if (x, y) not in m and any((x + dx, y + dy) in m for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    self.set(x, y, ink)

    def rows(self):
        return ["".join(r) for r in self.g]

    def pad_left(self, n):
        out = C(self.w + n, self.h)
        for y in range(self.h):
            out.g[y] = ["."] * n + self.g[y]
        return out


def ellipse(cx, cy, rx, ry):
    return lambda x, y: ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1


# ---------------------------------------------------------------- the well

def well():
    """The central well, 24x32: a round stone ring with dark water, two posts, a little shingle roof, a bucket."""
    c = C(24, 32)
    # posts (behind the ring)
    for y in range(7, 24):
        c.set(3, y, "N"); c.set(4, y, "M"); c.set(5, y, "L")
        c.set(18, y, "N"); c.set(19, y, "M"); c.set(20, y, "L")
    # roof: a shingle gable seen from the front
    for y in range(0, 8):
        half = 3 + y * 1.25
        for x in range(24):
            if abs(x + 0.5 - 12) <= half:
                if y == 7:
                    k = "J"
                elif y == 0 or abs(x + 0.5 - 12) > half - 1:
                    k = "N" if x < 12 else "L"
                else:
                    k = "M" if ((x + (y // 2) * 2) % 4) else "L"
                    if x < 12 and (x + y) % 4 == 0:
                        k = "N"
                c.set(x, y, k)
    # windlass bar and rope with the bucket
    for x in range(6, 18):
        c.set(x, 10, "L"); c.set(x, 9, "M")
    c.set(17, 9, "o"); c.set(17, 10, "o"); c.set(18, 11, "o")
    for y in range(11, 15):
        c.set(11, y, "k")
    c.stamp(["oppo", "oqpo", ".oo."], 10, 15)
    # the ring: a lit stone rim around dark water, then the drum's courses
    rim = ellipse(12, 19.5, 10.5, 4)
    hole = ellipse(12, 19.2, 7, 2.2)
    for y in range(14, 32):
        for x in range(24):
            if y >= 20 and abs(x + 0.5 - 12) <= 10.5 and y <= 29:
                k = "p"
                if (y - 20) % 4 == 3:
                    k = "o"
                elif ((x + ((y - 20) // 4) * 3) % 6) == 0:
                    k = "o"
                elif x < 6:
                    k = "q"
                elif x > 18:
                    k = "o" if (y - 20) % 4 != 3 else "n"
                c.set(x, y, k)
            if rim(x, y):
                if hole(x, y):
                    c.set(x, y, "D" if y < 19 else "E")
                else:
                    k = "r" if (y < 19 or x < 10) else "q"
                    if y <= 16 and 6 < x < 18:
                        k = "s"
                    if (x * 3 + y) % 7 == 0:
                        k = "p"
                    c.set(x, y, k)
    c.set(9, 19, "G"); c.set(10, 19, "H")
    c.set(11, 19, "k")  # rope in the water
    bottom = ellipse(12, 29, 10.5, 2.2)
    for y in range(28, 32):
        for x in range(24):
            if bottom(x, y) and y >= 29:
                c.set(x, y, "o" if x < 18 else "n")
    c.outline()
    return c


# ---------------------------------------------------------------- the boat

def boat():
    """A rowboat moored bow-west, 48x24 on a 72 px sheet: a broad planked hull (lit gunwale, shaded lower strakes),
    ribs and two thwarts inside, an oar laid across as in the original, a dark waterline and ripples."""
    c = C(48, 24)

    def half(x):
        t = (x + 0.5 - 2) / 43
        if t < 0 or t > 1:
            return -1
        w = 8.0 * (1 - (1 - min(t / 0.5, 1)) ** 2)
        if t > 0.93:
            w *= 0.85
        return w
    cy = 11.5
    hull = {(x, y) for x in range(48) for y in range(24) if abs(y + 0.5 - cy) <= half(x)}
    inner = {(x, y) for (x, y) in hull if abs(y + 0.5 - (cy - 0.5)) <= half(x) - 2.2 and 7 <= x <= 43}
    for (x, y) in hull:
        if (x, y) in inner:
            k = "L"
            if x % 4 == 0:
                k = "M"
            if y + 0.5 > cy + 2:
                k = "J" if x % 4 else "L"
        else:
            if y + 0.5 < cy:
                k = "O" if (x, y + 1) in inner or y + 0.5 < cy - half(x) + 1.2 else "N"
            else:
                k = "N" if (x, y - 1) in inner else ("M" if y + 0.5 < cy + half(x) - 1.5 else "L")
        c.set(x, y, k)
    for x0 in (19, 32):  # thwarts
        for y in range(24):
            if (x0, y) in inner:
                c.set(x0, y, "O"); c.set(x0 + 1, y, "N"); c.set(x0 + 2, y, "L")
    for i in range(22):  # an oar laid across, its blade past the near gunwale
        x, y = 27 + i // 5, 1 + i
        if y < 23:
            c.set(x, y, "N"); c.set(x + 1, y, "M")
    for (x, y) in ((31, 19), (32, 19), (31, 20), (32, 20), (32, 21), (33, 21)):
        c.set(x, y, "O" if x == 31 else "N")
    c.outline()
    for x in range(48):  # the hull sits in the water
        col = [y for y in range(24) if c.get(x, y) == "#"]
        if col:
            yb = max(col)
            if yb + 1 < 24:
                c.set(x, yb + 1, "E")
            if x % 6 == 2 and yb + 2 < 24:
                c.set(x, yb + 2, "H")
    return c.pad_left(24)


# ---------------------------------------------------------------- hanging signs (on a wall cell beside a door)

def sign_board(board=("M", "N", "L")):
    """An iron bracket from the left and a board on two chains; returns the canvas and the board's interior."""
    body, lit, shd = board
    c = C(24, 24)
    for x in range(2, 21):
        c.set(x, 2, "n")
    c.set(2, 3, "n"); c.set(3, 4, "n"); c.set(4, 4, "n")  # the brace
    for y in range(3, 6):
        c.set(6, y, "o"); c.set(17, y, "o")
    for y in range(6, 18):
        for x in range(4, 20):
            k = body
            if y == 6 or x == 4:
                k = lit
            elif y == 17 or x == 19:
                k = shd
            c.set(x, y, k)
    return c


def finish_sign(c):
    c.outline()
    return c


def sign_tavern():
    """Dirty Gerty's: a pewter tankard with a foaming head on a brown board."""
    c = sign_board()
    c.stamp([
        "..SSSS..",
        ".SIISSS.",
        ".qrrrq..",
        ".qrrqqoo",
        ".qrqqqo.o",
        ".qrqqqoo",
        ".qqqqo..",
        "..oooo..",
    ], 7, 8)
    return finish_sign(c)


def sign_bakery():
    """The bakery: a round loaf with scoring on a cream board."""
    c = sign_board(("x", "S", "v"))
    c.stamp([
        "..NNNNN...",
        ".NOOONNM..",
        "NOLNOLNMM.",
        "NNLNNLNML.",
        "MNNNNNMLL.",
        ".MMMMLLL..",
    ], 7, 9)
    return finish_sign(c)


def sign_smithy():
    """Hrothgar's smithy: an anvil and a spark on a dark board."""
    c = sign_board(("L", "M", "J"))
    c.stamp([
        "..........P.",
        "rrrrrrrrq.B.",
        ".qqqqqqqqo..",
        "..ooqqqoo...",
        "....oqo.....",
        "...oqqqo....",
        "..oooooooo..",
    ], 6, 8)
    return finish_sign(c)


def sign_library():
    """Sombra's library: an open book, violet-bound, on a slate-blue board."""
    c = sign_board(("V", "Y", "K"))
    c.stamp([
        ".SSSS..SSSS.",
        "XSxxSSSSxxSX",
        "XSSSSxSSSSSX",
        "XSxxSxSxxSSX",
        "XSSSSxSSSSSX",
        "XXXXXvXXXXXX",
    ], 6, 9)
    return finish_sign(c)


# ---------------------------------------------------------------- the shrine, the mansion, the smithy

def sun_emblem():
    """Pelor's sun: a gold disc with eight rays, for the shrine's front (24x24)."""
    c = C(24, 24)
    cx, cy = 12, 12
    for y in range(24):
        for x in range(24):
            px, py = x + 0.5, y + 0.5
            d = math.hypot(px - cx, py - cy)
            a = math.degrees(math.atan2(py - cy, px - cx)) % 45
            ray = d <= 10.5 and (a < 7 or a > 38)
            if d <= 6:
                k = "Q"
                if px + py < cx + cy - 3:
                    k = "P"
                if px + py < cx + cy - 7:
                    k = "S"
                if px + py > cx + cy + 5:
                    k = "R"
                c.set(x, y, k)
            elif ray and d > 6.8:
                c.set(x, y, "P" if px + py < cx + cy else "Q")
    c.outline()
    return c


def banner():
    """Lady Rowena's banner: deep red, a gold sea-star, a swallowtail; hangs from a gold rod on the mansion's wall."""
    c = C(24, 24)
    for x in range(5, 19):
        c.set(x, 1, "R")
    c.set(5, 1, "P"); c.set(18, 1, "P")
    for y in range(2, 22):
        for x in range(7, 17):
            tail = y >= 18 and 10 <= x <= 13 and (y - 18) >= min(x - 9, 14 - x) - 1
            if tail:
                continue
            k = "z"
            if x == 7:
                k = "A"
            elif x == 16:
                k = "y"
            elif x in (10, 11) and y % 5 != 0:
                k = "A"
            c.set(x, y, k)
    c.stamp(["..Q..", ".QPQ.", "QPSPQ", ".QPQ.", "Q.Q.Q"], 10, 7)
    c.outline()
    return c


def chimney():
    """The forge chimney, 24x32, for a roof cell: a stone stack with an ember glow and a puff of smoke."""
    c = C(24, 32)
    for y in range(13, 30):
        for x in range(8, 16):
            k = "p"
            if (y - 13) % 4 == 3:
                k = "o"
            elif (x + ((y - 13) // 4) * 2) % 5 == 0:
                k = "o"
            elif x == 8:
                k = "q"
            elif x == 15:
                k = "o"
            c.set(x, y, k)
    for x in range(7, 17):
        c.set(x, 12, "r"); c.set(x, 13, "q")
    c.set(7, 13, "q"); c.set(16, 13, "o")
    for x in range(9, 15):
        c.set(x, 12, "B" if x in (10, 13) else ("P" if x in (11, 12) else "A"))
    m = c.mask()
    c.outline(m)
    smoke = [(12, 8, 2.6), (14, 5, 2.2), (11, 2, 1.8)]
    for (sx, sy, r) in smoke:
        for y in range(24):
            for x in range(24):
                d = math.hypot(x + 0.5 - sx, y + 0.5 - sy)
                if d <= r and c.get(x, y) == ".":
                    c.set(x, y, "s" if (x + 0.5 - sx) + (y + 0.5 - sy) < -0.5 else ("r" if d < r - 0.8 else "q"))
    return c


def anvil():
    """Hrothgar's anvil on a stump, 24x24, to stand outside the smithy."""
    c = C(24, 24)
    for y in range(14, 22):
        for x in range(7, 17):
            k = "M" if x < 9 else ("L" if x < 15 else "J")
            if y == 14:
                k = "N" if x % 3 else "O"
            c.set(x, y, k)
    c.stamp([
        "rrrrrrrrrrrrqq..",
        ".qqqqqqqqqqqqqo.",
        "...ooqqqqqqoo...",
        ".....oqqqqo.....",
        ".....oqqqqo.....",
        "....ooooooo.....",
    ], 3, 8)
    c.set(4, 8, "s"); c.set(5, 8, "s")
    c.outline()
    c.set(18, 7, "B"); c.set(19, 6, "P")
    return c


def barrels():
    """Two barrels, 24x24, for the tavern's door."""
    c = C(24, 24)
    for (x0, y0) in ((3, 8), (12, 6)):
        for y in range(y0, y0 + 14):
            for x in range(x0, x0 + 9):
                if (x - x0 in (0, 8)) and (y - y0 in (0, 13)):
                    continue
                k = "N" if x - x0 < 2 else ("M" if x - x0 < 6 else "L")
                if (y - y0) in (2, 11):
                    k = "o" if x - x0 > 1 else "q"
                c.set(x, y, k)
        for x in range(x0 + 1, x0 + 8):
            c.set(x, y0, "O" if x < x0 + 4 else "N")
            c.set(x, y0 + 1, "L")
    c.outline()
    return c


NETS = [  # two poles (ink, lit N, shade L), the head rope with its knots, the mesh sagging between them, cork floats
    "..##..............##....",
    ".#ON#............#ON#...",
    ".#NL#............#NL#...",
    ".#NLvwwvwwvwwvwwvwNL#...",
    ".#NLw.w.w.w.w.w.w.NL#...",
    ".#NL.v.v.v.v.v.v.vNL#...",
    ".#NLw.w.w.w.w.w.w.NL#...",
    ".#NL.v.v.v.v.v.v.vNL#...",
    ".#NLv.w.w.w.w.w.wvNL#...",
    ".#NL#v.v.v.v.v.v.#NL#...",
    ".#NL##vw.w.w.w.v##NL#...",
    ".#NL#.#vv.v.v.vv#.NL#...",
    ".#NL#.#BC#vvvv#B#.NL#...",
    ".#NL#..##BC##BC##.NL#...",
    ".#NL#....##..##...NL#...",
    ".#NL#.............NL#...",
    ".#NL#.............NL#...",
    ".#NL#.............NL#...",
    ".#NL#.............NL#...",
    ".#NL#.............NL#...",
    ".#ML#.............ML#...",
    "#bbbb#...........#bbbb#.",
    ".####.............####..",
    "........................",
]


def nets():
    """A fisherman's net hung to dry between two poles, 24x24: the head rope tied to the poles, the mesh sagging in a
    curve, cork floats along its foot, the poles' feet in the grass. Drawn by hand (Q-36, playtest note 5): the first
    net read as a sign board."""
    c = C(24, 24)
    c.stamp(NETS, 0, 0)
    return c


OBJECTS = {
    "well": (well, "the central well in the round square (24x32; blocks its cell)"),
    "boat": (boat, "a rowboat moored bow-west (two cells: x and x+1)"),
    "sign-tavern": (sign_tavern, "Dirty Gerty's hanging sign, a tankard (on the wall cell beside the door)"),
    "sign-bakery": (sign_bakery, "the bakery's hanging sign, a loaf"),
    "sign-smithy": (sign_smithy, "Hrothgar's hanging sign, an anvil"),
    "sign-library": (sign_library, "Sombra's library's hanging sign, an open book"),
    "sun-emblem": (sun_emblem, "Pelor's gold sun, for the shrine's front (on the wall or roof cell above the door)"),
    "banner": (banner, "Lady Rowena's red banner with a gold sea-star (on the mansion's wall)"),
    "chimney": (chimney, "the forge chimney with an ember glow and smoke (24x32, on a roof cell)"),
    "anvil": (anvil, "an anvil on a stump, outside the smithy"),
    "barrels": (barrels, "two barrels, by the tavern"),
    "nets": (nets, "a net drying on poles, by the cottages"),
}


def build():
    import coast  # D-188: the world map's signpost (coast.py)
    out = {}
    for oid, (fn, note) in list(OBJECTS.items()) + list(coast.OBJECTS.items()):
        cv = fn()
        out[oid] = {"canvas": cv, "note": note}
    return out


def write_png(oid, cv, scale=1):
    """out/obj-<id>.png, for the master review sheet (tools/art-review/status.json)."""
    from PIL import Image
    im = Image.new("RGBA", (cv.w, cv.h), (0, 0, 0, 0))
    for y, r in enumerate(cv.rows()):
        for x, ch in enumerate(r):
            if ch != ".":
                v = PAL[ch]
                im.putpixel((x, y), ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out, exist_ok=True)
    im.save(os.path.join(out, "obj-%s.png" % oid))


if __name__ == "__main__":
    for oid, d in build().items():
        cv = d["canvas"]
        keys = {ch for r in cv.rows() for ch in r if ch != "."}
        assert keys <= set(PAL), (oid, keys - set(PAL))
        print("%-13s %dx%d %2d colours" % (oid, cv.w, cv.h, len(keys)))
        if "--png" in sys.argv:
            write_png(oid, cv)
