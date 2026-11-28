"""Azrael's attack-scene sprite (96x96), a reskin (D-103) on Shining Force II's Bowie, swordsman row,
and the Wings of Dawn variant (wings posed after Luke and Peter). Grammar:
planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I azrael.py                    # writes out/azrael-battle.png and out/azrael-winged-battle.png
    python3 -I azrael.py idle 40 20 70 60   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402

OUT = os.path.join(HERE, "out")

# 15 colours, ink included, on the Mega Drive's 8 levels, after his approved map sprite. Shared tones:
# 'G' is the hair's light and the blade; 'j' the blade's core and the wings' lit edge; 'A' the armour's
# dark and the cloak; 'L' the belt and the boots.
PAL = {
    "#": 0x000000,  # ink
    "h": 0x2222AA,  # hair shadow, wing shadow
    "H": 0x2266EE,  # hair, bright blue
    "G": 0x44AAEE,  # hair light, the psychic blade, feathers
    "j": 0xCCEEEE,  # the blade's white-hot core, the wings' lit edge
    "S": 0xEECCCC,  # pale skin
    "s": 0xAA8888,  # skin shade
    "A": 0x222244,  # armour dark, the cloak
    "a": 0x444466,  # armour, cloak light
    "b": 0x666688,  # armour mid
    "B": 0x8888AA,  # armour light
    "L": 0x884422,  # belt, boots
    "l": 0x442200,  # boots dark
    "Y": 0xEECC44,  # the gold buckle
    "W": 0xEEEEEE,  # specular
}

BASE_KEYS = {
    "#000000": "#",
    "#002463": "t", "#006DA5": "T",                       # trousers
    "#94B6D6": "w", "#FFFFFF": "0",                       # shirt, the shared white
    "#006D21": "c", "#00DB42": "C",                       # the green cape
    "#6B4908": "1", "#B59231": "2", "#FFDB7B": "3",       # hair, gloves, boots
    "#B54910": "o", "#FF9218": "O",                       # the hip pouch
    "#FFDBBD": "s",                                       # skin
}
BASE_FRAMES = {"idle": ("bowie", 0), "attack": ("bowie", 3)}
BASE_AT = {"idle": (42, 28), "attack": (40, 24)}


SETTLED = {}  # stray base pixels a region missed, settled to their neighbours (printed by main)


def P(ox, oy, *pts):
    return B.poly_pts([(x + ox, y + oy) for x, y in pts])


# Spiky blue hair from behind, the head turned left: spikes up and swept back, an ear and a sliver of
# pale cheek at the front edge (frame box 20 x 17). Drawn new.
HAIR = """
..........##........
.....##..#GH#.......
.....#G#.#GHh#..##..
.....#GH##GHh#.#Hh#.
....#GHHH#GHHh#HHh#.
....#GHHHGHHHhHHhh##
...#GGHHHHHHHhHHhhh#
...#GHHGHHHHHhHHhhh#
..#GHHHGHHHHhHHHhhh#
..#GHHGHHHHHhHHhhh#.
..#HHGHHHHHhHHHhhh#.
.#S#HGHHHHhHHHhhhh#.
#SS#HHHHHhHHHhhhh#..
#Ss#hHHHhHHhhhhh#...
#s#hhHhhHhhhhhh#....
.##hhhhhhhhhh##.....
...##########.......
"""


def armour(g, pts, band=4, phase=0):
    """Dark segmented armour: flat plate lit on the left, banded by ink rows every `band` px, each band's
    top row catching the light."""
    B.flat(g, pts, "b")
    rows = {}
    for x, y in pts:
        if g[y][x] == "b":
            rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        lo, hi = min(xs), max(xs)
        for x in xs:
            u = (x - lo) / max(1, hi - lo)
            k = "B" if u < 0.25 else "b" if u < 0.55 else "a" if u < 0.85 else "A"
            if (y + phase) % band == 0:
                k = "#" if 0.12 < u < 0.8 else "A"
            elif (y + phase) % band == 1:
                k = {"B": "W" if x % 3 == 0 else "B", "b": "B", "a": "b", "A": "a"}[k]
            g[y][x] = k
    return g


def cloak(g, pts, folds):
    """The dark cloak: flat, a lighter crest beside each of my folds, ink creases."""
    B.flat(g, pts, "A")
    for (xa, ya), (xb, yb) in folds:
        for x, y in B.line_pts(xa, ya, xb, yb):
            if (x, y) in pts and g[y][x] == "A":
                g[y][x] = "#"
                if g[y][x - 1] == "A":
                    g[y][x - 1] = "a"
    return g


def boots(g, pts):
    return B.recolor(g, {"1": "l", "2": "L", "3": "L", "0": "L", "t": "l", "T": "L"}, pts)


def gauntlets(g, pts):
    return B.recolor(g, {"1": "A", "2": "a", "3": "B", "0": "W", "s": "a", "w": "b"}, pts)


def blade(x0, y0, x1, y1):
    """The cyan psychic blade from the hilt (x0, y0) to the tip (x1, y1): a white-hot core inside a glow
    2 px either side, the glow broken into flickers along its edge. Returns a part to layer."""
    part = B.new()
    pts = B.line_pts(x0, y0, x1, y1)
    n = len(pts)
    steep = abs(y1 - y0) > abs(x1 - x0)
    for i, (x, y) in enumerate(pts):
        w = 2 if i < n - 3 else 1
        for d in range(-w, w + 1):
            a, b = (x + d, y) if steep else (x, y + d)
            if B.inside(a, b):
                part[b][a] = "j" if d == 0 else "G"
        if i % 4 == 2 and i < n - 2:
            a, b = (x - 3, y) if steep else (x, y - 3)
            if B.inside(a, b):
                part[b][a] = "G"
    hx, hy = x0, y0
    for d in (-2, -1, 0, 1, 2):
        a, b = (hx + d, hy) if not steep else (hx, hy + d)
        if B.inside(a, b):
            part[b][a] = "a"
    return part


def dagger(x0, y0, x1, y1):
    """A short cyan psychic dagger from the hilt (x0, y0) to the point (x1, y1): the blade's glow
    treatment (a white-hot core, the cyan glow, flickers off its edge), narrower, with a dark guard
    across the hilt. Returns a part to layer."""
    part = B.new()
    pts = B.line_pts(x0, y0, x1, y1)
    n = len(pts)
    steep = abs(y1 - y0) > abs(x1 - x0)
    for i, (x, y) in enumerate(pts):
        w = 1 if i < n - 2 else 0
        for d in range(-w, w + 1):
            a, b = (x + d, y) if steep else (x, y + d)
            if B.inside(a, b):
                part[b][a] = "j" if d == 0 and i < n - 1 else "G"
        if i % 3 == 1 and 1 < i < n - 1:
            a, b = (x - 2, y) if steep else (x, y - 2)
            if B.inside(a, b):
                part[b][a] = "G"
    for d in (-2, -1, 0, 1, 2):
        a, b = (x0 + d, y0) if steep else (x0, y0 + d)
        if B.inside(a, b):
            part[b][a] = "a"
    return part


FIST = """
.####.
#BBba#
#b#aA#
#baaA#
#aaAA#
.####.
"""


def forearm(x0, y0, x1, y1):
    """A dark armoured forearm (lit top edge), for the hands that hold the daggers."""
    part = B.new()
    n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(n + 1):
        cx, cy = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
        for d, k in ((-1, "B"), (0, "b"), (1, "a"), (2, "A")):
            x, y = int(round(cx)), int(round(cy + d))
            if B.inside(x, y):
                part[y][x] = k
    return part


GRIP = """
.....#####......
....#BBbba#.....
...#BbbbaaA#....
...#b#b#aaA####.
...#bb#aaAA#bba#
....#aaaaA#bbaa#
....######bbaaA#
...#BBbba#aaaA#.
..#Bbbaaa#AAA#..
..#b#b#aA####...
..#bbaaaA#......
...#aaaA#.......
....####........
"""


# The front leg and both boots at idle (frame x 45-58 and 64-76): an armoured greave with a knee cop
# standing proud of the line, a flared cuff, plain brown boots. Drawn new.
FRONT_LEG = """
.......#Bbbaa#
.......#Bbbaa#
......#Bbbbaa#
......#Bbbaaa#
.....#BBbbaa#.
....#WBBbbaA#.
....#BBbbaaA#.
.....##bbaA#..
......#Bbaa#..
......#Bbaa#..
......#Bbaa#..
.....#Bbbaa#..
.....#Bbbaa#..
.....#Bbaaa#..
.....#Bbaa#...
.....#WBba#...
....#BBbbaa#..
....########..
....#LLLLl#...
....#LLLll#...
...#LLLLll#...
...#LLLlll#...
..#LLLLlll#...
.#LLLLLlll#...
#LLLLLLlll#...
#lllllllll#...
.#########....
"""

BACK_BOOT = """
....#LLLl#...
....#LLll#...
....#LLLll#..
....#LLLll#..
....#LLLLll#.
....#LLLLlll#
....#lllllll#
.....#######.
"""


def idle():
    ox, oy = BASE_AT["idle"]
    g = B.from_base("bowie", 0, BASE_KEYS, ox, oy)
    B.erase(g, {(x + ox, y + oy) for x in range(5, 21) for y in range(0, 13)})
    zone = P(ox, oy, (21, 12), (53, 12), (53, 37), (28, 37))
    cape = {(x, y) for y in range(B.N) for x in range(B.N) if g[y][x] in "cC" or ((x, y) in zone and g[y][x] in "tT#")}
    B.erase(g, cape)
    torso = P(ox, oy, (8, 12), (24, 12), (28, 36), (8, 37))
    legs = P(ox, oy, (5, 35), (32, 35), (32, 54), (5, 54))
    feet = P(ox, oy, (0, 53), (40, 53), (40, 64), (0, 64))
    fists = P(ox, oy, (0, 24), (16, 24), (16, 37), (0, 37))
    belt = P(ox, oy, (14, 30), (28, 30), (28, 36), (14, 36))
    gauntlets(g, fists)
    armour(g, torso - fists, band=5)
    armour(g, legs, band=8, phase=3)
    boots(g, feet)
    B.recolor(g, {"o": "L", "O": "Y", "2": "L", "3": "Y", "1": "l", "0": "B", "w": "b"}, belt)
    B.outline(g, colour_only=True)
    # the new cloak drapes from both shoulders over his back to the calves, seen from behind, its hem
    # ragged; the near arm and the front leg come out from under it
    shape = B.poly_pts([(59, 40), (67, 39), (73, 50), (78, 64), (81, 80), (77, 78), (74, 83), (70, 79),
                        (66, 84), (63, 78), (60, 81), (61, 66), (62, 52)])
    part = B.new()
    B.fill(part, shape, "A")
    cloak(part, shape, [((65, 44), (66, 80)), ((68, 47), (72, 80)), ((71, 53), (77, 78)), ((63, 56), (63, 76))])
    for x, y in shape:
        if part[y][x] == "A" and (x + y) % 2 == 0 and x <= min(a for a, b in shape if b == y) + 1:
            part[y][x] = "a"
    B.layer(g, part)
    sh = {(x, y) for x in range(B.N) for y in range(86, 92) if g[y][x] == "#" and not any(
        B.inside(x + a, y + b) and g[y + b][x + a] not in ".#" for a, b in B.NB4)}
    B.erase(g, sh)
    B.shadow(g, 88, [(46, 86), (42, 88), (44, 84), (52, 76)])
    B.paste(g, HAIR, 46, 23)
    B.fill(g, {(x, 39) for x in range(51, 60)} | {(x, 40) for x in range(52, 60)}, "a")
    B.erase(g, {(x, y) for x in range(40, 56) for y in range(51, 66)})
    B.erase(g, {(x, y) for x in range(44, 59) for y in range(66, 92)})
    B.erase(g, {(x, y) for x in range(64, 77) for y in range(82, 92)})
    B.paste(g, FRONT_LEG, 45, 64)
    B.paste(g, BACK_BOOT, 64, 82)
    B.shadow(g, 88, [(46, 86), (42, 88), (44, 84), (52, 76)])
    # two psychic daggers (the user: a soulknife, a blade in each hand): the near one held ready,
    # point forward and low; the far one reversed, point down
    B.layer(g, forearm(56, 61, 50, 63))
    B.layer(g, dagger(50, 67, 46, 79))
    B.paste(g, FIST, 47, 61)
    B.layer(g, forearm(56, 55, 46, 56))
    B.layer(g, dagger(41, 57, 29, 61))
    B.paste(g, FIST, 40, 53)
    SETTLED["idle"] = B.settle(g, PAL)
    return g


LUNGE = (-5, 4)  # (lean, back-leg swing) of the attack, px

# The lunge's lower legs (pass 2): armoured greaves with knee cops and brown boots, drawn new; the
# front shin planted, the back one trailing to the toe.
LUNGE_FRONT = """
.........#WBbaA#.
........#BBbbaA#.
........##bbaA#..
.......#Bbba#....
.......#Bbba#....
......#Bbbaa#....
......#WBbaa#....
.....#BBbbaa#....
.....########....
.....#LLLLl#.....
....#LLLLll#.....
...#LLLLlll#.....
..#LLLLLlll#.....
.#lllllllll#.....
..##########.....
"""

LUNGE_BACK = """
..#BBbaA#...............
...#BBbaA#..............
...#WBbaaA#.............
....#BBbaA#.............
.....#Bbba#.............
......#Bbba#............
.......#Bbba#...........
........#Bbbaa#.........
.........#Bbbaa#........
..........#WBbaa#.......
...........#########....
...........#LLLLLl#.....
............#LLLLll#....
.............#LLLLll#...
..............#LLLLll#..
..............#LLLLLll#.
..............#lllllll#.
...............#######..
"""


def attack():
    ox, oy = BASE_AT["attack"]
    g = B.from_base("bowie", 3, BASE_KEYS, ox, oy)
    B.erase(g, {(x + ox, y + oy) for x in range(4, 22) for y in range(14, 30)})
    zone = P(ox, oy, (14, 0), (50, 0), (50, 34), (24, 34))
    cape = {(x, y) for y in range(B.N) for x in range(B.N) if g[y][x] in "cC" or ((x, y) in zone and g[y][x] in "tT")}
    torso = P(ox, oy, (8, 26), (26, 26), (30, 48), (10, 48))
    legs = P(ox, oy, (0, 46), (40, 46), (40, 60), (0, 60))
    feet = P(ox, oy, (0, 58), (48, 58), (48, 68), (0, 68))
    fists = P(ox, oy, (0, 34), (14, 34), (14, 48), (0, 48))
    belt = P(ox, oy, (18, 26), (37, 26), (37, 48), (18, 48))
    gauntlets(g, fists)
    B.recolor(g, {"1": "l", "2": "L", "3": "Y", "T": "b", "t": "a", "w": "b", "0": "W", "o": "L", "O": "Y"}, belt - torso)
    armour(g, (torso - fists) - cape, band=5)
    armour(g, legs - cape, band=8, phase=3)
    boots(g, feet)
    B.recolor(g, {"o": "L", "O": "Y", "2": "L", "3": "Y", "1": "l", "0": "B", "w": "b"}, belt)
    # his own cloak (pass 2): Bowie's cape is erased; the dark cloak streams back level from the
    # shoulders behind him, its trailing edge torn into points
    B.erase(g, cape)
    zone = {(x, y) for x in range(50, 96) for y in range(16, 66)}
    for _ in range(4):  # the cape's own outline, left floating, goes too
        B.erase(g, [(x, y) for x, y in zone if g[y][x] == "#" and not any(
            B.inside(x + a, y + b) and g[y + b][x + a] not in ".#" for a, b in B.NB4)])
    B.outline(g, colour_only=True)
    shape = B.poly_pts([(57, 44), (66, 41), (78, 42), (88, 45), (93, 50), (88, 54), (92, 59), (85, 61),
                        (88, 66), (79, 64), (71, 63), (63, 59), (59, 52)])
    behind = {(x, y) for x, y in shape if g[y][x] == "."}
    part = B.new()
    B.fill(part, behind, "A")
    cloak(part, behind, [((66, 46), (88, 50)), ((64, 51), (86, 57)), ((66, 56), (82, 62)), ((70, 43), (84, 46))])
    for x, y in behind:
        if part[y][x] == "A" and y <= min(b for a, b in behind if a == x) + 1:
            part[y][x] = "a"
    B.layer(g, part)
    B.paste(g, HAIR, 44, 37)
    # the dual strike: the near dagger thrust forward at the enemy, the far one raised back to slash
    B.erase(g, {(x, y) for x in range(38, 55) for y in range(57, 73) if g[y][x] not in "lLY"})
    B.layer(g, forearm(66, 54, 70, 47))
    B.layer(g, dagger(70, 42, 77, 31))
    B.paste(g, FIST, 67, 41)
    B.layer(g, forearm(57, 62, 44, 61))
    B.layer(g, dagger(39, 61, 24, 57))
    B.paste(g, FIST, 38, 58)
    B.erase(g, {(x, y) for x in range(40, 58) for y in range(76, 92)})
    B.erase(g, {(x, y) for x in range(66, 96) for y in range(72, 92)})
    B.paste(g, LUNGE_FRONT, 40, 76)
    B.paste(g, LUNGE_BACK, 67, 72)
    B.outline(g, colour_only=True)
    # the lean and stride (pass 2, for the overlap with Bowie): deeper into the thrust, the back leg
    # swung further back
    g = B.shear(g, 68, 91, LUNGE[1], 61, 95)
    g = B.lean(g, 66, 30, LUNGE[0])
    B.reshadow(g, [(44, 90), (46, 86)], y0=90)
    SETTLED["attack"] = B.settle(g, PAL)
    return g


# ------------------------------------------------------------------ Wings of Dawn

def wing(root, wrist, tip, n, len0, len1, dir0, dir1):
    """A feathered wing, seen from behind: a leading edge from the root through the wrist to the tip;
    n flight feathers radiating from it, short and pointing down near the body, long and pointing out
    at the tip; each feather tapered, lit on its upper edge, drawn with its own ink ring (outer ones
    first); two rows of small scalloped coverts over their bases. Returns a part."""
    import math
    part = B.new()
    edge = B.line_pts(*root, *wrist)[:-1] + B.line_pts(*wrist, *tip)
    m = len(edge)
    ends = []
    for i in range(n):
        t = i / (n - 1)
        x, y = edge[int(t * (m - 1))]
        dx, dy = dir0[0] + (dir1[0] - dir0[0]) * t, dir0[1] + (dir1[1] - dir0[1]) * t
        d = math.hypot(dx, dy)
        ln = len0 + (len1 - len0) * t
        ends.append((x + dx / d * ln, y + dy / d * ln))
    # a backing so no daylight shows between feathers: the hull of the edge and the feather ends
    B.fill(part, B.poly_pts([root] + [(x, y) for x, y in ends] + [tip, wrist]), "h")
    for i in reversed(range(n)):
        t = i / (n - 1)
        x, y = edge[int(t * (m - 1))]
        dx, dy = dir0[0] + (dir1[0] - dir0[0]) * t, dir0[1] + (dir1[1] - dir0[1]) * t
        d = math.hypot(dx, dy)
        dx, dy = dx / d, dy / d
        ln = len0 + (len1 - len0) * t
        px, py = -dy, dx  # across the feather
        quad = [(x + px * 3.0, y + py * 3.0), (x - px * 3.0, y - py * 3.0),
                (x + dx * ln - px * 1.4, y + dy * ln - py * 1.4), (x + dx * ln + px * 1.4, y + dy * ln + py * 1.4)]
        f = B.new()
        for a, b in B.poly_pts(quad):
            side = (a - x) * px + (b - y) * py
            f[b][a] = "j" if side > 1.0 else "G" if side > -0.6 else "h"
        B.layer(part, f)
    for row, k0 in ((5, "G"), (2.5, "G"), (0, "j")):
        cov = B.new()
        for j in range(0, m, 3):
            x, y = edge[j]
            t = j / (m - 1)
            dx, dy = dir0[0] + (dir1[0] - dir0[0]) * t, dir0[1] + (dir1[1] - dir0[1]) * t
            d = math.hypot(dx, dy)
            cx, cy = x + dx / d * (row + 1.5), y + dy / d * (row + 1.5)
            for a, b in B.ellipse_pts(cx, cy, 2.2, 2.0):
                cov[b][a] = k0 if b <= cy else "G"
        B.layer(part, cov)
    return part


def winged(frame, wings):
    """The approved body with wings behind it: drawn first, the body laid over with its own ring."""
    body = frame()
    g = B.new()
    for w in wings:
        B.layer(g, w)
    for y in range(B.N):
        for x in range(B.N):
            if body[y][x] != ".":
                g[y][x] = body[y][x]
    return g


def idle_winged():
    near = wing((56, 46), (42, 28), (16, 14), 14, 12, 22, (-0.2, 1.0), (-1.0, 0.45))
    far = wing((64, 44), (74, 26), (90, 12), 12, 10, 18, (0.2, 1.0), (1.0, 0.55))
    return winged(idle, [far, near])


def attack_winged():
    near = wing((56, 48), (44, 34), (20, 26), 14, 10, 20, (0.1, 1.0), (-0.9, 0.6))
    far = wing((64, 44), (75, 29), (87, 18), 12, 10, 13, (0.3, 1.0), (1.0, 0.6))
    return winged(attack, [far, near])


def frames():
    return {"idle": idle(), "attack": attack()}


def frames_winged():
    return {"idle": idle_winged(), "attack": attack_winged()}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fr in (("azrael", frames()), ("azrael-winged", frames_winged())):
        s = B.strip([B.to_image(fr[k], PAL) for k in fr])
        s.save(os.path.join(OUT, "%s-battle.png" % name))
        print("wrote out/%s-battle.png" % name, list(fr), "strays settled:", SETTLED)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        g = frames()[a[0]]
        box = [int(v) for v in a[1:5]] if len(a) >= 5 else [0, 0, 95, 95]
        print(B.ascii(g, *box))
    else:
        main()
