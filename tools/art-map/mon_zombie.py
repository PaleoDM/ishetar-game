"""The zombie's 24x24 map sprite, pass 1 (D-366): fight 1's tank, one of Kareth Varn's soldiers who didn't rot down
to bone. A shambling corpse in the skeleton soldier's dented half-helm and torn, rusted mail (mon_skeleton_soldier.py's
iron and rust, so it reads as the same army), hunched and heavy, a broken spear haft slung on its shoulder for
Club Smash and a great fist hanging at its knee. Heavy and slow (armored): a lurching walk, each B frame throwing
the upper body 1 px aside and down over a dragged foot. Drawn to the Chapter 2-5 monsters' way (README.md).

    python3 -I mon_zombie.py            # writes out/mon-zombie-map.png (SF2 order)
    python3 -I mon_zombie.py down_a     # ASCII of one frame
    python3 -I mon_zombie.py --sheet    # the review sheet in .snaps/art/map/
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

# 12 colours, ink included. Dead flesh in a dusky mauve (warm, so the corpse parts from the soldier's iron and the
# vale's olive grass at 1x), a green rot, the soldier's iron and rust, bone for the teeth, the host's ember eyes.
PAL = {
    "#": 0x000000,
    "F": 0xD4B4A4,  # flesh, lit
    "f": 0x9A7670,  # flesh
    "k": 0x583C44,  # flesh, shade (and the bruising)
    "g": 0x7C8848,  # rot
    "W": SS.PAL["W"],  # teeth, the haft's splinters
    "E": SS.PAL["E"],
    "M": SS.PAL["M"], "m": SS.PAL["m"], "n": SS.PAL["n"],
    "R": SS.PAL["R"], "r": SS.PAL["r"],
}
SHADOW = {21: (4, 19), 22: (3, 20), 23: (5, 18)}
MATS = [("f", "F", "k"), ("m", "M", "n")]


def frame(*layers):
    return K.light(stack(*layers), MATS)


def torn(g):
    """Ink along every edge where the mail is torn open on the flesh, so the rags read as rags."""
    src = G.norm(g)
    out = [list(r) for r in src]
    for y in range(1, 23):
        for x in range(1, 23):
            if src[y][x] in "mn" and 12 <= y <= 16 and any(src[y + b][x + a] == "f" for a, b in ((1, 0), (-1, 0), (0, 1))):
                out[y][x] = "#"
    return ["".join(r) for r in out]


def rot(g):
    """Before the B frames: the mail's torn edges inked, the flesh blotched with rot and bruising, the mail rusted."""
    g = torn(g)
    g = K.mottle(g, "f", "g", 0.10, seed=11)
    g = K.mottle(g, "f", "k", 0.08, seed=13)
    return SS.mail(g, y0=10)


def lurch(g, y0, legs, dx, dy):
    """The upper body (rows above y0) thrown dx aside and dy down, new legs laid from row y0 + dy."""
    top = G.shift(K.cut(g, y0), dx, dy)
    return G.paste(K.cut(top, y0 + dy), list(legs), 0, y0 + dy)


# ================================================================ front
# the head sunk between hunched shoulders under the soldier's helm; ember eyes in bruised hollows; the jaw hanging
# open on its teeth; torn mail over the belly; thick legs
BODY_D = rows(2,
    "..........mmmm..........",
    ".........mmmnmm.........",
    "........nnnnnnnn........",
    "........fffffff.........",
    "........fkkffkk.........",
    "........fkEffEk.........",
    "........fffkfff.........",
    "......ff#rWrWr#fff......",
    ".....fff#rrrrr#ffff.....",
    ".....mmmmk###kmmmmm.....",
    "....mmmmmmmmmmmmmmmm....",
    "....mmmmfffffffmmmmm....",
    "....mmfffffffffffmmm....",
    ".....mffffffkfffffm.....",
    ".....RRRRRRRRRRRRRR.....",
    ".....mmmmmmmmmmmmmm.....",
    "......m.mmm.mmm.m.......",
    ".......ffff..ffff.......",
    ".......ffff..ffff.......",
    "......kkkkk..kkkkk......")
LEGS_D_B = [  # rows 20-21 after the lurch: the left foot dragged
    ".......ffff..ffff.......",
    ".......kkkk.kkkkk.......",
]
# the right arm (screen left) hanging to the knee, a great fist; the left (screen right) folded up to hold the
# broken haft on the shoulder, its splintered end high
ARM_HANG_D = rows(11, "...ff", "..fff", "..fff", "..fff", "..fff", "..ff", ".FFff", ".ffff", "..kk")
HAFT_D = rows(1,  # (drawn a column right, shifted in below)
    "......................W.",
    ".....................WRW",
    ".....................Rr.",
    "....................RR..",
    "....................Rr..",
    "...................RR...",
    "...................Rr...",
    ".................FFfff..",
    ".................fffff..",
    "...................fff..",
    "...................ffff.",
    "....................fff.",
    "....................ff..")


# profile, facing right: the head thrust forward and low under the hump of the back, the jaw hanging; the haft on
# the near shoulder, its splintered end back and up; the far arm swinging forward to a fist; a lurching stride
BODY_R = rows(3,
    "...........mmmm.........",
    "..........mmmmmm........",
    ".......mmnnnnnnnn.......",
    "......mmmmffffffff......",
    ".....mmmmmfffkkEf.......",
    ".....mmmmmffffffff#.....",
    ".....mmmmmmfff#rWrW.....",
    ".....mmmmmmmmk#rrrr.....",
    ".....mmmmmmmmmkkk.......",
    "......mmmmmmffffff......",
    "......mmmmmfffffffF.....",
    "......mmmmmfffkffff.....",
    "......RRRRRRRRRRRR......",
    "......mmmmmmmmmmm.......",
    ".......m.mmm.mm.m.......",
    ".......fff...ffff.......",
    "......ffff....ffff......",
    "......kkkk....kkkkk.....")
LEGS_R_B = [  # rows 20-21 after the lurch: the stride closed, the back foot dragged up
    ".......ffffffff.........",
    "......kkkk.kkkkk........",
]
ARM_FAR_R = rows(11, "................kkk", "................kkkk", ".................kkk", "..................kkk",
                 "................kkkkk", "................kkkk.")
HAFT_R = rows(0,
    "....W...................",
    "...WRW..................",
    "....rR..................",
    ".....RR.................",
    ".....rR.................",
    "......RR................",
    "......rRR...............",
    "........FFff............",
    "........ffff............",
    ".........fff............",
    ".........ff.............")

# behind: the back of the helm and the bald, bruised head; the hump; the mail torn open on the spine's knobs
BODY_U = rows(2,
    "..........mmmm..........",
    ".........mmnmmm.........",
    "........nnnnnnnn........",
    "........fffffff.........",
    "........fffffff.........",
    "........fkfffkf.........",
    "........ffffkff.........",
    "......fffffffffff.......",
    ".....ffffkkkkkffff......",
    ".....mmmmmmfmmmmmm......",
    "....mmmmmmmfmmmmmmmm....",
    "....mmmmmmFfFmmmmmmm....",
    "....mmmmmffFfffmmmmm....",
    ".....mmmmmmFmmmmmmm.....",
    ".....RRRRRRRRRRRRRR.....",
    ".....mmmmmmmmmmmmmm.....",
    ".......m.mmm.mmm.m......",
    ".......ffff..ffff.......",
    ".......ffff..ffff.......",
    "......kkkkk..kkkkk......")


HAFT_D = G.shift(HAFT_D, -1, 0)


def build_frames():
    d, r, u = rot(BODY_D), rot(BODY_R), rot(BODY_U)
    out = {}
    out["down_a"] = frame(ARM_HANG_D, d, HAFT_D)
    out["down_b"] = frame(G.shift(ARM_HANG_D, 1, 1), lurch(d, 19, LEGS_D_B, 1, 1), G.shift(HAFT_D, 1, 1))
    out["right_a"] = frame(ARM_FAR_R, r, HAFT_R)
    out["right_b"] = frame(G.shift(ARM_FAR_R, 1, 1), lurch(r, 19, LEGS_R_B, 1, 1), G.shift(HAFT_R, 1, 1))
    hang_u, haft_u = G.mirror(ARM_HANG_D), G.mirror(HAFT_D)
    out["up_a"] = frame(u, hang_u, haft_u)
    out["up_b"] = frame(lurch(u, 19, [l[::-1] for l in LEGS_D_B], -1, 1), G.shift(hang_u, -1, 1), G.shift(haft_u, -1, 1))
    return out


FRAMES = build_frames()


def build():
    return K.finish(FRAMES, SHADOW)


NAME = "Zombie"
NOTE = [
    "Fight 1's tank (D-366): one of Kareth Varn's soldiers who didn't rot down to bone. Hunched and broad, in the skeleton soldier's dented half-helm",
    "and torn rusted mail (the same iron and rust), dusky dead flesh with rot and bruising, ember eyes, the jaw hanging open. A broken spear haft",
    "slung on its shoulder for Club Smash, a great fist hanging at its knee. Armored: a lurch, each B frame throwing the body 1 px aside and down.",
]
SOURCES = [
    "D-366: fight 1's tank, 3 of them; a shambling corpse, one of Kareth's soldiers who didn't rot",
    "  down to bone; torn, rusted soldier's gear, the same army as the skeletons; heavy and slow",
    "  (armored), a lurching walk; Club Smash: a broken haft or club, or heavy fists (my call: a broken",
    "  spear haft, the Braided Spear's, and one great fist); bulkier and fleshier than the skeletons.",
    "The flesh: a dusky mauve, warm, so it parts from the soldier's iron grey and the olive grass.",
]


def sheet():
    import mon_skeleton_archer as SA
    s, a, z = SS.build(), SA.build(), build()
    cast = [(s, SS.PAL, "down_a", 2, 6), (z, PAL, "down_a", 4, 6), (a, SA.PAL, "down_a", 6, 6), (z, PAL, "left_a", 8, 7),
            (s, SS.PAL, "right_b", 1, 8), (z, PAL, "down_b", 3, 9), (a, SA.PAL, "down_b", 5, 9), (z, PAL, "up_a", 7, 9),
            (a, SA.PAL, "right_a", 0, 10), (s, SS.PAL, "left_a", 9, 10)]
    return SS.review_sheet("zombie", NAME, NOTE, build(), PAL, "zombie", SOURCES, [
        ("Zombies among soldiers and archers on the Red Vale's battle tiles (the Braided Spear's), 3x and 1x",
         SS.crowd("spear", (0, 5, 9, 10), cast))])


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("zombie", build, PAL)
