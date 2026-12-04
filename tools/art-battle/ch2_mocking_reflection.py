"""The mocking reflection's attack-scene sprite (96x96), first draft (D-368; approved by default, D-379): the
Helm-Faced Pool's trickster spirits, casting Fear and Arcane Bolt. Drawn from its approved map sprite
(tools/art-map/mon_mocking_reflection.py): a reflection come loose from the water, a figure of silvered water in the
Pool's own water tones, a splash for hair, a sly face (slanted brows, eyes slid aside, a wide grin), one hand on its
hip and the other wagging a finger; below the waist a twisting column of water over a ripple ring. Shining Force
II's witch (enemies/witch.png, battle frames 0 and 1) gives only the scale and the stance: standing at idle, both
arms flung up to cast in the attack. Facing right, as SF2's enemies stand; the export mirrors it. Method: ch2_kit.py.

    python3 -I ch2_mocking_reflection.py                    # writes out/ch2-mocking-reflection-battle.png
    python3 -I ch2_mocking_reflection.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch2_kit as K  # noqa: E402
from ch2_kit import over, part, stroke, patch  # noqa: E402

# 7 colours, ink included, on the Mega Drive's 8 levels: the map sprite's water ramp (the Pool's own, lifted a step)
# snapped to the 8 levels, a pale sheen between it and the glint, and the glint.
PAL = {
    "#": 0x000000,
    "X": 0xEEEEEE,  # the glint: the mirror's sheen, the grin, the eyes
    "Z": 0xCCEEEE,  # the sheen
    "H": 0xAACCCC,  # water, lit
    "h": 0x668888,  # water
    "w": 0x446666,  # water, shade
    "v": 0x224444,  # water, deep: the mouth, the sockets, the column's twist
}
BASE_FRAMES = {"idle": (K.ENEMIES + "witch", 0), "attack": (K.ENEMIES + "witch", 1)}
WATER = ("X", "Z", "H", "h", "w", "v")
NAME = "Mocking Reflection"
NOTE = [
    "D-368: the Helm-Faced Pool's trickster spirits; Fear and Arcane Bolt. From its approved map sprite: a reflection come loose from the water, a figure of",
    "silvered water with a splash for hair and a sly grin, a hand on its hip and a finger wagging, a twisting water column over a ripple ring below the",
    "waist. Idle: the mocking pose. Attack: both arms flung up to cast, laughing, the water flying off it in drops.",
]


def mv(pts, o):
    return [(x + o[0], y + o[1]) for x, y in pts]


def water(pts, lit=(), shade=(), deep=(), sheen=(), o=(0, 0)):
    """A mass of water: flat in the mid tone, its lit, shaded and deep masses placed by hand, and wavy lines of sheen
    drawn by hand across it."""
    return part(mv(pts, o), "h", [("H", mv(p, o)) for p in lit] + [("w", mv(p, o)) for p in shade] +
                [("v", mv(p, o)) for p in deep], [("Z", mv(ln, o)) for ln in sheen])


# ================================================================ the head
HEAD = [(47, 22), (51, 19), (57, 19), (61, 22), (63, 28), (62, 34), (58, 38), (52, 38), (48, 35), (46, 29)]
# the hair: a wave breaking back off the crown, its crest curling over behind the head, a lock flicked forward
SPLASH = [(46, 27), (42, 22), (38, 17), (39, 12), (43, 9), (49, 8), (55, 10), (59, 14), (62, 13), (63, 18), (64, 24),
          (59, 21), (55, 17), (50, 16), (45, 17), (44, 20), (48, 22)]
SPLASH_SHAPES = [[(39, 12), (43, 9), (49, 8), (55, 10), (52, 12), (46, 12), (41, 15)],
                 [(59, 14), (62, 13), (63, 18), (61, 17)]]
SPLASH_DROPS = [(35, 14), (37, 21), (66, 15)]
# The sly face, turned to the heroes: a brow slanted down at the nose, the eyes slid aside toward them, the grin
# wide and lopsided, the teeth a glint
FACE = """
.HHHHHHHHHH.
HHv#HHHHH#vH
HHHv#HHH#vHH
HHvXX#HHvXX#
HHhvvHHHhvvH
HHHHHhHHHHHh
hHHHHhhHHHHh
hHv#XXXXX#vh
hHHv#XXX#vhh
.hHHvvvvvhh.
..hhHHHHhh..
...hhhhhh...
"""
FACE_LAUGH = """
.HHHHHHHHHH.
HHv#HHHHH#vH
HHHv#HHH#vHH
HHvXX#HHvXX#
HHhvvHHHhvvH
HHHHHhHHHHHh
hHv#XXXXX#vh
hHvvvvvvvvvh
hHvvvvvvvvvh
hHHv#XXX#vhh
.hHHvvvvvhh.
..hhhhhhhh..
"""
FACE_AT = (50, 23)


def head(o=(0, 0), face=FACE):
    g = water(SPLASH, SPLASH_SHAPES, [[(38, 17), (42, 22), (46, 27), (44, 20)], [(59, 21), (64, 24), (62, 19)]],
              [[(45, 17), (50, 16), (49, 19), (46, 20)]], [[(42, 14), (47, 11), (53, 12)]], o=o)
    for x, y in SPLASH_DROPS:
        patch(g, x + o[0], y + o[1], "Z\nh")
    over(g, water(HEAD, [[(47, 22), (51, 19), (57, 19), (55, 21), (49, 23)]], [[(62, 30), (62, 34), (58, 38), (60, 33)]], o=o))
    f = B.new()
    patch(f, FACE_AT[0] + o[0], FACE_AT[1] + o[1], face)
    over(g, f)
    return g


# ================================================================ the body and the column
# The torso of a person in silvered water: lit along the shoulders, the sheen in wavy lines across it; below the
# waist a column of water twisting down (diagonal bands of the deep and the sheen) into a ripple ring
TORSO = [(44, 41), (50, 38), (58, 38), (65, 41), (66, 47), (63, 53), (62, 59), (48, 59), (46, 53), (43, 47)]
TORSO_LIT = [[(44, 41), (50, 38), (58, 38), (65, 41), (58, 42), (50, 42)]]
TORSO_SHADE = [[(63, 46), (66, 47), (63, 53), (62, 59), (60, 59), (61, 52)]]
TORSO_SHEEN = [[(46, 46), (50, 45), (54, 47), (58, 46), (62, 47)], [(47, 51), (51, 50), (55, 52), (60, 51)],
               [(48, 56), (52, 55), (56, 57)]]
COLUMN = [(48, 58), (62, 58), (61, 64), (59, 70), (57, 76), (58, 80), (50, 80), (51, 76), (49, 70), (48, 64)]
COLUMN_TWIST = [[(49, 61), (55, 60), (61, 63), (59, 65), (54, 63), (49, 64)], [(49, 69), (54, 67), (59, 69), (58, 71), (54, 70), (50, 72)],
                [(51, 76), (55, 74), (58, 76), (57, 78), (54, 77), (51, 79)]]
COLUMN_SHEEN = [[(50, 66), (55, 64), (60, 66)], [(51, 73), (55, 72), (58, 73)]]
RING = [(38, 82), (45, 79), (54, 78), (64, 79), (71, 82), (65, 85), (54, 86), (44, 85)]
RING_HOLE = [(45, 82), (50, 81), (58, 81), (64, 82), (59, 83), (50, 83)]


def body(o=(0, 0), twist=0):
    g = water(COLUMN, [], [], [mv(p, (twist, 0)) for p in COLUMN_TWIST], COLUMN_SHEEN, o)
    over(g, water(TORSO, TORSO_LIT, TORSO_SHADE, [], TORSO_SHEEN, o))
    return g


def ripples(o=(0, 0), spread=0):
    """The ripple ring the column stands in: a flat ring placed by hand, lit along its far rim, open in the middle."""
    ring = [(x + (-spread if x < 54 else spread if x > 54 else 0), y) for x, y in RING]
    g = water(ring, [[(p[0], p[1]) for p in ring[:5]] + [(64 + spread, 81), (54, 80), (45 - spread, 81)]],
              [[(44 - spread, 85), (54, 86), (65 + spread, 85), (54, 84)]], o=o)
    B.erase(g, B.poly_pts(mv(RING_HOLE, o)))
    return g


# ================================================================ the arms and hands
PALM = """
.HH.
HHHh
HHhh
.hh.
"""
FINGER_UP = """
.Z.
.H.
.H.
HHH
HHh
Hhh
.h.
"""


def arm(shoulder, elbow, hand, hand_at=None, hand_patch=PALM):
    g = stroke([shoulder, elbow], 5, "h", "H", "w")
    over(g, stroke([elbow, hand], 4, "h", "H", "w"))
    if hand_at:
        h = B.new()
        patch(h, hand_at[0], hand_at[1], hand_patch)
        over(g, h)
    return g


DROPS = [((30, 15), "Z\nH\nh"), ((26, 27), "Zh"), ((84, 16), "Z\nH\nh"), ((88, 29), "Zh"), ((40, 12), "Z\nh"),
         ((75, 10), "Z\nh"), ((22, 20), "H"), ((90, 22), "H")]


# ================================================================ idle (stance: witch 0; the mocking pose)
def idle():
    g = B.new()
    over(g, ripples())
    over(g, body())
    # the near hand on its hip, the elbow out
    over(g, arm((45, 42), (37, 49), (45, 56), (44, 54)))
    over(g, head())
    # the far hand up beside its face, a finger wagging at the heroes
    over(g, arm((64, 42), (72, 40), (73, 31), (72, 25), FINGER_UP))
    return K.finish(g, [(42, 66), (40, 68), (44, 64)])


# ================================================================ attack (stance: witch 1; arms flung up, laughing)
def attack():
    g = B.new()
    over(g, ripples(spread=4))
    over(g, body((2, 0), 2))
    over(g, arm((47, 42), (38, 34), (33, 23), (31, 20)))
    over(g, arm((66, 42), (75, 35), (80, 25), (79, 22)))
    over(g, head((2, -1), FACE_LAUGH))
    for (x, y), d in DROPS:
        patch(g, x, y, d)
    return K.finish(g, [(36, 72), (34, 74), (38, 70)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("mocking-reflection", frames, PAL)
