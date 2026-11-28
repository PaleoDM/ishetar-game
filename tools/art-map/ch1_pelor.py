"""Pelor's statue at the shrine in town, 24x24, Q-27: the user's own sprite of it from the original game
(Art Assets/Monster Sprites/Pelor *.png) redrawn to the map-sprite grammar. A sandstone figure with no head: a stone
brazier sits on its shoulders with Pelor's fire in it; gold suns on the pauldrons and the breast, a four-point star
on the back, a long tabard, fists at its sides, a square plinth. Base for pose and proportions: Shining Force II's
golem (enemies/golem.png, the map-size frames), the stocky stone body with its arms hanging at its sides (D-103).
A statue doesn't walk: frame B of each pair is the fire's second flicker, and the stone holds still.

    python3 -I ch1_pelor.py            # writes out/ch1-pelor-map.png (SF2 order)
    python3 -I ch1_pelor.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402

# 9 colours, ink included. Shared tones: the fire's yellow is the suns' gold, the fire's orange is the gold's shade.
PAL = {
    "#": 0x000000,
    "W": 0xFFF6C0,  # the fire's white-hot core; the suns' highlight
    "Y": 0xF8D040,  # fire yellow; gold
    "O": 0xE87C20,  # fire orange; the gold's shade
    "R": 0xC02818,  # the fire's red tips
    "S": 0xEEDDB0,  # sandstone, lit
    "s": 0xC8AA74,  # sandstone
    "d": 0x8C6C40,  # sandstone, shade; the cracks
    "D": 0x5C4224,  # sandstone, deep shade (the plinth's foot)
}
ORDER = K.ORDER
SHADOW = {22: (3, 21), 23: (4, 20)}  # the plinth stands on row 22; its shadow shows 1 px past it
E = K.E

# ---------------------------------------------------------------- the fire (two flickers), shared by every view
# Three tongues out of the bowl's mouth: white at the root, yellow, orange, red at the tips.
FIRE_A = K.rows(1,
    "...........R............",
    "..........ROR...R.......",
    "........R.OYO..RO.......",
    "........OROYWYOROR......",
)
FIRE_B = K.rows(1,
    "............R...........",
    "........R..RO...........",
    "........RO.OYOR.R.......",
    "........OROYWYOYOR......",
)


def sym(*half):
    """A front view from its left half and centre column (13 keys a row), mirrored about column 12."""
    return [h + h[:12][::-1][:11] for h in half]


# ---------------------------------------------------------------- down A (base: the golem's down)
# Narrower than the golem, as the user drew it: the brazier as wide as the shoulders, a tall robed body, the plinth
# a block under the hem. The brazier: its mouth full of fire, the lit front lip with an ink shadow under its
# overhang, the basin in shade down to a short neck. Rounded pauldrons with a gold sun each, wider than the arms;
# the breast's gold sun; the belt; the tabard down the front; the arms straight down, the fists at the hips.
BOWL = K.rows(5,
    "......d#ROOYYYOOR#d.....",
    "......SSSSSSSSSSSSs.....",
    ".......#Sssssssss#......",
)
PLINTH = K.rows(19,
    ".....SSSSSSSSSSSSSSs....",
    ".....SsssssssssssssS....",
    ".....ssdssssssdsssds....",
    ".....dsDddddddDdddDd....",
)
DOWN_BODY = K.rows(8, *sym(
    "......SS..#dd",
    ".....SYYs#sSS",
    "....SSOYs#sOY",
    "....sssdd#sYW",
    ".....sdd#ssOY",
    "......Ss#dddd",
    "......Ss#sdSS",
    ".....SSs#sdSs",
    ".....sdd#sdSS",
    "........#sdSs",
    ".......#sddSd",
))

# up A: from behind, the same brazier and plinth; the pauldrons' suns, Pelor's four-point star between the
# shoulder blades, the robe's back in long cracked folds, the arms at the sides.
UP_BODY = K.rows(8, *sym(
    "......SS..#dd",
    ".....SYYs#sSS",
    "....SSOYs#ssY",
    "....sssdd#sYW",
    ".....sdd#sssY",
    "......Ss#dddd",
    "......Ss#sSss",
    ".....SSs#sSds",
    ".....sdd#sSsd",
    "........#sSss",
    ".......#sdsSd",
))

# right A: three-quarter, facing right. The near pauldron and arm are their own layer in front; the breast's sun
# sits in the front half; the tabard hangs at the front; the far pauldron peeks past the chest.
SIDE_BODY = K.rows(8,
    "..........#ddd#.SS......",
    "........SSSsOYO#SYs.....",
    "........SSsYWYs#OYs.....",
    "........sdsOYOd#dds.....",
    "......sdsdssssd#........",
    "......ddddddddd.........",
    "......sdssssdSSs........",
    "......sdsdssdSSd........",
    "......sdssssdSdS........",
    "......sddsssdSSs........",
    ".....dsddssdSSdds.......",
)
SIDE_NEAR = K.rows(8,
    "........SSs.............",
    ".......SSYYs............",
    ".......SYOOs............",
    ".......sssdd............",
    ".........Ssd............",
    ".........Ssd............",
    ".........Ssd............",
    "........SSsd............",
    "........sddd............",
)


def view(fire, body, *front):
    """Fire, brazier and body as one layer, its inner ink drawn by hand; the plinth behind it, so the hem's ink
    falls on the plinth's top; any part in front (the near arm) its own layer."""
    return K.stack(PLINTH, G.paste(G.paste(body, BOWL), fire), *front)


def build():
    fr = {}
    for b in ("a", "b"):
        fire = FIRE_B if b == "b" else FIRE_A
        fr["down_" + b] = view(fire, DOWN_BODY)
        fr["up_" + b] = view(fire, UP_BODY)
        fr["right_" + b] = view(fire, SIDE_BODY, SIDE_NEAR)
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-pelor-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-pelor-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
