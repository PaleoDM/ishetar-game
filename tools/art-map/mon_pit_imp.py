"""The pit imp's 24x24 map sprite, pass 1 (Chapter 6, Assam's devils at B12): "a cinder with wings and a sting. It is
the one that laughs." An original design on the Chapter 1 imp's body (mon_imp.py): a charcoal hide cracked with
embers, wings of glowing ember membrane, a stinger and horns burning orange, and the fanged mouth opened into a wide
laugh. Provenance: README.md.

    python3 -I mon_pit_imp.py            # writes out/mon-pit-imp-map.png (SF2 order)
    python3 -I mon_pit_imp.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_imp as IM  # noqa: E402  (the shared devil body)
import mon_kit as K  # noqa: E402

# 7 colours, ink included: the imp's keys kept, its red turned to cinder. Charcoal in two tones, ember cracks, wings
# of ember membrane, yellow eyes, and the horns, claws, teeth and stinger burning (the highlight). Apart from the
# Chapter 1 imp (red body, crimson wings) and the fire mephit (orange body, charcoal wings).
PAL = {
    "#": 0x000000,
    "R": 0x787078,  # charcoal hide
    "r": 0x302830,  # charcoal shadow, the wings' bones
    "m": 0xD04830,  # ember membrane
    "E": 0xF88830,  # ember cracks
    "Y": 0xF8E464,  # eyes
    "B": 0xF8D8A0,  # horns, claws, teeth, the stinger, burning (the highlight)
}
ORDER = IM.ORDER
SHADOW = IM.SHADOW

# The laugh: the front's fanged mouth (r B r B r, columns 10-14 of row 11 in down A, row 12 in down B) opens into
# a full row of teeth.
LAUGH = {"down_a": 11, "down_b": 12}


def build():
    fr = IM.build()
    out = {}
    for k in ("up_a", "up_b", "right_a", "right_b", "down_a", "down_b"):
        g = K.mottle(fr[k], "R", "E", 0.2, seed=7 if k.endswith("_a") else 9)
        if k in LAUGH:
            g = K.touch(g, {(x, LAUGH[k]): "B" for x in range(10, 15) if g[LAUGH[k]][x] in "rB"})
        out[k] = g
    out["left_a"] = G.mirror(out["right_a"])
    out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


if __name__ == "__main__":
    K.cli("pit-imp", build, PAL)
