"""The fire mephit's 24x24 map sprite, pass 1 (Chapter 5, the Goldwarren's deep cavern): an original design, drawn as
keyed grids to the map-sprite grammar. "A cinder imp with a message to carry, and no wish to stay for the reply." A
small imp of fire: a flame crest, white-hot eyes and a grin, an ember body, little charcoal bat wings, and the
message, a rolled scroll with a red seal, clutched in one hand. It hovers. Provenance: README.md.

    python3 -I mon_fire_mephit.py            # writes out/mon-fire-mephit-map.png (SF2 order)
    python3 -I mon_fire_mephit.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 7 colours, ink included: fire in three tones (the light pass lights orange to yellow and shades it to red),
# charcoal wings in two, and cream for the scroll and the eyes (the red doubles as the scroll's seal).
PAL = {
    "#": 0x000000,
    "Y": 0xF8E060,  # flame, lit
    "O": 0xF88828,  # ember body
    "R": 0xC83020,  # ember shade; the seal
    "K": 0x4C4048,  # charcoal wing
    "k": 0x847480,  # wing, lit
    "W": 0xFFF6DC,  # the scroll, the eyes (the highlight)
}
ORDER = K.ORDER
SHADOW = {22: (8, 16), 23: (9, 15)}  # it hovers: a small shadow apart from it
MATS = [("O", "Y", "R")]

# front: a crest of three flame tongues, white-hot eyes, a toothy grin; a small ember body with its arms in, legs
# tucked; little charcoal bat wings spread behind (their own layer, so the B frame can flap them); the scroll in its
# right hand, the viewer's left
BODY = sym(5,
    "..........Y.Y",
    "..........YOY",
    ".........OOOO",
    ".........OWOO",
    ".........O#O#",
    ".........OOOO",
    "........OOOOO",
    ".......OOOO#O",
    ".......OOOOOO",
    "........OOOOO",
    ".........OO#O",
    ".........OOOO",
    "..........OO.",
    "..........R..")
BODY = touch(BODY, {(12, 9): "O", (12, 13): "#"})
WINGS = sym(9,
    "...K.........",
    "..KkK........",
    "..KkKK.......",
    "...KkKK......",
    "....KkKK.....",
    "......KK.....")
SCROLL = rows(13, "....WWWW................", "....WRWW................", ".....WW.................")
BODY_B = G.shift(BODY, 0, -1)
WINGS_B = sym(7,
    "..K..........",
    "..KK.........",
    "..KkK........",
    "...KkK.......",
    "....KkKK.....",
    ".....KkK.....",
    "......KK.....")
DOWN_A = K.light(stack(WINGS, BODY, SCROLL), MATS)
DOWN_B = K.light(stack(WINGS_B, BODY_B, G.shift(SCROLL, 0, -1)), MATS)

# behind: the crest streaming up off the back of its head, the wings spread wide from its shoulders, a little ember
# tail, the scroll's end showing at the viewer's right
BACKB = sym(5,
    "..........Y.Y",
    "..........YOY",
    ".........OOOO",
    ".........OOOO",
    ".........OOOO",
    ".........ROOO",
    "........OOOOO",
    ".......OOOOOO",
    ".......OOOO#O",
    "........OOOOO",
    ".........OOOO",
    ".........OOOO",
    "..........OO.",
    "..........R..")
BACKB = touch(BACKB, {(12, 18): "O", (13, 19): "R", (11, 19): "."})
BSCROLL = G.mirror(SCROLL)
UP_A = K.light(stack(BACKB, WINGS, BSCROLL), MATS)
UP_B = K.light(stack(G.shift(BACKB, 0, -1), WINGS_B, G.shift(BSCROLL, 0, -1)), MATS)

# profile: flying forward, the crest flaring back off its head, one white eye and the grin at the front, the wing
# raised behind its shoulder, the body leaning into the flight, the legs trailing, the scroll clutched to its chest
SBODY = rows(5,
    ".......Y.Y..............",
    "........YOY.Y...........",
    ".........OOOO...........",
    "........OOOOWO..........",
    "........OOO#O#..........",
    ".........OOOO...........",
    ".........OOOOO..........",
    "........OOOOOO..........",
    "........OOOOO...........",
    ".........OOOO...........",
    "........OOO.............",
    ".......OO...............",
    "......RR................")
SWING = rows(8,
    "...K....................",
    "..KkK...................",
    "..KkKK..................",
    "...KkKK.................",
    "....KKKKK...............",
    "......KKK...............")
SSCROLL = rows(12, "............WW..........", "...........WRW..........", "............WW..........")
SWING_B = rows(6,
    "..K.....................",
    "..KK....................",
    "..KkK...................",
    "...KkK..................",
    "....KkKK................",
    ".....KkKK...............",
    "......KKK...............")
RIGHT_A = K.light(stack(SWING, SBODY, SSCROLL), MATS)
RIGHT_B = K.light(stack(SWING_B, G.shift(SBODY, 0, -1), G.shift(SSCROLL, 0, -1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("fire-mephit", build, PAL)
