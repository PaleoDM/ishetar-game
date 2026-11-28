"""The starspawn mangler's 24x24 map sprite, pass 1 (Chapter 2, the Breached Hollow): an original design, drawn as
keyed grids to the map-sprite grammar. Four clawed arms on an upright chitin torso, which rides the front of a
centipede's body: from the front its legs fan out on both sides; in profile the body runs back along the ground on a
row of legs. It shares the grue's skyrock palette. Provenance: README.md.

    python3 -I mon_mangler.py            # writes out/mon-mangler-map.png (SF2 order)
    python3 -I mon_mangler.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, sym  # noqa: E402

# 8 colours, ink included: the grue's palette (violet in three tones, the glow, bone, the maw).
PAL = {
    "#": 0x000000,
    "P": 0xE8B8F8,  # chitin, lit
    "V": 0xA868D0,  # chitin
    "v": 0x5C2C88,  # chitin shade
    "C": 0x58E8D0,  # glow: its eyes
    "W": 0xF8F4E0,  # claws, mandibles, leg tips (the highlight)
    "M": 0xE04868,  # the mouth
    "m": 0x781838,  # the mouth, dark
}
ORDER = K.ORDER
SHADOW = {21: (4, 20), 22: (3, 21), 23: (5, 19)}
MATS = [("V", "P", "v")]

# front: the upper pair of arms raised, the lower pair reaching out, the torso banded, the legs fanning out below
DOWN_A = sym(2,
    "...W.W.......",
    "...WVW.....VV",
    "....VV....VVV",
    ".....V...VVC#",
    ".....VV..V#VV",
    "......VV..W#m",
    ".......VV#VVV",
    "........#VVVV",
    "..W.VVVV#VVVV",
    ".W.WVV..#####",
    ".........VVVV",
    "......VVVVVVV",
    ".....V.V#####",
    "....V.VVVVVVV",
    "...W.V.VVVVVV",
    "....V.VV#####",
    "...W.V.VVVVVV",
    "....V.VVVVVVV",
    "...W.V..VVVVV",
    "....W...W.W..")
DOWN_A = K.light(DOWN_A, MATS)
# B: the upper body bobs up 1 over the legs, which ripple (the tips one row up, the front feet swapped)
DOWN_B = K.paste_rows(K.bob(DOWN_A, 2, 13, -1), 13, K.light(sym(13,
    "......VVVVVVV",
    "....V..V#####",
    "...W.V.VVVVVV",
    "....V..VVVVVV",
    "...W.V.V#####",
    "....V..VVVVVV",
    "...W.V.VVVVVV",
    ".....V..VVVVV",
    ".....W..W.W.."), MATS))

# behind: the back of the head with a ridge, the arms as in front, the spine down the banded body, the legs
UP_A = K.light(sym(2,
    "...W.W.......",
    "...WVW.....VV",
    "....VV....VVV",
    ".....V...VVVV",
    ".....VV..VV#V",
    "......VV..VVV",
    ".......VV#VV#",
    "........#VVV#",
    "..W.VVVV#VVV#",
    ".W.WVV..#####",
    ".........VVV#",
    "......VVVVVV#",
    ".....V.V#####",
    "....V.VVVVVV#",
    "...W.V.VVVVVV",
    "....V.VV#####",
    "...W.V.VVVVV#",
    "....V.VVVVVVV",
    "...W.V..VVVVV",
    "....W...W.W.."), MATS)
UP_B = K.paste_rows(K.bob(UP_A, 2, 13, -1), 13, K.light(sym(13,
    "......VVVVVV#",
    "....V..V#####",
    "...W.V.VVVVV#",
    "....V..VVVVVV",
    "...W.V.V#####",
    "....V..VVVVV#",
    "...W.V.VVVVVV",
    ".....V..VVVVV",
    ".....W..W.W.."), MATS))

# profile: the torso upright at the front, both arms reaching forward, the body running back on a row of legs
RIGHT_A = K.light(rows(3,
    "............VVV.....W.W.",
    "...........VVVVV....WVW.",
    "...........VVVCV...VV...",
    "...........VV#VVm.VV....",
    "............VV#W.VV.....",
    "...........VVVV#VV......",
    "...........VVVVV.....W..",
    "...........VV#VVVVVVVV..",
    "...........#####.....W..",
    "............VVVV........",
    "..VVVVVVVVVVVVVV........",
    ".VVV#VVV#VVV#VVVV.......",
    ".VVV#VVV#VVV#VVVV.......",
    ".VVV#VVV#VVV#VVV........",
    "..VVVVVVVVVVVVVV........",
    "..V.V.V.V.V.V.V.........",
    ".V.V.V.V.V.V.V.V........",
    ".W.W.W.W.W.W.W.W........"), MATS)
RIGHT_B = K.paste_rows(K.bob(RIGHT_A, 3, 15, -1), 18, K.light(rows(18,
    "...V.V.V.V.V.V.V........",
    "..V.V.V.V.V.V.V.V.......",
    "..W.W.W.W.W.W.W.W......."), MATS))

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish({k: K.stack(K.G.shift(v, 0, 1)) for k, v in FRAMES.items()}, SHADOW)


if __name__ == "__main__":
    K.cli("mangler", build, PAL)
