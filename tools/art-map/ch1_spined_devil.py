"""The spined devil, 24x24, Q-27: the user's own sprite of it from the original game (Art Assets/Monster Sprites/
Spined Devil *.png) redrawn to the map-sprite grammar. A crouching red devil: big curved horns of bone, glowing
yellow eyes, pointed ears, a fanged mouth, dark red bat wings spread behind it, spines down its shoulders and back,
clawed hands and feet, a long spined tail ending in a barb. Base for pose, proportions and walk: Shining Force II's
lesser demon (enemies/lesser-demon.png, the map-size frames; D-103).

    python3 -I ch1_spined_devil.py            # writes out/ch1-spined-devil-map.png (SF2 order)
    python3 -I ch1_spined_devil.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402

# 9 colours, ink included. Shared tones: the bone is the horns, the fangs, the claws and the spines' tips.
PAL = {
    "#": 0x000000,
    "R": 0xE85434,  # skin, lit
    "r": 0xB82818,  # skin
    "d": 0x701410,  # skin, shade
    "m": 0x7C1C20,  # wing membrane, a darker maroon than the skin
    "n": 0x420C10,  # wing membrane, shade; the wings' bones
    "H": 0xECD8A8,  # bone, lit: horns, fangs, claws
    "h": 0xA48C5C,  # bone
    "Y": 0xF8E040,  # the eyes
}
ORDER = K.ORDER
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}
E = K.E


def sym(*half):
    """A front view from its left half and centre column (13 keys a row), mirrored about column 12."""
    return [h + h[:12][::-1][:11] for h in half]


# ---------------------------------------------------------------- down A (base: the lesser demon's down)
# Horns rising from the brow and curving out; the head with its ears, the yellow eyes under an ink brow, the fanged
# mouth; the muscled chest, the shoulder spines; the arms bent with their claws out; the legs in a wide crouch with
# clawed feet. The wings spread behind, their bones in ink and shade, their trailing edges scalloped.
DOWN_TOP = K.rows(1, *sym(
    ".....h.......",
    ".....hH......",
    "......hH.....",
    ".......hHhRRR",
    "........RRRRR",
    "......rrR##RR",
    ".......rRYYRR",
    "........rRRRd",
    "........r#H##",
    ".........rddd",
    "....hRRRRrrRR",
    "...HrRRdRRrRd",
    "...rRd.rRRrRr",
    "..rRd..rRdrRd",
    "..HhH..drRRrd",
))
WINGS_DOWN = K.rows(2, *sym(
    "...n.........",
    "..nmn........",
    "..nmmn.......",
    "..nmmmn......",
    "..nmnmmn.....",
    "..nmnmmmn....",
    "..nnmnmmn....",
    "..nmnmnmn....",
    "..nmnmnmn....",
    "..n.nmnmn....",
    "....n.n.n....",
))


# The legs in a wide crouch, clawed feet: the right foot steps (row 21), the left is tucked (row 20).
LEGS_DOWN = K.rows(16,
    ".......rRRd.d.dRRr......",
    "......rRRd.....dRRr.....",
    ".....rRd.........dRr....",
    ".....rRd........dRr.....",
    ".....HrdH.......dRr.....",
    "...............HdrrH....",
)
# The tail, behind the legs: down between them to the ground, and along it behind the right foot to its barb.
TAIL_DOWN = K.rows(17,
    "............d...........",
    "...........rd...........",
    "...........rd...........",
    "............rd.......H..",
    ".............rrdddddHh..",
)

# up A: from behind, the horns and ears, the spikes of bone down the spine, the wings spread from the shoulder
# blades, the tail hanging down in front of the legs and out to its barb.
UP_TOP = K.rows(1, *sym(
    ".....h.......",
    ".....hH......",
    "......hH.....",
    ".......hHhRRR",
    "........RRRRR",
    "......rrRRRRR",
    ".......rRRRRR",
    "........rRRRr",
    "........rrRRr",
    ".........rrdd",
    "....hRRRRrrdH",
    "...HrRRdRRrdd",
    "...rRd.rRRrdH",
    "..rRd..rRdrdd",
    "..HhH..drRRdH",
))
TAIL_UP = K.rows(16,
    "............d...........",
    "............rd..........",
    "............rd..........",
    ".............rd.........",
    "..............rdd...H...",
    "...............rrdHhH...",
)

# right A: three-quarter, facing right, the stride. The horns sweep back; the ear at the back of the head, one
# yellow eye under the brow, the snout with its fangs at the front; the spines down the neck; the near arm reaching
# forward with its claws; the back leg and the front leg wide apart; the near wing spread back and up; the tail
# trailing back and curling up to its barb.
SIDE_TOP = K.rows(1,
    ".........hH.............",
    ".........hHh............",
    "..........hHh...........",
    "...........hRRRR........",
    "..........rRRRRRR.......",
    ".........rrRR##RR.......",
    "..........rRRRYRRR......",
    "...........rRRRRRRd.....",
    "...........rR#H#H#......",
    "............rdddd.......",
    ".........hRRRRrr........",
    "........HrRRRRRRrR......",
    "........rRRdRRRdrRd.....",
    "........rRdRRRRd.rRd....",
    ".........rRRRd....HhH...",
    ".........rRRd...........",
)
LEGS_SIDE = K.rows(17,
    "........rRRdrRd.........",
    ".......rRd...rRd........",
    "........rRd...rRd.......",
    ".........rd....rRd......",
    "......HrrdH...HrrdH.....",
)
# the pass (B): the feet together under the body, which rides 1 px higher
LEGS_SIDE_B = K.rows(16,
    ".........rRRrd..........",
    ".........rRdrRd.........",
    "........rRd.rRd.........",
    "........rRd..rd.........",
    "........rd...rd.........",
    "......HrrdH.HrrdH.......",
)
WING_SIDE = K.rows(2,
    "..n.....",
    ".nmn....",
    ".nmmn...",
    ".nmmmn..",
    ".nmnmmn.",
    ".nmnmmmn",
    ".nnmnmmmn",
    ".nmnmnmmn",
    ".nmnmnmnn",
    ".n.nmnmnn",
    "...n.n.n.",
)
TAIL_SIDE = K.rows(14,
    "..H.....................",
    ".HhH....................",
    "..rd....................",
    "..rd....................",
    "...rddrr................",
    ".....rrdd...............",
)
DOWN_BODY = G.paste(DOWN_TOP, LEGS_DOWN)


def flip12(rows):
    """Mirrored about column 12, the axis the front views are drawn on (G.mirror flips about 11.5)."""
    return ["." + r[1:][::-1] for r in G.norm(rows)]


def close_top(rows):
    """What a high frame lifts into row 0 closes in ink there, as the outline would above it."""
    return ["".join("#" if c not in ".#" else c for c in rows[0])] + list(rows[1:])


def high(top, legs):
    """The high frame of a pair: the body 1 px up, the legs swapped (mirrored) under it, the feet still down."""
    up = G.shift(G.norm(top), 0, -1)
    return G.paste(up, flip12(legs))


def build():
    fr = {
        "down_a": K.stack(WINGS_DOWN, TAIL_DOWN, DOWN_BODY),
        "down_b": close_top(K.stack(G.shift(WINGS_DOWN, 0, -1), G.shift(TAIL_DOWN, 0, -1), high(DOWN_TOP, LEGS_DOWN))),
        "up_a": K.stack(WINGS_DOWN, G.paste(UP_TOP, LEGS_DOWN), TAIL_UP),
        "up_b": close_top(K.stack(G.shift(WINGS_DOWN, 0, -1), high(UP_TOP, LEGS_DOWN), G.shift(TAIL_UP, 0, -1))),
        "right_a": K.stack(WING_SIDE, TAIL_SIDE, G.paste(SIDE_TOP, LEGS_SIDE)),
        "right_b": close_top(K.stack(G.shift(WING_SIDE, 0, -1), G.shift(TAIL_SIDE, 0, -1),
                                     G.paste(G.shift(SIDE_TOP, 0, -1), LEGS_SIDE_B))),
    }
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-spined-devil-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-spined-devil-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
