"""The peryton's 24x24 map sprite, pass 1 (Chapter 7, B14 `night-siege`): an original design, drawn as keyed grids to the
map-sprite grammar. "A stag with a bird's wings and a man's shadow. It takes hearts, and it does not care whose." A
stag's head and antlers and its forelegs with their hooves, on a great bird's body: feathered wings, a fan of tail
feathers, talons tucked under. It flies: it hovers over its shadow, and its walk is a wingbeat (A, wings up and out;
B, wings down, the body 1 px higher). Provenance: README.md.

    python3 -I mon_peryton.py            # writes out/mon-peryton-map.png (SF2 order)
    python3 -I mon_peryton.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, sym, touch  # noqa: E402
G = K.G


def stack(*layers):
    """mon_kit.stack with every layer drawn a row lower than its grid, so the antler tips keep their ink at the top."""
    return K.stack(*[G.shift(G.norm(l), 0, 1) for l in layers])

# 9 colours, ink included, after the game's placeholder for it (tawny browns, a pale buff, old bone). The feathers and
# the deer's coat share the browns; the buff is the muzzle, the throat and the chest; the bone is the antlers and the
# talons; the eyes burn red (it takes hearts).
PAL = {
    "#": 0x000000,
    "Q": 0xC89858,  # tawny, lit
    "P": 0x8C6430,  # tawny: coat and feathers
    "p": 0x543818,  # tawny, shade; the hooves
    "R": 0xF0D8A0,  # buff: muzzle, throat, chest
    "N": 0xF8F0D8,  # bone, lit (the highlight)
    "B": 0xC8B080,  # bone: antlers, talons
    "b": 0x847048,  # bone, shade
    "E": 0xE83828,  # the eyes
}
ORDER = K.ORDER
SHADOW = {21: (7, 17), 22: (6, 18), 23: (8, 16)}
MATS = [("P", "Q", "p"), ("B", "N", "b")]

# ---------------------------------------------------------------- down (front)
# The stag's head: antlers branching up and out, ears out under them, red eyes at the sides of a long face that narrows
# to a buff muzzle with two nostrils. A buff throat and chest; the wings spread out to the sides, the leading edge lit,
# ink lines between the coverts and the long primaries; the deer's forelegs hang to small dark hooves.
HEAD = sym(0,
    "....N........",
    "..N.B..N.....",
    "...BB.B......",
    "....BBB......",
    "......BB.....",
    ".....pP.BPPPQ",
    "....pPP#EPPPQ",
    ".......#PPRRR",
    "........#PRRR",
    ".........#R#R",
)
BODY = sym(10,
    ".........RRRR",
    "........RRRRR",
    "........RRRRR",
    "........PRRRR",
    "........PPRRR",
    ".........PPPP",
    "..........P#P",
    "..........P..",
    "..........p..",
)
WING_UP = sym(5,
    "Q............",
    "PQ...........",
    "PPQ..........",
    "PPPQQ........",
    "#PPPPQQ......",
    "P#PPPPPQ.....",
    "PP#PP#PPP....",
    "P#PP#PP#P....",
    "#PP#PP#......",
    "P.P#P........",
)
WING_DOWN = sym(9,
    "....QQQQ.....",
    "..QQPPPPQ....",
    ".QPPPPPPP....",
    "QPP#PP#PP....",
    "P#PP#PP#P....",
    "#PP#PP#P.....",
    "P#P#PP#......",
    "P.P.#P.......",
    "....P........",
)
# the wings stop at columns 2 and 22, so both tips keep their ink inside the frame
WING_UP = [".." + r[2:23] + "." for r in WING_UP]
WING_DOWN = [".." + r[2:23] + "." for r in WING_DOWN]
DOWN_A = K.light(stack(BODY, WING_UP, HEAD), MATS)
DOWN_B = K.light(stack(G.shift(BODY, 0, -1), G.shift(WING_DOWN, 0, -1), G.shift(HEAD, 0, -1)), MATS)

# ---------------------------------------------------------------- up (behind)
# The antlers from behind over the back of the head and its ears, the wings spread showing their lit backs, the
# feathered back, and the fan of tail feathers at the bottom; the hooves hang just below the fan.
BHEAD = sym(0,
    "....N........",
    "..N.B..N.....",
    "...BB.B......",
    "....BBB......",
    "......BB.....",
    ".....pP.BPPPQ",
    "....pPP#PPPPP",
    ".......#PPPPP",
    "........#PPPP",
    ".........PPPP",
)
BBODY = sym(10,
    ".........PPPP",
    "........PPPPP",
    "........PP#PP",
    "........PPP#P",
    ".........PPPP",
    ".........P#P#",
    ".........P#P#",
    "..........p.p",
)
BBODY = touch(BBODY, {(12, 14): "Q", (12, 15): "P"})
BWING_UP = WING_UP
BWING_DOWN = WING_DOWN
UP_A = K.light(stack(BBODY, BWING_UP, BHEAD), MATS)
UP_B = K.light(stack(G.shift(BBODY, 0, -1), G.shift(BWING_DOWN, 0, -1), G.shift(BHEAD, 0, -1)), MATS)

# ---------------------------------------------------------------- right (profile)
# Facing right: the stag's head forward with the antlers swept back and up, an ear behind them, a red eye, the long
# buff muzzle; the bird's body level, a buff chest; the near wing (its own layer) raised up and back over the body (A)
# or swept down (B); the fan of tail feathers behind; the forelegs hanging under the chest, the talons tucked.
SHEAD = rows(0,
    "........N.N.............",
    ".......N.B.B.N..........",
    "........BBB.B...........",
    "..........BBB...........",
    "...........BPPP.........",
    "..........pPPPPQ........",
    "...........P#EPPQ.......",
    "............PPPRRRR.....",
    "............PPRR#RR.....",
    "...........PPRRRR.......",
)
SBODY = rows(10,
    "..........PPRRR.........",
    "......PPPPPPRRRR........",
    "...PPPPPPPPPRRRR........",
    "..PPP#PPPPPPPRR.........",
    "...PP#.PPPPPPP..........",
    "..........BB.P#P........",
    "..........b..P..P.......",
    ".............p..p.......",
)
SWING_UP = rows(2,
    "..Q.....................",
    "..PQ....................",
    "..PPQ...................",
    "...PPQ..................",
    "...P#PQ.................",
    "....PP#Q................",
    "....P#PPQ...............",
    ".....PP#PQQ.............",
    "......PPPPPQ............",
    ".......PPPPPP...........",
    "........PPPPP...........")
SWING_DOWN = rows(10,
    "......QQQQQQ............",
    ".....QPPPPPPQ...........",
    ".....PP#PP#PP...........",
    "......P#PP#PP...........",
    "......#PP#PP............",
    ".......P#PP.............",
    ".......#P#..............",
    "........P...............")
RIGHT_A = K.light(stack(SBODY, SHEAD, SWING_UP), MATS)
RIGHT_B = K.light(stack(G.shift(SBODY, 0, -1), G.shift(SHEAD, 0, -1), G.shift(SWING_DOWN, 0, -1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("peryton", build, PAL)
