"""The imp, 24x24, Q-27: the user's own sprite of it from the original game (Art Assets/Monster Sprites/Imp *.png)
redrawn to the map-sprite grammar. A small hovering devil with pale teal skin: a big bald head with long pointed ears
swept out and up, yellow eyes with black pupils under a wicked brow, a wide toothy grin, a skinny body, clawed hands
and dangling legs, two pairs of insect wings, white with lavender veins. It flies: its shadow lies apart on the
ground. Base for pose, proportions and the hover: Shining Force II's fairy (the NPC sheet, band 4, the winged
figure at x 195-224; D-103).

    python3 -I ch1_imp.py            # writes out/ch1-imp-map.png (SF2 order)
    python3 -I ch1_imp.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402

# 8 colours, ink included.
PAL = {
    "#": 0x000000,
    "L": 0xA4DCD4,  # skin, lit (a pale blue teal, as the user drew it)
    "M": 0x6CA8B0,  # skin
    "D": 0x3C6478,  # skin, shade
    "Y": 0xF8E040,  # the eyes
    "W": 0xF4F0FC,  # wings; teeth
    "v": 0xB49CD8,  # the wings' veins, lavender
    "w": 0xD4CCE8,  # wings, the far membrane
}
ORDER = K.ORDER
SHADOW = {22: (8, 16), 23: (9, 15)}  # it hovers: the shadow is apart from the feet
E = K.E

# ---------------------------------------------------------------- down A (base: the fairy's down)
# The head: a big bald dome, the ears swept out and up from its sides; the brows slant down to the nose over yellow
# eyes with their pupils turned in; the grin is a row of teeth split by ink. A skinny body, the arms bent with the
# claws out at the hips, the legs dangling with pointed feet.
DOWN_BODY = K.rows(2,
    ".........LLLLLM.........",
    "........LLLLLLLM........",
    "........LLLLLLLMM.......",
    "..LM....LLLLLLLMM....MD.",
    "...LMMD.L##LLM##M.MMDD..",
    ".....LM#LY#LLM#YM#MD....",
    "........LYYLMMYYM.......",
    "........LLLLDMMMM.......",
    "........L#W#W#W#M.......",
    "........LL#####MD.......",
    ".........LLLMMD.........",
    "........LLLMMMDD........",
    ".......LM.LLMMD.MD......",
    ".......LM.LLMMD.MD......",
    "......LM..LMMDD..MD.....",
    "......M.M.LM.MD.M.D.....",
    "..........LM.MD.........",
    "..........LM.MD.........",
    ".........LM...MD........",
)
# The wings, behind: the long upper pair rise past the ears, the short lower pair angle down to the hips.
WING_UP_L = K.rows(1,
    ".WWW....",
    ".WWvWW..",
    ".WvWWWW.",
    "..WWvWWW",
    "...WWWvW",
    ".....WWW",
)
WING_LO_L = K.rows(13,
    ".....WWW",
    "...WWWvW",
    ".WWWvWW.",
    ".WvWWW..",
    ".WWW....",
)


def pair(left):
    """A wing and its mirror: the left one drawn by hand in columns 0-7, the right one its mirror."""
    l = G.norm(left)
    return G.paste(l, G.mirror(l))


WINGS_DOWN = G.paste(pair(WING_UP_L), pair(WING_LO_L))


# up A: from behind, the bald dome, the ears out at its sides, the nape and the spine, the claws and the feet;
# the wings spread from the shoulder blades.
UP_BODY = K.rows(2,
    ".........LLLLLM.........",
    "........LLLLLLLM........",
    "........LLLLLLMMM.......",
    "..LM....LLLLLLMMM....MD.",
    "...LMMD.LLLLLMMMM.MMDD..",
    ".....LM#LLLLMMMM#MD.....",
    "........LLLMMMMMD.......",
    "........LLMMMMMDD.......",
    "........MMMMMMDDD.......",
    ".........DMMMDDD........",
    "..........#MD#..........",
    "........LLLDMMDD........",
    ".......LM.LLDMD.MD......",
    ".......LM.LLDMD.MD......",
    "......LM..LMDDD..MD.....",
    "......M.M.LM.MD.M.D.....",
    "..........LM.MD.........",
    "..........LM.MD.........",
    ".........LM...MD........",
)

# right A: three-quarter, facing right, leaning into its flight. The dome with the face in its front half: one
# yellow eye under the brow, the long pointed nose, the grin at the front; the near ear swept back; the arms reach
# forward with their claws, the legs trail back; the near wings spread back from the shoulder, the far pair's tips
# show above and below them.
SIDE_BODY = K.rows(2,
    "..........LLLLL.........",
    ".........LLLLLLM........",
    "........LLLLLLLMM.......",
    "..LMM...LLLLL##MM.......",
    "...LMMD.LLLLLY#MD.......",
    ".....LMMLLLLLYYMMM......",
    "........LLLLLLMMLL......",
    "........LLLLL#W#W#......",
    "........DLLLLL####......",
    ".........LLLMMD.........",
    "..........LLMMD.........",
    ".........LLLMMMD........",
    ".........LLMMMD.LMD.....",
    ".........LMMMD...LMD....",
    "........LMMMD....M.M....",
    "........LMMD............",
    ".......LMD.LM...........",
    ".......LM..LM...........",
    "......LM..LM............",
)
SIDE_W_UP = G.paste(K.rows(0,
    "....ww..................",
    "....wvw.................",
    "....wwvw................",
    ".......w................",
), K.rows(1,
    ".WWW....",
    ".WWvWW..",
    ".WvWWWW.",
    "..WWvWWW",
    "...WWWvWW",
    ".....WWWW",
    ".......WW",
    "........W",
))
SIDE_W_LO = K.rows(13,
    "........W",
    ".....WWWW",
    "...WWWvW.",
    ".WWWvWW..",
    ".WvWWW...",
    ".WWW..ww.",
    "......wvw",
    ".......ww",
)
WINGS_SIDE = G.paste(SIDE_W_UP, SIDE_W_LO)

# The B frames: it bobs 1 px up and its wings beat, the upper pair swung down level, the lower pair up.
WING_UP_L_B = K.rows(2,
    ".WW.....",
    ".WWWW...",
    ".WvWWWW.",
    "..WWWvWW",
    "....WWWW",
)
WING_LO_L_B = K.rows(12,
    ".....WWW",
    "..WWWWvW",
    ".WWvWWW.",
    ".WWW....",
)
WINGS_DOWN_B = G.paste(pair(WING_UP_L_B), pair(WING_LO_L_B))


def up1(rows):
    return G.shift(G.norm(rows), 0, -1)


def build():
    fr = {
        "down_a": K.stack(WINGS_DOWN, DOWN_BODY),
        "down_b": K.stack(WINGS_DOWN_B, up1(DOWN_BODY)),
        "up_a": K.stack(WINGS_DOWN, UP_BODY),
        "up_b": K.stack(WINGS_DOWN_B, up1(UP_BODY)),
        "right_a": K.stack(WINGS_SIDE, SIDE_BODY),
        "right_b": K.stack(G.paste(G.shift(SIDE_W_UP, 0, 1), G.shift(SIDE_W_LO, 0, -2)), up1(SIDE_BODY)),
    }
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-imp-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-imp-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
