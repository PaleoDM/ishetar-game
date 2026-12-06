"""The Sprite's 24x24 map sprite, pass 1 (Chapter 3; D-431, D-432, D-436, D-437, D-438): ranged, a glass cannon,
flying, with Bow Shot; five in every one of Chapter 3's five fights. A fae, and there's no painting: drawn from its
name and role and the PM's one line ("a tiny winged fae archer with a bow"), so the whole look is a guess for the user.

Base: SF2's harpy (a small flyer whose wings stand in a V from its shoulders; its walk is a wingbeat), for pose,
proportions and walk only. The Sprite is smaller than the harpy and the heroes: about two thirds of their height,
a big head on a small body, hovering over a small shadow of its own. A: wings up; B: wings swept down, 1 px higher.

    python3 -I mon_sprite.py            # writes out/mon-sprite-map.png (SF2 order)
    python3 -I mon_sprite.py down_a     # ASCII of one frame
    python3 -I mon_sprite.py --sheet    # the review sheet in .snaps/art/map/ (present_fae.py; never overwrites)

Every pixel is drawn by hand as raw layers (the inner ink by hand); stack() outlines each layer and lays it over
the ones before. No generated shading.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym  # noqa: E402

# 12 colours, ink included.
PAL = {
    "#": 0x000000,
    "Y": 0xF8D860,  # hair, gold
    "y": 0xC08C30,  # hair in shade
    "S": 0xF8D0B0,  # skin
    "s": 0xD0987C,  # skin in shade
    "V": 0xA870E0,  # the tunic, violet petals
    "v": 0x6A3CA8,  # the tunic in shade
    "W": 0xF0FCFF,  # the wings' lit edge; the bowstring
    "w": 0xB0DCF4,  # the wings, pale and clear
    "c": 0x6C98C8,  # the wings' veins
    "T": 0xB07838,  # the bow
    "t": 0x6C4420,  # the bow in shade; the quiver
}
SHADOW = {22: (9, 15), 23: (10, 14)}  # it hovers: a small shadow apart from it

# ================================================================ front
HEAD_D = sym(5,
    "..........YYY",
    ".........YYYY",
    "........yYYYY",
    ".......SyYSSS",   # 8: the pointed ears; the fringe
    "........yS#SS",   # 9: big dark eyes
    ".........SSSS",
    "..........sSS")
BODY_D = sym(12,
    ".........SVVV",   # 12: bare arms; the violet tunic
    ".........SVvV",
    ".........sVVv",
    "..........VVV",
    "..........V.V",   # 16: the petal hem
    "...........S.",   # 17: the legs, dangling
    "...........s.")
WINGS_D = sym(2,   # wings up: two pairs, the upper long, the lower short
    "..WW.........",
    ".WWww........",
    ".Wwwcw.......",
    "..Wwwcw......",
    "...Wwwcw.....",
    "....Wwwcw....",
    ".....Wwwcw...",
    "......Wwcw...",
    ".......Wcw...",
    "........ww...",
    "........ww...",   # 12
    "......wwc....",
    "....Wwcw.....",
    "...Wwcw......",
    "...Www.......",
    "....W........")
WINGS_DB = sym(7,  # wings swept down
    "........ww...",
    "...WWWwwww...",
    ".WWwwwccww...",
    "Wwwwcccww....",
    ".wwwwwww.....",
    "..www........",
    "......ww.....",
    ".....wcw.....",
    "....wcw......",
    "....wcw......",
    ".....w.......")
BOW_D = rows(8,    # in its left hand, held out: the stave bowed out, the string straight
    "..................T.....",
    "..................WT....",
    "..................W.T...",
    "..................W.T...",
    "................SSSST...",
    "..................W.T...",
    "..................W.T...",
    "..................WT....",
    "..................T.....")


# ================================================================ profile, facing right
HEAD_R = rows(5,
    "........YYYY............",
    ".......YYYYYY...........",
    "......yYYYYYYY..........",   # 7: the fringe over its brow
    ".....SyyYYYYYSS.........",   # 8: the ear's point out behind
    "......yyyYSS#S..........",   # 9: the eye
    ".......yySSSSSS.........",   # 10: the nose
    "........ysSSS...........")
BODY_R = rows(12,
    ".........VVVV...........",   # 12: the tunic; the far arm hidden
    "........VVVvV...........",
    "........vVVVV...........",
    ".......V.VVV............",   # 15: the petal hem, blown back
    ".........SS.............",   # 16: the legs trailing back
    "........SS..............",
    ".......ss...............")
ARM_R = rows(12,   # the near arm held out in front with the bow
    ".............SSSS.......")
BOW_R = rows(7,
    "..................T.....",
    ".................WT.....",
    ".................W.T....",
    ".................W.T....",
    ".................W.T....",
    ".................W.T....",
    ".................W.T....",
    ".................W.T....",
    ".................WT.....",
    "..................T.....")
WINGS_R = rows(1,  # wings up: both pairs rising up and back from its shoulders
    "..WW....................",
    ".WWww...................",
    ".Wwwcw..................",
    "..Wwwcw.................",
    "...Wwwcw................",
    "....Wwwcw...............",
    ".....Wwwcw..............",
    "......Wwcw..............",
    ".......Wcw..............",
    "........ww..............",
    "........ww..............",   # 11
    "......wwc...............",
    "....Wwcw................",
    "...Wwcw.................",
    "...Www..................",
    "....W...................")
WINGS_RB = rows(7,  # wings swept down and back
    "........ww..............",
    "...WWWwwww..............",
    ".WWwwwccww..............",
    "Wwwwcccww...............",
    ".wwwwwww................",
    "..www...................",
    "......ww................",
    ".....wcw................",
    "....wcw.................",
    "....wcw.................",
    ".....w..................")

# ================================================================ behind
HEAD_U = sym(5,
    "..........YYY",
    ".........YYYY",
    "........yYYYY",
    ".......SyYYYy",   # 8: the ears
    "........yYYYY",
    ".........yYYy",
    "..........yyY")
BODY_U = sym(12,
    ".........SVVV",
    ".........SVVV",
    ".........sVVV",
    "..........vVv",
    "..........v.v",
    "...........S.",
    "...........s.")
QUIVER_U = rows(9,  # on its back, between the wings, the fletchings over its right shoulder
    "..............W.W.......",
    "..............tt........",
    ".............tt.........",
    "............tt..........",
    "...........tt...........",
    "..........tt............")
BOW_U = G.mirror(BOW_D)


def build_frames():
    up = lambda l: G.shift(l, 0, -1)  # noqa: E731
    out = {}
    out["down_a"] = stack(WINGS_D, BODY_D, HEAD_D, BOW_D)
    out["down_b"] = stack(WINGS_DB, up(BODY_D), up(HEAD_D), up(BOW_D))
    out["right_a"] = stack(WINGS_R, BODY_R, HEAD_R, BOW_R, ARM_R)
    out["right_b"] = stack(WINGS_RB, up(BODY_R), up(HEAD_R), up(BOW_R), up(ARM_R))
    out["up_a"] = stack(BOW_U, BODY_U, HEAD_U, QUIVER_U, WINGS_D)
    out["up_b"] = stack(up(BOW_U), up(BODY_U), up(HEAD_U), up(QUIVER_U), WINGS_DB)
    return out


def build():
    return K.finish(build_frames(), SHADOW)


NAME = "Sprite"
NOTE = [
    "Ranged, a glass cannon, flying, Bow Shot; five in each of Chapter 3's five fights (D-431, D-432, D-436, D-437, D-438). A fae; no painting, so the look is a guess.",
    "A tiny winged archer, about two thirds of the heroes' height: gold hair, pointed ears, a violet petal tunic, bare arms and legs, two pairs of clear wings,",
    "a short bow held out in its left hand; a quiver on its back. It hovers over a small shadow; its walk is a wingbeat (A wings up, B wings down and 1 px higher).",
]
SOURCES = [
    "D-431: Sprites, ranged, glass cannon, flying; new creature; Bow Shot, as it is (2d8 at level 5+).",
    "D-432, D-436, D-437, D-438: five Sprites in each of the other four fights. Fae (the PM's brief).",
    "The PM's brief: a tiny winged fae archer with a bow.",
]
GUESSES = [
    "- its size: about two thirds of the heroes' height, a big head on a small body (a sprite is small);",
    "- the wings: two pairs, clear and pale blue with darker veins, like a dragonfly's;",
    "- gold hair, pale skin, pointed ears, big dark eyes; a child-like fae face, not a fierce one;",
    "- a violet tunic cut like petals, bare arms and legs;",
    "- a short wooden bow held out in its left hand; a quiver of arrows on its back (seen from behind);",
    "- it hovers over its shadow and never touches the ground.",
]


def sheet():
    import present_fae as P
    return P.sheet("sprite", NAME, NOTE, build(), PAL, "harpy", SOURCES, GUESSES)


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("sprite", build, PAL)
