"""The ogre mage, 24x24, Q-27: the user's own sprite of it from the original game (Art Assets/Monster Sprites/Ogre
Mage *.png) redrawn to the map-sprite grammar, on the club ogre's body (ch1_ogre_club.py, itself on Shining Force
II's cyclops; D-103). The same hulk with blue-grey skin, longer pointed ears and tusks; layered rust leather over
its shoulders and chest, a scarf with a necklace of fangs, a belt with pouches and a gold buckle, a long dark grey
skirt in tatters with a leather flap, bare feet; a tall wooden staff in its right hand, a gold claw at its head
holding a glowing pale blue orb.

    python3 -I ch1_ogre_mage.py            # writes out/ch1-ogre-mage-map.png (SF2 order)
    python3 -I ch1_ogre_mage.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
import ch1_ogre_club as O  # noqa: E402

# 12 colours, ink included. The club ogre's keys in the mage's colours: the skin blue-grey, the leather rust (also
# the staff's wood and the scarf); a dark grey skirt; the gold claw and buckle; the orb.
PAL = {
    "#": 0x000000,
    "S": 0xACBCC8,  # skin, lit
    "s": 0x7C8C9A,  # skin
    "k": 0x4A5A68,  # skin, shade
    "L": 0xAC6036,  # rust leather, lit; the staff
    "l": 0x64321C,  # rust leather, dark; the staff's shade
    "T": 0xEEE6C8,  # tusks, the necklace's fangs, toenails
    "D": 0x5C6068,  # the skirt
    "d": 0x35383E,  # the skirt, shade
    "Y": 0xE8C040,  # gold: the claw, the buckle
    "O": 0xC8F4FC,  # the orb, lit
    "o": 0x5CC0DC,  # the orb
}
ORDER = K.ORDER
SHADOW = O.SHADOW
E = K.E


def recolor(rows, x0, x1, y0, y1, keys):
    """The same pixels in another material: each key in the box swapped by `keys` (skin to leather, say)."""
    g = [list(r) for r in G.norm(rows)]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            g[y][x] = keys.get(g[y][x], g[y][x])
    return ["".join(r) for r in g]


TO_LEATHER = {"S": "L", "s": "L", "k": "l"}

# ---------------------------------------------------------------- down A (the club ogre's body)
# The chest in quilted rust leather, split down the middle; the scarf under the chin with its fangs; the belt with
# two pouches and the gold buckle; the long grey skirt with the leather flap in front and a tattered hem; the upper
# arms in leather sleeves. The staff stands in its right fist (the viewer's left), in front of the pad, the orb
# held in the gold claw above its shoulder.
EARS_DOWN = K.rows(5, *O.sym(
    "......S......",
    "......sS.....",
))
BODY_DOWN = G.paste(recolor(K.cut(O.BODY_DOWN, 16), 7, 17, 9, 14, TO_LEATHER), K.rows(12,
    "........lTLTlTLTl.......",
    "........LLLLlLLLL.......",
    "........lllllllll.......",
    "......lLLllYYYllLLl.....",
    ".......dDDlLLLlDDd......",
    ".......dDDlLLLlDDd......",
    ".......dDDDlLlDDDd......",
    ".....dDDDDDDDDDDDDDd....",
    ".....dDdDd.dDd.dDdDd....",
    "......TsSSkT.TsSSkT.....",
))
SLEEVES = {"S": "L", "s": "L", "k": "l"}
ARM_L = recolor(O.ARM_HANG, 0, 23, 11, 12, SLEEVES)
ARM_R = O.flip12(ARM_L)
STAFF_DOWN = K.rows(1,
    "..OO....................",
    ".OOOo...................",
    ".OOoo...................",
    ".YooY...................",
    "..YY....................",
    "..Ll....................",
    "..Ll....................",
    "..Ll....................",
    "..Ll....................",
    "..Ll....................",
    "..Ll....................",
    "..Ll....................",
    "..Ll....................",
    "..Ll....................",
    "..Ll....................",
    "..Ll....................",
    "..Ll....................",
    "..Ll....................",
    "..Ll....................",
    "..Ll....................",
    "..ll....................",
)
# the high frame: the feet swap under the hem
FEET_B = K.rows(21, "......TsSSkT............")
FEET_B2 = K.rows(20, ".............TsSSkT.....")

# up A: from behind. The back of the head and its ears, the leather down the back with the spine's seam, the belt,
# the skirt; the staff on the viewer's right now.
BODY_UP = G.paste(BODY_DOWN, K.rows(12,
    "........LLLLlLLLL.......",
    "........LLLLlLLLL.......",
    "........lllllllll.......",
    "......lLLllllllLLl......",
    ".......dDDDDDDDDd.......",
    ".......dDDDDDDDDd.......",
))

# right A: three-quarter, facing right. The ear swept back, one eye under the brow, the nose, the tusk; the
# leather over the near shoulder and the chest, the scarf, the belt, the skirt; the near arm hanging at its side;
# the far arm out in front holding the staff upright, the orb above its head.
BODY_SIDE = G.paste(recolor(K.cut(O.BODY_SIDE, 16), 9, 19, 9, 14, TO_LEATHER), K.rows(11,
    "..........lTLTLl........",
    "........................",
    "........................",
    "........................",
    "...lLLlllllYYllllL......",
    "....dDDDDDlLLlDDd.......",
    "....dDDDDDlLLlDDd.......",
    "...dDDDDDDDlLDDDDd......",
    "...dDDDDDDDDDDDDDDd.....",
    "...dDd.dDDd.dDd.dDd.....",
    "...TsSSkT.....TsSSkT....",
))
NEAR_ARM_SIDE = recolor(K.rows(11,
    "...sSSs.................",
    "...sSSk.................",
    "..sSSsk.................",
    "..llLll.................",
    "..lLlll.................",
    "..SSSsk.................",
    "..SSssk.................",
    "...sskk.................",
), 0, 23, 11, 12, SLEEVES)
FAR_ARM_SIDE = recolor(O.FAR_ARM_SIDE, 0, 23, 11, 12, SLEEVES)
STAFF_SIDE = [("." * 18 + r[:6]) for r in STAFF_DOWN]
FEET_SIDE_B = K.rows(21, ".......TsSSTsSSkT.......")


def lift(*layers):
    return [G.shift(G.norm(l), 0, -1) for l in layers]


def build():
    ears = EARS_DOWN
    fr = {
        "down_a": K.stack(BODY_DOWN, O.HEAD_DOWN, ears, STAFF_DOWN, ARM_L, ARM_R),
        "up_a": K.stack(BODY_UP, O.HEAD_UP, ears, ARM_L, ARM_R, O.flip12(STAFF_DOWN)),
        "right_a": K.stack(FAR_ARM_SIDE, BODY_SIDE, O.HEAD_SIDE, NEAR_ARM_SIDE, STAFF_SIDE),
    }
    bd, h, e, st, al, ar = lift(K.cut(BODY_DOWN, 21), O.HEAD_DOWN, ears, STAFF_DOWN, ARM_L, ARM_R)
    fr["down_b"] = O.close_top(K.stack(G.paste(G.paste(bd, FEET_B), FEET_B2), h, e, st, al, ar))
    bu, hu, eu, alu, aru, stu = lift(K.cut(BODY_UP, 21), O.HEAD_UP, ears, ARM_L, ARM_R, O.flip12(STAFF_DOWN))
    fr["up_b"] = O.close_top(K.stack(G.paste(G.paste(bu, O.flip12(FEET_B)), O.flip12(FEET_B2)), hu, eu, alu, aru, stu))
    fa, bs, hs, na, ss = lift(FAR_ARM_SIDE, K.cut(BODY_SIDE, 21), O.HEAD_SIDE, NEAR_ARM_SIDE, STAFF_SIDE)
    fr["right_b"] = O.close_top(K.stack(fa, G.paste(bs, FEET_SIDE_B), hs, na, ss))
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-ogre-mage-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-ogre-mage-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
