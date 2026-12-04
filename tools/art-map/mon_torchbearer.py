"""The torchbearer's 24x24 map sprite, pass 1 (D-375): the Breached Hollow's ranged attacker, 3 per fight, one of
Kareth's skeleton soldiers who have been lighting the Hollow's torches (hunter, foot; Fire Spit and Entangle). Built on
the skeleton soldier (mon_skeleton_soldier.py, imported: the same bones, dented half-helm and rusted mail, the same
plod) so the Hollow's soldiers read as one unit with the shieldbearer. The silhouette is a lit torch held high: a
pitch-wrapped torch raised above the helm in his right hand, its flame flickering between the A and B frames as the
Burning Lieutenant's fire does; his other hand hangs empty. No sword, no shield.

    python3 -I mon_torchbearer.py            # writes out/mon-torchbearer-map.png (SF2 order)
    python3 -I mon_torchbearer.py down_a     # ASCII of one frame
    python3 -I mon_torchbearer.py --sheet    # the review sheet in .snaps/art/map/
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
import mon_skeleton_soldier as SS  # noqa: E402
from mon_kit import ORDER, rows, stack  # noqa: E402

# 15 colours, ink included (16 keys: the soldier's two bone keys share a colour): the soldier's bone, iron, rust and
# ember (the ember is the flame's orange), the Burning Lieutenant's fire yellow and red, and the torch's wood and pitch.
PAL = dict(SS.PAL)
PAL.update({
    "F": 0xF8E870,  # the flame's core (the Lieutenant's fire yellow)
    "Q": 0xC83040,  # the flame's red edge (the Lieutenant's fire red)
    "l": 0x7E5634,  # the torch's wood
    "d": 0x46301E,  # the pitch-soaked wrapping
})
SHADOW = SS.SHADOW
MATS = SS.MATS


def frame(*layers):
    return K.light(stack(*layers), MATS)


# ================================================================ the torch
# Each torch is one layer with its flame (no ink between the flame and the wrapping): the flame, the pitch wrap with a
# band of wood, the shaft, the bone fist, and the raised arm down to the shoulder.
FLAME_A = ["..E..", ".EFE.", ".FFF.", "QFFFQ", "QEFEQ"]
FLAME_B = [".E...", ".EF..", ".FFE.", "EFFFQ", "QFEFQ"]  # the tip leans, the core shifts: the flicker


def torch(flame, x, arm):
    """A torch whose shaft is column x; the flame on rows 0-4, the wrap 5-6, the shaft 7, the fist 8-9; then `arm`
    (rows from 10 down, full width)."""
    g = [list(r) for r in rows(0, *(
        ["." * (x - 2) + f + "." * (24 - x - 3) for f in flame] +
        ["." * (x - 1) + "ddd" + "." * (24 - x - 2),
         "." * (x - 1) + "dld" + "." * (24 - x - 2),
         "." * x + "l" + "." * (24 - x - 1),
         "." * (x - 1) + "BBB" + "." * (24 - x - 2),
         "." * (x - 1) + "BBb" + "." * (24 - x - 2)] + arm))]
    return ["".join(r) for r in g]


# down: in his right hand (screen left), the arm raised from the shoulder, elbow out
ARM_D = ["....Bb..................", ".....Bb................."]
# profile: in the near hand, held up and forward before his face
ARM_R = ["................Bb......", "...............Bb.......", "..............Bb........"]
# his other hand hangs empty at his side (front: screen right; behind: screen left; profile: the far arm, behind him)
HANG_D = rows(12, "..................BB....", "..................Bb....", "..................Bb....",
              "..................Bb....", "..................BBb...")
HANG_R = rows(12, "......bb", "......bb", "......bb", ".....bbb")


def torch_d(flame):
    return torch(flame, 3, ARM_D)


def torch_r(flame):
    return torch(flame, 19, ARM_R)


def build_frames():
    L = SS.textured(SS.soldier_layers())
    legs_u = [SS.BODY_D_LEGS_B[0], SS.BODY_D_LEGS_B[1], "........BBB...BBB......."]
    out = {}
    out["down_a"] = frame(L["down"], HANG_D, torch_d(FLAME_A))
    out["down_b"] = frame(K.legs(L["down"], 18, SS.BODY_D_LEGS_B, 1), G.shift(HANG_D, 0, 1), G.shift(torch_d(FLAME_B), 0, 1))
    out["right_a"] = frame(HANG_R, L["right"], torch_r(FLAME_A))
    out["right_b"] = frame(G.shift(HANG_R, 0, 1), K.legs(L["right"], 18, SS.BODY_R_LEGS_B, 1),
                           G.shift(torch_r(FLAME_B), 0, 1))
    out["up_a"] = frame(L["up"], G.mirror(HANG_D), G.mirror(torch_d(FLAME_A)))
    out["up_b"] = frame(K.legs(L["up"], 18, legs_u, 1), G.shift(G.mirror(HANG_D), 0, 1),
                        G.shift(G.mirror(torch_d(FLAME_B)), 0, 1))
    return out


FRAMES = build_frames()


def build():
    return K.finish(FRAMES, SHADOW)


NAME = "Torchbearer"
NOTE = [
    "The Breached Hollow's ranged attacker (D-375), 3 per fight: one of Kareth's skeleton soldiers who have been lighting the Hollow's torches; hunter,",
    "foot; Fire Spit and Entangle. On the skeleton soldier's bones, helm, mail and plod (imported), so the Hollow's soldiers read as one unit. The",
    "silhouette is a lit torch held high above the helm, its flame flickering between A and B (the Lieutenant's fire colours); the other hand hangs empty.",
]
SOURCES = [
    "D-375: the Breached Hollow's ranged attacker, 3 of them; Kareth's skeleton soldiers who've been",
    "  lighting the Hollow's torches; hunter, foot; Fire Spit and Entangle, used as they are.",
    "The coordinator: draw it fresh on the skeleton soldier's body, like the shieldbearer; the",
    "  silhouette is a lit torch held high; its flame can flicker between A and B, as the Lieutenant's.",
    "Mine: the pitch-wrapped torch, the empty hanging hand, no sword or shield.",
]


def sheet():
    import mon_shieldbearer as SB
    s, h, t = SS.build(), SB.build(), build()
    cast = [(h, SB.PAL, "down_a", 2, 6), (h, SB.PAL, "down_b", 4, 6), (h, SB.PAL, "left_a", 7, 7), (t, PAL, "down_a", 3, 8),
            (t, PAL, "down_b", 6, 8), (t, PAL, "right_a", 1, 9), (s, SS.PAL, "down_a", 5, 9), (t, PAL, "up_a", 8, 10)]
    return SS.review_sheet("torchbearer", NAME, NOTE, build(), PAL, "skeleton", SOURCES, [
        ("The Hollow's soldiers on the Red Vale's battle tiles (the Braided Spear's): three shieldbearers in front, three torchbearers, a soldier, 3x and 1x",
         SS.crowd("spear", (0, 5, 9, 10), cast))],
        extra=[("The skeleton soldier and the shieldbearer it is built beside, for the unit read: 4x and 1x",
                __import__("present").strip_of([G.to_image(s[k], SS.PAL) for k in ("down_a", "right_a", "up_a")] +
                                               [G.to_image(h[k], SB.PAL) for k in ("down_a", "right_a", "up_a")]))])


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("torchbearer", build, PAL)
