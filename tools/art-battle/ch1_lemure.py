"""The lemure's attack-scene sprite (96x96), Q-30, pass B: the user's own design (Art Assets/Monster Sprites/Lemure
*.png, the three-quarter East view) drawn by hand. Shining Force II's mud man (enemies/mud-man.png, battle frames 0
and 4) gives only the scale and the stance: low and heaped at idle, lunging forward in the attack. Facing right, as
SF2's enemies stand; the export mirrors it. Method: ch1_kit.py. Pass 1 (on the mud man's golem body, which lost the
hands) is kept as ch1_lemure_pass1.py.

A melting mound of brown flesh, no neck: a tall sagging dome of a head leaning forward, a sad face (two hollow eyes
whose outer corners droop, a frowning open mouth sagging into the jowls), a hump of a shoulder, and two big hands,
the design's centre. At idle the near hand hangs heavy in front of the belly and the far hand reaches forward with
hooked fingers; in the attack the whole mass lurches toward the heroes and both hands reach out, fingers spread.
The flesh is irregular sagging lumps and drooping folds, and the base pools out and drips at the hem.

    python3 -I ch1_lemure.py                    # writes out/ch1-lemure-battle.png (idle, attack)
    python3 -I ch1_lemure.py idle 40 20 70 60   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch1_kit as C  # noqa: E402

# 7 colours, ink included, every channel on the Mega Drive's 8 levels: the user's own muted tan-brown in five steps
# (sampled from Lemure East.png and snapped to the 8 levels), and the hollows' depths.
PAL = {
    "#": 0x000000,
    "H": 0xCCAA88,  # flesh, the lit caps
    "L": 0xAA8866,  # flesh, lit
    "M": 0x886644,  # flesh
    "m": 0x664444,  # flesh, shade
    "D": 0x442222,  # the seams and folds
    "X": 0x220000,  # the eye hollows' and the mouth's depths
}
BASE_FRAMES = {"idle": (C.ENEMIES + "mud-man", 0), "attack": (C.ENEMIES + "mud-man", 4)}

# ---------------------------------------------------------------- the face, drawn by hand (idle; the attack's below)
# Three-quarter right: the near eye left of the face's centre line slants "/" (its inner corner raised, the outer
# drooping, a tear-streak of shade running down from it), the far eye at the edge slants the other way; the frown is
# a dark crescent whose horns hang down, and the jowl sags below it in two folds.
FACE = """
......LLLLLL.......
....LLLHHHHLLL.....
...LLHHHHHHHLLL....
..LLLHHHHHLLLLLL...
..LLLLLLLLLLLLLLL..
.LLLLLLLLLLmDLLLLL.
.LLLLLLLD###LL##LL.
.LLLLL##XXX#Lm#X#L.
.LLL#XXXXXX#Lm#XX#.
.LL#XXXXXX#DLLm#X#.
.L#XXXXXX#DLLLLm##.
.L#XXXX#DLLLLLLmLL.
..L###DLLLLLLLLmLL.
..LmLLLLLLLLLLLmLL.
..LmLLLLL####LLmLL.
..LmLLL##XXXX##LLL.
..LLLL#XXXXXXXX#LL.
..LLL#XXXXXXXXXX#L.
..LL#XXX#LLL#XXX#L.
..L#XX#mLLLLm#XX#L.
..L##LmLLLLLLm##LL.
...LLLLLLLLLLLLLLL.
....DLLLLLLLLLDLL..
.....DDLLLLLDDLL...
.......DDDDD.L.....
"""
FACE_AT = (60, 19)

# The near hand, hanging: the back of the hand to us, knuckles lit, four thick fingers hanging and parted and a thumb
# turned forward, the tips hooked into claws. Its own layer, so its ink ring parts it from the belly behind it.
NEAR_HAND = """
....LLLLLLLLLL.....
..LLLLHHLLLLLLLL...
.LLLHHLLLLHHLLLLL..
LLLLLLLLLLLLLLLLLL.
LHHLLHHLLHHLLHHLLLm
LLLmLLLmLLLmLLLmLLm
LLL.LLL.LLL.LLL.LLm
LLm.LLm.LLm.LLm.LLm
LLm.LLm.LLm.LLm.LLm
LLm.LLm.LLm.LLm..Lm
LLm.LLm.LLm.LLm..m#
.Lm.LLm.LLm.Lm.....
.m#..m#..m#.m#.....
..#...#...#..#.....
"""
# The far hand, reaching forward: a shade darker so it sits back, three fingers and a thumb hooked down like claws.
FAR_HAND = """
MMMMMMMM........
MLLLLLLMMM......
MLLHHLLLLMM.....
MMLLLLLLLLLM....
MMMLLLLLLLLLM...
.MMLLmLLLmLLLm..
..MLm.MLm.MLm.M.
..MLm.MLm.MLm.Mm
..MLm.MLm.MLm.m#
..Mm#.Mm#.Mm#...
...#...#...#....
"""


# ---------------------------------------------------------------- idle (stance: mud man 0, heaped low)
# The silhouette's points chosen by hand from the East view: the dome of the head, a notch where it meets the hump
# of the shoulder, the back bulging as it sags, the base pooling out in lobes and drips.
IDLE_PTS = [(48, 22), (51, 18), (56, 14), (62, 12), (68, 12), (73, 14), (77, 18), (79, 23), (79, 29), (78, 32),
            (79, 36), (78, 41), (75, 45), (72, 47), (71, 52), (70, 58), (71, 64), (73, 70), (76, 75), (79, 79),
            (82, 83), (83, 86), (80, 89), (75, 90), (70, 91), (64, 90), (60, 91), (54, 90), (48, 91), (42, 90),
            (36, 91), (30, 90), (25, 89), (21, 87), (17, 88), (13, 86), (14, 82), (18, 80), (19, 76), (19, 70),
            (20, 64), (21, 58), (23, 52), (26, 47), (28, 42), (29, 37), (31, 32), (35, 28), (40, 26), (45, 25)]
# Light from above and the front (hand-placed shapes): the dome and the hump lit, the back, the underside of the
# jaw, the shadow the hand casts on the belly and the pooled base in shade.
IDLE_LIT = [[(49, 22), (53, 16), (60, 13), (68, 13), (74, 16), (76, 20), (70, 22), (62, 22), (55, 25), (50, 27)],
            [(33, 31), (36, 28), (41, 26), (46, 27), (44, 30), (38, 32), (34, 35)],
            [(52, 31), (58, 30), (60, 34), (58, 42), (54, 46), (52, 40)]]
IDLE_CAP = [[(58, 16), (62, 14), (68, 14), (71, 16), (66, 17), (60, 18)], [(38, 28), (42, 27), (44, 28), (40, 29)]]
IDLE_SHADE = [[(20, 64), (21, 58), (23, 52), (26, 47), (28, 42), (29, 37), (31, 33), (32, 37), (30, 44), (27, 52),
               (26, 60), (26, 70), (25, 78), (21, 86), (17, 87), (13, 85), (14, 82), (18, 80), (19, 76), (19, 70)],
              [(60, 45), (72, 47), (71, 52), (70, 58), (71, 64), (67, 62), (64, 55)],
              [(38, 62), (47, 62), (56, 62), (53, 65), (44, 66), (40, 65)],
              [(22, 86), (32, 87), (44, 88), (56, 88), (68, 87), (80, 87), (80, 89), (75, 90), (70, 91), (64, 90),
               (60, 91), (54, 90), (48, 91), (42, 90), (36, 91), (30, 90), (25, 89)]]
# Sagging lumps, placed one by one (x, y, half-width, half-height, lit): few, flat and uneven, seamed in shade
IDLE_LUMPS = [
    (41, 38, 5, 3, True), (31, 50, 3, 3, False), (60, 50, 3, 3, True), (30, 63, 4, 3, False), (63, 68, 5, 3, True),
    (37, 71, 6, 3, True), (53, 73, 5, 2, True), (24, 76, 3, 3, False), (70, 79, 4, 3, True), (44, 80, 6, 3, True),
    (31, 82, 5, 2, True), (59, 82, 5, 3, True),
]
# Drooping folds, drawn by hand as sagging lines (each a list of points), and the drips running down the skirt
IDLE_FOLDS = [[(27, 56), (31, 58), (35, 58)], [(45, 67), (51, 69), (57, 68)], [(56, 58), (62, 60), (67, 59)],
              [(29, 76), (36, 78), (42, 77)], [(52, 77), (58, 79), (66, 78)], [(46, 85), (54, 86), (60, 85)],
              [(24, 70), (27, 71)]]
IDLE_DRIPS = [(34, 74, 79), (50, 83, 87), (66, 72, 76), (40, 84, 88), (74, 83, 86)]

NEAR_ARM_IDLE = [(33, 33), (37, 29), (43, 28), (48, 32), (51, 38), (52, 44), (55, 50), (42, 51), (40, 46), (37, 41),
                 (34, 37)]
NEAR_ARM_LIT = [(35, 32), (38, 29), (43, 29), (47, 32), (49, 37), (46, 36), (42, 33), (38, 33)]
NEAR_ARM_SHADE = [(34, 37), (38, 38), (42, 44), (45, 50), (42, 51), (40, 46), (37, 41)]
NEAR_ARM_LUMPS = [(44, 38, 3, 2), (48, 44, 3, 2)]
FAR_ARM_IDLE = [(66, 44), (73, 43), (79, 46), (83, 50), (86, 53), (84, 57), (78, 56), (73, 55), (69, 53)]


def polyline(g, pts, k, where=None):
    for a, b in zip(pts, pts[1:]):
        B.line(g, a[0], a[1], b[0], b[1], k, where)


def body(pts, lit, cap, shade, lumps, folds, drips, face, face_at):
    """The mound: its outline's points chosen by hand, filled flat; the lit and shaded masses as hand-placed
    shapes; the lumps, the folds and the drips placed one by one; then the face."""
    g = B.new()
    flesh = B.poly_pts(pts)
    B.fill(g, flesh, "M")
    for p in lit:
        B.fill(g, B.poly_pts(p) & flesh, "L")
    for p in cap:
        B.fill(g, B.poly_pts(p) & flesh, "H")
    for p in shade:
        B.fill(g, B.poly_pts(p) & flesh, "m")
    for cx, cy, rx, ry, up in lumps:
        base, top = ("M", "L") if up else ("m", "M")
        C.lump(g, cx, cy, rx, ry, base, top, "m" if up else "D", where=("M", "L", "H", "m", "D"))
    for f in folds:
        polyline(g, f, "D", where=("M", "L", "m"))
    for x, y0, y1 in drips:
        B.line(g, x, y0, x, y1, "m", where=("M", "L"))
        B.line(g, x + 1, y0, x + 1, y1 - 1, "L", where=("M",))
    C.patch(g, face_at[0], face_at[1], face)
    return g


def arm(pts, lumps, tone="M", top="L", lit=None, shade=None):
    """An arm: its outline's points chosen by hand, filled flat; its lit top and shaded underside as hand-placed
    shapes; a lump or two placed by hand."""
    a = B.new()
    B.fill(a, B.poly_pts(pts), tone)
    if lit:
        B.fill(a, B.poly_pts(lit), top, ("M",))
    if shade:
        B.fill(a, B.poly_pts(shade), "m", ("M", "L"))
    for cx, cy, rx, ry in lumps:
        C.lump(a, cx, cy, rx, ry, top, "H", "m", where=("L", "M", "H", "m"))
    return a


def inked(g, part, y_from):
    """Lay an arm over the body with its ink ring only from y_from down: the arm grows out of the shoulder's flesh
    without a seam, and is parted from the body by a line of ink below it."""
    ring = B.outline(B.copy(part))
    for y in range(y_from, B.N):
        for x in range(B.N):
            if ring[y][x] == "#" and part[y][x] == ".":
                g[y][x] = "#"
    return B.layer(g, part, ring=False)


def idle():
    far = arm(FAR_ARM_IDLE, [(75, 49, 3, 2)], "M", "L", shade=[(69, 52), (76, 53), (83, 57), (78, 57), (73, 55)])
    C.patch(far, 76, 50, FAR_HAND)
    g = B.layer(B.new(), far)
    B.layer(g, body(IDLE_PTS, IDLE_LIT, IDLE_CAP, IDLE_SHADE, IDLE_LUMPS, IDLE_FOLDS, IDLE_DRIPS, FACE, FACE_AT),
            ring=False)
    near = arm(NEAR_ARM_IDLE, NEAR_ARM_LUMPS, lit=NEAR_ARM_LIT, shade=NEAR_ARM_SHADE)
    inked(g, near, 35)
    hand = C.patch(B.new(), 37, 47, NEAR_HAND)
    B.layer(g, hand)
    B.outline(g)
    B.shadow(g, 89, [(8, 88), (10, 86), (12, 84)])
    return g


# ---------------------------------------------------------------- attack (stance: mud man 4, lunging forward)
# The whole mass lurches toward the heroes: the head drops forward, the frown falls open in a moan (its horns still
# hanging), the near arm swings across the chest and both hands reach out, fingers spread; the base stays put and
# the back stretches.
FACE_ATTACK = FACE.strip("\n").split("\n")[:14] + """
..LmLLL##XXXX##LLL.
..LLLL#XXXXXXXX#LL.
..LLL#XXXXXXXXXX#L.
..LL#XXXXXXXXXXXX#.
..L#XXXXXXXXXXXXX#.
..L#XXX##LLL##XXX#.
..L#XX#LLLLL#XX#L..
...##LmLLLLLm##L...
....DLLLLLLLLLDL...
.....DDDLLLDDD.....
""".strip("\n").split("\n")
FACE_ATTACK = "\n".join(FACE_ATTACK)
FACE_ATTACK_AT = (64, 22)

# The near hand thrust forward, open: the palm toward us and four fingers splayed toward the heroes in a fan (the
# first raised, the last hooked down), each tip a claw. Its own layer, so its ink ring parts the fingers.
NEAR_HAND_ATTACK = """
................LL#..
...............LLm#..
...LLLLL.....LLLm....
.LLLHHLLL..LLLLm.....
LLLHHLLLLLLLLmm......
LLHLLLLLLLLmm........
LLLLLLLLLLLLLLLLLLLL#
LLLHHLLLLLmmmmmmmmmm#
LLLLLLLLLL...........
LLLLLLLLLLLLLLLLLm...
mLLLLLLLLmmmmmLLLLm#.
mLHLLLLLm......mmm#..
.mLLLLLLLL...........
.mmLLLLLLLLLm........
..mmmLLLmmLLLLm......
....mmmm...mmLLm#....
............mm#......
"""
# The far hand reaching low beneath it, a shade darker so it sits back, three fingers spread forward.
FAR_HAND_ATTACK = """
MMMMMM..........
MLLLLMMMMMMMm#..
MLLHLLLLLLLLm#..
MLLLLMm.........
MMLLLMMMMMMMMMm#
MMLLLLLLLLLLLLm#
.MLLLMm.........
.MMLLMMMMMMMm#..
..MMLLLLLLLLm#..
...MMMmm........
....mm..........
"""
ATTACK_PTS = [(50, 27), (54, 22), (59, 18), (65, 15), (71, 15), (76, 17), (80, 21), (83, 26), (83, 32), (82, 35),
              (83, 39), (82, 44), (79, 48), (76, 51), (75, 56), (75, 62), (76, 68), (78, 73), (81, 78), (83, 82),
              (84, 86), (81, 89), (75, 90), (70, 91), (64, 90), (60, 91), (54, 90), (48, 91), (42, 90), (36, 91),
              (30, 90), (25, 89), (21, 87), (17, 88), (13, 86), (14, 82), (18, 80), (19, 76), (20, 70), (22, 63),
              (25, 56), (28, 50), (31, 44), (34, 38), (37, 33), (41, 29), (46, 28)]


def lean(x, y):
    """The lurch, applied to the idle's own hand-placed points: the head forward and down most, the belly less,
    the pooled base not at all."""
    if y < 48:
        return x + 4, y + 3
    if y < 72:
        return x + 2, y + 1
    return x, y


def leaned(shapes):
    return [[lean(x, y) for x, y in p] for p in shapes]


ATTACK_LIT = leaned(IDLE_LIT)
ATTACK_CAP = leaned(IDLE_CAP)
ATTACK_SHADE = leaned(IDLE_SHADE)
ATTACK_LUMPS = [lean(x, y) + (rx, ry, up) for x, y, rx, ry, up in IDLE_LUMPS]
ATTACK_FOLDS = leaned(IDLE_FOLDS)
ATTACK_DRIPS = [(lean(x, y0)[0], lean(x, y0)[1], lean(x, y1)[1]) for x, y0, y1 in IDLE_DRIPS]

NEAR_ARM_ATTACK = [(35, 34), (40, 30), (47, 30), (53, 34), (59, 40), (65, 44), (72, 47), (74, 48), (74, 62),
                   (68, 60), (60, 56), (52, 52), (45, 47), (40, 42)]
NEAR_ARM_ATTACK_LIT = [(37, 33), (41, 31), (46, 31), (51, 35), (57, 41), (64, 46), (72, 49), (64, 48), (56, 44),
                       (50, 39), (44, 35), (40, 35)]
NEAR_ARM_ATTACK_SHADE = [(45, 46), (52, 49), (60, 53), (68, 56), (74, 58), (74, 60), (68, 58), (60, 55), (52, 51)]
NEAR_ARM_ATTACK_LUMPS = [(47, 38, 4, 2), (58, 46, 4, 2), (67, 51, 3, 2)]
FAR_ARM_ATTACK = [(72, 62), (80, 61), (84, 64), (84, 70), (78, 72), (73, 70)]


def attack():
    far = arm(FAR_ARM_ATTACK, [], "M", "L")
    C.patch(far, 79, 63, FAR_HAND_ATTACK)
    g = B.layer(B.new(), far)
    B.layer(g, body(ATTACK_PTS, ATTACK_LIT, ATTACK_CAP, ATTACK_SHADE, ATTACK_LUMPS, ATTACK_FOLDS, ATTACK_DRIPS,
                    FACE_ATTACK, FACE_ATTACK_AT), ring=False)
    near = arm(NEAR_ARM_ATTACK, NEAR_ARM_ATTACK_LUMPS, lit=NEAR_ARM_ATTACK_LIT, shade=NEAR_ARM_ATTACK_SHADE)
    inked(g, near, 38)
    hand = C.patch(B.new(), 72, 45, NEAR_HAND_ATTACK)
    B.layer(g, hand)
    B.outline(g)
    B.shadow(g, 89, [(8, 88), (10, 86), (12, 84)])
    return g


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    C.run("lemure", frames, PAL)
