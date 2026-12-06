"""Chapter 3's Restful Lily, Inside Manor (D-405, D-406, D-419): its indoor tiles and its map (DRAFTS, not wired).

    python3 -I ch3_manor.py tiles   # drafts/ch3/lily/indoor/*.json, .snaps/art/ch3/lily-indoor-tiles-pass1.png
    python3 -I ch3_manor.py map     # drafts/ch3/lily/inside-manor.json, .snaps/art/ch3/lily-inside-manor-pass1.png

The manor is a full bed and breakfast (D-419): a large common room, a sitting room with Morgana's portraits, the
entrance hall the front door opens into with the courtyard off it (D-406), and the spa; pale marble, cream walls with
teal trim, teal rugs, warm wood, ferns, the glamour's polish. Roofless like the rest of the Lily (D-419), so the rooms
are seen from above as a cutaway: each wall shows its cream top and, where it runs east to west, its face one square
tall (the space is a battle map's). Along its south edge the front lawn, the low brick wall and the wrought iron arch
(D-419), the arch the coast road's way in (D-406).

Shared pieces come from ch3_lily.py (read through it, never redrawn): the manor's wall top (mnTop), the courtyard's
marble and its door, the spring's water and steps (the spa's bath), the yards' lawn, gravel, beds, low hedges and
topiary, and the low brick wall's cap and courses. Drawn as the other Chapter 3 maps are: hand-written rows at
hand-chosen coordinates; furniture drawn on a canvas, outlined, its shadow down and to the right, then set on its floor.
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
import ch3_lily as L  # noqa: E402  (the Lily's outdoor and courtyard tiles)

PASS = 1
SOURCE = "tools/art-tiles/ch3_manor.py (Chapter 3 draft, pass %d; D-405, D-406, D-419)" % PASS
OUT = os.path.join(L.OUT, "indoor")


def canvas_onto(base, c, ox=0, oy=0):
    return L.onto(base, c, ox, oy)


def split(c, base_fn, n):
    """A canvas n squares wide, cut into n tiles, each set on its own floor."""
    return [canvas_onto(base_fn(i), c, i * N, 0) for i in range(n)]


# ================================================================ the walls' faces, inside: cream, teal-trimmed
# 3/4 view: a wall running east to west shows its cream top (mnTop, the square above) and its face (this square):
# the teal cornice under the coping, striped cream paper, a teal chair rail, a teal panelled dado, the skirting.
def face_in(v=0):
    t = T("Ж")
    for x in range(N):
        for y, c in ((0, "Ц"), (1, "Й"), (2, "И"), (3, "З")):
            t.set(x, y, c)
        for y in range(4, 16):
            if x % 6 == 2:
                t.set(x, y, "Б")                                       # the paper's stripes
            elif x % 6 == 3 and y % 2 == 0:
                t.set(x, y, "Б")
        t.set(x, 16, "Ц")
        t.set(x, 17, "И")
        for y in range(18, 22):                                        # the dado: teal panels, lit upper left
            k = x % 8
            if k == 7 or y == 21:
                c = "И"
            elif k == 0 or y == 18:
                c = "Ц"
            else:
                c = "Й"
            t.set(x, y, c)
        t.set(x, 22, "Й")
        t.set(x, 23, "И")
    if v == 1:                                                         # a brass sconce, its candle lit
        K.put(t, [".P.", "PSP", ".S.", ".Б.", "QQR", ".R."], 10, 6)
    return t


def window_in():
    """A tall window in the north wall: daylight and the yard's green through the glass, cream curtains drawn back
    and tied, a teal pelmet."""
    t = face_in(0)
    for y in range(4, 22):
        for x in range(7, 17):
            if x in (7, 16) or y in (4, 21):
                c = "И"
            elif x in (11, 12) or y == 9:
                c = "Й"                                                # the mullion, the transom
            elif y < 12:
                c = "I" if (x + y) % 7 == 0 else "H"                    # sky
            else:
                c = "e" if (x * 3 + y) % 5 == 0 else "d" if y < 17 else "c"   # the yard's hedge beyond
            t.set(x, y, c)
    for (x0, side) in ((4, -1), (17, 1)):                              # the curtains, gathered at the sides
        for y in range(4, 22):
            for i in range(3):
                x = x0 + i
                w = 2 if y in (12, 13) else 3                          # tied back
                if (side < 0 and i >= w) or (side > 0 and i < 3 - w):
                    continue
                t.set(x, y, "Б" if (i + (side > 0)) % 2 == 0 else "З")
        t.set(x0 + 1, 12, "Й")
    for x in range(3, 21):
        t.set(x, 3, "Й")                                               # the pelmet
    return t


# Morgana's portraits (D-419): small framed pictures in the sitting room. What each shows is the user's (the player
# examines each one); at this size each is only a gilt frame round a dark varnished picture with a pale figure in it,
# each frame and colouring its own so the three can be told apart.
PORTRAITS = [
    # (frame x0, y0, w, h), the picture's ground and its lit ground, the figure's colours (lit, shade)
    ((6, 4, 12, 12), "И", "Й", "Б", "З"),
    ((5, 5, 14, 10), "y", "z", "x", "v"),
    ((7, 4, 10, 12), "a", "b", "w", "u"),
]


def portrait(i):
    t = face_in(0)
    (x0, y0, w, h), g, g2, lit, sh = PORTRAITS[i]
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            e = min(x - x0, y - y0, x0 + w - 1 - x, y0 + h - 1 - y)
            if e == 0:
                c = "P" if (x == x0 or y == y0) else "R"               # the gilt, lit upper left
            elif e == 1:
                c = "Q"
            else:
                c = g2 if (y - y0) < h // 2 and (x + y) % 3 == 0 else g
            t.set(x, y, c)
    cx = x0 + w // 2
    head = y0 + 3
    if i == 1:                                                         # the landscape one: two small figures
        for fx in (cx - 3, cx + 2):
            t.set(fx, head + 1, lit)
            t.set(fx, head + 2, sh)
            t.set(fx, head + 3, sh)
    else:
        for (dx, dy, c) in ((-1, 0, lit), (0, 0, lit), (-1, 1, lit), (0, 1, sh)):
            t.set(cx + dx, head + dy, c)
        for y in range(head + 2, y0 + h - 2):
            half = 1 + (y - head - 2)
            for x in range(cx - 1 - half, cx + half):
                if x0 + 2 <= x <= x0 + w - 3:
                    t.set(x, y, lit if x < cx - 1 else sh)
    for x in range(x0 + 1, x0 + w + 1):                                # its shadow on the paper
        if y0 + h < 16:
            t.set(x, y0 + h, "З")
    for y in range(y0 + 1, y0 + h + 1):
        if x0 + w < N:
            t.set(x0 + w, y, "З")
    return t


# ================================================================ the facade, outside: the front the road arrives at
def face_out(v=0):
    """The manor's front face in daylight: the teal cornice, cream stucco, a teal string course, the plinth."""
    t = T("Ж")
    for x in range(N):
        for y, c in ((0, "Ц"), (1, "Й"), (2, "И"), (3, "З")):
            t.set(x, y, c)
        t.set(x, 4, "Б")
        t.set(x, 20, "Й")
        for y in (21, 22):
            t.set(x, y, "З")
        t.set(x, 23, "И")
    for (x, y) in [((7 * k + 5 * v) % N, 6 + (k * 5) % 12) for k in range(5)]:
        t.set(x, y, "Б")
    return t


def window_out():
    """A front window: teal shutters folded open, the glass catching the sky, a window box of roses under it."""
    t = face_out(0)
    for y in range(5, 17):
        for x in range(7, 17):
            if x in (7, 16) or y in (5, 16):
                c = "И"
            elif x in (11, 12) or y == 10:
                c = "Й"
            else:
                c = "H" if (x - 7) + (y - 5) < 6 else "G" if (x + y) % 4 else "F"
            t.set(x, y, c)
    for (x0, x1) in ((3, 6), (17, 20)):                                # the shutters, louvred
        for y in range(5, 17):
            for x in range(x0, x1 + 1):
                c = "И" if x in (x0, x1) or y in (5, 16) else "Ц" if y % 2 else "Й"
                t.set(x, y, c)
    for x in range(5, 19):                                             # the window box
        t.set(x, 18, "M" if x > 5 else "L")
        t.set(x, 19, "L")
    for x in range(5, 19):                                             # roses spilling over it
        t.set(x, 17, "W" if x % 3 == 0 else "c" if x % 3 == 1 else "A")
        if x % 4 == 1:
            t.set(x, 16, "W")
    return t


# ================================================================ the doors: open, a leaf swung back each side
def door_open(side, ground):
    """One half of a doorway in an east-west wall's face (the back door, the front door): the threshold running
    through, the teal frame, the wooden leaf swung back against the frame."""
    t = ground.copy()
    xs = range(N)
    for y in range(N):
        for x in xs:
            k = x if side == "w" else N - 1 - x
            if k == 0:
                c = "И"
            elif k == 1:
                c = "Ц" if side == "w" else "Й"
            elif k == 2:
                c = "Й" if side == "w" else "И"
            elif 3 <= k <= 7 and y >= 2 + (k - 3) // 2 and y <= 21 - (k - 3) // 2:
                kk = k - 3
                c = "L" if kk == 0 else "N" if kk == 4 else "M"
                if kk in (1, 3) and y in (6, 7, 14, 15):
                    c = "L"                                            # the leaf's panels
                if kk == 3 and y == 11:
                    c = "P"                                            # its handle
            elif 8 <= k <= 9 and 4 <= y <= 21:
                c = "r" if k == 8 else ground.get(x, y)                 # the leaf's shadow
            else:
                continue
            t.set(x, y, c)
    return t


# ================================================================ the floors: warm wood, teal rugs
def wood(v=0):
    """Polished warm wood: boards running east to west, four to a square, staggered joints, a little grain."""
    t = T("M")
    for b in range(4):
        y0 = b * 6
        j = (K.hsh(b, v, 61) % 18) + 3
        for x in range(N):
            t.set(x, y0 + 5, "L")
            if x % 7 == (b * 3 + v) % 7 and K.hsh(x, b, v, 62) % 3 == 0:
                t.set(x, y0 + 2, "L")
                t.set(x + 1, y0 + 2, "L", wrap=True)
            if K.hsh(x, b, v, 63) % 9 == 0:
                t.set(x, y0 + 1, "N")
        for y in range(y0, y0 + 5):
            t.set(j, y, "L")
            t.set(j + 1, y0, "N")
    return t


def wood_shadow():
    return tl.side_rows("n", lambda i: ["J", "L"] + (["L"] if i % 2 else []))


def rug(v=0):
    """A teal rug: a trellis of darker teal, a light dot in each diamond."""
    t = T("Й")
    for y in range(N):
        for x in range(N):
            d = abs((x % 8) - 3.5) + abs((y % 8) - 3.5)
            if d >= 3.5:
                t.set(x, y, "И")
            elif d <= 0.5 + (v % 2):
                t.set(x, y, "Ц")
    return t


def rug_edge(side):
    """The rug's border: a dark edge, a cream band, a dark line; fringed at its north and south ends."""
    def keys(i):
        ks = ["И", "Б", "Ж", "И"]
        if side in "ns" and i % 2:
            ks[0] = "Ж"
        return ks
    return tl.side_rows(side, keys)


# ================================================================ furniture (drawn on a canvas, outlined, set down)
def ellipse_fill(c, cx, cy, rx, ry, fn):
    for y in range(c.h):
        for x in range(c.w):
            u, w = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if u * u + w * w <= 1:
                c.set(x, y, fn(x, y, u, w))


def lily(c, x, y):
    """A white lily on its stem: the Lily's own flower."""
    c.stamp([".S.", "SIS", ".d."], x - 1, y)


def table():
    """A round breakfast table, a cream cloth to the floor, a teal vase with a lily; a chair each side."""
    c = ob.C(N, N)
    for (x0, d) in ((1, 1), (17, 1)):                                  # the chairs, seen side on
        for y in range(5, 19):
            for x in range(x0, x0 + 6):
                k = x - x0
                if y < 12 and k in ((0, 1) if x0 < 12 else (4, 5)):
                    c.set(x, y, "N" if k in (0, 4) else "L")           # the back
                elif 12 <= y <= 13:
                    c.set(x, y, "Ц" if y == 12 else "Й")               # the seat cushion
                elif y >= 14 and k in (0, 5):
                    c.set(x, y, "L")                                   # the legs
    ellipse_fill(c, 12, 10.5, 7.5, 5, lambda x, y, u, w: "S" if u + w < -0.9 else "Б" if w < 0.55 else "Ж")
    for y in range(14, 20):                                            # the cloth falling to the floor
        half = 7 if y < 19 else 6.5
        for x in range(N):
            u = x + 0.5 - 12
            if abs(u) <= half:
                c.set(x, y, "Й" if y == 19 else "З" if (x % 3 == 0 or u > 4) else "Ж")
    c.stamp(["ЦЙ", "ЙИ"], 11, 9)                                        # the vase
    lily(c, 12, 6)
    c.set(10, 8, "d")
    c.outline()
    L.shadow_on(c, None, "L", dx=2, dy=1)
    return c


def armchair():
    """A teal armchair, seen side on facing east: its high back on the west, the seat, the near arm rolled."""
    c = ob.C(N, N)
    for y in range(3, 19):                                             # the back
        for x in range(4, 9):
            if y == 3 and x in (4, 8):
                continue
            c.set(x, y, "Ц" if x == 4 or y == 3 else "И" if x == 8 else "Й")
    for y in range(8, 11):                                             # the far arm
        for x in range(9, 18):
            c.set(x, y, "Ц" if y == 8 else "И")
    for y in range(11, 15):                                            # the seat
        for x in range(9, 19):
            c.set(x, y, "Ц" if y == 11 else "Й")
    for y in range(14, 19):                                            # the near arm, rolled at its end
        for x in range(5, 20):
            c.set(x, y, "Ц" if y == 14 else "И" if y == 18 else "Й")
    c.stamp(["ЦЦ", "ЦЙ", "ЙИ"], 18, 14)
    for (x, y) in ((6, 19), (6, 20), (18, 19), (18, 20)):
        c.set(x, y, "J")
    c.outline()
    L.shadow_on(c, None, "L", dx=2, dy=1)
    return c


def sofa():
    """A teal sofa three squares long, its back to the viewer (it faces north, to the tea table): the rolled top of
    the back, the back's tufted fabric, the rolled arms at its ends, a wooden plinth and legs."""
    c = ob.C(3 * N, N)
    x0, x1 = 3, 3 * N - 4
    for y in range(7, 20):
        for x in range(x0, x1 + 1):
            if y <= 8:
                c.set(x, y, "Ц" if y == 7 else "Й")
            elif y <= 17:
                c.set(x, y, "И" if (x - x0) % 12 == 6 and y in (11, 15) else "Й")
            else:
                c.set(x, y, "M" if y == 18 else "L")
    for xa in (x0, x1 - 5):                                            # the arms, a little proud of the back
        for y in range(5, 18):
            for x in range(xa, xa + 6):
                k = x - xa
                c.set(x, y, "Ц" if y == 5 or k == 0 else "И" if k == 5 else "Й")
    for x in (x0 + 1, x1 - 1, x0 + 34, x0 + 35):
        c.set(x, 20, "J")
    c.outline()
    L.shadow_on(c, None, "L", dx=2, dy=1)
    return c


def tea_table():
    """A low round wooden table on the sitting room's rug: a cream teapot, two cups."""
    c = ob.C(N, N)
    ellipse_fill(c, 12, 11, 8, 4.5, lambda x, y, u, w: "O" if u + w < -0.8 else "N" if w < 0.5 else "M")
    for y in range(15, 18):
        for x in range(5, 20):
            if abs(x + 0.5 - 12) <= 7 - (y - 15):
                c.set(x, y, "L" if y > 15 else "M")
    for x in (7, 17):
        c.set(x, 18, "J")
        c.set(x, 19, "J")
    c.stamp(["..Б..", ".БББ.", "БSББЗ", "БББЖЗ", ".ЖЖЗ."], 7, 7)              # the teapot
    c.set(12, 9, "Ж")
    c.set(6, 9, "Б")
    c.stamp(["S", "Ж"], 14, 11)                                         # cups
    c.stamp(["S", "Ж"], 16, 9)
    c.outline()
    L.shadow_on(c, None, "И", dx=2, dy=1)
    return c


FRONDS = [(-160, 9, 0.5), (-135, 10, 0.25), (-112, 10, 0.1), (-90, 10, 0.0), (-68, 10, 0.1), (-45, 10, 0.25),
          (-20, 9, 0.5), (-178, 7, 0.9), (2, 7, 0.9)]


def fern():
    """A big fern in a cream pot banded in teal: fronds arching up and out, lit on the upper left."""
    c = ob.C(N, N)
    for y in range(15, 22):                                            # the pot
        half = 4 if y < 20 else 3
        for x in range(12 - half, 12 + half):
            c.set(x, y, "Й" if y == 17 else "Б" if x < 10 else "З" if x > 13 else "Ж")
    for x in range(7, 17):
        c.set(x, 15, "Б" if x < 12 else "Ж")
    for (ang, ln, droop) in FRONDS:
        a = math.radians(ang)
        for s in range(1, ln + 1):
            f = s / ln
            x = 12 + math.cos(a) * s
            y = 14 + math.sin(a) * s + droop * s * s * 0.35
            xi, yi = int(round(x)), int(round(y))
            lit = math.cos(a) < 0.1
            c.set(xi, yi, "c")
            if f < 0.9:                                                # leaflets either side of the stem
                px, py = -math.sin(a), math.cos(a)
                for sd in (-1, 1):
                    c.set(int(round(x + px * sd)), int(round(y + py * sd)),
                          ("e" if lit and sd < 0 else "d") if s % 2 else "b")
    c.outline()
    return c


def desk():
    """The reception desk, two squares, its front to the hall: polished wood with a teal inlay, a ledger open on it,
    a brass bell, a teal vase of the Lily's lilies."""
    c = ob.C(2 * N, N)
    x0, x1 = 2, 2 * N - 3
    for y in range(6, 21):
        for x in range(x0, x1 + 1):
            if y == 6:
                c.set(x, y, "O")
            elif y <= 9:
                c.set(x, y, "N")
            elif y == 10:
                c.set(x, y, "L")
            elif y in (12, 18):
                c.set(x, y, "Й")
            elif (x - x0) % 11 == 0 and y < 20:
                c.set(x, y, "L")
            else:
                c.set(x, y, "L" if y == 20 else "M")
    for (x, y) in ((x0, 6), (x1, 6)):
        c.set(x, y, ".")
    c.stamp(["SSSrSSS", "SISrSIS", "qqqqqqq"], 8, 6)                    # the ledger, open
    c.stamp([".P.", "PQQ"], 21, 6)                                     # the bell
    c.stamp(["ЦЙ", "ЙИ", "ЙИ"], 34, 5)                                  # the vase
    lily(c, 33, 2)
    lily(c, 36, 1)
    c.set(35, 4, "d")
    c.outline()
    L.shadow_on(c, None, "r", dx=2, dy=1)
    return c


def lily_table():
    """The hall's centrepiece: a round polished table, a tall teal vase on it, a spray of the Lily's white lilies."""
    c = ob.C(N, N)
    ellipse_fill(c, 12, 15, 8.5, 4, lambda x, y, u, w: "O" if u + w < -0.8 else "N" if w < 0.45 else "M")
    for y in range(18, 22):
        for x in range(N):
            if abs(x + 0.5 - 12) <= (2.5 if y < 21 else 4):
                c.set(x, y, "L" if x >= 12 else "M")
    for y in range(7, 16):                                             # the vase
        half = 2.5 if y in (7, 8) else 3.5 if y < 14 else 3
        for x in range(N):
            u = x + 0.5 - 12
            if abs(u) <= half:
                c.set(x, y, "Ц" if u < -1 else "И" if u > 1.5 else "Й")
    for (x, y) in ((9, 4), (12, 2), (15, 4), (7, 7), (17, 7), (11, 5)):
        lily(c, x, y)
    for (x, y) in ((10, 6), (13, 6), (14, 5), (8, 9), (16, 9), (12, 5)):
        c.set(x, y, "c")
    c.outline()
    L.shadow_on(c, None, "r", dx=2, dy=1)
    return c


def lounger():
    """A teak lounger in the spa, its head raised to the north, a cream towel rolled on it."""
    c = ob.C(N, N)
    for y in range(2, 21):
        for x in range(6, 18):
            if x in (6, 17) or y in (2, 20):
                c.set(x, y, "N" if x == 6 or y == 2 else "L")          # the teak frame
            elif y == 9:
                c.set(x, y, "З")                                       # where the back is raised
            else:
                stripe = ((y - 3) // 2) % 2 if y < 9 else ((y - 10) // 2) % 2
                c.set(x, y, ("Й" if stripe else "Б") if x < 16 else ("И" if stripe else "Ж"))
    c.stamp(["SSSSSSББ", "БББББЖЖЗ"], 8, 4)                              # a towel rolled at the head
    for (x, y) in ((7, 21), (16, 21)):
        c.set(x, y, "J")
    c.outline()
    L.shadow_on(c, None, "r", dx=2, dy=1)
    return c


# ================================================================ the front: the low brick wall and the iron arch
def wall_s(kind):
    """The low brick wall along the grounds' south edge (kind s), and its corners (sw, se): the lawn inside, the cap,
    the brick face (the wall's south face, the side the road sees), the wild grass outside."""
    t = T()
    for y in range(N):
        for x in range(N):
            c = L.stripe(x)
            if y > 18:
                c = "c" if y < 21 and (kind != "sw" or x > 4) and (kind != "se" or x < 19) else L.outside(x, y)
            elif kind == "s" or (kind == "sw" and x > 8) or (kind == "se" and x < 15):
                c = c if y < 5 else "#" if y == 5 else L.cap_n(x, y) if y < 9 else L.brick_face(x, y) if y < 18 \
                    else "#"
            elif kind == "sw":
                c = L.outside(x, y) if x < 4 else "#" if x == 4 or (y == 18) else \
                    (L.cap_w(x, y, 5) if y < 9 else L.brick_face(x, y)) if y < 18 else "#"
            elif kind == "se":
                c = L.outside(x, y) if x > 19 else "#" if x == 19 or (y == 18) else \
                    (L.cap_w(x, y, 15) if y < 9 else L.brick_face(x, y)) if y < 18 else "#"
            t.set(x, y, c)
    return t


def arch_canvas():
    """The wrought iron arch over the gap in the front wall (two squares wide, a square tall over the wall's line):
    brick piers ending the wall each side, an iron post on each, the arch between them, scrolls under it, a finial.
    48 x 48: the top half over the path inside, the bottom half the gap itself."""
    c = ob.C(2 * N, 2 * N)
    for (xa, xb) in ((0, 4), (43, 47)):                                # the piers, a little taller than the wall
        for y in range(26, 43):
            for x in range(xa, xb + 1):
                if y == 26 or y == 42 or x in (xa, xb):
                    c.set(x, y, "#")
                elif y < 30:
                    c.set(x, y, "Ъ" if y == 27 else "Щ" if y == 28 else "Ч")
                else:
                    c.set(x, y, L.brick_face(x, y - 21))
    for (x, lit) in ((5, True), (41, True)):                           # the posts
        for y in range(10, 43):
            c.set(x, y, "o" if lit else "n")
            c.set(x + 1, y, "n")
        c.stamp(["nnn", "non"], x - 1, 8)
    for x in range(6, 42):
        u = (x + 0.5 - 24) / 18.0
        top = int(round(6 + 5 * u * u))
        c.set(x, top, "o" if x < 24 else "n")
        c.set(x, top + 1, "n")
    for (x0, flip) in ((7, False), (31, True)):                        # the scrolls under the arch
        rows = ["nnnn......", "n..on.....", "n.on.n....", ".nn..n....", ".....n....", "......nnn."]
        if flip:
            rows = [r[::-1] for r in rows]
        c.stamp(rows, x0, 12)
    c.stamp(["..n..", ".non.", "..n..", ".n.n."], 22, 1)                 # the finial
    return c


def arch(part):
    """part: topW, topE (the crown, over the gravel inside), W, E (the gap itself)."""
    c = arch_canvas()
    ox = 0 if part in ("topW", "W") else N
    oy = 0 if part.startswith("top") else N
    return canvas_onto(L.path(1 if ox else 0), c, ox, oy)


# ================================================================ the set
FACES = L.MN_FACES
OPEN_DOORS = ["mnDoorW", "mnDoorE"]
RUGS = ["mnRug", "mnTeaTable"]
WOODS = ["mnWood", "mnTable", "mnArmchairE", "mnArmchairW", "mnSofaW", "mnSofaM", "mnSofaE", "mnFern"]
SHADED = FACES + ["mnTop"]


def face_ends(side, kind):
    """A face's end: against a wall top, the inside corner's shade; against a doorway, the door frame (teal)."""
    if kind == "corner":
        return tl.side_rows(side, lambda i: (["#", "З"] if i >= 4 else ["#", "И"]) if i < 22 else ["#", "И"])
    return tl.side_rows(side, lambda i: ["#", "Ц" if side == "w" else "И", "Й"] if i >= 0 else [])


def build_indoor():
    S_ = {}
    fe = [{"side": s, "when": ["mnTop"], "rows": face_ends(s, "corner").rows()} for s in "we"] + \
         [{"side": s, "when": ["cyMarble"], "rows": face_ends(s, "jamb").rows()} for s in "we"]
    S_["mnFace"] = {"variants": [face_in(0), face_in(0), face_in(1)], "edges": fe,
                    "note": "the face of a wall inside the manor: cream striped paper, the teal cornice, chair rail "
                            "and panelled dado; one in three has a brass sconce (blocked)"}
    S_["mnWindow"] = {"variants": [window_in()], "edges": fe,
                      "note": "a tall window in the manor's north wall, curtains tied back (blocked)"}
    for i in range(3):
        S_["mnPortrait%d" % i] = {"variants": [portrait(i)], "edges": fe,
                                  "note": "one of Morgana's portraits on the sitting room's wall, a small gilt-framed "
                                          "picture (%d of 3) (blocked; the square below it is where it's examined)"
                                          % (i + 1)}
    S_["mnFaceOut"] = {"variants": [face_out(0), face_out(1)], "edges": fe,
                       "note": "the manor's front face, outside: cream stucco, teal cornice and string course (blocked)"}
    S_["mnWindowOut"] = {"variants": [window_out()], "edges": fe,
                         "note": "a front window: teal shutters folded open, a window box of roses (blocked)"}
    S_["mnDoorW"] = {"variants": [door_open("w", L.marble(0))],
                     "note": "a doorway in an east-west wall (the back door, the front door), its west half: the "
                             "marble threshold, the teal frame, the wooden leaf swung back (open)"}
    S_["mnDoorE"] = {"variants": [door_open("e", L.marble(1))], "note": "the doorway's east half (open)"}
    ws = [{"side": "n", "when": SHADED, "rows": wood_shadow().rows()}]
    S_["mnWood"] = {"variants": [wood(v) for v in range(3)], "edges": ws,
                    "note": "polished warm wood, boards running east to west (open)"}
    S_["mnRug"] = {"variants": [rug(0), rug(1)],
                   "edges": [{"side": s, "whenNot": RUGS, "rows": rug_edge(s).rows()} for s in "nwes"],
                   "note": "a teal rug, its cream border; the runners and the sitting room's rug (open)"}
    S_["mnTable"] = {"variants": [canvas_onto(wood(0), table())], "edges": ws,
                     "note": "a round breakfast table, a cream cloth, a lily in a teal vase, a chair each side "
                             "(blocked)"}
    a = canvas_onto(wood(1), armchair())
    S_["mnArmchairE"] = {"variants": [a], "edges": ws, "note": "a teal armchair facing east (blocked)"}
    S_["mnArmchairW"] = {"variants": [canvas_onto(wood(2), mirror(armchair()))], "edges": ws,
                         "note": "a teal armchair facing west (blocked)"}
    for i, part in enumerate(("W", "M", "E")):
        S_["mnSofa" + part] = {"variants": [split(sofa(), wood, 3)[i]], "edges": ws,
                               "note": "the sitting room's teal sofa, three squares, its back to the viewer, (%s) "
                                       "(blocked)" % {"W": "west end", "M": "middle", "E": "east end"}[part]}
    S_["mnTeaTable"] = {"variants": [canvas_onto(rug(0), tea_table())],
                        "edges": [{"side": s, "whenNot": RUGS, "rows": rug_edge(s).rows()} for s in "nwes"],
                        "note": "a low tea table on the sitting room's rug, a teapot and two cups (blocked)"}
    S_["mnFern"] = {"variants": [canvas_onto(wood(0), fern())], "edges": ws,
                    "note": "a big fern in a cream pot banded in teal, on the wood (rough, plant cover)"}
    S_["mnFernM"] = {"variants": [canvas_onto(L.marble(2), fern())],
                     "edges": [{"side": "n", "when": SHADED, "rows": L.contact_shadow().rows()}],
                     "note": "the fern on the marble (rough, plant cover)"}
    dk = split(desk(), lambda i: L.marble(i), 2)
    S_["mnDeskW"] = {"variants": [dk[0]], "note": "the reception desk, its west half: a ledger, a brass bell (blocked)"}
    S_["mnDeskE"] = {"variants": [dk[1]], "note": "the desk's east half: a teal vase of lilies (blocked)"}
    S_["mnLilyTable"] = {"variants": [canvas_onto(L.marble(1), lily_table())],
                         "edges": [{"side": "n", "when": SHADED, "rows": L.contact_shadow().rows()}],
                         "note": "the hall's round table, a tall teal vase of white lilies on it (blocked)"}
    S_["mnLounger"] = {"variants": [canvas_onto(L.marble(3), lounger())],
                       "note": "a teak lounger in the spa, a cream towel rolled on it (blocked)"}
    for k in ("s", "sw", "se"):
        S_["lyWall" + k.upper()] = {"variants": [wall_s(k)],
                                    "note": "the low brick wall along the grounds' south edge (%s): the lawn inside, "
                                            "its cap, its brick face, the wild grass outside (blocked)"
                                            % {"s": "its run", "sw": "the south-west corner",
                                               "se": "the south-east corner"}[k]}
    pe = [{"side": s, "whenNot": L.PATHS + L.TM_FLOORS, "rows": L.path_edge(s).rows()} for s in "we"]
    for part, tid, what in (("topW", "lyArchTopW", "the arch's crown, west: the post, the arch rising, the scroll"),
                            ("topE", "lyArchTopE", "the arch's crown, east: the finial, the post"),
                            ("W", "lyArchW", "the gap, west: the brick pier, the post, the gravel through"),
                            ("E", "lyArchE", "the gap, east")):
        S_[tid] = {"variants": [arch(part)], "edges": pe if part.startswith("top") else [],
                   "note": "the wrought iron arch in the front wall, the way out to the coast road: %s (open)" % what}
    return S_


def mirror(c):
    m = ob.C(c.w, c.h)
    for y in range(c.h):
        for x in range(c.w):
            m.set(c.w - 1 - x, y, c.get(x, y))
    return m


CLONE = {"mnFace": "wall", "mnWindow": "wall", "mnPortrait0": "wall", "mnPortrait1": "wall", "mnPortrait2": "wall",
         "mnFaceOut": "wall", "mnWindowOut": "wall", "mnDoorW": "door", "mnDoorE": "door", "mnWood": "floor",
         "mnRug": "floor", "mnTable": "fence", "mnArmchairE": "fence", "mnArmchairW": "fence", "mnSofaW": "fence",
         "mnSofaM": "fence", "mnSofaE": "fence", "mnTeaTable": "fence", "mnFern": "undergrowth",
         "mnFernM": "undergrowth", "mnDeskW": "fence", "mnDeskE": "fence", "mnLilyTable": "fence", "mnLounger": "fence", "lyWallS": "wall",
         "lyWallSW": "wall", "lyWallSE": "wall", "lyArchTopW": "gateArch", "lyArchTopE": "gateArch",
         "lyArchW": "gateArch", "lyArchE": "gateArch"}


def terrain_entries(S_i):
    terr, _ = K.terrain_defs()
    out = []
    for tid in S_i:
        c = CLONE[tid]
        e = {"id": tid, "tile": tid, "cloneOf": c, "kind": terr[c]["kind"]}
        if "cover" in terr[c]:
            e["cover"] = terr[c]["cover"]
        out.append(e)
    return out


def write_terrain(S_i):
    ents = terrain_entries(S_i)
    used = "".join(r for d in S_i.values() for v in d["variants"] for r in v.rows())
    out = {"status": "DRAFT, proposed terrain for Inside Manor's tiles (not in terrain.json): every entry a copy of "
                     "the Chapter 1 terrain in cloneOf (its kind and cover). tools/art-tiles/ch3_manor.py writes it",
           "palette": {k: "#%06X" % v for k, v in K.NEW.items() if k in used}, "terrain": ents}
    path_ = os.path.join(OUT, "_terrain.json")
    os.makedirs(OUT, exist_ok=True)
    with open(path_, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    K.clone_check(ents)
    return path_


def kit_all():
    kit, S_, cells, S_c = L.cy_kit()
    S_i = build_indoor()
    K.add(kit, S_i)
    return kit, S_, cells, S_c, S_i


# ================================================================ the map: Inside Manor (24 x 20)
LEGEND = {
    "W": "mnTop", "F": "mnFace", "V": "mnWindow", "P": "mnPortrait0", "Q": "mnPortrait1", "R": "mnPortrait2",
    "O": "mnFaceOut", "U": "mnWindowOut", "[": "mnDoorW", "]": "mnDoorE", "{": "mnDoorN", "}": "mnDoorS",
    "_": "cyMarble", ",": "mnWood", "r": "mnRug", "t": "mnTable", "a": "mnArmchairE", "A": "mnArmchairW",
    "s": "mnSofaW", "m": "mnSofaM", "S": "mnSofaE", "T": "mnTeaTable", "f": "mnFern", "g": "mnFernM",
    "k": "mnDeskW", "K": "mnDeskE", "i": "mnLilyTable", "l": "mnLounger", "~": "cyPool0", "-": "cySteps",
    ".": "lyLawn", "=": "lyPath", "h": "lyLowHedge", "b": "lyBed", "o": "lyTopiaryBall", "w": "lyWallW",
    "e": "lyWallE", "n": "lyWallS", "(": "lyWallSW", ")": "lyWallSE", "x": "lyArchW", "X": "lyArchE",
    "y": "lyArchTopW", "Y": "lyArchTopE",
}
MANOR = {
    "rows": [
        "WWWWWWWWWWW__WWWWWWWWWWW",
        "WFPFQFRFWFV[]VFVFFVFFVFW",
        "Wf,,,,,fWf,rr,,,,,,,,,fW",
        "W,,rrr,,W,,rr,t,,t,,t,,W",
        "W,arTrA,,,,rr,,,,,,,,,,W",
        "W,,rrr,,,,,rr,t,,t,,t,,W",
        "Wf,smS,,Wf,rr,,,,,,,,,fW",
        "WWWWWW__WWW__WWWWW__WWWW",
        "WFFFFF__FFF__FFWFF__FFFW",
        "{rrrrrrrrrrrr__Wg_____gW",
        "}rrrrrrrrrrrr__W_______W",
        "W__________rr____~~~~~_W",
        "W___i___kK_rr____~~-~~_W",
        "W__________rr__W_______W",
        "Wg_________rr_gWgl___lgW",
        "WWWWWWWWWWW__WWWWWWWWWWW",
        "OOUOOUOOUOO[]OOUOOUOOUOO",
        "w.bbb..o..h==h..o..bbb.e",
        "w.bbb.....hyYh.....bbb.e",
        "(nnnnnnnnnnxXnnnnnnnnnn)",
    ],
    "joins": [
        {"to": "lily-right-outside", "kind": "the back door, north to the path through the hedge (Right Outside's "
                                            "11-12,19)",
         "at": {"x": 11, "y": 0, "w": 2, "h": 1}, "arrive": {"x": 11, "y": 1, "facing": "down"}},
        {"to": "lily-courtyard", "kind": "the door in the west wall, out to the courtyard (the Courtyard's 23,9-10)",
         "at": {"x": 0, "y": 9, "w": 1, "h": 2}, "arrive": {"x": 1, "y": 9, "facing": "right"}},
        {"to": "coast-road", "kind": "the wrought iron arch in the front wall, south to the coast road (D-406; the "
                                     "road's 8-10,40)",
         "at": {"x": 11, "y": 19, "w": 2, "h": 1}, "arrive": {"x": 11, "y": 18, "facing": "up"}},
    ],
}
PORTRAIT_SQUARES = [(2, 2), (4, 2), (6, 2)]      # where each portrait is examined from: the square below it


def grid():
    rows = MANOR["rows"]
    assert len(rows) == 20 and all(len(r) == 24 for r in rows), [(i, len(r)) for i, r in enumerate(rows)]
    return [[LEGEND[ch] for ch in r] for r in rows]


def anim():
    return dict(L.CY_ANIM)


def render(kit, g, frame=0):
    return K.render(kit, g, anim(), frame)


def all_entries(S_, cells, S_c, S_i):
    ents = {e["id"]: e for e in L.terrain_entries(S_, cells)}
    ents.update({e["id"]: e for e in L.cy_terrain_entries(S_c)})
    ents.update({e["id"]: e for e in terrain_entries(S_i)})
    return ents


def checks(g, S_, cells, S_c, S_i):
    ents = all_entries(S_, cells, S_c, S_i)
    used = []
    for row in g:
        for t in row:
            if L.cy_terrain_id(t) not in used:
                used.append(L.cy_terrain_id(t))
    extra = [ents[u] for u in used]
    tg = [[L.cy_terrain_id(t) for t in row] for row in g]
    a = MANOR["joins"][2]["arrive"]
    lines, seen = K.walk_check(tg, extra, "Inside Manor", start=(a["x"], a["y"]))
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
    lines.append("  water (the spa's bath): %d squares; a flyer crosses it, no one on foot stands in it" % len(water))
    blocked_furn = [(x, y) for y in range(20) for x in range(24) if CLONE.get(g[y][x]) == "fence"]
    lines.append("  furniture blocking: %d squares (tables, chairs, the sofa, the desk, loungers)" % len(blocked_furn))
    arr = [(j["to"], (j["arrive"]["x"], j["arrive"]["y"])) for j in MANOR["joins"]]
    for i in range(len(arr)):
        for k in range(i + 1, len(arr)):
            n = K.steps_between(tg, extra, arr[i][1], arr[k][1])
            lines.append("  from the arrival from %s %s to the arrival from %s %s: %s squares on foot" %
                         (arr[i][0], "%d,%d" % arr[i][1], arr[k][0], "%d,%d" % arr[k][1], n))
    for j in MANOR["joins"]:
        r = j["at"]
        cs = [(r["x"] + i, r["y"] + k) for i in range(r["w"]) for k in range(r["h"])]
        lines.append("  the join to %s (%s): %s" % (j["to"], " ".join("%d,%d" % c for c in cs),
                                                    "walkable, joined to the manor" if all(c in seen for c in cs)
                                                    else "! not joined"))
    lines.append("  the squares below Morgana's portraits (%s): %s" %
                 (" ".join("%d,%d" % p for p in PORTRAIT_SQUARES),
                  "open and reachable, so each can be examined" if all(p in seen for p in PORTRAIT_SQUARES)
                  else "! not all reachable"))
    clones = K.clone_check(extra)
    lines.append("  every new piece is a copy of a Chapter 1 terrain (its kind and cover): %d entries" % len(clones))
    return lines, extra, tg


def encode(g):
    tg = [[L.cy_terrain_id(t) for t in row] for row in g]
    inv = {}
    for ch, tid in LEGEND.items():
        inv.setdefault(L.cy_terrain_id(tid), ch)
    return ["".join(inv[t] for t in row) for row in tg], {v: k for k, v in inv.items() if any(k in r for r in tg)}


def write_map(g, extra):
    rows, legend = encode(g)
    d = {"id": "lily-inside-manor",
         "status": "DRAFT, not loaded by the game: the map, its joins and arrival squares; no NPCs, no fight starts, "
                   "no interactions (the squares below Morgana's portraits are listed for when they're written). "
                   "tools/art-tiles/ch3_manor.py writes it",
         "size": [24, 20], "legend": legend, "newTerrain": extra,
         "newTiles": ["drafts/ch3/lily/indoor/", "drafts/ch3/lily/courtyard/", "drafts/ch3/lily/outdoor/"],
         "animate": {L.cy_terrain_id(k): [k, v] for k, v in anim().items()}, "rows": rows,
         "joins": MANOR["joins"],
         "portraitSquares": [{"x": x, "y": y, "facing": "up", "portrait": "mnPortrait%d" % i}
                             for i, (x, y) in enumerate(PORTRAIT_SQUARES)]}
    out = os.path.join(L.OUT, "inside-manor.json")
    with open(out, "w") as f:
        f.write("{\n")
        keys = list(d)
        for i, k in enumerate(keys):
            v = d[k]
            sep = "," if i < len(keys) - 1 else ""
            if k in ("rows", "newTerrain", "joins", "portraitSquares"):
                f.write(' %s: [\n%s\n ]%s\n' % (json.dumps(k), ",\n".join("  " + json.dumps(x, ensure_ascii=False)
                                                                          for x in v), sep))
            else:
                f.write(' %s: %s%s\n' % (json.dumps(k), json.dumps(v, ensure_ascii=False), sep))
        f.write("}\n")
    json.load(open(out))
    return out


# ================================================================ the sheets
def tiles_sheet(kit, S_i, g):
    lyra, syl, sol = K.cast("lyra"), K.cast("sylvarie"), K.cast("solara")
    groups = [
        ("The walls inside: the face of an east-west wall under its cream top (mnTop, the Courtyard's): striped "
         "cream paper, teal cornice, chair rail and dado; a window in the north wall; Morgana's three portraits",
         [(t, t) for t in ("mnFace", "mnWindow", "mnPortrait0", "mnPortrait1", "mnPortrait2")]),
        ("The front, outside: the facade's face and a front window; the doorway (back door and front door), its two "
         "halves", [(t, t) for t in ("mnFaceOut", "mnWindowOut", "mnDoorW", "mnDoorE")]),
        ("Floors: warm wood, the teal rug (the hall and the spa are the Courtyard's marble)",
         [(t, t) for t in ("mnWood", "mnRug")]),
        ("Furniture: a breakfast table, armchairs, the sofa (three squares), the tea table on the rug, ferns (on wood "
         "and on marble), the reception desk (two squares), a lounger",
         [(t, t) for t in ("mnTable", "mnArmchairE", "mnArmchairW", "mnSofaW", "mnSofaM", "mnSofaE", "mnTeaTable",
                           "mnFern", "mnFernM", "mnDeskW", "mnDeskE", "mnLounger")]),
        ("The front lawn's south edge: the low brick wall (its run and corners) and the wrought iron arch (its crown "
         "over the path, the gap)", [(t, t) for t in ("lyWallS", "lyWallSW", "lyWallSE", "lyArchTopW", "lyArchTopE",
                                                      "lyArchW", "lyArchE")]),
    ]
    north = [row[0:24] for row in g[0:10]]
    south = [row[0:24] for row in g[7:20]]
    assemblies = [
        ("The north rooms: the sitting room (west) with Morgana's portraits, its rug, armchairs, tea table and sofa; "
         "the common room (east), its breakfast tables, the runner from the back door. Lyra below a portrait, "
         "Sylvarie in the common room.", north, [(lyra["up_a"], 4, 2), (syl["down_a"], 16, 4)], None),
        ("The south rooms and the front: the entrance hall (the courtyard door west, the desk, the runner to the "
         "front door), the spa (east) with its bath, the facade, the front lawn, the low brick wall and the arch. "
         "Lyra at the desk, Solara at the bath, Sylvarie at the arch.", south,
         [(lyra["up_a"], 6, 5), (sol["right_a"], 16, 5), (syl["up_a"], 11, 10)], anim()),
    ]
    cols = max(K.stats(v)[0] for d in S_i.values() for v in d["variants"])
    notes = [
        "Drafts in tools/art-tiles/drafts/ch3/lily/indoor/ (%d tiles); the terrain each would take is in its "
        "_terrain.json, every one a copy of a Chapter 1 terrain: faces as wall, the doorway as door, wood and rugs as "
        "floor, furniture as fence (blocked), ferns as undergrowth (rough, plant cover), the brick wall as wall, the "
        "arch as the gate arch (open)." % len(S_i),
        "Colours per tile: at most %d (the limit is 15). No new keys: the cream, teal, wood, gold and brick are "
        "already in the kit." % cols,
        "Reused, not redrawn: the manor's wall top, the marble and the west door (the Courtyard's), the bath's water "
        "and step (the spring's), the lawn, gravel, beds, low hedges and topiary (the yards'), the brick wall's cap "
        "and courses (Left and Right Outside's).",
        "Two small additions to ch3_lily.py, nothing that changes a passed sheet: the wall top draws no end face "
        "where a face lies south of it, and the marble gets a contact shadow under a face (neither occurs in the "
        "Courtyard); the arch's four tiles join the gravel's list so the path runs into them without a cut edge.",
    ]
    guesses = [
        "Roofless as a cutaway (D-419): every wall's face one square tall, lower than the temple's and the dungeon's "
        "two, so the rooms keep room for a fight.",
        "The furniture is the bed and breakfast's dressing, none of it in the log beyond D-419's list: breakfast "
        "tables with lilies, armchairs, a sofa and tea table, a reception desk with a ledger and bell, loungers by "
        "the bath. The spa as a bath fed like the spring (the same water, steam and step).",
        "Morgana's portraits: three, each a gilt frame round a dark picture with a pale figure (one a landscape with "
        "two small figures); what each shows is the user's. Their colours differ so they can be told apart.",
        "Striped cream paper over a teal panelled dado inside; plain cream stucco with teal shutters and window "
        "boxes of roses outside.",
        "The doors stand open (the back door and the front door), their leaves swung back; the rooms open to each "
        "other through doorways with no doors.",
    ]
    path_ = os.path.join(K.SNAPS, "lily-indoor-tiles-pass%d.png" % PASS)
    return K.tiles_sheet(path_, "Chapter 3, the Restful Lily: Inside Manor's tiles, pass %d (DRAFT, not wired)" % PASS,
                         ["D-419: a full bed and breakfast, a large common room, a sitting room, the spa and all of "
                          "it; pale marble, cream walls with teal trim, teal rugs, warm wood, ferns, the glamour's "
                          "polish; Morgana's portraits in the sitting room; roofless, the front lawn, the low brick "
                          "wall and the wrought iron arch along its south edge. Every tile at 3x with its 1x beside "
                          "it; then the pieces together, with the cast."],
                         kit, groups, assemblies, notes, guesses, width=1900)


def do_tiles():
    kit, S_, cells, S_c, S_i = kit_all()
    for tid, d in S_i.items():
        K.tile_json(tid, d, SOURCE)
    print("wrote", K.write_tiles(S_i, os.path.join("lily", "indoor"), SOURCE), "(%d tiles)" % len(S_i))
    print("wrote", write_terrain(S_i))
    worst = max((K.stats(v)[0], tid) for tid, d in S_i.items() for v in d["variants"])
    print("most colours in a tile:", worst)
    print("wrote", tiles_sheet(kit, S_i, grid()))


def do_map():
    kit, S_, cells, S_c, S_i = kit_all()
    g = grid()
    lines, extra, tg = checks(g, S_, cells, S_c, S_i)
    print("\n".join(lines))
    print("wrote", write_map(g, extra))
    lyra, syl, sol = K.cast("lyra"), K.cast("sylvarie"), K.cast("solara")
    base = render(kit, g)
    people = [(lyra["up_a"], 2, 3), (syl["down_a"], 8, 4), (sol["up_a"], 6, 8)]
    marks = []
    for j in MANOR["joins"]:
        r = j["at"]
        marks.append((r["x"], r["y"], r["w"], r["h"], "", (120, 220, 255)))
        a = j["arrive"]
        marks.append((a["x"], a["y"], 1, 1, "A", (250, 226, 130)))
    for (x, y) in PORTRAIT_SQUARES:
        marks.append((x, y, 1, 1, "p", (200, 170, 255)))
    crop = K.lineup_on(base, 1, 1, 14, 12, people)
    rows, legend = encode(g)
    key = ["Blue outline: a join to the next map (its squares are walkable; walking onto them takes the party on).",
           "A (gold): the arrival square when the party comes in by that join.",
           "p (violet): the square below each of Morgana's portraits, where it's examined from.",
           "Legend (the draft's own characters; terrain ids are the tile ids): " +
           ", ".join("%s %s" % (k, v) for k, v in legend.items())]
    notes = [
        "Inside Manor (D-405, D-406, D-419): the square's south-east map, a full bed and breakfast. North, behind the "
        "back door (11-12,0, the path from Right Outside): the sitting room (west, 1-7) and the large common room "
        "(east, 9-22), joined through an opening at 8,4-5.",
        "South: the entrance hall (1-14), the front door (11-12,15-16) opening into it from the front lawn and the "
        "courtyard door (0,9-10) off it, as D-406 has it; the spa (16-22) east of it, open to the hall at 15,11-12 "
        "and to the common room at 18-19,7-8.",
        "A teal runner on the house's axis, back door to front door; the reception desk faces the hall; the spa's "
        "bath is the spring's water with its step, ferns in the corners, two loungers.",
        "Along the south edge (D-419): the facade's face, the front lawn with beds, low hedges along the path and two "
        "topiary balls, the low brick wall and the wrought iron arch (11-12,19), the way to the coast road.",
        "For a fight: the floors are open; furniture blocks (tables, armchairs, the sofa, the desk, loungers); ferns "
        "and the lawn's low hedges are rough with plant cover; the bath is water (a flyer crosses it); its step is "
        "rough. Every room has two ways in (two loops: sitting room, common room, hall; common room, spa, hall), so "
        "none is a dead end.",
    ]
    guesses = [
        "The rooms' layout (D-419 asks only for a large common room, a sitting room and the spa; D-406 for the hall "
        "with the courtyard off it): sitting room and common room north, hall and spa south.",
        "The portraits on the sitting room's north wall, the only wall of it that faces the viewer; the squares "
        "below them are kept clear so each can be examined.",
        "The arrival through the back door on the doorway itself (11,1), as Right Outside's arrival is one step "
        "inside its own edge.",
        "The front lawn two squares deep: the brick wall on its sides as well as its front, closing the grounds.",
    ]
    title = "Chapter 3, the Restful Lily, Inside Manor, pass %d (DRAFT, not wired): 24 x 20" % PASS
    path_ = os.path.join(K.SNAPS, "lily-inside-manor-pass%d.png" % PASS)
    sub = ["Left: the map at 2x. Right: the same with its columns and rows from 0, its joins, arrival squares and the "
           "squares below the portraits. Below: 1x; the cast standing on it for scale (not where anyone stands: NPC "
           "places and fight starts are not drawn); frame 1 at 1x (the bath's steam)."]
    print("wrote", K.map_sheet(path_, title, sub, base, 24, 20, marks, key,
                               (crop, "The cast on the map, 3x, for scale only"), notes, guesses, lines,
                               extra=[(render(kit, g, 1), "1x, frame 1 (the bath's steam)")]))


if __name__ == "__main__":
    what = sys.argv[1] if sys.argv[1:] else "tiles"
    if what == "tiles":
        do_tiles()
    elif what == "map":
        do_map()
    elif what == "preview":
        kit, S_, cells, S_c, S_i = kit_all()
        g = grid()
        im = render(kit, g)
        out = sys.argv[2]
        im.resize((im.width * 3, im.height * 3), 0).save(out)
        print("wrote", out)
