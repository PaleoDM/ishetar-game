"""Captain Alba Skylar's 24x24 map sprite, pass 1 (Chapters 7-8): captain of the Shooting Star, "a sky-ship with a
weathered hull and an impatient schedule". A reskin of Shining Force II's Janet, row 0 (the small archer in a peaked
hat; D-103), drawn as keyed grids to the map-sprite grammar, the face built the Lyra A way. The coat's light is
`mon_kit.light()`. Provenance: README.md.

    python3 -I npc_alba.py            # writes out/npc-alba-map.png (SF2 order)
    python3 -I npc_alba.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, touch  # noqa: E402
G = K.G

# 11 colours, ink included, after the game's placeholder for the captain (a sky-blue coat, warm skin, brown hair,
# gold trim). Shared tones: the leather brown is the tricorn, the belt and the boots; the gold is the hat's edge, the
# goggles' rims, the coat's buttons and the spyglass; white is the shirt and the goggles' glint.
PAL = {
    "#": 0x000000,
    "S": 0xF0C098,  # skin
    "s": 0xA87858,  # skin shade
    "h": 0x8C6434,  # hair, brown
    "H": 0xC09858,  # hair, lit
    "R": 0x3868A8,  # the coat, sky-blue
    "Q": 0x60A0D8,  # coat, lit
    "r": 0x1C3460,  # coat, shade
    "n": 0x4C3018,  # leather: tricorn, belt, boots
    "Y": 0xE8C050,  # gold
    "W": 0xF8F8F0,  # the shirt, the goggles' glint
}
ORDER = K.ORDER
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}
MATS = [("R", "Q", "r")]

# ---------------------------------------------------------------- down A (base: Janet r0 f6)
# A leather tricorn with its side corners turned up and its front point over the brow, gold along the brim, a pair of
# brass flying goggles pushed up on it; brown hair at the temples; Lyra A's face. A long double-breasted sky-blue coat,
# two rows of gold buttons, a white shirt at the collar, a leather belt with a gold buckle, the coat's skirts parted over the
# boots. A brass spyglass held down in the hand on the viewer's left, where Janet's bow hand is.
BODY = rows(1,
    "..........nnnnn.........",
    "......n..nnnnnnn..n.....",
    "......nn.nWYnYWn.nn.....",
    ".......nnnnnnnnnnn......",
    "......YYYYnnnnnYYYY.....",
    "........hH##S##Hh.......",
    "........h#S#S#S#h.......",
    "........h#S#s#S#h.......",
    "..........#sSs#.........",
    "......RRRRYWWWYRRRR.....",
    "......RRR#RYWYR#RRR.....",
    ".....RR#RRYR#RYRR#RR....",
    ".....RR#R#YR#RY#R#RR....",
    ".....RR#nnnnYnnnn#RR....",
    ".....SS#RRRR#RRRR#SS....",
    "......s.R#RR#RR#R.s.....",
    "........RRR#.#RRR.......",
    "........RRn#.#nRR.......",
    ".........nn...nn........",
    ".........nn...nn........",
)
FRONT = G.paste(BODY, ["........nnn.....nn......"], 0, 21)
GLASS = rows(14, "....YY..................", "....nn..................", "....YY..................", "....YY..................", "....nY..................")
FHAND = rows(14, ".....SS.................", ".....s..................")
FRONT_B = K.legs(BODY, 18, [
    "........RRn#.#nRR.......",
    ".........nn...nn........",
    ".........nn...nn........",
    ".........nn..nnn........",
], dy=-1)
DOWN_A = K.light(stack(FRONT, GLASS, FHAND), MATS)
DOWN_B = K.light(stack(FRONT_B, G.shift(GLASS, 0, -1), G.shift(FHAND, 0, -1)), MATS)

# ---------------------------------------------------------------- up A (base: Janet r0 f0)
# From behind: the tricorn's back corner and the gold brim, the hair tied at the nape in a short queue with a gold
# ribbon, the coat's back with a seam down to a vent between its tails, the belt; the spyglass on the viewer's right.
BBODY = rows(1,
    "..........nnnnn.........",
    "......n..nnnnnnn..n.....",
    "......nn.nnnnnnn.nn.....",
    ".......nnnnnnnnnnn......",
    "......YYYYYnnnYYYYY.....",
    "........hHhhYhhHh.......",
    "........hhHhhhHhh.......",
    "........hhhhhhhhh.......",
    "..........hhYhh.........",
    "......RRRRRRhRRRRRR.....",
    "......RRR#RRhRR#RRR.....",
    ".....RR#RRRRRRRRR#RR....",
    ".....RR#R#RR#RR#R#RR....",
    ".....RR#nnnnnnnnn#RR....",
    ".....SS#RRRR#RRRR#SS....",
    "......s.R#RR#RR#R.s.....",
    "........RRR#.#RRR.......",
    "........RRn#.#nRR.......",
    ".........nn...nn........",
    ".........nn...nn........",
)
BACK = G.paste(BBODY, ["........nn.....nnn......"], 0, 21)
BGLASS = G.mirror(GLASS)
BHAND = G.mirror(FHAND)
BACK_B = K.legs(BBODY, 18, [
    "........RRn#.#nRR.......",
    ".........nn...nn........",
    ".........nn...nn........",
    ".........nnn..nn........",
], dy=-1)
UP_A = K.light(stack(BACK, BGLASS, BHAND), MATS)
UP_B = K.light(stack(BACK_B, G.shift(BGLASS, 0, -1), G.shift(BHAND, 0, -1)), MATS)

# ---------------------------------------------------------------- right A (base: Janet r0 f2, the pass, high)
# Profile: the tricorn pointed front and back, the goggles on its front, the queue at the nape with its ribbon, an ear,
# one eye, the nose at the front edge; the coat with its gold lapel and buttons, the tails flaring behind; the near arm
# (its own layer) holds the spyglass forward.
SIDE = rows(1,
    "..........nnnn..........",
    ".........nnnnnn.........",
    "......n.nnnnnWYn........",
    "......nnnnnnnnnnnn......",
    ".......YYYYYYYYYY.......",
    "........hhhhh##S........",
    ".......hhh#S#S#S........",
    ".......Yhh#sS#SSS.......",
    ".......hh..#sSs.........",
    ".........RRRRYW.........",
    "........RRRRRYW.........",
    "........RR#RRYR.........",
    "........RRR#RYR.........",
    "........nnnnnnnn........",
    ".......RRRR#RRRR........",
    "......RRRRR#RRRR........",
    "......RRR..#nnR.........",
    "..........nn.nn.........",
    "..........nnnn..........",
    "..........nnnn..........",
    "..........nnnnn.........",
)
ARM = rows(10,
    "..........RRR...........",
    "..........RRRR..........",
    "...........RRRR.........",
    "............RRRRSS......",
    "...............ss.......")
SGLASS = rows(12, ".................YY.....", "................nY......", "...............YY.......")
SIDE_B = K.legs(SIDE, 17, [
    "......RRR..#nnR.........",
    ".........nn..nn.........",
    "........nn....nn........",
    "........nn....nn........",
    ".......nnn....nnn.......",
], dy=1)
RIGHT_A = K.light(stack(SIDE, ARM, SGLASS), MATS)
RIGHT_B = K.light(stack(SIDE_B, G.shift(ARM, 0, 1), G.shift(SGLASS, 0, 1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        for k in sys.argv[1:]:
            print(G.ascii(fr[k], k))
        sys.exit()
    os.makedirs(K.OUT, exist_ok=True)
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "npc-alba-map.png"))
    print("wrote", os.path.join(K.OUT, "npc-alba-map.png"))
