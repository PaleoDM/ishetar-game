"""Vessan, 24x24, Q-27: the user's own sprite of him from the original game (Art Assets/Monster Sprites/Vessan
*.png) redrawn to the map-sprite grammar. The celestial champion left alone at the Oracle's Shrine until he rotted: a
ring of icy thorns floats over his head, his hair is long and silver-white, his ears long and pointed, his skin a
dead blue-grey, his eyes small points of white light; a ragged charcoal robe with a deep cowl round his shoulders,
a rope belt, bare blue hands and feet. Base for pose, proportions and walk: Shining Force II's Chaz, row 0 (the
robed wizard; D-103), as pass 1 was (npc_vessan.py, the PM's guess, kept as a record).

    python3 -I ch1_vessan.py            # writes out/ch1-vessan-map.png (SF2 order)
    python3 -I ch1_vessan.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402

# 12 colours, ink included. Shared tones: the hair's silver is the halo's ice.
PAL = {
    "#": 0x000000,
    "S": 0x7C9CB8,  # skin, dead blue-grey, lit
    "s": 0x52708C,  # skin
    "k": 0x34485E,  # skin, shade
    "W": 0xFFFFFF,  # the eyes' light
    "H": 0xE4ECF2,  # hair and halo, lit
    "h": 0xA4B4C6,  # hair and halo
    "R": 0x56565E,  # the robe
    "r": 0x3A3A40,  # the robe, shade
    "q": 0x242428,  # the robe, deep folds
    "T": 0xC8A870,  # the rope
    "t": 0x8A6E48,  # the rope, shade
}
ORDER = K.ORDER
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}
E = K.E


def sym(*half):
    """A front view from its left half and centre column (13 keys a row), mirrored about column 12."""
    return [h + h[:12][::-1][:11] for h in half]


def flip12(rows):
    return ["." + r[1:][::-1] for r in G.norm(rows)]


# ---------------------------------------------------------------- down A (base: Chaz r0 f6, the low frame)
# The halo of thorns floats above him, a ring seen edge-on, its thorns up and down. The silver hair swept back from
# a gaunt brow, the eyes two points of light, the long ears out at the sides, the hair falling past his shoulders
# over the cowl. The robe in ragged folds, the rope belt, the
# hands bare at his sides, the hem in tatters over his bare feet.
HALO = K.rows(0, *sym(
    "......h.h.h.h",
    ".....hHHhHHHh",
    "....h.h.h.h..",
))
HEAD_DOWN = K.rows(5,
    ".........kSSSSk.........",
    "....s...hSSSSSSSh...s...",
    ".....sShHSSSSSSSHhSs....",
    ".......hHsWSSSWsHh......",
    ".......hHSSSkSSSHh......",
    ".......hHsSSSSSsHh......",
    ".......hHh.sSs.hHh......",
    ".......hHh.....hHh......",
)
BODY_DOWN = K.rows(11, *sym(
    ".......rRRrRR",
    "......rRRrRRr",
    "......rRrRRrR",
    ".....rqrRRrRR",
    ".....Rq#RRrRR",
    ".....Rq#TTtTT",
    "....kSq#RRrRR",
    "....sSk#RrRRR",
    ".....k#RRRrRR",
    ".....rRrRRqRR",
    ".....q.rRqR.r",
))
FEET_DOWN = K.rows(21, *sym(
    "........sSs..",
))
# the rope's knot and its hanging end, at his left hip
KNOT_DOWN = K.rows(16,
    "..............tT........",
    "..............T.........",
    "..............t.........",
)

# up A: from behind, the halo, the long silver hair down his back over the cowl, the ears, the robe and its rope.
HEAD_UP = K.rows(5,
    ".........hHHHHh.........",
    "....s...hHHHHHHHh...s...",
    ".....sS.hHHhHHHHh.Ss....",
    "........hHHhHHhHh.......",
    "........hHhHHhHHh.......",
    "........hHhHhhHHh.......",
    ".......hHhHhHhHhh.......",
    ".......hHhHhHhHhh.......",
    "........hhHhHhhh........",
)

# right A: three-quarter, facing right, the stride. The halo tilted over him; the hair falling down his back, the
# long ear out behind the cheek, one eye of light, the gaunt profile; the cowl, the robe, the near hand at his side,
# the hem in tatters, the feet apart.
HALO_SIDE = K.rows(0,
    ".......h.h.h.h..........",
    "......hHHhHHHhH.........",
    ".....h.h.h.h.h..........",
)
HEAD_SIDE = K.rows(5,
    "..........hHHHH.........",
    ".........hHHHHHSs.......",
    "....sS..hHHHhSSSS.......",
    ".....sShHHhSSWSSS.......",
    "........hHhSSSSkS.......",
    "........hHhSSSSs........",
    "........hHhhsSs.........",
    "........hHhh............",
)
BODY_SIDE = K.rows(11,
    "........rRRRRr..........",
    ".......rRRrRRRr.........",
    "......rRRrRRRrRr........",
    "......rqRRrRRRRr........",
    "......rqRRrRRRRr........",
    "......rqTTtTTTTr........",
    "......rqRRrRRRRr........",
    "......rRRrRRRRRr........",
    ".....rRRrRRRRRRr........",
    ".....rRqRRrRRqRRr.......",
    ".....q.r.qRr.q.r........",
)
FEET_SIDE = K.rows(21, "......sSs....sSs........")
ARM_SIDE = K.rows(12,
    "..........RRr...........",
    ".........rRRr...........",
    ".........rRRr...........",
    ".........rRr............",
    ".........rRr............",
    "..........SSs...........",
    "..........sSk...........",
)
# the pass (B): the feet together under the hem
FEET_SIDE_B = K.rows(21, ".........sSsSs..........")


def up1(rows):
    return G.shift(G.norm(rows), 0, -1)


def close_top(rows):
    """What a high frame lifts into row 0 closes in ink there, as the outline would above it."""
    return ["".join("#" if c not in ".#" else c for c in rows[0])] + list(rows[1:])


def build():
    body = G.paste(G.paste(BODY_DOWN, KNOT_DOWN), FEET_DOWN)
    body_up = G.paste(G.paste(BODY_DOWN, flip12(KNOT_DOWN)), FEET_DOWN)
    side = G.paste(BODY_SIDE, FEET_SIDE)
    # the high frames: the body 1 px up and the feet swapped under the hem; the halo floats and holds still
    feet_b = K.rows(21, ".......sSs.....sSs......")
    fr = {
        "down_a": K.stack(body, HEAD_DOWN, HALO),
        "down_b": K.stack(G.paste(K.cut(up1(body), 20), feet_b), up1(HEAD_DOWN), HALO),
        "up_a": K.stack(body_up, HEAD_UP, HALO),
        "up_b": K.stack(G.paste(K.cut(up1(body_up), 20), feet_b), up1(HEAD_UP), HALO),
        "right_a": K.stack(side, HEAD_SIDE, ARM_SIDE, HALO_SIDE),
        "right_b": K.stack(G.paste(K.cut(up1(side), 20), FEET_SIDE_B), up1(HEAD_SIDE), up1(ARM_SIDE), HALO_SIDE),
    }
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-vessan-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-vessan-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
