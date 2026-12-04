"""The mocking reflection's 24x24 map sprite, pass 1 (D-368): the Helm-Faced Pool's trickster spirits, guardians of
Kareth Varn's helm, casting Fear and Arcane Bolt. The party's reflections in the water "began to misbehave: mocking
them, chiding them, and telling them to leave" (the user's recap), so this is a reflection come loose from the
water, not a soldier's ghost: a figure of silvered water in the Pool's own water palette (redvale_pools.py), a
splash for hair, a sly face (slanted brows, eyes slid aside, a wide grin), one hand on its hip and the other wagging
a finger. Below the waist it is a twisting column of water over a ripple ring. It flies, gliding over the pools:
it hovers over a small detached shadow, each B frame 1 px higher with the ripples spread and the drops moved.

Bright silver edges and a black outline so it shows on the Pool's dark water as well as on the grass.

    python3 -I mon_mocking_reflection.py            # writes out/mon-mocking-reflection-map.png (SF2 order)
    python3 -I mon_mocking_reflection.py down_a     # ASCII of one frame
    python3 -I mon_mocking_reflection.py --sheet    # the review sheet in .snaps/art/map/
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

# 6 colours, ink included: the Pool's water ramp ($ % & * in redvale_pools.py's stillPool) with a white glint on top,
# lifted a step so the figure is lighter than the water it rises from.
PAL = {
    "#": 0x000000,
    "X": 0xF0FCFC,  # the glint: the mirror's sheen, the grin, the eyes
    "H": 0xB8CAC4,  # water, lit (the Pool's *)
    "h": 0x688A8C,  # water (the Pool's &)
    "w": 0x3E5C64,  # water, shade (the Pool's %)
    "v": 0x2C4450,  # water, deep (the Pool's $)
}
SHADOW = {21: (9, 15), 22: (8, 16), 23: (10, 14)}
MATS = [("h", "H", "w")]


def sheen(g, ys, x0=0, x1=24):
    """The mirror's sheen, before the light pass: on the given rows the interior water takes the light in broken
    runs, with a white glint at the head of each run, so a reflection seems to slide across the surface."""
    src = G.norm(g)
    out = [list(r) for r in src]
    for y in ys:
        for x in range(x0, x1):
            if src[y][x] == "h" and (x + y) % 4 != 0:
                out[y][x] = "X" if (x + y) % 4 == 1 and src[y][x - 1] == "h" else "H"
    return ["".join(r) for r in out]


def ripple(g, y0):
    """Below the waist the figure is a column of water: from row y0 down it bands in the water's mid and shade,
    a row each, like a surface seen edge-on."""
    out = [list(r) for r in G.norm(g)]
    for y in range(y0, 24):
        for x in range(24):
            if out[y][x] == "h" and y % 2 == 0:
                out[y][x] = "w"
    return ["".join(r) for r in out]


def frame(*layers):
    return K.light(stack(*layers), MATS)


# ================================================================ front
FIG_D = rows(1,
    "...........hhhH.X.......",
    ".........hhhhhhHH.......",
    "........hhhhhhhhh.......",
    "........hHHHHHHHh.......",
    "........h##HHH##h.......",
    "........hX#HHHX#h.......",
    "........hHHHwHHHh.......",
    "........#XXXXXX#h.......",
    ".........h#####h........",
    "..........whhhw.........",
    "........hhhhhhhh........",
    ".......hhhhhhhhhh.......",
    "........hhhhhhhh........",
    "........hhhhhhhh........",
    ".........hhhhhh.........",
    "..........hhhh..........",
    "..........whhw..........",
    ".......hh.whhw.hh.......",
    "......h..hhhhhh..h......",
    ".......hh......hh.......")
FIG_D = ripple(sheen(FIG_D, (12, 15)), 16)
# the right hand (screen left) on its hip, elbow out; the left (screen right) raised, wagging a finger
HIP_D = rows(11, ".......h", "......hh", ".....hh", ".....h", "......hh")
FINGER_D = rows(4, "....................H", "...................hH", "...................hh", "..................hh",
                ".................hh", "................hh")

# profile, facing right: the splash streaming back, the grin long and crooked, the finger wagged forward, the hand
# on the hip behind, the column of water bent back as it glides
FIG_R = rows(1,
    ".....X.Hhhh.............",
    "......HHhhhhhh..........",
    ".......hhhhhhhh.........",
    ".......hhhHHHHHh........",
    ".......hhhhH##HH........",
    ".......hhhhHX#HH........",
    ".......hhhhHHHHw........",
    "........hhhhX#XXX#......",
    "........hhhh####........",
    ".........whhhw..........",
    "........hhhhhhh.........",
    ".......hhhhhhhh.........",
    ".......hhhhhhhh.........",
    ".......hhhhhhh..........",
    "........hhhhh...........",
    "........hhhh............",
    ".......whhw.............",
    ".....hh.hhw.hh..........",
    "....h..hhhhh..h.........",
    ".....hh......hh.........")
FIG_R = ripple(sheen(FIG_R, (12, 15)), 16)
FINGER_R = rows(9, "....................H", "...................hH", "...............hhhhh.", "..............hhh")
HIP_R = rows(11, "......h", ".....hh", ".....h.", "......h")

# behind: the back of the splash and head, the finger raised on the left now (screen left)
FIG_U = rows(1,
    ".......X.Hhhh...........",
    ".......HHhhhhhh.........",
    "........hhhhhhhhh.......",
    "........hhhhhhhhh.......",
    "........hhhHHHhhh.......",
    "........hhHHHHHhh.......",
    "........hhhHHHhhh.......",
    "........hhhhhhhhh.......",
    ".........hhhhhhh........",
    "..........whhhw.........",
    "........hhhhhhhh........",
    ".......hhhhhhhhhh.......",
    "........hhhhhhhh........",
    "........hhhhhhhh........",
    ".........hhhhhh.........",
    "..........hhhh..........",
    "..........whhw..........",
    ".......hh.whhw.hh.......",
    "......h..hhhhhh..h......",
    ".......hh......hh.......")
FIG_U = ripple(sheen(FIG_U, (5, 12, 15)), 16)
FINGER_U, HIP_U = G.mirror(FINGER_D), G.mirror(HIP_D)

# the B frames: 1 px higher, the ripples spread wider and the drops moved (rows 17-20 of the raw layer)
RING_D_B = ["..........whhw..........", "......h...whhw...h......", ".....h..hhhhhhhh..h.....", "......hhh......hhh......"]
RING_R_B = [".......whhw.............", "...h....hhw..h...........", "...h..hhhhhh..h.........", "....hhh.....hhh........."]


def hover(layer, ring):
    up = G.shift(layer, 0, -1)
    return G.paste(K.cut(up, 16), ring, 0, 16)


def build_frames():
    out = {}
    out["down_a"] = frame(HIP_D, FIG_D, FINGER_D)
    out["down_b"] = frame(G.shift(HIP_D, 0, -1), hover(FIG_D, RING_D_B), G.shift(FINGER_D, 0, -1))
    out["right_a"] = frame(HIP_R, FIG_R, FINGER_R)
    out["right_b"] = frame(G.shift(HIP_R, 0, -1), hover(FIG_R, RING_R_B), G.shift(FINGER_R, 0, -1))
    out["up_a"] = frame(HIP_U, FIG_U, FINGER_U)
    out["up_b"] = frame(G.shift(HIP_U, 0, -1), hover(FIG_U, RING_D_B), G.shift(FINGER_U, 0, -1))
    return out


FRAMES = build_frames()


def build():
    return K.finish(FRAMES, SHADOW)


NAME = "Mocking reflection"
NOTE = [
    "The Helm-Faced Pool's trickster spirits (D-368), guardians of Kareth Varn's helm, casting Fear and Arcane Bolt: a reflection come loose from the",
    "water, not a soldier's ghost. Silvered water in the Pool's own water ramp, a splash for hair, a sly face (slanted brows, eyes slid aside, a wide",
    "grin), a hand on its hip and a finger wagging; a column of water over a ripple ring for legs. It glides: 1 px higher each B frame, the ripples spread.",
]
SOURCES = [
    "D-368: the Pool's trickster spirits, 4 of them; the party's reflections \"began to misbehave:",
    "  mocking them, chiding them, and telling them to leave\" (the user's recap); guardians of",
    "  Kareth's helm; Fear and Arcane Bolt; they fly, gliding over the pools; a reflection come loose",
    "  from the water, a watery mirror-like figure in the Pool's water palette with a sly, mocking",
    "  face, not a soldier's ghost; apart from the restless spirit at 1x; seen on water and on grass.",
    "Mine: the splash for hair, the hand on the hip and the wagging finger (the chiding).",
]


def pool_cast():
    import mon_restless_spirit as RS
    m, r = build(), RS.build()
    # the crop is squares 0-9 x 2-9 of the Pool: the west pool's water at (2-6, 4-6); (3, 4) and (5, 6) are water, (8, 4) and (8, 8) grass
    return [(m, PAL, "down_a", 3, 4), (m, PAL, "left_b", 5, 6), (m, PAL, "down_b", 8, 4), (m, PAL, "right_a", 8, 8),
            (r, RS.PAL, "down_a", 1, 7), (r, RS.PAL, "left_a", 6, 8)]


def sheet():
    return SS.review_sheet("mocking-reflection", NAME, NOTE, build(), PAL, "reaper", SOURCES, [
        ("Four reflections on the Helm-Faced Pool (its draft tiles): two over the water, two on the bank and grass, beside two restless spirits for the 1x read, 3x and 1x",
         SS.crowd("pool", (0, 2, 9, 9), pool_cast()))])


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("mocking-reflection", build, PAL)
