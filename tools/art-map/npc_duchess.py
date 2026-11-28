"""Duchess Lyla O'Rin's 24x24 map sprite, pass 1 (Chapter 5): the Duchess of Emberspost, "a woman with a poisoned cup
and a plan". A reskin of Shining Force II's Karna, row 1 (the long-robed woman; D-103), drawn as keyed grids to the
map-sprite grammar, the face built the Lyra A way. The robe's light is `mon_kit.light()`. Provenance: README.md.

    python3 -I npc_duchess.py            # writes out/npc-duchess-map.png (SF2 order)
    python3 -I npc_duchess.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, touch  # noqa: E402
G = K.G

# 11 colours, ink included. Shared tones: the skin's shade is also the gold's (SF2 shares its orange the same way);
# the crimson runs three tones (lit, mid, shade) by the light pass. Her dark hair has a plum sheen and a gold coronet
# across it, so her head stays lighter than the outline.
PAL = {
    "#": 0x000000,
    "S": 0xE0B088,  # skin
    "s": 0xA86C40,  # skin shade, and the gold's shade
    "h": 0x4A2440,  # hair, plum-black
    "H": 0x8A4E7A,  # hair, lit
    "R": 0xB02838,  # the gown, crimson
    "Q": 0xE05868,  # crimson, lit
    "r": 0x681828,  # crimson, shade
    "Y": 0xF0C048,  # gold: the coronet, neckline, girdle, cuffs and the cup
    "W": 0xF8F0E0,  # pearls (the highlight)
    "g": 0x80D040,  # what is in the cup
}
ORDER = K.ORDER
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}
MATS = [("R", "Q", "r")]

# ---------------------------------------------------------------- down A (base: Karna r1 f6, the low frame)
# Dark hair up in a bun (a lit arc on the crown, no checker) under a gold coronet with a pearl, a curl at each temple, Lyra A's face; a crimson gown with
# puffed sleeves, a gold neckline strung with pearls, gold lacing down the bodice and a gold girdle; gold cuffs; the
# skirt belled out to the ground in folds. The cup (gold, something green in it) hangs from her right hand, the viewer's left,
# where Karna's staff was on the other side. The right shoe shows under the hem.
FRONT = rows(1,
    "........................",  # row 1 left clear so the B frames' 1 px lift keeps an outline above the bun
    "..........hHHHh.........",
    ".........hHHHHHh........",
    "........hYYYWYYYh.......",
    "........hH##S##Hh.......",
    "........h#S#S#S#h.......",
    ".........#S#s#S#........",
    "......RRRR#sSs#RRRR.....",
    ".....RRR#YWYWYWY#RRR....",
    ".....RRR#RRRYRRR#RRR....",
    ".....RRR#RRR#RRR#RRR....",
    ".....YYY#RRRYRRR#YYY....",
    "......SS#YYsYsYY#SS.....",
    "......s.RRRRRRRRR.s.....",
    ".......RRRR#R#RRRR......",
    ".......RRR#RRR#RRR......",
    "......RRRR#RR#R#RRR.....",
    "......RRR#RRR#RR#RR.....",
    "....RRRRR#RRR#RRR#RRR...",
    "...RRRRR#RRRR#RRRR#RRRR.",
    ".........ss.............")
CUP = rows(10,
    "..YgY...................",
    "..sYs...................",
    "...Y....................",
    "..sYs...................")
FRONT_B = K.legs(FRONT, 19, [
    "....RRRRR#RRR#RRR#RRR...",
    "...RRRRR#RRRR#RRRR#RRRR.",
    "..............ss........",
], dy=-1)
DOWN_A = K.light(stack(FRONT, CUP), MATS)
DOWN_B = K.light(stack(FRONT_B, G.shift(CUP, 0, -1)), MATS)

# ---------------------------------------------------------------- up A (base: Karna r1 f0)
# From behind: the bun and the back of the coronet, the hair gathered up to the nape, the gown's back laced in gold,
# the cup in her right hand (now the viewer's right), the skirt spreading into a short train.
BACK = rows(1,
    "........................",
    "..........hHHHh.........",
    ".........hHHHHHh........",
    "........hYYYYYYYh.......",
    "........hHHH#HHHh.......",
    "........hhHh#hHhh.......",
    ".........hhh#hhh........",
    "......RRRRhhhhRRRR......",
    ".....RRR#RRR#RRR#RRR....",
    ".....RRR#RRYRYRR#RRR....",
    ".....RRR#RRR#RRR#RRR....",
    ".....YYY#RRYRYRR#YYY....",
    "......SS#YYsYsYY#SS.....",
    "......s.RRRRRRRRR.s.....",
    ".......RRRR#R#RRRR......",
    ".......RRR#RRR#RRR......",
    "......RRRR#RR#R#RRR.....",
    ".....RRRR#RRR#RR#RRR....",
    "....RRRRR#RRR#RRR#RRR...",
    "....RRRR#RRRR#RRRR#RR...",
    "........................")
BACK_B = K.legs(BACK, 19, [
    "....RRRRR#RRR#RRR#RRR...",
    "....RRRR#RRRR#RRRR#RR...",
], dy=-1)
BACK_CUP = G.shift(G.mirror(CUP), 1, 0)  # mirrored about 11.5, so a column over to sit by her hand
UP_A = K.light(stack(BACK, BACK_CUP), MATS)
UP_B = K.light(stack(BACK_B, G.shift(BACK_CUP, 0, -1)), MATS)

# ---------------------------------------------------------------- right A (base: Karna r1 f2, the stride, low)
# Profile: the bun at the back of her head, the coronet, an ear, one eye, the nose; the gown's bodice and girdle,
# the skirt trailing behind into its train; the near arm is its own layer, the cup held forward in her hand.
SIDE = rows(1,
    "........................",
    "........hHHHh...........",
    "........hHHHHhh.........",
    ".........hYYYYYh........",
    ".........hhHh##S........",
    ".........h#S#S#S........",
    ".........hh#sS#SS.......",
    "...........#sSs.........",
    ".........RRRRRYY........",
    ".........RRRRRRR........",
    ".........RRRRRRR........",
    "..........RRRRRR........",
    "..........YYYYYY........",
    ".........RRRRRRR........",
    "........RRR#RRRR........",
    "........RRR#RRR#R.......",
    ".......RRR#RRRR#R.......",
    "......RRRR#RRRR#RR......",
    ".....RRRR#RRRRR#RRR.....",
    "....RRRRR#RRRRRR#RRR....",
    "................ss......")
ARM = rows(10,
    "...........RRR..........",
    "...........RRR..........",
    "............RRY.........",
    "..............SS.YgY....",
    "...............s.sYs....",
    "..................Y.....",
    ".................sYs....")
SIDE_B = K.legs(SIDE, 17, [
    "........RRR#RRRR#R......",
    ".......RRR#RRRRR#R......",
    "......RRRR#RRRRR#RR.....",
    "......RRRR#RRRRR#RR.....",
    "............ss..........",
], dy=-1)
RIGHT_A = K.light(stack(SIDE, ARM), MATS)
RIGHT_B = K.light(stack(SIDE_B, G.shift(ARM, 0, -1)), MATS)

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
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "npc-duchess-map.png"))
    print("wrote", os.path.join(K.OUT, "npc-duchess-map.png"))
