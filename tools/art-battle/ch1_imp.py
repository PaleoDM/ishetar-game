"""The imp's attack-scene sprite (96x96), Q-30: the user's own design (Art Assets/Monster Sprites/Imp *.png, the
three-quarter East view) drawn by hand. Shining Force II's demon (enemies/demon.png, battle frames 0 and 3) gives
only the scale and the stance: hovering with the legs dangling at idle, rising with both claws up in the attack.
Facing right, as SF2's enemies stand; the export mirrors it. Method: ch1_kit.py, as ch1_lemure.py.

A small teal devil hovering on insect wings: a big bald dome of a head, one long pointed ear swept back, a yellow
slanted eye under a scowling brow, a wide toothy grin and a pointed chin; a lean wiry body with the ribs and the
belly marked; thin arms ending in dark clawed hands; bent legs hanging, darkening to slate at the shins and the
feet. Two pairs of pale dragonfly wings, veined in lavender, fan out behind. At idle the near hand hangs and the far
hand reaches forward with hooked claws; in the attack the imp rears up and lunges, the grin falls open, the near
claw slashes forward and the far claw is raised high, the wings flare up and the legs kick back.

    python3 -I ch1_imp.py                    # writes out/ch1-imp-battle.png (idle, attack)
    python3 -I ch1_imp.py idle 40 10 80 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch1_kit as C  # noqa: E402

# 13 colours, ink included, every channel on the Mega Drive's 8 levels: the user's teal and mint sampled from
# Imp East.png and snapped to the 8 levels, its shade running blue into the slate of the shins and the hands (the
# user's own shading does), the wings' white and lavender, the eye's yellow and the mouth's reds. The white is the
# wings' body and the skin's specular alike.
PAL = {
    "#": 0x000000,
    "L": 0xAAEECC,  # skin, lit: the user's mint
    "M": 0x88CCCC,  # skin, the user's teal
    "m": 0x66AAAA,  # skin, shade
    "s": 0x6688AA,  # slate: the skin's deep shade, the shins and the hands
    "d": 0x446688,  # slate, shade; the creases
    "D": 0x222244,  # the deepest step: the claws' roots, the far limbs' folds
    "W": 0xEEEEEE,  # the wings; the teeth; the specular
    "w": 0xCCCCEE,  # the wings' lavender margin
    "v": 0xAA88CC,  # the wings' veins
    "Y": 0xEEEE44,  # the eye
    "R": 0xCC2244,  # the mouth
    "r": 0x660022,  # the mouth's depth
}
BASE_FRAMES = {"idle": (C.ENEMIES + "demon", 0), "attack": (C.ENEMIES + "demon", 3)}
SKIN = ("L", "M", "m", "s", "d", "D", "W")


def polyline(g, pts, k, where=None):
    for a, b in zip(pts, pts[1:]):
        B.line(g, a[0], a[1], b[0], b[1], k, where)


def mass(pts, tone, lit=(), shade=(), deep=(), lines=(), lit_k="L", shade_k="m", deep_k="s", line_k="d"):
    """One part on its own grid: its outline's points chosen by hand, filled flat; the lit, shaded and deepest
    masses as hand-placed shapes; the creases as hand-drawn lines."""
    g = B.new()
    body = B.poly_pts(pts)
    B.fill(g, body, tone)
    for p in lit:
        B.fill(g, B.poly_pts(p) & body, lit_k)
    for p in shade:
        B.fill(g, B.poly_pts(p) & body, shade_k)
    for p in deep:
        B.fill(g, B.poly_pts(p) & body, deep_k)
    for ln in lines:
        polyline(g, ln, line_k, where=SKIN)
    return g


def wing(pts, lead, mid, cross, margin, extra=()):
    """An insect wing: its outline's points chosen by hand, filled white; a lavender band along the trailing margin
    (a hand-placed shape), the leading-edge vein, the long vein and the cross veins drawn by hand."""
    g = B.new()
    body = B.poly_pts(pts)
    B.fill(g, body, "W")
    B.fill(g, B.poly_pts(margin) & body, "w")
    for ln in [lead, mid] + list(cross) + list(extra):
        polyline(g, ln, "v", where=("W", "w"))
    return g


# ---------------------------------------------------------------- the head, drawn by hand (idle)
# The dome: its silhouette's points chosen by hand from the East view, big and bald, the brow ridge, the nose and
# the chin poking out at the front.
HEAD_PTS = [(56, 11), (66, 11), (71, 12), (74, 14), (77, 17), (78, 21), (79, 25), (80, 28), (79, 29), (80, 31),
            (81, 32), (80, 33), (79, 33), (80, 35), (80, 37), (79, 38), (77, 39), (75, 40), (70, 40), (65, 38),
            (59, 37), (55, 36), (51, 33), (49, 29), (47, 25), (47, 20), (48, 16), (51, 13)]
HEAD_LIT = [[(52, 14), (56, 12), (66, 12), (72, 13), (76, 17), (78, 22), (78, 25), (71, 24), (63, 21), (56, 20),
             (50, 22), (49, 18)]]
HEAD_SPEC = [[(60, 13), (66, 13), (69, 14), (65, 15), (61, 15)]]
HEAD_SHADE = [[(47, 21), (50, 22), (52, 28), (56, 33), (62, 36), (59, 37), (55, 36), (51, 33), (49, 29), (47, 25)],
              [(60, 33), (66, 35), (70, 38), (70, 40), (65, 38), (60, 37)]]
HEAD_DEEP = [[(53, 33), (58, 35), (62, 37), (55, 36)]]
HEAD_LINES = [[(57, 29), (60, 32), (64, 33)]]   # the cheek's crease under the cheekbone

# The face, three-quarter right: the brow ridge lit, a slanted yellow eye under a scowling lid (high at the back,
# low at the nose, a black slit of a pupil), a hooked little nose, a wide toothy grin whose back corner curls up,
# and the pointed chin.
FACE = """
LLLLLLLLLLLLL__
###LLLLLLLLLLL_
YYY####LLLLLLL_
YYYY#YY###mLL__
mYYY#YYYYY#mLL_
.##YYYYYYY#mmLL
...m######mmmmm
..m.mmmMMMmmd#_
.#mmMMMMMMMMmL_
.m##########LL_
.mm#WW#WW#WW#L_
.mmm#rRRRRRR#__
.mmmm#W#W#W#___
..mmmm######___
...mmmmmLLL____
....mmmm_______
"""
FACE_AT = (67, 24)

# The ear, long and pointed, swept back from the side of the head and a little up: lit along its top, its hollow in
# shade.
EAR_PTS = [(56, 23), (50, 22), (44, 20), (38, 17), (34, 16), (37, 20), (41, 24), (46, 28), (51, 31), (56, 32)]
EAR_LIT = [[(56, 23), (50, 22), (44, 20), (38, 17), (34, 16), (40, 20), (46, 22), (51, 24), (56, 25)]]
EAR_HOLLOW = [[(54, 26), (48, 24), (42, 21), (39, 20), (43, 24), (48, 28), (53, 30)]]
EAR_CREASE = [(54, 28), (47, 25), (41, 22)]
# ---------------------------------------------------------------- the body (idle: hovering, legs dangling)
TORSO = [(58, 36), (63, 36), (64, 38), (68, 40), (70, 44), (69, 49), (67, 53), (66, 57), (65, 61), (63, 64),
         (57, 64), (56, 60), (55, 55), (55, 49), (54, 44), (56, 40)]
TORSO_LIT = [[(58, 38), (64, 38), (68, 42), (69, 46), (65, 46), (60, 43)], [(62, 51), (67, 50), (66, 55), (62, 55)]]
TORSO_SHADE = [[(54, 44), (56, 40), (58, 38), (58, 45), (58, 53), (59, 59), (57, 64), (56, 60), (55, 55), (55, 49)]]
TORSO_LINES = [[(60, 45), (63, 47), (68, 46)], [(64, 49), (64, 51)], [(62, 52), (66, 52)], [(64, 54), (64, 55)],
               [(62, 56), (66, 56)], [(57, 46), (59, 47)], [(57, 49), (59, 50)], [(58, 60), (61, 61), (64, 60)]]

NEAR_ARM = [(55, 39), (60, 40), (59, 45), (56, 49), (53, 52), (50, 56), (48, 58), (45, 57), (47, 52), (50, 48),
            (53, 43)]
NEAR_ARM_LIT = [[(55, 40), (59, 41), (57, 44), (54, 46), (55, 42)]]
NEAR_ARM_SHADE = [[(47, 52), (50, 52), (48, 56), (45, 57)]]
NEAR_HAND_PALM = [(43, 55), (48, 55), (49, 59), (47, 61), (42, 60)]
# The near hand hanging, its three fingers down and the claws hooked forward
NEAR_HAND = [([(42, 60), (41, 63)], [(41, 64), (41, 66), (42, 67)]),
             ([(44, 61), (44, 64)], [(44, 65), (44, 67), (45, 68)]),
             ([(47, 60), (48, 63)], [(48, 64), (49, 66), (50, 66)])]

FAR_ARM = [(63, 41), (67, 41), (70, 46), (72, 50), (75, 53), (73, 56), (69, 53), (66, 49), (63, 45)]
FAR_HAND_PALM = [(70, 52), (74, 51), (76, 54), (74, 57), (70, 56)]
# The far hand reaching forward, its claws hooked down
FAR_HAND = [([(74, 56), (76, 58)], [(77, 59), (77, 61), (76, 62)]),
            ([(75, 53), (78, 54)], [(79, 55), (80, 57), (79, 58)])]

NEAR_THIGH = [(56, 58), (63, 57), (66, 61), (66, 66), (64, 70), (60, 70), (58, 65)]
NEAR_THIGH_LIT = [[(58, 59), (63, 58), (65, 61), (61, 62)]]
NEAR_SHIN = [(60, 67), (65, 67), (64, 72), (62, 76), (60, 79), (58, 80), (56, 80), (56, 77), (58, 73)]
NEAR_SHIN_LIT = [[(61, 68), (64, 68), (62, 72), (60, 73)]]
NEAR_FOOT = """
.ss..
sdsd.
d.d.d
#.#.#
"""
NEAR_FOOT_AT = (55, 79)

FAR_THIGH = [(54, 57), (59, 59), (57, 63), (52, 68), (48, 70), (46, 67), (50, 62)]
FAR_SHIN = [(46, 66), (51, 67), (50, 72), (49, 76), (47, 79), (44, 79), (45, 74), (45, 70)]
FAR_FOOT = """
.dd..
dDdD.
D.D.D
#.#.#
"""
FAR_FOOT_AT = (43, 78)

# The wings, fanned out behind: the upper pair long and raised, the lower pair shorter, angled down and back
UPPER_WING = [(52, 35), (48, 29), (43, 22), (37, 15), (31, 10), (25, 7), (19, 6), (15, 8), (14, 12), (16, 18),
              (20, 24), (26, 30), (33, 35), (40, 39), (47, 41), (51, 40)]
UPPER_LEAD = [(51, 35), (47, 29), (42, 22), (36, 15), (30, 10), (24, 7), (19, 7)]
UPPER_MID = [(50, 38), (43, 32), (35, 25), (28, 19), (22, 14), (17, 10)]
UPPER_CROSS = [[(45, 27), (41, 37)], [(39, 19), (33, 32)], [(32, 12), (25, 26)], [(25, 8), (19, 19)],
               [(18, 9), (16, 14)], [(44, 33), (47, 38)], [(37, 27), (39, 35)], [(30, 21), (31, 29)],
               [(23, 16), (23, 23)]]
UPPER_MARGIN = [(14, 12), (16, 18), (20, 24), (26, 30), (33, 35), (40, 39), (47, 41), (51, 40), (47, 39),
                (39, 36), (31, 31), (24, 25), (19, 19), (16, 13)]
LOWER_WING = [(52, 41), (45, 43), (37, 46), (29, 50), (22, 54), (17, 58), (15, 62), (18, 65), (25, 64), (32, 60),
              (39, 55), (45, 50), (51, 46)]
LOWER_LEAD = [(51, 42), (44, 44), (36, 47), (28, 51), (21, 55), (17, 59)]
LOWER_MID = [(50, 44), (41, 49), (32, 55), (24, 60), (18, 63)]
LOWER_CROSS = [[(44, 44), (44, 50)], [(37, 47), (37, 55)], [(30, 50), (30, 59)], [(23, 54), (23, 63)],
               [(40, 51), (41, 52)], [(33, 55), (34, 57)], [(26, 59), (27, 61)]]
LOWER_MARGIN = [(15, 62), (18, 65), (25, 64), (32, 60), (39, 55), (45, 50), (51, 46), (48, 46), (39, 53),
                (31, 59), (24, 62), (17, 62)]
def over(g, part):
    """Lay a part over g, parted from what is behind it by a 1 px ink ring drawn only where something is already
    there (the silhouette gets its single ring at the end, so no line is ever doubled)."""
    ring = B.outline(B.copy(part))
    for y in range(B.N):
        for x in range(B.N):
            if part[y][x] != ".":
                g[y][x] = part[y][x]
            elif ring[y][x] == "#" and g[y][x] != ".":
                g[y][x] = "#"
    return g


def claw(g, palm, fingers, tone="M", lit="L", th=(0, 1)):
    """A clawed hand: the palm a hand-placed shape, then each finger a hand-drawn stroke 2 px thick (lit along its
    top) ending in a hooked claw of slate shading to its dark tip, laid back to front so a line of ink parts them."""
    hand = B.new()
    B.fill(hand, B.poly_pts(palm), tone)
    for pts, hook in fingers:
        f = B.new()
        polyline(f, pts, tone)
        polyline(f, [(x + th[0], y + th[1]) for x, y in pts], tone)
        polyline(f, pts[:-1], lit)
        polyline(f, hook[:2], "s")
        polyline(f, hook[1:], "d")
        over(hand, f)
    return over(g, hand)


def moved(shapes, dx, dy):
    return [[(x + dx, y + dy) for x, y in p] for p in shapes]

# The finer veins, drawn by hand: a second long vein near the leading edge and short cross veins between
UPPER_EXTRA = [[(50, 36), (44, 30), (37, 23), (30, 16), (24, 11), (18, 8)], [(47, 30), (46, 33)], [(41, 24), (39, 27)],
               [(34, 17), (32, 21)], [(27, 12), (26, 15)], [(36, 31), (34, 33)], [(26, 24), (23, 26)]]
LOWER_EXTRA = [[(48, 43), (40, 46), (31, 50), (23, 54), (18, 57)], [(47, 44), (47, 46)], [(40, 46), (40, 49)],
               [(32, 50), (32, 53)], [(37, 50), (38, 51)], [(29, 54), (29, 56)]]
UPPER_EXTRA_A = [[(61, 39), (58, 32), (53, 24), (47, 16), (41, 10), (35, 6)], [(59, 33), (56, 34)],
                 [(54, 25), (51, 27)], [(48, 17), (45, 20)], [(42, 11), (39, 13)], [(43, 32), (41, 33)],
                 [(37, 24), (35, 25)]]
LOWER_EXTRA_A = [[(58, 47), (49, 49), (40, 52), (31, 55), (23, 58)], [(57, 47), (57, 49)], [(49, 49), (49, 51)],
                 [(41, 51), (41, 54)], [(33, 55), (33, 57)], [(26, 58), (26, 61)]]


def head(face, face_at, o=(0, 0)):
    """The dome, its lit, shaded and specular masses and its crease (hand-placed), then the face patch; o moves the
    whole head as one piece (the attack carries it forward)."""
    dx, dy = o
    g = mass(moved([HEAD_PTS], dx, dy)[0], "M", moved(HEAD_LIT, dx, dy), moved(HEAD_SHADE, dx, dy),
             moved(HEAD_DEEP, dx, dy), moved(HEAD_LINES, dx, dy), line_k="m")
    for p in moved(HEAD_SPEC, dx, dy):
        B.fill(g, B.poly_pts(p), "W", ("L",))
    C.patch(g, face_at[0], face_at[1], face)
    return g


def ear(o=(0, 0), pts=None):
    dx, dy = o
    return mass(moved([pts or EAR_PTS], dx, dy)[0], "M", moved(EAR_LIT, dx, dy), moved(EAR_HOLLOW, dx, dy),
                lines=moved([EAR_CREASE], dx, dy), shade_k="m")


def finish(g, shadow):
    B.outline(g, colour_only=True)
    B.shadow(g, 89, shadow)
    return g


def idle():
    g = B.new()
    over(g, wing(UPPER_WING, UPPER_LEAD, UPPER_MID, UPPER_CROSS, UPPER_MARGIN, UPPER_EXTRA))
    over(g, wing(LOWER_WING, LOWER_LEAD, LOWER_MID, LOWER_CROSS, LOWER_MARGIN, LOWER_EXTRA))
    far = mass(FAR_ARM, "m", shade=[[(66, 49), (72, 52), (73, 56), (69, 53)]], shade_k="s")
    claw(far, FAR_HAND_PALM, FAR_HAND, "m", "M")
    over(g, far)
    fl = mass(FAR_THIGH, "m")
    over(fl, mass(FAR_SHIN, "s", shade=[[(45, 70), (47, 70), (46, 79), (44, 79)]], shade_k="d"))
    C.patch(fl, FAR_FOOT_AT[0], FAR_FOOT_AT[1], FAR_FOOT)
    over(g, fl)
    over(g, mass(TORSO, "M", TORSO_LIT, TORSO_SHADE, lines=TORSO_LINES, line_k="m"))
    nl = mass(NEAR_THIGH, "M", NEAR_THIGH_LIT, [[(58, 65), (62, 66), (64, 70), (60, 70)]])
    shin = mass(NEAR_SHIN, "s", [[(61, 67), (65, 67), (63, 71), (60, 72)]],
                [[(56, 77), (59, 75), (60, 79), (56, 80)]], lit_k="m", shade_k="d")
    over(nl, shin)
    C.patch(nl, NEAR_FOOT_AT[0], NEAR_FOOT_AT[1], NEAR_FOOT)
    over(g, nl)
    over(g, head(FACE, FACE_AT))
    over(g, ear())
    na = mass(NEAR_ARM, "M", NEAR_ARM_LIT, NEAR_ARM_SHADE)
    claw(na, NEAR_HAND_PALM, NEAR_HAND, th=(1, 0))
    over(g, na)
    return finish(g, [(36, 70), (33, 73), (36, 70)])


# ---------------------------------------------------------------- attack (stance: demon 3; the imp lunges)
# The imp pitches forward and lunges at the heroes: the head carried forward and down, the grin thrown wide open,
# the near claw thrust straight out under the chin with its fingers splayed, the far claw reaching below it, the
# legs kicked back and trailing, the wings flared up and back.
HEAD_A = (9, 4)
FACE_ATTACK = """
LLLLLLLLLLLLL__
###LLLLLLLLLLL_
YYY####LLLLLLL_
YYYY#YY###mLL__
mYYY#YYYYY#mLL_
.##YYYYYYY#mmLL
...m######mmmmm
..##mmmMMMmmd#_
.#W#######mMmL_
.mW#WW#WW#WW#L_
.mm#rrrrrrrr#L_
.mm#rRRRRRRR#__
.mmm#RRRRRR#___
.mmm#W#W#W#____
..mmm######____
...mmmmmLL_____
....mmmm_______
"""
TORSO_A = [(66, 39), (72, 39), (75, 42), (77, 46), (77, 50), (75, 55), (73, 59), (70, 63), (66, 66), (62, 65),
           (60, 61), (60, 55), (61, 49), (63, 43)]
TORSO_A_LIT = [[(64, 42), (72, 40), (76, 43), (70, 46), (64, 50), (62, 48)]]
TORSO_A_SHADE = [[(77, 50), (75, 55), (73, 59), (70, 63), (66, 66), (65, 63), (69, 59), (72, 55), (75, 50)],
                 [(60, 61), (60, 55), (61, 50), (63, 56), (63, 62), (62, 65)]]
TORSO_A_LINES = [[(65, 56), (69, 56)], [(64, 60), (67, 60)], [(72, 50), (73, 53)], [(70, 53), (71, 56)]]

NEAR_ARM_A = [(63, 44), (68, 44), (72, 48), (77, 52), (83, 54), (83, 60), (77, 59), (71, 56), (66, 51), (63, 48)]
NEAR_ARM_A_LIT = [[(64, 44), (68, 45), (72, 49), (77, 53), (82, 55), (76, 56), (70, 52), (65, 48)]]
NEAR_ARM_A_SHADE = [[(66, 51), (71, 55), (77, 58), (83, 59), (83, 60), (77, 59), (71, 56)]]
NEAR_HAND_A_PALM = [(81, 53), (85, 52), (88, 54), (88, 59), (85, 61), (81, 60)]
# The near claw thrust forward, its fingers splayed in a fan toward the heroes, each tipped with a long hook
NEAR_HAND_A = [([(87, 61), (88, 63)], [(88, 65), (88, 67), (86, 68)]),                    # the thumb, under
               ([(86, 59), (89, 60), (91, 62)], [(92, 63), (93, 65), (92, 67)]),          # the low finger
               ([(87, 56), (90, 56), (92, 56)], [(93, 56), (95, 57), (95, 59)]),          # the middle finger
               ([(86, 53), (89, 51), (91, 50)], [(92, 49), (94, 49), (95, 51)])]          # the high finger
FAR_ARM_A = [(72, 50), (77, 50), (80, 56), (82, 61), (84, 64), (80, 66), (77, 61), (73, 55)]
FAR_HAND_A_PALM = [(79, 62), (83, 61), (86, 63), (85, 67), (81, 67)]
FAR_HAND_A = [([(84, 66), (87, 68)], [(88, 69), (89, 71), (88, 72)]),
              ([(85, 63), (88, 63)], [(89, 63), (91, 64), (91, 66)])]
FAR_THIGH_A = [(58, 60), (64, 62), (61, 65), (55, 68), (51, 68), (52, 64)]
FAR_SHIN_A = [(51, 64), (54, 67), (47, 69), (41, 69), (39, 67), (43, 65)]
FAR_FOOT_A = """
.dd.
dDdD
.D.D
"""
FAR_FOOT_A_AT = (35, 65)
NEAR_THIGH_A = [(60, 62), (68, 64), (66, 68), (61, 74), (56, 74), (57, 68)]
NEAR_THIGH_A_LIT = [[(61, 63), (67, 64), (63, 66), (59, 67)]]
NEAR_SHIN_A = [(56, 70), (60, 72), (55, 76), (48, 78), (44, 77), (47, 74)]
NEAR_SHIN_A_LIT = [[(56, 71), (59, 72), (54, 74), (48, 75)]]
NEAR_FOOT_A = """
.ss.
sdsd
.d.d
"""
NEAR_FOOT_A_AT = (40, 75)

UPPER_WING_A = [(63, 42), (61, 35), (57, 27), (52, 19), (46, 12), (40, 6), (34, 3), (29, 3), (26, 6), (27, 11),
                (30, 17), (35, 24), (41, 31), (48, 37), (55, 42), (61, 44)]
UPPER_LEAD_A = [(62, 41), (60, 34), (56, 26), (51, 18), (45, 11), (39, 6), (32, 4)]
UPPER_MID_A = [(60, 43), (53, 35), (46, 26), (40, 18), (34, 11), (29, 6)]
UPPER_CROSS_A = [[(57, 29), (50, 38)], [(52, 21), (43, 31)], [(46, 13), (36, 23)], [(39, 7), (31, 15)],
                 [(32, 4), (28, 9)], [(53, 34), (57, 41)], [(46, 27), (46, 34)], [(40, 19), (39, 26)],
                 [(34, 12), (32, 18)]]
UPPER_MARGIN_A = [(27, 8), (27, 11), (30, 17), (35, 24), (41, 31), (48, 37), (55, 42), (61, 44), (57, 42),
                  (49, 36), (42, 29), (36, 22), (31, 15), (29, 9)]
LOWER_WING_A = [(62, 46), (55, 47), (46, 49), (37, 51), (28, 54), (21, 57), (16, 60), (15, 63), (19, 65), (27, 64),
                (36, 60), (45, 56), (53, 52), (60, 49)]
LOWER_LEAD_A = [(61, 46), (54, 48), (45, 50), (36, 52), (27, 55), (20, 58), (16, 61)]
LOWER_MID_A = [(60, 48), (51, 51), (42, 54), (33, 58), (25, 61), (18, 63)]
LOWER_CROSS_A = [[(53, 48), (54, 52)], [(45, 50), (46, 56)], [(37, 52), (38, 60)], [(29, 55), (30, 63)],
                 [(22, 58), (23, 64)], [(49, 52), (50, 53)], [(41, 56), (42, 57)], [(33, 59), (34, 61)]]
LOWER_MARGIN_A = [(15, 63), (19, 65), (27, 64), (36, 60), (45, 56), (53, 52), (60, 49), (56, 50), (45, 55),
                  (36, 59), (27, 63), (18, 63)]


def attack():
    g = B.new()
    over(g, wing(UPPER_WING_A, UPPER_LEAD_A, UPPER_MID_A, UPPER_CROSS_A, UPPER_MARGIN_A, UPPER_EXTRA_A))
    over(g, wing(LOWER_WING_A, LOWER_LEAD_A, LOWER_MID_A, LOWER_CROSS_A, LOWER_MARGIN_A, LOWER_EXTRA_A))
    fl = mass(FAR_THIGH_A, "m")
    over(fl, mass(FAR_SHIN_A, "s", shade=[[(39, 67), (47, 68), (47, 69), (41, 69)]], shade_k="d"))
    C.patch(fl, FAR_FOOT_A_AT[0], FAR_FOOT_A_AT[1], FAR_FOOT_A)
    over(g, fl)
    far = mass(FAR_ARM_A, "m", shade=[[(77, 58), (81, 62), (84, 64), (80, 66)]], shade_k="s")
    claw(far, FAR_HAND_A_PALM, FAR_HAND_A, "m", "M")
    over(g, far)
    over(g, mass(TORSO_A, "M", TORSO_A_LIT, TORSO_A_SHADE, lines=TORSO_A_LINES, line_k="m"))
    nl = mass(NEAR_THIGH_A, "M", NEAR_THIGH_A_LIT, [[(58, 70), (64, 69), (61, 74), (56, 74)]])
    shin = mass(NEAR_SHIN_A, "s", NEAR_SHIN_A_LIT, [[(44, 77), (50, 76), (55, 76), (48, 78)]], lit_k="m", shade_k="d")
    over(nl, shin)
    C.patch(nl, NEAR_FOOT_A_AT[0], NEAR_FOOT_A_AT[1], NEAR_FOOT_A)
    over(g, nl)
    over(g, head(FACE_ATTACK, (FACE_AT[0] + HEAD_A[0], FACE_AT[1] + HEAD_A[1]), HEAD_A))
    over(g, ear(HEAD_A))
    na = mass(NEAR_ARM_A, "M", NEAR_ARM_A_LIT, NEAR_ARM_A_SHADE)
    claw(na, NEAR_HAND_A_PALM, NEAR_HAND_A)
    over(g, na)
    return finish(g, [(40, 76), (37, 79), (40, 76)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    C.run("imp", frames, PAL)
