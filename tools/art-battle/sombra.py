"""Sombra's attack-scene sprite (96x96), guest look, pass 2: a spell caster (D-461, D-501), a reskin (D-103) on
Shining Force II's Tyrin, the sorcerer row (sprites 4-7: the hooded robe under a mantle). Pass 1 (sombra_pass1.py,
kept as a record) stood on the thief with a blade and was sent back: "Why does she have a dagger? She's a spell
caster". Her look comes from the user's own Sombra art (the portrait and the four map views in Art Assets) and her
approved map sprites (tools/art-map/npc_sombra.py, D-155): a black cat with gold eyes, upright ears red inside,
grey highlights in the fur and a pale muzzle; the charcoal robe trimmed in gold, the hood down as a cowl, a gold-
trimmed mantle on the shoulders; the satchel with the red book on its strap; her tail; and the wooden staff with
the gold orb. No blade. The base gives the scale and the stance (D-172).

  idle    standing in her robe, the staff planted upright in her near paw
  attack  Magic Missile, her free attack: leaning in, the staff thrust forward in both paws, three darts of
          force loosed from the orb at the enemy
  cast    Protective Ward, Lightning Storm, Aegis: the staff raised high, the orb blazing, the other paw up and open

Grammar: planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I sombra.py                    # writes out/sombra-battle.png (idle, attack, cast)
    python3 -I sombra.py idle 40 20 70 60   # ruled ASCII of a box of one frame
    python3 -I sombra.py sheet              # the review sheet, .snaps/art/battle/sombra-battle-pass2.png
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402

OUT = os.path.join(HERE, "out")

# 14 colours, ink included, on the Mega Drive's 8 levels, from the user's art and her map sprite. A black cat in a
# charcoal robe: the fur a cool slate-black with grey highlights, the robe a neutral charcoal lit warm (her map
# sprite's robe is a warm grey above a slate fur), so the two darks part.
# Shared tones: the gold is her eyes, every trim and the orb; the pale light is the orb's glow, her whiskers and the
# darts' heads; the leather is the satchel, its strap and the staff's wood; the red is the book and her ears' insides.
PAL = {
    "#": 0x000000,  # ink
    "d": 0x222244,  # fur, deep
    "k": 0x444466,  # fur
    "K": 0x8888AA,  # fur, the grey highlights
    "F": 0xCCCCEE,  # the pale muzzle, the fur's brightest crest
    "Q": 0x886666,  # robe, lit (warm)
    "R": 0x666666,  # robe, charcoal
    "r": 0x444444,  # robe, shadow
    "Y": 0xEECC44,  # gold: her eyes, the trims, the orb
    "y": 0xAA8822,  # gold, shade
    "W": 0xEEEEEE,  # white: the orb's light, whiskers, the darts' heads
    "L": 0xAA6644,  # leather and the staff's wood, lit
    "l": 0x664422,  # leather and wood
    "B": 0xCC4444,  # the red book, the inside of her ears
}

# Tyrin's sorcerer row, read as materials: the brown cloak, the olive hood, sleeves and inner robe, the grey trim,
# the skin. None of it is kept as it is.
BASE_KEYS = {
    "#000000": "#",
    "#222200": "1", "#664400": "3", "#886622": "4",                  # the brown cloak
    "#444400": "2", "#888844": "5", "#CCCC66": "6",                  # the olive hood, sleeves, inner robe, shoes
    "#222244": "7", "#666688": "8", "#AAAAAA": "9", "#EEEEEE": "0",  # the grey trim
    "#AA6622": "a", "#EECCAA": "b",                                  # skin
}
BASE_FRAMES = {"idle": ("tyrin", 4), "attack": ("tyrin", 7), "cast": ("tyrin", 6)}
BASE_AT = {"idle": (42, 24), "attack": (27, 32), "cast": (38, 7)}
SETTLED = {}


def P(ox, oy, *pts):
    return B.poly_pts([(x + ox, y + oy) for x, y in pts])


def box(x0, y0, x1, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


# ------------------------------------------------------------------ the cloth

def edge_y(edge, x):
    """The mantle's edge (a polyline of (x, y) points, left to right) at column x."""
    if x <= edge[0][0]:
        return edge[0][1]
    for (xa, ya), (xb, yb) in zip(edge, edge[1:]):
        if xa <= x <= xb:
            return int(round(ya + (yb - ya) * (x - xa) / max(1, xb - xa)))
    return edge[-1][1]


def clothe(g, pts, edge, cape_folds, folds, hem_from):
    """Her mantle and robe, repainted over the base's cloth (every base colour in `pts` and the lines inside go, the
    silhouette's own ring stays). Above `edge`, the mantle: lit along its top (the light from above), shadowed toward
    its edge, creases fanning from the neck. Along `edge`, my own gold trim and the ink line under it. Below, the
    robe: the lit left edge with the gold front trim down it (the robe's opening, seen at the turn), the far side in
    shadow, dithered into the charcoal over a narrow band, my own folds (an ink crease low down, its shadow above, a lit crest to its
    left), and the gold hem on the last two rows of each column from row `hem_from` down."""
    B.flat(g, pts, "R")
    body = {(x, y) for x, y in pts if B.inside(x, y) and g[y][x] == "R"}
    cols, rows = {}, {}
    for x, y in body:
        e = edge_y(edge, x)
        if y < e:
            cols.setdefault(x, []).append(y)
        elif y > e + 1:
            rows.setdefault(y, []).append(x)
        else:
            g[y][x] = "Y" if y == e else "#"
    for x, ys in cols.items():
        top = min(ys)
        e = edge_y(edge, x)
        for y in ys:
            v = (y - top) / max(1, e - top)
            g[y][x] = "Q" if y <= top + 1 else ("r" if v > 0.8 or (v > 0.55 and (x + y) % 2) else "R")
            if y == e - 1:
                g[y][x] = "y"
    for y, xs in rows.items():
        lo, hi = min(xs), max(xs)
        w = max(1, hi - lo)
        for x in xs:
            u = (x - lo) / w
            k = "R"
            if x == lo:
                k = "Y"
            elif x == lo + 1 or (u < 0.16 and (x + y) % 2 == 0):
                k = "Q"
            elif x >= hi - 1 or u > 0.8:
                k = "r"
            elif u > 0.66 and (x + y) % 2 == 0:
                k = "r"
            g[y][x] = k
    for (xa, ya), (xb, yb) in cape_folds:
        for j, (x, y) in enumerate(B.line_pts(xa, ya, xb, yb)):
            if (x, y) in body and g[y][x] in "RQr":
                g[y][x] = "r" if j < 2 else "#"
    for (xa, ya), (xb, yb) in folds:
        line = B.line_pts(xa, ya, xb, yb)
        for j, (x, y) in enumerate(line):
            if (x, y) in body and g[y][x] in "RQr":
                g[y][x] = "#" if j > len(line) * 0.5 else "r"
                if g[y][x - 1] == "R":
                    g[y][x - 1] = "Q" if y % 3 else "R"
    low = {}
    for x, y in body:
        if y >= hem_from and g[y][x] in "RQrY#":
            low[x] = max(low.get(x, 0), y)
    for x, y in low.items():
        g[y][x] = "y"
        if g[y - 1][x] != "#" or y - 1 >= hem_from:
            g[y - 1][x] = "Y"
    return g


# ------------------------------------------------------------------ parts drawn new

# Her head from behind, turned toward the enemy (left), drawn by hand with its own ring: the two ears up, the near one
# showing a sliver of its red inside along its front edge, an ink line where the ears meet the skull; the crown and
# the front of the skull catching the grey light, the black fur deepening toward the nape; at the front the cheek's
# sliver, the gold corner of her eye and the pale muzzle, her whiskers out past it.
HEAD = """
....#.........#....
...#B#.......#K#...
...#BK#.....#Kkd#..
..#BBKk#...#KKkd#..
..#BKkk#####Kkkdd#.
..#BKKFKKKKKKkkdd#.
...#KKKKKKKKkkkdd#.
..#KKKkkkkkkkkkdd#.
..#KKkkkkkkkkkddd#.
.#YKkkkkkkkkkkddd#.
#FFKkkkkkkkkkkddd#.
#FFKkkkkkkkkkdddd#.
.#FKkkkkkkkkkdddd#.
..#KKkkkkkkkdddd#..
...#kkkkkkkkddd#...
....#ddkkkkdddd#...
.....##dddddddd#...
.......########....
"""

WHISKERS = [(-1, 10), (-2, 10), (-3, 9), (-1, 12), (-2, 12), (-3, 13)]


def head(g, x0, y0):
    B.paste(g, HEAD, x0, y0)
    for dx, dy in WHISKERS:
        x, y = x0 + dx, y0 + dy
        if B.inside(x, y):
            g[y][x] = "W"
    return g


# The orb's light in the cast: short rays to the sides and sparks on the diagonals round the orb's centre, motes
# beyond (nothing on the frame's top row).
GLOW = [((-7, 0), "W"), ((-6, 0), "Y"), ((7, 0), "W"), ((6, 0), "Y"),
        ((-5, -5), "W"), ((5, -5), "W"), ((-5, 5), "Y"), ((5, 5), "Y"), ((-6, 6), "W"), ((6, 6), "W")]
MOTES = [(-10, 3), (-9, -3), (10, 2), (12, -2), (-12, 9), (11, 10)]


def glow(g, cx, cy):
    for (dx, dy), k in GLOW:
        x, y = cx + dx, cy + dy
        if B.inside(x, y) and g[y][x] == ".":
            g[y][x] = k
    for i, (dx, dy) in enumerate(MOTES):
        x, y = cx + dx, cy + dy
        if B.inside(x, y) and g[y][x] == ".":
            g[y][x] = "W" if i % 2 else "Y"
    return g


# Her hood, down: a roll of charcoal lying on her upper back under the head, its gold-trimmed rim dipping behind the
# nape (the head covers the middle of it), the cloth hanging below to a soft point with two creases.
COWL = """
.###.............###.
#yYY#...........#YYy#
#RyYY##.......##YYyr#
#QRyYYY#######YYYyRr#
.#QRRyyYYYYYYYyyRRr#.
.#QRR#RRRRRRRRR#Rrr#.
..#QRR#RRRRRRR#Rrr#..
...#QRRRR#RRRRRrr#...
....##RRRRRRRRrr##...
......####rrrr###....
..........####.......
"""


def behind(g, part):
    """Lay a part behind the figure: its own ring, painted only where the frame is still empty, so it seems to come
    out from under the robe."""
    part = B.outline(B.copy(part))
    for y in range(B.N):
        for x in range(B.N):
            if part[y][x] != "." and g[y][x] == ".":
                g[y][x] = part[y][x]
    return g


def arm(sx, sy, cx, cy, wx=None, wy=None):
    """An arm, shoulder (sx, sy) to the sleeve's cuff (cx, cy): the wide charcoal sleeve lit on its upper side, its
    gold cuff band; and, for a raised arm whose sleeve has slipped back, the black-furred forearm on to the wrist
    (wx, wy). Returns a part."""
    part = B.segment(sx, sy, cx, cy, ["Q", "Q", "R", "R", "r", "r"])
    L = math.hypot(cx - sx, cy - sy)
    ux, uy = (cx - sx) / L, (cy - sy) / L
    for x in range(B.N):
        for y in range(B.N):
            if part[y][x] != ".":
                t = (x - sx) * ux + (y - sy) * uy
                if t > L - 2:
                    part[y][x] = "Y" if t < L - 1 else "y"
    if wx is not None:
        fore = B.segment(cx, cy, wx, wy, ["K", "k", "d"])
        for y in range(B.N):
            for x in range(B.N):
                if fore[y][x] != "." and part[y][x] == ".":
                    part[y][x] = fore[y][x]
    return part


# The attack's near arm, thrust forward along the staff (the shoulder under her cowl, the paw on the staff at the
# left): the sleeve lit along its top, an ink crease at the elbow, the gold cuff, the cuff's cloth hanging below the
# wrist. Pasted with its top-left corner at (31, 40).
ARM_FWD = """
...........#######.....
..###.#####QQQQQQQ#....
.#YY##QQQQQRRRRRRRR#...
.#YyQQRRRRRRRRRRRRRR#..
.#YyRRRRRRRRR#RRRRRRR#.
.#yyRRRRRRRR#RRRRRrrr#.
.#yyRRrrrrrr#RRRrrrr#..
..#yrrr####rrrRrrrr#...
...#rr#...#rrrrrr##....
....##.....######......
"""


def staff(x0, y0, x1, y1):
    """Her staff, butt (x0, y0) to the orb's socket (x1, y1): a wooden shaft 2 px wide lit on one side, a gold
    ferrule at the butt and a gold band under the socket. Returns a part (the orb is pasted after)."""
    part = B.new()
    B.rod(part, x0, y0, x1, y1, "l", "L")
    pts = B.line_pts(x0, y0, x1, y1)
    for x, y in pts[:2] + pts[-3:]:
        part[y][x] = "y"
    return part


# The gold orb, glowing: the light in its upper left, its shade low on the right; on the upright staff it sits in a
# gold socket (ORB), held forward it is the ball alone at the staff's gold band (BALL).
ORB = """
...###...
..#WWY#..
.#WWWYY#.
#WWYYYYy#
#WYYYYYy#
#YYYYYyy#
.#YYyyy#.
..#y#y#..
..#yYy#..
...###...
"""

BALL = """
...###...
..#WWY#..
.#WWWYY#.
#WWYYYYy#
#WYYYYYy#
#YYYYYyy#
.#YYyyy#.
..#yyy#..
...###...
"""

FIST = """
.####.
#KKkk#
#K#k##
#Kkkd#
.#dd#.
"""

PAW_OPEN = """
#.#.#.
#K#K#K#
#K#k#k#
#KkKkd#
.#kkd#.
"""

# A dart of force, flying left: a white-hot head, the gold body, a fading tail.
DART = """
..###.......
.#WWY###....
#WWWYYYYy.y.
.#WWY###....
..###.......
"""


def satchel(g, x0, y0):
    """The satchel at her far hip, the red book's top in it, a gold buckle on the flap."""
    B.paste(g, """
.#BB#....
#BBBB####
########L#
#LLLLLLLl#
#LLLYLLll#
#l##y##ll#
#LLLLLLll#
#lllllll#.
.#######..
""", x0, y0)
    return g


def strap(g, a, b):
    """The satchel's leather strap across her back, from under the mantle to the satchel: lit above, dark below."""
    for x, y in B.line_pts(*a, *b):
        if g[y][x] not in ".":
            g[y][x] = "L"
        if g[y + 1][x] not in ".":
            g[y + 1][x] = "l"
    return g


def tail(pts):
    """Her tail: a black-furred curve 3 px thick through the points, its upper edge catching the grey light, the
    tip curling. Returns a part."""
    part = B.new()
    path = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        path += B.line_pts(ax, ay, bx, by)
    for x, y in path:
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (0, -1), (1, -1)):
            k = "K" if dy < 0 else ("d" if dy > 0 else "k")
            if B.inside(x + dx, y + dy) and (part[y + dy][x + dx] == "." or k == "K"):
                part[y + dy][x + dx] = k
    return part


def narrow(g, xc, y0, k, ramp=8):
    """Her slimmer robe: below row y0 the cloth loses k columns at xc, the part right of it sliding left, eased in
    over `ramp` rows so the side stays a smooth line."""
    for y in range(y0, B.N):
        n = min(k, int(k * (y - y0 + 1) / ramp))
        if n > 0:
            row = g[y]
            g[y] = row[:xc] + row[xc + n:] + ["."] * n
    return g


def trim_back(g, y0, y1, xa, xb):
    """Cut a robe's back flare: on rows y0..y1 everything right of a line from xa to xb goes."""
    for y in range(y0, y1 + 1):
        e = int(round(xa + (xb - xa) * (y - y0) / max(1, y1 - y0)))
        for x in range(e + 1, B.N):
            g[y][x] = "."
    return B.outline(g, colour_only=True)


def finish(g, name):
    SETTLED[name] = B.settle(g, PAL)
    return g


# ------------------------------------------------------------------ frames

def idle():
    ox, oy = BASE_AT["idle"]
    g = B.from_base("tyrin", 4, BASE_KEYS, ox, oy)
    B.erase(g, box(ox + 5, oy, ox + 24, oy + 17))           # the hood goes; her head and cowl take its place
    # her own robe (the D-103 overlap fix): an A-line, the back flaring 3 px and the front 2 px toward the hem
    g = B.flare(g, 64, 60, 87, 3)
    g = B.flare(g, 50, 62, 87, -2)
    clothe(g, P(0, 0, (34, 41), (82, 41), (82, 88), (34, 88)), [(43, 48), (57, 54), (73, 48)],
           [((53, 45), (51, 50)), ((62, 45), (64, 49))],
           [((48, 60), (46, 84)), ((52, 59), (51, 86)), ((56, 61), (56, 86)), ((60, 58), (61, 85)),
            ((64, 61), (67, 84)), ((68, 66), (71, 83))], hem_from=80)
    B.recolor(g, {"2": "d", "5": "k", "6": "K"}, box(36, 86, 80, 91))   # the shoes become her black paws
    B.outline(g, colour_only=True)
    behind(g, tail([(66, 86), (74, 86), (79, 83), (82, 78), (82, 72), (79, 69)]))
    strap(g, (49, 54), (63, 59))
    satchel(g, 60, 58)
    B.paste(g, COWL, 47, 36)
    head(g, 47, 23)
    B.layer(g, staff(39, 89, 39, 34))
    B.paste(g, ORB, 35, 24)
    B.layer(g, arm(48, 48, 42, 55))
    B.paste(g, FIST, 37, 54)
    B.reshadow(g, [(34, 82), (36, 84), (40, 80)])
    return finish(g, "idle")


def attack():
    ox, oy = BASE_AT["attack"]
    g = B.from_base("tyrin", 7, BASE_KEYS, ox, oy)
    B.erase(g, box(ox + 15, oy, ox + 36, oy + 10))           # the hood
    B.erase(g, box(0, 36, 50, 56) - P(0, 0, (41, 56), (50, 48), (50, 56)))   # the arms, redrawn round the staff
    # her own back (the D-103 overlap fix): the cloak's far sweep goes (hers is a mantle, not a cape), and her back
    # slopes from the nape to the hip
    B.erase(g, box(77, 40, 95, 75))
    B.erase(g, {(x, y) for x in range(60, 80) for y in range(36, 60) if y < 40 + (x - 62) * 0.9})
    clothe(g, P(0, 0, (38, 40), (78, 40), (78, 88), (38, 88)), [(46, 50), (62, 55), (77, 56)],
           [((60, 45), (64, 51)), ((67, 44), (72, 50))],
           [((52, 62), (48, 86)), ((57, 60), (55, 86)), ((62, 60), (62, 84)), ((67, 60), (69, 80))],
           hem_from=80)
    B.recolor(g, {"2": "d", "5": "k", "6": "K", "7": "y", "8": "y", "9": "Y", "0": "W"}, box(36, 86, 80, 91))
    B.outline(g, colour_only=True)
    behind(g, tail([(70, 82), (78, 82), (84, 78), (87, 72), (86, 66), (83, 64)]))
    B.paste(g, COWL, 45, 38)
    head(g, 43, 25)
    B.layer(g, arm(57, 45, 46, 50))
    B.layer(g, staff(50, 54, 21, 38))
    B.paste(g, FIST, 43, 48)
    B.paste(g, ARM_FWD, 31, 40)
    B.paste(g, FIST, 27, 39)
    B.paste(g, BALL, 13, 30)
    for x, y in ((2, 27), (1, 34), (3, 41)):
        B.paste(g, DART, x, y)
    B.reshadow(g, [(38, 82), (36, 84), (40, 80)])
    return finish(g, "attack")


def cast():
    ox, oy = BASE_AT["cast"]
    g = B.from_base("tyrin", 6, BASE_KEYS, ox, oy)
    B.erase(g, box(38, 0, 75, 41))                           # the hood and the raised arms, redrawn
    # her own robe and lean (the D-103 overlap fix): 3 columns slimmer below the mantle, the back's flare cut so it
    # falls straight, the front flaring 3 px, and the body leaning 4 px toward the enemy as she lifts the staff
    g = narrow(g, 60, 50, 3)
    g = B.flare(g, 50, 62, 87, -3)
    g = B.lean(g, 84, 42, -4)
    clothe(g, P(0, 0, (30, 37), (82, 37), (82, 88), (30, 88)), [(37, 47), (52, 51), (61, 53), (76, 47)],
           [((52, 42), (50, 47)), ((59, 42), (59, 49)), ((66, 42), (68, 48))],
           [((46, 58), (44, 84)), ((50, 56), (49, 86)), ((54, 57), (55, 86)), ((58, 56), (61, 85)),
            ((63, 60), (67, 82))], hem_from=80)
    B.recolor(g, {"2": "d", "5": "k", "6": "K"}, box(30, 86, 80, 91))
    trim_back(g, 55, 87, 66, 70)
    behind(g, tail([(70, 86), (78, 86), (83, 82), (86, 76), (85, 70), (82, 68)]))
    B.layer(g, arm(64, 42, 63, 27, 62, 17))
    B.paste(g, PAW_OPEN, 59, 11)
    B.paste(g, COWL, 44, 34)
    B.layer(g, staff(37, 72, 37, 12))
    B.paste(g, ORB, 33, 2)
    B.layer(g, arm(50, 42, 43, 31, 40, 26))
    B.paste(g, FIST, 35, 23)
    head(g, 44, 21)
    glow(g, 37, 6)
    for x, y in ((56, 7), (68, 9), (66, 3), (70, 15)):      # the open paw's motes
        if g[y][x] == ".":
            g[y][x] = "W" if (x + y) % 2 else "Y"
    B.reshadow(g, [(34, 82), (32, 84), (36, 80)])
    return finish(g, "cast")


def frames():
    return {"idle": idle(), "attack": attack(), "cast": cast()}


def main():
    fr = frames()
    os.makedirs(OUT, exist_ok=True)
    B.strip([B.to_image(fr[k], PAL) for k in fr]).save(os.path.join(OUT, "sombra-battle.png"))
    print("wrote out/sombra-battle.png", list(fr), "strays settled:", SETTLED)
    return fr


# ------------------------------------------------------------------ the review sheet

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
SPRITES = os.path.join(GAME, "content", "ishetar", "art", "sprites")
USER_ART = os.path.join(GAME, "..", "Archive", "Ishetar Web Game", "Art Assets")
LABELS = {"idle": "idle", "attack": "attack: Magic Missile", "cast": "cast: Ward, Lightning Storm, Aegis"}


def map_frames(name, keys):
    """Frames of an approved map sprite from its shipped JSON (palette and keyed rows)."""
    import json
    from PIL import Image
    d = json.load(open(os.path.join(SPRITES, name)))
    pal = {k: B.hexrgb(v) for k, v in d["palette"].items()}
    out = []
    for k in keys:
        rows = d["frames"][k]
        im = Image.new("RGBA", (d["size"], d["size"]), (0, 0, 0, 0))
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c != ".":
                    im.putpixel((x, y), pal[c] + (255,))
        out.append(im)
    return out


def portrait():
    """Her approved portrait from its shipped JSON (48x64, hex rows)."""
    import json
    from PIL import Image
    d = json.load(open(os.path.join(SPRITES, "sombra-portrait.json")))
    rows = d["frames"]["neutral"]
    im = Image.new("RGBA", (d["width"], d["height"]), (0, 0, 0, 255))
    for y, r in enumerate(rows):
        for x in range(d["width"]):
            im.putpixel((x, y), tuple(int(r[6 * x + i:6 * x + i + 2], 16) for i in (0, 2, 4)) + (255,))
    return im


def sheet():
    """The review sheet: the three poses at 4x, labelled; her approved map sprite (guest look) and portrait, and the
    user's own art, beside them; 2x and 1x on three grounds; the base frames small (reference only); measure.py's
    table; and pass 1 small in the corner, marked as sent back."""
    from PIL import Image, ImageDraw
    import measure as M
    import present as PR
    import sombra_pass1 as P1
    fr = main()
    names = list(fr)
    ims = [B.to_image(fr[k], PAL) for k in names]
    F, FS, FM = PR.font(22), PR.font(15), PR.font(12, mono=True)
    INK, DIM, BG = PR.INK, PR.DIM, PR.BG
    W, H = 1960, 1500
    sh = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sh)
    x0, y = 24, 14
    d.text((x0, y), "Sombra attack-scene sprite, guest look, pass 2: a spell caster (D-461, D-501). 96x96, facing left, "
           "three-quarters from behind", fill=INK, font=F)
    y += 32
    for line in ("Base body: Shining Force II's Tyrin, the sorcerer row (sprites 4, 7, 6), for scale and stance only. Her look from the user's own Sombra art "
                 "and her approved map sprites: a black cat, gold eyes, ears red inside,",
                 "a pale muzzle; the charcoal robe trimmed in gold, the hood down as a cowl, a gold-trimmed mantle; the satchel with the red book; her tail; "
                 "the wooden staff with the gold orb. No blade."):
        d.text((x0, y), line, fill=DIM, font=FS)
        y += 20
    y += 10
    d.text((x0, y), "Pass 2, 4x (the feet stand on row 92)", fill=INK, font=FS)
    y += 22
    big = PR.framed(ims, 4)
    sh.alpha_composite(big, (x0, y))
    y += big.height + 6
    for i, k in enumerate(names):
        d.text((x0 + i * (96 * 4 + 8) + 6, y), LABELS[k], fill=INK, font=FS)
    y += 30
    d.text((x0, y), "2x, and 1x on the game's grey, a night ground and a field ground", fill=INK, font=FS)
    y += 22
    two = PR.framed(ims, 2)
    sh.alpha_composite(two, (x0, y))
    for j, bg in enumerate(((72, 78, 86, 255), (24, 28, 48, 255), (176, 184, 150, 255))):
        sh.alpha_composite(PR.framed(ims, 1, bg=bg), (x0 + two.width + 30, y + j * 100 if j < 2 else y + 200))
    y += max(two.height, 300) + 16
    d.text((x0, y), "Base, 2x (SEGA, reference only, not shipped): " + ", ".join(
        "%s on tyrin %d" % (k, BASE_FRAMES[k][1]) for k in names), fill=INK, font=FS)
    y += 22
    bases = [PR.base_frame(*BASE_FRAMES[k], BASE_AT[k]) for k in names]
    sh.alpha_composite(PR.framed(bases, 2), (x0, y))
    y += 192 + 16
    d.text((x0, y), "measure.py (a check, not a score)", fill=INK, font=FS)
    y += 20
    for i, line in enumerate(M.report("sombra")[1:]):
        d.text((x0, y + i * 15), line, fill=INK, font=FM)
    bottom = y + 18 * 15

    # the design sources, right of the frames
    dx, dy = x0 + 3 * (96 * 4 + 8) + 30, 112
    d.text((dx, dy), "Design sources", fill=INK, font=FS)
    dy += 24
    d.text((dx, dy), "her approved map sprite, guest look (down, up, left, right), 4x", fill=DIM, font=FS)
    row = map_frames("sombra-guest-map.json", ["down0", "up0", "left0", "right0"])
    for i, c in enumerate(row):
        sh.alpha_composite(B.preview(c, 4, bg=(72, 78, 86, 255)), (dx + i * 104, dy + 20))
    dy += 96 + 34
    d.text((dx, dy), "her approved portrait, 4x", fill=DIM, font=FS)
    sh.alpha_composite(portrait().resize((48 * 4, 64 * 4), Image.NEAREST), (dx, dy + 20))
    d.text((dx + 212, dy), "the user's own art", fill=DIM, font=FS)
    paint = Image.open(os.path.join(USER_ART, "Monster Portraits", "Sombra Portrait.png")).convert("RGBA")
    sh.alpha_composite(paint.resize((256, 256), Image.LANCZOS), (dx + 212, dy + 20))
    dy += 256 + 30
    views = []
    for v in ("West", "South", "North"):
        im = Image.open(os.path.join(USER_ART, "Monster Sprites", "Sombra %s.png" % v)).convert("RGBA")
        views.append(im.crop((150, 100, 362, 400)).resize((150, 212), Image.LANCZOS))
    for i, im in enumerate(views):
        cell = Image.new("RGBA", im.size, (230, 230, 230, 255))
        cell.alpha_composite(im)
        sh.alpha_composite(cell, (dx + i * 160, dy))
    dy += 212 + 30

    # pass 1, small, in the corner
    p1 = P1.frames()
    p1ims = [B.to_image(p1[k], P1.PAL) for k in p1]
    small = PR.framed(p1ims, 1)
    cx, cy = W - small.width - 30, H - small.height - 40
    d.rectangle([cx - 12, cy - 30, W - 18, H - 18], outline=(200, 90, 90, 255), width=2)
    d.text((cx - 4, cy - 24), "pass 1 (sent back): on the thief, with a blade", fill=(240, 170, 170, 255), font=FS)
    sh.alpha_composite(small, (cx, cy))
    out = os.path.join(GAME, ".snaps", "art", "battle", "sombra-battle-pass2.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sh.crop((0, 0, W, max(bottom, dy, H))).save(out)
    print("wrote", out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "sheet":
        sheet()
    elif a:
        g = frames()[a[0]]
        b = [int(v) for v in a[1:5]] if len(a) >= 5 else [0, 0, 95, 95]
        print(B.ascii(g, *b))
    else:
        main()
