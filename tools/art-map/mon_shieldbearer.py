"""The shieldbearer's 24x24 map sprite, pass 1 (D-374): the Breached Hollow's tank, 3 per fight, one of Kareth's
skeleton soldiers still guarding the farmhouses, now behind a big shield (guard profile, armored, DEF 15): Slam, a
shield bash, and Shield Ally, the shield raised over a friend. Built on the skeleton soldier (mon_skeleton_soldier.py,
imported: the same bones, dented half-helm and rusted mail, the same plod) so the Hollow's soldiers read as one unit.
The shield is the silhouette: a great heater shield in Kareth's crimson, iron-rimmed and bossed, held square in
front so the skull peers over its top and only the helm, the eyes and the feet show. No sword: Slam is the shield.

    python3 -I mon_shieldbearer.py            # writes out/mon-shieldbearer-map.png (SF2 order)
    python3 -I mon_shieldbearer.py down_a     # ASCII of one frame
    python3 -I mon_shieldbearer.py --sheet    # the review sheet in .snaps/art/map/
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
import mon_skeleton_soldier as SS  # noqa: E402
import mon_skeleton_archer as SA  # noqa: E402
from mon_kit import ORDER, rows, stack, touch  # noqa: E402

# 14 colours, ink included: the soldier's bone, iron, rust and ember, and the archer's crimson (Kareth's) for the
# shield's face. The rust is the mail's and the shield's wooden back.
PAL = dict(SS.PAL)
PAL.update({k: SA.PAL[k] for k in "PCD"})
SHADOW = SS.SHADOW
MATS = SS.MATS + [("C", "P", "D")]


def frame(*layers):
    return K.light(stack(*layers), MATS)


def face(g):
    """Before the B frames: the crimson's paint worn through in a few dabs of its dark (the shield has seen the Hollow)."""
    return K.mottle(g, "C", "D", 0.03, seed=21)


# ================================================================ the shield
# down: a heater shield held square, 17 px wide (the helm is 13), its top under the skull's eyes: an iron rim, an
# iron boss on a cross of iron bands; the crimson lit by hand from the upper left (the light pass only lights the rim)
SHIELD_D = face(rows(9,
    "....mmmmmmmmmmmmmmmmm...",
    "....mPPPPPPPmPPPPPPCm...",
    "....mPCCCCCmMmCCCCCDm...",
    "....mmmmmmmMMMmmmmmmm...",
    "....mPCCCCCmmmCCCCCDm...",
    "....mPCCCCCCmCCCCCCDm...",
    "....mPCCCCCCmCCCCCCDm...",
    ".....mPCCCCCmCCCCCDm....",
    "......mCCCCCmCCCCDm.....",
    ".......mCCCCmCCCDm......",
    ".........mmmmmmm........"))
SHIELD_D = touch(SHIELD_D, {(20, 11): ".", (7, 15): "D", (8, 16): "D", (16, 14): "D"})  # a nick in the rim, gouges

# profile: the shield held out in front, seen three-quarters, the skull peering over it
SHIELD_R = face(rows(9,
    "............mmmmmmm.....",
    "............mPPPmPPm....",
    "............mPCCmCCmn...",
    "............mPCmMmCmn...",
    "............mmmmMmmmn...",
    "............mPCmmmCmn...",
    "............mPCCmCDmn...",
    ".............mPCmCDmn...",
    ".............mCCmDmn....",
    "..............mCmDmn....",
    "...............mmmn.....",
    "................mm......"))

# behind: the same shield's wooden back, planked in the rust's tones with two iron straps, showing either side of
# him and under his ribs; his upper arms down his sides, the forearms reaching round to the grips
SHIELD_U = rows(9,
    "....mmmmmmmmmmmmmmmmm...",
    "....mRRrRRrRRRrRRrRRm...",
    "....mRRrRRrRRRrRRrRRm...",
    "....mnnnnnnnnnnnnnnnm...",
    "....mRRrRRrRRRrRRrRRm...",
    "....mRRrRRrRRRrRRrRRm...",
    "....mRRrRRrRRRrRRrRRm...",
    ".....mRrRRrRRRrRRrRm....",
    ".....mnnnnnnnnnnnnnm....",
    "......mrRRrRRRrRRrm.....",
    ".......mRRrRRRrRRm......",
    ".........mmmmmmm........")
ARMS_U = rows(12, "......B...........B.....", "......B...........B.....", "......b...........b.....")


def build_frames():
    L = SS.textured(SS.soldier_layers())
    out = {}
    out["down_a"] = frame(L["down"], SHIELD_D)
    out["down_b"] = frame(K.legs(L["down"], 18, SS.BODY_D_LEGS_B, 1), G.shift(SHIELD_D, 0, 1))
    out["right_a"] = frame(L["right"], SHIELD_R)
    out["right_b"] = frame(K.legs(L["right"], 18, SS.BODY_R_LEGS_B, 1), G.shift(SHIELD_R, 0, 1))
    out["up_a"] = frame(SHIELD_U, L["up"], ARMS_U)
    legs_u = [SS.BODY_D_LEGS_B[0], SS.BODY_D_LEGS_B[1], "........BBB...BBB......."]
    out["up_b"] = frame(G.shift(SHIELD_U, 0, 1), K.legs(L["up"], 18, legs_u, 1), G.shift(ARMS_U, 0, 1))
    return out


FRAMES = build_frames()


def build():
    return K.finish(FRAMES, SHADOW)


NAME = "Shieldbearer"
NOTE = [
    "The Breached Hollow's tank (D-374), 3 per fight: one of Kareth's skeleton soldiers still guarding the farmhouses; guard, armored, DEF 15; Slam (a shield",
    "bash) and Shield Ally. On the skeleton soldier's bones, helm, mail and plod (imported), so the Hollow's soldiers read as one unit. The silhouette is",
    "the shield: a great heater shield in Kareth's crimson, iron-rimmed and bossed, held square so the skull peers over it. No sword: Slam is the shield.",
]
SOURCES = [
    "D-374: the Breached Hollow's tank, 3 of them; Kareth's soldiers still guarding the farmhouses;",
    "  guard profile, armored; DEF 15; Slam (melee) and Shield Ally (+2 DEF to one ally, range 2).",
    "The coordinator: no old draft; build him on the skeleton soldier so the Hollow's soldiers read",
    "  as one unit; the shield is the silhouette, big, in Kareth's crimson.",
    "Mine: the heater shape, the iron cross-bands and boss, no sword (Slam is the shield).",
]


def sheet():
    s, a, h = SS.build(), SA.build(), build()
    cast = [(h, PAL, "down_a", 2, 6), (h, PAL, "down_b", 4, 6), (h, PAL, "left_a", 7, 7), (s, SS.PAL, "down_a", 6, 6),
            (a, SA.PAL, "down_a", 3, 8), (s, SS.PAL, "right_b", 1, 9), (a, SA.PAL, "down_b", 5, 9), (h, PAL, "up_a", 8, 10)]
    return SS.review_sheet("shieldbearer", NAME, NOTE, build(), PAL, "skeleton", SOURCES, [
        ("Shieldbearers with soldiers and archers on the Red Vale's battle tiles (the Braided Spear's; the Hollow's map has no tile draft here), 3x and 1x",
         SS.crowd("spear", (0, 5, 9, 10), cast))],
        extra=[("The skeleton soldier he is built on, for the unit read: 4x and 1x",
                __import__("present").strip_of([G.to_image(s[k], SS.PAL) for k in ORDER]))])


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("shieldbearer", build, PAL)
