"""The wraith's 24x24 map sprite, pass 1 (D-369): the Helm-Faced Pool's tank, summoned by the trickster spirits,
using Scratch (claws) and Expose Weakness. A skirmisher that drifts over rough ground but can't cross water, so it
glides rather than walks. A tank, so bigger and more solid than the restless spirit and the reflections: a dark,
cloaked, hooded shape filling the square, a void in the hood with two cold eyes, clawed hands spread wide, a
tattered hem that never touches the ground. It hovers over a small detached shadow; each B frame rides 1 px higher
with the hem's tatters flapping to a new shape and the claws flexed.

The three spirits apart at 1x: the restless spirit is bright mint, the reflection grey-teal water, the wraith dark.

    python3 -I mon_wraith.py            # writes out/mon-wraith-map.png (SF2 order)
    python3 -I mon_wraith.py down_a     # ASCII of one frame
    python3 -I mon_wraith.py --sheet    # the review sheet in .snaps/art/map/
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
import mon_skeleton_soldier as SS  # noqa: E402
from mon_kit import E, ORDER, rows, stack, touch  # noqa: E402

# 8 colours, ink included: a cloak of dusk violet lifted enough at its edges to part from the ink outline, the
# cold eyes' ice and white, pale grey claws.
PAL = {
    "#": 0x000000,
    "C": 0x8478A8,  # cloak, lit
    "c": 0x4C4270,  # cloak
    "k": 0x2A2242,  # cloak, shade
    "I": 0x90E4FF,  # the cold eyes' glow
    "X": 0xFFFFFF,  # the eyes' core
    "B": 0xD0D0DC,  # claws, lit
    "b": 0x7E7E94,  # claws
}
SHADOW = {21: (8, 16), 22: (7, 17), 23: (9, 15)}
MATS = [("c", "C", "k"), ("B", "B", "b")]


def frame(*layers):
    return K.light(stack(*layers), MATS)


def worn(g):
    """Before the B frames: ink folds down the cloak and dabs of its shade, so the dark cloth isn't flat."""
    g = K.mottle(g, "c", "k", 0.12, seed=17)
    return g


# ================================================================ front
# a peaked hood over a void with two cold eyes; the cloak flaring to a tattered hem; claws spread either side
CLOAK_D = rows(0,
    "...........c............",
    "..........ccc...........",
    ".........ccccc..........",
    "........ccc#ccc.........",
    ".......ccc###ccc........",
    ".......cc#####cc........",
    ".......cc#X###Xc........",
    ".......cc#I###Ic........",
    "......ccc#######c.......",
    ".....ccccc#####cccc.....",
    "....cccccccc#ccccccc....",
    "....cccccccccccccccc....",
    ".....cccccccccccccc.....",
    ".....cccccccccccccc.....",
    "....cccccccccccccccc....",
    "....cccccccccccccccc....",
    "...cccccccccccccccccc...",
    "...cccccccccccccccccc...",
    "...cc.ccc.cccc.ccc.cc...",
    "...c...c...cc...c...c...",
    "...c.......c........c...")
CLOAK_D = K.streaks(CLOAK_D, "c", (8, 12, 16), 11, 18, to="k")
CLOAK_D = touch(CLOAK_D, {(15, 6): "#", (15, 7): "#", (10, 6): "X", (14, 6): "X", (10, 7): "I", (14, 7): "I"})
CLAWS_D = rows(12,
    "..bb................bb..",
    ".bBBb..............bBBb.",
    ".B.Bb..............bB.B.",
    ".B..B..............B..B.",
    "....B..............B....")
ARMS_D = rows(10, "..cccc............cccc..", ".cccc..............cccc.")  # the sleeves to the claws

# profile, facing right: the hood thrust forward, one eye in the void, both claws reaching ahead, the cloak streaming
CLOAK_R = rows(0,
    "........................",
    "..........ccc...........",
    ".........ccccc..........",
    "........cccccccc........",
    ".......cccccc###c.......",
    ".......ccccc#####.......",
    "......cccccc##X##.......",
    "......cccccc##I#c.......",
    "......ccccccc###c.......",
    ".....ccccccccccc........",
    ".....cccccccccccc.......",
    "....ccccccccccccc.......",
    "....cccccccccccc........",
    "...ccccccccccccc........",
    "...ccccccccccccc........",
    "..ccccccccccccc.........",
    "..cccccccccccc..........",
    ".ccccccccccccc..........",
    ".cc.ccc.cccc.c..........",
    "c...cc...cc.............",
    "c.......c...............")
CLOAK_R = K.streaks(CLOAK_R, "c", (6, 10), 10, 18, to="k")
CLAWS_R = rows(9,
    "..................bb....",
    "...............ccbBBb...",
    "..............cccbB.Bb..",
    "..............ccbBb..B..",
    "................bBBb....",
    "................b..Bb...",
    "...................B....")

# behind: the hood's peak and back, the cloak's folds, the claws out either side
CLOAK_U = rows(0,
    "...........c............",
    "..........ccc...........",
    ".........ccccc..........",
    "........ccccccc.........",
    ".......ccccccccc........",
    ".......ccccccccc........",
    ".......ccccccccc........",
    ".......ccccccccc........",
    "......ccccccccccc.......",
    ".....cccccccccccccc.....",
    "....cccccccccccccccc....",
    "....cccccccccccccccc....",
    ".....cccccccccccccc.....",
    ".....cccccccccccccc.....",
    "....cccccccccccccccc....",
    "....cccccccccccccccc....",
    "...cccccccccccccccccc...",
    "...cccccccccccccccccc...",
    "...cc.ccc.cccc.ccc.cc...",
    "...c...c...cc...c...c...",
    "...c.......c........c...")
CLOAK_U = K.streaks(CLOAK_U, "c", (9, 12, 15), 3, 18, to="k")
CLAWS_U, ARMS_U = G.mirror(CLAWS_D), G.mirror(ARMS_D)

# the B frames: 1 px higher, the hem flapped (rows 17-19 of the raw layer), the claws flexed
HEM_D_B = ["...cccccccccccccccccc...", "....cc.cccc.ccc.ccc.c...", "....c...cc...c....c..c..", "........c........c......"]
HEM_R_B = [".ccccccccccccc..........", "c.cc.cccc.cc.c..........", "c..cc...c..c............", "...c...................."]
CLAWS_D_B = rows(11,
    "..bb................bb..",
    ".bBBb..............bBBb.",
    ".bBBb..............bBBb.",
    ".B.B.B............B.B.B.",
    "........................")


def hover(layer, hem):
    up = G.shift(layer, 0, -1)
    return G.paste(K.cut(up, 16), hem, 0, 16)


def build_frames():
    d, r, u = worn(CLOAK_D), worn(CLOAK_R), worn(CLOAK_U)
    out = {}
    out["down_a"] = frame(G.paste(d, ARMS_D), CLAWS_D)
    out["down_b"] = frame(hover(G.paste(d, ARMS_D), HEM_D_B), CLAWS_D_B)
    out["right_a"] = frame(r, CLAWS_R)
    out["right_b"] = frame(hover(r, HEM_R_B), G.shift(CLAWS_R, 0, -1))
    out["up_a"] = frame(G.paste(u, ARMS_U), CLAWS_U)
    out["up_b"] = frame(hover(G.paste(u, ARMS_U), [l[::-1] for l in HEM_D_B]), G.mirror(CLAWS_D_B))
    return out


FRAMES = build_frames()


def build():
    return K.finish(FRAMES, SHADOW)


NAME = "Wraith"
NOTE = [
    "The Helm-Faced Pool's tank (D-369), summoned by the trickster spirits: Scratch (claws) and Expose Weakness. A skirmisher that glides over rough",
    "ground but not water. Bigger and more solid than the restless spirit and the reflections: a dark cloaked, hooded shape filling the square, a void",
    "in the hood with two cold eyes, claws spread, a tattered hem off the ground. It hovers: each B frame 1 px higher, the hem flapped, the claws flexed.",
]
SOURCES = [
    "D-369: the Pool's tank, 2 of them, summoned by the trickster spirits (the user's recap);",
    "  Scratch (claws) and Expose Weakness; a skirmisher drifting over rough ground, unable to",
    "  cross water, so it glides but stays on land; bigger and more solid than the restless spirit",
    "  and the reflections; a dark, cloaked, hooded shape, clawed hands, cold eyes; the same host;",
    "  the three spirits told apart at 1x (bright mint, grey-teal water, dark violet).",
]


def pool_cast():
    import mon_skeleton_archer as SA
    import mon_mocking_reflection as MR
    s, a, m, w = SS.build(), SA.build(), MR.build(), build()
    return [(w, PAL, "down_a", 1, 7), (w, PAL, "left_b", 8, 6), (m, MR.PAL, "down_a", 3, 4), (m, MR.PAL, "right_b", 5, 6),
            (s, SS.PAL, "down_a", 8, 4), (s, SS.PAL, "down_b", 4, 8), (a, SA.PAL, "down_a", 0, 3), (a, SA.PAL, "left_a", 8, 9),
            (w, PAL, "up_a", 6, 9)]


def sheet():
    import mon_restless_spirit as RS
    import mon_mocking_reflection as MR
    trio = [(RS.build(), RS.PAL, "down_a", 1, 2), (MR.build(), MR.PAL, "down_a", 2, 2), (build(), PAL, "down_a", 3, 2)]
    return SS.review_sheet("wraith", NAME, NOTE, build(), PAL, "reaper", SOURCES, [
        ("A Pool crowd on the Helm-Faced Pool (its draft tiles): soldiers, archers, reflections (on the water) and wraiths (on land), 3x and 1x",
         SS.crowd("pool", (0, 2, 9, 9), pool_cast())),
        ("The three spirits side by side on the grass: restless spirit, mocking reflection, wraith, 3x and 1x",
         SS.crowd("pool", (0, 0, 4, 2), trio))])


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("wraith", build, PAL)
