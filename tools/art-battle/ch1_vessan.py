"""Vessan's attack-scene sprite (96x96), Q-30: the user's own design (Art Assets/Monster Sprites/Vessan *.png, the
three-quarter East view) drawn by hand. Shining Force II's necromancer (enemies/necromancer.png, battle frames 0 and
3) gives only the scale and the stance: standing at idle, an arm thrown up in the attack. Facing right, as SF2's
enemies stand; the export mirrors it. Method: ch1_kit.py, as ch1_lemure.py.

A tall, gaunt celestial: blue skin drawn tight over a long face, two eyes of white light, long pointed ears swept
back, silver hair falling down his back; a ring of thorns floating over his head for a halo; a ragged hooded robe
of charcoal and olive, a heavy cowl over the shoulders, a rope belt, the robe's folds running down to a torn hem
and his bare blue feet; long-fingered blue hands hanging from the sleeves. In the attack he thrusts one hand up at
the heroes and white light bursts from the palm; the eyes blaze, the halo flares, the robe swings back.

    python3 -I ch1_vessan.py                    # writes out/ch1-vessan-battle.png (idle, attack)
    python3 -I ch1_vessan.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch1_kit as C  # noqa: E402
from ch1_imp import over, polyline, moved  # noqa: E402

# 14 colours, ink included, every channel on the Mega Drive's 8 levels: the user's blue skin in four steps, the
# silver of his hair and his halo in two, the robe's olive and charcoal in three, the rope belt's tan in two (all
# sampled from Vessan East.png and snapped to the 8 levels), and the white of his eyes and the light.
PAL = {
    "#": 0x000000,
    "W": 0xEEEEEE,  # the eyes; the light; the silver's shine
    "S": 0xCCCCCC,  # silver: the hair and the halo
    "s": 0x8888AA,  # silver, shade
    "K": 0xAACCEE,  # skin, lit
    "k": 0x88AACC,  # skin
    "j": 0x6688AA,  # skin, shade
    "J": 0x446688,  # skin, deep: the sockets, the creases
    "P": 0x666644,  # the robe, lit
    "p": 0x444444,  # the robe
    "q": 0x222222,  # the robe, shade; the folds
    "g": 0xCCAA66,  # the belt
    "G": 0x886644,  # the belt, shade
}
BASE_FRAMES = {"idle": (C.ENEMIES + "necromancer", 0), "attack": (C.ENEMIES + "necromancer", 3)}
ROBE = ("P", "p", "q")
SKIN = ("K", "k", "j", "J")
SILVER = ("W", "S", "s")


def mass(pts, tone, tones=(), lines=(), where=None):
    """One part on its own grid: its outline's points chosen by hand, filled flat; then each (shape, key) laid in
    order, every shape placed by hand; then each (line, key), every stroke drawn by hand."""
    g = B.new()
    body = B.poly_pts(pts)
    B.fill(g, body, tone)
    for p, k in tones:
        B.fill(g, B.poly_pts(p) & body, k)
    for ln, k in lines:
        polyline(g, ln, k, where=where or (ROBE + SKIN + SILVER + ("g", "G")))
    return g


def halo(cx, cy, rx, ry, thorns, half, lit="S"):
    """The ring of thorns: a hand-placed ellipse ring, lit along its top, shaded along its bottom; the thorns drawn
    by hand outward from it. half picks the back (above the centre) or the front (below)."""
    g = B.new()
    ring = B.ellipse_pts(cx, cy, rx, ry) - B.ellipse_pts(cx, cy, rx - 2, ry - 1.4)
    keep = {(x, y) for x, y in ring if (y < cy) == (half == "back")}
    B.fill(g, keep, lit)
    B.fill(g, {(x, y) for x, y in keep if (x, y - 1) not in ring}, "W")
    B.fill(g, {(x, y) for x, y in keep if (x, y + 1) not in ring}, "s")
    for a, b in thorns:
        if (a[1] < cy) == (half == "back"):
            polyline(g, [a, b], "s")
            g[b[1]][b[0]] = "S"
    return g


def finish(g, shadow):
    B.outline(g, colour_only=True)
    B.shadow(g, 89, shadow)
    return g


# ---------------------------------------------------------------- idle (stance: necromancer 0; standing)
# The halo: a ring floating over the head, its thorns placed by hand round it
HALO = (52, 12, 15, 4)
THORNS = [((38, 11), (35, 9)), ((41, 9), (39, 6)), ((46, 8), (45, 5)), ((52, 8), (52, 5)), ((58, 8), (59, 5)),
          ((63, 9), (66, 6)), ((66, 11), (69, 10)), ((65, 14), (68, 16)), ((60, 16), (61, 18)), ((53, 16), (53, 19)),
          ((46, 16), (45, 18)), ((40, 15), (37, 16))]
# The hair, silver, falling down his back from under the crown, its strands drawn by hand
HAIR = [(46, 20), (42, 22), (38, 26), (35, 31), (33, 37), (32, 43), (31, 48), (34, 50), (36, 45), (38, 39), (41, 34),
        (44, 31), (47, 30)]
HAIR_LINES = [([(45, 22), (40, 26), (36, 33), (34, 41), (33, 47)], "s"), ([(46, 26), (42, 30), (38, 36), (36, 43)], "s"),
              ([(46, 21), (42, 23), (39, 27)], "W"), ([(44, 28), (40, 33), (37, 40)], "S")]
HAIR_CAP = [(45, 26), (45, 21), (48, 17), (53, 15), (59, 16), (62, 19), (63, 23), (59, 21), (53, 20), (49, 22),
            (47, 26)]
HAIR_CAP_LINES = [([(47, 19), (52, 17), (58, 17)], "W"), ([(48, 22), (52, 20)], "s"), ([(56, 19), (60, 20)], "s")]
# The face, long and gaunt, three-quarter right: lit down its front, the cheek hollowed under the cheekbone
FACE = [(47, 21), (52, 19), (58, 20), (61, 23), (63, 28), (62, 32), (60, 35), (56, 38), (52, 37), (49, 34),
        (46, 29)]
FACE_TONES = [([(55, 20), (61, 22), (63, 28), (61, 33), (58, 30), (57, 24)], "K"),
              ([(46, 24), (49, 24), (49, 32), (52, 35), (56, 38), (52, 38), (48, 34), (46, 30)], "j"),
              ([(50, 30), (54, 32), (55, 35), (51, 34)], "j")]
FACE_LINES = [([(62, 28), (63, 29)], "j"), ([(56, 34), (59, 33)], "J"), ([(53, 29), (55, 31)], "J")]
# The eyes of white light under a heavy brow, the far one at the edge, narrower
EYES = """
JJJJJ..JJJ
JWWWJ..JWWJ
.JWWJ...JWJ
..JJ.....J.
"""
EYES_AT = (49, 24)
# The ear, long and pointed, swept back over the hair
EAR = [(48, 27), (43, 26), (38, 24), (33, 22), (37, 26), (42, 29), (48, 31)]
EAR_TONES = [([(48, 27), (43, 26), (38, 24), (33, 22), (40, 25), (48, 28)], "K"),
             ([(44, 29), (39, 26), (42, 29), (46, 30)], "j")]

# The robe: from the shoulders to the torn hem, its silhouette's points chosen by hand; lit down its front, in shade
# at its back; the folds drawn by hand from the belt to the hem, each with a lit edge beside it; the hem torn
ROBE_PTS = [(42, 40), (47, 37), (56, 37), (62, 39), (64, 44), (64, 51), (63, 58), (64, 66), (66, 74), (67, 80),
            (69, 86), (65, 84), (62, 87), (58, 84), (54, 86), (50, 84), (46, 87), (42, 84), (38, 86), (35, 83),
            (33, 86), (34, 78), (36, 70), (38, 62), (39, 54), (39, 46)]
ROBE_TONES = [([(56, 37), (62, 39), (64, 50), (63, 60), (66, 76), (69, 87), (61, 87), (59, 70), (58, 56), (57, 44)], "P"),
              ([(33, 86), (36, 70), (39, 54), (39, 46), (42, 40), (45, 46), (43, 58), (41, 72), (40, 87)], "q")]
ROBE_FOLDS = [[(44, 58), (42, 70), (40, 82)], [(48, 58), (47, 70), (46, 83)], [(52, 58), (52, 72), (51, 84)],
              [(56, 58), (57, 72), (57, 83)], [(60, 58), (62, 70), (64, 82)]]
ROBE_TEARS = [([(65, 84), (64, 80)], "q"), ([(54, 84), (54, 81)], "q"), ([(42, 86), (42, 82)], "q"),
              ([(35, 85), (36, 81)], "q"), ([(48, 66), (49, 69)], "P"), ([(59, 75), (60, 78)], "p")]
# The wear on the robe: worn patches and rot stains, each a hand-placed shape
ROBE_PATCHES = [([(44, 64), (47, 63), (48, 67), (45, 68)], "P"), ([(53, 74), (56, 73), (57, 77), (54, 78)], "q"),
                ([(41, 76), (43, 75), (44, 79), (41, 80)], "P"), ([(58, 62), (60, 61), (61, 65), (58, 66)], "q")]
# The cowl over the shoulders, heavy, its folds drawn by hand
COWL = [(40, 39), (45, 35), (52, 34), (59, 35), (64, 38), (67, 43), (64, 48), (57, 50), (49, 50), (42, 48), (38, 44)]
COWL_TONES = [([(52, 34), (59, 35), (64, 38), (67, 43), (61, 42), (55, 39)], "P"),
              ([(38, 44), (42, 48), (49, 50), (57, 50), (64, 48), (62, 51), (41, 51)], "q")]
COWL_LINES = [([(42, 41), (47, 44), (52, 45)], "q"), ([(55, 43), (60, 45), (65, 44)], "q"), ([(45, 38), (49, 40)], "q"),
              ([(43, 42), (48, 45)], "P")]
# The rope belt, its knot and the two ends hanging
BELT = [([(39, 55), (45, 56), (51, 57), (57, 56), (63, 55)], "g"), ([(39, 56), (45, 57), (51, 58), (57, 57), (63, 56)], "G"),
        ([(52, 58), (52, 64)], "g"), ([(53, 58), (54, 63)], "G"), ([(50, 58), (49, 62)], "g")]
# The arms: the back one hanging at his side, the front one hanging forward; each a sleeve flaring at the wrist and a
# long-fingered blue hand
BACK_SLEEVE = [(36, 44), (40, 46), (39, 55), (37, 61), (31, 62), (32, 55), (34, 49)]
BACK_HAND = [(31, 61), (36, 61), (36, 65), (35, 68), (32, 68), (31, 65)]
BACK_FINGERS = [[(32, 67), (32, 71)], [(34, 68), (34, 72)], [(36, 66), (36, 69)]]
FRONT_SLEEVE = [(60, 44), (64, 45), (66, 52), (67, 58), (69, 63), (61, 63), (61, 56)]
FRONT_HAND = [(62, 63), (68, 63), (68, 67), (67, 70), (64, 71), (62, 68)]
FRONT_FINGERS = [[(63, 69), (63, 74)], [(65, 70), (65, 75)], [(67, 69), (67, 73)], [(68, 66), (69, 69)]]
FOOT = """
.kkKK.
jkkkkK
"""
FEET_AT = [(45, 85), (57, 85)]


def hand(pts, fingers, lit_side=1):
    h = mass(pts, "k", [(moved([pts], lit_side, -1)[0], "K"), (moved([pts], -lit_side, 2)[0], "j")])
    for f in fingers:
        polyline(h, f, "k")
        polyline(h, f[-1:] + [(f[-1][0], f[-1][1] + 1)], "j")
    return h


def sleeve(pts):
    return mass(pts, "p", [(moved([pts], 2, 0)[0], "P"), (moved([pts], -3, 0)[0], "q")],
                [([(pts[0][0] + 2, pts[0][1] + 3), (pts[2][0] - 1, pts[2][1])], "q")])


def figure(robe_pts, robe_tones, folds, tears, patches, back_arm, front_arm, head_o=(0, 0), eyes=EYES, halo_lit="S",
           thorns=THORNS, light=None):
    g = B.new()
    dx, dy = head_o
    hx = (HALO[0] + dx, HALO[1] + dy) + HALO[2:]
    over(g, halo(*hx, [((a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy)) for a, b in thorns], "back", halo_lit))
    over(g, mass(moved([HAIR], dx, dy)[0], "S", (), [(moved([ln], dx, dy)[0], k) for ln, k in HAIR_LINES]))
    for x, y in FEET_AT:
        C.patch(g, x, y, FOOT)
    over(g, back_arm)
    r = mass(robe_pts, "p", robe_tones)
    for f in folds:
        polyline(r, f, "q", where=ROBE)
        polyline(r, [(x + 1, y) for x, y in f], "P", where=("p",))
    for ln, k in tears:
        polyline(r, ln, k, where=ROBE)
    for pts, k in patches:
        B.fill(r, B.poly_pts(pts), k, ROBE)
    for ln, k in BELT:
        polyline(r, ln, k, where=ROBE)
    over(g, r)
    over(g, mass(COWL, "p", COWL_TONES, COWL_LINES))
    over(g, front_arm)
    face = mass(moved([FACE], dx, dy)[0], "k", [(moved([p], dx, dy)[0], k) for p, k in FACE_TONES],
                [(moved([ln], dx, dy)[0], k) for ln, k in FACE_LINES])
    C.patch(face, EYES_AT[0] + dx, EYES_AT[1] + dy, eyes)
    over(g, face)
    over(g, mass(moved([HAIR_CAP], dx, dy)[0], "S", (), [(moved([ln], dx, dy)[0], k) for ln, k in HAIR_CAP_LINES]))
    over(g, mass(moved([EAR], dx, dy)[0], "k", [(moved([p], dx, dy)[0], k) for p, k in EAR_TONES]))
    over(g, halo(*hx, [((a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy)) for a, b in thorns], "front", halo_lit))
    if light:
        light(g)
    return g


def idle():
    back = sleeve(BACK_SLEEVE)
    over(back, hand(BACK_HAND, BACK_FINGERS))
    front = sleeve(FRONT_SLEEVE)
    over(front, hand(FRONT_HAND, FRONT_FINGERS))
    g = figure(ROBE_PTS, ROBE_TONES, ROBE_FOLDS, ROBE_TEARS, ROBE_PATCHES, back, front)
    return finish(g, [(36, 62), (32, 66), (36, 62)])


# ---------------------------------------------------------------- attack (stance: necromancer 3; the hand thrown up)
# He thrusts the front hand up and out at the heroes, the sleeve fallen back to the elbow and the gaunt forearm
# bare, the fingers spread, and white light bursts from the palm (a disc and rays drawn by hand); the back hand
# claws at his side; the head is thrown forward, the eyes blaze wide, the halo flares white; the robe swings back.
HEAD_A = (2, 0)
EYES_A = """
JJJJJ..JJJ
JWWWWJ.JWWWJ
JWWWWJ.JWWJ
.JJJJ...JJ.
"""
ROBE_A_PTS = [(42, 40), (47, 37), (56, 37), (62, 39), (64, 44), (64, 51), (62, 58), (62, 66), (63, 74), (64, 80),
              (65, 86), (61, 84), (58, 87), (54, 84), (50, 86), (46, 84), (42, 87), (38, 84), (34, 86), (30, 83),
              (26, 86), (28, 78), (31, 70), (34, 62), (37, 54), (39, 46)]
ROBE_A_TONES = [([(56, 37), (62, 39), (64, 50), (62, 60), (63, 76), (65, 87), (58, 87), (57, 70), (57, 56), (57, 44)], "P"),
                ([(26, 86), (31, 70), (37, 54), (39, 46), (42, 40), (45, 46), (41, 58), (37, 72), (35, 87)], "q")]
ROBE_A_FOLDS = [[(43, 58), (39, 70), (35, 82)], [(47, 58), (44, 70), (41, 83)], [(51, 58), (49, 72), (47, 84)],
                [(55, 58), (55, 72), (54, 83)], [(59, 58), (60, 70), (61, 82)]]
ROBE_A_TEARS = [([(61, 85), (60, 81)], "q"), ([(50, 85), (50, 82)], "q"), ([(38, 84), (38, 80)], "q"),
                ([(30, 84), (31, 80)], "q"), ([(46, 66), (46, 69)], "P"), ([(56, 75), (57, 78)], "p")]
ROBE_A_PATCHES = [([(42, 64), (45, 63), (45, 67), (42, 68)], "P"), ([(50, 74), (53, 73), (53, 77), (50, 78)], "q"),
                  ([(36, 76), (38, 75), (38, 79), (35, 80)], "P"), ([(56, 62), (58, 61), (58, 65), (56, 66)], "q")]
BACK_SLEEVE_A = [(36, 44), (40, 46), (39, 54), (37, 59), (30, 60), (31, 54), (33, 49)]
BACK_HAND_A = [(30, 59), (36, 59), (36, 63), (34, 65), (31, 65), (30, 62)]
BACK_FINGERS_A = [[(31, 64), (30, 68), (31, 70)], [(33, 65), (33, 69), (34, 71)], [(35, 64), (36, 67), (37, 68)]]
# The raised arm: the sleeve fallen back to the elbow, the forearm bare, the hand open with the fingers spread
FRONT_SLEEVE_A = [(61, 43), (66, 42), (70, 40), (73, 42), (72, 47), (68, 50), (63, 52)]
FOREARM_A = [(68, 42), (72, 37), (76, 32), (79, 29), (81, 31), (78, 35), (74, 40), (71, 44)]
FRONT_HAND_A = [(77, 27), (81, 25), (84, 27), (84, 31), (81, 33), (78, 31)]
FRONT_FINGERS_A = [[(80, 25), (79, 21), (78, 19)], [(82, 25), (83, 21), (83, 18)], [(84, 26), (86, 23), (87, 21)],
                   [(84, 29), (88, 28), (90, 27)]]
LIGHT_AT = (86, 26)
RAYS = [[(88, 26), (94, 25)], [(87, 23), (92, 18)], [(85, 21), (86, 14)], [(88, 29), (94, 32)], [(83, 22), (80, 15)],
        [(86, 30), (90, 36)]]
THORNS_A = THORNS + [((44, 9), (42, 4)), ((60, 9), (62, 4))]


def light(g):
    """The burst at the palm: a white disc and its silver rim placed by hand, and the rays drawn by hand."""
    x, y = LIGHT_AT
    for ln in RAYS:
        polyline(g, ln, "S")
        polyline(g, ln[:1] + [((ln[0][0] + ln[1][0]) // 2, (ln[0][1] + ln[1][1]) // 2)], "W")
    B.fill(g, B.ellipse_pts(x, y, 4, 4), "S")
    B.fill(g, B.ellipse_pts(x, y, 3, 3), "W")
    return g


def attack():
    back = sleeve(BACK_SLEEVE_A)
    over(back, hand(BACK_HAND_A, BACK_FINGERS_A))
    front = mass(FOREARM_A, "k", [([(68, 42), (72, 37), (76, 32), (79, 29), (79, 33), (74, 38)], "K")],
                 [([(70, 43), (74, 39), (78, 34)], "j")])
    over(front, hand(FRONT_HAND_A, FRONT_FINGERS_A))
    over(front, sleeve(FRONT_SLEEVE_A))
    g = figure(ROBE_A_PTS, ROBE_A_TONES, ROBE_A_FOLDS, ROBE_A_TEARS, ROBE_A_PATCHES, back, front, HEAD_A, EYES_A, "W", THORNS_A,
               light)
    return finish(g, [(32, 62), (28, 66), (32, 62)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    C.run("vessan", frames, PAL)
