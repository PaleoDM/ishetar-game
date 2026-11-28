"""The ogre with the crossbow, 24x24, Q-27: the user's own sprite of it from the original game (Art Assets/Monster
Sprites/Ogre Crossbow *.png) redrawn to the map-sprite grammar, on the club ogre's body (ch1_ogre_club.py, itself
on Shining Force II's cyclops; D-103). The same hulk, olive-green and bald with its tusks; a leather pad on its
right shoulder and a steel pauldron on its left, the strap across its chest, bolt pouches on its belt, the leather
kilt; a heavy crossbow held across its belly in both hands, the prod at its left.

    python3 -I ch1_ogre_crossbow.py            # writes out/ch1-ogre-crossbow-map.png (SF2 order)
    python3 -I ch1_ogre_crossbow.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
import ch1_ogre_club as O  # noqa: E402

# 11 colours, ink included: the club ogre's, the iron buckle's grey now also the crossbow's string and the bolts'
# heads, with a lit and a dark steel for the pauldron and the prod's tips.
PAL = dict(O.PAL, I=0xCCD0D8, g=0x6C7078)
ORDER = K.ORDER
SHADOW = O.SHADOW
E = K.E


def steel(rows, x0, x1, y0, y1):
    """The pauldron's leather repainted as plate over the same pixels: lit leather to lit steel, dark to dark steel."""
    g = [list(r) for r in G.norm(rows)]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            g[y][x] = {"L": "I", "l": "g"}.get(g[y][x], g[y][x])
    return ["".join(r) for r in g]


# ---------------------------------------------------------------- down A (the club ogre's body)
# The steel pauldron on its left shoulder (the viewer's right), a rivet on it; bolt pouches on the belt at its
# left hip; the crossbow across its belly, the stock in its right fist, the tiller under its left hand, the prod
# bowed at the front end with the string drawn back to the nut.
BODY_DOWN = steel(O.BODY_DOWN, 16, 22, 5, 10)
POUCH_DOWN = K.rows(15,
    "...............TlTlT....",
    "...............lLlLl....",
    "...............lllll....",
)
CROSSBOW_DOWN = K.rows(7,
    "...................Ig...",
    "...................lL...",
    "..................GlL...",
    ".................G.lLl..",
    ".................G..lL..",
    ".lWWWWLLLLLLLLLLLLLlLl..",
    ".llllllllllllllllllLLl..",
    ".................G..lL..",
    ".................G.lLl..",
    "..................GlL...",
    "...................lL...",
    "...................Ig...",
)
ARM_L = K.rows(11,
    "..sSSs..................",
    ".sSSSsk.................",
    ".lLlSSsk................",
    "..lllssk................",
)
ARM_R = K.rows(11,
    "...................sSs..",
    "..................sSSsk.",
    "...............SSsslLk..",
    "...............ssskllk..",
)

# up A: from behind; the steel pauldron on the viewer's left now. The arms bend forward out of sight, the elbows
# at its sides; the crossbow's prod shows past its left side and the stock's butt past its right.
SPINE = K.rows(11,
    "............k...........",
    "............k...........",
    "...........sks..........",
    "............k...........",
)
UP_ARMS = K.rows(11,
    "..sSSs.............sSs..",
    ".sSSsk............sSSsk.",
    ".sssk..............sssk.",
)
CROSSBOW_UP = O.flip12(CROSSBOW_DOWN)

# right A: three-quarter, facing right. The crossbow levelled at the chest, pointing the way it faces: the stock
# against its near shoulder, the tiller out in front, the prod bowed at the front end; the near fist at the
# trigger, the far hand under the tiller; the near pauldron in steel.
BODY_SIDE = steel(O.BODY_SIDE, 2, 9, 5, 11)
CROSSBOW_SIDE = K.rows(5,
    "...................Ig...",
    "...................lL...",
    "..................GlL...",
    ".................G.lLl..",
    ".................G..lL..",
    "........lWWWLLLLLLLLlLl.",
    "........lllllllllllLLl..",
    ".................G..lL..",
    ".................G.lLl..",
    "..................GlL...",
    "...................lL...",
    "...................Ig...",
)
ARM_SIDE = K.rows(8,
    "........sSSs............",
    ".......sSSssk...........",
    "........lLlSSsk.........",
    ".........llssk..........",
)
FAR_HAND_SIDE = K.rows(11,
    "................SSsk....",
    "................sskk....",
)


def lift(*layers):
    return [G.shift(G.norm(l), 0, -1) for l in layers]


def build():
    body_down = G.paste(G.paste(G.paste(BODY_DOWN, O.STRAP_DOWN), POUCH_DOWN), O.LEGS_DOWN)
    body_up = G.paste(G.paste(G.paste(G.paste(O.flip12(BODY_DOWN), SPINE), O.STRAP_UP), O.flip12(POUCH_DOWN)),
                      O.LEGS_DOWN)
    body_side = G.paste(BODY_SIDE, O.LEGS_SIDE)
    fr = {
        "down_a": K.stack(body_down, O.HEAD_DOWN, CROSSBOW_DOWN, ARM_L, ARM_R),
        "up_a": K.stack(CROSSBOW_UP, body_up, O.HEAD_UP, UP_ARMS),
        "right_a": K.stack(FAR_HAND_SIDE, body_side, O.HEAD_SIDE, CROSSBOW_SIDE, ARM_SIDE),
    }
    bd, h, c, al, ar = lift(K.cut(body_down, 19), O.HEAD_DOWN, CROSSBOW_DOWN, ARM_L, ARM_R)
    fr["down_b"] = O.close_top(K.stack(G.paste(bd, O.LEGS_DOWN_B), h, c, al, ar))
    cu, bu, hu, au = lift(CROSSBOW_UP, K.cut(body_up, 19), O.HEAD_UP, UP_ARMS)
    fr["up_b"] = O.close_top(K.stack(cu, G.paste(bu, O.flip12(O.LEGS_DOWN_B)), hu, au))
    fh, bs, hs, cs, as_ = lift(FAR_HAND_SIDE, K.cut(body_side, 18), O.HEAD_SIDE, CROSSBOW_SIDE, ARM_SIDE)
    fr["right_b"] = O.close_top(K.stack(fh, G.paste(bs, O.LEGS_SIDE_B), hs, cs, as_))
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-ogre-crossbow-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-ogre-crossbow-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
