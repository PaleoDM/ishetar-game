"""Kareth's lieutenant's 24x24 map sprite, pass 1 (Chapter 2, the Braided Stream boss): an original design, drawn as
keyed grids to the map-sprite grammar. A flaming skeleton in a legionnaire's bronze helm with a crimson transverse
crest, a burning sword held upright in one hand and a fireball in the other, fire licking up behind his helm. Bone
and fire make him the lightest of the stream's dead. The art id is `lieutenant`. Provenance: README.md.

    python3 -I mon_lieutenant.py            # writes out/mon-lieutenant-map.png (SF2 order)
    python3 -I mon_lieutenant.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym  # noqa: E402
G = K.G

# 10 colours, ink included: bone in three tones (the light is the highlight), bronze in two, the banner's crimson
# (also the fire's red), and the fire's yellow and orange (also the eyes and the blade).
PAL = {
    "#": 0x000000,
    "B": 0xF8F4E0,  # bone, lit (the highlight)
    "b": 0xC8BC98,  # bone
    "d": 0x786C50,  # bone shade
    "H": 0xD8A048,  # bronze
    "h": 0x7C5020,  # bronze shade
    "R": 0xC83040,  # the crest, the sash, the fire's red
    "r": 0x641C24,  # crimson shade
    "F": 0xF8E870,  # fire, the eyes, the blade's core
    "f": 0xF08828,  # fire, orange
}
ORDER = K.ORDER
SHADOW = {21: (6, 18), 22: (5, 19), 23: (7, 17)}
MATS = [("b", "B", "d"), ("H", "H", "h"), ("R", "R", "r")]

FLAME_A = rows(0,
    "...........F............",
    "......F...fFf.....F.....",
    ".....fF...fRf....fFf....",
    ".....fRf.........fRf....",
    "......Rf..........R.....")
FLAME_B = rows(0,
    "..........F.......F.....",
    ".....F...fFf.....fF.....",
    ".....fF..fRff....fRf....",
    "....fRf..........Rf.....",
    ".....R...........f......")

# front: the crest across the helm, the skull with ember eyes, pauldrons, the ribcage, the sash and strips, greaves
FRONT = sym(1,
    ".............",
    ".......RRRRRR",
    "........RrRrR",
    "........HHHHH",
    ".......HhHHHH",
    ".......Hh#BBB",
    ".......Hh#F#b",
    ".......Hhbbb#",
    "........hB#B#",
    "..........d#d",
    "......HHH#bbb",
    ".....HhH#BBBB",
    ".......#b###b",
    "........#bbbb",
    ".........b##b",
    "........RRRRR",
    "........RrRrR",
    "........R#R#R",
    ".........bd..",
    ".........Hh..",
    "........bHh..")
SWORD = rows(0, "...F", "..fFf", "..fFf", "..fFf", "..fFf", "..fFf", "..fFf", ".hHHHh", "...h", "..bbb", "...bb",
             "....bb", ".....b")
FIREHAND = rows(12, "...................bb", "...................bd", "...................bd", "..................bbb",
                ".................fFFf", ".................fFRf", "..................ff")
LEGS_B = sym(19, ".........bd..", "........bHh..", ".........hh..")


def front(flame, body, sword, fire):
    return K.light(stack(flame, body, sword, fire), MATS)


DOWN_A = front(FLAME_A, FRONT, SWORD, FIREHAND)
DOWN_B = front(FLAME_B, K.paste_rows(K.bob(FRONT, 1, 19, 1), 20, K.touch(LEGS_B, {(15, 20): ".", (16, 21): ".",
              (15, 21): "b", (14, 21): "."})), G.shift(SWORD, 0, 1), G.shift(FIREHAND, 0, 1))

# behind: the helm's back under the crest, the spine down the ribs, the sword on the right and the fire on the left
BACK = sym(1,
    ".............",
    ".......RRRRRR",
    "........RrRrR",
    "........HHHHh",
    ".......HhHHHh",
    ".......HhHHHh",
    ".......H#####",
    ".......HhHHHH",
    "........hhhhh",
    "..........d#b",
    "......HHH#bb#",
    ".....HhH#bbbb",
    ".......#b###b",
    "........#bbb#",
    ".........b##b",
    "........RRRRR",
    "........RrRrR",
    "........R#R#R",
    ".........bd..",
    ".........Hh..",
    "........bHh..")
UP_A = K.light(stack(FLAME_A, BACK, G.mirror(SWORD), G.mirror(FIREHAND)), MATS)
UP_B = K.light(stack(FLAME_B, K.paste_rows(K.bob(BACK, 1, 19, 1), 20, K.touch(LEGS_B, {(9, 20): ".", (8, 21): ".",
              (9, 21): "b", (10, 21): "."})), G.shift(G.mirror(SWORD), 0, 1), G.shift(G.mirror(FIREHAND), 0, 1)), MATS)

# profile: the crest on top, the skull facing forward, the sword held upright in front, the fireball held back at
# the hip, a stride
SIDE = rows(2,
    ".........RRRRR..........",
    ".........RrRrR..........",
    "........HHHHHH..........",
    "........HhHHHHH.........",
    "........Hh#BBBBb........",
    "........Hhbb#F#b........",
    "........Hhbbbb##........",
    ".........hB#B#B.........",
    "..........d#d...........",
    ".........HHH#bb.........",
    ".........Hh#BBBb........",
    "..........##b###........",
    "...........#bbbb........",
    "............b###........",
    "...........RRRRR........",
    "..........RrRrRr........",
    "..........R#R#R#........")
STRIDE = rows(19, "..........bd..bd........", ".........Hh....Hh.......", "........bHh.....Hhb.....")
PASS = rows(18, "...........bd.bd........", "...........Hh.Hh........", "...........Hh.Hh........",
            "..........bHhbHh........")
SWORD_SIDE = rows(0, ".................F", "................fFf", "................fFf", "................fFf",
                  "................fFf", "................fFf", "................fFf", "...............hHHHh",
                  ".................h", "................bbb", "..............bbb", "............bb")
FIRE_SIDE = rows(13, "......fFf", ".....fFRff", ".....fFFf", "......ff")
FLAME_SIDE_A = rows(0, "..........F.............", ".........fFf..F.........", "........fRf..fFf........",
                    ".......fR.....Rf........")
FLAME_SIDE_B = rows(0, ".........F....F.........", "........fFf..fFf........", ".......fRf....Rf........",
                    "........R.....f.........")
RIGHT_A = K.light(stack(FLAME_SIDE_A, FIRE_SIDE, G.paste(SIDE, STRIDE), SWORD_SIDE), MATS)
RIGHT_B = K.light(stack(FLAME_SIDE_B, G.shift(FIRE_SIDE, 0, -1), G.paste(K.cut(G.shift(SIDE, 0, -1), 18), PASS),
                        G.shift(SWORD_SIDE, 0, -1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


if __name__ == "__main__":
    K.cli("lieutenant", build, PAL)
