"""The ghoul's 24x24 map sprite, pass 1 (Chapter 2, the Braided Stream): an original design, drawn as keyed grids to
the map-sprite grammar. One of Kareth's banner dead: a gaunt, pallid corpse crouched low, its head hung between
hunched shoulders, long arms dragging their claws on the ground, ribs showing, the rag of a crimson tabard at its
waist. The ghast stands upright beside it, so the two read apart. Provenance: README.md.

    python3 -I mon_ghoul.py            # writes out/mon-ghoul-map.png (SF2 order)
    python3 -I mon_ghoul.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym  # noqa: E402

# 8 colours, ink included: pallid grave-green skin in three tones, Kareth's crimson (the banner rag) in two, the
# eyes' glow, and bone for the claws and teeth (the highlight).
PAL = {
    "#": 0x000000,
    "S": 0xD0E0B0,  # skin, lit
    "s": 0x90A47C,  # skin
    "k": 0x4C5C44,  # skin shade
    "R": 0xB82C3C,  # the banner's crimson
    "r": 0x5C1820,  # crimson shade
    "Y": 0xF8E858,  # eyes
    "W": 0xF4F0E4,  # claws, teeth (the highlight)
}
ORDER = K.ORDER
SHADOW = {21: (4, 20), 22: (3, 21), 23: (5, 19)}
MATS = [("s", "S", "k"), ("R", "R", "r")]

# front: shoulders hunched above the hung head, arms to the ground either side, ribs, the rag, bent legs
DOWN_A = K.light(sym(6,
    "....sss......",
    "...sssss..sss",
    "...ssss#.ssss",
    "..ssss#..sY#s",
    "..sss#...sW#W",
    "..sss#....#ss",
    "..ss#...#ssss",
    "..ss#..s#s#s#",
    "..ss#..ss#s#s",
    "..ss#..#RRRRR",
    "..ss#..RrRrRr",
    "..ss#..ss.r.r",
    "..ss#.ss.....",
    ".W#W..ss.....",
    ".W.W..ss.....",
    ".....WsW....."), MATS)
DOWN_B = K.light(K.paste_rows(K.bob(DOWN_A, 6, 17, 1), 18, sym(18,
    "..ss#.ss.....",
    "..ss..ss.....",
    ".W#W.WsW.....",
    ".W.W........."))[:], MATS)

# behind: the bald crown low between the shoulder blades, the spine knuckled down the back, the rag, the legs
UP_A = K.light(sym(6,
    "....sss......",
    "...sssss..sss",
    "...ssss#.ssss",
    "..ssss#..ssss",
    "..sss#...ssss",
    "..sss#....#ss",
    "..ss#..ss#ss#",
    "..ss#..ss#s#s",
    "..ss#..ss#ss#",
    "..ss#..#RRRRR",
    "..ss#..RrRRrR",
    "..ss#..ss.r.r",
    "..ss#.ss.....",
    ".W#W..ss.....",
    ".W.W..ss.....",
    ".....sss....."), MATS)
UP_B = K.light(K.paste_rows(K.bob(UP_A, 6, 17, 1), 18, sym(18,
    "..ss#.ss.....",
    "..ss..ss.....",
    ".W#W.sss.....",
    ".W.W........."))[:], MATS)

# profile: the hunched back, the head jutting forward low, the near arm hanging to the ground in front, legs bent
BODY = rows(7,
    "........SSs.............",
    ".......SSsss............",
    "......SSsssss...........",
    "......Sssss#sssss.......",
    "......sss#ssssss........",
    "......ss#sssss..........",
    "......sss#ss#...........",
    ".......RRRRRR...........",
    ".......RrRrRrr..........",
    ".......ss..sss..........",
    "......ss.....ss.........",
    "......ss....ss..........",
    "......ss...ss...........",
    ".....ss....ss...........",
    ".....WWs...sWWW.........")
HEAD = rows(9,
    "................SSs.....",
    "...............SSsss....",
    "...............SssY#s...",
    "................sW#W#...",
    "................ss##....")
NEAR_ARM = rows(10,
    "..........ss............",
    "..........sss...........",
    "...........ss...........",
    "...........ss...........",
    "............ss..........",
    "............ss..........",
    ".............ss.........",
    ".............ss.........",
    ".............ss.........",
    "..............ss........",
    ".............W.sW.......",
    ".............W..W.......")
RIGHT_A = K.light(stack(BODY, HEAD, NEAR_ARM), MATS)
# B: the gather, 1 px higher: the legs together under the body, the arm swung back a column
LEGS_B = rows(16,
    ".......ss..ss...........",
    ".......ss..ss...........",
    ".......ss.ss............",
    ".......ss.ss............",
    ".......ss.ss............",
    "......WWsWWW............")
RIGHT_B = K.light(stack(K.G.paste(K.cut(K.G.shift(BODY, 0, -1), 16), LEGS_B), K.G.shift(HEAD, 0, -1),
                        K.cut(K.G.shift(NEAR_ARM, -1, -1), 21)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    out = {}
    for k, v in FRAMES.items():
        out[k] = v if k.startswith("right") else K.stack(v)
    return K.finish(out, SHADOW)


if __name__ == "__main__":
    K.cli("ghoul", build, PAL)
