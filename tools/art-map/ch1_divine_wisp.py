"""The divine wisp and its dark twin, 24x24, Q-27: the user's own sprites of them from the original game (Art
Assets/Monster Sprites/Divine Wisp *.png and Divine Wisp Dark *.png) redrawn to the map-sprite grammar. A floating
spirit of light: a glowing round core with two small eyes, flames streaming up from its crown, long tendrils
trailing below it; its shadow lies apart on the ground. The divine one burns white and gold, its tendrils fading to
a pale grey-blue; the dark one is the same spirit in cold blue and slate, its eyes lit. Base for pose, proportions
and the drift: Shining Force II's gizmo (enemies/gizmo.png, the map-size frames), the floating cloud with its
tendrils hanging (D-103).

    python3 -I ch1_divine_wisp.py            # writes out/ch1-divine-wisp-map.png and ch1-divine-wisp-dark-map.png
    python3 -I ch1_divine_wisp.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402

# 8 colours, ink included, the same keys in both: the core's white, the light's cream, the flames' gold and its
# shade, the tendrils' pale blue-grey and its shade, the eyes.
PAL = {
    "#": 0x000000,
    "W": 0xFFFCF0,  # the core
    "C": 0xF8E8B4,  # the light, cream
    "Y": 0xE4C466,  # the flames, gold
    "y": 0xA88A42,  # the flames' shade
    "B": 0xBCC6D2,  # the tendrils, pale blue-grey
    "b": 0x7A8698,  # the tendrils' shade
    "E": 0x000000,  # the eyes: ink in the divine one
}
DARK_PAL = {
    "#": 0x000000,
    "W": 0xEEF8FF,
    "C": 0xA8CCF4,
    "Y": 0x6E8ED0,
    "y": 0x3E4E8C,
    "B": 0x5A6478,
    "b": 0x343A4C,
    "E": 0xD8FCFF,  # the eyes: lit in the dark one
}
ORDER = K.ORDER
SHADOW = {22: (8, 16), 23: (9, 15)}  # it floats: the shadow lies apart
E = K.E


def sym(*half):
    """A front view from its left half and centre column (13 keys a row), mirrored about column 12."""
    return [h + h[:12][::-1][:11] for h in half]


def flip12(rows):
    return ["." + r[1:][::-1] for r in G.norm(rows)]


# ---------------------------------------------------------------- down A (base: the gizmo's down)
# Flames curl up from the crown in five tongues; the core glows white inside a cream rim with the two small eyes;
# the tendrils hang from its underside, cream at the root and fading to blue-grey, curling out at their tips.
CORE_DOWN = K.rows(0, *sym(
    "............y",
    "......y....yY",
    "......Yy..yCY",
    ".......Yy.YCC",
    ".....y.YCyCCC",
    ".....Yy.CCCWW",
    "......YCCCWWW",
    ".....yYCWWWWW",
    ".....YCWWWEWW",
    ".....YCWWWEWW",
    ".....yCCWWWWW",
    "......yCCWWWW",
    "......yYCCCCC",
))
TENDRILS_DOWN = K.rows(13, *sym(
    "......CC.CC.C",
    ".....BC..BC.C",
    ".....B..Bb..B",
    "....bB..B...B",
    "....b...bB..b",
    ".....b...b..b",
    "......b.....b",
))
# the high frame: the tendrils sway the other way
TENDRILS_DOWN_B = K.rows(12, *sym(
    "......CC.CC.C",
    "......BC.BC.C",
    ".....bB..Bb.B",
    ".....b..bB..B",
    "....b...b...b",
    "....b....b..b",
    ".....b....b.b",
))
FLAMES_B = K.rows(0, *sym(
    "...........yY",
    ".....y.....YC",
    ".....Yy...yCC",
    "......Yy.yYCC",
))

# up A: from behind, the same light with no face.
CORE_UP = G.paste(CORE_DOWN, K.rows(8, *sym(
    ".......WWWWWW",
    ".......WWWWWW",
)))

# right A: three-quarter, drifting right. The flames stream back from the crown, the core leads with one eye in
# its front half, the tendrils trail back and down.
CORE_SIDE = K.rows(0,
    "......y.................",
    "......Yy....y...........",
    ".......Yy..yY...........",
    "....y...YyyCY...........",
    "....Yy..CCCCCC..........",
    ".....YyCCCWWWCC.........",
    "......YCCWWWWWWC........",
    ".....yYCWWWWWWWC........",
    ".....YCWWWWWWEWC........",
    ".....YCWWWWWWEWC........",
    ".....yCCWWWWWWCy........",
    "......yCCWWWWCCy........",
    "......yYCCCCCCy.........",
)
TENDRILS_SIDE = K.rows(13,
    "......CC.CC.CC..........",
    ".....BC.BC..BC..........",
    "....Bb..B..Bb...........",
    "....b..bB..b............",
    "...b...b..b.............",
    "...b..b..b..............",
    "......b.................",
)
TENDRILS_SIDE_B = K.rows(12,
    "......CC.CC.CC..........",
    "......BC.BC.BC..........",
    ".....Bb.Bb..b...........",
    ".....b..b..Bb...........",
    "....b..bB..b............",
    "....b..b..b.............",
    "...b..b..b..............",
)


def up1(rows):
    return G.shift(G.norm(rows), 0, -1)


def build():
    fr = {
        "down_a": K.stack(CORE_DOWN, TENDRILS_DOWN),
        "down_b": K.stack(G.paste(up1(CORE_DOWN), FLAMES_B), TENDRILS_DOWN_B),
        "up_a": K.stack(CORE_UP, TENDRILS_DOWN),
        "up_b": K.stack(G.paste(up1(CORE_UP), FLAMES_B), TENDRILS_DOWN_B),
        "right_a": K.stack(CORE_SIDE, TENDRILS_SIDE),
        "right_b": K.stack(up1(CORE_SIDE), TENDRILS_SIDE_B),
    }
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        for name, pal in (("ch1-divine-wisp-map.png", PAL), ("ch1-divine-wisp-dark-map.png", DARK_PAL)):
            G.strip([fr[k] for k in ORDER], pal).save(os.path.join(K.OUT, name))
            print("wrote", os.path.join(K.OUT, name), "(SF2 order: " + ", ".join(ORDER) + ")")
