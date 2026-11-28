"""Uthe's 24x24 map sprite, pass 1 (Chapter 7): Dagas's partner among the triton guards, who "reads the water the way
other people read faces" ("I count the tides and the dead"). A reskin of Shining Force II's Zynk, row 0 (the lean
upright figure; D-103), drawn as keyed grids to the map-sprite grammar, the face built the Lyra A way. The tunic's light
is `mon_kit.light()`. Provenance: README.md.

    python3 -I npc_uthe.py            # writes out/npc-uthe-map.png (SF2 order)
    python3 -I npc_uthe.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, touch  # noqa: E402
G = K.G

# 11 colours, ink included. The game's placeholder for Uthe (sea-green gear, green-teal skin, dark green hair) is kept
# in the skin and hair; its sea-green tunic ran into the skin at 1x, so the tunic is pushed to coral, which also keeps
# the pair apart (Dagas wears deep blue). Shared tones: the shell
# cream is the circlet, the tally cord's knots and the nautilus on the staff; the driftwood is the staff and the cord.
PAL = {
    "#": 0x000000,
    "S": 0x98D8C0,  # skin, green-teal
    "s": 0x50A090,  # skin shade
    "h": 0x1C5040,  # hair, dark sea-green
    "H": 0x3C8C6C,  # hair, lit
    "R": 0xC05848,  # the tunic, coral
    "Q": 0xF08C68,  # coral, lit
    "r": 0x782C2C,  # coral, shade
    "w": 0xF0E0B8,  # shell cream: circlet, knots, the nautilus
    "W": 0xF8F8F8,  # the nautilus's lit lip (the highlight)
    "y": 0x9C8460,  # driftwood: the staff, the tally cord
}
ORDER = K.ORDER
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}
MATS = [("R", "Q", "r"), ("h", "H", "h")]

# ---------------------------------------------------------------- down A (base: Zynk r0 f6)
# Long dark sea-green hair parted in the middle and falling behind the shoulders, a circlet of shells across the brow,
# fin ears through the hair, Lyra A's face. A coral tunic to the knee, a driftwood tally cord
# for a belt with three shell knots hanging from it (the tides counted), bare legs to webbed feet. The tide staff, a
# tall driftwood staff topped with a nautilus shell, is in the hand on the viewer's right, opposite Dagas's trident.
BODY = rows(1,
    "..........hhHhh.........",
    ".........hHHhHHh........",
    "........hHHHhHHHh.......",
    "........hhhhhhhhh.......",
    "......S.hwwwwwwwh.S.....",
    "......SSh#S#S#S#hSS.....",
    ".......sh#S#s#S#hs......",
    "........hh#sSs#hh.......",
    "........hRRRRRRRh.......",
    ".......hRRR#R#RRRh......",
    "......RR#RRR#RRR#RR.....",
    "......RR#RRRRRRR#RR.....",
    "......RR#RRRRRRR#RR.....",
    "......SS#yyyyyyy#SS.....",
    ".......s#RRwRwRwR#s.....",
    ".........RR#R#RR........",
    ".........RR#R#RR........",
    ".........sS...Ss........",
    ".........SS...SS........",
    ".........SS...SS........",
)
FRONT = G.paste(BODY, ["........SSS.....SS......"], 0, 21)
STAFF = rows(1,
    "...................ww...",
    "..................wW#w..",
    "..................w#ww..",
    "...................ww...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...",
    "....................y...")
FHAND = rows(13, "...................SS...", "...................sS...")
FRONT_B = K.legs(BODY, 18, [
    ".........sS...Ss........",
    ".........SS...SS........",
    ".........SS...SS........",
    ".........SS..SSS........",
], dy=-1)
DOWN_A = K.light(stack(FRONT, STAFF, FHAND), MATS)
DOWN_B = K.light(stack(FRONT_B, G.shift(STAFF, 0, -1), G.shift(FHAND, 0, -1)), MATS)

# ---------------------------------------------------------------- up A (base: Zynk r0 f0)
# From behind: the circlet's band round the back of the head, the fin ears, the long hair down the back to the belt in
# ink strands, tied off with a shell; the mantle's hem, the tally cord, the staff on the viewer's left.
BBODY = rows(1,
    "..........hhHhh.........",
    ".........hHHhHHh........",
    "........hHHHhHHHh.......",
    "........hhhhhhhhh.......",
    "......S.wwwwwwwww.S.....",
    "......SSh#hhhhh#hSS.....",
    ".......shh#hhh#hhs......",
    "........hhh#h#hhh.......",
    "........hhh#h#hhh.......",
    ".......Rhhh#h#hhhR......",
    "......RR#hhhhhhh#RR.....",
    "......RR#Rhh#hhR#RR.....",
    "......RR#RRhwhRR#RR.....",
    "......SS#yyyyyyy#SS.....",
    ".......s#RRRRRRR#s......",
    ".........RR#R#RR........",
    ".........RR#R#RR........",
    ".........sS...Ss........",
    ".........SS...SS........",
    ".........SS...SS........",
)
BACK = G.paste(BBODY, ["........SS.....SSS......"], 0, 21)
BSTAFF = G.mirror(STAFF)
BHAND = G.mirror(FHAND)
BACK_B = K.legs(BBODY, 18, [
    ".........sS...Ss........",
    ".........SS...SS........",
    ".........SS...SS........",
    ".........SSS..SS........",
], dy=-1)
UP_A = K.light(stack(BACK, BSTAFF, BHAND), MATS)
UP_B = K.light(stack(BACK_B, G.shift(BSTAFF, 0, -1), G.shift(BHAND, 0, -1)), MATS)

# ---------------------------------------------------------------- right A (base: Zynk r0 f2, the pass, high)
# Profile: the long hair down the back past the shoulders, the shell circlet, the fin ear behind the face, one eye,
# the nose at the front edge; the tunic, the tally cord with a knot hanging at the front; the near arm (its own layer)
# holds the staff upright in front, the nautilus above the head.
SIDE = rows(1,
    ".........hhHhh..........",
    "........hHHHhHH.........",
    ".......hHHHHhHHh........",
    ".......hhhhhhhh.........",
    "......hhhwwwwwww........",
    "......hhSS#S#S#S........",
    "......hh#sS#sSSS........",
    "......hhh.#sSs..........",
    "......hhhRRRRRR.........",
    ".......hRRRRRRRR........",
    ".......hRR#RRRRR........",
    "........RRR#RRRR........",
    "........RRR#RRRR........",
    "........yyyyyyyy........",
    "........RRR#RwRR........",
    ".........RR#RRR.........",
    "..........RRRR..........",
    "..........sSs...........",
    "..........SSs...........",
    "..........SSS...........",
    "..........SSSS..........",
)
ARM = rows(10,
    "..........RRR...........",
    "..........RRRR..........",
    "...........RRRR.........",
    "............RRRRRSS.....",
    ".................ss.....")
SSTAFF = G.shift(STAFF, -2, 0)
SIDE_B = K.legs(SIDE, 17, [
    ".........RR#RR..........",
    ".........sS..ss.........",
    "........SS....SS........",
    "........SS....SS........",
    ".......SSS....SSS.......",
], dy=1)
RIGHT_A = K.light(stack(SIDE, SSTAFF, ARM), MATS)
RIGHT_B = K.light(stack(SIDE_B, G.shift(SSTAFF, 0, 1), G.shift(ARM, 0, 1)), MATS)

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
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "npc-uthe-map.png"))
    print("wrote", os.path.join(K.OUT, "npc-uthe-map.png"))
