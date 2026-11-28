"""High Priest Hiccup's 24x24 map sprite, pass 1 (Chapter 5): the gnome High Priest of the Raven Queen at Emberspost,
the palace's one trustworthy healer (rest, save and the relearner). A reskin of Shining Force II's town folk, row 2
(the short old man with a staff; D-103), drawn as keyed grids to the map-sprite grammar. The robe's and the hood's
light is `mon_kit.light()`. Provenance: README.md.

    python3 -I npc_hiccup.py            # writes out/npc-hiccup-map.png (SF2 order)
    python3 -I npc_hiccup.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, touch  # noqa: E402
G = K.G

# 10 colours, ink included, after the game's placeholder for him (violet robe, white hair, gold trim). The violets
# run four tones across two materials that share one: the hood is the light pair, the robe the dark pair, and the
# robe's lit tone is the hood's middle. The skin's shade is also the gold's. The head (lit hood, white beard, ruddy
# nose) is the lightest part of him, so it never sinks into the outline.
PAL = {
    "#": 0x000000,
    "S": 0xF0C098,  # skin, ruddy
    "s": 0xB07848,  # skin shade, and the gold's shade
    "W": 0xF8F8F0,  # beard and brows (the highlight)
    "w": 0xA8A8B8,  # beard shade
    "V": 0xA898D8,  # hood, lit
    "v": 0x6858A0,  # hood; the robe's lit tone
    "P": 0x403868,  # robe
    "p": 0x201830,  # robe shade; the raven
    "Y": 0xE8C830,  # gold: the stole, the staff, the raven's beak
}
ORDER = K.ORDER
SHADOW = {21: (6, 18), 22: (6, 18), 23: (7, 17)}
MATS = [("P", "v", "p"), ("v", "V", "P")]

# ---------------------------------------------------------------- down A (base: town folk r2 f6, the low frame)
# A gnome under a raised violet hood: bushy white brows, 1x2 eyes, a big nose over a white mustache, a long beard to
# mid-chest with grey strands. A dark violet robe with a gold stole either side of the beard, wide sleeves, round
# toes under the hem. A gold staff in his left hand, the viewer's right (the base carries it on the other side), a
# raven perched on its knob. The right toe steps.
FRONT = rows(5,
    "..........vvvvv.........",
    ".........vvvvvvv........",
    "........vvW#S#Wvv.......",
    "........v#S#S#S#v.......",
    "........v#WSSSW#v.......",
    "......PPvWWWsWWWvPP.....",
    ".....PPPPWWWWWWWPPPP....",
    ".....PPP#YWWwWWY#PPP....",
    ".....PPP#YWwWwWY#PPP....",
    ".....SSP#YPWwWPY#PP.....",
    ".....s.#PYPPWPPYP#......",
    "......#PPYPP#PPYPP......",
    "......PPPYP#PP#YPP......",
    ".....PPPPYP#PP#PYPP.....",
    ".....PPPPYP#PP#PYPP.....",
    ".....PPPP#PP#PP#PPP.....",
    "........pp..............")
STAFF = rows(2,
    "....................vV..",
    "...................YWvv.",
    "....................pPp.",
    "....................Y...",
    "....................Y...",
    "....................Y...",
    "....................Y...",
    "....................Y...",
    "....................Y...",
    "....................Y...",
    "....................Y...",
    "....................Y...",
    "....................s...",
    "....................Y...",
    "....................Y...",
    "....................Y...",
    "....................Y...",
    "....................Y...",
    "....................s...",
    "....................s...")
HAND = rows(14, "...................SS...", "....................s...")
FRONT_B = K.legs(FRONT, 19, [
    ".....PPPPYP#PP#PYPP.....",
    ".....PPPP#PP#PP#PPP.....",
    "..............pp........",
], dy=-1)
DOWN_A = K.light(stack(FRONT, STAFF, HAND), MATS)
DOWN_B = K.light(stack(FRONT_B, G.shift(STAFF, 0, -1), G.shift(HAND, 0, -1)), MATS)

# ---------------------------------------------------------------- up A (base: town folk r2 f0)
# From behind: the hood down his back to a point, the robe's back seam, the stole's ends showing at the hem, the
# staff and its raven at the viewer's left.
BACK = rows(5,
    "..........vvvvv.........",
    ".........vvvvvvv........",
    "........vvvvvvvvv.......",
    "........vvvvvvvvv.......",
    "........vvvvvvvvv.......",
    "......PPvvvvvvvvvPP.....",
    ".....PPPPvvvvvvvPPPP....",
    ".....PPP#PvvvvvP#PPP....",
    ".....PPP#PPvvvPP#PPP....",
    ".....PPP#PPPvPPP#PSS....",
    "......P#PPPP#PPPP#.s....",
    "......#PPPPP#PPPPP#.....",
    "......PPPPPP#PPPPPP.....",
    ".....PPPPPPP#PPPPPPP....",
    ".....PPPPPPP#PPPPPPP....",
    ".....PPPYPPP#PPPYPPP....",
    "........................")
BACK = touch(BACK, {(12, 7): "#", (12, 8): "#", (12, 9): "#"})
BACK = K.streaks(BACK, "P", [9, 15], 15, 21)  # fold lines, so the robe's back is not one flat field
BSTAFF = G.mirror(STAFF)
BHAND = rows(14, "...SS...................", "...s....................")
BACK_B = K.legs(BACK, 19, [
    ".....PPPPPPP#PPPPPPP....",
    ".....PPPYPPP#PPPYPPP....",
], dy=-1)
UP_A = K.light(stack(BACK, BSTAFF, BHAND), MATS)
UP_B = K.light(stack(BACK_B, G.shift(BSTAFF, 0, -1), G.shift(BHAND, 0, -1)), MATS)

# ---------------------------------------------------------------- right A (base: town folk r2 f2, the stride, low)
# Profile: the hood's fall at the back of his head, a white brow, the eye, the big nose standing off the face, the
# mustache and the beard jutting forward; the robe; the near arm is its own layer, holding the staff upright in front
# of him with the raven on top.
SIDE = rows(5,
    ".........vvvvv..........",
    "........vvvvvvv.........",
    ".......vvvvvW#S.........",
    ".......vvvv#S#SS........",
    ".......vvvv#WSSSS.......",
    "........vvvWWWWs........",
    ".......PPPPWWWWW........",
    "......PPPPPWwWW.........",
    "......PPPPPPWwW.........",
    "......PPPPPPPW#.........",
    "......PPPPPPPPP.........",
    "......PPPP#PPPP.........",
    ".....PPPPP#PPPP.........",
    ".....PPPP#PPPPPP........",
    "....PPPPP#PPPPPP........",
    "....PPPP#PPPPPPPP.......",
    "...............pp.......")
SIDE = K.streaks(SIDE, "P", [13], 16, 21)
SIDE = touch(SIDE, {(9, 15): "Y", (9, 16): "Y", (9, 17): "Y", (8, 18): "Y", (8, 19): "Y"})
ARM = rows(12,
    "..........vPP...........",
    "..........PPPP..........",
    "...........PPPPPP.......")
SSTAFF = G.shift(STAFF, -2, 0)
SHAND = rows(14, ".................SS.....", "..................s.....")
SIDE_B = K.legs(SIDE, 17, [
    ".....PPPP#PPPP..........",
    ".....PPPP#PPPPP.........",
    ".....PPPP#PPPPP.........",
    ".....PPPP#PPPPPP........",
    "..........pp............",
], dy=-1)
RIGHT_A = K.light(stack(SIDE, ARM, SSTAFF, SHAND), MATS)
RIGHT_B = K.light(stack(SIDE_B, G.shift(ARM, 0, -1), G.shift(SSTAFF, 0, -1), G.shift(SHAND, 0, -1)), MATS)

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
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "npc-hiccup-map.png"))
    print("wrote", os.path.join(K.OUT, "npc-hiccup-map.png"))
