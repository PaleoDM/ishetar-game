"""The starspawn grue's 24x24 map sprite, pass 1 (Chapter 2, the Breached Hollow): an original design, drawn as keyed
grids to the map-sprite grammar. A bloated ball that is mostly mouth, no eyes, a glowing lure on a stalk (it darts
out of the dark), four stubby clawed legs. The starspawn share one skyrock palette; the grue, mangler and seer
differ in shape. Provenance: README.md.

    python3 -I mon_grue.py            # writes out/mon-grue-map.png (SF2 order)
    python3 -I mon_grue.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows  # noqa: E402

# 8 colours, ink included: the starspawn violet in three tones, the lure's glow (also the specks on its hide), the
# teeth (the highlight), and the maw's two reds.
PAL = {
    "#": 0x000000,
    "P": 0xE8B8F8,  # flesh, lit
    "V": 0xA868D0,  # flesh
    "v": 0x5C2C88,  # flesh shade
    "C": 0x58E8D0,  # glow: the lure, the specks
    "W": 0xF8F4E0,  # teeth, claws, the lure's core (the highlight)
    "M": 0xE04868,  # tongue, gums
    "m": 0x781838,  # the maw
}
ORDER = K.ORDER
SHADOW = {21: (6, 18), 22: (6, 18), 23: (8, 16)}

CREASE = {"down": [(9, 10), (10, 11), (15, 10), (14, 11), (11, 8), (12, 8)],
          "up": [], "right": [(13, 10), (14, 11), (8, 9), (9, 9), (6, 13), (7, 14)]}


def hide(g, view):
    """Bloat creases by hand, then the violet broken into dabs: shade low and right, light high and left."""
    g = K.touch(g, {p: "#" for p in CREASE[view]})
    g = K.mottle(g, "V", "v", 0.35, 3, lambda x, y: x + y > 24 or y > 15)
    g = K.mottle(g, "V", "P", 0.22, 5, lambda x, y: x + y < 22)
    g = K.mottle(g, "V", "#", 0.07, 7)
    g = K.mottle(g, "v", "#", 0.16, 9)
    g = K.mottle(g, "v", "V", 0.16, 11)
    g = K.mottle(g, "M", "m", 0.3, 13)
    return K.mottle(g, "m", "#", 0.2, 15)


# front: the lure above, the grin across the whole front, the belly below it, four legs
DOWN_A = hide(rows(3,
    "...........CC...........",
    "..........CWCC..........",
    "...........CC...........",
    "............v...........",
    "...........VVv..........",
    ".........VPPVVvv........",
    ".......VPPVVCVVvvv......",
    "......VPVVVVVVVVCvv.....",
    ".....VVVVCVVVVVVVvvv....",
    ".....V#W#W#W#W#W#W#v....",
    "....VV#mmmMMMMMmmm#vv...",
    "....VV#mMMMMMMMMMm#vv...",
    ".....V##W#W#W#W#W##v....",
    ".....v#############v....",
    "......vvVvVvvvVvVvv.....",
    ".......vvvvvvvvvvv......",
    ".......Vv.Vv.vV.vV......",
    ".......WW.WW.WW.WW......"), "down")
DOWN_B = K.legs(DOWN_A, 18, [
    ".......vvvvvvvvvvv......",
    ".......Vv.Vv.vV.vV......",
    ".......WW.Vv.vV.WW......",
    "..........WW.WW........."], -1)

# behind: the lure, the bloated back in three folds with glowing specks, the legs' heels
UP_A = hide(rows(3,
    "...........CC...........",
    "..........CCWC..........",
    "...........CC...........",
    "...........v............",
    "...........VVv..........",
    ".........VPPVVvv........",
    ".......VPPVVVVCvvv......",
    "......VPVV#####VCvv.....",
    ".....VVV##VCVVV##vvv....",
    ".....V##VVVVVCVVV##v....",
    "....VVVVCVVVVVVVVCVvv...",
    "....VVVVV#######Vvvvv...",
    ".....VC##VVVCVVV##vv....",
    ".....##vvVVVVVVVvv##....",
    "......vvvvvVVVvvvvv.....",
    ".......vvvvvvvvvvv......",
    ".......Vv.vv.vv.vV......",
    ".......vv.vv.vv.vv......"), "up")
UP_B = K.legs(UP_A, 18, [
    ".......vvvvvvvvvvv......",
    ".......Vv.vv.vv.vV......",
    ".......vv.vv.vv.vv......",
    "..........vv.vv........."], -1)

# profile: the lure arcs forward over the jaws, the maw opens forward, near legs lit and far legs dark
RIGHT_A = hide(rows(3,
    "...........vvvv.........",
    "..........v....CC.......",
    "..........v...CWCC......",
    "..........v....CC.......",
    ".........VVVv...........",
    ".......VPPVVVvv.........",
    "......VPPVVCVVVvv.......",
    ".....VPVVVVVVVVVvv......",
    ".....VVVCVVVVVVVVvvv....",
    "....VVVVVVVV#W#W#W#W....",
    "....VVVCVVV#mmmmMMMM....",
    "....vVVVVVV#mmMMMMMM....",
    "....vvVVVVVV#W#W#W#W....",
    "....vvvVVVvvvvvvvvvv....",
    ".....vvvvvvvvvvvvvv.....",
    "......vvvvvvvvvvvv......",
    ".......Vv.vv..Vv.vv.....",
    ".......WW.WW..WW.WW....."), "right")
RIGHT_B = K.legs(RIGHT_A, 18, [
    "......vvvvvvvvvvvv......",
    "........Vv.vv.Vv.vv.....",
    "........Vv.vv.Vv.vv.....",
    "........WW.WW.WW.WW....."], -1)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish({k: K.stack(K.G.shift(v, 0, 1)) for k, v in FRAMES.items()}, SHADOW)


if __name__ == "__main__":
    K.cli("grue", build, PAL)
