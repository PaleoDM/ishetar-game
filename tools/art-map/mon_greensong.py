"""Greensong's 24x24 map sprite, pass 1 (Chapter 4, the portrait sitting at the Lily; a boss): an original design,
drawn as keyed grids to the map-sprite grammar. The eldest "sister" and the cook: a stout night hag, blue-skinned
with small horns, a wild white mane, red eyes, a long nose and a grin, a plum dress under a lovely white apron with
pink frills, one fist on her hip and a ladle raised. The widest of the three hags. Provenance: README.md.

    python3 -I mon_greensong.py            # writes out/mon-greensong-map.png (SF2 order)
    python3 -I mon_greensong.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 12 colours, ink included: night-hag blue skin in three tones, white (the mane and the apron, the highlight) and its
# grey, red eyes, the apron's pink, the dress's plum in two, the ladle's steel in two.
PAL = {
    "#": 0x000000,
    "B": 0x9C9CEC,  # skin, lit
    "b": 0x5C5CB8,  # skin
    "n": 0x2C2C70,  # skin shade
    "W": 0xF4F4FC,  # the mane, the apron (the highlight)
    "w": 0xA4A4C4,  # the mane's shade, the horns
    "R": 0xE83040,  # eyes
    "P": 0xF890B8,  # the apron's frills and band
    "D": 0x8C3468,  # the dress
    "d": 0x481838,  # the dress, shade
    "L": 0xC0C0C8,  # the ladle
    "l": 0x606070,  # the ladle, shade
}
ORDER = K.ORDER
SHADOW = {21: (3, 21), 22: (2, 22), 23: (4, 20)}
MATS = [("b", "B", "n"), ("D", "D", "d"), ("W", "W", "w")]

# front: horns through the mane, red eyes either side of a long nose, a grin; fists on hips, the apron, the bell skirt
FRONT = sym(1,
    ".......w.....",
    ".......ww.WWW",
    "........wWWWW",
    ".......WWwWWW",
    "......WWw#BBB",
    "......Ww#R#Bb",
    ".....WWwbbbBb",
    "....WWww#W#W#",
    "....Wwww.nbbb",
    "....wwDDDPWWW",
    "...bDDDdDPWWW",
    "..bbDDdDDPWWW",
    "..bb#DDDDPWWW",
    "...bb#DDPPPPP",
    "....bBDDPWWWW",
    "...DDDDdPWWWW",
    "...DDdDDPWPWW",
    "..DDDdDDPWWWW",
    "..DdDDdDPPPPP",
    ".DDdDDdDDdDDD",
    "....dd....dd.")
# her right fist (the viewer's left) leaves the hip to raise the ladle
FRONT_L = touch(FRONT, {(2, 12): ".", (3, 12): ".", (2, 13): ".", (3, 13): ".", (4, 13): "D", (3, 14): ".",
                        (4, 14): "D", (5, 14): "D", (4, 15): "D", (5, 15): "D", (3, 11): "."})


def folds(g, front=True, side=False):
    """Ink folds down the skirt, strands through the mane, scallops on the frill."""
    skirt = (5, 8, 16, 19) if not side else (6, 10, 13)
    for k in "Dd":
        g = K.streaks(g, k, skirt, 13, 21)
    for k in "Ww":
        g = K.streaks(g, k, (7, 10, 14, 17) if not side else (7, 10), 3, 13 if not front else 5, wave=3)
    return K.streaks(g, "P", range(0, 24, 2), 19 if not side else 18, 20 if not side else 19)


FRONT_L = folds(FRONT_L)
LADLE = rows(1, ".LLL", "LllL", ".LLL", "..l", "..l", ".bbb", "..bb", "...bb", "....bb", ".....b")
DOWN_A = K.light(stack(FRONT_L, LADLE), MATS)
DOWN_B = K.light(stack(K.bob(FRONT_L, 1, 20, 1), G.shift(LADLE, 0, 1)), MATS)

# behind: horns through the mane, which falls to her waist; the apron's bow at her back; the ladle on the right
BACK = sym(1,
    ".......w.....",
    ".......ww.WWW",
    "........wWWWW",
    ".......WWWwWW",
    "......WWwWWwW",
    "......WwWWwWW",
    ".....WWwWwWWw",
    "....WWwwWwWwW",
    "....WwwWwWWwW",
    "....wwWwWWwWW",
    "...bDwWwWwWWw",
    "..bbDDwWwWwWW",
    "..bb#DDwWwWww",
    "...bb#DDDPPPP",
    "....bBDDDDPPP",
    "...DDDDdDDDdP",
    "...DDdDDDdDDD",
    "..DDDdDDdDDDd",
    "..DdDDdDDdDDD",
    ".DDdDDdDDdDDD",
    "....dd....dd.")
BACK_R = G.mirror(touch(G.mirror(BACK), {(2, 12): ".", (3, 12): ".", (2, 13): ".", (3, 13): ".", (4, 13): "D",
                                         (3, 14): ".", (4, 14): "D", (5, 14): "D", (4, 15): "D", (5, 15): "D",
                                         (3, 11): "."}))
BACK_R = folds(BACK_R, front=False)
UP_A = K.light(stack(BACK_R, G.mirror(LADLE)), MATS)
UP_B = K.light(stack(K.bob(BACK_R, 1, 20, 1), G.shift(G.mirror(LADLE), 0, 1)), MATS)

# profile: the hooked nose and grin forward, the mane behind, the apron down her front, the far fist on her hip
# behind, the ladle raised forward over her head
SIDE = rows(1,
    "..........w.............",
    ".........ww.WWW.........",
    "..........wWWWWW........",
    "........WWWWWWBBB.......",
    ".......WWwWWW#RBB.......",
    ".......WWwWWWbbBBB......",
    ".......WwwWWWb#W#.......",
    "......WWwwWWW#bb........",
    "......WwwwWwDDDPW.......",
    ".....WWwwDDDDDDPWW......",
    ".....WwwDDDdDDDPWW......",
    "....bwwDDDDdDDDPWW......",
    "...bb#wDDDdDDDPPPP......",
    "...bb#DDDDdDDDDPWWW.....",
    "....bB#DdDDDDdDPWWW.....",
    ".....DDDDdDDDDDPWWWW....",
    "....DDDdDDDDdDDPWPWW....",
    "....DDDDdDDDDDDPWWWW....",
    "...DDDdDDDDdDDDPPPPP....",
    "...DDDDDdDDDDDDDDDDD....",
    ".......dd....dd.........")
SIDE = folds(SIDE, front=False, side=True)
ARM_SIDE = rows(4, "...................LLL", "..................LllL", "...................LLL", "...................l",
                "..................l", ".................bbb", "................bb", "...............bb",
                "..............bb", ".............b")
RIGHT_A = K.light(stack(SIDE, ARM_SIDE), MATS)
RIGHT_B = K.light(stack(K.paste_rows(K.bob(SIDE, 1, 20, -1), 20, rows(20, "........dd..dd..........")),
                        G.shift(ARM_SIDE, 0, -1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("greensong", build, PAL)
