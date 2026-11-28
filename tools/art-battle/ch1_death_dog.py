"""The death dog's attack-scene sprite (96x96), Q-30: the user's own design (Art Assets/Monster Sprites/Death Dog
*.png, the three-quarter East view) drawn by hand. Shining Force II's hell hound (enemies/hell-hound.png, battle
frames 0 and 2) gives only the scale and the stance: braced and snarling at idle, pouncing in the attack. Facing
right, as SF2's enemies stand; the export mirrors it. Method: ch1_kit.py, as ch1_lemure.py.

A hulking two-headed wolf in charcoal fur, the fur matted into cobbled clumps (each placed by hand, lit along its
top, a dark seam under it) and split by glowing orange cracks; two heads on one thick neck, the near one lower, both
snarling with their jaws open on red gums and yellow fangs, yellow eyes, green venom stringing from both mouths; a
long thin tail; gold claws. In the attack it pounces: the body stretched long and low, the forelegs thrown forward,
the hind legs driving, both jaws gaping wider, the venom flung back.

    python3 -I ch1_death_dog.py                    # writes out/ch1-death-dog-battle.png (idle, attack)
    python3 -I ch1_death_dog.py idle 50 30 92 70   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch1_kit as C  # noqa: E402
from ch1_imp import over, polyline, moved  # noqa: E402
from ch1_divine_wisp import brush  # noqa: E402

# 15 colours, ink included, every channel on the Mega Drive's 8 levels: the user's warm charcoal and olive-grey
# sampled from Death Dog East.png and snapped to the 8 levels; the cracks' orange and their hot yellow (the claws
# share it), the eyes, the venom's two greens, the gums, the throat and the fangs.
PAL = {
    "#": 0x000000,
    "H": 0x888866,  # fur, the clumps' lit caps
    "L": 0x666666,  # fur, lit
    "M": 0x444444,  # fur
    "m": 0x222222,  # fur, shade; the seams
    "B": 0x442222,  # fur, the warm brown of the shade side
    "O": 0xEE6622,  # the cracks
    "o": 0xAA2200,  # the cracks' rims
    "Q": 0xEEAA22,  # the cracks' heat; the claws
    "E": 0xEEEE22,  # the eyes
    "V": 0xAAEE22,  # the venom
    "v": 0x66AA22,  # the venom, shade
    "R": 0xAA2222,  # the gums and the tongue
    "r": 0x660000,  # the throat
    "W": 0xEEEECC,  # the fangs
}
BASE_FRAMES = {"idle": (C.ENEMIES + "hell-hound", 0), "attack": (C.ENEMIES + "hell-hound", 2)}
FUR = ("H", "L", "M", "m", "B")


def mass(pts, tone, tones=(), lines=()):
    """One part on its own grid: its outline's points chosen by hand, filled flat; then each (shape, key) laid in
    order, every shape placed by hand; then each (line, key), every stroke drawn by hand."""
    g = B.new()
    body = B.poly_pts(pts)
    B.fill(g, body, tone)
    for p, k in tones:
        B.fill(g, B.poly_pts(p) & body, k)
    for ln, k in lines:
        polyline(g, ln, k, where=FUR)
    return g


def clumps(g, lumps):
    """The matted fur: each clump placed by hand (cx, cy, rx, ry, lit): a lit clump is fur capped in the lit tone and
    seamed in shade; one on the shade side is shade capped in fur and seamed deep."""
    for cx, cy, rx, ry, up in lumps:
        if up == 2:
            C.lump(g, cx, cy, rx, ry, "L", "H", "m", where=FUR)
        elif up:
            C.lump(g, cx, cy, rx, ry, "M", "L", "m", where=FUR)
        else:
            C.lump(g, cx, cy, rx, ry, "B", "M", "m", where=FUR)
    return g


def crack(g, pts, hot=()):
    """A glowing crack drawn by hand: the crack in orange, its lower rim in the dark orange, the hottest points in
    yellow."""
    polyline(g, [(x, y + 1) for x, y in pts], "o", where=FUR)
    polyline(g, pts, "O", where=FUR + ("o",))
    for x, y in hot:
        g[y][x] = "Q"
    return g


def finish(g, shadow, y0=89):
    B.outline(g, colour_only=True)
    B.shadow(g, y0, shadow)
    return g


# ---------------------------------------------------------------- idle (stance: hell hound 0; braced, snarling)
# The tail: a brush stroke drawn by hand (its path and the width at each point), long and thin, from the rump down
# and out behind
TAIL = [(22, 46, 5), (17, 49, 4), (12, 53, 3), (8, 56, 2), (4, 59, 2), (2, 61, 1)]

# The body, its silhouette's points chosen by hand from the East view: the rump, the back rising to the withers, the
# thick neck, the deep chest and the belly tucked up to the hind leg
TORSO = [(19, 48), (24, 43), (28, 41), (30, 42), (34, 40), (38, 40), (42, 38), (46, 39), (50, 37), (54, 36),
         (60, 36), (65, 40), (67, 48), (65, 56), (61, 62), (58, 65), (55, 62), (52, 65), (49, 62), (46, 64), (43, 61),
         (40, 63), (37, 60), (34, 62), (31, 60), (28, 62), (24, 60), (21, 61), (18, 55)]
TORSO_TONES = [
    ([(18, 48), (24, 42), (40, 38), (54, 35), (62, 36), (60, 41), (46, 43), (32, 46), (22, 50)], "L"),   # the back, lit
    ([(18, 56), (26, 57), (36, 56), (46, 57), (56, 57), (66, 52), (66, 66), (16, 66)], "B"),         # the belly's shade
    ([(20, 60), (30, 59), (44, 60), (56, 61), (60, 66), (16, 66)], "m"),
]
# The clumps, placed one by one and irregularly as the user's matted fur runs: big and lit along the back, smaller
# down the flank, in the shade along the belly
TORSO_LUMPS = [
    (24, 45, 2, 2, 2), (29, 43, 3, 1, 2), (35, 42, 2, 2, 2), (40, 41, 3, 1, 2), (46, 40, 2, 2, 2), (51, 38, 3, 1, 2),
    (57, 38, 2, 2, 2), (62, 40, 2, 1, 2), (21, 50, 2, 2, 1), (26, 48, 2, 1, 1), (31, 47, 3, 2, 1), (37, 46, 2, 1, 1),
    (42, 45, 3, 2, 1), (48, 44, 2, 1, 1), (53, 43, 3, 2, 1), (59, 44, 2, 2, 1), (64, 46, 2, 2, 1), (23, 54, 3, 2, 1),
    (29, 52, 2, 1, 1), (34, 51, 2, 2, 1), (39, 50, 3, 1, 1), (45, 49, 2, 2, 1), (50, 48, 2, 1, 1), (56, 48, 3, 2, 1),
    (62, 51, 2, 2, 1), (27, 56, 2, 1, 0), (32, 55, 3, 2, 0), (38, 54, 2, 1, 0), (43, 54, 3, 2, 0), (49, 53, 2, 2, 0),
    (54, 53, 2, 1, 0), (59, 55, 3, 2, 0), (35, 59, 2, 1, 0), (41, 58, 2, 1, 0), (47, 58, 3, 1, 0), (53, 58, 2, 1, 0),
    (58, 60, 2, 1, 0), (25, 58, 2, 1, 0),
]
# Shaggy strokes, drawn by hand, where the fur hangs from the belly and the chest
FUR_LINES = [([(29, 59), (28, 62)], "m"), ([(35, 58), (34, 61)], "m"), ([(41, 59), (40, 62)], "m"),
             ([(47, 60), (46, 63)], "m"), ([(53, 60), (52, 63)], "m"), ([(58, 61), (58, 64)], "m"),
             ([(63, 52), (64, 56)], "B"), ([(61, 56), (60, 60)], "m")]
TORSO_CRACKS = [   # (points, hot points)
    ([(50, 42), (52, 45), (51, 48), (54, 51), (55, 54)], [(52, 45), (54, 51)]),
    ([(52, 45), (56, 46)], []),
    ([(36, 45), (39, 48), (38, 51), (41, 54)], [(39, 48)]),
    ([(39, 48), (43, 47)], []),
    ([(25, 48), (27, 51), (26, 54)], [(27, 51)]),
    ([(46, 55), (48, 58)], []),
]

# The legs: the far pair first, in the shade; each a hand-placed outline, its clumps, and a paw patch with its claws
FAR_HIND = [(34, 56), (42, 56), (45, 61), (43, 66), (40, 69), (40, 75), (41, 77), (36, 77), (36, 71), (35, 64)]
FAR_FORE = [(62, 58), (69, 58), (70, 63), (69, 70), (70, 77), (71, 79), (66, 80), (65, 73), (64, 65)]
# The near hind leg bent as a wolf's: the heavy thigh, the stifle forward, the hock back, the long foot down to the paw
NEAR_HIND = [(17, 49), (31, 49), (35, 55), (34, 61), (30, 66), (25, 68), (23, 71), (24, 76), (26, 78), (19, 79),
             (19, 74), (18, 69), (16, 62), (15, 56)]
NEAR_HIND_TONES = [([(15, 48), (31, 48), (30, 53), (17, 54)], "L"),
                   ([(26, 63), (36, 57), (36, 80), (14, 80), (14, 70)], "B"), ([(18, 71), (25, 71), (25, 80), (18, 80)], "m")]
# The near foreleg, thick at the shoulder and tapering to the wrist, the elbow at the back
NEAR_FORE = [(50, 54), (63, 54), (64, 60), (62, 66), (61, 72), (61, 79), (63, 82), (57, 83), (56, 78), (55, 72),
             (53, 64)]
NEAR_FORE_TONES = [([(49, 53), (64, 53), (62, 58), (51, 58)], "L"), ([(59, 60), (65, 60), (65, 86), (59, 86)], "B")]
PAW_NEAR = """
.MMMMM.
MLLLLMM
mmmmmmm
.Q.Q.Q.
"""
PAW_FAR = """
.mmmm.
mMMMmm
mmmmmm
.Q.Q.Q
"""
LEG_LUMPS_NEAR = [(22, 54, 3, 2, 1), (28, 56, 2, 2, 1), (21, 61, 2, 2, 0), (27, 61, 2, 1, 0), (21, 67, 2, 1, 0),
                  (54, 58, 3, 2, 1), (60, 57, 2, 2, 1), (56, 64, 2, 2, 0), (58, 71, 2, 1, 0), (58, 76, 2, 1, 0)]
LEG_CRACKS_NEAR = [([(25, 56), (27, 60), (26, 63)], [(27, 60)]), ([(57, 63), (58, 68)], [(57, 65)])]

# The heads, on one thick neck: the far one higher and further forward, the near one lower and in front. A wolf's
# head drawn by hand as a keyed patch, three-quarter right: two pointed ears, the skull lit along its top, a heavy
# brow over the slanted yellow eye, the long muzzle wrinkled in a snarl and the black nose, the jaws gaping on the red
# throat and tongue, fangs above and below. The far head is the same head, set higher and further forward, in the
# shade.
HEAD = """
...M....M.................
...MM...MM................
..MLM..MLM................
..MLLM.MLLM...............
..MLLMMMLLMM..............
.MMHLLMMLHLMM.............
.MLHHLLLLHHLLMM...........
MMLLHHLLLHHLLLLMM.........
MLLLLLLLLLLLLLLLLMM.......
MMLLLLHHLLLLLLLLLLLMM.....
MMMLLLLLLLLLHHLLLLLLLMM...
MMMMm###LLLLLLLLHHLLLLLM..
MMMMM#EEm#LLLLLLLLLLLLLm#.
MMMMMm##mMmMLmLLmLLLLLmm##
BMMMMMMMMMmMMmMMmMMMMMm##.
BMMMMmMMmMMMMMMMMMMmmmm...
BBMMMMMmMWmMWMMWmMWmW.....
BBMMMMMMMWrRWrRWRrWRW.....
BBBMMMMMRrrrrrrrrrRRR.....
BBBBMMMMRrrrrrrrrrrRR.....
mBBBBMMMMRRrrrrrrrRRR.....
mmBBBBMMMMRRRrrrrRRRW.....
.mmBBBMMMMMWRRRRRRWmW.....
..mmBBBMMMMMWmWmWmMMm.....
...mmmBBMMMMMMMMMMmm......
....mmmBBBMMMMMmmm........
......mmmmmmmmm...........
"""
NEAR_HEAD_AT = (53, 32)
FAR_HEAD_AT = (68, 27)
FAR_SHADE = {"H": "L", "L": "M", "M": "B"}   # the far head in the shade, one step down

# The venom, stringing from both jaws: hand-drawn strands and the drops falling from them
VENOM = [[(67, 55), (67, 60), (68, 63)], [(72, 54), (72, 58)], [(82, 50), (82, 55), (83, 58)],
         [(87, 50), (88, 53), (87, 56), (88, 59)]]
VENOM_DROPS = [(68, 64), (72, 59), (83, 59), (88, 60), (68, 68), (87, 64)]


def head(at, shade=None):
    h = B.new()
    C.patch(h, at[0], at[1], HEAD)
    if shade:
        B.recolor(h, shade)
    return h


def venom(g, strands, drops):
    for s in strands:
        polyline(g, s, "v")
        g[s[0][1]][s[0][0]] = "V"
    for x, y in drops:
        if g[y][x] == ".":
            g[y][x] = "V"
    return g


def leg(pts, tones=(), tone="M", lumps=(), cracks=()):
    g = mass(pts, tone, tones)
    clumps(g, lumps)
    for c, hot in cracks:
        crack(g, c, hot)
    return g


def idle():
    g = B.new()
    tail = B.new()
    B.fill(tail, brush(TAIL), "M")
    polyline(tail, [(21, 45), (16, 48), (11, 52), (7, 55)], "L", where=FUR)
    over(g, tail)
    far = leg(FAR_HIND, [([(34, 62), (44, 62), (44, 78), (34, 78)], "m")], "B")
    C.patch(far, 37, 75, PAW_FAR)
    over(g, far)
    far = leg(FAR_FORE, [([(64, 64), (72, 64), (74, 82), (64, 82)], "m")], "B")
    C.patch(far, 66, 78, PAW_FAR)
    over(g, far)
    over(g, head(FAR_HEAD_AT, FAR_SHADE))
    body = mass(TORSO, "M", TORSO_TONES, FUR_LINES)
    clumps(body, TORSO_LUMPS)
    for c, hot in TORSO_CRACKS:
        crack(body, c, hot)
    over(g, body)
    nl = leg(NEAR_HIND, NEAR_HIND_TONES, "M", LEG_LUMPS_NEAR[:5], LEG_CRACKS_NEAR[:1])
    C.patch(nl, 18, 77, PAW_NEAR)
    over(g, nl)
    nl = leg(NEAR_FORE, NEAR_FORE_TONES, "M", LEG_LUMPS_NEAR[5:], LEG_CRACKS_NEAR[1:])
    C.patch(nl, 56, 82, PAW_NEAR)
    over(g, nl)
    over(g, head(NEAR_HEAD_AT))
    venom(g, VENOM, VENOM_DROPS)
    return finish(g, [(18, 74), (14, 78), (18, 74)])


# ---------------------------------------------------------------- attack (stance: hell hound 2; it pounces)
# The dog pounces: the body stretched long and pitched down at the front (each point of the idle's body moved by a
# hand-chosen lean, as ch1_lemure.py leans its mass), the heads thrown forward and low with the jaws gaping, the
# forelegs reaching out for the heroes, the hind legs driving back off the ground, the tail streaming, the venom
# flung back from the jaws.
def lean(x, y):
    """The pounce: the body stretched forward and pitched down from the rump."""
    return (round(x + (x - 18) * 0.14 + 4), round(y + (x - 18) * 0.10 - 2))


def leaned(shapes):
    return [[lean(x, y) for x, y in p] for p in shapes]


TORSO_A = leaned([TORSO])[0]
TORSO_A_TONES = [(leaned([p])[0], k) for p, k in TORSO_TONES]
TORSO_A_LUMPS = [lean(x, y) + (rx, ry, up) for x, y, rx, ry, up in TORSO_LUMPS]
TORSO_A_CRACKS = [(leaned([c])[0], [lean(x, y) for x, y in hot]) for c, hot in TORSO_CRACKS]
FUR_A_LINES = [(leaned([ln])[0], k) for ln, k in FUR_LINES]
TAIL_A = [(22, 44, 5), (17, 41, 4), (12, 39, 3), (7, 38, 2), (3, 39, 2), (1, 41, 1)]
NEAR_HEAD_A_AT = (63, 42)
FAR_HEAD_A_AT = (69, 26)
# The forelegs thrown forward, the near one low and reaching, the far one higher; the paws turned out, claws spread
NEAR_FORE_A = [(56, 56), (67, 56), (72, 62), (77, 68), (82, 73), (87, 77), (88, 81), (83, 82), (80, 78), (74, 72),
               (68, 67), (60, 64)]
NEAR_FORE_A_TONES = [([(55, 55), (68, 55), (73, 60), (68, 61), (57, 60)], "L"),
                     ([(60, 64), (69, 66), (78, 74), (82, 83), (60, 83)], "B")]
FAR_FORE_A = [(66, 58), (73, 58), (80, 60), (86, 63), (90, 66), (88, 70), (84, 69), (78, 66), (70, 65)]
PAW_A = """
.MMMM.
MLLLLM
mmmmmm
Q.Q.Q.Q
"""
# The hind legs driving back, stretched off the ground
NEAR_HIND_A = [(19, 46), (31, 47), (34, 53), (30, 59), (24, 64), (18, 69), (12, 74), (8, 78), (4, 77), (6, 72),
               (11, 66), (15, 59), (16, 52)]
NEAR_HIND_A_TONES = [([(17, 45), (31, 46), (30, 51), (18, 52)], "L"),
                     ([(24, 61), (32, 55), (32, 80), (2, 80), (2, 70)], "B")]
FAR_HIND_A = [(30, 54), (38, 55), (36, 61), (30, 66), (24, 71), (19, 75), (16, 72), (21, 67), (26, 61)]
VENOM_A = [[(74, 66), (71, 69), (68, 70)], [(80, 66), (78, 70), (75, 71)], [(89, 49), (91, 52), (91, 55)]]
VENOM_A_DROPS = [(67, 71), (74, 72), (91, 56), (64, 70), (70, 74)]


def attack():
    g = B.new()
    tail = B.new()
    B.fill(tail, brush(TAIL_A), "M")
    polyline(tail, [(21, 43), (16, 40), (11, 38), (6, 37)], "L", where=FUR)
    over(g, tail)
    over(g, leg(FAR_HIND_A, [([(16, 60), (40, 60), (40, 80), (16, 80)], "m")], "B"))
    far = leg(FAR_FORE_A, [([(78, 64), (92, 64), (92, 72), (78, 72)], "m")], "B")
    C.patch(far, 86, 65, PAW_FAR)
    over(g, far)
    over(g, head(FAR_HEAD_A_AT, FAR_SHADE))
    body = mass(TORSO_A, "M", TORSO_A_TONES, FUR_A_LINES)
    clumps(body, TORSO_A_LUMPS)
    for c, hot in TORSO_A_CRACKS:
        crack(body, c, hot)
    over(g, body)
    nl = leg(NEAR_HIND_A, NEAR_HIND_A_TONES, "M", [(22, 51, 3, 2, 1), (27, 53, 2, 2, 1), (20, 58, 2, 2, 0),
                                                   (14, 66, 2, 1, 0)], [([(24, 53), (22, 57), (19, 60)], [(22, 57)])])
    C.patch(nl, 2, 76, PAW_NEAR)
    over(g, nl)
    nl = leg(NEAR_FORE_A, NEAR_FORE_A_TONES, "M", [(61, 59, 3, 2, 1), (67, 60, 2, 2, 1), (72, 66, 2, 1, 0)],
             [([(64, 61), (68, 64), (71, 65)], [(68, 64)])])
    C.patch(nl, 83, 79, PAW_A)
    over(g, nl)
    over(g, head(NEAR_HEAD_A_AT))
    venom(g, VENOM_A, VENOM_A_DROPS)
    return finish(g, [(14, 80), (10, 84), (14, 80)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    C.run("death-dog", frames, PAL)
