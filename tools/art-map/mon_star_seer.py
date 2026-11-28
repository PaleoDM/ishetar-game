"""The starspawn seer's 24x24 map sprite, pass 1 (Chapter 2, the Breached Hollow): an original design, drawn as keyed
grids to the map-sprite grammar. A tall bulb of a head covered in eyes, one great glowing eye in the middle, over a
fringe of drifting tentacles. It casts from the back, so it hangs upright and still. It shares the grue's skyrock
palette. Provenance: README.md.

    python3 -I mon_star_seer.py            # writes out/mon-star-seer-map.png (SF2 order)
    python3 -I mon_star_seer.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, sym  # noqa: E402

# 7 colours, ink included: the grue's palette without the maw; the glow is the great eye's iris and the tentacle tips.
PAL = {
    "#": 0x000000,
    "P": 0xE8B8F8,  # flesh, lit
    "V": 0xA868D0,  # flesh
    "v": 0x5C2C88,  # flesh shade
    "C": 0x58E8D0,  # glow: the great eye, the tentacle tips
    "W": 0xF8F4E0,  # eye whites (the highlight)
    "M": 0xE04868,  # the small eyes' bloodshot rims
}
ORDER = K.ORDER
SHADOW = {21: (7, 17), 22: (6, 18), 23: (8, 16)}
MATS = [("V", "P", "v")]

HEAD_FRONT = [
    ".........VVVV",
    ".......VVVVVV",
    "......VVW#V##",
    ".....VVVVVVWW",
    "....VW#VVVWC#",
    "....VVVM#VWWW",
    "....VW#VVV###",
    ".....VVVW#VVV",
    "......VVVVVVV",
    ".......VVVVVV",
    ".........V#VV"]
TENT_A = [
    "........VVVVV",
    "........V.V.V",
    ".......V..V.V",
    ".......V..V.V",
    "......V...V.V",
    "......V..V..V",
    ".....V...V..V",
    ".....V...V..V",
    ".....C...C..C"]
TENT_B = [
    "........VVVVV",
    ".......V.V..V",
    ".......V.V..V",
    "......V..V..V",
    "......V...V.V",
    ".....V....V.V",
    ".....V....V.V",
    "......C...C.C"]

# front: the great eye in the middle of the bulb, small eyes all round it, the tentacles hanging below
DOWN_A = K.light(sym(2, *HEAD_FRONT, *TENT_A), MATS)
DOWN_B = K.light(sym(1, *HEAD_FRONT, *TENT_B), MATS)

# behind: still more eyes on the back of the bulb, veins between them, the tentacles
HEAD_BACK = [
    ".........VVVV",
    ".......VVV#VV",
    "......VVVV#VV",
    ".....VW#VV#VV",
    "....VVVVV#VW#",
    "....V#VVV#VVV",
    "....VVVW#V#VV",
    ".....VVVVV#VV",
    "......VVVVVVV",
    ".......VVVVVV",
    ".........V#VV"]
UP_A = K.light(sym(2, *HEAD_BACK, *TENT_A), MATS)
UP_B = K.light(sym(1, *HEAD_BACK, *TENT_B), MATS)

# profile: the great eye at the front of the bulb looking ahead, the tentacles trailing back as it drifts
HEAD_SIDE = [
    "..........VVVV..........",
    "........VVVVVVV.........",
    ".......VVW#VVV##........",
    "......VVVVVVVWWWV.......",
    "......VW#VVVVWC#V.......",
    "......VVVM#VVWWWV.......",
    "......VVVW#VV###V.......",
    ".......VVVVVVVVV........",
    "........VVVW#VV.........",
    ".........VVVVV..........",
    "..........V#V..........."]
RIGHT_A = K.light(rows(2, *HEAD_SIDE,
    ".........V.V.V..........",
    "........V.V..V..........",
    ".......V..V..V..........",
    ".......V.V...V..........",
    "......V..V..V...........",
    "......V..V..V...........",
    ".....V..V...V...........",
    ".....V..V..V............",
    "....C...C..C............"), MATS)
RIGHT_B = K.light(rows(1, *HEAD_SIDE,
    ".........V.V.V..........",
    "........V..V.V..........",
    "........V..V..V.........",
    ".......V..V...V.........",
    ".......V..V..V..........",
    "......V..V...V..........",
    "......V..V..V...........",
    ".....C..C...C..........."), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish({k: K.stack(v) for k, v in FRAMES.items()}, SHADOW)


if __name__ == "__main__":
    K.cli("star-seer", build, PAL)
