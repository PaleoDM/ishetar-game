"""A thorny's 24x24 map sprite (Chapter 2's village: the vegepygmies' fungal hound). Drawn on the approved hell
hound's frames (ch1_hell_hound.py, whose body and legs are the death dog's): its four-legged body, stance and walk,
the whole hound sitting 2 rows lower so it is low; everything that makes it a thorny is repainted by hand from the
user's reference picture and the painting of Sprigg with his thorny. It shares the vegepygmies' palette: their moss
is its hide's light, their sage and lichen its stalks. Pass 1 was the front (down A), approved as drawn (D-059);
pass 2 adds the other 7 frames on the hell hound's.

    python3 -I npc_thorny.py            # writes out/npc-thorny-map.png (SF2 order)
    python3 -I npc_thorny.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
import ch1_hell_hound as H  # noqa: E402

OUT = K.OUT

# 8 colours, ink included. The hide is a dark green-black lit in Sprigg's moss; the stalks are his sage, tipped in
# his lichen white, which is also the eyes; a mauve for the tongue's tendrils and the mouth.
PAL = {
    "#": 0x000000,
    "W": 0xE8ECD0,  # lichen white: the stalks' tips, the eyes (the highlight)
    "G": 0x9CB080,  # sage: the stalks, the hide's lit dabs (the vegepygmies' skin)
    "g": 0x5C7450,  # moss: the hide, lit (the vegepygmies' skin shade)
    "A": 0x3A4834,  # hide, dark green
    "a": 0x20281C,  # hide, shade (green-black); the pocks
    "P": 0xB07C9C,  # the tongue's tendrils, mauve
    "p": 0x5C2E4C,  # the mouth, mauve shade
}
ORDER = K.ORDER
SHADOW = H.SHADOW
E = K.E

# ---------------------------------------------------------------- down A (base: the hell hound's down A)
# The hell hound's chest, forelegs and hind legs, at its width and on its feet, but the whole body sits 2 rows lower
# on shorter legs, so the hound is low. Where its burning tail rose, thin fungal stalks bristle off its back and
# shoulders behind the head, lichen-tipped, uneven, leaning out. The head is lower and broader, its ears laid out to
# the sides, round pale eyes in ink sockets, two nostrils, a wide mauve mouth and the tendrils of its tongue hanging
# over its chest. Its hide is dark green-black lit in moss and mottled with pocks where the hell hound's lava cracks
# were. The collar and the fire are gone.
STALKS = K.rows(3,
    "..........W....W........",
    "....W..W..G....G....W...",
    "....G..G..G.W.G..W..G...",
    ".....G..G.G.G.G..G.G....",
    ".....G..G.G.G.G..G.G....",
    "......G...........G.....",
    "...W.................W..",
    "....G...............G...",
)
BACK = K.rows(7,
    "........gAAgAAAAa.......",
    "......gAAAAgAAAAAAa.....",
    ".....gAgAAAAAAAAAaAa....",
    ".....gAAAAAAAAAAAAAa....",
    ".....gAaAAAAAAAAAAaa....",
    ".....gAAAAAAAAAAAAAa....",
    ".....gAgAAAAAAAAAaAa....",
    "......gAAAAAAAAAAAa.....",
    "......gAaAAAAAAAAAa.....",
)
LEGS = K.rows(16,
    "...a..gAAAa...gAgAa..a..",
    "...aa.gAaAa...gAAAa.aa..",
    "...aa.gAgAa...gaAAa.aa..",
    "...aa.gAAAa...gAAaa.aa..",
    "..aaa.AaAaA...AaAaA.aaa.",
)
HEAD = K.rows(8,
    "......g...........A.....",
    "......ggA.......AAA.....",
    "........gGgGgggAA.......",
    ".......gg##gGg##gA......",
    ".......g#W#ggg#W#A......",
    ".......gG#gGggg#AA......",
    "........gggaGagAA.......",
    "........apppppppa.......",
)
TONGUE = K.rows(16,
    "..........P.P.P.........",
    ".........P..P..P........",
)


def up1(rows):
    return G.shift(G.norm(rows), 0, -1)


# down B (the hell hound's down B): 1 px higher, its right forefoot (the viewer's left) lifted
LEGS_B = G.paste(K.cut(up1(LEGS), 18), [
    "...aa.gAAAa...gAAaa.aa..",
    "..aaa.AaAaA...gAAAa.aaa.",
    "..............AaAaA.....",
], 0, 18)

# ---------------------------------------------------------------- right A (base: the hell hound's side, the stride)
# The long, low hound of the user's picture: the body stretched from the rump to the shoulders, its back a low arch
# bristling all along with thin sage stalks, lichen-tipped, uneven; its hide pocked. The head is thrust low and
# forward, broad and flat, its ear laid back, one pale eye in an ink socket, the wide mauve mouth, the tendrils of its
# tongue hanging to the ground. A short ragged tail trails behind. Short legs splayed in the hell hound's stride, the
# far pair a tone darker behind.
STALKS_SIDE = K.rows(4,
    "......W.....W...........",
    "...W..G..W..G...........",
    "...G..G..G..G..W........",
    "....G.G..G..G..G........",
    "....G..G..G..G.G........",
)
TAIL_SIDE = K.rows(11,
    "...a....................",
    "..aA....................",
    ".aAa....................",
    ".a.a....................",
)
FAR_LEGS_SIDE = K.rows(15,
    ".......aAa........aAa...",
    ".......aAa........aAa...",
    "........aAa........aAa..",
    "........aAa........aAa..",
    "........aaaa.......aaaa.",
)
BODY_SIDE = K.rows(9,
    "......gAAgAAAAa.........",
    "....gAAAAAgAAAAAa.......",
    "...gAgAAaAAAAAgAAa......",
    "..gAAAAAAAAAaAAAAAa.....",
    "..AAgAAAAgAAAAAAaAa.....",
    "..aAAAaAAAAAAgAAAAa.....",
    "...aaAAa.....aAAAa......",
    "...aAAa......aAAa.......",
    "..aAAa.......aAAa.......",
    "..aAa.........aAAa......",
    ".aAa..........aAAa......",
    ".AaAa.........AaAaA.....",
)
HEAD_SIDE = K.rows(10,
    "...............gg.......",
    "..............gGgg......",
    "..............gGGgGgA...",
    "..............gG##gGgA..",
    "..............gg#WgGgGA.",
    "...............gg#ggGgA.",
    "................apppppp.",
    ".................aaaaa..",
)
TONGUE_SIDE = K.rows(18,
    ".................P.P.P..",
    "................P..P..P.",
)
RIGHT_A = K.stack(TAIL_SIDE, STALKS_SIDE, FAR_LEGS_SIDE, BODY_SIDE, HEAD_SIDE, TONGUE_SIDE)
# right B (the hell hound's side B, the pass): 1 px higher, the legs gathered under it
BODY_SIDE_B = G.paste(K.cut(up1(BODY_SIDE), 15), K.rows(15,
    "....aAAa.....aAAa.......",
    "....aAAa.....aAAa.......",
    "....aAAa.....aAAa.......",
    "....aAAa.....aAAa.......",
    "....AaAa.....AaAa.......",
))
FAR_LEGS_SIDE_B = K.rows(15,
    "......aAa........aAa....",
    "......aAa........aAa....",
    "......aAa........aAa....",
    "......aAa........aAa....",
    "......aaaa.......aaaa...",
)
RIGHT_B = K.stack(up1(TAIL_SIDE), up1(STALKS_SIDE), FAR_LEGS_SIDE_B, BODY_SIDE_B, up1(HEAD_SIDE),
                  up1(TONGUE_SIDE))

# ---------------------------------------------------------------- up A (base: the hell hound's up A)
# From behind: the haunches and the long back running away, bristling with stalks; the back of the low head and its
# laid-out ears beyond them; a short ragged tail hanging between the hind legs; the hind legs, the far forelegs at
# the sides in shade.
STALKS_UP = K.rows(3,
    "......W.....W....W......",
    "...W..G..W..G..W.G..W...",
    "...G..G..G..G..G.G..G...",
    "....G..G.G..G.G.G..G....",
    "....G..G.G..G.G.G..G....",
)
HEAD_UP = K.rows(7,
    "......g...........A.....",
    "......ggA.......AAA.....",
    "........gGgGgggAA.......",
)
RUMP_UP = K.rows(9,
    ".......gAAgAAAAAa.......",
    ".....gAAAAAgAAAAAAa.....",
    "....gAgAAaAAAAAgAAAa....",
    "....gAAAAAAAAaAAAAAa....",
    "....AAgAAAAgAAAAAaAa....",
    "....aAAAaAAAAAAgAAAa....",
    "....aaAAAAAa.aAAAAAa....",
    ".....aAAAAa...aAAAAa....",
)
LEGS_UP = K.rows(16,
    "...a..gAAAa...gAgAa..a..",
    "...aa.gAaAa...gAAAa.aa..",
    "...aa.gAgAa...gaAAa.aa..",
    "...aa.gAAAa...gAAaa.aa..",
    "..aaa.AaAaA...AaAaA.aaa.",
)
TAIL_UP = K.rows(14,
    "............a...........",
    "...........aA...........",
    "...........Aa...........",
    "............a...........",
)
UP_A = K.stack(STALKS_UP, HEAD_UP, RUMP_UP, LEGS_UP, TAIL_UP)
# up B (the hell hound's up B): 1 px higher, its left hind foot (the viewer's right) lifted
LEGS_UP_B = G.paste(K.cut(up1(LEGS_UP), 18), [
    "...aa.gAAAa...gAAaa.aa..",
    "..aaa.gAAAa...AaAaA.aaa.",
    "......AaAaA.............",
], 0, 18)
UP_B = K.stack(up1(STALKS_UP), up1(HEAD_UP), up1(RUMP_UP), LEGS_UP_B, up1(TAIL_UP))


def build():
    fr = {
        "down_a": K.stack(STALKS, BACK, LEGS, HEAD, TONGUE),
        "down_b": K.stack(up1(STALKS), up1(BACK), LEGS_B, up1(HEAD), up1(TONGUE)),
        "up_a": UP_A,
        "up_b": UP_B,
        "right_a": RIGHT_A,
        "right_b": RIGHT_B,
    }
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "npc-thorny-map.png"))
        print("wrote", os.path.join(OUT, "npc-thorny-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
