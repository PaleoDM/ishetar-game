"""The invisible stalker's 24x24 map sprite, pass 1 (Chapter 5, the Duchess's garden): an original design, drawn as
keyed grids to the map-sprite grammar. "A hunter of air. Nobody has ever seen one." When it is seen, it is the
shimmer: a hunched shape of wind with pale eyes and heavy fists, its body wound in ink swirls, its lower half a
whirlwind that never touches the ground. It starts hidden; the sprite is the seen state. Provenance: README.md.

    python3 -I mon_invisible_stalker.py            # writes out/mon-invisible-stalker-map.png (SF2 order)
    python3 -I mon_invisible_stalker.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 6 colours, ink included: air in three pale tones (lit, mid, shade by the light pass), a deep blue for the inside of
# the swirls, and the eyes. Nothing warm: it should look like the garden showing through.
PAL = {
    "#": 0x000000,
    "W": 0xF4FCFF,  # air, lit (the highlight)
    "A": 0xB0DCEC,  # air
    "a": 0x6CA4C4,  # air, shade
    "d": 0x3C6488,  # deep: inside the swirls
    "Y": 0xF8F088,  # the eyes
}
ORDER = K.ORDER
SHADOW = {22: (8, 16), 23: (9, 15)}  # it floats: a small shadow apart from the whirl
MATS = [("A", "W", "a")]

# front: a small head with pale eyes sunk into broad shoulders of wind, the swirl lines winding across its chest, arms
# of gust ending in heavy fists (Unseen Blow), the lower body narrowing into a whirlwind that ends above the ground
FRONT = sym(2,
    ".............",
    "..........AAA",
    ".........AAAA",
    ".........AYAA",
    ".........AAdA",
    "......AA.AAAA",
    ".....AAAAAAAA",
    "....AAA#AA#AA",
    "...AAAd#AAA#A",
    "..AAAd.AA#AAA",
    "..AAd..AAA#AA",
    "..AAAA..AAAAA",
    "..AAWAA..AA#A",
    "...AAAA..AAAA",
    "....AA....A#A",
    "..........AAA",
    "..........dA#",
    "...........AA",
    "............A")
FRONT = K.streaks(FRONT, "A", [8, 15], 9, 16, wave=2)  # more wind lines winding down the chest
# the whirl twists: its tail swings off the centre line
FRONT = touch(FRONT, {(12, 20): ".", (11, 20): "A", (13, 19): "d", (11, 18): "#", (13, 17): "A", (14, 17): "A"})
FRONT_B = touch(G.shift(FRONT, 0, -1), {(11, 19): ".", (13, 19): "A", (11, 18): "d", (13, 17): "#", (10, 16): "A",
                                        (9, 16): "A"})
DOWN_A = K.light(stack(FRONT), MATS)
DOWN_B = K.light(stack(FRONT_B), MATS)

# behind: the back of its head between the shoulders, the swirls winding the other way, the fists at its sides, the
# whirl below
BACK = sym(2,
    ".............",
    "..........AAA",
    ".........AAAA",
    ".........AAAA",
    ".........AAAA",
    "......AA.AAAA",
    ".....AAAAAAAA",
    "....AAA#AAAA#",
    "...AAAdA#AAAA",
    "..AAAd.AAA#AA",
    "..AAd..AAAA#A",
    "..AAAA..AAAAA",
    "..AAWAA..A#AA",
    "...AAAA..AAAA",
    "....AA....AA#",
    "..........AAA",
    "..........Ad#",
    "...........AA",
    "............A")
BACK = K.streaks(BACK, "A", [8, 15], 9, 16, wave=2)
BACK = touch(BACK, {(12, 20): ".", (13, 20): "A", (11, 19): "d", (13, 18): "#", (10, 17): "A", (9, 17): "A"})
UP_A = K.light(stack(BACK), MATS)
UP_B = K.light(stack(touch(G.shift(BACK, 0, -1), {(13, 19): ".", (11, 19): "A", (13, 18): "d", (11, 17): "#",
                                                   (14, 16): "A", (15, 16): "A"})), MATS)

# profile: hunched forward, the head low and thrust ahead with one pale eye, the near arm swung forward to a fist, the
# far fist behind; the whirl streams back and down from its waist
SIDE = rows(3,
    "..........AAAA..........",
    ".........AAAAYA.........",
    ".......AAAAAAAAA........",
    "......AAAA#AAAAAA.......",
    ".....AAAd#AAAA#AAA......",
    ".....AAd.AAAAA#AAAA.....",
    "....AAAA.AAAA#AAAAAA....",
    "....AWAA.AAAAA#.AAWA....",
    ".....AA...AAAA#..AAA....",
    "..........AAAAd.........",
    ".........AAAA#..........",
    "........AAAd............",
    ".......AAA#.............",
    "......AAd...............",
    ".....AA#................",
    ".....A..................")
SIDE = K.streaks(SIDE, "A", [11, 15], 6, 12, wave=2)
SIDE_B = K.bob(SIDE, 3, 15, -1)
SIDE_B = touch(SIDE_B, {(5, 18): ".", (5, 17): ".", (6, 17): "A", (4, 16): "A", (4, 17): "A"})
RIGHT_A = K.light(stack(SIDE), MATS)
RIGHT_B = K.light(stack(SIDE_B), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("invisible-stalker", build, PAL)
