"""The skeleton archer's 24x24 map sprite, pass 1 (D-365): Kareth Varn's bowmen, the ranged core of all four Red
Vale fights. A variant on the skeleton soldier's body (mon_skeleton_soldier.py, imported: the same bones), with
lighter gear: Kareth's crimson in a hood and mantle (the colour accent that sets it apart from the soldier's grey
helm at 1x), a sleeveless leather jerkin open on the ribs, a quiver on the back and a bow. On foot, not armored:
its walk lifts a foot instead of sinking onto bent knees, and only the profile stride dips.

    python3 -I mon_skeleton_archer.py            # writes out/mon-skeleton-archer-map.png (SF2 order)
    python3 -I mon_skeleton_archer.py down_a     # ASCII of one frame
    python3 -I mon_skeleton_archer.py --sheet    # the review sheet in .snaps/art/map/
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
import mon_skeleton_soldier as SS  # noqa: E402
from mon_kit import ORDER, rows, stack, touch  # noqa: E402

# 11 colours, ink included: the soldier's bone and ember, Kareth's crimson (npc_kareth.py's tabard, a step brighter
# so it carries at 1x) and leather.
PAL = {
    "#": 0x000000,
    "W": SS.PAL["W"], "B": SS.PAL["B"], "c": SS.PAL["c"], "b": SS.PAL["b"], "E": SS.PAL["E"],
    "P": 0xE0544C,  # crimson, lit
    "C": 0xB02C34,  # crimson
    "D": 0x5C1622,  # crimson, dark
    "L": 0xB88A58,  # leather, lit (and the bow)
    "l": 0x7E5634,  # leather
    "d": 0x46301E,  # leather, dark
}
SHADOW = SS.SHADOW
MATS = [("B", "W", "b"), ("C", "P", "D"), ("l", "L", "d")]


def frame(*layers):
    return K.light(stack(*layers), MATS)


def worn(g):
    """Wear before the B frames: the hood's cloth and the jerkin's leather broken with dabs of their dark."""
    g = K.mottle(g, "C", "D", 0.10, seed=7)
    return K.mottle(g, "l", "d", 0.16, seed=9)


# ================================================================ the archer's gear, over the soldier's bones
# down: a peaked crimson hood framing the skull, a ragged mantle over the shoulders, the jerkin open on the ribs
GEAR_D = SS.over(
    rows(1,
        "..........CCCCC.........",
        ".........CCCCCCC........",
        "........CCCCCCCCC.......",
        "........CCCCCCCCC.......",
        "........D.......D.......",
        "........C.......C.......",
        "........C.......C.......",
        "........C.......C.......",
        "........CD.....DC.......",
        ".......CCC.....CCC......",
        "......CCCCCCCCCCCCC.....",
        "......C.CCC.C.CCC.C.....",
        "........lld...dll.......",
        "........lld...dll.......",
        "........lld...dll.......",
        "........llld.dlll......."))
BODY_D = SS.BODY_D
BODY_U = SS.BODY_U
BODY_R = SS.BODY_R

GEAR_R = SS.over(
    rows(1,
        ".........CCCC...........",
        "........CCCCCCC.........",
        ".......CCCCCCCCC........",
        ".......CCCCCCCCCC.......",
        ".......CCCD.............",
        ".......CCCD.............",
        ".......CCCD.............",
        ".......CCCCD............",
        "........CCCD............",
        ".......CCCCCC...........",
        "......CCCCCCCC..........",
        "......C.CC.CCC..........",
        "........llllll..........",
        "........llllll..........",
        "........llllll..........",
        "........lllllll........."))

GEAR_U = SS.over(
    rows(1,
        "..........CCCCC.........",
        ".........CCCCCCC........",
        "........CCCCCCCCC.......",
        "........CCCCCCCCC.......",
        "........CCCCCCCCC.......",
        "........CCCCCCCCC.......",
        "........CCCCCCCCC.......",
        ".........CCCCCCC........",
        ".........CCCCCCC........",
        ".......CCCCCCCCCCC......",
        "......CCCCCCCCCCCCC.....",
        "......C.CCC.C.CCC.C.....",
        "........lllllllll.......",
        "........lllllllll.......",
        "........lllllllll.......",
        "........lllllllll......."))
GEAR_U = K.streaks(GEAR_U, "C", (11, 13), 3, 9)  # the hood's folds down the back

# ================================================================ quiver, arms and bow
# down: the fletching over the right shoulder (screen left), the right arm hanging, the bow in the left hand
FLETCH_D = rows(6, ".....W..", "....WWW.", "....W.W.", ".....d..")
ARM_D = rows(13, "......B", "......B", "......B", ".....BB", ".....B.")
BOW_D = rows(2,
    "...................L....",
    "...................bL...",
    "...................b.L..",
    "...................b.Ll.",
    "...................b.Ll.",
    "...................b.Ll.",
    "...................b.Ll.",
    "...................b.Ll.",
    "...................b.Ll.",
    "...................b.Ll.",
    ".................BBBBBl.",
    ".................B.bBBl.",
    "...................b.Ll.",
    "...................b.Ll.",
    "...................b.Ll.",
    "...................b.L..",
    "...................bL...",
    "...................L....")

# profile: the quiver on the back, the near arm hanging, the bow held forward in the far hand, its full curve shown
QUIVER_R = rows(5, "....W.W.", ".....WW.", "....ddd.", "....ldd.", "....ldd.", "....ldd.", "....ldd.", "....ldd.",
                "....ldd.", ".....d..")
ARM_R = rows(12, "..........BB", "..........BB", "..........B.", "..........B.", "..........BB")
BOW_R = rows(2,
    "..................L.....",
    ".................b.L....",
    ".................b..L...",
    ".................b..LL..",
    ".................b...Ll.",
    ".................b...Ll.",
    ".................b...Ll.",
    ".................b...Ll.",
    ".................b..BBB.",
    "...............bbbbbBBB.",
    ".................b...Ll.",
    ".................b...Ll.",
    ".................b...Ll.",
    ".................b..LL..",
    ".................b..L...",
    ".................b.L....",
    "..................L.....")

# behind: the quiver slung on the back with its fletching over the right shoulder (screen right), the bow in the
# left hand (screen left), the right arm hanging
QUIVER_U = rows(4, "..............W.W.", "...............WW.", ".............dddd.", ".............ldd..",
                "............ldd...", "............ldd...", "...........ldd....", "...........ldd....",
                "..........ldd.....", "..........ldd.....", "..........dd......")
ARM_U = G.mirror(ARM_D)
BOW_U = G.mirror(BOW_D)

LEGS_LIFT = [  # the lighter step, rows 18-21: one foot lifted, no sink
    ".........BB...BB........",
    ".........BB...BB........",
    "........BBB...BB........",
    "..............BBB.......",
]

L = {k: worn(v) for k, v in {
    "down": SS.over(BODY_D, GEAR_D), "right": SS.over(BODY_R, GEAR_R), "up": SS.over(BODY_U, GEAR_U)}.items()}

DOWN_A = frame(FLETCH_D, L["down"], ARM_D, BOW_D)
DOWN_B = frame(FLETCH_D, K.legs(L["down"], 18, LEGS_LIFT, 0), ARM_D, BOW_D)
RIGHT_A = frame(BOW_R, QUIVER_R, L["right"], ARM_R)
RIGHT_B = frame(G.shift(BOW_R, 0, 1), G.shift(QUIVER_R, 0, 1), K.legs(L["right"], 18, SS.BODY_R_LEGS_B, 1),
                G.shift(ARM_R, 0, 1))
UP_A = frame(BOW_U, L["up"], ARM_U, QUIVER_U)
UP_B = frame(BOW_U, K.legs(L["up"], 18, [r[::-1] for r in LEGS_LIFT], 0), ARM_U, QUIVER_U)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


NAME = "Skeleton archer"
NOTE = [
    "Kareth Varn's bowmen, the ranged core of all four Red Vale fights (D-365), on the skeleton soldier's bones (imported). Lighter gear: a crimson",
    "hood and ragged mantle (Kareth's colour, the accent that parts it from the soldier's grey helm at 1x), a leather jerkin open on the ribs, a",
    "quiver on the back, a bow. On foot: the B frames lift a foot without sinking (front, back); only the profile stride dips 1 px.",
]
SOURCES = [
    "D-365: Kareth's bowmen, the ranged core in all four fights, 3 or 4 at a time; lighter gear than",
    "  the soldier, no heavy mail, maybe a leather jerkin or a quiver strap, a rusted cap or hood;",
    "  a bow; on foot, a walk a little lighter than the soldier's plod; told apart at a glance by the",
    "  bow and a different colour accent.",
    "The accent: Kareth's crimson (npc_kareth.py), as his banner's dead wear it in the ghoul, ghast and",
    "  lieutenant drafts. A hood, not a cap, so the crimson is big enough to read at 1x.",
]


def mixed_cast():
    s, a = SS.build(), build()
    return [(s, SS.PAL, "down_a", 2, 6), (a, PAL, "down_a", 4, 6), (s, SS.PAL, "down_b", 6, 6),
            (a, PAL, "left_a", 8, 7), (s, SS.PAL, "right_b", 1, 8), (a, PAL, "down_b", 3, 9),
            (s, SS.PAL, "down_a", 5, 9), (a, PAL, "up_a", 7, 9), (a, PAL, "right_a", 0, 10), (s, SS.PAL, "left_a", 9, 10)]


def sheet():
    return SS.review_sheet("skeleton-archer", NAME, NOTE, build(), PAL, "death-archer", SOURCES, [
        ("Soldiers and archers mixed on the Braided Spear (its approved tiles), 3x and 1x", SS.crowd("spear", (0, 5, 9, 10), mixed_cast()))])


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("skeleton-archer", build, PAL)
