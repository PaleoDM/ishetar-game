"""Chapter 3's dungeon below the temple (D-413, D-421): its tiles and its two rooms, pass 1 (DRAFT, not wired).

    python3 -I ch3_dungeon.py tiles   # the tiles: drafts/ch3/dungeon/tiles/*.json and
                                      # .snaps/art/ch3/dungeon-tiles-pass1.png
    python3 -I ch3_dungeon.py room1   # room 1, the crypt hall: drafts/ch3/dungeon/room1.json and
                                      # .snaps/art/ch3/dungeon-room1-pass1.png, and its checks
    python3 -I ch3_dungeon.py room2   # room 2, the sanctum: drafts/ch3/dungeon/room2.json and
                                      # .snaps/art/ch3/dungeon-room2-pass1.png, and its checks

The user's locks (D-421): two maps, one fight each, about 20x20. Older and darker than anything above: worked stone,
tarnished and defaced, with cracked mirrors set into the walls, some broken and some whole; heavy sun and moon motifs
for the Dawnfather and the Moonweaver in both rooms. The temple's stairs arrive in room 1; a door or stair at its far
end leads to room 2. Room 1 is a crypt-like hall lit cold and silver; room 2 the deeper sanctum, warm and gold-lit.
This sets colour and light only, not who's fought where.

How the light is drawn: every piece is drawn once, in room 1's cold stone (ch3_kit's α..ι ramp), and room 2's set is
the same drawing recoloured into the warm ramp (Γ..Ψ) by one translation table (WARM), as redvale.py recolours Chapter
1's grass. The inlays don't change with the light: the moon's silver (ш щ ы) and the sun's gold (й and kit's R Q P)
are the same in both rooms. The flames do: room 1's braziers burn a cold silver fire, room 2's a gold one.

The walls follow SF2's interiors: a wall's top is a dark cap (`dgWall`); where a wall faces the room (its south side)
its face stands two squares tall, drawn as explicit pieces placed by hand in the map's rows: `dgFaceHi` over
`dgFaceLo`, or a feature that takes both squares (a mirror, a relief, the door). The floor takes the wall's shadow
on its north and west sides (an edge, keyed on the wall pieces). Faces only show on south-facing walls, so every
mirror and relief is on a north wall or the back of an alcove.

Drawn by code where it is geometry (the slab and course patterns, the ovals, the discs, the rays), by hand where it
is not (literal rows: the brazier, the gouges, the shards, the rubble); no rng (a fixed hash where a pattern varies).
The grammar holds (planning/design/tile-grammar.md): ground in the middle values with no ink (the floor's base luma
95, darker than anything above, as the lock asks), objects outlined in ink like the sprites, lit from the upper left,
at most 15 colours a tile, marks never cross a tile's edge, patterned tiles identical wherever they meet.

Nothing here is read by the game: the tiles live in tools/art-tiles/drafts/ch3/dungeon/, outside content/ (D-422).
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ch3_kit as K  # noqa: E402
from ch3_kit import N, T, put, fill  # noqa: E402
import objects as ob  # noqa: E402  (the keyed canvas C, read only)

PASS = 1
SOURCE = "tools/art-tiles/ch3_dungeon.py (draft, not in the kit)"
OUT = os.path.join(K.DRAFTS, "dungeon")

S = list("αβγδεζηθι")                      # the stone, 0 abyss .. 4 the floor's base .. 8 the silver glint
GLASS = "κλμ"                               # mirror glass: deep, glass, sheen
MOON = "шщы"                                # the moon's silver inlay: tarnished, silver, bright
SUN = ["й", "R", "Q", "P"]                  # the sun's gold inlay: tarnish, dark gold, gold, bright
VERD = "зи"                                  # verdigris
COLD = "гдж"                                 # the cold fire: deep, flame, pale (heart ι)
WARM = K.tr(dict(zip("αβγδεζηθικλμгдж", "ΓΔΘΛΞΠΣΦΨΩбв89P")))
LEG = {str(i): S[i] for i in range(9)}
LEG.update({"k": "κ", "l": "λ", "m": "μ", "s": "ш", "S": "щ", "X": "ы", "y": "й", "r": "R", "q": "Q", "p": "P",
            "v": "з", "V": "и", "f": "г", "F": "д", "H": "ж", "#": "#"})


def lit(rows):
    return K.keyed(rows, LEG)


def C(w, h):
    return ob.C(w, h)


def cut(c, bg=None):
    """A canvas cut into 24x24 cells: cells[(cx, cy)] = T; '.' filled from bg(cx, cy) (a T) or left as is."""
    out = {}
    for cy in range(c.h // N):
        for cx in range(c.w // N):
            t = bg(cx, cy).copy() if bg else T()
            for y in range(N):
                for x in range(N):
                    k = c.g[cy * N + y][cx * N + x]
                    if k != ".":
                        t.set(x, y, k)
            out[(cx, cy)] = t
    return out


def darker(k, n=1):
    i = S.index(k) if k in S else None
    return S[max(0, i - n)] if i is not None else k


def lighter(k, n=1):
    i = S.index(k) if k in S else None
    return S[min(8, i + n)] if i is not None else k


# ================================================================ the floor: worked flagstones, in courses of 12 px
# Two courses a tile, slabs of uneven width so it reads as flagstones, not brick: (x, y, w, h); the last wraps the
# tile's side, so it is drawn the same in every variant and carries no marks.
SLABS = [(0, 0, 14, 12), (14, 0, 10, 12), (5, 12, 12, 12), (17, 12, 12, 12)]
SLAB_A, SLAB_B, SLAB_M = SLABS[0], SLABS[1], SLABS[2]


def floor_structure():
    """The slab pattern every floor variant shares (so any two meet without a seam): each slab lit along its top
    and left, a 1 px mortar joint on its bottom and right."""
    t = T(S[4])
    for (sx, sy, w, h) in SLABS:
        for yy in range(h):
            for xx in range(w):
                k = 1 if (xx == w - 1 or yy == h - 1) else 5 if (yy == 0 or xx == 0) else 4
                t.set((sx + xx) % N, sy + yy, S[k])
    return t


def worn(t, slab, n=1):
    """A slab worn darker: its face and lit edges a step down (the joints kept)."""
    sx, sy, w, h = slab
    for y in range(sy, sy + h - 1):
        for x in range(sx, sx + w - 1):
            t.set(x, y, darker(t.get(x, y), n))


def crack(t, pts):
    """A crack: a dark line with a lit pixel on its upper-left side (the light catching the broken edge)."""
    for (x, y) in pts:
        t.set(x, y, S[1])
    for (x, y) in pts:
        if (x - 1, y - 1) not in pts and t.get(x - 1, y - 1) in (S[3], S[4]):
            t.set(x - 1, y - 1, S[5])


def specks(t, pits=(), glints=()):
    for (x, y) in pits:
        t.set(x, y, S[3])
    for (x, y) in glints:
        t.set(x, y, S[5])


def floor(v):
    """Seven variants, so a crack or a chipped slab turns up once in seven squares: five plain (pitted, a worn slab),
    one cracked, one chipped."""
    t = floor_structure()
    if v == 0:
        specks(t, pits=[(4, 4), (9, 7), (17, 3), (20, 8), (10, 16), (13, 19)], glints=[(5, 3), (18, 6)])
    elif v == 1:
        worn(t, SLAB_B)
        specks(t, pits=[(3, 7), (7, 3), (11, 9), (8, 18), (14, 15)], glints=[(6, 2), (12, 14)])
    elif v == 2:
        specks(t, pits=[(2, 3), (6, 8), (12, 5), (16, 6), (7, 20), (11, 14)], glints=[(10, 3), (20, 4), (9, 17)])
    elif v == 5:
        worn(t, SLAB_M)
        specks(t, pits=[(4, 2), (10, 6), (18, 3), (21, 6)], glints=[(3, 8), (16, 2)])
    elif v == 6:
        specks(t, pits=[(6, 5), (2, 8), (15, 7), (8, 15), (13, 18), (10, 21)], glints=[(11, 2), (19, 5), (7, 19)])
    elif v == 3:
        crack(t, [(7, 14), (8, 15), (9, 15), (10, 16), (11, 17), (11, 18), (12, 19), (13, 20)])
        specks(t, pits=[(17, 5), (20, 7), (4, 6)], glints=[(16, 3)])
    else:
        worn(t, SLAB_A)
        for (x, y) in [(21, 9), (22, 9), (22, 8)]:          # a chipped corner, slab B's lower right
            t.set(x, y, S[2])
        specks(t, pits=[(17, 4), (10, 17), (14, 20)], glints=[(15, 2), (6, 14)])
    return t


def floor_shadow(side):
    """The wall's shadow on the floor: north (under a face, 4 rows) or west (beside a wall, 3 columns), drawn from the
    shared structure so it meets the slabs exactly."""
    base = floor_structure()
    t = T()
    steps = {"n": [3, 2, 2, 1], "w": [2, 2, 1]}[side]
    for i, n in enumerate(steps):
        for j in range(N):
            x, y = (j, i) if side == "n" else (i, j)
            t.set(x, y, darker(base.get(x, y), n))
    return t


# ================================================================ the wall's top: the same masonry, in shadow
TOPDARK = K.tr({S[1]: S[0], S[5]: S[3], S[4]: S[2]})


def wall_top(v):
    t = K.recolour(floor_structure(), TOPDARK)
    if v == 1:
        for (x, y) in [(5, 5), (6, 5), (9, 17), (10, 18), (3, 15), (19, 4)]:
            t.set(x, y, S[1])
        for (x, y) in [(4, 4), (8, 16)]:
            t.set(x, y, S[3])
    return t


def top_lip(side):
    """Where a wall's top meets the room: lit on the north and west edges, dark on the east and south (the drop)."""
    t = T()
    for j in range(N):
        if side == "n":
            t.set(j, 0, S[5]); t.set(j, 1, S[3])
        elif side == "w":
            t.set(0, j, S[5]); t.set(1, j, S[3])
        elif side == "e":
            t.set(23, j, S[0]); t.set(22, j, S[1])
        else:
            t.set(j, 23, S[0]); t.set(j, 22, S[1])
    return t


# ================================================================ the face: ashlar courses, two squares tall
# rows 0-1 the cap's lit edge; 7 courses of 6 rows (2-43), each block 12 wide in running bond, lit top and left,
# shaded bottom and right, a mortar joint; a plinth band (44-45); the dark foot where it meets the floor (46-47).
# Upper courses catch more light than lower ones (the tone per course).
COURSE_TONE = [5, 4, 4, 4, 3, 3, 3]


def face_canvas(w):
    c = C(w, 48)
    for x in range(w):
        c.set(x, 0, S[6]); c.set(x, 1, S[5])
        for i in range(7):
            base = COURSE_TONE[i]
            off = 6 if i % 2 else 0
            for yy in range(6):
                y = 2 + i * 6 + yy
                xx = (x - off) % 12
                if yy == 5 or xx == 11:
                    k = 1
                elif yy == 0 or xx == 0:
                    k = base + 1
                elif yy == 4 or xx == 10:
                    k = base - 1
                else:
                    k = base
                c.set(x, y, S[k])
        c.set(x, 44, S[4]); c.set(x, 45, S[2]); c.set(x, 46, S[1]); c.set(x, 47, S[0])
    return c


def face_cells(c):
    """A face canvas (w x 48) as hi/lo cells: [(hi, lo)] per column."""
    cells = cut(c)
    return [(cells[(i, 0)], cells[(i, 1)]) for i in range(c.w // N)]


# the weathering, by hand: soot (a smear of dark dither), a chipped block, a crack, a missing block
SOOT = ["2..2.2.", ".22122.", "..2112.", ".21112.", "..2112.", "...21..", "...2..."]
HOLE = ["000000000", "011111110", "01......."]


def face_plain(v):
    c = face_canvas(N)
    if v == 1:                                              # soot from an old torch, and a chipped block
        c.stamp(lit(SOOT), 8, 3)
        for (x, y) in [(15, 33), (16, 33), (15, 34)]:
            c.set(x, y, S[1])
    elif v == 2:                                            # a crack down two courses, a gouge
        for (x, y) in [(6, 15), (6, 16), (7, 17), (7, 18), (8, 19), (8, 20), (8, 21), (9, 22), (9, 23), (10, 24),
                       (10, 25), (11, 26), (11, 27)]:
            c.set(x, y, S[0])
            c.set(x - 1, y, S[5]) if c.get(x - 1, y) in (S[3], S[4]) else None
        for (x, y) in [(15, 38), (16, 38), (17, 39), (18, 39), (19, 40)]:
            c.set(x, y, S[6])
            c.set(x, y + 1, S[1])
    return face_cells(c)[0]


# ================================================================ mirrors set into the face (1 x 2)
def ell(x, y, cx, cy, rx, ry):
    return ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2


def mirror(state):
    """An oval mirror in a tarnished silver frame with a small crescent at its crown, set into the face.
    state: 'whole' (a clean sheen), 'cracked' (a web from one blow), 'broken' (the glass gone, shards at the rim)."""
    c = face_canvas(N)
    cx, cy, rx, ry = 12, 25, 8.2, 15.5
    for y in range(48):
        for x in range(N):
            e = ell(x, y, cx, cy, rx, ry)
            if e <= 1.0:
                if e > 0.62:                                 # the frame: a silver ring, lit upper left
                    ang = math.atan2(y + 0.5 - cy, x + 0.5 - cx)
                    k = MOON[1] if -2.6 < ang < -0.6 else (MOON[0] if ang > 0.4 else MOON[0])
                    if e > 0.9:
                        k = S[0]
                    c.set(x, y, k)
                else:
                    c.set(x, y, GLASS[0])
            elif e <= 1.18:
                c.set(x, y, S[1])                            # the recess round the frame
    # the inner rim of the frame catches the light on its lower right
    for y in range(48):
        for x in range(N):
            e = ell(x, y, cx, cy, rx, ry)
            if 0.55 < e <= 0.62 and x + 0.5 > cx and y + 0.5 > cy:
                c.set(x, y, MOON[2])
    # the crescent at the crown, over the frame's top
    c.stamp(lit([".sS.", "s..", "s..", ".sS."]), 11, 5)
    c.set(12, 6, S[1]); c.set(12, 7, S[1])
    glass = [(x, y) for y in range(48) for x in range(N) if c.get(x, y) == GLASS[0]]
    if state in ("whole", "cracked"):
        for (x, y) in glass:                                 # the glass: deep at the edge, lighter in the middle
            if ell(x, y, cx, cy, rx * 0.62, ry * 0.7) < 1:
                c.set(x, y, GLASS[1])
        for (x, y) in glass:                                 # two diagonal sheen streaks, upper left
            d = (x - cx) + (y - cy) * 0.55
            if -7.5 < d < -5.5 or -3.4 < d < -2.6:
                c.set(x, y, GLASS[2])
        if state == "cracked":
            hit = (14, 22)
            spokes = [(-1, -1.6), (1, -1.9), (1.8, 0.4), (0.8, 1.9), (-1.2, 1.7), (-1.9, 0.2)]
            for (dx, dy) in spokes:
                for i in range(1, 14):
                    x, y = round(hit[0] + dx * i * 0.7), round(hit[1] + dy * i * 0.7)
                    if (x, y) in glass:
                        c.set(x, y, S[0])
            for (x, y) in [(13, 21), (14, 21), (15, 22), (14, 23), (13, 22)]:
                c.set(x, y, GLASS[2]) if (x, y) in glass else None
            c.set(hit[0], hit[1], "ι")
    else:                                                    # broken: dark backing, shards clinging to the rim
        for (x, y) in glass:
            c.set(x, y, S[1] if (x + y) % 5 else S[0])
        shards = [  # (x, y, rows): glass triangles still caught in the frame
            (6, 13, ["kk.", "lk.", "mk", "l."]), (14, 11, ["kkk", ".lk", "..m"]), (16, 26, [".k", "lk", "mk", "lk", ".k"]),
            (5, 30, ["k.", "lk", "mlk"]), (9, 36, ["kkkk", ".lmk", "..k."]), (8, 18, ["m"]), (10, 27, ["l"]),
        ]
        for (x, y, rows) in shards:
            for dy, r in enumerate(rows):
                for dx, ch in enumerate(r):
                    if ch != "." and (x + dx, y + dy) in glass:
                        c.set(x + dx, y + dy, LEG[ch])
    return face_cells(c)[0]


# ================================================================ the sun and the moon, carved and inlaid (defaced)
def sun_disc(c, cx, cy, r_disc, r_ray, rays, gouges=()):
    """A sun in gold inlay: a disc lit upper left, `rays` alternating long and short, on a sunk ring."""
    for y in range(c.h):
        for x in range(c.w):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            if d <= r_disc:
                l = -(dx + dy) / (r_disc * 1.4)
                k = SUN[3] if l > 0.55 else SUN[2] if l > -0.1 else SUN[1]
                if d > r_disc - 1:
                    k = SUN[0]
                c.set(x, y, k)
            elif d <= r_ray:
                a = (ang / (2 * math.pi) * rays) % 1.0
                long_ray = int(round(ang / (2 * math.pi) * rays)) % 2 == 0
                reach = r_ray if long_ray else r_disc + (r_ray - r_disc) * 0.55
                half = 0.5 * (1 - (d - r_disc) / (reach - r_disc + 0.01))
                if d <= reach and (a < half * 0.9 or a > 1 - half * 0.9):
                    c.set(x, y, SUN[2] if (dx + dy) < 0 else SUN[1])
                elif d <= r_disc + 1.3:
                    c.set(x, y, S[1])
    for g in gouges:
        gouge(c, *g)


def moon_crescent(c, cx, cy, r, off, stars=(), gouges=()):
    """A crescent moon in silver inlay: the disc less a disc shifted up-right, lit on its outer edge."""
    for y in range(c.h):
        for x in range(c.w):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            if math.hypot(dx, dy) <= r and math.hypot(dx - off * 0.8, dy + off * 0.6) > r * 0.86:
                rim = math.hypot(dx, dy) > r - 1.2
                k = MOON[2] if (rim and dx < 0) else MOON[1]
                if math.hypot(dx - off * 0.8, dy + off * 0.6) <= r * 0.86 + 1.3:
                    k = MOON[0]
                c.set(x, y, k)
            elif math.hypot(dx, dy) <= r + 1.2 and math.hypot(dx - off * 0.8, dy + off * 0.6) > r * 0.86 - 1:
                c.set(x, y, S[1])
    for (sx, sy, big) in stars:
        if big:
            c.stamp(lit([".s.", "sXs", ".s."]), sx - 1, sy - 1)
        else:
            c.set(sx, sy, MOON[2])
    for g in gouges:
        gouge(c, *g)


def gouge(c, x0, y0, x1, y1):
    """A chisel gash: raw stone, lit along its upper edge, dark below: the defacing."""
    n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n)
        y = round(y0 + (y1 - y0) * i / n)
        c.set(x, y, S[6])
        c.set(x, y + 1, S[1])
        if i % 3 == 1:
            c.set(x + 1, y, S[7])


def relief(kind):
    """A 1 x 2 relief in the face: a round panel sunk in the stone, the emblem inlaid in it, defaced."""
    c = face_canvas(N)
    cx, cy = 12, 24
    for y in range(48):
        for x in range(N):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d <= 10.5:
                c.set(x, y, S[2] if d > 9.5 else S[3])
            elif d <= 11.5:
                c.set(x, y, S[5] if (x + y) < cx + cy else S[1])
    if kind == "sun":
        sun_disc(c, cx, cy, 4.2, 9.2, 12, gouges=[(5, 19, 17, 28)])
    else:
        moon_crescent(c, cx, cy, 8, 4, stars=[(16, 18, True), (18, 27, False), (15, 31, False)],
                      gouges=[(6, 27, 14, 21)])
    return face_cells(c)[0]


def great(kind):
    """A 2 x 2 relief for the sanctum's wall: the emblem large, a ring of rays or stars round it, defaced."""
    c = face_canvas(48)
    cx, cy = 24, 25
    for y in range(48):
        for x in range(48):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d <= 20.5:
                c.set(x, y, S[2] if d > 19.3 else S[3])
            elif d <= 21.6:
                c.set(x, y, S[5] if (x + y) < cx + cy else S[1])
    if kind == "sun":
        sun_disc(c, cx, cy, 8.5, 18.5, 16, gouges=[(12, 17, 33, 33), (30, 10, 37, 19)])
    else:
        moon_crescent(c, cx, cy, 15, 7.5,
                      stars=[(33, 14, True), (37, 24, True), (32, 33, True), (28, 9, False), (38, 31, False),
                             (35, 19, False)], gouges=[(10, 30, 26, 17)])
    cells = cut(c)
    return [cells[(0, 0)], cells[(1, 0)], cells[(0, 1)], cells[(1, 1)]]


# ================================================================ the great door (room 1's far end, 2 x 2)
def door():
    """A tall arched doorway in the north face, its two bronze leaves swung open: the sun on the west leaf, the moon
    on the east; beyond, steps going down into the dark, a faint gold glow from below (room 2). The arch's
    voussoirs are lit stone; the keystone carries a small sun-and-moon."""
    c = face_canvas(48)
    cx = 24
    # the opening: an arch, x 8..39, from row 8 to the foot
    def inside(x, y, grow=0):
        if y >= 20:
            return 8 - grow <= x <= 39 + grow
        return math.hypot(x + 0.5 - cx, (y + 0.5 - 20) * 1.0) <= 16 + grow
    for y in range(48):
        for x in range(48):
            if inside(x, y, 3) and not inside(x, y) and y < 46:
                ang = math.atan2(y + 0.5 - 20, x + 0.5 - cx)
                seg = int((ang + math.pi) / (math.pi / 9)) if y < 20 else (y // 6)
                k = S[6] if (x < cx) else S[4]
                if seg % 2:
                    k = lighter(k, 1) if x < cx else darker(k, 1)
                c.set(x, y, k)
                if inside(x, y, 2) and not inside(x, y, 1):
                    pass
            elif inside(x, y) and y < 46:
                c.set(x, y, S[0])
    for y in range(48):                                     # the voussoirs' outer edge, dark
        for x in range(48):
            if inside(x, y, 4) and not inside(x, y, 3) and y < 46:
                c.set(x, y, S[1])
    # steps going down beyond the threshold: treads fading into the dark, the glow from below at the bottom
    for i, y0 in enumerate(range(22, 44, 4)):
        tone = [5, 4, 3, 2, 1][min(i, 4)]
        for y in range(y0, y0 + 3):
            for x in range(10, 38):
                c.set(x, y, S[tone] if y == y0 else S[max(0, tone - 1)])
    for x in range(14, 34):
        if (x * 7) % 5 < 3:
            c.set(x, 43, SUN[0])
    for x in range(17, 31):
        if (x * 5) % 4 < 2:
            c.set(x, 42, SUN[1])
    # the leaves swung open against the jambs, seen edge-on: bronze gone green, studded, a sun and a moon
    for (x0, emblem) in ((9, "sun"), (34, "moon")):
        for y in range(16 if x0 == 9 else 16, 46):
            for x in range(x0, x0 + 5):
                k = VERD[1] if x == x0 + (0 if x0 == 9 else 0) else VERD[0]
                if x == x0 + 4 and x0 == 9 or x == x0 and x0 == 34:
                    k = "#"
                c.set(x, y, k)
        for y in range(18, 46, 6):
            c.set(x0 + 2, y, SUN[1])
        if emblem == "sun":
            c.stamp(lit([".r.", "rqr", ".r."]), x0 + 1, 27)
        else:
            c.stamp(lit(["S.", "sS", "S."]), x0 + 1, 27)
    # the keystone: a sun with a crescent across it
    c.stamp(lit(["..3333..", ".355553.", "35rqqr53", "35rpqs53", ".35ss53.", "..3553.."]), 20, 0)
    cells = cut(c)
    return [cells[(0, 0)], cells[(1, 0)], cells[(0, 1)], cells[(1, 1)]]


# ================================================================ the stairs up (both rooms' arrival, 2 x 2)
def stairs():
    """The stair the party comes down by, rising south through the south wall: treads in bands, each higher one
    (further south) catching more light from above; a thin shadow seam where each begins; the west wall's shadow on
    the left. Drawn on 48 x 48, in the south wall's two rows."""
    c = C(48, 48)
    tones = [3, 3, 4, 4, 5, 5, 6, 6]
    for i in range(8):
        y0 = i * 6
        t = tones[i]
        for y in range(y0, y0 + 6):
            for x in range(48):
                if y == y0:
                    k = S[1]                                  # the seam where the tread meets the riser above it
                elif y == y0 + 1:
                    k = S[min(8, t + 1)]                      # the nose, lit
                elif y == y0 + 5:
                    k = S[t - 1]
                else:
                    k = S[t]
                if x < 3:
                    k = darker(k, 2 - x // 2)                 # the west wall's shadow
                elif x > 45:
                    k = darker(k, 1)
                c.set(x, y, k)
        for (x, y) in [((i * 13 + 7) % 40 + 4, y0 + 3), ((i * 29 + 21) % 40 + 4, y0 + 2)]:
            c.set(x, y, S[t - 1])                            # wear on the treads
    cells = cut(c)
    return [cells[(0, 0)], cells[(1, 0)], cells[(0, 1)], cells[(1, 1)]]


# ================================================================ things on the floor (ink outlined, like the sprites)
def on_floor(c, v=0):
    """Composite an outlined canvas (cells high) onto floor variant v, with its shadow already drawn."""
    return cut(c, lambda cx, cy: floor(v))


def shadow_se(c, m, key=None, dx=2, dy=1):
    """A shadow down and to the right of a mask, on the floor (only where the canvas is empty)."""
    key = key or S[2]
    for (x, y) in m:
        for (sx, sy) in ((x + dx, y + dy), (x + dx - 1, y + dy)):
            if c.get(sx, sy) == "." and (sx, sy) not in m:
                c.set(sx, sy, key)


def pillar():
    """A column two squares tall: a square plinth, a round shaft lit on the left, a capital with a band of silver
    crescents and gold suns alternating, an abacus on top."""
    c = C(N, 48)
    # plinth rows 39-45
    for y in range(39, 46):
        for x in range(4, 20):
            k = S[5] if y == 39 else S[4] if x < 8 else S[3] if x > 16 else S[4]
            if y >= 43:
                k = darker(k, 1)
            c.set(x, y, k)
    # shaft rows 11-38: round, lit left
    for y in range(11, 39):
        for x in range(7, 17):
            u = (x + 0.5 - 7) / 10.0
            k = S[6] if u < 0.2 else S[5] if u < 0.45 else S[4] if u < 0.7 else S[3] if u < 0.9 else S[2]
            c.set(x, y, k)
        if y in (17, 26, 33):
            for x in range(7, 17):
                c.set(x, y, darker(c.get(x, y), 1))           # the drums' joints
    # capital rows 4-10: a flared band with the inlays
    for y in range(4, 11):
        half = 6 + (10 - y) * 0.5
        for x in range(N):
            if abs(x + 0.5 - 12) <= half:
                k = S[5] if y == 4 else S[4]
                if x + 0.5 - 12 > half - 2:
                    k = S[3]
                c.set(x, y, k)
    c.stamp(lit(["s.r.s.r.s"]), 8, 7)
    for x in range(5, 19):                                   # the abacus
        c.set(x, 2, S[6]); c.set(x, 3, S[5])
    c.outline()
    shadow_se(c, c.mask() - {(x, y) for (x, y) in c.mask() if c.get(x, y) == "#"} or c.mask(), dx=3, dy=0)
    cells = cut(c, lambda cx, cy: floor(0 if cy else 2))
    return cells[(0, 0)], cells[(0, 1)]


def pillar_stump():
    """A column snapped off at the second drum, its jagged top lit, a fallen drum against its foot."""
    c = C(N, N)
    for y in range(15, 22):
        for x in range(4, 20):
            k = S[5] if y == 15 else S[4] if x < 8 else S[3] if x > 16 else S[4]
            if y >= 19:
                k = darker(k, 1)
            c.set(x, y, k)
    top = [7, 6, 7, 5, 4, 5, 6, 4, 3, 5]
    for i, x in enumerate(range(7, 17)):
        for y in range(top[i], 15):
            u = (x + 0.5 - 7) / 10.0
            k = S[6] if u < 0.2 else S[5] if u < 0.45 else S[4] if u < 0.7 else S[3] if u < 0.9 else S[2]
            c.set(x, y, k)
        c.set(x, top[i], S[7] if i < 6 else S[6])           # the break, catching the light
    c.stamp(lit(["455432", "544321", "443321"]), 15, 18)     # the fallen drum at its foot
    c.outline()
    shadow_se(c, c.mask(), dx=2, dy=0)
    return cut(c, lambda cx, cy: floor(1))[(0, 0)]


RUBBLE = [
    # (x, y, rows): blocks of fallen masonry, lit top-left, each outlined
    [(3, 4, ["5665", "5443", "4332"]), (11, 9, ["56665", "54443", "54432", "43321"]), (5, 14, ["565", "443"]),
     (15, 3, ["56", "43"]), (16, 16, ["5665", "4432"]), (2, 19, ["55", "43"])],
    [(4, 8, ["56665", "54443", "43332"]), (13, 3, ["565", "443", "332"]), (14, 13, ["5665", "5443", "4332"]),
     (6, 17, ["565", "432"]), (18, 20, ["54", "32"])],
]
SHARDS = [[(9, 5, "m"), (10, 6, "l"), (19, 10, "m"), (8, 19, "k"), (12, 21, "m"), (21, 15, "l")],
          [(10, 14, "m"), (11, 14, "l"), (3, 4, "m"), (20, 7, "k"), (17, 18, "m"), (2, 13, "l")]]


def rubble(v):
    """Fallen masonry and broken mirror glass: blocks lit top-left and outlined, chips, glinting shards."""
    c = C(N, N)
    for (x, y, rows) in RUBBLE[v]:
        sub = C(N, N)
        sub.stamp(lit(rows), x, y)
        sub.outline()
        shadow_se(sub, sub.mask(), dx=1, dy=1)
        for yy in range(N):
            for xx in range(N):
                if sub.g[yy][xx] != "." and c.g[yy][xx] == ".":
                    c.g[yy][xx] = sub.g[yy][xx]
    t = cut(c, lambda cx, cy: floor(v + 1))[(0, 0)]
    for (x, y, ch) in SHARDS[v]:
        if t.get(x, y) in S[2:6]:
            t.set(x, y, LEG[ch])
    return t


def tomb(opened):
    """A stone sarcophagus two squares wide. Its lid seen from above: a raised rim lit on the top and left, a sunk
    panel carved with a sun and a crescent; the lid's lip overhanging the box; the box's side panelled, on a plinth.
    The second one defaced: the lid cracked across and shoved west, the box's dark inside showing at its east end."""
    c = C(48, N)
    bx0, bx1 = 5, 42                                        # the box
    lx0, lx1 = (bx0 - 2, bx1 + 1) if not opened else (bx0 - 6, bx1 - 5)   # the lid (shoved west when opened)
    for y in range(14, 22):                                  # the box's side, facing the room
        for x in range(bx0, bx1 + 1):
            k = S[3]
            if y == 21:
                k = S[1]
            elif y == 20:
                k = S[2]
            elif (x - bx0) % 9 == 0 or y == 14:
                k = S[2]
            elif (x - bx0) % 9 == 1:
                k = S[4]
            if x == bx1:
                k = darker(k, 1)
            c.set(x, y, k)
    if opened:                                               # the box's open top at its east end, dark inside
        for y in range(4, 14):
            for x in range(lx1 + 1, bx1 + 1):
                c.set(x, y, S[0] if y > 5 and x < bx1 else S[3] if x == bx1 else S[4])
    for y in range(3, 14):                                   # the lid
        for x in range(lx0, lx1 + 1):
            if y >= 12:
                k = S[5] if y == 12 else S[3]                # its lip, overhanging the box
            elif y == 3 or x == lx0:
                k = S[7]
            elif y == 11 or x == lx1:
                k = S[3]
            elif y == 4 or x == lx0 + 1:
                k = S[6]
            elif y == 10 or x == lx1 - 1:
                k = S[4]
            else:
                k = S[5] if (y == 5 or x == lx0 + 2) else S[4]   # the sunk panel, its upper-left inner edge lit
            c.set(x, y, k)
    mid = (lx0 + lx1) // 2
    sun_disc(c, mid - 8, 7.5, 2.0, 3.8, 8)
    moon_crescent(c, mid + 8, 7.5, 3.4, 1.7)
    if opened:                                               # the crack across the lid
        for (x, y) in [(mid + 1, 3), (mid + 1, 4), (mid + 2, 5), (mid + 2, 6), (mid + 1, 7), (mid + 2, 8),
                       (mid + 3, 9), (mid + 3, 10), (mid + 2, 11), (mid + 3, 12)]:
            c.set(x, y, S[1])
            c.set(x - 1, y, S[7] if y < 12 else S[5])
    c.outline()
    shadow_se(c, c.mask(), dx=2, dy=1)
    cells = cut(c, lambda cx, cy: floor(cx * 5))
    return cells[(0, 0)], cells[(1, 0)]


BRAZIER = [
    "..........F.......",
    ".........FH.......",
    "........FHF.F.....",
    ".......FH8HFHF....",
    ".......FH88HHF....",
    "......fFH888HFf...",
    "......fFH888HFf...",
    ".......fFH8HFf....",
    "..vVVVVfFHHFfVVvv.",
    ".vVppVVVVVVVVVVvvv",
    ".vVVVVVVVVVVVVvvvv",
    "..vvVVVVVVVVVvvvv.",
    "....vvvvvvvvvvv...",
    "......53333332....",
    ".......433322.....",
    ".......433322.....",
    "......54433322....",
    ".....5554433322...",
]
BRAZIER_F1 = [
    ".........F........",
    ".........HF..F....",
    "........FHF.FF....",
    ".......FHHFFHF....",
    "......fFH88HHF....",
    "......fFH888HF....",
    ".......fH888HFf...",
    ".......fFH88HFf...",
]


def brazier(frame, ground=None):
    """A bronze bowl gone green on a stone stand, burning: frame 0 and 1 flicker. Cold silver fire in room 1 (and,
    recoloured, gold fire in room 2). ground: the tile it stands on (the floor, or the dais)."""
    c = C(N, N)
    rows = list(BRAZIER)
    if frame:
        rows[:8] = BRAZIER_F1
    c.stamp(lit([r.replace("8", "ι") if False else r for r in rows]), 3, 3)
    for y in range(N):
        for x in range(N):
            if c.g[y][x] == "8":
                c.g[y][x] = "ι"
    flame = {(x, y) for y in range(N) for x in range(N) if c.g[y][x] in COLD + "ι"}
    body = c.mask() - flame
    c.outline(body)
    shadow_se(c, body, dx=2, dy=0)
    return cut(c, lambda cx, cy: ground or floor(0))[(0, 0)]


# ================================================================ the floor's great inlays (4 x 4, 96 x 96)
def mosaic(kind):
    """A medallion inlaid in the floor, 96 px across: the ring a band of inlay, the field darker tesserae; the moon's
    a great crescent among stars, the sun's a disc of sixteen rays. Defaced: chisel gouges across it, tesserae prised
    out. Cut into 16 cells; outside the ring the floor's own slabs, so it meets the floor without a seam."""
    c = C(96, 96)
    cx = cy = 48
    ring = MOON if kind == "moon" else [SUN[0], SUN[1], SUN[2]]
    for y in range(96):
        for x in range(96):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d <= 46:
                if d > 43.5:
                    k = S[1] if d > 45 else (ring[1] if (x + y) < 96 else ring[0])
                elif d > 41.5:
                    k = S[2]
                else:
                    k = S[3] if (x // 3 + y // 3) % 2 else S[2] if (x // 3 * 7 + y // 3 * 3) % 11 == 0 else S[3]
                c.set(x, y, k)
    if kind == "moon":
        moon_crescent(c, cx, cy, 30, 14, stars=[(70, 24, True), (76, 42, True), (68, 62, True), (60, 14, False),
                                                 (78, 54, False), (72, 34, False), (62, 72, False), (24, 76, True),
                                                 (30, 16, False)],
                      gouges=[(20, 58, 52, 30), (34, 74, 58, 52)])
    else:
        sun_disc(c, cx, cy, 16, 38, 16, gouges=[(22, 30, 58, 70), (60, 18, 74, 40)])
    for (x, y) in [(40, 44), (41, 44), (40, 45), (63, 63), (64, 63), (27, 50), (52, 79), (53, 79), (77, 35)]:
        c.set(x, y, S[0])                                    # tesserae prised out
    base = floor_structure()
    cells = cut(c, lambda cx_, cy_: base)
    return [cells[(i % 4, i // 4)] for i in range(16)]


# ================================================================ the sanctum's dais and altar (room 2)
def dais(v):
    """The dais's top: the floor's flagstones a step paler (polished), their courses' joints inlaid with gold."""
    t = K.recolour(floor_structure(), K.tr({S[1]: S[2], S[4]: S[5], S[5]: S[6]}))
    for x in range(N):
        for y in (11, 23):
            t.set(x, y, SUN[1] if x % 3 else SUN[0])
    if v == 1:
        crack(t, [(4, 14), (5, 15), (6, 15), (7, 16), (8, 17)])
        t.set(17, 3, S[4]); t.set(9, 20, S[4])
    return t


def dais_edge(side):
    t = T()
    for j in range(N):
        if side == "s":                                      # the dais's front: a riser in shadow
            for i, k in enumerate([S[6], S[3], S[3], S[2], S[2], S[1]]):
                t.set(j, 18 + i, k)
        elif side == "w":
            t.set(0, j, S[6]); t.set(1, j, S[5])
        else:
            t.set(23, j, S[1]); t.set(22, j, S[2])
    return t


def dais_steps():
    """Three steps down the dais's front, risers toward the room."""
    t = T()
    for y in range(N):
        i = y // 8
        yy = y % 8
        tone = [6, 5, 4][i]
        k = S[tone] if yy < 4 else S[tone - 2] if yy < 7 else S[1]
        if yy == 0:
            k = S[min(8, tone + 1)]
        for x in range(N):
            t.set(x, y, k)
    return t


def altar():
    """The altar, two squares wide on the dais: a block with a lit top slab; its front carved with the sun (west
    half) and the moon (east), tarnished; a crack through the top."""
    c = C(48, N)
    for y in range(4, 22):
        for x in range(4, 44):
            if y < 10:
                k = S[7] if y == 4 or x == 4 else S[6] if y < 7 else S[5]
            else:
                k = S[4] if y < 12 else S[3]
                if y == 10:
                    k = S[5]
            if x == 43:
                k = darker(k, 2)
            c.set(x, y, k)
    sun_disc(c, 16, 15.5, 2.5, 5.2, 8)
    moon_crescent(c, 32, 15.5, 4.5, 2.3, stars=[(37, 13, False)])
    for (x, y) in [(27, 4), (27, 5), (26, 6), (27, 7), (28, 8), (28, 9)]:
        c.set(x, y, S[2])
    c.outline()
    shadow_se(c, c.mask(), dx=2, dy=1)
    cells = cut(c, lambda cx, cy: dais(0))
    return cells[(0, 0)], cells[(1, 0)]


# ================================================================ the set
FACE_HI = ["dgFaceHi", "dgMirrorHi", "dgMirrorCrackedHi", "dgMirrorBrokenHi", "dgSunHi", "dgMoonHi",
           "dgGreatSun0", "dgGreatSun1", "dgGreatMoon0", "dgGreatMoon1", "dgDoor0", "dgDoor1"]
FACE_LO = ["dgFaceLo", "dgMirrorLo", "dgMirrorCrackedLo", "dgMirrorBrokenLo", "dgSunLo", "dgMoonLo",
           "dgGreatSun2", "dgGreatSun3", "dgGreatMoon2", "dgGreatMoon3"]
DOOR_OPEN = ["dgDoor2", "dgDoor3"]                          # the doorway's lower squares: walkable, the way down
WALLS = ["dgWall"] + FACE_HI + FACE_LO + DOOR_OPEN
FLOORS = ["dgFloor", "dgRubble", "dgBrazier0", "dgBrazier1", "dgPillarLo", "dgPillarHi", "dgPillarStump",
          "dgTombW", "dgTombE", "dgTombOpenW", "dgTombOpenE"] + ["dgMoon%02d" % i for i in range(16)] + \
         ["dgSun%02d" % i for i in range(16)] + ["dgStairs%d" % i for i in range(4)]
DAIS = ["dgDais", "dgDaisSteps", "dgAltarW", "dgAltarE", "dgDaisBrazier0", "dgDaisBrazier1"]


def build_silver():
    """Every tile in room 1's light (the drawing)."""
    T_ = {}
    T_["dgFloor"] = {"variants": [floor(v) for v in range(7)],
                     "edges": [{"side": s, "when": WALLS, "rows": floor_shadow(s)} for s in "nw"],
                     "note": "worked stone slabs, 12 px in running bond, old and worn: pitted, cracked, a chipped "
                             "corner; the wall's shadow on its north and west sides"}
    lips = [{"side": s, "whenNot": WALLS, "rows": top_lip(s)} for s in "nwes"]
    T_["dgWall"] = {"variants": [wall_top(0), wall_top(1)], "edges": lips,
                    "note": "the top of a wall: the same masonry, in shadow; a lit lip on its north and west edges "
                            "where it meets the room, a dark drop on its east and south"}
    face_lips = [{"side": s, "whenNot": WALLS + ["dgStairs%d" % i for i in range(4)], "rows": top_lip(s)}
                 for s in "we"]
    p = [face_plain(v) for v in range(3)]
    T_["dgFaceHi"] = {"variants": [h for h, _ in p], "edges": face_lips,
                      "note": "a wall's face, upper half: the cap's lit edge and ashlar courses; soot, a crack"}
    T_["dgFaceLo"] = {"variants": [lo for _, lo in p], "edges": face_lips,
                      "note": "a wall's face, lower half: darker courses, a plinth band and the dark foot"}
    for state, name in (("whole", "Mirror"), ("cracked", "MirrorCracked"), ("broken", "MirrorBroken")):
        hi, lo = mirror(state)
        what = {"whole": "a whole mirror, its glass catching the light",
                "cracked": "a mirror cracked from one blow, a web of cracks",
                "broken": "a broken mirror: the glass gone but for shards in the frame, the dark backing behind"}[state]
        T_["dg%sHi" % name] = {"variants": [hi], "edges": face_lips, "note": what + " (upper half, in the face)"}
        T_["dg%sLo" % name] = {"variants": [lo], "edges": face_lips, "note": what + " (lower half)"}
    for kind in ("sun", "moon"):
        hi, lo = relief(kind)
        nm = kind.capitalize()
        what = {"sun": "the Dawnfather's sun, gold inlay in a sunk roundel, a chisel gash across it",
                "moon": "the Moonweaver's crescent and stars, silver inlay in a sunk roundel, gouged"}[kind]
        T_["dg%sHi" % nm] = {"variants": [hi], "edges": face_lips, "note": what + " (upper half, in the face)"}
        T_["dg%sLo" % nm] = {"variants": [lo], "edges": face_lips, "note": what + " (lower half)"}
        for i, t in enumerate(great(kind)):
            T_["dgGreat%s%d" % (nm, i)] = {"variants": [t], "edges": face_lips,
                                           "note": "the great %s, 2 x 2 in the sanctum's wall, cell %d (NW NE SW SE)"
                                                   % (kind, i)}
    for i, t in enumerate(door()):
        T_["dgDoor%d" % i] = {"variants": [t], "note": "the great door at room 1's far end, 2 x 2, cell %d: an arch, "
                                                       "the bronze leaves open (sun west, moon east), steps going "
                                                       "down into the dark, a gold glow below%s"
                                                       % (i, "; walkable, the way down" if i >= 2 else "")}
    for i, t in enumerate(stairs()):
        T_["dgStairs%d" % i] = {"variants": [t], "note": "the stair up to the floor above, 2 x 2 in the south wall, "
                                                         "cell %d: each tread higher and lighter to the south" % i}
    hi, lo = pillar()
    T_["dgPillarHi"] = {"variants": [hi], "note": "a column, upper square: the capital's band of crescents and suns"}
    T_["dgPillarLo"] = {"variants": [lo], "note": "a column, lower square: the shaft and plinth"}
    T_["dgPillarStump"] = {"variants": [pillar_stump()], "note": "a column snapped off, a fallen drum at its foot"}
    T_["dgRubble"] = {"variants": [rubble(0), rubble(1)],
                      "note": "fallen masonry and broken mirror glass on the floor (rough, stone cover)"}
    for opened, nm in ((False, "Tomb"), (True, "TombOpen")):
        w, e = tomb(opened)
        what = "a sarcophagus, its lid carved with a sun and a crescent" + (
            "; defaced: the lid cracked and shoved askew" if opened else "")
        T_["dg%sW" % nm] = {"variants": [w], "note": what + " (west square)"}
        T_["dg%sE" % nm] = {"variants": [e], "note": what + " (east square)"}
    for f in (0, 1):
        T_["dgBrazier%d" % f] = {"variants": [brazier(f)],
                                 "note": "a bronze brazier gone green, burning, frame %d of 2" % f}
    for kind in ("moon", "sun"):
        for i, t in enumerate(mosaic(kind)):
            T_["dg%s%02d" % (kind.capitalize(), i)] = {
                "variants": [t], "note": "the great %s inlaid in the floor, 4 x 4, cell %d (row by row)" % (kind, i)}
    T_["dgDais"] = {"variants": [dais(0), dais(1)],
                    "edges": [{"side": "s", "whenNot": DAIS, "rows": dais_edge("s")}] +
                             [{"side": s, "whenNot": DAIS + WALLS, "rows": dais_edge(s)} for s in "we"],
                    "note": "the sanctum's raised dais: paler, finer slabs, a gold line inlaid; its front a riser in "
                            "shadow, its sides lit west and dark east"}
    T_["dgDaisSteps"] = {"variants": [dais_steps()], "note": "three steps down the dais's front"}
    for f in (0, 1):
        T_["dgDaisBrazier%d" % f] = {"variants": [brazier(f, dais(0))], "edges": T_["dgDais"]["edges"],
                                     "note": "a brazier standing on the dais, frame %d of 2" % f}
    w, e = altar()
    T_["dgAltarW"] = {"variants": [w], "note": "the altar on the dais, west square: the sun on its front"}
    T_["dgAltarE"] = {"variants": [e], "note": "the altar on the dais, east square: the crescent on its front"}
    return T_


def warm_id(tid):
    return tid.replace("dg", "dgG", 1)


def to_warm(T_):
    """Room 2's set: every tile recoloured into the warm light, ids dgG...; edges keyed on the warm ids."""
    ids = set(T_)
    out = {}
    for tid, d in T_.items():
        edges = []
        for e in d.get("edges", []):
            e2 = dict(e)
            for k in ("when", "whenNot", "andS"):
                if k in e2:
                    e2[k] = [warm_id(x) if x in ids else x for x in e2[k]]
            rows = e["rows"] if isinstance(e["rows"], list) else e["rows"].rows()
            e2["rows"] = [r.translate(WARM) for r in rows]
            edges.append(e2)
        out[warm_id(tid)] = {"variants": [K.recolour(v, WARM) for v in d["variants"]], "edges": edges,
                             "note": d["note"] + " (room 2's warm light)"}
    return out


def build():
    silver = build_silver()
    gold = to_warm(silver)
    return silver, gold


ANIM = {"dgBrazier0": "dgBrazier1", "dgGBrazier0": "dgGBrazier1", "dgDaisBrazier0": "dgDaisBrazier1",
        "dgGDaisBrazier0": "dgGDaisBrazier1"}

# ================================================================ terrain (proposed; the user decides)
CLONE = {  # each piece is exactly the terrain of a Chapter 1 piece: its kind and its cover
    "dgFloor": "floor", "dgWall": "wall", "dgRubble": "rubble", "dgPillarHi": "wall", "dgPillarLo": "wall",
    "dgPillarStump": "ruinWall", "dgTombW": "ruinWall", "dgTombE": "ruinWall", "dgTombOpenW": "ruinWall",
    "dgTombOpenE": "ruinWall", "dgBrazier": "denFire", "dgDais": "dais", "dgDaisSteps": "stepsH",
    "dgAltarW": "ruinWall", "dgAltarE": "ruinWall", "dgDoorWay": "door", "dgStairs": "floor",
}


def terrain_entries(silver_ids, warm):
    """One terrain entry per tile id (the mosaic's and the stairs' cells their own, as Phase 6's set pieces)."""
    out = []
    for tid in silver_ids:
        if tid in ("dgBrazier1", "dgDaisBrazier1"):
            continue
        if tid == "dgDaisBrazier0":
            out.append({"id": "dgDaisBrazier", "tile": tid, "cloneOf": "denFire",
                        "animate": ["dgDaisBrazier0", "dgDaisBrazier1"]})
            continue
        base = ("dgBrazier" if tid.startswith("dgBrazier") else "dgDoorWay" if tid in DOOR_OPEN else
                "dgStairs" if tid.startswith("dgStairs") else "dgFloor" if tid.startswith(("dgMoon", "dgSun"))
                and tid[-2:].isdigit() else tid)
        clone = CLONE.get(base, "wall")
        e = {"id": tid if tid != "dgBrazier0" else "dgBrazier", "tile": tid, "cloneOf": clone}
        if tid == "dgBrazier0":
            e["animate"] = ["dgBrazier0", "dgBrazier1"]
        out.append(e)
    terr, _ = K.terrain_defs()
    for e in out:
        c = terr[e["cloneOf"]]
        e["kind"] = c["kind"]
        if "cover" in c:
            e["cover"] = c["cover"]
    if warm:
        w = []
        for e in out:
            e2 = dict(e, id=warm_id(e["id"]), tile=warm_id(e["tile"]))
            if "animate" in e2:
                e2["animate"] = [warm_id(a) for a in e2["animate"]]
            w.append(e2)
        return w
    return out


def kit_all():
    silver, gold = build()
    kit = K.add(K.base_kit(), silver)
    K.add(kit, gold)
    return kit, silver, gold


# ================================================================ the tiles sheet
def tiles_sheet(kit, silver, gold):
    lyra = K.cast("lyra")
    syl = K.cast("sylvarie")
    sol = K.cast("solara")
    red = K.cast("redcap")
    spr = K.cast("sprite")
    mr = K.cast("mocking_reflection")
    dw = K.cast("divine_wisp")
    groups = [
        ("Room 1's light (cold, silver): the floor, the wall's top, the face (upper and lower halves)",
         [("dgFloor", "dgFloor"), ("dgWall", "dgWall"), ("dgFaceHi", "dgFaceHi"), ("dgFaceLo", "dgFaceLo")]),
        ("Set into the face (each two squares tall: upper over lower)",
         [(t, t) for t in ("dgMirrorHi", "dgMirrorLo", "dgMirrorCrackedHi", "dgMirrorCrackedLo", "dgMirrorBrokenHi",
                           "dgMirrorBrokenLo", "dgSunHi", "dgSunLo", "dgMoonHi", "dgMoonLo")]),
        ("On the floor", [(t, t) for t in ("dgPillarHi", "dgPillarLo", "dgPillarStump", "dgRubble", "dgTombW",
                                           "dgTombE", "dgTombOpenW", "dgTombOpenE", "dgBrazier0", "dgBrazier1")]),
        ("The sanctum's dais and altar, and the dais's sides", [(t, t) for t in ("dgDais", "dgDaisSteps", "dgAltarW",
                                                                                  "dgAltarE")]),
        ("Room 2's light (warm, gold): the same drawings recoloured (dgG...)",
         [(t, t) for t in ("dgGFloor", "dgGWall", "dgGFaceHi", "dgGFaceLo", "dgGMirrorCrackedHi",
                           "dgGMirrorCrackedLo", "dgGSunHi", "dgGSunLo", "dgGPillarHi", "dgGPillarLo", "dgGRubble",
                           "dgGBrazier0", "dgGBrazier1", "dgGDais")]),
    ]
    # the assemblies: the big pieces as they fit, with the cast standing in front of them
    A1 = [
        "W W W W W W W W W W W W".split(),
        "Hm Hc Hb Hs Ho D0 D1 Hh Hg0 Hg1 Hn0 Hn1".split(),
        "Lm Lc Lb Ls Lo D2 D3 Lh Lg2 Lg3 Ln2 Ln3".split(),
        "F F F F F F F F F F F F".split(),
        "F Ph F r F F F F F Ph F F".split(),
        "W F Pl F tW tE F B F Pl F W".split(),
        "W F F F F F F F F F F W".split(),
        "W W W W W S0 S1 W W W W W".split(),
        "W W W W W S2 S3 W W W W W".split(),
    ]
    MAPA = {"W": "dgWall", "F": "dgFloor", "Hm": "dgMirrorHi", "Lm": "dgMirrorLo", "Hc": "dgMirrorCrackedHi",
            "Lc": "dgMirrorCrackedLo", "Hb": "dgMirrorBrokenHi", "Lb": "dgMirrorBrokenLo", "Hs": "dgSunHi",
            "Ls": "dgSunLo", "Ho": "dgMoonHi", "Lo": "dgMoonLo", "Hh": "dgFaceHi", "Lh": "dgFaceLo",
            "Ph": "dgPillarHi", "Pl": "dgPillarLo", "r": "dgRubble", "tW": "dgTombOpenW", "tE": "dgTombOpenE",
            "B": "dgBrazier0", "Hg0": "dgGreatSun0", "Hg1": "dgGreatSun1", "Lg2": "dgGreatSun2",
            "Lg3": "dgGreatSun3", "Hn0": "dgGreatMoon0", "Hn1": "dgGreatMoon1", "Ln2": "dgGreatMoon2",
            "Ln3": "dgGreatMoon3", "D0": "dgDoor0", "D1": "dgDoor1", "D2": "dgDoor2", "D3": "dgDoor3",
            "S0": "dgStairs0", "S1": "dgStairs1", "S2": "dgStairs2", "S3": "dgStairs3"}
    g1 = [[MAPA[c] for c in row] for row in A1]
    g2 = [[warm_id(t) for t in row] for row in g1]
    things1 = [(lyra["up_a"], 5, 3), (syl["down_a"], 3, 6), (red["down_a"], 8, 4), (spr["down_a"], 10, 6),
               (mr["down_a"], 1, 3)]
    things2 = [(lyra["up_a"], 5, 3), (sol["down_a"], 3, 6), (red["down_a"], 8, 4), (spr["down_a"], 10, 6),
               (dw["down_a"], 1, 3)]
    mos = [["dgFloor"] * 6] + [["dgFloor"] + ["dgMoon%02d" % (r * 4 + c) for c in range(4)] + ["dgFloor"]
                               for r in range(4)] + [["dgFloor"] * 6]
    mos2 = [["dgGFloor"] * 6] + [["dgGFloor"] + ["dgGSun%02d" % (r * 4 + c) for c in range(4)] + ["dgGFloor"]
                                 for r in range(4)] + [["dgGFloor"] * 6]
    da = [["dgGWall"] * 8,
          "dgGFaceHi dgGGreatSun0 dgGGreatSun1 dgGFaceHi dgGFaceHi dgGGreatMoon0 dgGGreatMoon1 dgGFaceHi".split(),
          "dgGFaceLo dgGGreatSun2 dgGGreatSun3 dgGFaceLo dgGFaceLo dgGGreatMoon2 dgGGreatMoon3 dgGFaceLo".split(),
          "dgGFloor dgGBrazier0 dgGDais dgGAltarW dgGAltarE dgGDais dgGBrazier0 dgGFloor".split(),
          "dgGFloor dgGFloor dgGDais dgGDais dgGDais dgGDais dgGFloor dgGFloor".split(),
          "dgGFloor dgGFloor dgGDais dgGDaisSteps dgGDaisSteps dgGDais dgGFloor dgGFloor".split(),
          ["dgGFloor"] * 8]
    assemblies = [
        ("Room 1's pieces together (1x, then 3x, the braziers' two frames): a north wall two squares tall with its "
         "mirrors, reliefs and the great door; a column, rubble, a defaced tomb, a brazier; the stair up in the south "
         "wall. Standing for scale: the Mocking Reflection, Lyra, Sylvarie, a Redcap, a Sprite.", g1, things1, ANIM),
        ("The same in room 2's light, with Solara and a Divine Wisp", g2, things2, ANIM),
        ("The great inlays, 4 x 4 in the floor: the moon (room 1's light) and the sun (room 2's), with Lyra",
         mos, [(lyra["down_a"], 2, 2)], None),
        ("", mos2, [(lyra["down_a"], 3, 3)], None),
        ("Room 2's sanctum wall: the great sun and the great moon (2 x 2 each), the dais, the altar, braziers",
         da, [(sol["down_a"], 3, 4), (lyra["up_a"], 4, 6)], ANIM),
    ]
    cols = {}
    for tid, d in list(silver.items()) + list(gold.items()):
        for v in d["variants"]:
            cols[tid] = max(cols.get(tid, 0), K.stats(v)[0])
    notes = [
        "Drafts in tools/art-tiles/drafts/ch3/dungeon/tiles/ (%d tiles: %d in room 1's light, %d recoloured for room 2); "
        "the terrain each would take is proposed in drafts/ch3/dungeon/tiles/_terrain.json, every one a copy of a "
        "Chapter 1 terrain (its kind and cover)." % (len(silver) + len(gold), len(silver), len(gold)),
        "Colours per tile: at most %d (the limit is 15). The floor's base is luma %.0f (room 1) and %.0f (room 2); "
        "Chapter 1's grass is 125, its path 164: this is the darkest ground in the game, as the lock asks, and "
        "the sprites' black outline still reads on it (the assemblies)." % (max(cols.values()), K.luma(S[4]),
                                                                            K.luma("Ξ")),
        "The faces are explicit pieces in the map's rows (upper over lower), not edges, so each mirror and relief is "
        "placed by hand. Only south-facing walls show a face (3/4 view), so the side walls are tops with a lit or "
        "dark lip; the floor takes the wall's shadow on its north and west sides.",
        "The 2 x 2 and 4 x 4 pieces are one picture cut into cells, each its own id and its own terrain entry (as "
        "Phase 6's maple and den). The great door's lower two squares are walkable: the way down to room 2.",
    ]
    guesses = [
        "Room 1's light is cold silver everywhere (a blue-grey stone, silver highlights, cold silver-blue fire in the "
        "braziers); room 2's is the same stone under warm gold light, gold fire. The inlays don't change: silver "
        "moons, gold suns in both.",
        "How it's defaced: chisel gashes across every sun and moon, tesserae prised out of the floor's inlays, a "
        "tomb's lid cracked and shoved askew, a column snapped, soot, rubble with broken mirror glass in it.",
        "The mirrors: oval, in tarnished silver frames with a small crescent at the crown; three states (whole, "
        "cracked from one blow, broken to shards).",
        "Crypt-like: stone sarcophagi with a sun and a crescent on their lids, and rows of columns. No bones, no "
        "bodies, no names or writing anywhere.",
        "The far end of room 1 is a great arched door, its bronze leaves open (sun on one, moon on the other), steps "
        "going down beyond it with a faint gold glow below: the way to room 2. Both rooms are entered by a stair "
        "coming down through the south wall.",
        "Room 2's sanctum: a raised dais with an altar carved with the sun and the moon, under a great sun and a "
        "great moon on the wall.",
    ]
    path = os.path.join(K.SNAPS, "dungeon-tiles-pass%d.png" % PASS)
    return K.tiles_sheet(path, "Chapter 3, the dungeon below the temple: its tiles, pass %d (DRAFT, not wired)" % PASS,
                         ["D-421: older and darker than anything above, worked stone, tarnished and defaced, cracked "
                          "mirrors in the walls (some broken, some whole), heavy sun and moon motifs for the "
                          "Dawnfather and the Moonweaver. Room 1 lit cold and silver, room 2 warm and gold. Every "
                          "tile at 3x with its 1x beside it; then the pieces together, with Chapter 3's cast."],
                         kit, groups, assemblies, notes, guesses, width=1900)


def write_terrain(silver, gold):
    out = {"status": "DRAFT, proposed terrain for the dungeon's tiles (not in terrain.json): every entry a copy of "
                     "the Chapter 1 terrain in cloneOf (its kind and cover). tools/art-tiles/ch3_dungeon.py writes it",
           "palette": {k: "#%06X" % v for k, v in K.NEW.items() if k in "".join(
               r for d in list(silver.values()) + list(gold.values()) for v in d["variants"] for r in v.rows())},
           "room1": terrain_entries(list(silver), False), "room2": terrain_entries(list(silver), True)}
    os.makedirs(os.path.join(OUT, "tiles"), exist_ok=True)
    with open(os.path.join(OUT, "tiles", "_terrain.json"), "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    K.clone_check(out["room1"] + out["room2"])


# ================================================================ the rooms (20 x 20 each)
# Written by hand as rows; each 2 x 2 or 4 x 4 piece is one character in ROWS ('#' and '@'), stamped by its top-left
# in STAMPS. Room 2's ids are room 1's with the warm prefix (warm_id).
ROOM_LEGEND = {
    "W": "dgWall", ".": "dgFloor", "H": "dgFaceHi", "L": "dgFaceLo",
    "m": "dgMirrorHi", "M": "dgMirrorLo", "c": "dgMirrorCrackedHi", "C": "dgMirrorCrackedLo",
    "b": "dgMirrorBrokenHi", "B": "dgMirrorBrokenLo", "s": "dgSunHi", "S": "dgSunLo", "o": "dgMoonHi", "O": "dgMoonLo",
    "p": "dgPillarHi", "P": "dgPillarLo", "x": "dgPillarStump", "r": "dgRubble", "F": "dgDaisBrazier0",
    "[": "dgTombW", "]": "dgTombE", "{": "dgTombOpenW", "}": "dgTombOpenE", "f": "dgBrazier0",
    "D": "dgDais", "^": "dgDaisSteps", "(": "dgAltarW", ")": "dgAltarE",
}
PIECES = {  # a stamp's id -> its cells, row by row
    "door": [["dgDoor0", "dgDoor1"], ["dgDoor2", "dgDoor3"]],
    "stairs": [["dgStairs0", "dgStairs1"], ["dgStairs2", "dgStairs3"]],
    "greatSun": [["dgGreatSun0", "dgGreatSun1"], ["dgGreatSun2", "dgGreatSun3"]],
    "greatMoon": [["dgGreatMoon0", "dgGreatMoon1"], ["dgGreatMoon2", "dgGreatMoon3"]],
    "moonInlay": [["dgMoon%02d" % (r * 4 + c) for c in range(4)] for r in range(4)],
    "sunInlay": [["dgSun%02d" % (r * 4 + c) for c in range(4)] for r in range(4)],
}

ROOM1 = {
    "rows": [
        "WWWWWWWWWWWWWWWWWWWW",
        "WmHoHcHsH##HsHbHoHmW",
        "WMLOLCLSL##LSLBLOLMW",
        "W......f....f.r....W",
        "W[].p..........p.[]W",
        "W...P.r........P...W",
        "W..................W",
        "W{}.p..........p.[]W",
        "W...P..........P...W",
        "WWWW....####....WWWW",
        "WmoH....####....HsbW",
        "WMOL....####....LSBW",
        "W...p...####...r...W",
        "W[].P..........x.{}W",
        "W.....r.......r....W",
        "W...p..........p...W",
        "W[].P..........P.[]W",
        "W......f....f......W",
        "WWWWWWWWW##WWWWWWWWW",
        "WWWWWWWWW##WWWWWWWWW",
    ],
    "stamps": [("door", 9, 1), ("moonInlay", 8, 9), ("stairs", 9, 18)],
    "joins": [
        {"to": "the temple above (Left Outside)", "kind": "the stair up", "at": {"x": 9, "y": 18, "w": 2, "h": 2},
         "arrive": {"x": 9, "y": 17, "facing": "up"}},
        {"to": "dungeon room 2", "kind": "the great door, steps going down", "at": {"x": 9, "y": 2, "w": 2, "h": 1},
         "arrive": {"x": 9, "y": 3, "facing": "down"}},
    ],
}

ROOM2 = {
    "rows": [
        "WWWWWWWWWWWWWWWWWWWW",
        "WcHH##HmHsoHbH##HHcW",
        "WCLL##LMLSOLBL##LLCW",
        "W.....FDD##DDF.....W",
        "W.....DDDDDDDD.....W",
        "W..f..DDDDDDDD..f..W",
        "W.r......^^........W",
        "W..................W",
        "W..p..p......p..p..W",
        "W..P..P.####.P..P..W",
        "W.......####...r...W",
        "W.......####.......W",
        "W.....p.####.p..r..W",
        "W..p..P......P..x..W",
        "W..P.........r.....W",
        "W..................W",
        "W..p.r..........p..W",
        "W..P...f....f...P..W",
        "WWWWWWWWW##WWWWWWWWW",
        "WWWWWWWWW##WWWWWWWWW",
    ],
    "stamps": [("greatSun", 4, 1), ("greatMoon", 14, 1), ("altar", 9, 3), ("sunInlay", 8, 9), ("stairs", 9, 18)],
    "joins": [
        {"to": "dungeon room 1", "kind": "the stair up", "at": {"x": 9, "y": 18, "w": 2, "h": 2},
         "arrive": {"x": 9, "y": 17, "facing": "up"}},
    ],
}
PIECES["altar"] = [["dgAltarW", "dgAltarE"]]


def room_grid(room, warm):
    g = []
    for r in room["rows"]:
        assert len(r) == 20, (r, len(r))
        g.append([ROOM_LEGEND.get(ch, "?") for ch in r])
    assert len(g) == 20
    for (piece, x0, y0) in room["stamps"]:
        for dy, row in enumerate(PIECES[piece]):
            for dx, tid in enumerate(row):
                assert room["rows"][y0 + dy][x0 + dx] == "#", (piece, x0 + dx, y0 + dy)
                g[y0 + dy][x0 + dx] = tid
    assert not any("?" in row for row in g), [(x, y) for y, row in enumerate(g) for x, t in enumerate(row) if t == "?"]
    if warm:
        g = [[warm_id(t) for t in row] for row in g]
    return g


CHARS = ("W.HLmMcCbBsSoOpPxr[]{}fD^()" + "0123456789" + "abdeghijklnqtuvwyz" + "AEFGIJKNQRTUVXYZ" +
         "!$%&*+-=<>?/|~:;,'\"`@_")


def terrain_of(tid):
    """The terrain id a tile stands for (a brazier's two frames are one terrain)."""
    for b in ("dgBrazier", "dgGBrazier", "dgDaisBrazier", "dgGDaisBrazier"):
        if tid == b + "0":
            return b
    return tid


def encode(g):
    """Rows and a legend (char -> terrain id): the hand rows' own characters first, then a fresh one for each piece."""
    ids = []
    for row in g:
        for t in row:
            if terrain_of(t) not in ids:
                ids.append(terrain_of(t))
    legend, used = {}, set()
    pref = {terrain_of(v): k for k, v in ROOM_LEGEND.items()}
    pref.update({terrain_of(warm_id(v)): k for k, v in ROOM_LEGEND.items()})
    for tid in ids:
        ch = pref.get(tid)
        if ch is None or ch in used:
            ch = next(c for c in CHARS if c not in used and c not in pref.values())
        legend[ch] = tid
        used.add(ch)
    inv = {v: k for k, v in legend.items()}
    return ["".join(inv[terrain_of(t)] for t in row) for row in g], legend


def room_terrain(g, warm):
    ents = {e["id"]: e for e in terrain_entries(list(build_silver()), warm)}
    ids = []
    for row in g:
        for t in row:
            if terrain_of(t) not in ids:
                ids.append(terrain_of(t))
    return [ents[i] for i in ids]


def room_checks(g, room, warm, name):
    extra = room_terrain(g, warm)
    g = [[terrain_of(t) for t in row] for row in g]
    lines, seen = K.walk_check(g, extra, name)
    for move in ("armored", "flying"):
        more, _ = K.walk_check(g, extra, "", move=move)
        lines.append("  " + more[1].strip().replace("on foot", "for %s units" % move))
    terr, _ = K.terrain_defs(extra)
    rough = [(x, y) for y in range(20) for x in range(20) if terr[g[y][x]]["kind"] == "rough"]
    lines.append("  cover (rough, stone): %d squares: %s" % (len(rough), " ".join("%d,%d" % p for p in rough)))
    a = room["joins"][0]["arrive"]
    for j in room["joins"][1:]:
        b = j["arrive"]
        n = K.steps_between(g, extra, (a["x"], a["y"]), (b["x"], b["y"]))
        lines.append("  from the arrival (%d,%d) to the way on (%d,%d): %s squares on foot" %
                     (a["x"], a["y"], b["x"], b["y"], n))
    for j in room["joins"]:
        r = j["at"]
        cells = [(r["x"] + i, r["y"] + k) for i in range(r["w"]) for k in range(r["h"])]
        ok = all(c in seen for c in cells)
        lines.append("  the join to %s (%s): %s" % (j["to"], ", ".join("%d,%d" % c for c in cells),
                                                    "walkable, joined to the room" if ok else "! not walkable"))
    for e in extra:
        assert terr[e["cloneOf"]]["kind"] == e["kind"] and terr[e["cloneOf"]].get("cover") == e.get("cover"), e
    lines.append("  every piece is a copy of a Chapter 1 terrain (its kind and cover): %d entries" % len(extra))
    return lines


def write_room(name, g, room, warm):
    rows, legend = encode(g)
    out = os.path.join(OUT, name + ".json")
    os.makedirs(OUT, exist_ok=True)
    d = {"id": "dungeon-" + name, "status": "DRAFT, not loaded by the game: the map, its joins and arrival squares "
                                             "only (no NPCs, no fight starts: those come with the fight packages). "
                                             "tools/art-tiles/ch3_dungeon.py writes it",
         "light": "warm, gold (room 2)" if warm else "cold, silver (room 1)",
         "size": [20, 20], "legend": legend, "newTerrain": room_terrain(g, warm),
         "newTiles": "drafts/ch3/dungeon/tiles/", "animate": {terrain_of(k): [k, v] for k, v in ANIM.items()
                                                              if (k.startswith("dgG") == warm)},
         "rows": rows, "joins": room["joins"]}
    with open(out, "w") as f:
        f.write("{\n")
        keys = list(d)
        for i, k in enumerate(keys):
            v = d[k]
            sep = "," if i < len(keys) - 1 else ""
            if k in ("rows", "newTerrain", "joins"):
                f.write(' %s: [\n%s\n ]%s\n' % (json.dumps(k), ",\n".join("  " + json.dumps(x, ensure_ascii=False)
                                                                          for x in v), sep))
            else:
                f.write(' %s: %s%s\n' % (json.dumps(k), json.dumps(v, ensure_ascii=False), sep))
        f.write("}\n")
    json.load(open(out))
    return out


def room_sheet(name, kit, g, room, warm, lines, cast_names, notes, guesses):
    base = K.render(kit, g)
    frame1 = K.render(kit, g, ANIM, 1)
    marks = []
    for j in room["joins"]:
        r = j["at"]
        marks.append((r["x"], r["y"], r["w"], r["h"], "", (120, 220, 255)))
        a = j["arrive"]
        marks.append((a["x"], a["y"], 1, 1, "A", (250, 226, 130)))
    people = [K.cast(n) for n in cast_names]
    crop = K.lineup_on(base, 5, 0, 10, 7, [(people[0]["up_a"], 4, 4)] +
                       [(p["down_a"], i * 2 + 1, 3 if i % 2 else 5) for i, p in enumerate(people[1:])])
    key = ["Blue outline: a join to the next map (its squares are walkable; walking onto them takes the party on).",
           "A (gold): the arrival square when the party comes in by that join.",
           "Legend (the draft's own characters; terrain ids are the tile ids): " +
           ", ".join("%s %s" % (k, v) for k, v in encode(g)[1].items())]
    path = os.path.join(K.SNAPS, "dungeon-%s-pass%d.png" % (name, PASS))
    title = ("Chapter 3, the dungeon, %s, pass %d (DRAFT, not wired): 20 x 20, %s" %
             ({"room1": "room 1, the crypt hall", "room2": "room 2, the sanctum"}[name], PASS,
              "warm and gold-lit" if warm else "lit cold and silver"))
    sub = ["Left: the map at 2x. Right: the same with its columns and rows from 0, its joins and arrival squares. "
           "Below: 1x; the cast standing on the map for scale (not where anyone stands: NPC places and fight starts "
           "are not drawn); the braziers' second frame."]
    return K.map_sheet(path, title, sub, base, 20, 20, marks, key,
                       (crop, "The cast on the map, 3x, for scale only: " + ", ".join(K.CAST[n][1] for n in cast_names)),
                       notes, guesses, lines, extra=[(frame1, "1x, the braziers' frame 1")])


def do_room(name):
    warm = name == "room2"
    room = ROOM1 if not warm else ROOM2
    kit, silver, gold = kit_all()
    g = room_grid(room, warm)
    lines = room_checks(g, room, warm, "dungeon " + name)
    print("\n".join(lines))
    print("wrote", write_room(name, g, room, warm))
    if not warm:
        cast_names = ["lyra", "sylvarie", "redcap", "sprite", "mocking_reflection"]
        notes = [
            "Room 1 (D-421): a crypt-like hall, lit cold and silver. The party comes down the temple's stair through "
            "the south wall and walks up the hall to the great door at its far end, which opens on steps going down "
            "to room 2 (a faint gold glow below).",
            "A crypt's plan: a nave down the middle between two colonnades (one column snapped, its drums fallen), "
            "and a side aisle each side holding the sarcophagi, eight in all (two defaced, their lids shoved), split "
            "into two bays by a short cross wall. The great moon is inlaid in the nave's floor at the centre.",
            "Mirrors in the faces: the north wall's two whole, one cracked, one broken, round the door with two "
            "defaced suns and two defaced moons; the west cross wall a whole mirror and a moon, the east a sun and a "
            "broken mirror. Four silver braziers, two at the door and two at the stair.",
            "For the fight (its starts come later): a 10-wide nave, two narrow aisles joined to it between the "
            "columns, the cross walls narrowing the hall at its middle; rubble gives stone cover; no water, nothing "
            "only a flyer can reach.",
        ]
        guesses = [
            "The arrival is the stair in the south wall, the far end the north wall's door (the same direction as a "
            "fight that walks up to its boss, as Chapter 1's and 2's do).",
            "The crypt's plan (nave, colonnades, aisles of sarcophagi, cross walls) is the guess at \"crypt-like\"; the "
            "tombs are blocked (as Chapter 1's ruin wall), the rubble rough with stone cover (as its rubble).",
            "The braziers burn: the dungeon is lit, cold and silver, though no one tends it. Whether they're lit "
            "before the party arrives is the story's call; the map draws them lit.",
        ]
    else:
        cast_names = ["lyra", "solara", "redcap", "sprite", "divine_wisp"]
        notes = [
            "Room 2 (D-421): the deeper sanctum, warm and gold-lit. The party comes down the stair through the south "
            "wall (from room 1's great door) and walks up to the sanctum at the north: a raised dais with the altar, "
            "under the great sun and the great moon in the wall.",
            "The north face: the great sun (west) and the great moon (east), a small sun and moon behind the altar, "
            "mirrors (one whole, two cracked, one broken). The great sun inlaid in the floor at the centre, ringed by "
            "four columns (a rotunda); a column each side of the hall at the top and bottom, one snapped; gold "
            "braziers on the dais beside the altar, below the dais and at the stair.",
            "For the fight: the dais is open ground (as Chapter 1's), its steps rough with stone cover (as its steps); "
            "the altar blocked. An open centre between the column rows.",
        ]
        guesses = [
            "The dais and the altar: the sanctum's heart, where the sun and the moon meet; the altar carries both.",
            "Room 2 mirrors room 1's plan (south stair, north focus) so the two read as one temple, its lower floor.",
            "No tombs here: the sanctum is the temple's holy place, not its crypt.",
        ]
    print("wrote", room_sheet(name, kit, g, room, warm, lines, cast_names, notes, guesses))


if __name__ == "__main__":
    what = sys.argv[1] if sys.argv[1:] else "tiles"
    kit, silver, gold = kit_all()
    if what == "tiles":
        both = dict(silver)
        both.update(gold)
        for tid, d in both.items():
            K.tile_json(tid, d, SOURCE)
        print("wrote", K.write_tiles(both, os.path.join("dungeon", "tiles"), SOURCE), "(%d tiles)" % len(both))
        write_terrain(silver, gold)
        worst = max((K.stats(v)[0], tid) for tid, d in both.items() for v in d["variants"])
        print("most colours in a tile:", worst)
        print("wrote", tiles_sheet(kit, silver, gold))
    elif what in ("room1", "room2"):
        do_room(what)
