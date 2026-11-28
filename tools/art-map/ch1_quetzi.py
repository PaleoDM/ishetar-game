"""Quetzi, 24x24, Q-27: the user's own sprite of it from the original game (Art Assets/Monster Sprites/Quetzi *.png)
redrawn to the map-sprite grammar. A feathered serpent: upright, its body rising tall and thick from teal coils, a
broad cream belly up its front, a slim dragon's head with a crest of small gold horns and yellow eyes, small clawed hands at its
chest, and great golden wings of feathers spread behind it, yellow at the top fading to orange and red at the tips.
Base for pose, proportions and the sway: Shining Force II's hydra (enemies/hydra.png, the map-size frames), the
serpent coiled on the ground with its neck raised (D-103).

    python3 -I ch1_quetzi.py            # writes out/ch1-quetzi-map.png (SF2 order)
    python3 -I ch1_quetzi.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402

# 10 colours, ink included. Shared tones: the feathers' yellow is the horns and the eyes.
PAL = {
    "#": 0x000000,
    "T": 0x46BEB6,  # scales, lit
    "t": 0x228A88,  # scales
    "n": 0x125058,  # scales, shade; the seams between the coils
    "C": 0xECDCA4,  # the belly, cream
    "c": 0xB8A26C,  # the belly's shade
    "Y": 0xF8D850,  # feathers, yellow; the horns; the eyes
    "O": 0xF09830,  # feathers, orange
    "R": 0xC85A20,  # feathers, red-orange tips
}
ORDER = K.ORDER
SHADOW = {21: (3, 21), 22: (3, 21), 23: (4, 20)}
E = K.E


def sym(*half):
    """A front view from its left half and centre column (13 keys a row), mirrored about column 12."""
    return [h + h[:12][::-1][:11] for h in half]


def flip12(rows):
    return ["." + r[1:][::-1] for r in G.norm(rows)]


# ---------------------------------------------------------------- down A (base: the hydra's down)
# Upright: the body rises tall and thick from a compact base of coils and is most of the frame. The broad cream belly
# runs up its front in plates; the small hands at its chest; the head high, its gold crest, the yellow eyes with
# their pupils turned in, the snout. The wings spread wide behind the upper body, their feathers in rows: yellow
# along the top, orange, the red-orange tips in a fringe. The coils heap round its base, the tail's tip curling up
# at its left (the viewer's right).
WINGS_DOWN = K.rows(0, *sym(
    "...Y.........",
    "..YYY........",
    ".YYOYY.......",
    ".YOYOYY......",
    ".OYOYOYY.....",
    ".OOYOYOY.....",
    ".ROOYOYO.....",
    "..ROOYOY.....",
    "..RROOYO.....",
    "...RROOY.....",
    "...R.RRO.....",
    ".....R.R.....",
))
HEAD_DOWN = K.rows(0, *sym(
    ".........Y...",
    ".........YtTT",
    ".........tTTT",
    "........tTTTT",
    "........tTY#T",
    "........tTTTT",
    ".........tnTn",
))
BODY_DOWN = K.rows(7, *sym(
    ".........tTCC",
    "........tTCcC",
    "........tTCCC",
    "......tTtTCcC",
    ".......TttTCC",
    "........tTCcC",
    "........tTCCC",
    ".......ttTCcC",
    ".......tTtCCC",
    ".......tTtCcC",
    "......tTtTCCC",
    "......ttTtCcC",
))
COILS_DOWN = K.rows(17,
    "...tTTTt.........tTTTt..",
    "..TtTtTt.........tTtTtT.",
    "..tTtTtTTTTTTTTTTTtTtTt.",
    "..ttntntntntntntntntnt..",
    "...nCcCcCcCcCcCcCcCcn...",
)
TAIL_DOWN = K.rows(13,
    "......................T.",
    ".....................tT.",
    ".....................tT.",
    "....................tTt.",
)

# up A: from behind. The back of the head with its crest, the body's back in scales with the ridge of its spine, the
# wings spread from its back (in front of it from here), the coils round its base, the tail now at the viewer's left.
HEAD_UP = K.rows(0, *sym(
    ".........Y...",
    ".........YtTT",
    ".........tTTT",
    "........tTTTT",
    "........tTtTT",
    "........ttTtT",
    ".........tntn",
))
BODY_UP = K.rows(7, *sym(
    ".........tTtn",
    "........tTtTn",
    "........tTtTn",
    "......tTtTtTn",
    ".......TtTtTn",
    "........tTtTn",
    "........tTtTn",
    ".......ttTtTn",
    ".......tTtTtn",
    ".......tTtTtn",
    "......tTtTtTn",
    "......ttTtTtn",
))

# right A: three-quarter, facing right. The body rising tall, the cream belly down its front; the head high, facing
# the way it goes, the crest swept back, one yellow eye, the snout; the near wing spread back and up, the far wing's
# tips past its neck; the coils round its base, the tail's tip curling up behind.
WING_SIDE = K.rows(0,
    "..YY....................",
    ".YYYOY..................",
    ".YOYOOY.................",
    ".OYOOYOY................",
    ".OROOYOYY...............",
    "..RORYOOYY..............",
    "..RROORYOY..............",
    "...RORROYY..............",
    "....RRORRY..............",
    ".....R.RRO..............",
    ".......R.R..............",
)
FAR_WING_SIDE = K.rows(0,
    "..........YY............",
    ".........YOYO...........",
    "..........ROR...........",
)
HEAD_SIDE = K.rows(0,
    "...........Y.Y..........",
    "...........YtTT.........",
    "..........tTTTTTt.......",
    "..........tTTY#TTTt.....",
    "..........tTTTTTTTTn....",
    "...........ttnnTTn......",
)
BODY_SIDE = K.rows(6,
    "...........tTCC.........",
    "...........tTCC.........",
    "..........tTtCCC........",
    "..........tTtCcC........",
    "..........tTtCCCT.......",
    "..........tTtCcCt.......",
    ".........tTtTCCC........",
    ".........tTtTCcC........",
    ".........tTtTCCC........",
    ".........ttTtCcC........",
    "........tTtTtCCC........",
    "........ttTtTCcC........",
)
COILS_SIDE = K.rows(17,
    "....tTTTt.......tTTTt...",
    "...TtTtTt.......tTtTtT..",
    "...tTtTtTTTTTTTTTtTtTt..",
    "...ttntntntntntntntnt...",
    "....nCcCcCcCcCcCcCcn....",
)
TAIL_SIDE = K.rows(13,
    ".T......................",
    ".Tt.....................",
    ".Tt.....................",
    ".tTt....................",
)


def up1(rows):
    return G.shift(G.norm(rows), 0, -1)


def close_top(rows):
    """What a high frame lifts into row 0 closes in ink there, as the outline would above it."""
    return ["".join("#" if c not in ".#" else c for c in rows[0])] + list(rows[1:])


def build():
    # the sway (B): the body, head and wings rise 1 px; the coils and the tail stay on the ground
    fr = {
        "down_a": K.stack(WINGS_DOWN, TAIL_DOWN, BODY_DOWN, COILS_DOWN, HEAD_DOWN),
        "down_b": close_top(K.stack(up1(WINGS_DOWN), TAIL_DOWN, up1(BODY_DOWN), COILS_DOWN, up1(HEAD_DOWN))),
        "up_a": K.stack(flip12(TAIL_DOWN), BODY_UP, flip12(COILS_DOWN), HEAD_UP, WINGS_DOWN),
        "up_b": close_top(K.stack(flip12(TAIL_DOWN), up1(BODY_UP), flip12(COILS_DOWN), up1(HEAD_UP), up1(WINGS_DOWN))),
        "right_a": K.stack(FAR_WING_SIDE, WING_SIDE, TAIL_SIDE, BODY_SIDE, COILS_SIDE, HEAD_SIDE),
        "right_b": close_top(K.stack(up1(FAR_WING_SIDE), up1(WING_SIDE), TAIL_SIDE, up1(BODY_SIDE), COILS_SIDE,
                                     up1(HEAD_SIDE))),
    }
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-quetzi-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-quetzi-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
