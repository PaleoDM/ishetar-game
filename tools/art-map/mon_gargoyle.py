"""The gargoyle's 24x24 map sprite, pass 1 (Chapter 4, the portrait sitting at the Lily): an original design, drawn
as keyed grids to the map-sprite grammar. The parlor ornament that was never ornamental: a crouching stone grotesque,
wings folded up behind its shoulders to two points, horns, a heavy brow over amber eyes, fangs, forearms planted with
claws, haunches drawn up; cracks and moss on the stone. It walks hunched, keeping its crouch. Provenance: README.md.

    python3 -I mon_gargoyle.py            # writes out/mon-gargoyle-map.png (SF2 order)
    python3 -I mon_gargoyle.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 7 colours, ink included: stone in three greys (SF2's grey family runs three), a pale highlight for horn tips, claws
# and fangs, the amber of its opened eyes, and moss.
PAL = {
    "#": 0x000000,
    "G": 0xC8C8C0,  # stone, lit
    "g": 0x88887C,  # stone
    "D": 0x4C4C44,  # stone, shade
    "L": 0xF0F0E4,  # horn tips, claws, fangs (the highlight)
    "A": 0xF8B030,  # eyes
    "m": 0x7CA048,  # moss
}
ORDER = K.ORDER
SHADOW = {21: (4, 20), 22: (3, 21), 23: (5, 19)}
MATS = [("g", "G", "D")]

# front: the folded wings rising to points either side, horns, the brow, amber eyes, fangs; forearms planted, the
# haunches drawn up either side, clawed feet
FRONT = sym(2,
    "..D..........",
    "..gD.....L...",
    "..ggD....gD..",
    "..gggD..gGGGG",
    "..g#ggD.gGGGG",
    "..gg#gD.g##GG",
    "..ggg#D.#A#GG",
    "...gg#D.g#L#L",
    "...gg#D.ggDDD",
    "....ggGGGgGGG",
    ".....gG#Gg#Gg",
    ".....gG#Gg#gG",
    "...gGg##Gg#gD",
    "...gGg#.Gg#DD",
    "...gGg#.L#L.D",
    "...gGgD.....D",
    "..gGgD......D",
    "..LgL.......D",
    "............D")
FRONT = touch(FRONT, {(12, 18): ".", (12, 19): ".", (12, 20): ".", (6, 13): "m", (16, 12): "m", (11, 14): "#", (12, 15): "#", (4, 16): "#", (19, 15): "m",
                      (14, 6): "m"})
# B: the haunches and arms shift as it creeps, the head and wings hold
FRONT_B = touch(K.bob(FRONT, 2, 18, 1), {(2, 21): ".", (3, 21): ".", (4, 21): ".", (2, 20): "L", (3, 20): "g",
                                         (4, 20): "L"})
DOWN_A = K.light(stack(FRONT), MATS)
DOWN_B = K.light(stack(FRONT_B), MATS)

# behind: the wings folded over its back, ribbed with ink, the back of the head and horns between them, the tail
BACK = sym(2,
    "..D..........",
    "..gD.....L...",
    "..ggD....gD..",
    "..gggD..gGGGG",
    "..g#ggD.gGGGG",
    "..gg#gD.gGGgG",
    "..ggg#DggGGGG",
    "...gg#gDggggg",
    "...gg#ggDgggg",
    "....g#gggDggg",
    ".....g#gggDgg",
    ".....gg#gggDg",
    "...gGgg#ggggD",
    "...gGgDg#gggg",
    "...gGg#..#ggg",
    "...gGgD....Dg",
    "..gGgD.....Dg",
    "..LgL.......g",
    "............D")
BACK = touch(BACK, {(5, 12): "m", (17, 10): "m", (12, 9): "#", (13, 13): "m"})
UP_A = K.light(stack(BACK), MATS)
UP_B = K.light(stack(touch(K.bob(BACK, 2, 18, 1), {(2, 21): ".", (3, 21): ".", (4, 21): ".", (2, 20): "L",
                                                  (3, 20): "g", (4, 20): "L"})), MATS)

# profile: the wing folded up behind, the head thrust forward with a horn swept back, the arm planted in front, the
# haunch drawn up, clawed feet
SIDE = rows(2,
    "...D....................",
    "...gD...................",
    "...ggD......L...........",
    "...gggD....gL...........",
    "...g#ggD..gGGGG.........",
    "...gg#gD..gG##GG........",
    "...ggg#D.gGG#AGGG.......",
    "....gg#D.gG#L#L#........",
    "....ggg#Dgggggg.........",
    ".....gggGGGGGgg.........",
    ".....ggGGgGGgGG.........",
    "....ggGgGGgG#GG.........",
    "...gGgGgGGg#GGg.........",
    "...gGGgGgGg#Gg..........",
    "...gGgGgGgg.#Gg.........",
    "...ggDDDDDD..L#L........",
    "....gDDDDD..............",
    "...LgL.LgL..............",
    "........................")
SIDE = touch(SIDE, {(6, 14): "m", (9, 12): "#", (8, 13): "#", (5, 9): "m"})
SIDE_B = touch(K.bob(SIDE, 2, 17, -1), {(3, 19): ".", (4, 19): ".", (5, 19): ".", (4, 20): "L", (5, 20): "g",
                                        (6, 20): "L", (7, 19): ".", (8, 19): ".", (9, 19): ".", (7, 20): "L",
                                        (8, 20): "g", (9, 20): "L"})
RIGHT_A = K.light(stack(SIDE), MATS)
RIGHT_B = K.light(stack(SIDE_B), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("gargoyle", build, PAL)
