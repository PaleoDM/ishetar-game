"""The earth elemental knight's 24x24 map sprite, pass 1 (Chapter 5, the Goldwarren's deep cavern): an original design,
drawn as keyed grids to the map-sprite grammar. "Fitted stone in the shape of a knight. It waited in the wall until
the party was past." A blocky knight of fitted sandstone, every block set off by an ink mortar line: a bucket helm
with amber eyes in the visor slit, broad pauldrons, a huge stone fist (Stone Hammer) and a kite shield inlaid with
moss. Provenance: README.md.

    python3 -I mon_earth_elemental_knight.py            # writes out/mon-earth-elemental-knight-map.png (SF2 order)
    python3 -I mon_earth_elemental_knight.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, touch  # noqa: E402
G = K.G

# 6 colours, ink included: sandstone in three warm tones (lit and shade by the light pass), the moss in the shield's
# inlay and between some blocks, and the amber eyes. Warm stone, so it's apart from the gargoyle's grey and the
# elemental warrior's black slag.
PAL = {
    "#": 0x000000,
    "T": 0xE8D098,  # sandstone, lit (the highlight)
    "t": 0xB08C58,  # sandstone
    "u": 0x6C5030,  # sandstone, shade
    "m": 0x6C9C40,  # moss
    "A": 0xF8C030,  # the eyes in the visor slit
}
ORDER = K.ORDER
SHADOW = {21: (3, 20), 22: (3, 20), 23: (5, 18)}
MATS = [("t", "T", "u")]

# front: the bucket helm with its visor slit and amber eyes, a vented chin guard; broad block pauldrons; a torso of
# fitted blocks and a block belt; block legs. Its right arm ends in a huge stone fist (the viewer's left); a kite
# shield with a moss inlay on its left arm (the viewer's right), each its own layer.
BODY = rows(2,
    "..........ttttt.........",
    ".........ttttttt........",
    ".........tt#t#tt........",
    ".........#A###A#........",
    ".........ttttttt........",
    "..........t#t#t.........",
    "....ttttt#ttttt#ttttt...",
    "....tt#tt#tt#tt#tt#tt...",
    "....ttttt#ttttt#ttttt...",
    ".........ttt#ttt........",
    ".........t#ttt#t........",
    ".........ttttttt........",
    ".........#t#t#t#........",
    ".........ttttttt........",
    ".........ttt.ttt........",
    "........tttt.tttt.......",
    "........t#tt.tt#t.......",
    "........tttt.tttt.......",
    "........tttt.tttt.......",
    ".......ttttt.ttttt......",
    ".......ttttt.ttttt......")
BODY = touch(BODY, {(11, 17): "m", (14, 10): "m", (6, 9): "m"})
FIST = rows(11,
    ".....ttt................",
    ".....t#t................",
    "...tttttt...............",
    "..ttt#ttt...............",
    "..t#tt#tt...............",
    "..ttttttt...............",
    "...tt#tt................")
SHIELD = rows(10,
    "...............ttttttt..",
    "...............tmmmmmt..",
    "...............tmTTTmt..",
    "...............tmTmTmt..",
    "...............tmTTTmt..",
    "................tmmmt...",
    "................ttttt...",
    ".................ttt....",
    "..................t.....")
BODY_B = K.legs(K.bob(BODY, 2, 17, -1), 16, [
    "........tttt.tttt.......",
    "........t#tt.tt#t.......",
    "........tttt.tttt.......",
    "........tttt.tttt.......",
    ".......ttttt.ttttt......",
    ".......ttttt............",
], dy=0)
DOWN_A = K.light(stack(BODY, FIST, SHIELD), MATS)
DOWN_B = K.light(stack(BODY_B, G.shift(FIST, 0, -1), G.shift(SHIELD, 0, -1)), MATS)

# behind: the helm's back with a seam, the back plates in courses of blocks, the shield's back on the viewer's left
# and the fist on the right
BACKB = rows(2,
    "..........ttttt.........",
    ".........ttttttt........",
    ".........tt#t#tt........",
    ".........ttt#ttt........",
    ".........ttttttt........",
    "..........ttttt.........",
    "....ttttt#ttttt#ttttt...",
    "....tt#tt#t#t#t#tt#tt...",
    "....ttttt#ttttt#ttttt...",
    ".........t#ttt#t........",
    ".........ttt#ttt........",
    ".........t#ttt#t........",
    ".........#t#t#t#........",
    ".........ttttttt........",
    ".........ttt.ttt........",
    "........tttt.tttt.......",
    "........t#tt.tt#t.......",
    "........tttt.tttt.......",
    "........tttt.tttt.......",
    ".......ttttt.ttttt......",
    ".......ttttt.ttttt......")
BACKB = touch(BACKB, {(13, 16): "m", (8, 9): "m"})
BSHIELD = rows(10,
    "..ttttttt...............",
    "..t#ttt#t...............",
    "..tt#t#tt...............",
    "..ttt#ttt...............",
    "..tt#t#tt...............",
    "...ttttt................",
    "...ttttt................",
    "....ttt.................",
    ".....t..................")
BFIST = G.mirror(FIST)
BACK_B = K.legs(K.bob(BACKB, 2, 17, -1), 16, [
    "........tttt.tttt.......",
    "........t#tt.tt#t.......",
    "........tttt.tttt.......",
    "........tttt.tttt.......",
    ".......ttttt.ttttt......",
    ".......ttttt............",
], dy=0)
UP_A = K.light(stack(BACKB, BSHIELD, BFIST), MATS)
UP_B = K.light(stack(BACK_B, G.shift(BSHIELD, 0, -1), G.shift(BFIST, 0, -1)), MATS)

# profile: the shield's rim showing behind it, the helm with its slit and one amber eye at the front, the block
# torso, the near arm its own layer with the huge fist swung forward; the legs stride
SSHIELD = rows(9,
    "......tt................",
    ".....tmmt...............",
    ".....tmmt...............",
    ".....tmmt...............",
    ".....tmmt...............",
    "......tt................")
SIDEB = rows(2,
    "..........tttt..........",
    ".........tttttt.........",
    ".........tt#ttt.........",
    ".........t####A#........",
    ".........tttttt.........",
    "..........t#tt..........",
    "........ttt#ttttt.......",
    ".......ttt#tt#tttt......",
    ".......tttt#tttttt......",
    "........tttt#ttt........",
    "........t#tttt#t........",
    "........tttttttt........",
    "........#t#t#t#t........",
    "........tttttttt........",
    "........ttt..ttt........",
    ".......tttt...ttt.......",
    ".......t#tt...tt#t......",
    "......tttt.....tttt.....",
    "......tttt.....tttt.....",
    ".....ttttt.....ttttt....",
    ".....ttttt.....ttttt....")
SFIST = rows(10,
    "..........ttt...........",
    "..........t#t...........",
    "...........ttt..........",
    "............ttttt.......",
    "...........tt#tttt......",
    "...........tt#t#tt......",
    "............ttttt.......")
SIDE_B = K.legs(K.bob(SIDEB, 2, 16, -1), 15, [
    "........ttt.ttt.........",
    "........tttt.ttt........",
    "........t#tt.t#tt.......",
    ".......tttt..tttt.......",
    ".......tttt..tttt.......",
    "......ttttt..ttttt......",
    "......ttttt..ttttt......",
], dy=0)
RIGHT_A = K.light(stack(SSHIELD, SIDEB, SFIST), MATS)
RIGHT_B = K.light(stack(G.shift(SSHIELD, 0, -1), SIDE_B, G.shift(SFIST, 0, -1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("earth-elemental-knight", build, PAL)
