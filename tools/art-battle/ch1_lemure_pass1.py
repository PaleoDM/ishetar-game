"""PASS 1, kept for reference (the user: "over indexing on the golem and not going after the concept art enough.
That's what's making it lose the hands."). Pass B is ch1_lemure.py.

The lemure's attack-scene sprite (96x96), Q-30: the user's own design (Art Assets/Monster Sprites/Lemure *.png,
the three-quarter view) drawn by hand on Shining Force II's mud man (enemies/mud-man.png, battle frames 0 and 4)
for pose and proportion. Facing right, as SF2's enemies stand; the export mirrors it. Method: ch1_kit.py.

A shambling mound of brown devil-flesh: a hump of a head with a melting face (two hollow eyes drooping at their
outer corners, a moaning open mouth), sloped shoulders, long arms hanging away from the body with clawed hands, a
lumpy mass of flesh, each lump lit on its top and seamed below, spreading to the ground like a skirt.

    python3 -I ch1_lemure_pass1.py              # writes out/ch1-lemure-pass1-battle.png (idle, attack)
    python3 -I ch1_lemure_pass1.py idle 40 20 70 60   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch1_kit as C  # noqa: E402

# 7 colours, ink included, every channel on the Mega Drive's 8 levels: one brown flesh in five steps, as the user
# drew it, and the throat.
PAL = {
    "#": 0x000000,
    "H": 0xEECCAA,  # flesh, the lumps' lit caps
    "L": 0xCC8866,  # flesh, lit
    "M": 0xAA6644,  # flesh
    "m": 0x884422,  # flesh, shade
    "D": 0x662200,  # the seams
    "X": 0x220000,  # the eye hollows' depths, the throat
}
BASE_FRAMES = {"idle": (C.ENEMIES + "mud-man", 0), "attack": (C.ENEMIES + "mud-man", 4)}

FACE = """
.......DDDDDDDD.........
.....DDLLLLLLLLDD.......
....DLLLLLLLLLLLLD......
...DLLLHHLLLLLLLLLD.....
..DLL#####LLLL######D...
..DL##XXXX#LLL#XXXXX#D..
..D##XXXXXX#LL#XXXXXX#D.
..D#XXXXXXX#LL#XXXXXXX#D
..D#XXXXXX#DLLD#XXXXXX#D
..DD#XXXX#DLLLLD#XXXX#DD
...DD####DLLLLLLD####DD.
....DLLLLLLLmLLLLLLLLD..
....DLLLLLLmmmLLLLLLD...
.....DLLL########LLD....
.....DLL#XXXXXXXX#LD....
.....DL#XXXXXXXXXX#D....
.....DL#XXXXXXXXXX#D....
.....DL#XXXXXXXXX#LD....
......DL#XXXXXXX#LD.....
.......DL#######LD......
........DLLLLLLLD.......
.........DDDDDDD........
"""
HAND = """
...DDDLLLDD.....
..DLLLLLLLLDD...
.DLHLLLHLLLLLD..
DLLLLLLLLLLLLLD.
DLLDLLLDLLLDLLD.
DLLDLLLDLLLDLD..
.DLDDLLDDLLDLD..
.DL#DL#DL#DL#...
.D#.D#.D#.D#....
.#..#..#..#.....
"""
FAR_HAND = """
..DDDDD...
.DMMMMMD..
DMMLMMLMD.
DMDMMDMMD.
DmDmDmDm..
D#.D#.D#..
#..#..#...
"""


def body(pts, lumps, face_at):
    """The mound: its outline's points chosen by hand, filled flat; the lumps placed one by one; the face."""
    g = B.new()
    B.fill(g, B.poly_pts(pts), "M")
    for cx, cy, rx, ry, lit in lumps:
        base, cap = ("L", "H") if lit else ("M", "L")
        C.lump(g, cx, cy, rx, ry, base, cap, "#", where=("M", "L", "H", "m", "D", "#"), shade="m")
    C.patch(g, face_at[0], face_at[1], FACE)
    return g


# ---------------------------------------------------------------- idle (base: mud man 0, standing heaped)
IDLE_PTS = [(52, 14), (60, 13), (66, 16), (70, 22), (71, 30), (72, 36), (74, 40), (73, 48), (72, 56), (74, 64),
            (78, 72), (83, 79), (87, 85), (86, 89), (80, 91), (70, 90), (60, 91), (50, 90), (40, 91), (30, 90),
            (20, 91), (13, 89), (10, 85), (14, 79), (19, 72), (23, 64), (26, 56), (26, 48), (28, 40), (34, 35),
            (42, 32), (46, 26), (48, 18)]
IDLE_LUMPS = [  # placed by hand, row by row from the crown down; a later lump cuts an earlier one
    (55, 19, 6, 3, True), (46, 26, 4, 4, True), (40, 32, 5, 4, True), (34, 38, 5, 4, False), (44, 37, 4, 4, True),
    (29, 45, 5, 5, False), (38, 44, 5, 4, True), (47, 45, 4, 4, True), (56, 46, 4, 4, True), (63, 44, 4, 4, True),
    (25, 54, 5, 5, False), (34, 52, 5, 4, False), (43, 53, 5, 4, True), (52, 54, 5, 4, True), (61, 53, 4, 4, True),
    (68, 50, 4, 5, True), (23, 63, 5, 5, False), (32, 61, 5, 5, True), (42, 62, 5, 4, True), (51, 63, 5, 4, True),
    (60, 62, 4, 4, True), (69, 60, 4, 4, True), (75, 66, 4, 5, True), (19, 72, 5, 5, False), (28, 71, 5, 5, True),
    (38, 71, 5, 4, True), (48, 71, 5, 5, True), (58, 71, 5, 4, True), (67, 70, 5, 5, True), (77, 74, 5, 4, True),
    (15, 81, 5, 4, False), (25, 80, 6, 4, True), (36, 80, 5, 4, True), (46, 80, 6, 4, True), (57, 80, 5, 4, True),
    (67, 80, 5, 4, True), (78, 81, 5, 4, True), (20, 87, 6, 3, False), (32, 87, 6, 3, True), (44, 87, 6, 3, True),
    (56, 87, 6, 3, True), (68, 87, 6, 3, True), (80, 87, 5, 3, True),
]
NEAR_ARM_IDLE = [(64, 36), (72, 35), (77, 40), (79, 48), (80, 56), (80, 62), (76, 64), (72, 62), (71, 54), (70, 46),
                 (66, 40)]
FAR_ARM_IDLE = [(30, 38), (34, 42), (32, 50), (29, 58), (26, 62), (21, 62), (22, 54), (25, 46)]


def arm(pts, lumps):
    a = B.new()
    B.fill(a, B.poly_pts(pts), "L")
    for cx, cy, rx, ry in lumps:
        C.lump(a, cx, cy, rx, ry, "L", "H", "#", where=("L", "H", "D", "m", "#"), shade="m")
    return a


def idle():
    far = arm(FAR_ARM_IDLE, [(28, 46, 3, 4), (25, 55, 3, 4)])
    C.patch(far, 15, 60, FAR_HAND)
    g = B.layer(B.new(), far)
    B.layer(g, body(IDLE_PTS, IDLE_LUMPS, (47, 15)))
    near = arm(NEAR_ARM_IDLE, [(72, 41, 4, 4), (75, 50, 4, 4), (76, 58, 3, 4)])
    C.patch(near, 68, 60, HAND)
    B.layer(g, near)
    B.outline(g)
    B.shadow(g, 89, [(6, 92), (8, 90), (10, 88)])
    return g


# ---------------------------------------------------------------- attack (base: mud man 4, the arm thrown forward)
# The upper mass slumps toward the heroes, the face thrust forward, the mouth wider; the near arm swings out level,
# its claws spread at the end of the reach; the far arm trails; the base stays put.
def slump(x, y):
    """The attack's slump, applied to the idle's own points: the upper body moves toward the heroes and settles."""
    return (x + (8 if y < 40 else 5 if y < 60 else 2 if y < 74 else 0), y + (5 if y < 40 else 3 if y < 60 else 0))


ATTACK_PTS = [slump(x, y) for x, y in IDLE_PTS]
ATTACK_LUMPS = [slump(x, y) + (rx, ry, lit) for x, y, rx, ry, lit in IDLE_LUMPS]  # the same lumps, slumped
NEAR_ARM_ATTACK = [(70, 41), (78, 40), (84, 42), (88, 45), (89, 50), (85, 54), (79, 53), (73, 52), (70, 48)]
FAR_ARM_ATTACK = [(36, 43), (40, 47), (36, 55), (31, 62), (26, 63), (27, 55), (31, 48)]
CLAWS = """
....DDDLD....
..DDLLLLLDD..
.DLHLLLHLLLD.
DLLLLLLLLLLD#
DLLLLLLLLLLLD#
DLLDLLLDLLLD.#
.DD#DD#DD#D#.
..#..#..#..#.
"""


def attack():
    far = arm(FAR_ARM_ATTACK, [(34, 50, 3, 4)])
    C.patch(far, 20, 61, FAR_HAND)
    g = B.layer(B.new(), far)
    B.layer(g, body(ATTACK_PTS, ATTACK_LUMPS, (55, 20)))
    near = arm(NEAR_ARM_ATTACK, [(76, 45, 4, 3), (83, 47, 3, 3)])
    C.patch(near, 80, 42, CLAWS)
    B.layer(g, near)
    B.outline(g)
    B.shadow(g, 89, [(6, 92), (8, 90), (10, 88)])
    return g


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    C.run("lemure-pass1", frames, PAL)
