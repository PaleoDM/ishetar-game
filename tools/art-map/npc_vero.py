"""Vero's 24x24 map sprite, pass 1 (Chapter 5): the Goldwarren's accountant and, when asked, its alchemist, whose
bench fits gear and runes, and whose ledger the elementals came for. A reskin of Shining Force II's Kazin, row 1 (the
slim robed mage; D-103), drawn as keyed grids to the map-sprite grammar, the face built the Lyra A way. Light by
`mon_kit.light()`. Provenance: README.md.

    python3 -I npc_vero.py            # writes out/npc-vero-map.png (SF2 order)
    python3 -I npc_vero.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, touch  # noqa: E402
G = K.G

# 10 colours, ink included. Shared tones: the skin's shade also shades the cream shirt; the ledger's dark green is
# also the trousers; the apron's shade is also the boots. Copper hair over a light face keeps the head off the ink.
PAL = {
    "#": 0x000000,
    "S": 0xF0C8A0,  # skin
    "s": 0xB88058,  # skin shade; the shirt's shade
    "H": 0xE08840,  # hair, copper, lit
    "h": 0x904820,  # hair shade
    "W": 0xF0E8D0,  # cream shirt; the ledger's pages (the highlight)
    "L": 0x9C6838,  # leather apron
    "l": 0x50341C,  # apron shade; boots
    "G": 0x3C9C64,  # the ledger's cover
    "g": 0x1E5038,  # the ledger's spine and shade; trousers
}
ORDER = K.ORDER
SHADOW = {21: (6, 18), 22: (6, 18), 23: (7, 17)}
MATS = [("W", "W", "s"), ("L", "L", "l")]



def tex(g, seed):
    """Break the broad areas: dark locks in the copper hair and scuffs on the apron, laid on the A frames' raw layers
    before the B frames are derived, so they ride the bob."""
    return K.mottle(K.mottle(g, "H", "h", 0.3, seed), "L", "l", 0.3, seed + 1)


# ---------------------------------------------------------------- down A (base: Kazin r1 f6, the low frame)
# Short copper hair split into locks, Lyra A's face; a cream shirt with rolled sleeves under a leather work apron with
# a stitched pocket; the green ledger held against the left hip (the viewer's right), the hand under it; dark green
# trousers, boots. Kazin's staff and robe are gone. The right boot steps.
FRONT = rows(2,
    "..........hHHHh.........",
    ".........hHHHHHh........",
    "........hHHhHhHHh.......",
    "........hH##S##Hh.......",
    "........h#S#S#S#h.......",
    ".........#S#s#S#........",
    ".......WWW#sSs#WWW......",
    "......WWW#LLLLL#WWW.....",
    "......WWW#LLLLL#GGGG....",
    "......WWs#L###L#GgWG....",
    "......SS.#L#L#L#GgWG....",
    "......Ss.#LLLLL#gggg....",
    ".........#LLLLL#.SSs....",
    ".........LLLLLLL........",
    ".........LL#L#LL........",
    ".........gggggggg.......",
    ".........ggg..ggg.......",
    ".........lll..lll.......",
    "........llll..lll.......",
    "........llll............")
FRONT = tex(FRONT, 3)
FRONT = touch(FRONT, {(9, 16): "#", (15, 16): "#"})
FRONT_B = K.legs(FRONT, 19, [
    ".........lll..lll.......",
    ".........lll..llll......",
    "..............llll......",
], dy=-1)
DOWN_A = K.light(stack(FRONT), MATS)
DOWN_B = K.light(stack(FRONT_B), MATS)

# ---------------------------------------------------------------- up A (base: Kazin r1 f0)
# From behind: the hair's locks to the nape, the apron's straps crossed over the shirt's back and tied in a bow at the
# waist, the ledger at the viewer's left.
BACK = rows(2,
    "..........hHHHh.........",
    ".........hHHHHHh........",
    "........hHHhHhHHh.......",
    "........hHhHhHhHh.......",
    "........hhHhHhHhh.......",
    ".........hhHhHhh........",
    ".......WWWShShWWW.......",
    "......WWW#LWWWL#WWW.....",
    "....GGGG#WWLWLWW#WWW....",
    "....GWgG#WWWLWWW#sWW....",
    "....GWgG#WWLWLWW#.SS....",
    "....gggg#WLWWWLW#.sS....",
    "....sSS.#LLL#LLL#.......",
    ".........LLLLLLL........",
    ".........gggggggg.......",
    ".........gggggggg.......",
    ".........ggg..ggg.......",
    ".........lll..lll.......",
    "........llll..lll.......",
    "........llll............")
BACK = tex(BACK, 5)
BACK = touch(BACK, {(9, 15): "#", (15, 15): "#", (11, 14): "#", (13, 14): "#"})
BACK_B = K.legs(BACK, 19, [
    ".........lll..lll.......",
    ".........lll..llll......",
    "..............llll......",
], dy=-1)
UP_A = K.light(stack(BACK), MATS)
UP_B = K.light(stack(BACK_B), MATS)

# ---------------------------------------------------------------- right A (base: Kazin r1 f2, the stride, low)
# Profile: the hair swept back over the ear, one eye, the nose; the apron's bib and skirt in front; the near arm is
# its own layer, the ledger tucked under it against the hip.
SIDE = rows(2,
    "..........hHHh..........",
    ".........hHHHHh.........",
    "........hHHhHHHh........",
    "........hhHhH##S........",
    "........hHh#SS#S........",
    "........hhh#sS#SS.......",
    ".........hh#sSs.........",
    ".........WWWLLL.........",
    ".........WWWLLLL........",
    ".........WWWLLLL........",
    ".........WWWLLLL........",
    ".........WWLLLLL........",
    ".........sWLLLLL........",
    ".........LLLLLLL........",
    "........LLLLLLLL........",
    ".........gggggg.........",
    "........ggg..ggg........",
    ".......lll....lll.......",
    ".......lll....llll......",
    "......llll....llll......")
SIDE = tex(SIDE, 7)
ARM = rows(10,
    "..........WWW...........",
    "..........WWGGGG........",
    "..........WsGgWG........",
    "...........SGgWG........",
    "...........Sgggg........",
    "............SS..........")
SIDE_B = K.legs(SIDE, 18, [
    ".........ggggg..........",
    "........llll.lll........",
    "........llll.llll.......",
    "........llll.llll.......",
], dy=-1)
RIGHT_A = K.light(stack(SIDE, ARM), MATS)
RIGHT_B = K.light(stack(SIDE_B, G.shift(ARM, 0, -1)), MATS)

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
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "npc-vero-map.png"))
    print("wrote", os.path.join(K.OUT, "npc-vero-map.png"))
