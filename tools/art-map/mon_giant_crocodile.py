"""The giant crocodile's 24x24 map sprite, pass 1 (Chapter 3, the Myreshade River): an original design, drawn as
keyed grids to the map-sprite grammar. A long, low river-lurker: in profile it fills the frame from tail to snout, a
row of ink-studded scutes down its back, a yellow eye on a bump, jagged teeth along a long jaw, short splayed legs.
From the front it is a wide flat snout with eye bumps; from behind, scutes down to a tapering tail. Provenance:
README.md.

    python3 -I mon_giant_crocodile.py            # writes out/mon-giant-crocodile-map.png (SF2 order)
    python3 -I mon_giant_crocodile.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym  # noqa: E402
G = K.G

# 9 colours, ink included: river-mud olive in three tones, the cream belly in two, a yellow eye, teeth and claws
# (the highlight), and the mouth's red.
PAL = {
    "#": 0x000000,
    "G": 0xB0BC64,  # hide, lit
    "g": 0x6C7C34,  # hide
    "k": 0x38441C,  # hide shade, the scutes' bumps
    "Y": 0xE8DC98,  # belly, lit
    "y": 0xA89858,  # belly
    "E": 0xF8D020,  # the eye
    "W": 0xF8F4E0,  # teeth, claws (the highlight)
    "M": 0xC84848,  # the mouth
}
ORDER = K.ORDER
SHADOW = {21: (2, 21), 22: (1, 22), 23: (3, 20)}
MATS = [("g", "G", "k"), ("y", "Y", "y")]

# profile: tail to the left, scutes along the back, the eye on its bump, the long toothed jaw to the right
BODY_SIDE = rows(12,
    ".......k.k.k.k.k..kE....",
    "....ggggggggggggggggg...",
    "..gggg#g#g#g#g#ggggggggg",
    "ggggggggggggggggggW#W#W#",
    ".gkkYYYYYYYYYYYYkMMMMMk.",
    "...kkyyyyyyyyykkW#W#W#..",
    ".....kkkkkkkkkkkkkkkk...")
LEGS_SIDE_A = rows(19, ".....gg.......gg........", "....ggg......ggg........", "...WWW......WWW.........")
LEGS_SIDE_B = rows(19, "......gg......gg........", "......ggg.....ggg.......", "......WWW.....WWW.......")
RIGHT_A = K.light(stack(G.paste(BODY_SIDE, LEGS_SIDE_A)), MATS)
RIGHT_B = K.light(stack(G.paste(K.touch(BODY_SIDE, {(0, 15): ".", (0, 14): ".", (1, 14): "g", (0, 13): "g"}),
                                LEGS_SIDE_B)), MATS)

# front: the scuted back running away up the frame, eye bumps, the long snout coming at us down the frame with teeth
# jutting from both edges and two nostrils at the tip, the forelegs splayed out to the sides
FRONT = sym(5,
    "..........ggg",
    ".........g#g#",
    "........gg#g#",
    "....ggggggggg",
    "..ggg..kEkggg",
    ".ggg...gggggg",
    "WWW....Gggggg",
    "........ggggg",
    "........Wgggg",
    "........ggggg",
    ".........Wggg",
    ".........gggg",
    ".........Wggg",
    "..........g#g",
    "..........ggg",
    "...........yy")
DOWN_A = K.light(stack(FRONT), MATS)
DOWN_B = K.light(stack(K.touch(FRONT, {(0, 11): ".", (1, 11): ".", (2, 11): ".", (1, 10): "W", (2, 10): "W", (3, 10): "W",
                                       (22, 11): ".", (21, 11): ".", (20, 11): "g", (22, 12): "W", (21, 12): "W",
                                       (23, 12): "W"})), MATS)

# behind: the head small and far, the scutes in cross bands down the back, four legs splayed, the tail tapering toward
# us and swinging to one side
BACK = sym(3,
    "..........ggg",
    ".........kgggk"[:13],
    "..........ggg",
    "........ggggg",
    "....gggggg#gk",
    "..ggg..gggggg",
    ".WWW...ggg#gk",
    ".......gggggg",
    "....gggggg#gk",
    "..ggg...ggggg",
    ".WWW....gg#gk",
    "........ggggg",
    ".........g#gk",
    ".........gggg",
    "..........g#k",
    "..........ggg",
    "...........gg",
    "...........gg")
BACK = BACK[:17] + [G.shift(BACK, 1, 0)[17], G.shift(BACK, 2, 0)[18], G.shift(BACK, 3, 0)[19],
                    G.shift(BACK, 4, 0)[20]] + BACK[21:]
UP_A = K.light(stack(BACK), MATS)
UP_B = K.light(stack(K.touch(BACK[:17] + [G.shift(BACK, -1, 0)[17], G.shift(BACK, -2, 0)[18], G.shift(BACK, -3, 0)[19],
                                          G.shift(BACK, -4, 0)[20]] + BACK[21:],
                             {(1, 9): ".", (2, 9): ".", (3, 9): ".", (1, 8): "W", (2, 8): "W", (3, 8): "W", (4, 8): "g"})), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish({k: G.shift(v, 0, 1) if not k.startswith("right") else v for k, v in FRAMES.items()}, SHADOW)


if __name__ == "__main__":
    K.cli("giant-crocodile", build, PAL)
