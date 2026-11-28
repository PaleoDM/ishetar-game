"""The crossbow ogre's attack-scene sprite (96x96), Q-30: the user's own design (Art Assets/Monster Sprites/Ogre
Crossbow *.png, the three-quarter East view) drawn by hand on the club ogre's body (ch1_ogre_club.py: the head, the
torso with its strap and belt, the kilt, the legs and the leather pad), as its map sprite is. Shining Force II's
cyclops (enemies/cyclops.png, battle frames 0 and 3) gives only the scale and the stance. Facing right; the export
mirrors it.

The same olive hulk, with a steel pauldron on its left shoulder and two bolt pouches on its belt. At idle it holds
a heavy crossbow across its belly in both hands, the steel prod at the front; in the attack it brings the
crossbow up under its jaw, both fists on it, and looses, the string snapped forward and the bolt flying.

    python3 -I ch1_ogre_crossbow.py                    # writes out/ch1-ogre-crossbow-battle.png (idle, attack)
    python3 -I ch1_ogre_crossbow.py idle 30 30 95 70   # ruled ASCII of a box of one frame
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

PAL = O.PAL  # the club ogre's 12 colours: the steel is its iron, the white its glints
BASE_FRAMES = {"idle": (C.ENEMIES + "cyclops", 0), "attack": (C.ENEMIES + "cyclops", 3)}
part, arm = O.part, O.arm

# The steel pauldron on the far (left) shoulder, its plates lit along the top and riveted
PAULDRON = [(64, 33), (72, 31), (79, 34), (80, 40), (76, 44), (68, 43), (64, 39)]
PAULDRON_SHAPES = [("W", [(66, 33), (72, 32), (77, 34), (71, 35), (66, 36)]),
                   ("g", [(64, 39), (68, 41), (76, 42), (80, 40), (76, 44), (68, 43)])]
PAULDRON_LINES = [("g", [(65, 37), (72, 37), (79, 38)]), ("#", [(74, 35), (74, 35)]), ("#", [(68, 40), (68, 40)])]
# Two bolt pouches hanging from the belt, the fletchings showing over their flaps
POUCH = """
.W.W.
WtWtW
uTTTu
utttu
utttu
uuuuu
"""
POUCHES_AT = [(33, 58), (62, 57)]

# ---------------------------------------------------------------- idle: the crossbow across the belly
NEAR_ARM = [(23, 38), (38, 38), (40, 45), (44, 50), (50, 53), (50, 60), (42, 61), (32, 58), (24, 52), (21, 44)]
NEAR_ARM_SHAPES = [("S", [(30, 39), (38, 39), (40, 45), (44, 50), (49, 54), (42, 53), (36, 48), (32, 43)]),
                   ("k", [(21, 44), (24, 47), (32, 55), (42, 59), (50, 59), (50, 60), (42, 61), (32, 58), (24, 52)])]
NEAR_ARM_LUMPS = [(33, 46, 5, 4)]
NEAR_BAND = [(40, 52), (45, 53), (44, 60), (39, 59)]
NEAR_FIST_AT = (44, 51)
FAR_ARM = [(62, 45), (70, 45), (74, 51), (74, 57), (66, 57), (63, 51)]
FAR_BAND = [(63, 50), (73, 50), (73, 53), (63, 53)]
FAR_FIST_AT = (66, 52)
STOCK = [(36, 50), (80, 47), (84, 49), (80, 52), (48, 56), (36, 58)]
STOCK_SHAPES = [("T", [(36, 50), (80, 47), (82, 48), (48, 52), (36, 53)]), ("u", [(36, 57), (48, 55), (80, 51),
                                                                                 (80, 52), (48, 56), (36, 58)])]
STOCK_LINES = [("U", [(44, 51), (44, 57)]), ("g", [(60, 50), (70, 49)])]
PROD = [(77, 38), (80, 39), (83, 46), (83, 53), (80, 61), (77, 62), (80, 55), (80, 45)]
PROD_SHAPES = [("W", [(77, 38), (80, 39), (82, 44), (80, 45)]), ("g", [(80, 55), (83, 53), (80, 61), (77, 62)])]
STRING = [(78, 39), (63, 50), (78, 61)]


def crossbow(stock, stock_shapes, stock_lines, prod, prod_shapes, string=None, bolt=None):
    """The heavy crossbow: the wooden stock (its outline chosen by hand, lit along its top, the trigger guard and
    the bolt groove drawn by hand), the steel prod at the front (a hand-placed arc), the string a drawn line."""
    g = B.new()
    if string:
        polyline(g, string, "#")
    over(g, part(stock, "t", stock_shapes, stock_lines))
    over(g, part(prod, "G", prod_shapes))
    if bolt:
        b = B.new()
        polyline(b, bolt[:-1], "T")
        polyline(b, bolt[-2:], "W")
        over(g, b)
    return g


def body(g, head_o=(0, 0)):
    """The club ogre's body, back to front: the legs, the kilt, the torso with its strap and belt and the two bolt
    pouches, the steel pauldron, the head."""
    O.legs(g)
    over(g, O.kilt())
    t = O.torso()
    for x, y in POUCHES_AT:
        C.patch(t, x, y, POUCH)
    over(g, t)
    over(g, part(PAULDRON, "G", PAULDRON_SHAPES, PAULDRON_LINES))
    over(g, O.head(head_o))
    return g


def idle():
    g = body(B.new())
    over(g, arm(FAR_ARM, [("S", [(62, 45), (70, 45), (72, 48), (64, 48)])], FAR_BAND, O.FAR_FIST, FAR_FIST_AT))
    over(g, crossbow(STOCK, STOCK_SHAPES, STOCK_LINES, PROD, PROD_SHAPES, STRING))
    na = arm(NEAR_ARM, NEAR_ARM_SHAPES, NEAR_BAND, O.FAR_FIST, NEAR_FIST_AT)
    O.lumps(na, NEAR_ARM_LUMPS)
    over(g, na)
    over(g, O.near_pad())
    return O.finish(g, [(24, 72), (21, 75), (24, 72)])


# ---------------------------------------------------------------- attack: up under the jaw, loosing
HEAD_A = (2, 2)
NEAR_ARM_A = [(23, 38), (38, 37), (44, 40), (52, 41), (52, 48), (44, 50), (34, 50), (24, 48), (21, 44)]
NEAR_ARM_A_SHAPES = [("S", [(30, 38), (38, 38), (44, 41), (51, 42), (44, 44), (34, 43)]),
                     ("k", [(21, 44), (26, 46), (34, 48), (44, 48), (52, 47), (52, 48), (44, 50), (34, 50),
                            (24, 48)])]
NEAR_ARM_A_LUMPS = [(33, 43, 5, 3)]
NEAR_BAND_A = [(43, 40), (47, 40), (47, 49), (43, 49)]
NEAR_FIST_A_AT = (46, 39)
FAR_ARM_A = [(62, 42), (70, 41), (76, 43), (76, 49), (68, 49), (63, 46)]
FAR_BAND_A = [(64, 42), (68, 42), (68, 49), (64, 49)]
FAR_FIST_A_AT = (69, 41)
STOCK_A = [(36, 40), (84, 37), (88, 39), (84, 42), (48, 46), (36, 48)]
STOCK_A_SHAPES = [("T", [(36, 40), (84, 37), (86, 38), (48, 42), (36, 43)]),
                  ("u", [(36, 47), (48, 45), (84, 41), (84, 42), (48, 46), (36, 48)])]
STOCK_A_LINES = [("U", [(44, 41), (44, 47)]), ("g", [(64, 40), (74, 39)])]
PROD_A = [(81, 27), (84, 28), (87, 35), (87, 43), (84, 50), (81, 51), (84, 44), (84, 34)]
PROD_A_SHAPES = [("W", [(81, 27), (84, 28), (86, 33), (84, 34)]), ("g", [(84, 44), (87, 43), (84, 50), (81, 51)])]
STRING_A = [(82, 28), (85, 39), (82, 50)]   # snapped forward against the prod
BOLT_A = [(86, 38), (91, 38), (94, 38)]


def attack():
    g = body(B.new(), HEAD_A)
    over(g, arm(FAR_ARM_A, [("S", [(62, 42), (70, 41), (76, 43), (68, 44)])], FAR_BAND_A, O.FAR_FIST,
                FAR_FIST_A_AT))
    over(g, crossbow(STOCK_A, STOCK_A_SHAPES, STOCK_A_LINES, PROD_A, PROD_A_SHAPES, STRING_A, BOLT_A))
    na = arm(NEAR_ARM_A, NEAR_ARM_A_SHAPES, NEAR_BAND_A, O.FAR_FIST, NEAR_FIST_A_AT)
    O.lumps(na, NEAR_ARM_A_LUMPS)
    over(g, na)
    over(g, O.near_pad())
    return O.finish(g, [(24, 72), (21, 75), (24, 72)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    C.run("ogre-crossbow", frames, PAL)
