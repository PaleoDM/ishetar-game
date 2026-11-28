"""The elemental warrior's 24x24 map sprite, pass 1 (Chapter 5, the Goldwarren's deep cavern): an original design,
drawn as keyed grids to the map-sprite grammar. "A soldier of flame and slag, called up in the deep to guard what the
mine is hiding." A bulky soldier of black slag plates split by glowing seams, its head a fire with white-hot eyes,
holding a broad blade of coals low at its side (Ember Blade). Provenance: README.md.

    python3 -I mon_elemental_warrior.py            # writes out/mon-elemental-warrior-map.png (SF2 order)
    python3 -I mon_elemental_warrior.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 8 colours, ink included: slag in three greys (lit and shade by the light pass), magma red and orange in the seams,
# the flame's yellow, and white heat for the eyes and the blade's core.
PAL = {
    "#": 0x000000,
    "G": 0xA49890,  # slag, lit
    "d": 0x6C625C,  # slag
    "D": 0x383030,  # slag, shade
    "R": 0xC82818,  # magma, deep
    "O": 0xF87820,  # magma, the flame's body
    "Y": 0xF8D850,  # flame
    "W": 0xFFF8E0,  # white heat: the eyes, the blade's edge (the highlight)
}
ORDER = K.ORDER
SHADOW = {21: (4, 20), 22: (4, 20), 23: (5, 19)}
MATS = [("d", "G", "D")]

# front: a head of fire with white-hot eyes and no face, flame licking up in three tongues; broad slag shoulders and a
# barrel chest split by glowing seams; heavy slag fists; thick legs. The blade (its own layer) hangs from its right
# fist, the viewer's left, angled down and out: Kareth's lieutenant holds his sword upright, this one does not.
FRONT = sym(2,
    "............Y",
    "..........Y.Y",
    "..........YOY",
    ".........YOOO",
    ".........OWOO",
    ".........ROOO",
    "..........RRR",
    ".....dddddddd",
    "....dddd#dOdd",
    "....ddd#ddOdd",
    "....dd#dOdddd",
    "....dd#ddOOdd",
    "....ddd#dddOd",
    "....ddd.#dddd",
    ".......dddOdd",
    ".......dd#ddd",
    ".......ddd#.d",
    ".......dOdd..",
    ".......ddd...",
    "......dddd...",
    "......dddd...")
FRONT = touch(FRONT, {(12, 16): "#", (12, 17): "#", (12, 18): "#"})
FRONT = K.mottle(FRONT, "d", "#", 0.14, 3)  # cracks in the slag
BLADE = rows(14,
    "....dd..................",
    "...OYO..................",
    "..OWYD..................",
    "..OWD...................",
    ".OWYD...................",
    ".OWD....................",
    ".OYD....................",
    "..O.....................")
FRONT_B = K.legs(K.bob(FRONT, 2, 18, -1), 18, [
    ".......dOdd..dddd.......",
    ".......ddd...ddddd......",
    "......dddd....dddd......",
], dy=0)
FRONT_B = touch(FRONT_B, {(12, 16): "#", (11, 17): "#"})
DOWN_A = K.light(stack(FRONT, BLADE), MATS)
DOWN_B = K.light(stack(FRONT_B, G.shift(BLADE, 0, -1)), MATS)

# behind: the fire streams up off the back of its head, the slag back plates with the seams running down its spine,
# the blade at the viewer's right
BACK = sym(2,
    "............Y",
    "..........Y.Y",
    "..........YOY",
    ".........YOOO",
    ".........OOOO",
    ".........ROOR",
    "..........RRR",
    ".....dddddddd",
    "....dddd#dddO",
    "....ddd#ddddO",
    "....dd#ddd#dO",
    "....dd#dd#ddO",
    "....ddd#ddddO",
    "....ddd.#dddd",
    ".......dddd#d",
    ".......dd#ddd",
    ".......ddd#.d",
    ".......dddd..",
    ".......ddd...",
    "......dddd...",
    "......dddd...")
BACK = touch(BACK, {(12, 16): "#", (12, 17): "#", (12, 18): "#"})
BACK = K.mottle(BACK, "d", "#", 0.14, 5)  # cracks in the slag
BBLADE = G.mirror(BLADE)
BACK_B = K.legs(K.bob(BACK, 2, 18, -1), 18, [
    ".......dddd..dddd.......",
    ".......ddd...ddddd......",
    "......dddd....dddd......",
], dy=0)
BACK_B = touch(BACK_B, {(12, 16): "#", (11, 17): "#"})
UP_A = K.light(stack(BACK, BBLADE), MATS)
UP_B = K.light(stack(BACK_B, G.shift(BBLADE, 0, -1)), MATS)

# profile: the fire leaning back off its head with one white-hot eye at the front, the hunched slag shoulder and chest
# with its seams, the near arm its own layer, the blade held forward and down in front of its legs
SIDE = rows(3,
    "..........Y.............",
    "........Y.YY............",
    "........YOYOY...........",
    ".......YOOOOO...........",
    "........OOOWO...........",
    "........ROOOO...........",
    ".........RRR............",
    "......ddddddd...........",
    ".....dddd#dddd..........",
    ".....ddd#ddOddd.........",
    ".....dd#ddddOdd.........",
    ".....ddd#ddOddd.........",
    "......ddd#dddd..........",
    ".......dddOddd..........",
    ".......ddd#dd...........",
    ".......dd..ddd..........",
    "......ddd...ddd.........",
    "......ddd....ddd........",
    ".....dddd....dddd.......",
    ".....dddd....dddd.......")
SIDE = K.mottle(SIDE, "d", "#", 0.14, 7)  # cracks in the slag
ARM = rows(11,
    ".........ddd............",
    ".........dddd...........",
    "..........ddd...........",
    "...........ddd..........",
    "...........dddd.........")
SBLADE = rows(16,
    "...............OO.......",
    "..............OWYO......",
    "...............OWYO.....",
    "................OWYO....",
    ".................OWYO...",
    "..................OYO...",
    "...................O....")
SIDE_B = K.legs(K.bob(SIDE, 3, 18, -1), 18, [
    "......ddd.ddd...........",
    "......ddd.dddd..........",
    "......dddd.dddd.........",
    "......dddd.dddd.........",
], dy=0)
RIGHT_A = K.light(stack(SIDE, ARM, SBLADE), MATS)
RIGHT_B = K.light(stack(SIDE_B, G.shift(ARM, 0, -1), G.shift(SBLADE, 0, -1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("elemental-warrior", build, PAL)
