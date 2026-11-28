"""Lyra's attack-scene sprite (96x96), a reskin (D-103) on Shining Force II's Sarah, monk row.
Grammar: planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I lyra.py              # writes out/lyra-battle.png (idle, attack, cast)
    python3 -I lyra.py idle 40 20 70 60     # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402

OUT = os.path.join(HERE, "out")

# 14 colours, ink included, every channel on the Mega Drive's 8 levels. Shared tones, as SF2 does:
# 'v' is the surcoat's shade and the mail's light; 'm' the mail and the surcoat's deepest fold;
# 'L' the gold's shadow, the leather, the boots and the haft; 'o' the copper's light and the skin's rim.
PAL = {
    "#": 0x000000,  # ink
    "W": 0xEEEEEE,  # surcoat, specular on every material
    "v": 0xAAAACC,  # surcoat shade, mail light
    "m": 0x666688,  # mail, surcoat crease
    "M": 0x222244,  # mail dark
    "s": 0xEECCAA,  # skin
    "e": 0xCC8866,  # skin shade
    "o": 0xEE8844,  # copper light
    "H": 0xCC4422,  # copper
    "h": 0x882200,  # copper dark
    "Y": 0xEECC66,  # gold light
    "z": 0xCC8822,  # gold
    "L": 0x884422,  # gold shadow, leather, boots, haft
    "N": 0x442200,  # leather dark
}

# The base's colours, read as materials (the intermediate keys are repainted below; none survive).
BASE_KEYS = {
    "#000000": "#",
    "#002288": "1", "#0044AA": "2", "#0088CC": "3",          # hair (erased: Lyra's head is drawn new)
    "#662200": "4", "#AA6644": "5", "#EEAA88": "6",          # skin
    "#662222": "7", "#AA2222": "8", "#EE4444": "9",          # the red dress
    "#444444": "E", "#888888": "K",                          # leggings, gloves
    "#CC6600": "J", "#EECC44": "Q",                          # gold trims
    "#EEEEEE": "0",                                          # the shared white
}
HAIR, SKIN, RED, GREY, GOLD = set("123"), set("456"), set("789"), set("EK"), set("JQ")


def P(ox, oy, *pts):
    """A polygon given in the base sprite's own coordinates, moved to the frame."""
    return B.poly_pts([(x + ox, y + oy) for x, y in pts])


def mail(g, pts):
    """Riveted mail: rows of small rings, two pixels a ring, offset every other row. The ring's lit top
    is the light tone, its lower half the mid, and the base's dark tone deepens the shadow side."""
    def fn(x, y, k):
        if k == "#":
            return None
        dark = k in ("E", "4", "7", "M")
        lit = k in ("0", "6", "9", "v", "W")
        ring = (x + (y // 2) % 2) % 2 == 0
        top = y % 2 == 0
        if dark:
            return "M" if ring else "m"
        if lit:
            return "v" if (top or ring) else "m"
        return ("v" if top else "m") if ring else ("m" if top else "M")
    return B.texture(g, pts, fn)


def inner_ink_to(g, pts, k):
    """The base's inner lines inside a region (ink not on the silhouette edge) become key k, so its line
    work does not survive under a repainted material."""
    hit = [(x, y) for x, y in pts if B.inside(x, y) and g[y][x] == "#" and not B.is_edge_ink(g, x, y)]
    return B.put(g, hit, k)


def underpaint(i, ox, oy):
    return B.from_base("sarah", i, BASE_KEYS, ox, oy)


# Each frame's base sprite (sheet, index), for the overlap check and the review sheet. The cast frame is
# the idle body (sprite 8) with the arm redrawn raised.
BASE_FRAMES = {"idle": ("sarah", 8), "attack": ("sarah", 12), "cast": ("sarah", 8)}
BASE_AT = {"idle": (40, 24), "attack": (34, 27), "cast": (40, 24)}  # where each base sits in the frame


# ------------------------------------------------------------------ idle (base: Sarah r monk, sprite 8)
IX, IY = 40, 24


# Lyra's head from behind, turned left (frame box x 46-72, y 24-37): the copper bob in locks, lit on the
# crown, the front lock curling under at the jaw; the long elf ear pointing up and out; a sliver of cheek
# and jaw at the front edge. Drawn new.
HEAD = """
..#.........########.......
..#s#.....##ooWWWooH##.....
..#ss#...#oWWooooHHHHh#....
...#es#.#ooooHHoHHHHHhh#...
...#ees#HoooHHHoHHHHhHhh#..
....#ees#HHoHHHoHHHHhHHh#..
....#sse#HoHHHoHHHHhHHhhh#.
....#ssse#oHHoHH#HHhH#Hhh#.
....#sse#HoHHoH#hHHhH#Hhh#.
....#se#hHoHHo#hHHhH#HHhh#.
.....#e#hhoHHoh#hHHhh#HHhh#
......##hoohhoh#hoHhh#hoHh#
.......#hoh#ohh#hoh##hoh#..
........###.###.###..###...
"""

# The near arm (frame box x 40-62, y 38-53): the slim gold pauldron in two lames, the mail sleeve
# ('1' lit, '2' mid, '3' dark rings), the elbow, and the fist closed on the haft. Drawn new.
ARM = """
..............#######..
.............#WYYYzzL#.
............#YzzzzzLLL#
............###########
..#####.....#YYzzzzLL#.
.#sssee#....##########.
.#s#s#e#...#1122223#...
.#es#se#...#1222233#...
.#eeeee2#..#122233#....
..####12#.#1222233#....
.....#1222#2222333#....
......#12222223333#....
.......#1222333###.....
........#22333#........
.........#####.........
"""


def head(g):
    B.erase(g, {(a, b) for a in range(38, 74) for b in range(20, 37)})
    return B.paste(g, HEAD, 46, 24)


def arm(g):
    B.paste(g, ARM, 40, 38)
    return B.tones_to_mail(g)


# The upper back (frame box x 47-73, y 38-44): the near pauldron in two lames, the surcoat's shoulders
# in shadow under the hair, the far pauldron's edge. Drawn new.
BACK = """
.....######vvvvvvvvvvv##...
....#WYYYzz#vWWWWWWWvvz#...
...#YYzzzzzL#WWWWWWWvvLz#..
..#zzzzzzLLL#WWWWWWvvvLL#..
..###########WWWWWWWvv###..
..#YYzzzzLL#vWWWWWWWvv#....
...#########vWWWWWWWvv#....
"""

# The gold sun on the surcoat's back, unoutlined like SF2's trims.
SUN = """
...z...
.z.Y.z.
..YYY..
zYYLYzz
..Yzz..
.z.z.z.
...z...
"""


# The back leg (frame box x 60-80, y 71-90): mail thigh from under the hem, a steel knee, the shin, the
# boot with its gold cuff, toe trailing back. Drawn new: the base's leg was hidden behind its dress.
BACK_LEG = """
...#122233#..........
...#122233#..........
....#122233#.........
....#112233#.........
.....#122333#........
.....#WWvvm#.........
.....#vvmmM#.........
......#12233#........
......#12233#........
......#YYzzzL#.......
......#zzLLLN#.......
......#LLzLLN#.......
......#LzLLNN#.......
......#LzLLLN#.......
......#LzLLLN#.......
......#LzLLLNN#......
......#LzLLLLNN#.....
......#zLLLLLLNN#....
......#NNNNNNNNN#....
.......#########.....
"""


FRONT_BOOT = """
.....#YYzzL#
.....#zzLLN#
.....#LzLLN#
.....#LzLLN#
.....#LzLNN#
.....#LzLLN#
....#LzLLLN#
...#LzLLLLN#
..#LzLLLLLN#
.#zLLLLLLLN#
#zLLLLLLLNN#
#NNNNNNNNNN#
.##########.
"""


def clear_ink(g, pts, passes=3):
    """Ink left floating in a cleared region (touching no colour) is removed."""
    for _ in range(passes):
        kill = [(x, y) for x, y in pts if g[y][x] == "#" and not any(
            B.inside(x + a, y + b) and g[y + b][x + a] not in ".#" for a, b in B.NB4)]
        B.erase(g, kill)
    return g


def sun_head(part, cx, cy):
    """The morningstar's sun: a gold disc lit from the upper left, eight short rays."""
    for dx, dy in ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)):
        n = 6 if dx == 0 or dy == 0 else 5
        for t in range(3, n + 1):
            x, y = int(round(cx + dx * t)), int(round(cy + dy * t))
            part[y][x] = "Y" if t == n else "z"
    for x, y in B.ellipse_pts(cx + 0.5, cy + 0.5, 3.6, 3.6):
        d = (x - cx) + (y - cy)
        part[y][x] = "W" if d <= -4 else "Y" if d <= -1 else "z" if d <= 2 else "L"
    part[cy][cx] = "L"
    return part


def morningstar(part, x0, y0, x1, y1):
    """Haft from the butt (x0, y0) to the head (x1, y1)."""
    B.rod(part, x0, y0, x1, y1, "L", "z")
    sun_head(part, x1, y1)
    return part


def surcoat(g, top, belt, hem_rows, folds):
    """Shade the white surcoat: a cool shadow down the far (right) side and under the shoulders, my own
    folds fanning from the belt (crease 'm', shade 'v' beside it, the lit crest left 'W'), a gold trim
    just inside the hem, and the brown belt."""
    coat = B.keys_at(g, {"W"})
    if not coat:
        return g
    for y in range(top, hem_rows[1] + 1):
        xs = sorted(x for x, yy in coat if yy == y)
        if not xs:
            continue
        r = xs[-1]
        for x in xs:
            if x >= r - 1 or y <= top + 1:
                g[y][x] = "v"
            elif x == r - 2 or (x == r - 3 and y % 2):
                g[y][x] = "v" if (x + y) % 2 else "W"  # a dithered edge into the shadow, as SF2's capes
    for (xa, ya), (xb, yb) in folds:
        for x, y in B.line_pts(xa, ya, xb, yb):
            if g[y][x] in "Wv":
                g[y][x] = "m"
                if g[y][x + 1] == "W":
                    g[y][x + 1] = "v"
    # the hem: per column, the lowest surcoat pixel; gold trim two rows above it
    for x in range(B.N):
        col = [y for y in range(hem_rows[0], hem_rows[1] + 1) if g[y][x] in "Wvm"]
        if col:
            yb = col[-1]
            if g[yb - 1][x] in "Wvm":
                g[yb - 1][x] = "z" if x % 3 else "Y"
    for x in range(B.N):
        if g[belt][x] in "Wvm":
            g[belt][x] = "L"
        if g[belt + 1][x] in "Wvm":
            g[belt + 1][x] = "N"
    return g


def idle():
    """Pass 2: the mace held like a sword in guard, the fist at the waist, the head up and forward of her."""
    g = idle_body()
    sword_arm(g, (53, 43), (50, 52), (45, 55))
    B.layer(g, mace(42, 54, 0, -1, (41, 59)))
    B.paste(g, FIST_V, 39, 50)
    return g


FIST_UP = """
.#####..
#ssses#.
#s#s#e#.
#s#s#e#.
#esee2#.
.#####..
"""


FIST_GRIP = """
.######.
#sssses#
#s#s#se#
#s#s#se#
#esseee#
.#zYYz#.
"""


def band(part, x0, y0, x1, y1, keys):
    """A limb segment from (x0, y0) to (x1, y1), as wide as `keys` (one key per column, across)."""
    n = max(abs(x1 - x0), abs(y1 - y0))
    half = len(keys) // 2
    for i in range(n + 1):
        cx, cy = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
        for j, k in enumerate(keys):
            x, y = int(round(cx + j - half)), int(round(cy))
            if B.inside(x, y):
                part[y][x] = k
    return part


def cast():
    """Pass 2: the mace raised high like a sword to the sky, the arm in one clean line from the
    shoulder (mail upper arm, elbow cop, gold vambrace, fist), a soft halo round the head."""
    import math
    g = idle_body()
    sword_arm(g, (53, 43), (50, 37), (47, 33))
    B.layer(g, mace(46, 30, 0, -1, (44, 35)))
    B.paste(g, FIST_V, 43, 26)
    hx, hy = 46.0, 30 - (4 + HAFT + HEAD_R)
    for i in range(0, 16, 2):
        a = math.radians(i * 22.5)
        x, y = int(round(hx + 7.4 * math.cos(a))), int(round(hy + 7.4 * math.sin(a)))
        if B.inside(x, y) and g[y][x] == ".":
            g[y][x] = "Y" if i % 4 == 0 else "W"
    return g


def idle_body():
    ox, oy = IX, IY
    g = underpaint(8, ox, oy)
    # costume regions, in the base sprite's own coordinates
    back = P(ox, oy, (13, 13), (32, 13), (32, 26), (13, 26))
    skirt = P(ox, oy, (14, 26), (31, 26), (32, 46), (13, 46))
    below = P(ox, oy, (12, 46), (33, 46), (33, 64), (12, 64))
    legs = P(ox, oy, (0, 28), (40, 28), (40, 54), (0, 54))
    boots = P(ox, oy, (0, 52), (40, 52), (40, 68), (0, 68))
    # the long dress panel is cut at the knee: the surcoat stops there
    B.erase(g, {(x, y) for x, y in below if g[y][x] in RED | SKIN | {"0", "J", "Q"}})
    clear_ink(g, below)
    B.flat(g, back | skirt, "W")
    tone = {"E": "3", "4": "3", "K": "2", "5": "2", "0": "1", "6": "1"}
    B.recolor(g, tone, legs)
    inner_ink_to(g, legs - skirt - back, "3")
    B.tones_to_mail(g)
    B.recolor(g, {"7": "N", "8": "L", "9": "z", "0": "Y", "J": "z", "Q": "Y", "E": "N", "K": "L"}, boots)
    leg = {(x, y) for x in range(62, 83) for y in range(71, 91)}
    B.erase(g, {(x, y) for x, y in leg if g[y][x] != "#"})
    clear_ink(g, leg)
    B.paste(g, BACK_LEG, 60, 71)
    B.erase(g, {(x, y) for x in range(38, 53) for y in range(76, 92)})
    B.paste(g, FRONT_BOOT, 40, 76)
    B.tones_to_mail(g)
    B.outline(g, colour_only=True)
    B.shadow(g, 88, [(46, 84), (43, 87), (46, 85), (52, 80)])
    surcoat(g, top=38, belt=49, hem_rows=(64, 72),
            folds=[((58, 52), (56, 70)), ((60, 53), (59, 64)), ((62, 52), (62, 70)), ((64, 56), (65, 69)),
                   ((66, 52), (68, 70)), ((59, 45), (58, 48)), ((67, 45), (67, 48))])
    head(g)
    B.erase(g, {(a, b) for a in range(38, 53) for b in range(37, 53)})
    B.paste(g, BACK, 47, 38)
    B.paste(g, SUN, 60, 42)
    return g


# ------------------------------------------------------------------ attack key (base: Sarah, monk, sprite 12)
AX, AY = 34, 27

PAULDRON_FWD = """
..######..
.#WYYYzz#.
#YYzzzzzL#
#zzzzLLLL#
##########
.#YzzzLL#.
..######..
"""

BACK_BOOT_LUNGE = """
..#YYzzL#.........
...#zzLLL#........
...#LzLLLN#.......
....#LzLLLN#......
.....#LzLLLN#.....
......#LzLLLN#....
.......#LzLLLN#...
........#LzLLN#...
.........#LzLLN#..
.........#LzLLLN#.
..........#LzLLN#.
..........#LzLLLN#
...........#zLLNN#
...........#NNNNN#
............#####.
"""

FIST_FWD = """
.######..
#sssses#.
#s#s#se##
#e#s#see#
#eeeeeee#
.#######.
"""


def attack():
    ox, oy = AX, AY
    g = underpaint(12, ox, oy)
    hair = {(x + ox, y + oy) for x in range(12, 39) for y in range(0, 17)}
    B.erase(g, {(x, y) for x, y in hair if g[y][x] in HAIR | {"0", "J", "Q", "#"} and not (x - ox >= 27 and y - oy >= 9)})
    torso = P(ox, oy, (19, 9), (39, 9), (37, 31), (22, 31), (18, 22))
    skirt = P(ox, oy, (19, 30), (37, 29), (50, 32), (50, 40), (31, 42), (20, 41))
    arm = P(ox, oy, (9, 14), (24, 13), (27, 23), (9, 24))
    fist = P(ox, oy, (0, 16), (10, 16), (10, 24), (0, 24))
    legs = P(ox, oy, (0, 31), (62, 31), (62, 49), (0, 49))
    boots = P(ox, oy, (0, 48), (62, 48), (62, 64), (0, 64))
    B.erase(g, {(x, y) for x, y in fist})
    B.erase(g, {(x, y) for x, y in arm if x - ox < 20})  # the arm is drawn new after the pose changes
    B.flat(g, torso | skirt, "W")
    tone = {"E": "3", "4": "3", "K": "2", "5": "2", "0": "1", "6": "1"}
    B.recolor(g, tone, arm)
    B.recolor(g, {"7": "3", "8": "3", "9": "2"}, legs - skirt)
    B.recolor(g, tone, legs - skirt)
    inner_ink_to(g, (legs | arm) - skirt - torso, "3")
    B.recolor(g, {"7": "N", "8": "L", "9": "z", "0": "Y", "J": "z", "Q": "Y", "E": "N", "K": "L"}, boots)
    B.erase(g, {(x, y) for x in range(77, 96) for y in range(75, 92)})
    B.erase(g, {(x, y) for x in range(38, 56) for y in range(75, 92)})
    B.paste(g, BACK_BOOT_LUNGE, 78, 75)
    B.paste(g, FRONT_BOOT, 39, 76)
    B.tones_to_mail(g)
    B.outline(g, colour_only=True)
    B.shadow(g, 88, [(44, 93), (40, 95), (44, 92), (52, 86)])
    surcoat(g, top=36, belt=55, hem_rows=(62, 70),
            folds=[((60, 58), (58, 68)), ((62, 58), (63, 67)), ((65, 58), (72, 64)), ((68, 59), (76, 63)),
                   ((70, 59), (80, 63)), ((60, 47), (59, 52)), ((69, 46), (69, 52))])
    B.paste(g, SUN, 61, 44)
    B.paste(g, HEAD, ox + 9, oy + 1)
    B.paste(g, PAULDRON_FWD, ox + 18, oy + 12)
    # Lyra's own strike (the D-103 overlap fix): a longer lunge, the trailing leg swung 5 px further
    # back, and the whole upper body leaning 5 px further into the blow
    g = B.shift(g, -5, 0)  # room for the longer stride inside the frame
    g = B.shear(g, 64, 91, 5, 55, 95)
    g = B.lean(g, 62, 30, -5)
    # a leftover scrap of the base's boot under the back thigh goes
    B.erase(g, [(x, y) for x in range(62, 77) for y in range(75, 80) if g[y][x] in "LN"])
    clear_ink(g, {(x, y) for x in range(60, 80) for y in range(74, 82)})
    B.outline(g, colour_only=True)
    B.reshadow(g, [(39, 93), (35, 95), (39, 91), (47, 85)])
    # pass 2: the arm extends from the shoulder and the mace continues its line like a blade, the round
    # head leading (drawn after the pose changes so every line stays straight)
    sword_arm(g, (46, 45), (38, 49), (31, 52))
    B.layer(g, mace(28, 53, -2, 1, (32, 55)))
    B.paste(g, FIST_H, 24, 50)
    return g


# ------------------------------------------------------------------ pass 2: the mace (the user: "She carries a
# mace. It should look like a sword in her hand but with a circular bit.")
# Held like a sword: a pommel below the fist, a short wrapped grip in it, a gold collar just above it,
# a straight 2 px haft rising the way a blade would, and a round head 9 px across. From the collar to the
# far edge of the head it is 24 px, and the whole weapon about 33: Bowie's sword (hilt and blade) in his
# attack frames measures about 32 (sheets.py: bowie 9 minus bowie 3).
HAFT, HEAD_R = 15, 4.5

# The sword hand, grip upright (idle, cast): the back of the hand toward us, the thumb wrapped over the
# grip at the top, three finger lines running in from the knuckle side, the gold cuff below.
FIST_V = """
.####..
#WWss#.
#sssse#
##Wsse#
#sssee#
##Wsee#
.#seee#
..#zYz#
"""

# The sword hand, grip level (attack): knuckles along the top, the fingers parted by short lines running
# down, the thumb under the grip at the front, the cuff at the wrist.
FIST_H = """
.##.##.#.
#W#W#Ws#z
#s#s#se#Y
#ssssee#z
#WWsee##.
.#####...
"""


def mace(cx, cy, dx, dy, pommel):
    """The mace on a new part: from the fist centre (cx, cy) along the step (dx, dy) (one of (0, -1),
    (-2, 1)): the gold collar, the straight haft, the round head; and the pommel at `pommel`."""
    import math
    part = B.new()
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    lx, ly = (-1, 0) if dx == 0 else (0, -1)  # the haft's lit side
    start = 4.0  # the collar sits just past the fist
    step = 1 / max(abs(ux), abs(uy))
    pts, t = [], start
    while t <= start + HAFT:
        pts.append((int(round(cx + ux * t)), int(round(cy + uy * t))))
        t += step
    for x, y in pts:
        part[y][x] = "L"
        part[y + ly][x + lx] = "z"
    for x, y in pts[:2]:  # the gold collar, wider than the haft
        for d in (-1, 0, 1, 2):
            a, b = (x + d - 1, y) if dx == 0 else (x, y + d - 1)
            part[b][a] = "Y" if d <= 0 else "z"
    hx, hy = cx + ux * (start + HAFT + HEAD_R), cy + uy * (start + HAFT + HEAD_R)
    for x, y in B.ellipse_pts(hx, hy, HEAD_R, HEAD_R):
        r = (x + 0.5 - hx) + (y + 0.5 - hy)
        part[y][x] = "W" if r < -4.6 else "Y" if r < -1.2 else "z" if r < 2.6 else "L"
    sx, sy = int(hx), int(hy)  # a small sun at the centre
    for a, b in ((sx, sy - 1), (sx - 1, sy), (sx + 1, sy), (sx, sy + 1)):
        part[b][a] = "Y"
    part[sy][sx] = "L"
    px, py = pommel
    for a, b in ((px, py), (px + 1, py), (px, py + 1), (px + 1, py + 1)):
        part[b][a] = "Y" if (a, b) == (px, py) else "z"
    return part


def sword_arm(g, shoulder, elbow, wrist):
    """Her arm, shoulder to wrist: the mail upper arm, a mail elbow cop at the bend, the gold vambrace
    on the forearm; each piece outlined apart."""
    upper = band(B.new(), *shoulder, *elbow, "1223")
    B.tones_to_mail(upper)
    B.layer(g, upper)
    fore = band(B.new(), *elbow, *wrist, "YzzL")
    for y in range(B.N):
        for x in range(B.N):
            if fore[y][x] != "." and (x + y) % 4 == 0:
                fore[y][x] = "L" if fore[y][x] != "Y" else "z"
    B.layer(g, fore)
    cop = B.new()
    ex, ey = elbow
    B.fill(cop, B.ellipse_pts(ex + 0.5, ey + 0.5, 2.2, 2.2), "v")
    cop[ey - 1][ex - 1] = "W"
    cop[ey + 1][ex + 1] = "m"
    B.layer(g, cop)
    return g


JOINTS = {
    "idle": {"base": {"near": [(11, 15), (12, 26), (4, 20)], "far": [(24, 14), (13, 18), (9, 11)],
                      "near leg": [(22, 34), (10, 46), (8, 60)], "far leg": [(22, 34), (30, 48), (32, 62)]},
             "ours": {"near": [(53, 43), (50, 52), (42, 54)], "near leg": [(62, 58), (50, 70), (47, 84)],
                      "far leg": [(62, 58), (67, 72), (69, 84)]}},
    "attack": {"base": {"near": [(24, 15), (14, 18), (4, 19)], "far": [(30, 12), (34, 12), (34, 16)],
                        "near leg": [(28, 34), (14, 42), (13, 56)], "far leg": [(28, 34), (40, 44), (56, 60)]},
               "ours": {"near": [(46, 45), (38, 49), (28, 53)], "near leg": [(56, 63), (44, 70), (43, 84)],
                        "far leg": [(58, 64), (74, 73), (88, 86)]}},
    "cast": {"base": {"near": [(11, 15), (12, 26), (4, 20)], "far": [(24, 14), (13, 18), (9, 11)],
                      "near leg": [(22, 34), (10, 46), (8, 60)], "far leg": [(22, 34), (30, 48), (32, 62)]},
             "ours": {"near": [(53, 43), (50, 37), (46, 30)], "near leg": [(62, 58), (50, 70), (47, 84)],
                      "far leg": [(62, 58), (67, 72), (69, 84)]}},
}


def frames():
    return {"idle": idle(), "attack": attack(), "cast": cast()}



PREVIEW = {  # the intermediate keys in the base's own colours, to inspect the underpainting
    "1": 0x002288, "2": 0x0044AA, "3": 0x0088CC, "4": 0x662200, "5": 0xAA6644, "6": 0xEEAA88,
    "7": 0x662222, "8": 0xAA2222, "9": 0xEE4444, "E": 0x444444, "K": 0x888888, "J": 0xCC6600,
    "Q": 0xEECC44, "0": 0xEEEEEE,
}


def main():
    fr = frames()
    pal = dict(PAL, **PREVIEW)
    ims = [B.to_image(fr[k], pal) for k in fr]
    os.makedirs(OUT, exist_ok=True)
    s = B.strip(ims)
    s.save(os.path.join(OUT, "lyra-battle.png"))
    B.preview(s, 4, grid=True).save(os.path.join(OUT, "lyra-battle@4x.png"))
    print("wrote out/lyra-battle.png", [k for k in fr])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        g = frames()[a[0]]
        box = [int(v) for v in a[1:5]] if len(a) >= 5 else [0, 0, 95, 95]
        print(B.ascii(g, *box))
    else:
        main()
