"""The giant snake's 24x24 map sprite, pass 1 (Chapter 3, the Myreshade River): an original design, drawn as keyed
grids to the map-sprite grammar. A teal-and-gold banded python lying in two coils, its neck rising in an S to a
wedge head with red eyes and a forked tongue. It shares nothing but a coil with Solara the lamia, who has a woman's
torso and a gold-and-diamond tail. Provenance: README.md.

    python3 -I mon_giant_snake.py            # writes out/mon-giant-snake-map.png (SF2 order)
    python3 -I mon_giant_snake.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack  # noqa: E402
G = K.G

# 8 colours, ink included: reed teal in three tones (bluer than the grass, so it reads on it), gold bands in two, the cream belly (the highlight), and red for
# the eyes and the tongue.
PAL = {
    "#": 0x000000,
    "G": 0x7CDCB4,  # scales, lit
    "g": 0x2C8C78,  # scales
    "k": 0x14443C,  # scales, shade
    "Y": 0xF0D040,  # bands
    "y": 0x9C7C1C,  # bands, shade; the belly's shade
    "C": 0xF4ECC0,  # belly (the highlight)
    "R": 0xE03030,  # eyes, tongue
}
ORDER = K.ORDER
SHADOW = {21: (2, 21), 22: (1, 22), 23: (3, 20)}
MATS = [("g", "G", "k"), ("Y", "Y", "y"), ("C", "C", "y")]

COILS = rows(13,
    "......ggg#gCCg#ggg......",
    ".....gGGY#gCCg#YGGg.....",
    ".....gg#Y#gggg#Y#gg.....",
    "......kkkyykkkyykkk.....",
    "...ggg#Y#ggggg#Y#ggg....",
    "..gGGg#Y#GGGGg#Y#gGGg...",
    "..ggg#yY#ggggg#Yy#ggg...",
    "..kkkkkyykkkkkyykkkkgg..",
    "....kkkkkkkkkkkkkkk..gg.")
HEAD_FRONT = rows(4,
    ".........gggggg.........",
    "........gGGggggg........",
    "........gR#gg#Rg........",
    ".........gggggg.........",
    "..........gCCg..........",
    ".........gCCg...........",
    "........gCCg............",
    "........gC#g............",
    ".........gCCg...........")
TONGUE_FRONT = rows(9, "...........RR", "..........R..R")

# front: the wedge head with red eyes, the cream throat down an S of neck, two banded coils
DOWN_A = K.light(stack(COILS, HEAD_FRONT, TONGUE_FRONT), MATS)
DOWN_B = K.light(stack(COILS, G.shift(HEAD_FRONT, 1, 0)), MATS)

# behind: the head's crown banded in gold, the neck's back, the same coils
HEAD_BACK = rows(4,
    ".........gggggg.........",
    "........gGYYYggg........",
    "........gg#YY#gg........",
    ".........gggggg.........",
    "..........gYgg..........",
    ".........ggYg...........",
    "........gggg............",
    "........gY#g............",
    ".........ggYg...........")
COILS_BACK = K.touch(COILS, {(11, 13): "g", (12, 13): "Y", (11, 14): "Y", (12, 14): "g"})
UP_A = K.light(stack(COILS_BACK, HEAD_BACK), MATS)
UP_B = K.light(stack(COILS_BACK, G.shift(HEAD_BACK, -1, 0)), MATS)

# profile: the coils low on the ground, the neck rising in an S to the head, the tongue flicking forward
HEAD_SIDE = rows(4,
    "..............gggg......",
    ".............gGGgggg....",
    ".............gggggRgg...",
    "..............CCCCCCg...",
    "..............gCC.......",
    ".............gCC........",
    "............gCC.........",
    "...........gCC..........",
    "...........gCCg.........",
    "............gCCg........")
TONGUE_SIDE = rows(7, ".....................RR", "......................R")
COILS_SIDE = rows(14,
    ".......gggg#gCCg#gg.....",
    ".....gGGY#gggggg#YGg....",
    "....ggg#Y#ggggg#Y#ggg...",
    "....kkkyykkkkkkkyykkk...",
    "..ggg#Y#gggggggg#Y#ggg..",
    ".gGGg#Y#GGGGGGGg#Y#gGGg.",
    ".ggg#yY#gggggggg#Yy#ggg.",
    "gkkkkkyykkkkkkkkyykkkk..")
RIGHT_A = K.light(stack(COILS_SIDE, HEAD_SIDE, TONGUE_SIDE), MATS)
RIGHT_B = K.light(stack(COILS_SIDE, G.paste(G.shift(HEAD_SIDE, -1, -1), ["............gCCg"], 0, 13)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("giant-snake", build, PAL)
