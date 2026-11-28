"""Quetzi, 24x24, Q-27: the user's own sprite of it from the original game (Art Assets/Monster Sprites/Quetzi *.png)
redrawn to the map-sprite grammar. A feathered serpent: teal scales coiled on the ground, a cream belly up the front
of its rising neck, a slim dragon's head with a crest of small gold horns and yellow eyes, small clawed hands at its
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
# The wings spread behind, their feathers in rows: yellow along the top, orange, the red-orange tips hanging in a
# fringe. The head with its gold crest, the eyes yellow with ink pupils, the snout; the neck rising out of the coils
# with its cream belly, the small hands at the chest; the coils heaped on the ground, scaled, the seams in shade.
WINGS_DOWN = K.rows(1, *sym(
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
HEAD_DOWN = K.rows(0, *sym(
    ".........Y...",
    ".........YY..",
    "..........tTT",
    ".........tTTT",
    ".........TY#T",
    ".........tTTT",
    "..........tTn",
))
NECK_DOWN = K.rows(7, *sym(
    "..........tTC",
    "..........tTC",
    ".........TtcC",
    "........Tt#tC",
    "..........tTC",
    "..........tTc",
))
# the coils heaped in three loops, each its own layer so the seams between them are ink: the top loop the neck
# rises from, the middle one, the big one on the ground; the cream belly shows along each loop's underside
LOOP_TOP = K.rows(12,
    "..........tTTTTTTt......",
    ".........TtTtTtTtTt.....",
    ".........ttntntntnt.....",
    "..........nCcCcCcn......",
)
LOOP_MID = K.rows(14,
    ".......TTTTTTTt.........",
    ".....TtTtTtTtTtTt.......",
    "....tTtTtTtTtTtTt.......",
    "....ttntntntntntn.......",
    ".....nCcCcCcCcCn........",
)
LOOP_BOT = K.rows(17,
    "....TTTTTTTTTTTTTTTt....",
    "..TtTtTtTtTtTtTtTtTtTt..",
    "..tTtTtTtTtTtTtTtTtTtT..",
    "..ttntntntntntntntntnt..",
    "...nCcCcCcCcCcCcCcCcn...",
)
# the tail's tip, out from behind the coils and curling up at its left (the viewer's right)
TAIL_DOWN = K.rows(12,
    "......................T.",
    ".....................tT.",
    ".....................tT.",
    "....................tTt.",
    "...................tTt..",
    "..................tTt...",
)


# up A: from behind. The back of the head with its crest, the neck's scales without the belly, the coils with the
# tail now at the viewer's left; the wings spread from its back, in front of it from here.
HEAD_UP = K.rows(0, *sym(
    ".........Y...",
    ".........YY..",
    "..........tTT",
    ".........tTTT",
    ".........tTtT",
    ".........ttTt",
    "..........nnt",
))
NECK_UP = K.rows(7, *sym(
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
WING_SIDE = K.rows(0,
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
FAR_WING_SIDE = K.rows(0,
    ".........YY.............",
    "........YOYO............",
    ".........ROR............",
)
HEAD_SIDE = K.rows(1,
    "...........Y.Y..........",
    "...........YtTT.........",
    "..........tTTTTTt.......",
    "..........tTTY#TTTt.....",
    "..........tTTTTTTTTn....",
    "...........ttnnTTn......",
)
NECK_SIDE = K.rows(7,
    "............tTC.........",
    "............tTCC........",
    "...........tTCC.........",
    "..........tTCc..........",
    ".........tTCC...........",
    ".........tTCC...........",
)
LOOP_TOP_SIDE = K.rows(12,
    ".......tTTTTTTt.........",
    "......TtTtTtTtTt........",
    "......ttntntntnt........",
    ".......nCcCcCcn.........",
)
LOOP_MID_SIDE = K.rows(14,
    "..........TTTTTTTt......",
    "........TtTtTtTtTtT.....",
    "........tTtTtTtTtTt.....",
    "........ttntntntntn.....",
    ".........nCcCcCcCn......",
)
LOOP_BOT_SIDE = K.rows(17,
    "....TTTTTTTTTTTTTTTt....",
    "..TtTtTtTtTtTtTtTtTtTt..",
    "..tTtTtTtTtTtTtTtTtTtT..",
    "..ttntntntntntntntntnt..",
    "...nCcCcCcCcCcCcCcCcn...",
)
TAIL_SIDE = K.rows(12,
    ".T......................",
    ".Tt.....................",
    ".Tt.....................",
    ".tTt....................",
    "..tTt...................",
    "...tTt..................",
)


def up1(rows):
    return G.shift(G.norm(rows), 0, -1)


def close_top(rows):
    """What a high frame lifts into row 0 closes in ink there, as the outline would above it."""
    return ["".join("#" if c not in ".#" else c for c in rows[0])] + list(rows[1:])


def build():
    loops = (LOOP_MID, LOOP_BOT)
    loops_up = tuple(flip12(l) for l in loops)
    side_loops = (LOOP_MID_SIDE, LOOP_BOT_SIDE)
    # the sway (B): the neck, the head and the wings rise 1 px; the coils stay on the ground
    fr = {
        "down_a": K.stack(WINGS_DOWN, TAIL_DOWN, NECK_DOWN, LOOP_TOP, *loops, HEAD_DOWN),
        "down_b": close_top(K.stack(up1(WINGS_DOWN), TAIL_DOWN, up1(NECK_DOWN), LOOP_TOP, *loops, up1(HEAD_DOWN))),
        "up_a": K.stack(flip12(TAIL_DOWN), NECK_UP, flip12(LOOP_TOP), *loops_up, HEAD_UP, WINGS_DOWN),
        "up_b": close_top(K.stack(flip12(TAIL_DOWN), up1(NECK_UP), flip12(LOOP_TOP), *loops_up, up1(HEAD_UP),
                                  up1(WINGS_DOWN))),
        "right_a": K.stack(FAR_WING_SIDE, WING_SIDE, TAIL_SIDE, NECK_SIDE, LOOP_TOP_SIDE, *side_loops, HEAD_SIDE),
        "right_b": close_top(K.stack(up1(FAR_WING_SIDE), up1(WING_SIDE), TAIL_SIDE, up1(NECK_SIDE), LOOP_TOP_SIDE,
                                     *side_loops, up1(HEAD_SIDE))),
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
