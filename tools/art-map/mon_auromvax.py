"""The auromvax's 24x24 map sprite, pass 1 (Chapter 5, the Goldwarren's deep cavern): an original design, drawn as
keyed grids to the map-sprite grammar. "A golden metal-eater, thought extinct. What it eats, it bursts into raw
magic." A golden pangolin of overlapping scales with a long toothed snout, two feathered antennae that taste for
metal, a heavy tail, and sparks of raw magic at the antennae's tips. Provenance: README.md.

    python3 -I mon_auromvax.py            # writes out/mon-auromvax-map.png (SF2 order)
    python3 -I mon_auromvax.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 7 colours, ink included: gold in three tones (lit and shade by the light pass), the raw magic's magenta and cyan,
# and white for the eye and the teeth.
PAL = {
    "#": 0x000000,
    "Y": 0xF8E878,  # gold, lit
    "g": 0xD8A030,  # gold
    "b": 0x8C5818,  # gold, shade
    "M": 0xF048C8,  # raw magic
    "C": 0x70E8F0,  # raw magic
    "W": 0xFFFFF0,  # the eye, the teeth (the highlight)
}
ORDER = K.ORDER
SHADOW = {20: (3, 20), 21: (2, 21), 22: (3, 20), 23: (5, 18)}
MATS = [("g", "Y", "b")]


def scales(g, where=lambda x, y: True):
    """Overlapping scales as a system: an ink point on every other row, every fourth column, staggered by two each
    course. The light pass then lights the pixel below and right of each point and shades the one above and left,
    so each point reads as a scale's edge."""
    g = [list(r) for r in G.norm(g)]
    src = [r[:] for r in g]
    for y in range(1, 23):
        for x in range(1, 23):
            if src[y][x] != "g" or y % 2 or not where(x, y):
                continue
            if (x + (y // 2) % 2 * 2) % 4 == 0 and all(src[y + dy][x + dx] == "g" for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                g[y][x] = "#"
    return ["".join(r) for r in g]


# front: the snout coming at you with its teeth, the eyes either side of it, the feathered antennae curving up with
# raw magic sparking at their tips; the round scaled body spreading behind; short clawed legs at the sides
FRONT = sym(6,
    "........M....",
    ".........g...",
    "........g.g..",
    ".........g.gg",
    ".....gggggggg",
    "....ggggggWgg",
    "...gggggggggg",
    "...gggggggg#g",
    "..ggggggggWW#",
    "..gggggggg###",
    "..gggggggggWg",
    "...ggggggggg.",
    "...gg.gg.....",
    "...bb.bb.....")
FRONT = touch(FRONT, {(16, 6): "C", (8, 6): "M"})
FRONT = scales(FRONT, lambda x, y: x < 8 or x > 16 or y < 12)
FRONT_B = touch(K.bob(FRONT, 6, 18, -1), {(8, 5): ".", (16, 5): ".", (7, 5): "C", (17, 6): "M"})
DOWN_A = K.light(stack(FRONT), MATS)
DOWN_B = K.light(stack(FRONT_B), MATS)

# behind: the scaled dome of its back, the antennae's tips over the top, the heavy tail coming toward you and curling
# at the bottom, the hind legs either side
BACK = sym(6,
    "........M....",
    ".........g...",
    "........g.g..",
    ".........g.gg",
    ".....gggggggg",
    "....ggggggggg",
    "...gggggggggg",
    "...gggggggggg",
    "..ggggggggggg",
    "..ggggggggggg",
    "..gggggggg#gg",
    "...gg.gggg#gg",
    "...gg.....ggg",
    "...bb.....ggg",
    "...........gg")
BACK = touch(BACK, {(16, 6): "C", (8, 6): "M"})
BACK = scales(BACK)
UP_A = K.light(stack(BACK), MATS)
UP_B = K.light(stack(touch(K.bob(BACK, 6, 18, -1), {(8, 5): ".", (16, 5): ".", (7, 5): "C", (17, 6): "M"})), MATS)

# profile: the high arched back of overlapping scales, the head low at the front with a white eye and a long snout
# open on its teeth, the antennae curving forward with sparks at their tips, short legs, the heavy tail sweeping down
# behind
SIDE = rows(7,
    "................M.C.....",
    "...............g...g....",
    "................g.g.....",
    "........ggggg....gg.....",
    "......gggggggg..gggg....",
    ".....gggggggggggggWgg...",
    "....gggggggggggggggggg..",
    "...ggggggggggggggg#WWW..",
    "..gggggggggggggggggb....",
    ".ggg.ggggggggggggg......",
    ".gg...gg..gg..ggg.......",
    ".g....gg..gg..gg........",
    ".gg...bb..bb..bb........")
SIDE = scales(SIDE, lambda x, y: x < 15)
SIDE_B = K.legs(touch(K.bob(SIDE, 7, 17, -1), {(16, 6): ".", (18, 6): ".", (17, 6): "C", (19, 7): "M"}), 17, [
    ".gg..gg..gg..ggg........",
    ".g...gg..gg..gg.........",
    ".gg..bb..bb..bb.........",
], dy=0)
RIGHT_A = K.light(stack(SIDE), MATS)
RIGHT_B = K.light(stack(SIDE_B), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("auromvax", build, PAL)
