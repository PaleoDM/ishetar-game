"""The brimstone lemure's 24x24 map sprite, pass 1 (Chapter 6, Assam's devils at B12): "a lump of the lowest devil,
called up and left to burn". An original design on the Chapter 1 lemure's body (mon_lemure.py): its frames recoloured
to an ash-and-sulphur crust with burning orange cracks, sulphur crystals broken over the crust, and a crown of small
flames licking off its head. Provenance: README.md.

    python3 -I mon_brimstone_lemure.py            # writes out/mon-brimstone-lemure-map.png (SF2 order)
    python3 -I mon_brimstone_lemure.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
import mon_lemure as L  # noqa: E402  (the shared lemure body)

# 7 colours, ink included, after the game's placeholder for it (ash browns and a sulphur glow): the lemure's keys kept,
# its flesh turned to crust. Shared tones: the burning orange is the cracks and the flames' body; the sulphur white is
# the hottest crack, the flame tips and the highlight.
PAL = {
    "#": 0x000000,
    "W": 0xF8F0A0,  # sulphur white: the hottest crack, the flame tips (the highlight)
    "Y": 0xF8A020,  # burning orange: the cracks, the flames
    "O": 0xB8A070,  # ash crust, lit
    "o": 0x887048,  # ash crust
    "d": 0x584028,  # crust, dark
    "S": 0xE0D040,  # sulphur crystals
}
ORDER = L.ORDER
SHADOW = L.SHADOW

# The flames: three small tongues off the crown, drawn before the lemure's 2 px drop (L.build shifts every frame
# down 2), so they sit on its head. The B frames squash 2 px lower, and the flames go with them.
FLAMES = {
    "down": ["...........W............", "..........YY.W..........", "..........YYYY.........."],
    "up": ["...........W............", "..........YY.W..........", "..........YYYY.........."],
    "right": ["............W...........", "...........YY.W.........", "...........YYYY........."],
}
TOP = {"down_a": 1, "up_a": 1, "right_a": 1, "down_b": 3, "up_b": 3, "right_b": 3}


def crust(rows, seed):
    """Sulphur crystals broken over the lit crust (mon_kit.mottle), so the body isn't one ash field."""
    return K.mottle(rows, "O", "S", 0.22, seed=seed)


def build():
    out = {}
    for k, v in L.FRAMES.items():
        view = k.split("_")[0]
        g = crust(G.norm(v), 3 if k.endswith("_a") else 5)
        g = G.paste(g, FLAMES[view], 0, TOP[k])
        out[k] = G.shadow(G.outline(G.shift(g, 0, 2)), SHADOW)
    out["left_a"] = G.mirror(out["right_a"])
    out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


if __name__ == "__main__":
    K.cli("brimstone-lemure", build, PAL)
