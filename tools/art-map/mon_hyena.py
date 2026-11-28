"""The hag-hyena's 24x24 map sprite, pass 1 (Chapter 4, the portrait sitting at the Lily): an original design, drawn
as keyed grids to the map-sprite grammar. What a fallen hag becomes: a spotted hyena, its back sloping from high,
maned shoulders to a low rump, round ears, yellow hag's eyes, jaws thrown open in a laugh, a rag of plum dress still
caught round its neck. The slope and the spots set it apart from the hounds. Provenance: README.md.

    python3 -I mon_hyena.py            # writes out/mon-hyena-map.png (SF2 order)
    python3 -I mon_hyena.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 9 colours, ink included: tawny fur in three tones, the spots and mane, yellow eyes, the laughing mouth's red, the
# teeth (the highlight), and the plum rag (Greensong's dress).
PAL = {
    "#": 0x000000,
    "T": 0xE4C484,  # fur, lit
    "t": 0xA88048,  # fur
    "n": 0x5C4020,  # fur shade, the mane
    "k": 0x302014,  # spots
    "Y": 0xF8E040,  # eyes
    "R": 0xD84858,  # the mouth
    "W": 0xF4F0E0,  # teeth (the highlight)
    "D": 0x8C3468,  # the rag of dress
}
ORDER = K.ORDER
SHADOW = {21: (2, 21), 22: (1, 22), 23: (3, 20)}
MATS = [("t", "T", "n")]



def coat(g, seed):
    """More spots and a broken coat: dabs of shade and spot on the lit fur (interior pixels only)."""
    g = K.mottle(g, "T", "k", 0.10, seed)
    return K.mottle(g, "T", "t", 0.18, seed + 1)


# profile: the head forward with its jaws open, the maned neck, the back sloping down to the rump, the spots, legs
# long in front and short behind
SIDE = rows(6,
    "..............nn.nn.....",
    "..........n.n.nTnnTn....",
    ".........ntntnTTTTTTt...",
    "........ntTntDTTTTY#t...",
    ".......ntTTTtDTTTTTTTT..",
    "......ntTTkTTDDTTT#WWW#.",
    ".....ntTTTTTkTTTT#RRRR..",
    "....ntTkTTTTTTTkTt#WW#..",
    "...ntTTTTkTTTTTTtt##....",
    "..ntTTkTTTTTkTTTt.......",
    ".nnTtTTTTTttTTTt........",
    "..tTt.tt....tT.tT.......",
    "..tT..tt....tT.tT.......",
    "..tT...t....tT.tT.......",
    "..nn...nn...nn..nn......")
SIDE = coat(SIDE, 3)
SIDE_B = K.paste_rows(K.bob(SIDE, 6, 17, -1), 16, rows(16,
    "...tTt.tt...tT.tT.......",
    "....tT.t....tT.tT.......",
    "....tT.t.....tTtT.......",
    "....tT.t.....tTtT.......",
    "....nn.nn....nnnn......."))
RIGHT_A = K.light(stack(G.shift(SIDE, 0, 1)), MATS)
RIGHT_B = K.light(stack(G.shift(SIDE_B, 0, 1)), MATS)

# front: round ears, yellow eyes, the dark muzzle, the jaws thrown open in a laugh; the maned shoulders either side,
# the rag at its throat, the forelegs
FRONT = sym(4,
    "......nnn....",
    "......nTn.TTT",
    "...nn.nnTTTTT",
    "..nTtn.TTTTTT",
    "..tTkt.tTY#Tt",
    "..tTTt.tTTTnn",
    "..tkTt..t#WWW",
    "..tTTt..t#RRR",
    "..tTkt...#WWW",
    "...tTt...DDtt",
    "...tTt.ttTTTT",
    "...tTt.tkTTTt",
    "...tTt..tTtTT",
    "...tT....tTt.",
    "...tT........",
    "...tT........",
    "...nn........")
FRONT = coat(touch(FRONT, {(15, 13): "D", (16, 13): "D", (14, 14): "k", (10, 15): "k"}), 5)
DOWN_A = K.light(stack(FRONT), MATS)
DOWN_B = K.light(stack(touch(K.bob(FRONT, 4, 17, 1), {(3, 20): "n", (4, 20): "n", (19, 20): ".", (20, 20): ".",
                                                     (19, 19): "n", (20, 19): "n", (21, 20): "."})), MATS)

# behind: the round ears over the maned shoulders, the back sloping down toward us, the spots, the rump, the tail's
# dark tuft, the hind legs
BACK = sym(4,
    ".......nn....",
    ".......nTn...",
    "........nnnnn",
    "......nnTnTnT",
    ".....tTTTkTTT",
    ".....tTkTTTTT",
    "......tTTTkTT",
    "......tTkTTTT",
    ".......tTTTkT",
    ".......tTTTTT",
    "......tTTkTTn",
    "......tTt.tTn",
    "......tT...tk",
    "......tT....k",
    "......tT.....",
    "......tT.....",
    "......nn.....")
BACK = coat(touch(BACK, {(11, 6): "D", (12, 6): "D", (13, 6): "D"}), 7)
UP_A = K.light(stack(BACK), MATS)
UP_B = K.light(stack(touch(K.bob(BACK, 4, 17, 1), {(6, 20): "n", (7, 20): "n", (17, 20): ".", (18, 20): ".",
                                                  (17, 19): "n", (16, 19): "n"})), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("hyena", build, PAL)
