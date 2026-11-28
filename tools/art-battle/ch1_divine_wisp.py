"""The divine wisp's attack-scene sprite (96x96), Q-30, and the dark wisp, its palette twin: the user's own design
(Art Assets/Monster Sprites/Divine Wisp *.png and Divine Wisp Dark *.png, the three-quarter East view) drawn by hand.
Shining Force II's dark smoke (enemies/dark-smoke.png, battle frames 0 and 4) gives only the scale and the stance:
hanging in the air at idle, surging forward with its tendrils thrown out in the attack. Facing right, as SF2's
enemies stand; the export mirrors it. Method: ch1_kit.py, as ch1_lemure.py.

A ragged flame spirit floating over its shadow: a white-hot core, two slanted hollow eyes in it, and a crown of
flame tongues, two tall ones curling up like horns, the rest licking out at the sides; below the core the tongues
cool into smoke and hang as wavy tendrils curling at their ends, the longest trailing a loose fleck or two. The
streaks run along the tongues and the tendrils as the user's strokes do. In the attack the wisp surges toward the
heroes: its tongues stream back, the core flares, the eyes narrow, and two tendrils lash forward.

    python3 -I ch1_divine_wisp.py                    # writes out/ch1-divine-wisp-battle.png and -dark-wisp-
    python3 -I ch1_divine_wisp.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch1_kit as C  # noqa: E402
from ch1_imp import over, polyline, moved  # noqa: E402,F401

# 11 colours, ink included, every channel on the Mega Drive's 8 levels: the user's cream, gold and warm grey sampled
# from Divine Wisp East.png and snapped to the 8 levels. The dark wisp keeps every key and swaps the colours for the
# user's blues sampled from Divine Wisp Dark East.png.
PAL = {
    "#": 0x000000,
    "W": 0xEEEEEE,  # the core, white-hot; the eyes' light
    "C": 0xEEEECC,  # the flame, cream
    "Y": 0xEEEEAA,  # the flame's outer tongues
    "G": 0xCCAA66,  # the streaks; the tongues' tips
    "T": 0x886644,  # the tips' shade; the eyes' rims
    "t": 0x664422,  # the deepest streaks; the eyes' rims
    "S": 0xAAAAAA,  # smoke, lit
    "s": 0x888888,  # smoke
    "d": 0x666666,  # smoke, shade; its streaks
    "D": 0x444444,  # smoke, deepest; the far tendrils
}
PAL_DARK = {
    "#": 0x000000,
    "W": 0xEEEEEE,
    "C": 0xAACCEE,
    "Y": 0x88AACC,
    "G": 0x6688CC,
    "T": 0x446688,
    "t": 0x224466,
    "S": 0x8888AA,
    "s": 0x666688,
    "d": 0x444466,
    "D": 0x222244,
}
BASE_FRAMES = {"idle": (C.ENEMIES + "dark-smoke", 0), "attack": (C.ENEMIES + "dark-smoke", 4)}
FLAME = ("W", "C", "Y", "G", "T", "t")
SMOKE = ("S", "s", "d", "D")


def mass(pts, tone, tones=(), lines=(), where=None):
    """One part on its own grid: its outline's points chosen by hand, filled flat; then each (shape, key) laid in
    order, every shape placed by hand; then each (line, key), every stroke drawn by hand."""
    g = B.new()
    body = B.poly_pts(pts)
    B.fill(g, body, tone)
    for p, k in tones:
        B.fill(g, B.poly_pts(p) & body, k)
    for ln, k in lines:
        polyline(g, ln, k, where=where or FLAME + SMOKE)
    return g


def tendril(path, wide, k="s", lit="S", tip="d", tip_from=None):
    """A smoke tendril: a hand-drawn stroke, two pixels wide along its first `wide` points (the second pixel in the
    lit tone, the side toward the core), one pixel after, its last points from `tip_from` in the shade tone."""
    g = B.new()
    polyline(g, path, k)
    polyline(g, [(x + 1, y) for x, y in path[:wide]], lit)
    if tip_from is not None:
        polyline(g, path[tip_from:], tip)
    return g


def finish(g, shadow):
    B.outline(g, colour_only=True)
    B.shadow(g, 89, shadow)
    return g


# ---------------------------------------------------------------- idle (stance: dark smoke 0; hanging in the air)
# Every tongue is its own part, a brush stroke drawn by hand (brush(): its path's points and the width at each chosen
# by hand from the East view), broad at the root and wavy, laid back to front so a line of ink parts each from the
# one behind it, as the user's strokes part them. Its tones are rings round its tip, three radii chosen by hand (cut
# to the tongue: cream at the root, then gold, the tip shaded), and a streak or two drawn by hand along it.
# (path of (x, y, width), radii, streaks)
CROWN = [
    ([(41, 30, 9), (36, 28, 6), (31, 26, 4), (28, 24, 2), (26, 22, 1)], (9, 5, 2), [[(38, 29), (33, 27)]]),  # U9
    ([(43, 22, 8), (39, 17, 5), (36, 13, 3), (35, 10, 1), (36, 8, 1)], (9, 5, 2), [[(41, 19), (38, 15)]]),  # U10
    ([(59, 22, 8), (63, 17, 5), (66, 13, 3), (67, 10, 1), (66, 8, 1)], (9, 5, 2), [[(61, 19), (64, 15)]]),  # U11
    ([(62, 37, 10), (66, 38, 7), (70, 40, 4), (72, 43, 2), (72, 46, 1)], (9, 5, 2), [[(64, 38), (68, 39)]]),  # U12
    ([(42, 35, 12), (36, 33, 9), (31, 31, 6), (27, 29, 4), (24, 27, 2), (22, 25, 1), (22, 23, 1)], (13, 7, 2),
     [[(38, 34), (32, 32), (27, 30)]]),                                                     # U5, out at the left
    ([(42, 42, 10), (36, 43, 7), (31, 44, 4), (27, 46, 2), (24, 48, 1), (23, 50, 1)], (11, 6, 2),
     [[(39, 43), (33, 43), (29, 45)]]),                                                     # U0, low at the left
    ([(44, 25, 11), (39, 21, 8), (35, 18, 5), (31, 16, 3), (28, 15, 1), (27, 17, 1)], (11, 6, 2),
     [[(42, 23), (37, 20), (33, 17)]]),                                                     # U4, up at the left
    ([(61, 31, 14), (66, 29, 9), (70, 28, 5), (72, 29, 2), (73, 31, 1)], (9, 5, 2),
     [[(63, 31), (67, 30), (70, 29)]]),                                                     # U7, out at the right
    ([(59, 27, 10), (63, 22, 6), (66, 19, 3), (68, 18, 1), (69, 20, 1)], (8, 5, 2),
     [[(61, 24), (64, 21)]]),                                                               # U6, up at the right
    ([(62, 42, 10), (66, 46, 7), (68, 50, 4), (69, 54, 2), (69, 58, 1), (67, 59, 1)], (11, 6, 2),
     [[(64, 44), (67, 48), (68, 53)]]),                                                     # U8, hanging at the right
    ([(51, 22, 9), (51, 16, 5), (52, 11, 2), (53, 9, 1)], (9, 5, 2), [[(51, 20), (51, 14)]]),  # U3, between the horns
    ([(45, 24, 14), (42, 18, 10), (40, 12, 6), (40, 8, 4), (41, 4, 2), (43, 2, 1), (45, 2, 1)], (15, 8, 2),
     [[(44, 22), (41, 16), (40, 11), (41, 6)], [(47, 21), (44, 16)]]),                      # U1, the left horn
    ([(58, 24, 14), (61, 18, 10), (63, 12, 6), (63, 8, 4), (62, 4, 2), (60, 2, 1), (58, 2, 1)], (15, 8, 2),
     [[(59, 22), (62, 16), (63, 11), (63, 6)], [(56, 21), (59, 16)]]),                      # U2, the right horn
]
# The hem: the tongues hanging below the core, swaying and curling at their ends, gold toward the tip; the far first.
HEM = [
    ([(43, 46, 11), (37, 47, 9), (31, 49, 7), (27, 52, 5), (24, 56, 3), (23, 60, 2), (24, 62, 1), (26, 61, 1)],
     (14, 7, 2), [[(41, 47), (35, 48), (30, 51), (26, 54), (24, 58)]]),                     # L1, out at the left
    ([(59, 46, 10), (61, 51, 7), (63, 56, 5), (63, 61, 3), (62, 65, 2), (60, 66, 1)], (11, 6, 2),
     [[(60, 49), (62, 54), (63, 59)]]),                                                     # L6, far right
    ([(41, 50, 10), (37, 54, 7), (35, 58, 5), (34, 62, 3), (34, 66, 2), (32, 69, 1), (30, 69, 1)], (12, 6, 2),
     [[(40, 52), (37, 56), (35, 60), (34, 64)]]),                                           # L2, far left
    (([(46, 51, 10), (43, 56, 7), (42, 61, 5), (42, 66, 3), (43, 70, 2), (45, 72, 1), (47, 71, 1)], (13, 7, 2),
     [[(45, 53), (43, 58), (42, 63), (42, 68)]]),                                           # L3, and as one with it:
     ([(55, 49, 10), (56, 55, 7), (57, 61, 4), (58, 66, 3), (59, 69, 2), (61, 69, 1), (62, 67, 1)], (12, 6, 2),
     [[(55, 52), (56, 58), (57, 63)]]),                                                     # L5
     ([(50, 50, 10), (49, 56, 8), (48, 62, 6), (48, 68, 4), (47, 73, 3), (45, 77, 2), (45, 80, 1), (47, 81, 1)],
     (17, 9, 2), [[(50, 53), (49, 59), (48, 65), (48, 70), (46, 75)]]),                     # L4, the longest
    ),
]
# The smoke between the tongues: wisps of the user's grey behind the flame, curling where they show
WISPS = [
    ([(38, 42, 7), (31, 42, 5), (26, 41, 3), (22, 42, 2), (20, 44, 1), (21, 46, 1)], [(33, 42), (27, 42), (23, 43)]),
    ([(38, 52, 6), (33, 56, 5), (29, 60, 4), (27, 64, 3), (25, 67, 2), (26, 69, 1)], [(35, 55), (31, 59), (28, 63)]),
    ([(46, 57, 6), (45, 62, 5), (44, 67, 4), (42, 72, 3), (39, 75, 2), (37, 75, 1)], [(45, 60), (44, 66), (42, 71)]),
    ([(53, 56, 6), (53, 62, 4), (53, 67, 3), (54, 71, 2), (55, 73, 1)], [(53, 59), (53, 66)]),
    ([(60, 52, 6), (65, 57, 5), (67, 62, 4), (68, 66, 3), (67, 70, 2), (65, 71, 1)], [(63, 55), (66, 60), (67, 65)]),
]
# The core, laid last without a ring so the tongues' roots melt into it: cream, white-hot in lobes round the face,
# short streaks starting at its rim
CORE = [(40, 24), (46, 20), (53, 19), (59, 21), (63, 25), (66, 30), (66, 37), (64, 43), (60, 47), (54, 50),
        (47, 51), (41, 48), (37, 44), (35, 38), (36, 31)]
CORE_TONES = [([(44, 26), (44, 21), (47, 23), (50, 24), (53, 21), (56, 23), (58, 20), (60, 25), (62, 30), (64, 34),
                (61, 38), (59, 43), (55, 42), (52, 49), (49, 49), (48, 42), (43, 41), (42, 36), (39, 33), (40, 30)],
               "W")]
CORE_LINES = [([(41, 25), (39, 23)], "Y"), ([(38, 34), (36, 33)], "Y"), ([(40, 43), (38, 45)], "Y"),
              ([(63, 29), (65, 28)], "Y"), ([(62, 42), (64, 44)], "Y"), ([(45, 47), (45, 50)], "Y"),
              ([(54, 47), (54, 50)], "Y"), ([(58, 22), (59, 21)], "Y"), ([(50, 48), (50, 51)], "Y")]
# The face, three-quarter right, in the white of the core: the near eye a slanted almond, high at its outer corner
# and low at its inner (a scowl), rimmed dark, its light showing through; the far eye at the edge, narrower,
# slanting the other way.
FACE = """
ttt..........tt
.tYYtt......tYt
.tYWWYtt...tWYt
..ttWWWYt..tYt.
....tttt....t..
"""
FACE_AT = (46, 31)
FLECKS = [(36, 75), (37, 75), (52, 76), (40, 78), (58, 73)]


def ring_tones(tip, radii):
    """The tongue's tones as rings round its tip: gold within the first radius, the deeper gold within the second,
    the shade within the third (all chosen by hand per tongue)."""
    (x, y), (r1, r2, r3) = tip, radii
    return [(B.ellipse_pts(x, y, r1, r1), "Y"), (B.ellipse_pts(x, y, r2, r2), "G"), (B.ellipse_pts(x, y, r3, r3), "T")]


def brush(path):
    """A brush stroke drawn by hand: its path's points and the width at each chosen by hand; the outline runs either
    side of the path at half the width (a width of 1 or less is the tip)."""
    left, right = [], []
    for i, (x, y, w) in enumerate(path):
        ax, ay = path[max(0, i - 1)][:2]
        bx, by = path[min(len(path) - 1, i + 1)][:2]
        dx, dy = bx - ax, by - ay
        n = max(1e-6, (dx * dx + dy * dy) ** 0.5)
        nx, ny = -dy / n * w / 2, dx / n * w / 2
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    return B.poly_pts(left + right[::-1]) | {(x, y) for x, y, _ in path}


def tongue(*strokes):
    """One part of the flame: one stroke, or several laid as one (no ink between them, their streaks part them).
    A stroke is (path, radii, streaks)."""
    g = B.new()
    for path, radii, streaks in strokes:
        body = brush(path)
        B.fill(g, body, "C")
        for shape, k in ring_tones(path[-1][:2], radii):
            B.fill(g, shape & body, k)
        for ln in streaks:
            polyline(g, ln, "G", where=("C", "Y"))
            polyline(g, ln, "T", where=("G",))
    return g


def wisp_part(path, streak):
    """A wisp of smoke: a brush stroke drawn by hand in the smoke's grey, lit at its root, its streak drawn by hand
    in the shade."""
    g = B.new()
    body = brush(path)
    B.fill(g, body, "s")
    x, y = path[0][:2]
    B.fill(g, B.ellipse_pts(x, y, 6, 6) & body, "S")
    polyline(g, streak, "d", where=("s", "S"))
    return g


def flecks(g, pts, k="s"):
    for x, y in pts:
        if g[y][x] == ".":
            g[y][x] = k
    return g


def wisp(wisps, crown, hem, core, core_tones, core_lines, face, face_at, motes):
    g = B.new()
    for pts, streak in wisps:
        over(g, wisp_part(pts, streak))
    for t in crown + hem:
        over(g, tongue(*t) if isinstance(t[0], tuple) else tongue(t))
    c = mass(core, "C", core_tones, core_lines)
    C.patch(c, face_at[0], face_at[1], face)
    B.layer(g, c, ring=False)
    return flecks(g, motes)


def idle():
    g = wisp(WISPS, CROWN, HEM, CORE, CORE_TONES, CORE_LINES, FACE, FACE_AT, FLECKS)
    return finish(g, [(38, 58), (35, 61), (38, 58)])


# ---------------------------------------------------------------- attack (stance: dark smoke 4; it surges)
# The wisp surges toward the heroes: the whole flame carried forward, every tongue swept back as if into a wind (each
# point of the idle's strokes pulled back by a share of its reach from the core, as ch1_lemure.py leans its mass),
# the tongues at the front folded away and two new tongues lashing out at the heroes in their place, hooked at the
# tips; the core flares, the eyes narrow, and embers stream off behind.
SURGE = (8, 1)        # the whole flame carried forward and down
SWEEP = 0.32          # each point pulled back by this share of its reach from the core
HUB = (51, 35)        # the core's centre in the idle


def swept(path):
    dx, dy = SURGE
    out = []
    for x, y, w in path:
        r = ((x - HUB[0]) ** 2 + (y - HUB[1]) ** 2) ** 0.5
        out.append((round(x - SWEEP * r + dx), round(y + dy), w))
    return out


def swept_stroke(stroke):
    path, radii, streaks = stroke
    tip = swept(path)
    # the streaks ride with their tongue: each streak point moved as the stroke point nearest it
    moved_streaks = []
    for ln in streaks:
        m = []
        for x, y in ln:
            i = min(range(len(path)), key=lambda j: (path[j][0] - x) ** 2 + (path[j][1] - y) ** 2)
            m.append((x + tip[i][0] - path[i][0], y + tip[i][1] - path[i][1]))
        moved_streaks.append(m)
    return (tip, radii, moved_streaks)


def swept_part(part):
    return tuple(swept_stroke(t) for t in part) if isinstance(part[0], tuple) else swept_stroke(part)


FRONT = (3, 6, 7, 8)   # U12, U7, U6, U8: the tongues at the front, folded away in the surge
LASHES = [
    ([(66, 37, 12), (72, 36, 8), (77, 34, 6), (82, 32, 4), (86, 31, 2), (89, 32, 1), (90, 35, 1), (89, 37, 1)],
     (12, 6, 2), [[(68, 37), (73, 36), (78, 34), (82, 33)]]),
    ([(66, 45, 11), (71, 48, 8), (76, 51, 5), (81, 54, 3), (85, 55, 2), (88, 54, 1), (89, 52, 1)],
     (11, 6, 2), [[(68, 46), (72, 49), (77, 52)]]),
    ([(64, 23, 9), (69, 21, 6), (73, 20, 3), (76, 20, 1), (78, 22, 1)], (8, 4, 2), [[(66, 22), (70, 21)]]),
]
CORE_A = [(x + SURGE[0], y + SURGE[1]) for x, y in CORE]
CORE_A_TONES = [([(43, 26), (44, 20), (48, 22), (51, 22), (54, 19), (57, 22), (60, 20), (62, 25), (65, 30),
                  (67, 35), (64, 40), (61, 45), (56, 46), (53, 50), (49, 50), (46, 45), (41, 43), (39, 37), (37, 32),
                  (40, 29)], "W")]
CORE_A_TONES = [(moved([p], SURGE[0], SURGE[1])[0], k) for p, k in CORE_A_TONES]
CORE_A_LINES = [(moved([ln], SURGE[0], SURGE[1])[0], k) for ln, k in CORE_LINES]
FACE_A = """
ttt...........t
.ttYtt.......tt
..ttWWtt....tWt
....tttttt..tt.
"""
FACE_A_AT = (FACE_AT[0] + SURGE[0] + 1, FACE_AT[1] + SURGE[1] + 1)
FLECKS_A = [(20, 30), (19, 31), (14, 40), (22, 50), (12, 49), (13, 49), (26, 70), (18, 60), (30, 76), (31, 76)]


def attack():
    crown = [swept_part(t) for i, t in enumerate(CROWN) if i not in FRONT]
    hem = [swept_part(t) for t in HEM]
    wisps = [(swept(path), [(x - round(SWEEP * ((x - HUB[0]) ** 2 + (y - HUB[1]) ** 2) ** 0.5) + SURGE[0],
                             y + SURGE[1]) for x, y in streak]) for path, streak in WISPS]
    g = wisp(wisps, crown, hem + LASHES, CORE_A, CORE_A_TONES, CORE_A_LINES, FACE_A, FACE_A_AT, FLECKS_A)
    return finish(g, [(40, 62), (37, 65), (40, 62)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    C.run("divine-wisp", frames, PAL)
    if len(sys.argv) == 1:
        C.run("dark-wisp", frames, PAL_DARK)
