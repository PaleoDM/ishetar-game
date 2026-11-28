"""Meris, 24x24, Q-27: the user's own sprite of her from the original game (Art Assets/Monster Sprites/Meris *.png)
redrawn to the map-sprite grammar, the face built the Lyra A way. A young Caldrow mother carrying her infant Ellie:
brown hair pinned up in a bun with loose strands at her cheeks, a cream blouse with puffed sleeves, a brown dress
and bodice, a white apron tied at the back, brown shoes; the baby in white swaddling cradled in her arms. Base for
pose, proportions and walk: Shining Force II's town folk, row 3 (the young woman; D-103), as pass 1 was
(npc_meris.py, the PM's guess, kept as a record).

    python3 -I ch1_meris.py            # writes out/ch1-meris-map.png (SF2 order)
    python3 -I ch1_meris.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402

# 11 colours, ink included. Shared tones: the white is the apron and the swaddling; the baby's face is her skin.
PAL = {
    "#": 0x000000,
    "H": 0x9C6438,  # hair, lit
    "h": 0x4E2C14,  # hair, dark
    "S": 0xF4CCA4,  # skin
    "s": 0xC88C64,  # skin, shade
    "B": 0xECDCA4,  # the blouse, cream
    "b": 0xB8A26A,  # the blouse, shade
    "D": 0xA2703E,  # the dress, brown
    "d": 0x66401E,  # the dress, dark; her shoes
    "W": 0xF6F2E6,  # the apron, the swaddling
    "w": 0xC6BEA6,  # their shade
}
ORDER = K.ORDER
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}
E = K.E


def sym(*half):
    """A front view from its left half and centre column (13 keys a row), mirrored about column 12."""
    return [h + h[:12][::-1][:11] for h in half]


def flip12(rows):
    return ["." + r[1:][::-1] for r in G.norm(rows)]


# ---------------------------------------------------------------- down A (base: town folk r3 f6)
# The bun pinned on top of her head with its dark tie; the hair parted and drawn back, the fringe's black underside
# with the brow pairs, Lyra A's eyes and nose, a loose strand at each cheek. The puffed cream sleeves; the baby across
# her chest in white swaddling, its face at her right arm (the viewer's left), her hands round it; the brown bodice
# and dress, the white apron from her waist to her knees; her shoes under the hem.
# the bun: its own small knot with its own ink, pinned on top of the crown (as Gertrude's)
BUN = K.rows(0, *sym(
    "...........hH",
    "..........hHH",
))
HEAD_DOWN = K.rows(2, *sym(
    ".........hHHh",
    ".......hHhHHH",
    ".......hHH###",
    ".......hHH##S",
    "......hH#SS#S",
    "......hh#sS#S",
    ".......h.#sSS",
    "..........#sS",
))
BODY_DOWN = K.rows(10,
    "......BBbdDDDDDdbBB.....",
    ".....BBb#SSwWWWWw#bBB...",
    ".....Bbb#SsWWWwWWw#bB...",
    "......sS#wWWWWWww#Ss....",
    "......Ss##########sS....",
    ".......dDDWWWWWWDDd.....",
    ".......dDDWWWwWWDDd.....",
    "......dDDdWWwWWWdDDd....",
    "......dDDdWWWWwWdDDd....",
    "......dDDDdwwwwdDDDd....",
    ".....dDDdDDDdDDDDdDDd...",
)
FEET_DOWN = K.rows(21, "........dd.....dd.......")
FEET_DOWN_B = K.rows(21, ".......dd.....dd........")

# up A: from behind. The bun and the hair drawn up to it, the nape; the cream sleeves, the brown bodice, the apron's
# bow at the small of her back and its ties, the dress; the swaddling's edge showing past her left arm.
HEAD_UP = K.rows(2, *sym(
    ".........hHHh",
    ".......hHhHHH",
    ".......hHhHhH",
    ".......hHHhHH",
    "......hhHhHHh",
    "......hhHhHhH",
    ".......h.hhHh",
    "..........sSS",
))
BODY_UP = K.rows(10,
    "......BBbdDDDDDdbBB.....",
    ".....BBbbdDDDDDdbbBBW...",
    ".....BbbddDDDDDddbbBw...",
    "......bBdDDDDDDDdBb.....",
    "......sSdDWwWwWDdSs.....",
    ".......dDDDwWwDDDd......",
    ".......dDDDWdWDDDd......",
    "......dDDdDWdWDDDDd.....",
    "......dDDdDDDDDdDDd.....",
    "......dDDDdDDDDdDDd.....",
    ".....dDDdDDDdDDDDdDDd...",
)

# right A: three-quarter, facing right, the pass (town folk r3 f2, high). The bun at the back of her head, the
# fringe, one eye, the nose, a loose strand at her cheek; the baby cradled in front of her chest, its face toward
# her; her near arm under it; the apron down her front; the dress; the feet together.
BUN_SIDE = K.rows(0,
    "......hHh...............",
    ".....hHHHh..............",
    "......hHh...............",
)
HEAD_SIDE = K.rows(2,
    ".........hHHHh..........",
    ".......hHHHHHHh.........",
    ".......hHhHH###.........",
    ".......hHHH##SS.........",
    ".......hHh#SS#SS........",
    ".......hhh#sS#SS........",
    "........hh.#sSs.........",
    "............#s..........",
)
BODY_SIDE = K.rows(10,
    "........BBbdDDd.........",
    ".......BBbb#WWWwSS#.....",
    ".......Bbbb#WWwWSs#.....",
    "........sSS#wwwww#......",
    "........dDS########.....",
    "........dDDDWWWW........",
    "........dDDDWWWw........",
    ".......dDDDdWWWW........",
    ".......dDDDdWWwW........",
    ".......dDDDDdwww........",
    "......dDDdDDDdDDd.......",
)
FEET_SIDE = K.rows(21, "........ddddd...........")
# the stride (B): her feet apart, the hem swung forward, 1 px lower
FEET_SIDE_B = K.rows(21, "......dd....dd..........")


def down1(rows):
    return G.shift(G.norm(rows), 0, 1)


def build():
    # front and back don't bob (as the base): the feet swap under the hem. In profile the pass is high and the
    # stride 1 px lower.
    fr = {
        "down_a": K.stack(BUN, G.paste(BODY_DOWN, FEET_DOWN), HEAD_DOWN),
        "down_b": K.stack(BUN, G.paste(BODY_DOWN, FEET_DOWN_B), HEAD_DOWN),
        "up_a": K.stack(G.paste(BODY_UP, flip12(FEET_DOWN)), HEAD_UP, BUN),
        "up_b": K.stack(G.paste(BODY_UP, flip12(FEET_DOWN_B)), HEAD_UP, BUN),
        "right_a": K.stack(G.paste(BODY_SIDE, FEET_SIDE), HEAD_SIDE, BUN_SIDE),
        "right_b": K.stack(G.paste(K.cut(down1(BODY_SIDE), 21), FEET_SIDE_B), down1(HEAD_SIDE), down1(BUN_SIDE)),
    }
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-meris-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-meris-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
