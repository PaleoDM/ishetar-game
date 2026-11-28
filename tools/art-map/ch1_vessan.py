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
# Tall and gaunt over the whole frame. The halo of thorns is an open ring round his head, seen a little from below:
# the back of the ring over his crown, its sides out past his ears with the air showing between, its front behind
# his face; thorns stand out all round it. His silver hair is swept back from a long gaunt face, the eyes two points
# of light, the long ears out at the sides, the hair falling past his shoulders. The cowl, the narrow robe in ragged
# folds dragging on the ground, the rope belt, the bare blue hands hanging at his sides.
HALO = K.rows(0, *sym(
    "......h..h..h",
    ".....hHHHHHHH",
    "...hH........",
    "..hH.........",
    "...hH........",
    ".....hHHHHHHH",
    ".....h.......",
))
HEAD_DOWN = K.rows(4,
    ".........hHHHHh.........",
    "........hHSSSSSHh.......",
    "........hSSSSSSSh.......",
    "....s...hSWSSSWSh...s...",
    ".....sS.hSSSkSSSh.Ss....",
    "........hSsSSSsSh.......",
    "........hHkSSSkHh.......",
    ".......hHh.sSs.hHh......",
    ".......hHh.....hHh......",
    ".......hHh.....hHh......",
)
BODY_DOWN = K.rows(11, *sym(
    "........rRRRr",
    ".......rRRrRR",
    "......rRRrRRr",
    "......rqRRrRR",
    "......Rq#RrRR",
    "......Rq#TTtT",
    ".....kSq#RRrR",
    ".....sSk#RrRR",
    "......k#RRRrR",
    "......rRRrRRq",
    ".....rRqRRrRR",
    ".....q.rRq.Rr",
))
# the rope's knot and its hanging end, at his left hip
KNOT_DOWN = K.rows(16,
    "..............tT........",
    "..............T.........",
    "..............t.........",
)
# the high frame: the hem's tatters swing the other way
HEM_B = K.rows(21, *sym(
    ".....rRqRRrRR",
    "......qr.Rq.R",
))

# up A: from behind, the halo round his head, the long silver hair down his back over the cowl, the ears, the robe
# and its rope.
HEAD_UP = K.rows(4,
    ".........hHHHHh.........",
    "........hHHhHHHHh.......",
    "........hHHhHHhHh.......",
    "....s...hHhHHhHHh...s...",
    ".....sS.hHhHHhHHh.Ss....",
    "........hHhHhhHHh.......",
    "........hHhHhHhHh.......",
    "........hHhHhHhhh.......",
    "........hHhHhHhHh.......",
    "........hhHhHhhhh.......",
    ".........hhHhhhh........",
    "..........hhhh..........",
)

# right A: three-quarter, facing right. The ring tilted round his head; the hair swept back and falling down his
# back, the long ear out behind the cheek, one eye of light, the gaunt profile; the cowl, the narrow robe dragging,
# the near hand at his side, the hem in tatters, longer behind.
HALO_SIDE = K.rows(0,
    ".......h..h..h..........",
    "......hHHHHHHHh.........",
    "....hH.........Hh.......",
    "...hH...........Hh......",
    "....hH.........Hh.......",
    "......hHHHHHHHh.........",
    "......h.................",
)
HEAD_SIDE = K.rows(4,
    "..........hHHHH.........",
    ".........hHHHSSS........",
    "........hHHhSSSSs.......",
    "...sS...hHhSSWSSS.......",
    "....sS.hHHhSSSSkS.......",
    "........hHhSSSSs........",
    "........hHhSkSs.........",
    "........hHhhsSs.........",
    "........hHhh............",
    "........hHh.............",
)
BODY_SIDE = K.rows(11,
    "........rRRRr...........",
    ".......rRRrRRr..........",
    ".......rRRrRRRr.........",
    ".......rqRRrRRr.........",
    ".......rqRRrRRr.........",
    ".......rqTTtTTr.........",
    ".......rqRRrRRr.........",
    ".......rRRrRRRr.........",
    "......rRRrRRRRr.........",
    "......rRqRRrRRqr........",
    ".....rRRqRRrRRRr........",
    ".....q.r.qRr.q.r........",
)
ARM_SIDE = K.rows(12,
    "..........RRr...........",
    ".........rRRr...........",
    ".........rRRr...........",
    ".........rRr............",
    ".........rRr............",
    "..........SSs...........",
    "..........sSk...........",
)
HEM_SIDE_B = K.rows(21,
    "......rRRqRRrRRr........",
    "......q.rqR.rq.r........",
)


def up1(rows):
    return G.shift(G.norm(rows), 0, -1)


def build():
    body = G.paste(BODY_DOWN, KNOT_DOWN)
    body_up = G.paste(BODY_DOWN, flip12(KNOT_DOWN))
    # the high frames: the body 1 px up, the hem still on the ground and swinging; the halo floats and holds still
    fr = {
        "down_a": K.stack(HALO, body, HEAD_DOWN),
        "down_b": K.stack(HALO, G.paste(K.cut(up1(body), 21), HEM_B), up1(HEAD_DOWN)),
        "up_a": K.stack(HALO, body_up, HEAD_UP),
        "up_b": K.stack(HALO, G.paste(K.cut(up1(body_up), 21), HEM_B), up1(HEAD_UP)),
        "right_a": K.stack(HALO_SIDE, BODY_SIDE, HEAD_SIDE, ARM_SIDE),
        "right_b": K.stack(HALO_SIDE, G.paste(K.cut(up1(BODY_SIDE), 21), HEM_SIDE_B), up1(HEAD_SIDE), up1(ARM_SIDE)),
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
