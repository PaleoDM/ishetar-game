"""The ogre mage's attack-scene sprite (96x96), Q-30: the user's own design (Art Assets/Monster Sprites/Ogre Mage
*.png, the three-quarter East view) drawn by hand on the club ogre's body (ch1_ogre_club.py: the head, the torso and
belt, the legs and the leather pad), as its map sprite is. Shining Force II's cyclops (enemies/cyclops.png, battle
frames 0 and 3) gives only the scale and the stance. Facing right; the export mirrors it.

The same hulk, its skin a cold blue-grey: a leather jerkin banded across the chest over a dark scarf, a necklace of
fangs with a gold amulet, a long ragged robe to the ankles over the belt, and in its left fist a tall staff whose
gold claw holds a glowing blue orb. At idle the staff stands planted at its side; in the attack (a cast) it lifts
the staff high, the orb flaring, and thrusts its near hand out open toward the heroes.

    python3 -I ch1_ogre_mage.py                    # writes out/ch1-ogre-mage-battle.png (idle, attack)
    python3 -I ch1_ogre_mage.py idle 50 0 95 40    # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch1_kit as C  # noqa: E402
import ch1_ogre_club as O  # noqa: E402
from ch1_imp import over, polyline  # noqa: E402

# 14 colours, ink included, on the Mega Drive's 8 levels: the club ogre's keys with the user's blue-grey skin in
# place of the olive, its leather darkened to the robe's grey-browns, and the orb's blue and the claw's gold added.
PAL = dict(O.PAL)
PAL.update({
    "S": 0xAACCCC,  # skin, lit
    "K": 0x88AAAA,  # skin, the user's blue-grey
    "k": 0x668888,  # skin, shade
    "j": 0x224444,  # skin, deep
    "T": 0x886644,  # leather and robe, lit
    "t": 0x664444,  # leather and robe
    "u": 0x442222,  # leather and robe, shade
    "U": 0x222222,  # the robe's deepest folds
    "O": 0x88CCEE,  # the orb
    "A": 0xCCAA44,  # the gold
})
BASE_FRAMES = {"idle": (C.ENEMIES + "cyclops", 0), "attack": (C.ENEMIES + "cyclops", 3)}
part, arm = O.part, O.arm

JERKIN = [(36, 31), (50, 31), (62, 33), (70, 36), (72, 41), (71, 47), (69, 53), (66, 56), (40, 57), (33, 52), (31, 42)]
JERKIN_SHAPES = [("T", [(40, 31), (50, 32), (62, 34), (69, 37), (70, 40), (62, 39), (50, 36), (40, 35)]),
                 ("u", [(56, 52), (69, 50), (69, 53), (66, 56), (40, 57)])]
JERKIN_LINES = [("U", [(34, 41), (50, 42), (71, 44)]), ("U", [(33, 47), (50, 48), (70, 50)]),
                ("T", [(34, 43), (50, 44), (71, 46)]), ("T", [(35, 49), (50, 50), (69, 52)])]
SCARF = [(48, 30), (60, 31), (68, 34), (67, 38), (58, 37), (49, 35)]
NECKLACE = """
W.......W
.W.....W.
..W.A.W..
....AA...
....A....
"""
NECKLACE_AT = (57, 37)
ROBE = [(29, 59), (67, 58), (70, 66), (72, 76), (74, 86), (68, 87), (63, 85), (57, 87), (51, 85), (45, 87), (39, 85),
        (33, 87), (28, 80), (28, 68)]
ROBE_SHAPES = [("T", [(29, 59), (67, 58), (68, 61), (29, 62)]),
               ("u", [(28, 68), (32, 70), (34, 87), (33, 87), (28, 80)]),
               ("u", [(62, 62), (70, 66), (72, 76), (74, 86), (68, 87), (66, 75)])]
ROBE_LINES = [("U", [(36, 62), (34, 74), (35, 86)]), ("U", [(44, 62), (43, 76), (45, 86)]),
              ("U", [(53, 61), (52, 75), (51, 85)]), ("U", [(61, 61), (61, 76), (63, 85)]),
              ("T", [(37, 63), (36, 74)]), ("T", [(45, 63), (44, 75)]), ("T", [(54, 62), (53, 74)]),
              ("T", [(62, 62), (62, 74)])]
FOOT = """
.kKKKKKKk...
kKSSSSSKKkk.
kkKkKkKkKkKk
.W.W.W.W.W..
"""
FEET_AT = [(35, 86), (55, 86)]

STAFF_TOP = """
...A.A.A...
..A.OOO.A..
.A.OOWOO.A.
.AOOWOOOOA.
.AOOOOOOOA.
..AOOOOOA..
...AAAAA...
....AtA....
.....t.....
"""


def staff(x, y0, y1, glow=False):
    """The staff, drawn by hand: a 2 px shaft of wood lit on one edge, the gold claw at its head holding the orb
    (a hand-typed patch), and, when it flares, short rays of light placed one by one."""
    g = B.new()
    B.line(g, x, y0 + 8, x, y1, "t")
    B.line(g, x + 1, y0 + 8, x + 1, y1, "u")
    B.line(g, x, y0 + 10, x, y1 - 2, "T")
    for yy in range(y0 + 22, y1, 12):
        g[yy][x], g[yy][x + 1] = "U", "U"
    C.patch(g, x - 5, y0, STAFF_TOP)
    if glow:
        for a, b in [((x, y0 - 2), (x, y0 - 4)), ((x - 7, y0 + 3), (x - 10, y0 + 2)), ((x + 7, y0 + 3), (x + 10, y0 + 2)),
                     ((x - 6, y0 - 1), (x - 8, y0 - 3)), ((x + 6, y0 - 1), (x + 8, y0 - 3))]:
            ray = B.new()
            B.line(ray, a[0], a[1], b[0], b[1], "W")
            over(g, ray)
    return g


def body(g, head_o=(0, 0)):
    """The club ogre's body in the mage's dress: the feet under the robe, the robe, the torso and its belt under
    the banded jerkin, the scarf and the necklace, the head."""
    for x, y in FEET_AT:
        f = C.patch(B.new(), x, y, FOOT)
        over(g, f)
    over(g, part(ROBE, "t", ROBE_SHAPES, ROBE_LINES))
    t = O.torso(strap=False)
    over(t, part(JERKIN, "t", JERKIN_SHAPES, JERKIN_LINES))
    over(t, part(SCARF, "u", [("t", [(48, 30), (60, 31), (68, 34), (59, 33), (49, 32)])]))
    C.patch(t, NECKLACE_AT[0], NECKLACE_AT[1], NECKLACE)
    over(g, t)
    over(g, O.head(head_o))
    return g


FAR_ARM = [(64, 44), (72, 42), (78, 44), (78, 50), (70, 52), (65, 50)]
FAR_BAND = [(66, 43), (71, 42), (72, 51), (67, 51)]
FAR_FIST_AT = (74, 42)


def idle():
    g = body(B.new())
    over(g, staff(80, 6, 88))
    over(g, arm(FAR_ARM, [("S", [(64, 44), (72, 42), (78, 44), (70, 46)])], FAR_BAND, O.FAR_FIST, FAR_FIST_AT))
    na = arm(O.NEAR_ARM, O.NEAR_ARM_SHAPES, O.NEAR_BAND, O.NEAR_FIST, O.NEAR_FIST_AT)
    O.lumps(na, O.NEAR_ARM_LUMPS)
    over(g, na)
    over(g, O.near_pad())
    return O.finish(g, [(26, 72), (23, 75), (26, 72)])


# ---------------------------------------------------------------- attack (a cast)
NEAR_ARM_A = [(23, 38), (38, 37), (48, 42), (60, 45), (68, 46), (68, 52), (58, 53), (46, 51), (34, 49), (24, 48),
              (21, 44)]
NEAR_ARM_A_SHAPES = [("S", [(30, 38), (38, 38), (48, 43), (60, 46), (67, 47), (58, 48), (46, 46), (34, 43)]),
                     ("k", [(21, 44), (26, 46), (34, 47), (46, 49), (58, 51), (68, 51), (68, 52), (58, 53), (46, 51),
                            (34, 49), (24, 48)])]
NEAR_ARM_A_LUMPS = [(33, 43, 5, 3), (52, 48, 5, 3)]
NEAR_BAND_A = [(60, 45), (64, 45), (64, 53), (60, 53)]
# The near hand thrust out open, the palm toward the heroes and the fingers spread
OPEN_HAND = """
...kKKk....
..kKSSKk.k.
.kKSSSSKkKk
kKSSSSSSKKk
kKSSSSSKKk.
kKKSSSKKkKk
.kKKKKKkkKk
..kkkkkk.k.
"""
OPEN_HAND_AT = (66, 44)
FAR_ARM_A = [(64, 40), (72, 36), (79, 34), (80, 40), (72, 44), (66, 46)]
FAR_BAND_A = [(68, 37), (72, 36), (73, 44), (69, 45)]
FAR_FIST_A_AT = (76, 31)


def attack():
    g = body(B.new(), (2, 1))
    over(g, staff(82, 4, 80, glow=True))
    over(g, arm(FAR_ARM_A, [("S", [(64, 40), (72, 36), (79, 34), (72, 39)])], FAR_BAND_A, O.FAR_FIST, FAR_FIST_A_AT))
    na = arm(NEAR_ARM_A, NEAR_ARM_A_SHAPES, NEAR_BAND_A, OPEN_HAND, OPEN_HAND_AT)
    O.lumps(na, NEAR_ARM_A_LUMPS)
    over(g, na)
    over(g, O.near_pad())
    return O.finish(g, [(26, 72), (23, 75), (26, 72)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    C.run("ogre-mage", frames, PAL)
