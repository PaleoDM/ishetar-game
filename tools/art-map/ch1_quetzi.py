"""Quetzi, 24x24, Q-27: the user's own sprite of it from the original game (Art Assets/Monster Sprites/Quetzi *.png)
redrawn to the map-sprite grammar. A feathered serpent: upright, its body rising tall and thick from teal coils, a
broad cream belly up its front, a slim dragon's head with a crest of small gold horns and yellow eyes, small clawed hands at its
chest, and great golden wings of feathers spread behind it, yellow at the top fading to orange and red at the tips.
Base for pose, proportions and the sway: Shining Force II's hydra (enemies/hydra.png, the map-size frames), the
serpent coiled on the ground with its neck raised (D-103).

    python3 -I ch1_quetzi.py            # writes out/ch1-quetzi-map.png (pass A) and ch1-quetzi-B-map.png (pass B)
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


def _build_b():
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


# ================================================================ pass A (the first pass, kept at the user's word)
# Wide coils heaped on the ground in three off-centre loops, the neck rising slim out of them, the wings behind.
# The user liked it, and wants it set against pass B, the upright one above, before choosing.
# ---------------------------------------------------------------- pass A, down A (base: the hydra's down)
# The wings spread behind, their feathers in rows: yellow along the top, orange, the red-orange tips hanging in a
# fringe. The head with its gold crest, the eyes yellow with ink pupils, the snout; the neck rising out of the coils
# with its cream belly, the small hands at the chest; the coils heaped on the ground, scaled, the seams in shade.
A_WINGS_DOWN = K.rows(1, *sym(
    "..YY.........",
    ".YYYOY.......",
    ".YOYOOY......",
    ".OYOOYOY.....",
    "..ROOYOYY....",
    "..RORYOOY....",
    "...RORYOY....",
    "....RRORY....",
    ".....R.RR....",
))
A_HEAD_DOWN = K.rows(0, *sym(
    ".........Y...",
    ".........YY..",
    "..........tTT",
    ".........tTTT",
    ".........TY#T",
    ".........tTTT",
    "..........tTn",
))
A_NECK_DOWN = K.rows(7, *sym(
    "..........tTC",
    "..........tTC",
    ".........TtcC",
    "........Tt#tC",
    "..........tTC",
    "..........tTc",
))
# the coils heaped in three loops, each its own layer so the seams between them are ink: the top loop the neck
# rises from, the middle one, the big one on the ground; the cream belly shows along each loop's underside
A_LOOP_TOP = K.rows(12,
    "..........tTTTTTTt......",
    ".........TtTtTtTtTt.....",
    ".........ttntntntnt.....",
    "..........nCcCcCcn......",
)
A_LOOP_MID = K.rows(14,
    ".......TTTTTTTt.........",
    ".....TtTtTtTtTtTt.......",
    "....tTtTtTtTtTtTt.......",
    "....ttntntntntntn.......",
    ".....nCcCcCcCcCn........",
)
A_LOOP_BOT = K.rows(17,
    "....TTTTTTTTTTTTTTTt....",
    "..TtTtTtTtTtTtTtTtTtTt..",
    "..tTtTtTtTtTtTtTtTtTtT..",
    "..ttntntntntntntntntnt..",
    "...nCcCcCcCcCcCcCcCcn...",
)
# the tail's tip, out from behind the coils and curling up at its left (the viewer's right)
A_TAIL_DOWN = K.rows(12,
    "......................T.",
    ".....................tT.",
    ".....................tT.",
    "....................tTt.",
    "...................tTt..",
    "..................tTt...",
)


# up A: from behind. The back of the head with its crest, the neck's scales without the belly, the coils with the
# tail now at the viewer's left; the wings spread from its back, in front of it from here.
A_HEAD_UP = K.rows(0, *sym(
    ".........Y...",
    ".........YY..",
    "..........tTT",
    ".........tTTT",
    ".........tTtT",
    ".........ttTt",
    "..........nnt",
))
A_NECK_UP = K.rows(7, *sym(
    "..........tTt",
    "..........tTT",
    ".........TtTt",
    "........Tt#tT",
    "..........tTt",
    "..........tTT",
))

# right A: three-quarter, facing right. The head held high, facing the way it goes: the crest swept back, one yellow
# eye, the long snout; the neck curving down in an S to the coils, the cream belly on its front; the near wing
# spread back and up, the far wing's tips above it; the coils heaped on the ground, the tail's tip curling up behind.
A_WING_SIDE = K.rows(0,
    "..YY....................",
    ".YYYOY..................",
    ".YOYOOY.................",
    ".OYOOYOY................",
    "..ROOYOYY...............",
    "..RORYOOYY..............",
    "...RORYOYY..............",
    "....RRORYY..............",
    ".....R.RRY..............",
)
A_FAR_WING_SIDE = K.rows(0,
    ".........YY.............",
    "........YOYO............",
    ".........ROR............",
)
A_HEAD_SIDE = K.rows(1,
    "...........Y.Y..........",
    "...........YtTT.........",
    "..........tTTTTTt.......",
    "..........tTTY#TTTt.....",
    "..........tTTTTTTTTn....",
    "...........ttnnTTn......",
)
A_NECK_SIDE = K.rows(7,
    "............tTC.........",
    "............tTCC........",
    "...........tTCC.........",
    "..........tTCc..........",
    ".........tTCC...........",
    ".........tTCC...........",
)
A_LOOP_TOP_SIDE = K.rows(12,
    ".......tTTTTTTt.........",
    "......TtTtTtTtTt........",
    "......ttntntntnt........",
    ".......nCcCcCcn.........",
)
A_LOOP_MID_SIDE = K.rows(14,
    "..........TTTTTTTt......",
    "........TtTtTtTtTtT.....",
    "........tTtTtTtTtTt.....",
    "........ttntntntntn.....",
    ".........nCcCcCcCn......",
)
A_LOOP_BOT_SIDE = K.rows(17,
    "....TTTTTTTTTTTTTTTt....",
    "..TtTtTtTtTtTtTtTtTtTt..",
    "..tTtTtTtTtTtTtTtTtTtT..",
    "..ttntntntntntntntntnt..",
    "...nCcCcCcCcCcCcCcCcn...",
)
A_TAIL_SIDE = K.rows(12,
    ".T......................",
    ".Tt.....................",
    ".Tt.....................",
    ".tTt....................",
    "..tTt...................",
    "...tTt..................",
)


def _build_a():
    loops = (A_LOOP_MID, A_LOOP_BOT)
    loops_up = tuple(flip12(l) for l in loops)
    side_loops = (A_LOOP_MID_SIDE, A_LOOP_BOT_SIDE)
    # the sway (B): the neck, the head and the wings rise 1 px; the coils stay on the ground
    fr = {
        "down_a": K.stack(A_WINGS_DOWN, A_TAIL_DOWN, A_NECK_DOWN, A_LOOP_TOP, *loops, A_HEAD_DOWN),
        "down_b": close_top(K.stack(up1(A_WINGS_DOWN), A_TAIL_DOWN, up1(A_NECK_DOWN), A_LOOP_TOP, *loops, up1(A_HEAD_DOWN))),
        "up_a": K.stack(flip12(A_TAIL_DOWN), A_NECK_UP, flip12(A_LOOP_TOP), *loops_up, A_HEAD_UP, A_WINGS_DOWN),
        "up_b": close_top(K.stack(flip12(A_TAIL_DOWN), up1(A_NECK_UP), flip12(A_LOOP_TOP), *loops_up, up1(A_HEAD_UP),
                                  up1(A_WINGS_DOWN))),
        "right_a": K.stack(A_FAR_WING_SIDE, A_WING_SIDE, A_TAIL_SIDE, A_NECK_SIDE, A_LOOP_TOP_SIDE, *side_loops, A_HEAD_SIDE),
        "right_b": close_top(K.stack(up1(A_FAR_WING_SIDE), up1(A_WING_SIDE), A_TAIL_SIDE, up1(A_NECK_SIDE), A_LOOP_TOP_SIDE,
                                     *side_loops, up1(A_HEAD_SIDE))),
    }
    return K.finish(fr, SHADOW)


def build(version="A"):
    """Pass A (the wide coils, the user's favourite so far) or pass B (upright, the PM's note), for the user to
    choose between."""
    return _build_a() if version == "A" else _build_b()


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        for v, name in (("A", "ch1-quetzi-map.png"), ("B", "ch1-quetzi-B-map.png")):
            G.strip([build(v)[k] for k in ORDER], PAL).save(os.path.join(K.OUT, name))
            print("wrote", os.path.join(K.OUT, name), "(pass %s, SF2 order: " % v + ", ".join(ORDER) + ")")
