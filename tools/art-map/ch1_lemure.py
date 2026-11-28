"""The lemure, 24x24, Q-27: the user's own sprite of it from the original game (Art Assets/Monster Sprites/
Lemure *.png) redrawn to the map-sprite grammar. A shambling mound of brown devil-flesh: a hump of a head with a
melting face (two hollow eyes drooping at their outer corners, a moaning open mouth), sloped shoulders, long arms
hanging away from the body with clawed hands, and a lumpy mass that spreads to the ground like a skirt. Base for
pose, proportions and walk: Shining Force II's mud man (enemies/mud-man.png, the map-size frames; D-103).

    python3 -I ch1_lemure.py            # writes out/ch1-lemure-map.png (SF2 order)
    python3 -I ch1_lemure.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402

# 6 colours, ink included: one brown flesh in four tones, as the user drew it; the hollows are ink.
PAL = {
    "#": 0x000000,
    "H": 0xD8A878,  # flesh, the lumps' lit tops
    "L": 0xB07C4C,  # flesh, lit
    "M": 0x8A5A30,  # flesh
    "D": 0x5E3818,  # flesh, shade; the lumps' seams
    "X": 0x3A2010,  # the mouth's throat
}
ORDER = K.ORDER
SHADOW = {21: (4, 20), 22: (4, 20), 23: (5, 19)}
E = K.E

# ---------------------------------------------------------------- down A (base: the mud man's down)
# The hump of a head with the melting face: hollow eyes drooping at their outer corners, the moaning mouth under
# them; sloped shoulders into the mound; big lumps of flesh with lit tops and dark seams, spreading to the ground.
DOWN_BODY = K.rows(1,
    "..........HLLLM.........",
    ".........HLLLLMM........",
    "........HLLLLLLMD.......",
    "........LL##L##MD.......",
    "........L###L###D.......",
    "........L##LLM##D.......",
    "........LLLM#MMDD.......",
    ".......HLLM#X#MDD.......",
    "......HLLMM#X#MMDD......",
    ".....HLLMMMM#MMMMDD.....",
    "......LDHLLMDHLLMDD.....",
    "......DHLLMDHLLMMD......",
    "......DLLMMDLLMMDD......",
    "......HDDDDHDDDDHD......",
    "......LLMDHLLMDLLD......",
    "......HLLMDLLMMDLMD.....",
    ".....LMMDDDDDDHLMDD.....",
    "....HLLMDHLLMDLLMDDD....",
    "....LLMDLLMMDDLMMDDD....",
    "...HLMDDLMMDDDLMDDDDD...",
    "...LMDDDMDDDDDMDDDDDD...",
)
# The arms hang away from the mound, clawed hands at the ends (the claws are split by ink).
ARMS_DOWN = K.rows(9,
    ".....HL...........MD....",
    "....HLM...........MDD...",
    "...HLM.............MDD..",
    "..HLM..............HMD..",
    ".HLLM.............HLMD..",
    ".HLLM.............LMMD..",
    ".LMDD.............MMDD..",
    ".M.M..............M.D...",
)


# up A: from behind, the head's hump smooth and lit on its crown, the lumps running up the back, the arms and
# hands at the sides.
UP_BODY = K.rows(1,
    "..........HLLLM.........",
    ".........HLLLLMM........",
    "........HLLLLLMMD.......",
    "........LLLLLLMMD.......",
    "........LLLLMMMDD.......",
    "........LDHLLMMDD.......",
    "........DHLLMMDDD.......",
    ".......HLLMMDHLMD.......",
    "......HLLMMDLLMMDD......",
    ".....HLLMMMDLMMMDD......",
)[:11] + DOWN_BODY[11:]

# right A: three-quarter, facing right. The hump leans forward with the face in its front half (one drooping
# hollow, the mouth open at the front edge); the mound's bulk sags behind; the near arm reaches forward and down,
# its hand in front of the body; the far hand shows past it, in shade.
SIDE_BODY = K.rows(1,
    "..........HLLL..........",
    ".........HLLLLMM........",
    "........HLLLLLLMM.......",
    "........LLLLL##LM.......",
    ".......HLLLLL###D.......",
    ".......LLLLMM#LMD.......",
    ".......LLMMMMM##D.......",
    "......HLLMMMM#X#D.......",
    "......LLMMMMMM##D.......",
    ".....HLLMMMMMMMDD.......",
    "....HLLDHLLMDDMDD.......",
    "....LLDHLLMMDHLMD..MMD..",
    "...HLDLLMMDDLLMDD.MMDD..",
    "...LLDLMMDHLLMMDD.D.D...",
    "...LMDHDDDLLMMDDD.......",
    "..HLMDLLMDDLMMDDDD......",
    "..LMDHLLMDLLMMDDDD......",
    "..LMDLMMDDLMMDDDDDD.....",
    ".HLMDDLMDDLMDDDLMDD.....",
    ".LMDDDMDDDMDDDMDDDD.....",
    ".MDDDMDDDDDDDDDDDDD.....",
)
ARM_SIDE = K.rows(9,
    ".........HLM............",
    "..........HLM...........",
    "...........HLM..........",
    "............HLMM........",
    ".............HLLM.......",
    ".............LLMMD......",
    ".............LMDD.......",
    ".............M.M........",
)


def shamble(rows, dx):
    """The high frame of a pair: the mound bobs 1 px up and its base, which stays on the ground, ripples dx."""
    up = G.shift(rows, 0, -1)
    base = G.shift(rows, dx, 0)
    return up[:20] + base[20:22] + up[22:]


def close_top(rows):
    """What a high frame lifts into row 0 closes in ink there, as the outline would above it."""
    return ["".join("#" if c not in ".#" else c for c in rows[0])] + list(rows[1:])


def build():
    fr = {
        "down_a": K.stack(DOWN_BODY, ARMS_DOWN),
        "down_b": close_top(K.stack(shamble(DOWN_BODY, 1), G.shift(ARMS_DOWN, 0, -1))),
        "up_a": K.stack(UP_BODY, ARMS_DOWN),
        "up_b": close_top(K.stack(shamble(UP_BODY, -1), G.shift(ARMS_DOWN, 0, -1))),
        "right_a": K.stack(SIDE_BODY, ARM_SIDE),
        "right_b": close_top(K.stack(shamble(SIDE_BODY, 1), G.shift(ARM_SIDE, 1, -1))),
    }
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-lemure-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-lemure-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
