"""The spined devil's 24x24 map sprite, pass 1 (a Chapter 1 monster, the spine-throwing devils at B1): an original
design on the imp's body (mon_imp.py), recoloured, set on walking legs, with a bristling mantle of quills where the
imp has wings. Drawn as keyed grids to the map-sprite grammar. Provenance: README.md.

    python3 -I mon_spined-devil.py            # writes out/mon-spined-devil-map.png (SF2 order)
    python3 -I mon_spined-devil.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")

import mon_imp as IM  # noqa: E402  (the shared devil body)

# 6 colours, ink included: a bruised devil red in two tones, yellow eyes, and the quills in bone and its shade
# (the bone is also the horns, fangs and claws, and the sprite's highlight).
PAL = {
    "#": 0x000000,
    "R": 0xB04A5C,  # hide, a bruised devil red
    "r": 0x5C1C34,  # hide shadow
    "Y": 0xF8E464,  # eyes
    "B": 0xECDCBC,  # spines, horns, fangs, claws (the highlight)
    "b": 0x9C8868,  # spine shade
}
ORDER = IM.ORDER
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}
stack, rows = IM.stack, IM.rows


def legs(body, step):
    """The imp's dangling legs replaced by walking ones that reach the ground (step 0: left foot forward)."""
    g = [r for r in G.norm(body)][:15] + ["." * 24] * 9
    walk = [
        ["..........RrRrR.........", "...........R..R.........", "..........rR..Rr........", "..........R....R........", ".........BB....rB......."],
        ["..........RrRrR.........", "...........R..R.........", "..........rR..Rr........", "..........R....R........", "..........Br....BB......"],
    ][step]
    return G.paste(g, walk, 0, 15)


# ---------------------------------------------------------------- the spined devil: the imp's body (mon_imp.py),
# recoloured to a bruised red, on walking legs, with quills where the imp has wings
# a bristling mantle of spines behind the body, where the imp has wings: they fan out over the shoulders
SPINES_FRONT = rows(5,
    ".......B.......B........",
    "....B..Bb.....bB..B.....",
    ".....B.Bb.....bB.B......",
    "..B..BbBb.....bBbB..B...",
    "...BBb#Bb.....bB#bBB....",
    ".BBbb#bb.......bb#bbBB..",
    "...Bbbb.........bbbB....",
    ".....b...........b......")
SPINES_SIDE = rows(5,
    ".....B..................",
    "..B..Bb.................",
    "...B.Bb.B...............",
    "...BbBbB................",
    ".BBb#bb.................",
    "..Bbbb..................",
    "....b...................")
FRONT = [legs(IM.BODY_FRONT, 0), legs(IM.BODY_FRONT, 1)]
BACK = [legs(IM.BODY_BACK, 1), legs(IM.BODY_BACK, 0)]
SIDE_BODY = G.norm(IM.BODY_SIDE)[:15] + ["." * 24] * 9
SIDE = [G.paste(SIDE_BODY, ["........rRR.............", ".......rR..R............", "......rR....R...........", ".....BB......BB........."], 0, 15),
        G.paste(SIDE_BODY, ["........rRR.............", "........RR..............", "........rR..............", ".......BBR..............".replace("R", "B")], 0, 15)]
# lowered so the feet stand on row 22; each pair's B frame rides 1 px higher (the bob)
FR = {
    "down_a": stack(G.shift(SPINES_FRONT, 0, 3), G.shift(FRONT[0], 0, 3)),
    "down_b": stack(G.shift(SPINES_FRONT, 0, 2), G.shift(FRONT[1], 0, 2)),
    "up_a": stack(G.shift(BACK[0], 0, 3), G.shift(SPINES_FRONT, 0, 3)),
    "up_b": stack(G.shift(BACK[1], 0, 2), G.shift(SPINES_FRONT, 0, 2)),
    "right_a": stack(G.shift(SPINES_SIDE, 0, 3), G.shift(SIDE[0], 0, 3)),
    "right_b": stack(G.shift(SPINES_SIDE, 0, 2), G.shift(SIDE[1], 0, 2)),
}


def build():
    out = {k: G.shadow(v, SHADOW) for k, v in FR.items()}
    out["left_a"] = G.mirror(out["right_a"]); out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        for k in sys.argv[1:]:
            print(G.ascii(fr[k], k))
        sys.exit()
    os.makedirs(OUT, exist_ok=True)
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "mon-spined-devil-map.png"))
    print("wrote", os.path.join(OUT, "mon-spined-devil-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
