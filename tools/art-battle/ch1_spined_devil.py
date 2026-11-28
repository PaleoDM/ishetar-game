"""The spined devil's attack-scene sprite (96x96), Q-30: the user's own design (Art Assets/Monster Sprites/Spined
Devil *.png, the three-quarter East view) drawn by hand. Shining Force II's gargoyle (enemies/gargoyle.png, battle
frames 0 and 3) gives only the scale and the stance: crouched low with the wing raised at idle, reared up with the
wings spread and the jaws open in the attack. Facing right, as SF2's enemies stand; the export mirrors it. Method:
ch1_kit.py, as ch1_lemure.py; the layering (each part ringed only where it covers another, one silhouette ring at
the end) and the clawed hands as ch1_imp.py.

A red devil, hunched and heavily muscled: a snouted head with a heavy brow over a glowing yellow eye, a jagged mouth
with fangs, and two big ridged horns sweeping back and curling up at the tips; a dark red bat wing behind; spines
along the back, the elbows and the tail; digitigrade legs crouched on clawed feet; a long tail trailing behind and
curling up into a barbed spade. At idle it crouches with the near hand by its knee and the far claw reaching; in
the attack it rears up, both wings flared, the jaws thrown open, the near claw raised to rake and the tail lashing.

    python3 -I ch1_spined_devil.py                    # writes out/ch1-spined-devil-battle.png (idle, attack)
    python3 -I ch1_spined_devil.py idle 40 20 90 60   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch1_kit as C  # noqa: E402

# 12 colours, ink included, every channel on the Mega Drive's 8 levels: the user's reds sampled from Spined Devil
# East.png and snapped to the 8 levels (an orange crest, the lit red, the red, two shades and the deepest, which is
# also the wing's membrane), the horns' bone in two tones and the shared white, and the eye's yellow.
PAL = {
    "#": 0x000000,
    "H": 0xEE6644,  # the lit crests, the user's orange
    "L": 0xCC4422,  # red, lit
    "R": 0x882222,  # red
    "r": 0x662222,  # red, shade
    "q": 0x440022,  # red, dark; the wing's membrane
    "Q": 0x220000,  # the deepest: the membrane's folds, the creases, the maw
    "W": 0xEEEEEE,  # the horns' specular; the fangs
    "h": 0xAA8866,  # bone
    "n": 0x664444,  # bone, shade; the horns' ridges
    "Y": 0xEECC22,  # the eye
    "y": 0xEE8822,  # the eye's rim
}
BASE_FRAMES = {"idle": (C.ENEMIES + "gargoyle", 0), "attack": (C.ENEMIES + "gargoyle", 3)}
FLESH = ("H", "L", "R", "r", "q", "Q")


def polyline(g, pts, k, where=None):
    for a, b in zip(pts, pts[1:]):
        B.line(g, a[0], a[1], b[0], b[1], k, where)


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


def mass(pts, tone="R", lit=(), shade=(), deep=(), lines=(), lumps=(), crest=(), lit_k="L", shade_k="r",
         deep_k="q", line_k="Q"):
    """One part on its own grid: its outline's points chosen by hand, filled flat; the lit, shaded and deepest
    masses as hand-placed shapes; the muscles as lumps placed one by one; the crests (H) and the creases as
    hand-drawn lines."""
    g = B.new()
    body = B.poly_pts(pts)
    B.fill(g, body, tone)
    for p in lit:
        B.fill(g, B.poly_pts(p) & body, lit_k)
    for p in shade:
        B.fill(g, B.poly_pts(p) & body, shade_k)
    for p in deep:
        B.fill(g, B.poly_pts(p) & body, deep_k)
    for cx, cy, rx, ry in lumps:
        C.lump(g, cx, cy, rx, ry, "R", "L", "r", where=FLESH)
    for ln in crest:
        polyline(g, ln, "H", where=FLESH)
    for ln in lines:
        polyline(g, ln, line_k, where=FLESH)
    return g


def spines(g, spikes, tone="r", tip="R"):
    """Spines placed one by one: each a small hand-placed triangle (two base points on the body, a tip), its tip
    edge lit."""
    for a, b, t in spikes:
        s = B.new()
        B.fill(s, B.poly_pts([a, b, t]) | {t}, tone)
        B.line(s, a[0], a[1], t[0], t[1], tip)
        over(g, s)
    return g


def claw(g, palm, fingers, tone="R", lit="L", th=(0, 1)):
    """A clawed hand: the palm a hand-placed shape, then each finger a hand-drawn stroke 2 px thick (lit along its
    top) ending in a hooked bone claw, laid back to front so a line of ink parts them."""
    hand = B.new()
    B.fill(hand, B.poly_pts(palm), tone)
    for pts, hook in fingers:
        f = B.new()
        polyline(f, pts, tone)
        polyline(f, [(x + th[0], y + th[1]) for x, y in pts], tone)
        polyline(f, pts[:-1], lit)
        polyline(f, hook[:2], "h")
        polyline(f, hook[1:], "n")
        over(hand, f)
    return over(g, hand)


def bat_wing(pts, bones, folds, lit_edge, wrist_claw=None):
    """A bat wing: the membrane's outline (the scalloped trailing edge) chosen by hand and filled dark; the folds
    running from the bones as hand-drawn lines; a lit band along the arm; then the arm and finger bones drawn by
    hand on top, and the claw at the wrist."""
    g = B.new()
    body = B.poly_pts(pts)
    B.fill(g, body, "q")
    B.fill(g, B.poly_pts(lit_edge) & body, "r")
    for f in folds:
        polyline(g, f, "Q", where=("q", "r"))
    for b in bones:
        polyline(g, b, "R")
        polyline(g, [(x, y - 1) for x, y in b], "L", where=("q", "r", "Q"))
    if wrist_claw:
        B.fill(g, B.poly_pts(wrist_claw) | {wrist_claw[1]}, "h")
    return g


def horn(pts, ridges, lit, shade=()):
    """A horn: its outline's points chosen by hand, filled bone; its inner side in shade and a white glint along
    its outer curve, both hand-placed shapes; the ridges across it as hand-drawn lines."""
    g = B.new()
    body = B.poly_pts(pts)
    B.fill(g, body, "h")
    for p in shade:
        B.fill(g, B.poly_pts(p) & body, "n")
    for p in lit:
        B.fill(g, B.poly_pts(p) & body, "W")
    for r in ridges:
        polyline(g, r, "n", where=("h", "W"))
        polyline(g, r[1:], "#", where=("n",))
    return g


def moved(shapes, dx, dy):
    return [[(x + dx, y + dy) for x, y in p] for p in shapes]


def finish(g, shadow):
    B.outline(g, colour_only=True)
    B.shadow(g, 89, shadow)
    return g


# ---------------------------------------------------------------- idle (stance: gargoyle 0, crouched)
HEAD = [(60, 34), (66, 33), (71, 35), (75, 38), (78, 40), (81, 41), (83, 43), (83, 45), (81, 46), (78, 47),
        (76, 49), (72, 51), (67, 51), (63, 49), (60, 46), (58, 42), (58, 37)]
HEAD_LIT = [[(60, 35), (66, 34), (71, 36), (75, 39), (81, 42), (82, 44), (76, 43), (70, 40), (64, 39), (60, 40)]]
HEAD_SHADE = [[(58, 42), (61, 43), (64, 47), (69, 49), (75, 47), (78, 47), (76, 49), (72, 51), (67, 51), (63, 49),
               (60, 46)]]
HEAD_CREST = [[(66, 35), (71, 37), (74, 39)], [(78, 42), (81, 43)]]
HEAD_LINES = [[(62, 41), (64, 44), (67, 46)], [(76, 44), (78, 45)]]
# The face: a heavy brow ridge over the slanted yellow eye (high at the back, low toward the snout), a nostril, and
# the jagged mouth line with two fangs hanging past the lip.
FACE = """
HH.......
L###.....
.yYY##...
..#YYY#..
...###...
"""
FACE_AT = (67, 37)
MOUTH = """
..........#.
.#########..
..W#.QQ#W#..
..W.....W...
"""
MOUTH_AT = (71, 45)
NEAR_HORN = [(59, 36), (56, 33), (54, 29), (53, 25), (54, 21), (56, 18), (60, 15), (64, 14), (68, 15), (65, 17),
             (61, 18), (59, 21), (58, 25), (59, 29), (62, 32), (67, 34)]
NEAR_HORN_LIT = [[(55, 19), (59, 15), (64, 14), (60, 16), (56, 20), (54, 25), (54, 21)]]
NEAR_HORN_RIDGES = [[(56, 33), (60, 30)], [(54, 29), (58, 28)], [(53, 25), (58, 25)], [(54, 21), (59, 22)],
                    [(57, 17), (60, 19)], [(62, 14), (63, 17)]]
NEAR_HORN_SHADE = [[(67, 34), (62, 32), (59, 29), (58, 25), (59, 21), (61, 18), (65, 17), (62, 19), (60, 22),
                    (60, 27), (62, 30), (66, 33)]]
FAR_HORN = [(66, 35), (67, 30), (67, 26), (69, 22), (72, 20), (76, 19), (73, 22), (71, 25), (71, 30), (71, 35)]
FAR_HORN_LIT = [[(67, 27), (69, 22), (72, 20), (76, 19), (71, 22), (68, 27)]]
FAR_HORN_SHADE = [[(71, 35), (71, 30), (71, 25), (73, 22), (72, 24), (72, 30), (72, 35)]]
FAR_HORN_RIDGES = [[(68, 32), (71, 31)], [(68, 28), (71, 28)], [(69, 25), (71, 25)]]
CHEEK_SPINES = [((60, 44), (61, 46), (55, 47)), ((59, 40), (59, 42), (54, 40))]

TORSO = [(57, 43), (63, 47), (68, 50), (71, 54), (71, 60), (69, 66), (65, 71), (58, 73), (50, 73), (45, 70),
         (43, 64), (44, 57), (47, 51), (52, 46)]
TORSO_LIT = [[(52, 46), (57, 44), (63, 48), (68, 51), (70, 55), (64, 55), (58, 51), (51, 50)]]
TORSO_SHADE = [[(43, 64), (44, 57), (47, 52), (48, 58), (48, 66), (50, 73), (45, 70)],
               [(60, 66), (69, 62), (69, 66), (65, 71), (58, 73)]]
TORSO_LUMPS = [(65, 55, 4, 3), (51, 58, 3, 4)]
TORSO_LINES = [[(61, 59), (66, 59)], [(61, 63), (66, 63)], [(63, 58), (63, 68)], [(47, 54), (48, 60)]]
TORSO_CREST = [[(53, 46), (57, 44)], [(63, 48), (67, 51)]]
BACK_SPINES = [((56, 44), (53, 46), (52, 41)), ((51, 47), (48, 50), (46, 45)), ((47, 52), (45, 56), (41, 51)),
               ((44, 58), (43, 62), (39, 58)), ((43, 64), (44, 68), (39, 66))]

NEAR_ARM = [(52, 48), (58, 48), (60, 51), (59, 55), (58, 59), (61, 61), (66, 62), (67, 64), (66, 67), (60, 67),
            (55, 66), (53, 62), (52, 57), (51, 52)]
NEAR_ARM_LIT = [[(52, 48), (58, 48), (60, 51), (57, 52), (53, 52)], [(59, 61), (66, 62), (62, 63), (58, 62)]]
NEAR_ARM_SHADE = [[(51, 52), (53, 53), (54, 60), (57, 64), (66, 66), (66, 67), (60, 67), (55, 66), (53, 62), (52, 57)]]
NEAR_ARM_LUMPS = [(56, 55, 3, 3)]
NEAR_ARM_CREST = [[(60, 61), (65, 62)], [(53, 48), (57, 48)]]
ELBOW_SPINES = [((53, 62), (55, 65), (49, 66)), ((58, 66), (61, 68), (56, 70))]
NEAR_HAND_PALM = [(65, 63), (70, 63), (72, 66), (70, 69), (66, 69)]
NEAR_HAND = [([(66, 69), (66, 72)], [(66, 73), (67, 75), (68, 75)]),
             ([(68, 69), (69, 72)], [(69, 73), (70, 75), (71, 75)]),
             ([(71, 67), (73, 69)], [(74, 70), (75, 72), (75, 73)])]

FAR_ARM = [(64, 50), (69, 50), (73, 54), (76, 57), (79, 59), (77, 62), (73, 60), (69, 57), (65, 55)]
FAR_HAND_PALM = [(76, 56), (80, 56), (82, 59), (80, 62), (76, 61)]
FAR_HAND = [([(78, 61), (79, 64)], [(80, 65), (81, 67), (80, 68)]),
            ([(81, 60), (83, 62)], [(84, 63), (85, 65), (84, 66)]),
            ([(81, 57), (84, 58)], [(85, 59), (87, 60), (87, 61)])]

NEAR_THIGH = [(50, 66), (58, 64), (64, 70), (68, 76), (67, 80), (62, 80), (56, 76), (50, 73)]
NEAR_THIGH_LIT = [[(51, 66), (58, 65), (63, 70), (57, 70), (52, 69)]]
NEAR_THIGH_SHADE = [[(53, 74), (60, 76), (66, 79), (62, 80), (56, 76)]]
NEAR_THIGH_LUMPS = [(60, 71, 4, 3)]
NEAR_SHIN = [(62, 77), (68, 78), (67, 83), (64, 87), (60, 87), (61, 82)]
NEAR_SHIN_LIT = [[(63, 78), (67, 79), (65, 82), (62, 82)]]
NEAR_FOOT_PALM = [(59, 85), (65, 85), (66, 88), (59, 88)]
NEAR_FOOT = [([(64, 87), (67, 87)], [(68, 88), (70, 89), (71, 89)]),
             ([(62, 88), (65, 89)], [(66, 90), (67, 90)])]
FAR_THIGH = [(44, 66), (50, 66), (54, 74), (53, 80), (49, 81), (45, 75)]
FAR_SHIN = [(48, 78), (53, 79), (51, 84), (48, 87), (44, 87), (46, 83)]
FAR_FOOT_PALM = [(43, 85), (49, 85), (50, 88), (43, 88)]
FAR_FOOT = [([(48, 87), (51, 87)], [(52, 88), (54, 89), (55, 89)])]

TAIL = [(46, 68), (40, 71), (33, 75), (26, 78), (19, 79), (14, 77), (10, 72), (9, 67), (10, 63), (13, 66),
        (14, 71), (17, 74), (21, 75), (27, 73), (34, 70), (41, 66), (45, 64)]
TAIL_LIT = [[(45, 64), (41, 66), (34, 70), (27, 73), (21, 75), (17, 74), (14, 71), (13, 66), (12, 68), (15, 73),
             (21, 74), (27, 72), (34, 69), (41, 65)]]
TAIL_SHADE = [[(46, 68), (40, 71), (33, 75), (26, 78), (19, 79), (14, 77), (16, 76), (22, 77), (30, 75), (37, 72)]]
TAIL_SPINES = [((38, 67), (35, 69), (35, 64)), ((30, 71), (27, 73), (26, 68)), ((22, 74), (19, 75), (17, 71)),
               ((13, 72), (11, 70), (8, 73))]
BARB = [(6, 65), (8, 60), (11, 54), (14, 59), (17, 64), (12, 62), (10, 64)]
BARB_LIT = [[(8, 60), (11, 54), (12, 59), (9, 62)]]

WING = [(53, 46), (47, 37), (42, 29), (40, 24), (38, 19), (37, 24), (30, 25), (21, 27), (25, 31), (27, 35),
        (19, 40), (15, 43), (21, 45), (26, 48), (22, 54), (20, 58), (26, 57), (32, 58), (36, 62), (40, 59),
        (46, 58)]
WING_BONES = [[(52, 46), (40, 25)], [(40, 25), (30, 26), (22, 27)], [(40, 26), (28, 34), (16, 43)],
              [(40, 27), (30, 42), (21, 57)], [(41, 28), (37, 44), (36, 61)]]
WING_FOLDS = [[(38, 29), (27, 31)], [(36, 33), (24, 41)], [(35, 38), (27, 50)], [(38, 40), (33, 54)],
              [(43, 40), (41, 55)]]
WING_LIT = [(53, 46), (47, 37), (42, 29), (40, 25), (43, 31), (48, 40), (52, 48)]
WING_CLAW = [(38, 24), (37, 18), (40, 23)]


def idle():
    g = B.new()
    over(g, bat_wing(WING, WING_BONES, WING_FOLDS, WING_LIT, WING_CLAW))
    tail = mass(TAIL, "R", TAIL_LIT, TAIL_SHADE)
    b = mass(BARB, "R", BARB_LIT, crest=[[(8, 61), (11, 55)]])
    over(tail, b)
    spines(tail, TAIL_SPINES)
    over(g, tail)
    fl = mass(FAR_THIGH, "r", deep=[[(44, 72), (50, 75), (53, 80), (49, 81)]])
    over(fl, mass(FAR_SHIN, "r", deep=[[(44, 87), (47, 82), (50, 84), (48, 87)]]))
    claw(fl, FAR_FOOT_PALM, FAR_FOOT, "r", "R")
    over(g, fl)
    far = mass(FAR_ARM, "r", [[(64, 50), (69, 50), (75, 56), (70, 55)]], lit_k="R")
    claw(far, FAR_HAND_PALM, FAR_HAND, "r", "R")
    over(g, far)
    over(g, horn(FAR_HORN, FAR_HORN_RIDGES, FAR_HORN_LIT, FAR_HORN_SHADE))
    over(g, mass(TORSO, "R", TORSO_LIT, TORSO_SHADE, lumps=TORSO_LUMPS, lines=TORSO_LINES, crest=TORSO_CREST))
    spines(g, BACK_SPINES)
    nl = mass(NEAR_THIGH, "R", NEAR_THIGH_LIT, NEAR_THIGH_SHADE, lumps=NEAR_THIGH_LUMPS)
    over(nl, mass(NEAR_SHIN, "R", NEAR_SHIN_LIT, [[(60, 87), (63, 83), (64, 87)]]))
    claw(nl, NEAR_FOOT_PALM, NEAR_FOOT)
    over(g, nl)
    hd = mass(HEAD, "R", HEAD_LIT, HEAD_SHADE, crest=HEAD_CREST, lines=HEAD_LINES)
    C.patch(hd, FACE_AT[0], FACE_AT[1], FACE)
    C.patch(hd, MOUTH_AT[0], MOUTH_AT[1], MOUTH)
    spines(hd, CHEEK_SPINES)
    over(g, hd)
    over(g, horn(NEAR_HORN, NEAR_HORN_RIDGES, NEAR_HORN_LIT, NEAR_HORN_SHADE))
    na = mass(NEAR_ARM, "R", NEAR_ARM_LIT, NEAR_ARM_SHADE, lumps=NEAR_ARM_LUMPS, crest=NEAR_ARM_CREST)
    spines(na, ELBOW_SPINES)
    claw(na, NEAR_HAND_PALM, NEAR_HAND, th=(1, 0))
    over(g, na)
    return finish(g, [(36, 76), (33, 79), (36, 76)])


# ---------------------------------------------------------------- attack (stance: gargoyle 3, reared up)
# The devil rears up out of its crouch: both wings flared wide, the head thrown forward with the jaws open on the
# fangs, the near claw thrust out to rake, the far claw low behind it, the tail lashing up with its barb raised.
HEAD_D = (6, -8)
HEAD_A = [(66, 26), (72, 25), (77, 27), (81, 30), (84, 32), (87, 33), (89, 35), (89, 37), (87, 38), (82, 38),
          (77, 39), (80, 42), (85, 44), (86, 46), (83, 48), (77, 47), (72, 45), (68, 42), (65, 38), (64, 33),
          (64, 29)]
HEAD_A_LIT = [[(66, 27), (72, 26), (77, 28), (81, 31), (87, 34), (88, 36), (82, 35), (76, 32), (70, 31), (66, 32)]]
HEAD_A_SHADE = [[(64, 33), (67, 35), (70, 40), (75, 44), (83, 46), (86, 46), (83, 48), (77, 47), (72, 45),
                 (68, 42), (65, 38)]]
HEAD_A_CREST = [[(72, 27), (77, 29), (80, 31)], [(84, 33), (87, 35)], [(81, 43), (84, 44)]]
HEAD_A_LINES = [[(68, 33), (70, 36), (73, 38)]]
MAW = [(77, 39), (82, 38), (87, 38), (86, 40), (84, 43), (80, 42)]
FANGS = [[(79, 38), (79, 40)], [(85, 38), (85, 40)], [(82, 43), (82, 41)], [(78, 41), (78, 40)]]

TORSO_A = [(62, 36), (68, 40), (72, 44), (74, 49), (73, 55), (70, 61), (66, 66), (58, 67), (51, 65), (48, 60),
           (48, 52), (50, 45), (55, 39)]
TORSO_A_LIT = [[(55, 39), (62, 37), (68, 41), (72, 45), (73, 49), (66, 48), (60, 44), (53, 44)]]
TORSO_A_SHADE = [[(48, 60), (48, 52), (50, 46), (52, 52), (52, 60), (55, 66), (51, 65)],
                 [(62, 64), (72, 56), (70, 61), (66, 66), (58, 67)]]
TORSO_A_LUMPS = [(67, 48, 4, 3), (54, 51, 3, 4)]
TORSO_A_LINES = [[(63, 55), (69, 55)], [(62, 59), (68, 59)], [(65, 54), (65, 64)]]
TORSO_A_CREST = [[(56, 39), (61, 37)], [(66, 41), (70, 44)]]
BACK_SPINES_A = [((60, 37), (56, 39), (56, 33)), ((54, 41), (51, 44), (48, 39)), ((50, 47), (49, 51), (44, 47)),
                 ((48, 54), (48, 58), (43, 55)), ((49, 60), (51, 64), (45, 63))]

NEAR_ARM_A = [(53, 42), (60, 41), (63, 45), (62, 50), (63, 53), (70, 54), (77, 54), (78, 59), (70, 60), (62, 60),
              (57, 58), (55, 53), (53, 47)]
NEAR_ARM_A_LIT = [[(53, 42), (60, 41), (63, 45), (58, 46), (54, 46)], [(62, 53), (70, 54), (77, 55), (70, 56),
                                                                        (62, 56)]]
NEAR_ARM_A_SHADE = [[(53, 47), (55, 48), (57, 55), (62, 58), (78, 58), (78, 59), (70, 60), (62, 60), (57, 58),
                     (55, 53)]]
NEAR_ARM_A_LUMPS = [(58, 47, 3, 3)]
NEAR_ARM_A_CREST = [[(63, 54), (76, 54)], [(54, 42), (59, 41)]]
ELBOW_SPINES_A = [((56, 56), (59, 59), (52, 60))]
NEAR_HAND_A_PALM = [(75, 53), (80, 52), (83, 55), (82, 59), (77, 60)]
NEAR_HAND_A = [([(79, 59), (81, 62)], [(82, 63), (83, 65), (82, 66)]),
               ([(82, 58), (86, 60)], [(87, 61), (89, 63), (89, 64)]),
               ([(83, 56), (87, 56)], [(88, 56), (90, 57), (91, 58)]),
               ([(82, 53), (85, 51)], [(86, 50), (88, 50), (89, 51)])]

FAR_ARM_A = [(66, 48), (71, 48), (76, 54), (80, 60), (83, 63), (80, 66), (76, 62), (71, 56)]
FAR_HAND_A_PALM = [(79, 61), (83, 61), (85, 64), (83, 67), (79, 66)]
FAR_HAND_A = [([(82, 66), (84, 69)], [(85, 70), (86, 72), (85, 73)]),
              ([(84, 64), (87, 66)], [(88, 67), (90, 69), (90, 70)])]

NEAR_THIGH_A = [(52, 60), (60, 60), (65, 67), (68, 74), (67, 79), (62, 79), (57, 73), (52, 68)]
NEAR_THIGH_A_LIT = [[(53, 60), (60, 61), (64, 67), (58, 67), (53, 64)]]
NEAR_THIGH_A_SHADE = [[(54, 70), (60, 74), (66, 79), (62, 79), (57, 73)]]
NEAR_THIGH_A_LUMPS = [(60, 68, 4, 3)]
NEAR_SHIN_A = [(62, 76), (68, 77), (67, 82), (65, 87), (61, 87), (61, 81)]
NEAR_SHIN_A_LIT = [[(63, 77), (67, 78), (65, 81), (62, 81)]]
FAR_THIGH_A = [(46, 60), (53, 61), (55, 70), (53, 78), (49, 79), (46, 70)]
FAR_SHIN_A = [(48, 76), (53, 77), (51, 83), (48, 87), (44, 87), (46, 82)]

TAIL_A = [(50, 62), (42, 67), (34, 71), (26, 72), (18, 69), (12, 63), (9, 56), (9, 50), (12, 51), (14, 57),
          (18, 63), (25, 66), (33, 66), (41, 62), (48, 58)]
TAIL_A_LIT = [[(48, 58), (41, 62), (33, 66), (25, 66), (18, 63), (14, 57), (12, 51), (11, 53), (13, 59), (18, 65),
               (25, 67), (33, 67), (41, 63)]]
TAIL_A_SHADE = [[(50, 62), (42, 67), (34, 71), (26, 72), (18, 69), (12, 63), (14, 63), (19, 68), (26, 71),
                 (34, 70), (42, 66)]]
TAIL_A_SPINES = [((40, 63), (37, 65), (37, 59)), ((31, 66), (28, 67), (28, 61)), ((22, 65), (19, 64), (19, 59)),
                 ((15, 59), (13, 56), (17, 54))]
BARB_A = [(5, 52), (7, 46), (11, 39), (14, 45), (16, 51), (11, 48), (9, 51)]
BARB_A_LIT = [[(7, 46), (11, 39), (12, 45), (9, 48)]]

WING_A = [(54, 42), (46, 28), (38, 16), (34, 10), (33, 5), (31, 10), (20, 9), (6, 8), (10, 14), (11, 19), (2, 26),
          (6, 30), (10, 34), (8, 44), (15, 44), (20, 46), (26, 52), (32, 50), (38, 52), (42, 50), (48, 52)]
WING_A_BONES = [[(53, 42), (34, 10)], [(34, 10), (20, 9), (7, 9)], [(34, 11), (18, 18), (3, 26)],
                [(34, 12), (20, 30), (9, 43)], [(35, 13), (30, 34), (26, 51)]]
WING_A_FOLDS = [[(30, 14), (13, 15)], [(28, 18), (9, 30)], [(27, 24), (15, 41)], [(31, 26), (23, 46)],
                [(39, 26), (35, 49)], [(45, 33), (43, 49)]]
WING_A_LIT = [(54, 42), (46, 28), (38, 16), (34, 10), (37, 18), (45, 31), (52, 44)]
WING_A_CLAW = [(34, 10), (32, 3), (36, 9)]
FAR_WING_A = [(68, 38), (72, 26), (76, 14), (80, 6), (81, 1), (83, 6), (88, 4), (93, 3), (91, 8), (92, 13),
              (93, 18), (89, 20), (88, 26), (84, 26), (80, 32), (76, 38)]
FAR_WING_A_BONES = [[(69, 37), (80, 6)], [(80, 6), (87, 5), (92, 4)], [(80, 7), (92, 17)], [(80, 8), (87, 25)]]
FAR_WING_A_FOLDS = [[(84, 8), (89, 10)], [(83, 12), (89, 19)], [(79, 16), (83, 25)]]
FAR_WING_A_LIT = [(68, 38), (72, 26), (76, 14), (80, 6), (78, 16), (74, 28), (70, 38)]


def attack():
    g = B.new()
    over(g, bat_wing(FAR_WING_A, FAR_WING_A_BONES, FAR_WING_A_FOLDS, FAR_WING_A_LIT))
    over(g, bat_wing(WING_A, WING_A_BONES, WING_A_FOLDS, WING_A_LIT, WING_A_CLAW))
    tail = mass(TAIL_A, "R", TAIL_A_LIT, TAIL_A_SHADE)
    over(tail, mass(BARB_A, "R", BARB_A_LIT, crest=[[(8, 46), (11, 40)]]))
    spines(tail, TAIL_A_SPINES)
    over(g, tail)
    fl = mass(FAR_THIGH_A, "r", deep=[[(46, 70), (52, 73), (53, 78), (49, 79)]])
    over(fl, mass(FAR_SHIN_A, "r", deep=[[(44, 87), (47, 82), (50, 84), (48, 87)]]))
    claw(fl, FAR_FOOT_PALM, FAR_FOOT, "r", "R")
    over(g, fl)
    far = mass(FAR_ARM_A, "r", [[(66, 48), (71, 48), (78, 57), (73, 55)]], lit_k="R")
    claw(far, FAR_HAND_A_PALM, FAR_HAND_A, "r", "R")
    over(g, far)
    dx, dy = HEAD_D
    over(g, horn(moved([FAR_HORN], dx, dy)[0], moved(FAR_HORN_RIDGES, dx, dy), moved(FAR_HORN_LIT, dx, dy),
                 moved(FAR_HORN_SHADE, dx, dy)))
    over(g, mass(TORSO_A, "R", TORSO_A_LIT, TORSO_A_SHADE, lumps=TORSO_A_LUMPS, lines=TORSO_A_LINES,
                 crest=TORSO_A_CREST))
    spines(g, BACK_SPINES_A)
    nl = mass(NEAR_THIGH_A, "R", NEAR_THIGH_A_LIT, NEAR_THIGH_A_SHADE, lumps=NEAR_THIGH_A_LUMPS)
    over(nl, mass(NEAR_SHIN_A, "R", NEAR_SHIN_A_LIT, [[(61, 87), (63, 83), (64, 87)]]))
    claw(nl, NEAR_FOOT_PALM, NEAR_FOOT)
    over(g, nl)
    hd = mass(HEAD_A, "R", HEAD_A_LIT, HEAD_A_SHADE, crest=HEAD_A_CREST, lines=HEAD_A_LINES)
    B.fill(hd, B.poly_pts(MAW), "Q")
    for f in FANGS:
        polyline(hd, f, "W")
    C.patch(hd, FACE_AT[0] + dx, FACE_AT[1] + dy, FACE)
    spines(hd, [tuple((x + dx, y + dy) for x, y in sp) for sp in CHEEK_SPINES])
    over(g, hd)
    over(g, horn(moved([NEAR_HORN], dx, dy)[0], moved(NEAR_HORN_RIDGES, dx, dy), moved(NEAR_HORN_LIT, dx, dy),
                 moved(NEAR_HORN_SHADE, dx, dy)))
    na = mass(NEAR_ARM_A, "R", NEAR_ARM_A_LIT, NEAR_ARM_A_SHADE, lumps=NEAR_ARM_A_LUMPS, crest=NEAR_ARM_A_CREST)
    spines(na, ELBOW_SPINES_A)
    claw(na, NEAR_HAND_A_PALM, NEAR_HAND_A)
    over(g, na)
    return finish(g, [(36, 76), (33, 79), (36, 76)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    C.run("spined-devil", frames, PAL)
