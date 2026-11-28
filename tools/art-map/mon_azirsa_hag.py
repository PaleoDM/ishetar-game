"""Azirsa's hag form, 24x24 map sprite, pass 1 (Chapter 4, the portrait sitting at the Lily): an original design,
drawn as keyed grids to the map-sprite grammar. The sun-saluting host with the glamour gone: tall and thin, both
arms stretched up in the salutation, her cream sun hat gone ragged with its rose wilted, lank straw hair, sallow
skin, green eyes over a hungry grin, a faded gold robe. The tallest of the three hags, with the widest reach.
Provenance: README.md.

    python3 -I mon_azirsa_hag.py            # writes out/mon-azirsa-hag-map.png (SF2 order)
    python3 -I mon_azirsa_hag.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 12 colours, ink included: sallow green-grey skin in three tones, the hat's cream (the highlight) and its shade, the wilted
# rose, straw hair in two, the robe's faded gold in two, and the lawn-green eyes of her portrait.
PAL = {
    "#": 0x000000,
    "S": 0xD0D8A8,  # skin, lit
    "s": 0x8C9868,  # skin
    "k": 0x4C5434,  # skin shade
    "H": 0xF0E8C8,  # the hat, cream (the highlight); her teeth and nails
    "h": 0x9C9070,  # the hat, shade
    "R": 0xB83848,  # the wilted rose
    "Y": 0xD8B840,  # straw hair
    "y": 0x806820,  # straw, shade
    "O": 0xB07C34,  # the robe, faded gold gone to ochre
    "o": 0x5C3810,  # the robe, shade
    "G": 0x60E060,  # eyes
}
ORDER = K.ORDER
SHADOW = {21: (6, 18), 22: (5, 19), 23: (7, 17)}
MATS = [("s", "S", "k"), ("O", "O", "o"), ("Y", "Y", "y"), ("H", "H", "h")]

# front: both arms stretched up past the hat's brim, the face under it, hair hanging lank, the long robe
FRONT = sym(0,
    ".H.H.........",
    ".HsH.........",
    "..s..........",
    "..s.......hhh",
    "...s.....hHHH",
    "...s....hHHHH",
    "...s.#HHHHHHH",
    "....s#hhhhhhh",
    "....s..YYy#SS",
    ".....s.Yy#G#S",
    ".....s.Yy#H#H",
    "......sYyy#SS",
    "......OYyOOOO",
    "......oYyOoOO",
    ".......YOOoOO",
    ".......OoOOoO",
    ".......OOoOOo",
    "......OoOOoOO",
    "......OOoOOoO",
    "......oOOoOOo",
    ".....o#o#o#o#",
    ".........kk..")
FRONT = touch(FRONT, {(15, 4): "R", (15, 5): "R", (16, 5): "#"})
FRONT = K.streaks(FRONT, "O", (9, 15), 14, 20)
DOWN_A = K.light(stack(FRONT), MATS)
DOWN_B = K.light(stack(K.paste_rows(K.bob(FRONT, 0, 20, 1), 21, sym(21, "........kk...", "............."))), MATS)

# behind: the hat's crown and brim, the straw hair hanging down her back, the arms up, the robe
BACK = sym(0,
    ".H.H.........",
    ".HsH.........",
    "..s..........",
    "..s.......hhh",
    "...s.....hHHH",
    "...s....hHHHH",
    "...s.#HHHHHHH",
    "....s#hhhhhhh",
    "....s..YYyYYY",
    ".....s.YyYyYY",
    ".....s.YyYYyY",
    "......sYyYyYY",
    "......OYyYYyY",
    "......oYyYyYY",
    ".......YyYYyY",
    ".......OYyYyO",
    ".......OOoOOo",
    "......OoOOoOO",
    "......OOoOOoO",
    "......oOOoOOo",
    ".....o#o#o#o#",
    ".........kk..")
BACK = K.streaks(touch(BACK, {(9, 4): "R", (9, 5): "R", (8, 5): "#"}), "Y", (9, 12, 15), 8, 16, "y", wave=3)
UP_A = K.light(stack(BACK), MATS)
UP_B = K.light(stack(K.paste_rows(K.bob(BACK, 0, 20, 1), 21, sym(21, "........kk...", "............."))), MATS)

# profile: the brim wide, the hooked nose and grin under it, the hair behind, both arms raised up and forward
SIDE = rows(3,
    "...........hhh..........",
    "..........hHHHR.........",
    ".........hHHHHHR........",
    "......#HHHHHHHHHHHH.....",
    "......#hhhhhhhhhhhh.....",
    "........YYyY#SSS........",
    "........YyYY#GSSs.......",
    "........YyYY#S#HH.......",
    "........yYYyS#ss........",
    "........YYyOOOO.........",
    "........YyOOoOO.........",
    "........yOOoOOO.........",
    ".........OoOOoO.........",
    ".........OOoOOo.........",
    "........OoOOoOO.........",
    "........OOoOOoO.........",
    "........oOOoOOo.........",
    ".......o#o#o#o#.........",
    "...........kk...........")
SIDE = K.streaks(SIDE, "O", (11, 13), 16, 20)
ARMS_SIDE = rows(0, "................H.H", "................HsH", "...............ss", "...............s",
                 "...............s", "..............s", "..............s", "..............s",
                 ".............s", ".............s", ".............s", "............s", "............s")
RIGHT_A = K.light(stack(SIDE, ARMS_SIDE), MATS)
RIGHT_B = K.light(stack(K.paste_rows(K.bob(SIDE, 0, 20, 1), 21, rows(21, "..........k.k...........", K.E)),
                        G.shift(ARMS_SIDE, 0, 1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("azirsa-hag", build, PAL)
