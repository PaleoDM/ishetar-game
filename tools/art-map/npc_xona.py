"""Vicar Xona's 24x24 map sprite, pass 1 (Chapters 5-6): the half-orc Moonweaver, the Duchess's healer of the Moon,
"watchful and quiet". A reskin of Shining Force II's Sarah, row 0 (the robed priestess with a staff; D-103), drawn
as keyed grids to the map-sprite grammar, the face built the Lyra A way. The robe's light is `mon_kit.light()`.
Provenance: README.md.

    python3 -I npc_xona.py            # writes out/npc-xona-map.png (SF2 order)
    python3 -I npc_xona.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 10 colours, ink included, after the game's placeholder for her (an midnight-blue robe, near-black hair, grey-green skin,
# silver trim). Shared tones: the moon-grey is the circlet, the stole, the belt cord, the cuffs and the staff; white
# is the crescents and her tusks. The hair is a cool near-black with a moonlit grey sheen, so it parts from both the
# ink and the blue; the skin is the lightest thing on her head.
PAL = {
    "#": 0x000000,
    "S": 0xA8C880,  # skin, grey-green
    "s": 0x688850,  # skin shade
    "h": 0x303038,  # hair, near-black
    "H": 0x8088A8,  # hair, moonlit sheen
    "R": 0x4058A8,  # the robe, midnight blue
    "Q": 0x7090D8,  # blue, lit
    "r": 0x203070,  # blue, shade
    "w": 0xB0B0C8,  # moon-grey: circlet, stole, cord, cuffs, staff
    "W": 0xF8F8F8,  # the crescents and the tusks (the highlight)
}
ORDER = K.ORDER
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}
MATS = [("R", "Q", "r")]

# ---------------------------------------------------------------- down A (base: Sarah r0 f6, the low frame)
# Near-black hair parted in the middle and drawn back, a lit arc on the crown; a moon-grey circlet with a white crescent on the brow; pointed ears out through the hair; Lyra A's face with two white tusks
# at the chin. An midnight-blue robe with a moon-grey collar and stole, a white crescent at the breast, silver cuffs and a
# cord belt, the skirt straight to the ground in ink folds. The staff (a white crescent on a moon-grey shaft) is in
# her left hand, the viewer's right, where Sarah carries hers.
BODY = sym(1,
    ".............",
    "..........hHH",
    ".........hHHH",
    "........hHHHh",
    "........hwwwW",
    ".......S#H##S",
    ".......sS#S#S",
    "........s#S#s",
    ".....RRRR##WS",
    "....RRRRRR#ww",
    "....RRR#RRwRR",
    "....RRR#RRwRR",
    "....www#RRwRR",
    "....SS.#RRwRR",
)
BODY = touch(BODY, {(12, 11): "W", (11, 12): "W", (12, 13): "W", (19, 14): ".", (20, 14): ".", (18, 13): ".",
                    (19, 13): ".", (20, 13): "."})
FRONT = K.legs(BODY, 15, [
    "....s..wwwwwwwwwww......",
    ".......RRRR#R#RRRR......",
    ".......RRR#RRR#RRR......",
    "......RRRR#RRR#RRRR.....",
    "......RRR#RRRRR#RRR.....",
    ".....RRRR#RRRRR#RRRR....",
    ".........ss.............",
])
STAFF = rows(3,
    "....................WW..",
    "...................W....",
    "...................W....",
    "....................WW..",
    "....................w...",
    "....................w...",
    "....................w...",
    "....................w...",
    "....................w...",
    "....................w...",
    "....................w...",
    "....................w...",
    "....................w...",
    "....................w...",
    "....................w...",
    "....................w...",
    "....................w...",
    "....................w...",
    "....................w...")
HAND = rows(13, "...................ww...", "...................SS...", "....................s...")
FRONT_B = K.legs(FRONT, 19, [
    ".....RRRR#RRRRR#RRRR....",
    ".............ss.........",
], dy=-1)
DOWN_A = K.light(stack(FRONT, STAFF, HAND), MATS)
DOWN_B = K.light(stack(FRONT_B, G.shift(STAFF, 0, -1), G.shift(HAND, 0, -1)), MATS)

# ---------------------------------------------------------------- up A (base: Sarah r0 f0)
# From behind: the lit crown, the circlet's band round the back, the hair gathered at the nape into one long plait
# down her back to the cord belt, tied off with a moon-grey ribbon; the robe's back, the cuffs, the staff and its
# crescent at the viewer's left.
BBODY = sym(1,
    ".............",
    "..........hHH",
    ".........hHHH",
    "........hHHHH",
    "........hwwww",
    ".......Shhhhh",
    ".......shhHhh",
    "........hhhHh",
    ".....RRRRRRRR",
    "....RRRRRRRRR",
    "....RRR#RRRRR",
    "....RRR#RRRRR",
    "....www#RRRRR",
    "....SS.#RRRRR",
)
BBODY = touch(BBODY, {(3, 14): ".", (4, 14): ".", (5, 13): ".", (4, 13): ".", (3, 13): "."})
BACK = K.legs(BBODY, 15, [
    ".......wwwwwwwwwww.s....",
    "......RRRR#RRR#RRRR.....",
    "......RRR#RRRRR#RRR.....",
    ".....RRRR#RRRRR#RRRR....",
    ".....RRR#RRRRRRR#RRR....",
    "....RRRR#RRRRRRR#RRRR...",
    "........................",
])
PLAIT = rows(9,
    "...........hHh..........",
    "...........Hhh..........",
    "...........hhH..........",
    "...........Hhh..........",
    "...........hhH..........",
    "...........Hhh..........",
    "............w...........",
    "...........www..........",
    "............h...........")
BSTAFF = G.mirror(STAFF)
BHAND = G.mirror(HAND)
BACK_B = K.legs(BACK, 19, [
    "....RRRR#RRRRRRR#RRRR...",
    "........................",
], dy=-1)
UP_A = K.light(stack(BACK, PLAIT, BSTAFF, BHAND), MATS)
UP_B = K.light(stack(BACK_B, G.shift(PLAIT, 0, -1), G.shift(BSTAFF, 0, -1), G.shift(BHAND, 0, -1)), MATS)

# ---------------------------------------------------------------- right A (base: Sarah r0 f2, the stride, low)
# Profile: the plait hanging down her back to a moon-grey ribbon, the circlet with its crescent at the brow, a pointed ear behind the face,
# one eye, the nose, a tusk at the front of the jaw; the robe straight to the ground, the cord belt; the near arm is
# its own layer, holding the staff upright in front of her.
SIDE = rows(1,
    "........................",
    "........hHHHh...........",
    ".......hHHHHHh..........",
    ".......hHHHwwwW.........",
    ".......hhHHh##S.........",
    ".......hhh#S#S#S........",
    "........hhh#sS#SS.......",
    "........hh.#sSW.........",
    ".......hH.RRRRRR........",
    ".......Hh.RRRRRR........",
    ".......hH.RRRRRR........",
    ".......Hh.RRRRRR........",
    "........w.RRRRRR........",
    ".......www.RRRRR........",
    "........wwwwwwww........",
    "........RRR#RRRR........",
    "........RRR#RRRRR.......",
    ".......RRR#RRRRRR.......",
    "......RRRR#RRRRRR.......",
    ".....RRRRR#RRRRRRR......",
    "................ss......")
ARM = rows(10,
    "...........RRR..........",
    "...........RRRR.........",
    "............RRRRRw......",
    "..............RRRw......")
SSTAFF = G.shift(STAFF, -1, 0)
SHAND = rows(12, "..................SS....", "...................s....")
SIDE_B = K.legs(SIDE, 17, [
    "........RRR#RRRRR.......",
    "........RRR#RRRRR.......",
    ".......RRRR#RRRRR.......",
    ".......RRRR#RRRRRR......",
    "............ss..........",
], dy=-1)
RIGHT_A = K.light(stack(SIDE, ARM, SSTAFF, SHAND), MATS)
RIGHT_B = K.light(stack(SIDE_B, G.shift(ARM, 0, -1), G.shift(SSTAFF, 0, -1), G.shift(SHAND, 0, -1)), MATS)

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
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "npc-xona-map.png"))
    print("wrote", os.path.join(K.OUT, "npc-xona-map.png"))
