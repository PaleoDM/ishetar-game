"""The hell hound's attack-scene sprite (96x96), Q-30: the user's own design (Art Assets/Monster Sprites/Hell Hound
*.png, the three-quarter East view) drawn by hand on the death dog's body (ch1_death_dog.py: the same torso, legs,
matted clumps and wolf's head, as the user drew both hounds on one build). Shining Force II's hell hound
(enemies/hell-hound.png, battle frames 0 and 2) gives only the scale and the stance. Facing right, as SF2's enemies
stand; the export mirrors it. Method: ch1_kit.py, as ch1_lemure.py.

A charcoal hound with one head, the fur split by lava: wide glowing seams across the shoulder, the flank and the
rump, a collar of embers round the neck, the toes glowing; a bushy tail raised behind and burning at its end, the
flames licking up; fire in its jaws. At idle it stands braced with fire licking from its mouth; in the attack it
lunges, as the death dog pounces, and breathes a jet of fire at the heroes.

    python3 -I ch1_hell_hound.py                    # writes out/ch1-hell-hound-battle.png (idle, attack)
    python3 -I ch1_hell_hound.py idle 50 30 95 70   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch1_kit as C  # noqa: E402
import ch1_death_dog as D  # noqa: E402
from ch1_imp import over, polyline  # noqa: E402
from ch1_divine_wisp import brush  # noqa: E402

# 13 colours, ink included, every channel on the Mega Drive's 8 levels: the death dog's charcoal fur (the user's two
# hounds share it), and the user's lava in four steps from the dark red rim to the white heat, which the flames, the
# breath and the fangs share.
PAL = {
    "#": 0x000000,
    "H": 0x888866,  # fur, the clumps' lit caps
    "L": 0x666666,  # fur, lit
    "M": 0x444444,  # fur
    "m": 0x222222,  # fur, shade; the seams
    "B": 0x442222,  # fur, the warm brown of the shade side, lit by the lava
    "o": 0xAA2200,  # lava, the rims; the flames' roots
    "O": 0xEE6622,  # lava; the flames
    "Q": 0xEEAA22,  # lava, hot; the flames' bodies; the claws
    "E": 0xEEEE22,  # the eyes; the flames' tips
    "R": 0xAA2222,  # the gums and the tongue
    "r": 0x660000,  # the throat
    "W": 0xEEEECC,  # the fangs; the white heat at the flames' hearts and in the breath
}
BASE_FRAMES = {"idle": (C.ENEMIES + "hell-hound", 0), "attack": (C.ENEMIES + "hell-hound", 2)}
FUR = D.FUR


def flame(path, radii, streaks=(), root="o"):
    """A tongue of fire: a brush stroke drawn by hand (its path and the width at each point chosen by hand), orange,
    rings round its tip (radii chosen by hand) going hot then yellow toward the tip, its root in the dark red, and the
    white heat drawn by hand along its heart."""
    g = B.new()
    body = brush(path)
    B.fill(g, body, "O")
    x, y = path[-1][:2]
    r1, r2 = radii
    B.fill(g, B.ellipse_pts(x, y, r1, r1) & body, "Q")
    B.fill(g, B.ellipse_pts(x, y, r2, r2) & body, "E")
    x0, y0 = path[0][:2]
    B.fill(g, B.ellipse_pts(x0, y0, 2, 2) & body, root)
    for ln in streaks:
        polyline(g, ln, "W", where=("O", "Q"))
    return g


def lava(g, pools, seams):
    """The lava: each pool a hand-placed shape in orange with its hot heart (a smaller hand-placed shape) and a dark
    red rim along its lower edge; each seam a crack drawn by hand (D.crack)."""
    for pts, heart in pools:
        body = B.poly_pts(pts) & B.keys_at(g, FUR)
        low = {(x, y) for x, y in body if (x, y + 1) not in body}
        B.fill(g, body, "O")
        B.fill(g, B.poly_pts(heart) & body, "Q")
        B.fill(g, low, "o")
    for c, hot in seams:
        D.crack(g, c, hot)
    return g


def embers(g, pts):
    for x, y, k in pts:
        if B.inside(x, y) and g[y][x] == ".":
            g[y][x] = k
    return g


# ---------------------------------------------------------------- idle (stance: hell hound 0; braced, fire licking)
# The tail, raised behind in a bushy curl (a brush stroke drawn by hand, lit along its top), and the fire burning off
# its end, five tongues licking up and back
TAIL = [(22, 46, 7), (17, 43, 10), (13, 39, 11), (11, 34, 11), (11, 29, 10), (12, 26, 8)]
TAIL_LIT = [(19, 44), (15, 40), (13, 35), (13, 30)]
TAIL_FLAMES = [   # (path, radii, white heat)
    ([(8, 28, 6), (5, 23, 5), (3, 18, 4), (3, 13, 2), (5, 10, 1)], (9, 3), [[(7, 26), (5, 20)]]),
    ([(16, 27, 6), (19, 22, 5), (21, 17, 3), (23, 13, 2), (22, 10, 1)], (8, 3), [[(17, 25), (19, 20)]]),
    ([(12, 27, 9), (11, 21, 8), (12, 15, 6), (14, 9, 4), (16, 5, 2), (15, 1, 1)], (13, 4),
     [[(12, 25), (11, 19), (13, 12)]]),
    ([(9, 26, 5), (7, 20, 4), (8, 15, 2), (10, 12, 1)], (6, 2), [[(8, 23)]]),
    ([(15, 26, 5), (17, 20, 4), (16, 15, 2), (18, 11, 1)], (6, 2), [[(15, 23)]]),
]
# The lava: wide pools across the shoulder, the flank and the rump, where the user's lava runs, and the seams
LAVA_POOLS = [   # (pool, its hot heart)
    ([(48, 44), (54, 43), (57, 46), (55, 50), (58, 54), (54, 55), (51, 51), (47, 48)],
     [(50, 45), (54, 45), (54, 49), (51, 48)]),
    ([(30, 47), (37, 46), (41, 49), (38, 51), (42, 55), (37, 56), (34, 52), (29, 51)],
     [(32, 48), (37, 48), (36, 51), (33, 50)]),
    ([(19, 50), (23, 49), (25, 53), (22, 57), (19, 56)], [(20, 51), (23, 51), (21, 54)]),
    ([(43, 57), (48, 56), (50, 59), (46, 61), (42, 60)], [(45, 57), (48, 58), (45, 59)]),
]
LAVA_SEAMS = [
    ([(57, 46), (61, 45), (64, 47)], [(61, 45)]), ([(41, 49), (45, 48), (48, 48)], []),
    ([(25, 53), (29, 52)], []), ([(54, 55), (56, 59), (55, 62)], [(56, 59)]),
    ([(26, 43), (29, 45), (31, 44)], []), ([(38, 41), (41, 43), (45, 42)], [(41, 43)]),
]
LEG_LAVA = [([(25, 56), (27, 60), (26, 63)], [(27, 60)]), ([(57, 63), (58, 68), (57, 72)], [(57, 65)]),
            ([(21, 66), (22, 70)], [])]
# The collar of embers round the neck, and the glow at the toes: points placed by hand
COLLAR = [(62, 46, "O"), (63, 48, "Q"), (62, 50, "O"), (63, 52, "o"), (61, 54, "O"), (62, 56, "Q"), (60, 58, "O"),
          (64, 44, "o")]
TOES = [(19, 79, "O"), (21, 79, "O"), (23, 79, "O"), (57, 85, "O"), (59, 85, "O"), (61, 85, "O"), (38, 77, "o"),
        (40, 77, "o"), (67, 80, "o"), (69, 80, "o")]
HEAD_AT = (60, 31)
# The fire in the jaws, licking out at the front of the gape (a tongue of fire drawn by hand), and the embers
BREATH = ([(78, 52, 5), (82, 52, 4), (86, 51, 3), (89, 50, 2), (91, 48, 1)], (8, 3), [[(80, 52), (84, 52)]])
EMBERS = [(4, 10, "Q"), (19, 9, "O"), (2, 18, "O"), (24, 14, "Q"), (88, 46, "O"), (92, 45, "Q"), (93, 52, "O"),
          (28, 36, "o"), (44, 34, "O"), (9, 4, "o")]


def hound(torso, tones, lumps, fur_lines, pools, seams, legs, head_at, tail, tail_lit, flames, breath, motes,
          collar, toes):
    g = B.new()
    for f in flames:
        over(g, flame(*f))
    t = B.new()
    B.fill(t, brush(tail), "M")
    polyline(t, tail_lit, "L", where=FUR)
    D.clumps(t, [(x, y, 2, 2, 1) for x, y in tail_lit[1:]])
    over(g, t)
    far_hind, far_fore, near_hind, near_fore = legs
    for part in (far_hind, far_fore):
        over(g, part)
    body = D.mass(torso, "M", tones, fur_lines)
    D.clumps(body, lumps)
    lava(body, pools, seams)
    over(g, body)
    over(g, near_hind)
    over(g, near_fore)
    h = D.head(head_at)
    for x, y, k in collar:
        if g[y][x] in FUR:
            g[y][x] = k
    over(g, h)
    over(g, flame(*breath, root="Q"))
    for x, y, k in toes:
        if g[y][x] in FUR + ("Q",):
            g[y][x] = k
    return embers(g, motes)


def idle_legs():
    far = D.leg(D.FAR_HIND, [([(34, 62), (44, 62), (44, 78), (34, 78)], "m")], "B")
    C.patch(far, 37, 75, D.PAW_FAR)
    ff = D.leg(D.FAR_FORE, [([(64, 64), (72, 64), (74, 82), (64, 82)], "m")], "B")
    C.patch(ff, 66, 78, D.PAW_FAR)
    nh = D.leg(D.NEAR_HIND, D.NEAR_HIND_TONES, "M", D.LEG_LUMPS_NEAR[:5])
    lava(nh, [], LEG_LAVA[:1] + LEG_LAVA[2:])
    C.patch(nh, 18, 77, D.PAW_NEAR)
    nf = D.leg(D.NEAR_FORE, D.NEAR_FORE_TONES, "M", D.LEG_LUMPS_NEAR[5:])
    lava(nf, [], LEG_LAVA[1:2])
    C.patch(nf, 56, 82, D.PAW_NEAR)
    return far, ff, nh, nf


def idle():
    g = hound(D.TORSO, D.TORSO_TONES, D.TORSO_LUMPS, D.FUR_LINES, LAVA_POOLS, LAVA_SEAMS, idle_legs(), HEAD_AT,
              TAIL, TAIL_LIT, TAIL_FLAMES, BREATH, EMBERS, COLLAR, TOES)
    return D.finish(g, [(18, 74), (14, 78), (18, 74)])


# ---------------------------------------------------------------- attack (stance: hell hound 2; it lunges, breathing)
# The hound lunges as the death dog pounces (D.lean: the body stretched and pitched down at the front, the legs
# thrown out), its head thrust forward and low, and breathes a jet of fire at the heroes: a broad tongue of fire
# roaring out of the gape, white at its heart, and two smaller tongues curling off it; the tail streams back level,
# its fire blown back.
def leaned(shapes):
    return [[D.lean(x, y) for x, y in p] for p in shapes]


LAVA_POOLS_A = [(leaned([p])[0], leaned([h])[0]) for p, h in LAVA_POOLS]
LAVA_SEAMS_A = [(leaned([c])[0], [D.lean(x, y) for x, y in hot]) for c, hot in LAVA_SEAMS]
TAIL_A = [(22, 44, 7), (17, 41, 10), (12, 39, 10), (8, 38, 9), (5, 37, 7)]
TAIL_A_LIT = [(19, 42), (14, 39), (9, 37)]
TAIL_A_FLAMES = [   # blown back and up by the lunge
    ([(5, 35, 7), (3, 30, 6), (2, 25, 4), (3, 21, 2), (5, 19, 1)], (8, 3), [[(4, 33), (3, 28)]]),
    ([(7, 34, 7), (9, 29, 6), (12, 25, 4), (15, 23, 2), (17, 23, 1)], (8, 3), [[(8, 32), (10, 28)]]),
    ([(4, 38, 6), (1, 35, 4), (0, 31, 2), (1, 28, 1)], (5, 2), []),
    ([(9, 35, 5), (13, 33, 3), (16, 32, 1)], (4, 2), []),
]
HEAD_A_AT = (58, 40)
BREATH_A = ([(76, 60, 5), (80, 60, 8), (85, 59, 11), (90, 58, 13), (95, 57, 14)], (12, 6),
            [[(78, 60), (83, 60), (88, 59), (94, 58)], [(86, 57), (92, 56)]])
BREATH_A_CURLS = [([(86, 53, 4), (88, 49, 3), (89, 46, 2), (88, 43, 1)], (5, 2), []),
                  ([(87, 65, 4), (89, 69, 3), (91, 71, 2), (93, 71, 1)], (5, 2), []),
                  ([(92, 52, 4), (94, 48, 3), (95, 45, 1)], (4, 2), [])]
COLLAR_A = [(x + 2, y + 6, k) for x, y, k in COLLAR]
TOES_A = [(3, 79, "O"), (5, 79, "O"), (84, 82, "O"), (86, 82, "O"), (88, 82, "O"), (17, 75, "o")]
EMBERS_A = [(1, 22, "Q"), (8, 21, "O"), (14, 23, "o"), (17, 30, "O"), (25, 33, "Q"), (34, 36, "o"), (93, 48, "Q"),
            (94, 69, "O"), (90, 74, "o")]


def attack_legs():
    far = D.leg(D.FAR_HIND_A, [([(16, 60), (40, 60), (40, 80), (16, 80)], "m")], "B")
    ff = D.leg(D.FAR_FORE_A, [([(78, 64), (92, 64), (92, 72), (78, 72)], "m")], "B")
    C.patch(ff, 86, 65, D.PAW_FAR)
    nh = D.leg(D.NEAR_HIND_A, D.NEAR_HIND_A_TONES, "M", [(22, 51, 3, 2, 1), (27, 53, 2, 2, 1), (20, 58, 2, 2, 0),
                                                         (14, 66, 2, 1, 0)])
    lava(nh, [], [([(24, 53), (22, 57), (19, 60)], [(22, 57)]), ([(12, 68), (9, 72)], [])])
    C.patch(nh, 2, 76, D.PAW_NEAR)
    nf = D.leg(D.NEAR_FORE_A, D.NEAR_FORE_A_TONES, "M", [(61, 59, 3, 2, 1), (67, 60, 2, 2, 1), (72, 66, 2, 1, 0)])
    lava(nf, [], [([(64, 61), (68, 64), (71, 65)], [(68, 64)]), ([(77, 70), (80, 74)], [])])
    C.patch(nf, 83, 79, D.PAW_A)
    return far, ff, nh, nf


def attack():
    g = hound(D.TORSO_A, D.TORSO_A_TONES, D.TORSO_A_LUMPS, D.FUR_A_LINES, LAVA_POOLS_A, LAVA_SEAMS_A,
              attack_legs(), HEAD_A_AT, TAIL_A, TAIL_A_LIT, TAIL_A_FLAMES, BREATH_A, EMBERS_A, COLLAR_A, TOES_A)
    for f in BREATH_A_CURLS:
        over(g, flame(*f, root="Q"))
    return D.finish(g, [(14, 80), (10, 84), (14, 80)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    C.run("hell-hound", frames, PAL)
