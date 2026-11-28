"""The ethereal scorpion's 24x24 map sprite, pass 1 (Chapter 5, the Duchess's garden): an original design, drawn as
keyed grids to the map-sprite grammar. "A scorpion half in another world: it blinks out, and in again at your elbow."
A pale violet scorpion, claws forward and tail arched over its back to a pink stinger, with cyan glints where it is
half in the other world. Two start hidden; the sprite is the seen state. Provenance: README.md.

    python3 -I mon_ethereal_scorpion.py            # writes out/mon-ethereal-scorpion-map.png (SF2 order)
    python3 -I mon_ethereal_scorpion.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 7 colours, ink included: pale chitin in three tones (lit and shade from the light pass) and a darker joint tone, the
# cyan of the other world, and the stinger's poison pink (also its eyes).
PAL = {
    "#": 0x000000,
    "L": 0xF4F0FF,  # chitin, lit (the highlight)
    "P": 0xB8B0E4,  # chitin
    "q": 0x6A62A8,  # chitin, shade
    "p": 0x8C84C4,  # the joints between segments
    "C": 0x60E0E8,  # the other world showing through
    "R": 0xF04898,  # the stinger and the eyes
}
ORDER = K.ORDER
SHADOW = {20: (3, 20), 21: (2, 21), 22: (3, 20), 23: (6, 17)}
MATS = [("P", "L", "q")]


def phase(g, seed):
    """Half in another world: cyan glints scattered over the chitin, denser toward the top of the frame (the tail and
    the rear), so it reads as fading out at one end."""
    return K.mottle(K.mottle(g, "P", "C", 0.22, seed, lambda x, y: y < 12), "P", "C", 0.08, seed + 1)


# front: the claws reaching toward you at the bottom corners, the jaws open; two pink eyes on the carapace's front
# edge; three legs a side; the tail rising over its back to the stinger, which hangs over its head
FRONT = sym(3,
    "...........pR",
    "..........pPP",
    "...........pp",
    "..........pPP",
    "...........pp",
    "..........pPP",
    "..p......pPPP",
    "...p....pPPPP",
    "....pp.pP#PPP",
    "..p...pPPP#PP",
    "...pp.pPPPPPP",
    ".....pPPPPRPP",
    "....p..pPPPPP",
    "..ppp...pPPqq",
    "..pPPPp..pqq.",
    "..PP..P......",
    "..PPCPp......",
    "...ppp.......")
FRONT = phase(FRONT, 3)
# B: it scuttles: the legs and claws shift down a row, the body and tail ride 1 px up
FRONT_B = K.bob(FRONT, 3, 15, -1)
DOWN_A = K.light(stack(FRONT), MATS)
DOWN_B = K.light(stack(FRONT_B), MATS)

# behind: the banded back, the claws showing past its far end, three legs a side; the tail rises from the rear,
# nearest to you, up over the back to the stinger (its own layer)
BACK = sym(5,
    "..pp.........",
    "..pPPp.......",
    "..pPpPp..pppp",
    "..ppPPp.pPPPP",
    "....pp.pPPPPP",
    "..p...pPPPPPP",
    "...p..p######",
    "....ppPPPPPPP",
    "..p..pPPPPPPP",
    "..p..p#######",
    "...ppPPPPPPPP",
    ".....pPPPPPPP",
    "......p######",
    ".......pPPPPP",
    "........ppppp")
TAIL = sym(3,
    "............R",
    "...........RR",
    "...........pP",
    "............p",
    "...........pP",
    "...........PP",
    "............p",
    "...........pP",
    "...........PP",
    "............p",
    "..........pPP",
    "..........PPP",
    "...........pp",
    "..........pPP",
    "..........PPP",
    "...........pp")
BACK = phase(BACK, 5)
TAIL = phase(TAIL, 6)
UP_A = K.light(stack(BACK, TAIL), MATS)
UP_B = K.light(stack(K.bob(BACK, 5, 20, -1), G.shift(TAIL, 0, -1)), MATS)

# profile: the long low body on four legs, the claws forward with the jaw open, a pink eye; the tail arching up from
# the rear and over the back, the stinger poised above its head
SIDE = rows(6,
    "........pPPp............",
    ".......pPpPPp...........",
    "......pP...pPp..........",
    ".....pP......pPR........",
    ".....pP.......RR........",
    "....pPp........R........",
    "....pPp.................",
    "....pPPp...........PP...",
    ".....pPPPpPPPpPP..PPPP..",
    ".....pPP#PP#PPPRP.PP.PP.",
    "......pPPPPPPPPPPpPP.PP.",
    "......p.p.p.p.ppp.PPPP..",
    ".....p..p..p..p.........",
    "....p..p..p..p..........")
SIDE = phase(SIDE, 7)
SIDE_B = K.legs(K.bob(SIDE, 6, 17, -1), 17, [
    "......p..p..p..p........",
    ".....p..p..p..p.........",
    "....p..p..p..p..........",
], dy=0)
RIGHT_A = K.light(stack(SIDE), MATS)
RIGHT_B = K.light(stack(SIDE_B), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("ethereal-scorpion", build, PAL)
