"""Deft's 24x24 map sprite, pass 1 (Chapter 7, and Chapter 8's guest hero): the young sorcerer of the monastery of Ioun,
"small, thin and very much alive", with shadow magic he does not yet trust. A reskin of Shining Force II's Tyrin, row 0
(the young mage; D-103), drawn as keyed grids to the map-sprite grammar, the face built the Lyra A way. The robe's
light is `mon_kit.light()`. One look serves both art ids, `deft` (the NPC) and `deft-guest` (the hero).
Provenance: README.md.

    python3 -I npc_deft.py            # writes out/npc-deft-map.png (SF2 order)
    python3 -I npc_deft.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, touch  # noqa: E402
G = K.G

# 10 colours, ink included, after the game's placeholder for him (an indigo-violet robe, near-black hair, warm skin,
# lavender trim). The hair is lifted a step to a blue-black with a cool sheen so the head parts from the ink at 1x; the skin is
# the lightest thing on him after the trim. Shared tones: the robe's shade is also the shadow he holds, and the
# lavender is the hood's rim, the sash, the Ioun eye's ring and the shadow's glints.
PAL = {
    "#": 0x000000,
    "S": 0xF0C098,  # skin
    "s": 0xB07850,  # skin shade
    "h": 0x343450,  # hair, blue-black, lifted off the ink
    "H": 0x646490,  # hair, sheen
    "R": 0x544898,  # the robe, indigo-violet
    "Q": 0x8070C8,  # robe, lit
    "r": 0x2C2458,  # robe shade; the shadow in his hand
    "w": 0xB8A8F0,  # lavender: hood rim, sash, the eye's ring, glints
    "W": 0xF8F8F8,  # the eye of Ioun at the breast, the shadow's spark
}
ORDER = K.ORDER
SHADOW = {21: (6, 18), 22: (6, 18), 23: (7, 17)}
MATS = [("R", "Q", "r")]

# ---------------------------------------------------------------- down A (base: Tyrin r0 f6)
# Shaggy slate hair, three tufts standing up and a fringe to the brows; Lyra A's face. A small indigo robe with the
# hood down (its lavender rim is the collar), a lavender line down the front to the eye of Ioun at the breast (a white
# pixel in a lavender ring), a lavender sash, the skirt to the ankles in ink folds. Tyrin's hat, staff and long robe
# are gone; a curl of shadow hangs beside his left hand, the viewer's right.
BODY = rows(2,
    "..........h.h.h.........",
    ".........hHHhHHh........",
    "........hHHh#hHHh.......",
    ".......hhHh#h#hHhh......",
    ".......hh#hhhhh#hh......",
    ".......hhH##S##Hhh......",
    ".......hh#S#S#S#hh......",
    ".......hh#S#s#S#hh......",
    "........h.#sSs#.h.......",
    "......RRRRwwwwwRRRR.....",
    "......RRRRR#w#RRRRR.....",
    ".....RR#RRRwWwRRR#RR....",
    ".....RR#RRRRwRRRR#RR....",
    ".....RR#wwwwwwwww#RR....",
    ".....##.RRRR#RRRR.##....",
    ".....SS#RRR#R#RRR#SS....",
    "......s.RRR#R#RRR.s.....",
    ".......RRR#RRR#RRR......",
    "......RRRR#RRR#RRRR.....",
)
FRONT = G.paste(BODY, ["........hh..............", ".........h.............."], 0, 21)
WISP = rows(11,
    "....................w...",
    "...................rw...",
    "...................rrw..",
    "..................wrWr..",
    "...................rrr..",
    "....................rw..",
    "...................r....")
WISP = G.shift(WISP, 1, 0)
FRONT_B = K.legs(BODY, 18, [
    "......s.RRR#R#RRR.s.....",
    ".......RRR#RRR#RRR......",
    ".......RRR#RRR#RRR......",
    "......RRRR#RRR#RRRR.....",
    "..............hh........",
    "..............h.........",
], dy=-1)
# the body sits on column 11 (as Sarah's does), so the shadow at its side has room
DOWN_A = K.light(stack(G.shift(FRONT, -1, 0), WISP), MATS)
DOWN_B = K.light(stack(G.shift(FRONT_B, -1, 0), G.shift(WISP, 0, -1)), MATS)

# ---------------------------------------------------------------- up A (base: Tyrin r0 f0)
# From behind: the shaggy crown with its lit tops, the locks ending raggedly at the nape; the hood lying down on the
# shoulders, rimmed in lavender; the sash, the hands, the shadow on the viewer's left.
BBODY = rows(2,
    "..........h.h.h.........",
    ".........hHHhHHh........",
    "........hHHHHHHHh.......",
    ".......hhHHhHhHHhh......",
    ".......hhh#hhh#hhh......",
    ".......hHhhhHhhhHh......",
    ".......hhh#hhh#hhh......",
    ".......hhhhhhhhhhh......",
    "........hh#h#h#hh.......",
    "......RRR#wwwww#RRR.....",
    "......RRR#RRRRR#RRR.....",
    ".....RR#RR#RRR#RR#RR....",
    ".....RR#RRR#R#RRR#RR....",
    ".....RR#wwwwwwwww#RR....",
    ".....##.RRRR#RRRR.##....",
    ".....SS#RRRR#RRRR#SS....",
    "......s.RRRR#RRRR.s.....",
    ".......RRRRR#RRRRR......",
    "......RRRR#RRR#RRRR.....",
)
BACK = G.paste(BBODY, ["..............hh........", "..............h........."], 0, 21)
BWISP = G.mirror(WISP)
BACK_B = K.legs(BBODY, 18, [
    "......s.RRRR#RRRR.s.....",
    ".......RRRRR#RRRRR......",
    ".......RRRRR#RRRRR......",
    "......RRRR#RRR#RRRR.....",
    "........hh..............",
    ".........h..............",
], dy=-1)
UP_A = K.light(stack(G.shift(BACK, 1, 0), BWISP), MATS)
UP_B = K.light(stack(G.shift(BACK_B, 1, 0), G.shift(BWISP, 0, -1)), MATS)

# ---------------------------------------------------------------- right A (base: Tyrin r0 f2, the pass, high)
# Three-quarter view: the shaggy hair falling forward over the brow and long at the nape, an ear behind the face, one
# eye, the nose at the front edge; the hood lying on the shoulders; the near arm (its own layer) held out in front
# with the palm up and the shadow curling off it.
SIDE = rows(2,
    "...........h.h..........",
    ".........hhHhHh.........",
    "........hHHh#HHh........",
    ".......hhHh#hHHHH.......",
    ".......hh#hhh#hhh.......",
    ".......hhhhhh##S........",
    ".......hhh#S#S#S........",
    "........hhh#sS#SS.......",
    "........hh.#sSs.........",
    ".........wwRRRR.........",
    "........wRRRRRRR........",
    "........RwRRRRRR........",
    "........RRwRRRRR........",
    "........wwwwwwww........",
    "........R##RRRRR........",
    "........RRR#RRRRR.......",
    "........RRR#RR#RR.......",
    ".......RRRR#RR#RR.......",
    ".......RRR#RRR#RRR......",
    "..........hhh...........",
)
ARM = rows(12,
    "...........RRR..........",
    "...........RRRR.........",
    "............RRRRRSS.....",
    ".................ss.....")
SWISP = rows(9,
    "..................w.....",
    "..................rw....",
    "..................rrw...",
    ".................wrWr...",
    "..................rr....")
SIDE_B = K.legs(SIDE, 17, [
    "........RRR#RRRRR.......",
    "........RRR#RRRRRR......",
    ".......RRR#RRRRRRR......",
    "......RRRR#RRRRRRRR.....",
    "......hh.......hh.......",
], dy=1)
RIGHT_A = K.light(stack(SIDE, SWISP, ARM), MATS)
RIGHT_B = K.light(stack(SIDE_B, G.shift(SWISP, 0, 1), G.shift(ARM, 0, 1)), MATS)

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
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "npc-deft-map.png"))
    print("wrote", os.path.join(K.OUT, "npc-deft-map.png"))
