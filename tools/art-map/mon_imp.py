"""The imp's 24x24 map sprite, pass 1 (a Chapter 1 monster, the devils that chase Meris to the South Gate at B1): an
original design, drawn as keyed grids to the map-sprite grammar. It flies: its walk is a flap (wings raised in each
pair's A frame, swept down in its B frame, as Luke's are), over a small detached shadow. Body and wings are stacked
as separately outlined layers, the way the winged Azrael is built. Provenance: README.md.

    python3 -I mon_imp.py            # writes out/mon-imp-map.png (SF2 order)
    python3 -I mon_imp.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")

# 6 colours, ink included: devil red in two tones, a darker crimson for the wing membrane, yellow eyes, and bone for
# the horns, fangs, claws and stinger (the sprite's highlight).
PAL = {
    "#": 0x000000,
    "R": 0xD84434,  # skin, devil red
    "r": 0x7C1C1C,  # skin shadow, the wings' bones
    "m": 0xA83C48,  # wing membrane
    "Y": 0xF8E464,  # eyes
    "B": 0xECDCBC,  # horns, fangs, claws, the stinger (the highlight)
}
ORDER = ["up_a", "up_b", "right_a", "right_b", "left_a", "left_b", "down_a", "down_b"]
SHADOW = {21: (8, 16), 22: (8, 16), 23: (9, 15)}  # small and detached: it flies


def stack(*layers):
    """Each layer outlined on its own, then laid over the ones before it: a part in front gets its own ink ring."""
    out = ["." * 24] * 24
    for l in layers:
        out = G.paste(out, G.outline(G.norm(l)))
    return out


def rows(n, *lines):
    return ["." * 24] * n + list(lines) + ["." * 24] * (24 - n - len(lines))


# the body, front-on: horns, yellow eyes, a fanged grin, a pot belly, claws, dangling legs, the tail and stinger
BODY_FRONT = rows(6,
    "..........B...B.........",
    "..........BRRRB.........",
    ".........RRRRRRR........",
    ".........RY#R#YR........",
    ".........rRRRRRr........",
    "..........rBrBr.........",
    "..........RRRRR.........",
    ".........BRRrRRB........",
    "..........RrRrR.........",
    "...........R.R...rB.....",
    "..........rR.Rr.r.......",
    "..........B...B.r.......",
    "...............r........")
# wings raised (A): two bat fans from the shoulders, tips in the top corners
WINGS_UP = rows(3,
    "..r..................r..",
    "..rr................rr..",
    "..rmr..............rmr..",
    "..rmmr............rmmr..",
    "..rmmmr..........rmmmr..",
    "...rmmmr........rmmmr...",
    "...rmmmmr......rmmmmr...",
    "....rmmmmr....rmmmmr....",
    ".....r.m.mr..rm.m.r.....",
    "...........rr...........")
# wings swept down (B): fanned low and out beside the body
WINGS_DOWN = rows(10,
    ".........rr..rr.........",
    "......rrrmr..rmrrr......",
    "....rrmmmmr..rmmmmrr....",
    "..rrmmmmmr....rmmmmmrr..",
    "..rmmmmmr......rmmmmmr..",
    "..r.m.mr........rm.m.r..",
    "..r..r............r..r..")

DOWN_A = stack(WINGS_UP, BODY_FRONT)
DOWN_B = stack(G.shift(WINGS_DOWN, 0, 1), G.shift(BODY_FRONT, 0, 1))

# from behind: the back of the head and horns, the wings over the back, the tail hanging
BODY_BACK = rows(6,
    "..........B...B.........",
    "..........BRRRB.........",
    ".........RRRRRRR........",
    ".........RRRrRRR........",
    ".........rRRRRRr........",
    "..........rRRRr.........",
    "..........RRrRR.........",
    ".........BRRrRRB........",
    "..........RRrRR.........",
    "...........RrR..........",
    "..........rR.Rr.........",
    "..........B.r.B.........",
    "............r...........",
    "...........rB...........")
UP_A = stack(BODY_BACK, WINGS_UP)
UP_B = stack(G.shift(BODY_BACK, 0, 1), G.shift(WINGS_DOWN, 0, 1))

# profile: the snout and horn forward, one eye, the far wing behind the body and the near wing over it
BODY_SIDE = rows(6,
    ".........B..............",
    ".........BRRB...........",
    "........RRRRRR..........",
    "........RRR#YRB.........",
    "........rRRRRRR.........",
    ".........rRBrB..........",
    ".........RRRR...........",
    "........RRrRRB..........",
    ".........RrRR...........",
    "..........RR............",
    "......r..rRRr...........",
    ".....Br..B..B...........",
    ".......rr...............")
WING_SIDE_UP = rows(3,
    "...r....................",
    "...rr...................",
    "...rmr..................",
    "...rmmr.................",
    "...rmmmr................",
    "....rmmmr...............",
    "....rmmmmr..............",
    ".....rmmmmr.............",
    "......r.m.mr............",
    "...........r............")
WING_SIDE_DOWN = rows(10,
    "...........rr...........",
    ".......rrrmmr...........",
    ".....rrmmmmr............",
    "...rrmmmmmr.............",
    "...rmmmmmr..............",
    "...r.m.mr...............",
    "...r..r.................")
RIGHT_A = stack(WING_SIDE_UP, BODY_SIDE)
RIGHT_B = stack(G.shift(WING_SIDE_DOWN, 0, 1), G.shift(BODY_SIDE, 0, 1))

STACKED = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    out = {k: G.shadow(v, SHADOW) for k, v in STACKED.items()}
    out["left_a"] = G.mirror(out["right_a"]); out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        for k in sys.argv[1:]:
            print(G.ascii(fr[k], k))
        sys.exit()
    os.makedirs(OUT, exist_ok=True)
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "mon-imp-map.png"))
    print("wrote", os.path.join(OUT, "mon-imp-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
