"""The club ogre's attack-scene sprite (96x96), Q-30: the user's own design (Art Assets/Monster Sprites/Ogre Club
*.png, the three-quarter East view) drawn by hand. Shining Force II's cyclops (enemies/cyclops.png, battle frames
0 and 4) gives only the scale and the stance: a hulk standing square at idle, lunging into the blow in the attack.
Facing right, as SF2's enemies stand; the export mirrors it. Method: ch1_kit.py, as ch1_lemure.py; the layering
(each part ringed only where it covers another, one silhouette ring at the end) as ch1_imp.py.

An olive-green hulk, bald, its small head thrust forward low between huge shoulders: a heavy brow over pale eyes,
a pointed ear, an underbite of square teeth with two tusks. A leather pad on its right shoulder (the near one) and
a strap across its chest, a belt with an iron buckle, a kilt of leather panels, leather bands at the wrists and
the knees, bare clawed feet. At idle its left fist holds a great wooden club on its shoulder, the club reaching up
and back behind its head; in the attack it lunges and brings the club down in front of it in both hands.

The body is shared: ch1_ogre_crossbow.py and ch1_ogre_mage.py build on head(), torso(), legs() and near_pad() here,
as their map sprites build on the club ogre's.

    python3 -I ch1_ogre_club.py                    # writes out/ch1-ogre-club-battle.png (idle, attack)
    python3 -I ch1_ogre_club.py idle 20 10 80 60   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch1_kit as C  # noqa: E402
from ch1_imp import over, polyline, moved  # noqa: E402

# 12 colours, ink included, every channel on the Mega Drive's 8 levels: the user's olive skin in four steps, the
# leather (which is also the club's wood) in four, the iron and the shared white (the teeth, the eyes, the glints).
PAL = {
    "#": 0x000000,
    "S": 0xCCCC88,  # skin, lit
    "K": 0xAAAA66,  # skin, the user's olive
    "k": 0x888844,  # skin, shade
    "j": 0x444422,  # skin, deep; the creases
    "T": 0xAA8844,  # leather and wood, lit
    "t": 0x886644,  # leather and wood
    "u": 0x664422,  # leather and wood, shade
    "U": 0x442200,  # leather, deepest; the seams
    "G": 0x888888,  # iron
    "W": 0xEEEEEE,  # the teeth, the eyes, the glints
    "g": 0x444444,  # iron, shade
}
BASE_FRAMES = {"idle": (C.ENEMIES + "cyclops", 0), "attack": (C.ENEMIES + "cyclops", 4)}
SKIN = ("S", "K", "k", "j")
LEATHER = ("T", "t", "u", "U")


def part(pts, tone, shapes=(), lines=()):
    """One part on its own grid: its outline's points chosen by hand, filled flat; then hand-placed shapes, each
    (key, points), filled inside it, and hand-drawn lines, each (key, points)."""
    g = B.new()
    body = B.poly_pts(pts)
    B.fill(g, body, tone)
    for k, p in shapes:
        B.fill(g, B.poly_pts(p) & body, k)
    for k, ln in lines:
        polyline(g, ln, k, where=SKIN + LEATHER + ("G", "g", "W"))
    return g


def lumps(g, spots):
    for cx, cy, rx, ry in spots:
        C.lump(g, cx, cy, rx, ry, "K", "S", "k", where=SKIN)
    return g


def finish(g, shadow):
    B.outline(g, colour_only=True)
    B.shadow(g, 89, shadow)
    return g


# ---------------------------------------------------------------- the shared body (idle placement)
HEAD = [(49, 14), (57, 13), (63, 15), (67, 19), (68, 23), (70, 25), (69, 28), (70, 31), (68, 35), (63, 37),
        (57, 37), (52, 35), (48, 31), (46, 25), (46, 19)]
HEAD_SHAPES = [("S", [(49, 14), (57, 13), (63, 15), (67, 19), (60, 19), (52, 20), (46, 22), (46, 19)]),
               ("k", [(46, 25), (49, 26), (51, 31), (55, 35), (60, 37), (57, 37), (52, 35), (48, 31)])]
EAR = [(49, 21), (42, 16), (43, 22), (46, 27), (50, 27)]
# The face: the heavy brow (lit, an ink line under it), the small pale eye deep under it, the broad nose, the snarl
# of square teeth in an underbite, a tusk at each corner rising past the lip, the heavy chin.
FACE = """
SSSSSSSS...
SSSSSSSSS..
####SSSSSS.
KWW##KSSSS.
K#WW#KKKKSS
KK##KKKKKKS
KKKKKKKKKkS
kKKKKKKkk#.
kkKKKKKKKKk
kkW######W#
kkW#W#W#WW#
k#UUUUUUUU#
k#W#W#W#W#.
kk#######..
kkKKKKKKk..
.kkkkkkk...
"""
FACE_AT = (59, 19)

TORSO = [(30, 31), (40, 29), (50, 31), (62, 33), (70, 36), (72, 41), (71, 47), (69, 53), (65, 58), (52, 60),
         (38, 60), (30, 57), (27, 49), (26, 40)]
TORSO_SHAPES = [("S", [(40, 30), (50, 32), (62, 34), (69, 37), (70, 41), (62, 40), (50, 37), (40, 35)]),
                ("k", [(26, 40), (30, 37), (32, 45), (33, 52), (38, 60), (30, 57), (27, 49)]),
                ("k", [(56, 55), (66, 52), (69, 53), (65, 58), (52, 60)])]
TORSO_LUMPS = [(61, 43, 6, 4), (60, 51, 6, 3), (46, 45, 5, 4), (49, 52, 6, 3)]
STRAP = [(36, 31), (41, 31), (66, 55), (62, 58)]
BELT = [(30, 55), (66, 54), (66, 59), (30, 60)]
BUCKLE = """
gggggg
gGWGGg
gG##Gg
gGGGGg
gggggg
"""
BUCKLE_AT = (52, 55)
KILT = [(29, 59), (67, 58), (69, 65), (70, 72), (64, 71), (58, 73), (52, 71), (45, 73), (38, 71), (31, 72), (29, 66)]
KILT_SHAPES = [("T", [(29, 59), (67, 58), (67, 61), (29, 62)]),
               ("u", [(29, 68), (38, 69), (45, 70), (52, 69), (58, 70), (64, 69), (70, 70), (70, 72), (64, 71),
                      (58, 73), (52, 71), (45, 73), (38, 71), (31, 72)])]
KILT_SEAMS = [("U", [(37, 61), (38, 71)]), ("U", [(45, 61), (45, 72)]), ("U", [(53, 60), (52, 70)]),
              ("U", [(61, 60), (60, 71)]), ("T", [(38, 62), (39, 69)]), ("T", [(46, 62), (46, 70)]),
              ("T", [(54, 61), (53, 68)]), ("T", [(62, 61), (61, 69)])]

NEAR_LEG = [(31, 70), (44, 70), (45, 77), (44, 83), (45, 86), (36, 86), (33, 82), (32, 76)]
NEAR_LEG_SHAPES = [("S", [(32, 71), (43, 71), (42, 74), (33, 75)]), ("k", [(31, 76), (35, 77), (37, 86), (33, 82)])]
FAR_LEG = [(49, 70), (63, 70), (64, 77), (63, 83), (64, 86), (55, 86), (52, 82), (50, 76)]
FAR_LEG_SHAPES = [("K", [(50, 71), (62, 71), (61, 74), (51, 75)]), ("j", [(50, 76), (54, 77), (56, 86), (52, 82)])]
KNEE_BAND = [(0, 0), (13, 0), (13, 3), (0, 3)]
NEAR_FOOT = """
.kKKKKKKk...
kKSSSSSKKkk.
kKKKKKKKKKKk
kkKkKkKkKkKk
.W.W.W.W.W..
"""
NEAR_FOOT_AT = (34, 85)
FAR_FOOT = """
.kkKKKKkk...
kkKKKKKKkkk.
kkkkkkkkkkkk
kjkjkjkjkjkj
.W.W.W.W.W..
"""
FAR_FOOT_AT = (53, 85)

NEAR_PAD = [(22, 30), (30, 27), (40, 28), (43, 32), (42, 38), (35, 41), (26, 41), (21, 37)]
NEAR_PAD_SHAPES = [("T", [(23, 30), (30, 28), (40, 29), (42, 32), (34, 33), (26, 34)]),
                   ("u", [(21, 37), (26, 39), (35, 39), (42, 37), (42, 38), (35, 41), (26, 41)])]
NEAR_PAD_LINES = [("U", [(24, 35), (31, 36), (41, 35)]), ("U", [(30, 28), (31, 36)]), ("T", [(25, 37), (32, 38)])]


def head(o=(0, 0), face=FACE, pal_shapes=HEAD_SHAPES):
    dx, dy = o
    g = part(moved([HEAD], dx, dy)[0], "K", [(k, moved([p], dx, dy)[0]) for k, p in pal_shapes])
    C.patch(g, FACE_AT[0] + dx, FACE_AT[1] + dy, face)
    over(g, part(moved([EAR], dx, dy)[0], "K", [("k", moved([[(46, 20), (44, 18), (46, 23), (49, 25)]], dx, dy)[0])]))
    return g


def torso(o=(0, 0), strap=True, belt=True, kilt=True):
    dx, dy = o
    g = part(moved([TORSO], dx, dy)[0], "K", [(k, moved([p], dx, dy)[0]) for k, p in TORSO_SHAPES])
    lumps(g, [(x + dx, y + dy, rx, ry) for x, y, rx, ry in TORSO_LUMPS])
    if strap:
        over(g, part(moved([STRAP], dx, dy)[0], "t", [("T", moved([[(36, 31), (41, 31), (64, 52), (62, 53)]], dx, dy)[0])]))
    if belt:
        over(g, part(moved([BELT], dx, dy)[0], "u", [("t", moved([[(30, 55), (66, 54), (66, 56), (30, 57)]], dx, dy)[0])]))
        C.patch(g, BUCKLE_AT[0] + dx, BUCKLE_AT[1] + dy, BUCKLE)
    return g


def kilt(o=(0, 0)):
    dx, dy = o
    return part(moved([KILT], dx, dy)[0], "t", [(k, moved([p], dx, dy)[0]) for k, p in KILT_SHAPES],
                [(k, moved([p], dx, dy)[0]) for k, p in KILT_SEAMS])


def leg(pts, shapes, foot, foot_at, tone, o=(0, 0)):
    """A leg: thick and short, its knee band of leather, the bare foot a hand-typed patch with its claws."""
    dx, dy = o
    g = part(moved([pts], dx, dy)[0], tone, [(k, moved([p], dx, dy)[0]) for k, p in shapes])
    x0 = min(x for x, _ in pts) + dx
    y0 = 77 + dy
    band = [(x0 + bx, y0 + by) for bx, by in [(0, 0), (13, 0), (13, 3), (0, 3)]]
    over(g, part(band, "u", [("t", band[:2] + [(x0 + 13, y0 + 1), (x0, y0 + 1)])]))
    C.patch(g, foot_at[0] + dx, foot_at[1] + dy, foot)
    return g


def legs(g, near_o=(0, 0), far_o=(0, 0)):
    over(g, leg(FAR_LEG, FAR_LEG_SHAPES, FAR_FOOT, FAR_FOOT_AT, "k", far_o))
    over(g, leg(NEAR_LEG, NEAR_LEG_SHAPES, NEAR_FOOT, NEAR_FOOT_AT, "K", near_o))
    return g


def near_pad(o=(0, 0)):
    dx, dy = o
    return part(moved([NEAR_PAD], dx, dy)[0], "t", [(k, moved([p], dx, dy)[0]) for k, p in NEAR_PAD_SHAPES],
                [(k, moved([p], dx, dy)[0]) for k, p in NEAR_PAD_LINES])


def arm(pts, shapes, band, fist, fist_at, tone="K"):
    """An arm: its outline's points chosen by hand, filled flat, its lit and shaded masses hand-placed; a leather
    band at the wrist; the fist a hand-typed patch."""
    g = part(pts, tone, shapes)
    over(g, part(band, "u", [("t", band[:2] + [band[1], band[0]])]))
    C.patch(g, fist_at[0], fist_at[1], fist)
    return g


# ---------------------------------------------------------------- idle (stance: cyclops 0, standing square)
NEAR_ARM = [(23, 38), (38, 38), (40, 45), (39, 52), (38, 60), (23, 60), (21, 52), (21, 44)]
NEAR_ARM_SHAPES = [("S", [(30, 39), (38, 39), (40, 45), (39, 50), (35, 48), (32, 43)]),
                   ("k", [(21, 44), (24, 46), (26, 53), (27, 60), (23, 60), (21, 52)])]
NEAR_ARM_LUMPS = [(33, 46, 5, 4), (31, 54, 6, 3)]
NEAR_BAND = [(23, 57), (38, 57), (38, 61), (23, 61)]
NEAR_FIST = """
.kKKKKKKKKk..
kKSSSSSSSKKk.
kKSSKSSKSSKkk
kKKKjKKjKKjkk
kKKKjKKjKKjkk
kkKKKKKKKKkk.
.kkkkkkkkkk..
"""
NEAR_FIST_AT = (23, 61)
FAR_ARM = [(63, 50), (72, 50), (75, 44), (75, 40), (68, 40), (64, 45)]
FAR_FIST = """
..kkKKKk..
.kKSSSSKk.
kKSSSSSKKk
kKjKKjKKkk
kKjKKjKKkk
.kkkkkkkk.
"""
FAR_FIST_AT = (65, 34)
CLUB = [(72, 35), (58, 26), (48, 20), (36, 12), (26, 6), (20, 4), (16, 6), (13, 10), (13, 14), (16, 17), (28, 20),
        (40, 25), (52, 31), (62, 39), (68, 42), (71, 48), (75, 48), (76, 44)]
CLUB_SHAPES = [("T", [(70, 31), (58, 26), (48, 20), (36, 12), (26, 6), (20, 4), (22, 7), (36, 14), (48, 22),
                      (58, 28), (70, 33)]),
               ("u", [(16, 17), (28, 20), (40, 25), (52, 31), (60, 35), (68, 37), (60, 36), (50, 33), (40, 28),
                      (28, 22), (17, 19)]),
               ("T", [(16, 6), (13, 10), (13, 14), (16, 17), (18, 14), (17, 9)])]
CLUB_LINES = [("u", [(24, 12), (34, 16), (44, 21)]), ("u", [(30, 9), (38, 13)]), ("U", [(46, 25), (54, 29)]),
              ("U", [(26, 15), (30, 17)]), ("U", [(16, 10), (16, 13)]), ("u", [(56, 30), (64, 33)])]


def club(pts, shapes, lines):
    """The great club: a log, its outline chosen by hand, lit along its top and shaded along its underside
    (hand-placed shapes), the grain and the knots drawn by hand, the cut end lit."""
    return part(pts, "t", shapes, lines)


def idle():
    g = B.new()
    over(g, club(CLUB, CLUB_SHAPES, CLUB_LINES))
    legs(g)
    over(g, kilt())
    over(g, torso())
    over(g, head())
    far = arm(FAR_ARM, [("S", [(68, 40), (75, 40), (75, 44), (70, 45)])], [(66, 40), (75, 40), (75, 43), (66, 43)],
              FAR_FIST, FAR_FIST_AT)
    over(g, far)
    na = arm(NEAR_ARM, NEAR_ARM_SHAPES, NEAR_BAND, NEAR_FIST, NEAR_FIST_AT)
    lumps(na, NEAR_ARM_LUMPS)
    over(g, na)
    over(g, near_pad())
    return finish(g, [(24, 72), (21, 75), (24, 72)])


# ---------------------------------------------------------------- attack (stance: cyclops 4, lunging)
# The ogre lunges into the blow: the near foot steps forward and the far leg braces behind, the body pitches
# forward and down, the head thrust out roaring, and the club comes down in front of it in both fists, its head
# striking the ground ahead.
TORSO_D, HEAD_D, KILT_D = (6, 4), (9, 7), (5, 4)
FACE_ROAR = """
SSSSSSSS...
SSSSSSSSS..
####SSSSSS.
KWW##KSSSS.
K#WW#KKKKSS
KK##KKKKKKS
kKKKKKKKKkS
kkW######W#
kkW#W#W#WW#
k#UUUUUUUU#
k#UUUUUUUU#
k#W#W#W#W#.
kk#######..
kkKKKKKKk..
kkkkkkkk...
.kkkkkk....
"""
CLUB_A = [(77, 44), (81, 52), (85, 61), (89, 69), (93, 76), (94, 82), (92, 87), (86, 88), (83, 84), (80, 76),
          (76, 66), (72, 56), (71, 48)]
CLUB_A_SHAPES = [("T", [(77, 44), (81, 52), (85, 61), (89, 69), (93, 76), (91, 77), (87, 70), (83, 62), (79, 53),
                        (75, 46)]),
                 ("u", [(83, 84), (80, 76), (76, 66), (72, 56), (71, 48), (73, 50), (77, 61), (81, 71), (85, 80)]),
                 ("T", [(86, 88), (92, 87), (94, 82), (91, 84), (87, 85)])]
CLUB_A_LINES = [("u", [(80, 58), (85, 68), (88, 76)]), ("U", [(77, 54), (80, 61)]), ("u", [(84, 72), (87, 80)]),
                ("U", [(87, 83), (90, 82)])]
FAR_ARM_A = [(66, 44), (73, 41), (79, 42), (80, 47), (74, 50), (68, 51)]
FAR_FIST_A_AT = (72, 39)
NEAR_ARM_A = [(30, 42), (44, 42), (50, 48), (58, 51), (66, 50), (68, 57), (58, 60), (48, 59), (38, 56), (30, 50)]
NEAR_ARM_A_SHAPES = [("S", [(34, 43), (44, 43), (50, 49), (58, 52), (66, 51), (58, 54), (48, 53), (40, 48)]),
                     ("k", [(30, 50), (38, 53), (48, 57), (58, 58), (68, 57), (58, 60), (48, 59), (38, 56)])]
NEAR_ARM_A_LUMPS = [(40, 49, 5, 4), (54, 54, 6, 3)]
NEAR_BAND_A = [(60, 50), (64, 49), (66, 58), (62, 59)]
NEAR_FIST_A_AT = (64, 48)
# The legs in the lunge: the far leg braced back on a diagonal, the near leg planted forward under its bent knee
FAR_LEG_A = [(46, 69), (59, 69), (55, 76), (46, 82), (40, 86), (31, 86), (33, 81), (40, 75)]
FAR_LEG_A_SHAPES = [("K", [(47, 70), (58, 70), (55, 73), (45, 74)]), ("j", [(33, 81), (38, 82), (40, 86), (31, 86)])]
FAR_BAND_A = [(40, 76), (50, 76), (47, 80), (37, 80)]
FAR_FOOT_A_AT = (28, 85)
NEAR_LEG_A = [(58, 69), (72, 69), (75, 75), (74, 82), (75, 86), (64, 86), (62, 81), (60, 75)]
NEAR_LEG_A_SHAPES = [("S", [(59, 70), (71, 70), (72, 73), (60, 74)]), ("k", [(60, 75), (64, 77), (66, 86), (62, 81)])]
NEAR_BAND_LEG_A = [(61, 77), (74, 77), (74, 80), (62, 80)]
NEAR_FOOT_A_AT = (64, 85)


def leg_a(pts, shapes, band, foot, foot_at, tone):
    g = part(pts, tone, shapes)
    over(g, part(band, "u", [("t", band[:2] + [band[1], band[0]])]))
    C.patch(g, foot_at[0], foot_at[1], foot)
    return g


def attack():
    g = B.new()
    over(g, leg_a(FAR_LEG_A, FAR_LEG_A_SHAPES, FAR_BAND_A, FAR_FOOT, FAR_FOOT_A_AT, "k"))
    over(g, leg_a(NEAR_LEG_A, NEAR_LEG_A_SHAPES, NEAR_BAND_LEG_A, NEAR_FOOT, NEAR_FOOT_A_AT, "K"))
    over(g, kilt(KILT_D))
    over(g, torso(TORSO_D))
    over(g, head(HEAD_D, FACE_ROAR))
    over(g, club(CLUB_A, CLUB_A_SHAPES, CLUB_A_LINES))
    over(g, arm(FAR_ARM_A, [("S", [(66, 44), (73, 41), (79, 42), (72, 45)])], [(68, 43), (73, 41), (74, 50), (69, 51)],
                FAR_FIST, FAR_FIST_A_AT))
    na = arm(NEAR_ARM_A, NEAR_ARM_A_SHAPES, NEAR_BAND_A, NEAR_FIST, NEAR_FIST_A_AT)
    lumps(na, NEAR_ARM_A_LUMPS)
    over(g, na)
    over(g, near_pad(TORSO_D))
    return finish(g, [(22, 84), (19, 87), (22, 84)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    C.run("ogre-club", frames, PAL)
