"""Foreman Uzoma's 24x24 map sprite, pass 1 (Chapter 5): the dwarf foreman of the Goldwarren, whose mine has gone
wrong; he keeps the camp and the rest point. A reskin of Shining Force II's Randolf, row 1 (the horned dwarf with a
shield; D-103), drawn as keyed grids to the map-sprite grammar. Light by `mon_kit.light()`. Provenance: README.md.

    python3 -I npc_uzoma.py            # writes out/npc-uzoma-map.png (SF2 order)
    python3 -I npc_uzoma.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, touch  # noqa: E402
G = K.G

# 11 colours, ink included. Shared tones: the brass of his helmet lamp and belt buckle is lit by the flame's white;
# the leather's shade is also his boots and the pick's handle in shadow. His beard is iron grey, so his head (brass
# helmet, grey beard, brown face) reads light against the ink.
PAL = {
    "#": 0x000000,
    "S": 0xB87850,  # skin, deep brown
    "s": 0x7A4A30,  # skin shade, and the brass's shade
    "W": 0xE0E0D8,  # beard, lit; the lamp's flame core (the highlight)
    "w": 0x8C8C94,  # beard; the pick's iron
    "Y": 0xE8B840,  # brass: the helmet, the lamp, the buckle; the flame
    "L": 0xA06A38,  # leather vest, the pick's handle
    "l": 0x5C3A20,  # leather shade, boots
    "C": 0x88A8D0,  # work shirt and trousers, lit
    "B": 0x5070A8,  # work shirt and trousers
    "b": 0x2C4070,  # shirt shade
}
ORDER = K.ORDER
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}
MATS = [("B", "C", "b"), ("L", "L", "l")]



def tex(g, seed):
    """Break the broad areas (cluster size): leather scuffs, grey strands in the beard, dents in the brass. Laid on
    the A frames' raw layers before the B frames are derived, so the texture rides the bob."""
    g = K.mottle(g, "L", "l", 0.3, seed)
    g = K.mottle(g, "W", "w", 0.25, seed + 1)
    return K.mottle(g, "Y", "s", 0.2, seed + 2)


# ---------------------------------------------------------------- down A (base: Randolf r1 f6, the low frame)
# A brass miner's helmet with a lit lamp on its brow, bushy grey brows, 1x2 eyes, a broad nose, a big iron-grey beard
# over his chest; a leather vest over a blue work shirt with rolled cuffs, a brass-buckled belt, blue trousers, boots.
# A pick rests on his left shoulder, the viewer's right, his hand on the haft (Randolf's shield on the other side is
# gone). The right boot steps.
FRONT = rows(2,
    "............Y...........",
    "...........YWY..........",
    "..........YYYYY.........",
    ".........YYYYYYY........",
    "........sYYYYYYYs.......",
    ".........W##S##W........",
    ".........#S#S#S#........",
    "........WWS#S#SWW.......",
    "......BBWWWSsSWWWBB.....",
    ".....BBLWWWWwWWWWLBB....",
    ".....BBL#WWwWwWW#LBB....",
    ".....BBL#LWWwWWL#LBB....",
    ".....BB#LLLWwWLLL#BB....",
    ".....SS#LLLLWLLLL#......",
    ".....s.#YYYYsYYYY#......",
    ".......BBBBB#BBBB.......",
    ".......BBBB#.BBBB.......",
    ".......llll..llll.......",
    "......lllll..llll.......",
    "......lllll.............")
FRONT = tex(FRONT, 3)
PICK = rows(3,
    ".................wwWWw..",
    "................w...L.w.",
    "....................L...",
    "....................L...",
    "....................L...",
    "....................L...",
    "....................L...",
    "....................L...",
    "....................L...",
    "....................L...",
    "....................l...",
    "....................l...")
HAND = rows(14, "...................SSs..", "....................s...")
FRONT_B = K.legs(FRONT, 19, [
    ".......llll..lllll......",
    ".......llll..lllll......",
    ".............lllll......",
], dy=-1)
DOWN_A = K.light(stack(FRONT, PICK, HAND), MATS)
DOWN_B = K.light(stack(FRONT_B, G.shift(PICK, 0, -1), G.shift(HAND, 0, -1)), MATS)

# ---------------------------------------------------------------- up A (base: Randolf r1 f0)
# From behind: the helmet's dome and the lamp's strap, the beard's sides showing past his cheeks, the vest's back
# and its seam, the pick on the viewer's left.
BACK = rows(2,
    "............Y...........",
    "...........YWY..........",
    "..........YYYYY.........",
    ".........YYYYYYY........",
    "........sYYYYYYYs.......",
    ".........wwwwwww........",
    ".........SSSSSSS........",
    "........WWSSSSSWW.......",
    "......BBWWSSSSSWWBB.....",
    ".....BBLLLLLLLLLLLBB....",
    ".....BBL#LLL#LLL#LBB....",
    ".....BBL#LLL#LLL#LBB....",
    ".....BB#LLLL#LLLL#BB....",
    "......#LLLLL#LLLLL#SS...",
    "......#YYYYYYYYYYY#.s...",
    ".......BBBBB#BBBB.......",
    ".......BBBB#.BBBB.......",
    ".......llll..llll.......",
    "......lllll..llll.......",
    "......lllll.............")
BACK = tex(BACK, 5)
BACK = touch(BACK, {(11, 8): "s", (12, 8): "s", (13, 8): "s"})
BPICK = G.mirror(PICK)
BHAND = rows(14, "..sSS...................", "...s....................")
BACK_B = K.legs(BACK, 19, [
    ".......llll..lllll......",
    ".......llll..lllll......",
    ".............lllll......",
], dy=-1)
UP_A = K.light(stack(BACK, BPICK, BHAND), MATS)
UP_B = K.light(stack(BACK_B, G.shift(BPICK, 0, -1), G.shift(BHAND, 0, -1)), MATS)

# ---------------------------------------------------------------- right A (base: Randolf r1 f2, the stride, low)
# Profile: the helmet with the lamp at its front, the brow, one eye, the broad nose, the beard jutting forward; the
# vest and shirt; the near arm its own layer, the hand on the haft at his hip, the pick's head over his shoulder
# behind him.
SIDE = rows(2,
    "..............Y.........",
    ".............YWY........",
    "..........YYYYYY........",
    ".........YYYYYYYY.......",
    "........sYYYYYYYYs......",
    ".........www#WW#S.......",
    ".........w#S#SS#S.......",
    ".........WW#WSS#SS......",
    "........WWWWWWWWs.......",
    ".......BBWWWWWW.........",
    "......BBBLWWWWW.........",
    "......BBBLLWwW..........",
    "......BBBLLLW...........",
    "......BBLLLLL...........",
    "......#YYYYYY...........",
    ".......BBBBBBB..........",
    "......BBB...BBB.........",
    ".....lll.....lll........",
    ".....llll....llll.......",
    ".....llll....llll.......")
SIDE = tex(SIDE, 7)
SPICK = rows(2,
    "..wWWww.................",
    ".w..L..w................",
    "....L...................",
    ".....L..................",
    ".....L..................",
    "......L.................",
    "......L.................",
    ".......L................",
    ".......L................",
    "........L...............",
    ".........L..............",
    "..........L.............",
    "...........l............",
    "............l...........")
SARM = rows(11,
    "........BBB.............",
    "........BBBB............",
    ".........BBB............",
    "..........BSS...........",
    "...........s............")
SIDE_B = K.legs(SIDE, 18, [
    ".......BBBBB............",
    "......lllll.............",
    "......llll.lll..........",
    "......llll.llll.........",
], dy=-1)
RIGHT_A = K.light(stack(SPICK, SIDE, SARM), MATS)
RIGHT_B = K.light(stack(G.shift(SPICK, 0, -1), SIDE_B, G.shift(SARM, 0, -1)), MATS)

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
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "npc-uzoma-map.png"))
    print("wrote", os.path.join(K.OUT, "npc-uzoma-map.png"))
