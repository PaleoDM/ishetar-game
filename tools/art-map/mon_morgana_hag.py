"""Morgana's hag form, 24x24 map sprite, pass 1 (Chapter 4, the portrait sitting at the Lily; she flees at zero): an
original design, drawn as keyed grids to the map-sprite grammar. The youngest sister and the painter with her
glamour dropped: small and hunched, a rose beret cocked over bushy plum curls, mauve skin, a long nose, gold eyes and a
smug grin, a paint-spattered rose smock, a long brush raised like a wand and her palette in the other hand. The
smallest of the three hags. Provenance: README.md.

    python3 -I mon_morgana_hag.py            # writes out/mon-morgana-hag-map.png (SF2 order)
    python3 -I mon_morgana_hag.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 12 colours, ink included, after her portrait (art-portrait/morgana.py): plum curls in two (lifted a step so her
# head reads against the ink), mauve skin in three, the rose of her beret and smock in three, gold (eyes, the brush's
# handle), the palette's wood, and white (teeth, paint, the bristles; the highlight).
PAL = {
    "#": 0x000000,
    "H": 0x9C70A0,  # curls, lit
    "h": 0x5C3460,  # curls
    "S": 0xD8B4C4,  # skin, lit
    "s": 0x987484,  # skin
    "e": 0x5C4054,  # skin shade
    "Q": 0xFCB4D8,  # rose, lit
    "P": 0xB44890,  # rose: the beret, the smock
    "p": 0x6C2448,  # rose shade
    "Y": 0xE0BC48,  # gold: eyes, the brush's handle, a paint dab
    "w": 0xA87038,  # the palette's wood
    "W": 0xFCFCE4,  # teeth, paint, bristles (the highlight)
}
ORDER = K.ORDER
SHADOW = {21: (6, 18), 22: (5, 19), 23: (7, 17)}
MATS = [("s", "S", "e"), ("P", "Q", "p"), ("h", "H", "h")]

# front: the beret cocked to one side over bushy curls, gold eyes, a long nose, a grin, the spattered smock
FRONT = sym(3,
    ".........PPPP",
    ".......PPPPPP",
    ".......pPPPPP",
    "......hHhhHhh",
    ".....hHhh#SSS",
    ".....HhH#Y#SS",
    "....hHhHssSss",
    "....HhhH#W#W#",
    "....hHhh.sSss",
    ".....hHhPPPPP",
    ".....PPPPPPPP",
    "....PPPPPPPPP",
    "....PPPPPPPPP",
    "....PPPPPPPPP",
    "...PPPPPPPPPP",
    "...PPPPPPPPPP",
    "...p#p#p#p#p#",
    ".........ss..",
    "........ppp..")
# the beret cocked toward her right (the viewer's left); spatters of paint on the smock
FRONT = touch(FRONT, {(5, 4): "P", (6, 4): "P", (5, 5): "p", (6, 5): "P", (17, 3): ".", (18, 4): "."})
SPATTER = {(8, 14): "Y", (14, 15): "W", (11, 17): "Y", (16, 13): "W", (9, 17): "W", (15, 18): "Y", (7, 16): "#",
           (13, 13): "#", (17, 17): "#"}
FRONT = K.streaks(touch(FRONT, SPATTER), "P", (6, 12, 18), 15, 19)
BRUSH = rows(1, "W", "WW", ".WY", "..Y", "..Y", "...Y", "...Y", "....Y", "....Y", "....ss", ".....ss", "......s")
PALETTE = rows(12, "..................sss", ".................wwwww", "................wPwYww", "................wwWw.w",
               ".................wwww", "..................ss")
DOWN_A = K.light(stack(FRONT, BRUSH, PALETTE), MATS)
DOWN_B = K.light(stack(K.bob(FRONT, 3, 20, 1), G.shift(BRUSH, 0, 1), G.shift(PALETTE, 0, 1)), MATS)

# behind: the beret, the curls over her shoulders, the smock's back with its bow, the brush on the right
BACK = sym(3,
    ".........PPPP",
    ".......PPPPPP",
    ".......pPPPPP",
    "......hHhhHhh",
    ".....hHhhHhHh",
    ".....HhHhHhhH",
    "....hHhHhHhHh",
    "....HhhHhhHhh",
    "....hHhhHhHhH",
    ".....hHhPhHhP",
    ".....PPPPPPPP",
    "....PPPPPPPPP",
    "....PPPPPppQp",
    "....PPPPPPPPp",
    "...PPPPPPPPPP",
    "...PPPPPPPPPP",
    "...p#p#p#p#p#",
    ".........ss..",
    "........ppp..")
BACK = touch(BACK, {(18, 4): "P", (17, 4): "P", (18, 5): "p", (17, 5): "P", (7, 3): ".", (6, 4): "."})
BACK = K.streaks(touch(BACK, {(9, 15): "W", (15, 17): "Y", (8, 18): "#", (16, 14): "#"}), "P", (6, 12, 18), 15, 19)
UP_A = K.light(stack(BACK, G.mirror(BRUSH), G.mirror(PALETTE)), MATS)
UP_B = K.light(stack(K.bob(BACK, 3, 20, 1), G.shift(G.mirror(BRUSH), 0, 1), G.shift(G.mirror(PALETTE), 0, 1)), MATS)

# profile: hunched, the beret cocked forward, the long nose and grin, curls behind, the brush raised forward and the
# palette held back behind her
SIDE = rows(3,
    "...........PPPP.........",
    ".........PPPPPPP........",
    ".........pPPPPPPP.......",
    "........hHhhhSS.........",
    ".......hHhHh#YSs........",
    ".......HhHhHhSSSS.......",
    ".......hHhHh#W#.........",
    "........hHhhssS.........",
    ".........hhPPP..........",
    "........PPPPPPP.........",
    ".......PPPPPPPP.........",
    ".......PPPPPPPP.........",
    ".......PPPPPPPPP........",
    "......PPPPPPPPP.........",
    "......PPPPPPPPP.........",
    "......p#p#p#p#p.........")
SIDE = K.streaks(touch(SIDE, {(10, 15): "Y", (13, 17): "W", (9, 18): "#"}), "P", (8, 12), 15, 19)
LEGS_A = rows(19, "........ss..ss..........", "........pp..ppp.........")
LEGS_B = rows(19, "..........sss...........", "..........pppp..........")
BRUSH_SIDE = rows(1, "...................W", "..................WW", ".................YW", ".................Y",
                  "................Y", "................Y", "...............Y", "...............Y",
                  "..............ss", ".............ss", "............ss")
PALETTE_SIDE = rows(12, "...wwww", "..wPwYw", "..wwWww", "...www")
RIGHT_A = K.light(stack(PALETTE_SIDE, G.paste(SIDE, LEGS_A), BRUSH_SIDE), MATS)
RIGHT_B = K.light(stack(G.shift(PALETTE_SIDE, 0, -1), G.paste(K.cut(G.shift(SIDE, 0, -1), 19), LEGS_B),
                        G.shift(BRUSH_SIDE, 0, -1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("morgana-hag", build, PAL)
