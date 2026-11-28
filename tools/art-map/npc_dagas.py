"""Dagas's 24x24 map sprite, pass 1 (Chapter 7): the triton guard of Tidemark Janus, "the Tidemark's blade, on loan to
a ship that does not belong to him... one hand stays on the trident". A reskin of Shining Force II's Gerhalt, row 1
(the armoured knight holding a blade upright; D-103), drawn as keyed grids to the map-sprite grammar, the face built
the Lyra A way. The scale mail's light is `mon_kit.light()`. Provenance: README.md.

    python3 -I npc_dagas.py            # writes out/npc-dagas-map.png (SF2 order)
    python3 -I npc_dagas.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, touch  # noqa: E402
G = K.G

# 11 colours, ink included, after the game's placeholder for Dagas (sea-blue gear, blue-teal skin, dark blue hair,
# gold trim); the mail is pushed a step deeper and bluer than the placeholder so the skin reads apart from it. The skin takes the placeholder's light tone as its middle, so the face is the lightest thing on the head;
# the crest fin and the fin ears are skin, so they read as one sea-creature's fins. Shared tones: the gold is the pauldrons, the belt
# and the trident's collar; the steel is the tines and the greaves' edge.
PAL = {
    "#": 0x000000,
    "S": 0x90D8E0,  # skin, sea-teal
    "s": 0x4890A0,  # skin shade
    "h": 0x1C4060,  # hair, dark blue-green
    "H": 0x3C7890,  # hair, lit
    "R": 0x2C5898,  # scale mail, deep sea-blue
    "Q": 0x4C80C8,  # mail, lit
    "r": 0x18305C,  # mail, shade
    "Y": 0xE8C050,  # gold
    "y": 0xA07828,  # gold, shade; the shaft
    "w": 0xE0F0F0,  # steel: the tines (the highlight)
}
ORDER = K.ORDER
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}
MATS = [("R", "Q", "r")]

# ---------------------------------------------------------------- down A (base: Gerhalt r1 f6)
# Dark blue-green hair swept back, lit across the crown, a fin of sea-teal skin standing up along it, fin ears flaring out at
# eye level, Lyra A's face in sea-teal skin. Sea-blue scale mail with gold pauldrons, ink scale lines, a gold belt and
# buckle, a scale tasset, the legs bare to webbed feet. The trident is upright in his right hand, the viewer's left,
# where Gerhalt holds his blade; the other hand hangs at his side.
BODY = rows(1,
    "............S...........",
    "..........hHSHh.........",
    ".........hHHSHHh........",
    "........hhHhShHhh.......",
    "........hhhhshhhh.......",
    "......S.hH##S##Hh.S.....",
    "......SSh#S#S#S#hSS.....",
    ".......sh#S#s#S#hs......",
    "..........#sSs#.........",
    ".....YYYRRRRRRRRRYYY....",
    ".....YYY#RR#R#RR#YYY....",
    ".....RR#RRRR#RRRR#RR....",
    ".....RR#R#RR#RR#R#RR....",
    ".....RR#YYYYYYYYY#RR....",
    ".....SS#RRR#Y#RRR#SS....",
    "......s.RR#RRR#RR.s.....",
    "........RRR#.#RRR.......",
    ".........ss...ss........",
    ".........SS...SS........",
    ".........SS...SS........",
)
FRONT = G.paste(BODY, ["........SSS.....SS......"], 0, 21)
TRIDENT = rows(1,
    "..w.w.w.................",
    "..w.w.w.................",
    "..wwwww.................",
    "....Y...................",
    "....y...................",
    "....y...................",
    "....y...................",
    "....y...................",
    "....y...................",
    "....y...................",
    "....y...................",
    "....y...................",
    "....y...................",
    "....y...................",
    "....y...................",
    "....y...................",
    "....y...................",
    "....y...................",
    "....y...................",
    "....y...................")
FHAND = rows(13, "....SS..................", "....Ss..................")
FRONT_B = K.legs(BODY, 18, [
    ".........ss...ss........",
    ".........SS...SS........",
    ".........SS...SS........",
    ".........SS..SSS........",
], dy=-1)
DOWN_A = K.light(stack(FRONT, TRIDENT, FHAND), MATS)
DOWN_B = K.light(stack(FRONT_B, G.shift(TRIDENT, 0, -1), G.shift(FHAND, 0, -1)), MATS)

# ---------------------------------------------------------------- up A (base: Gerhalt r1 f0)
# From behind: the fin running down the back of the head to the nape, the fin ears, the hair's swept-back locks; the
# scale mail's back in ink rows, the gold pauldrons and belt; the trident on the viewer's right.
BBODY = rows(1,
    "............S...........",
    "..........hHSHh.........",
    ".........hHHSHHh........",
    "........hhHhShHhh.......",
    "........hhhhShhhh.......",
    "......S.hh#hSh#hh.S.....",
    "......SShhh#S#hhhSS.....",
    ".......shhhhshhhhs......",
    "..........hh#hh.........",
    ".....YYYRRRRRRRRRYYY....",
    ".....YYY#RRRRRRR#YYY....",
    ".....RR#R#R#R#R#R#RR....",
    ".....RR#RRRRRRRRR#RR....",
    ".....RR#YYYYYYYYY#RR....",
    ".....SS#RR#RRR#RR#SS....",
    "......s.RR#RRR#RR.s.....",
    "........RRR#.#RRR.......",
    ".........ss...ss........",
    ".........SS...SS........",
    ".........SS...SS........",
)
BACK = G.paste(BBODY, ["........SS.....SSS......"], 0, 21)
BTRIDENT = G.mirror(TRIDENT)
BHAND = G.mirror(FHAND)
BACK_B = K.legs(BBODY, 18, [
    ".........ss...ss........",
    ".........SS...SS........",
    ".........SS...SS........",
    ".........SSS..SS........",
], dy=-1)
UP_A = K.light(stack(BACK, BTRIDENT, BHAND), MATS)
UP_B = K.light(stack(BACK_B, G.shift(BTRIDENT, 0, -1), G.shift(BHAND, 0, -1)), MATS)

# ---------------------------------------------------------------- right A (base: Gerhalt r1 f2, the pass, high)
# Profile: the fin along the crown, the hair swept back past the nape, the fin ear behind the face, one eye, the nose
# at the front edge; the mail's chest and a gold pauldron; the near arm (its own layer) holds the trident upright in
# front of him, its tines above his brow.
SIDE = rows(1,
    "........S...............",
    ".......SSHHh............",
    "......SShHHHhh..........",
    "......ShhhHHhhh.........",
    "......hhhhhhhhh.........",
    ".....hhhh.hh##S.........",
    "......hh#SS#S#S.........",
    ".......h#sS#sSSS........",
    "..........#sSs..........",
    ".........RRRRRR.........",
    "........RRRRRRRR........",
    "........RR#RRRRR........",
    "........RRRR#RRR........",
    "........YYYYYYYY........",
    "........RRR#RRRR........",
    "........RRR#RRRR........",
    ".........RRR#RR.........",
    "..........sss...........",
    "..........SSs...........",
    "..........SSS...........",
    "..........SSSS..........",
)
ARM = rows(10,
    "..........YYY...........",
    "..........YYYY..........",
    "...........RRRR.........",
    "............RRRSS.......",
    ".............Rss........")
STRIDENT = G.shift(TRIDENT, 13, 0)
SIDE_B = K.legs(SIDE, 17, [
    ".........RRR#RR.........",
    ".........ss..ss.........",
    "........SS....SS........",
    "........SS....SS........",
    ".......SSS....SSS.......",
], dy=1)
RIGHT_A = K.light(stack(SIDE, STRIDENT, ARM), MATS)
RIGHT_B = K.light(stack(SIDE_B, G.shift(STRIDENT, 0, 1), G.shift(ARM, 0, 1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        for k in sys.argv[1:]:
            print(G.ascii(fr[k], k))
        sys.exit()
    os.makedirs(K.OUT, exist_ok=True)
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "npc-dagas-map.png"))
    print("wrote", os.path.join(K.OUT, "npc-dagas-map.png"))
