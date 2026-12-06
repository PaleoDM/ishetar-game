"""The Faerie Dragon's 24x24 map sprite, pass 1, kept as a record (the PM sent its down frames back; pass 2 is
mon_faerie_dragon.py) (Chapter 3; D-437): flying, with Bite and Fire Breath (the Hellhound's);
three in Azirssa's fight. A fae, and there's no painting: drawn from its name and role and the PM's one line ("a small
dragon with butterfly wings, iridescent"), so the whole look is a guess for the user.

Base: SF2's wyvern (a small flying dragon, its wings spread wide either side of a head held high, a tail hanging
below; its walk is a wingbeat), for pose, proportions and walk only. The Faerie Dragon is smaller than the wyvern,
with butterfly wings instead of bat wings, and hovers over a small shadow of its own. A: wings up; B: wings down
and 1 px higher.

    python3 -I mon_faerie_dragon.py            # writes out/mon-faerie-dragon-map.png (SF2 order)
    python3 -I mon_faerie_dragon.py down_a     # ASCII of one frame
    python3 -I mon_faerie_dragon.py --sheet    # the review sheet in .snaps/art/map/ (present_fae.py; never overwrites)

Every pixel is drawn by hand as raw layers (the inner ink by hand); stack() outlines each layer and lays it over
the ones before. "Iridescent" is drawn as hue, not as a light pass: the scales go teal to a violet shade with a
pale-green sheen, and the wings run pink to violet to blue, with gold eye-spots. No generated shading.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym  # noqa: E402

# 10 colours, ink included.
PAL = {
    "#": 0x000000,
    "C": 0x38B4B4,  # scales, teal
    "c": 0x5C4CA8,  # scales in shade, violet
    "L": 0xB0F4C8,  # the scales' sheen, pale green
    "B": 0xF4E2A8,  # the belly, cream
    "P": 0xF27CC8,  # wings: pink at the tips
    "p": 0x9A58D0,  # wings: violet
    "U": 0x58A8F0,  # wings: blue at the roots
    "Y": 0xF8D850,  # the wings' eye-spots; its eyes
    "W": 0xFFFFF0,  # the eye-spots' hearts; horns, claws, teeth
}
SHADOW = {22: (9, 15), 23: (10, 14)}  # it hovers: a small shadow apart from it

# ================================================================ front
WINGS_D = sym(1,   # wings up: the forewings broad, rising, an eye-spot each; the hindwings small, with a tail-point
    "...PP........",
    "..PPPPp......",
    "..PPYPPp.....",
    "..PYWYPpp....",
    "...PYPPppp...",
    "....PPppUUp..",
    ".....PppUUU..",
    "......ppUUU..",
    ".......pUU...",
    "........U....",
    ".....pUU.....",   # 11: the hindwings
    "....pUYUU....",
    "....pUUUp....",
    ".....pUp.....",
    "......p......")
WINGS_DB = sym(5,  # wings down: the forewings swept out level, the hindwings hanging
    "...........U.",
    "....PPPppppUU",
    "..PPPYPPpppUU",
    "..PPYWYPppUU.",
    "...PPYPPpUU..",
    ".....PPpp....",
    "........pUU..",
    ".......pUYU..",
    ".......pUUp..",
    "........Up...",
    "........p....")
BODY_D = sym(5,
    ".........W...",   # 5: little horns
    ".........cCCC",
    "........cCCLC",
    "........cYCCC",   # 8: big gold eyes at the sides of its head
    ".........cCLC",   # 9: the snout, its ridge catching the sheen
    "..........C#C",   # 10: nostrils
    "..........#W#",   # 11: a grin with little fangs
    "..........cCB",   # 12: the neck, the cream belly
    ".........cCBB",
    "........WcCBB",   # 14: its forelegs' claws
    "........WccBC",   # 15: its hind claws
    "..........cCC",
    "...........cC")
TAIL_D = rows(17,  # the tail curling round to its left (the viewer's right), a spade at the tip
    "............cCC.........",
    ".............cCC........",
    "...............CC.......",
    "..............CCL.......")


# ================================================================ profile, facing right
WINGS_R = rows(1,  # the near wings rising up and back from its shoulders
    "...PP...................",
    "..PPPPp.................",
    "..PPYPPp................",
    "..PYWYPpp...............",
    "...PYPPppp..............",
    "....PPppUUp.............",
    ".....PppUUU.............",
    "......ppUUU.............",
    ".......pUUU.............",
    "........UU..............",
    ".....pUU................",   # 11: the hindwing
    "....pUYUU...............",
    "....pUUUp...............",
    ".....pUp................",
    "......p.................")
WINGS_RB = rows(7,  # swept down and back
    ".........U..............",
    "..PPPppppUU.............",
    "PPPYPPpppUU.............",
    "PPYWYPppUU..............",
    ".PPYPPpUU...............",
    "...PPpp.................",
    "......pUU...............",
    ".....pUYU...............",
    ".....pUUp...............",
    "......Up................",
    "......p.................")
WINGS_RB = G.shift(WINGS_RB, 1, 0)  # off the frame's edge, so the tips keep their ring
BODY_R = rows(5,
    "..............W.........",   # 5: a horn swept back
    ".............cCCC.......",
    ".............CCLCCC.....",
    ".............cCYCCCC....",   # 8: the eye; the snout
    "..............cCCW#C....",   # 9: the jaw, a fang, the mouth's corner
    "..............cCBB......",   # 10: the throat
    ".............cCCB.......",
    ".........cCCLCCB........",   # 12: the body, held level as it flies
    "........cCCCCCBB........",
    ".........ccBBBB.........",   # 14: the cream belly underneath
    "..........W..W..........")   # 15: its claws, tucked
TAIL_R = rows(13,  # trailing back, the spade at its tip turned up
    "......cC................",
    "....cCc.................",
    "..LCc...................",
    "..CC....................")

# ================================================================ behind
BODY_U = sym(5,
    ".........W...",   # 5: its horns
    ".........cCCC",
    "........cCCCC",
    "........cCCLC",
    ".........cCCC",
    "..........cCC",
    "..........cCL",   # 11: the sheen down its spine
    "..........cCC",
    ".........cCLC",
    "........WcCCC",
    "........WccCC",
    "..........cCC",
    "...........cC")
TAIL_U = G.mirror(TAIL_D)


def build_frames():
    up = lambda l: G.shift(l, 0, -1)  # noqa: E731
    out = {}
    out["down_a"] = stack(WINGS_D, TAIL_D, BODY_D)
    out["down_b"] = stack(WINGS_DB, up(TAIL_D), up(BODY_D))
    out["right_a"] = stack(WINGS_R, TAIL_R, BODY_R)
    out["right_b"] = stack(WINGS_RB, up(TAIL_R), up(BODY_R))
    out["up_a"] = stack(TAIL_U, BODY_U, WINGS_D)
    out["up_b"] = stack(up(TAIL_U), up(BODY_U), WINGS_DB)
    return out


def build():
    return K.finish(build_frames(), SHADOW)


NAME = "Faerie Dragon"
NOTE = [
    "Flying, Bite and Fire Breath (the Hellhound's); three in Azirssa's fight (D-437). A fae; no painting, so the look is a guess.",
    "A small dragon, smaller than the wyvern: teal scales with a violet shade and a pale-green sheen, a cream belly, little white horns and claws, big gold eyes,",
    "a fanged grin, a curling tail with a spade tip; butterfly wings, pink to violet to blue, a gold eye-spot on each forewing. It hovers; its walk is a wingbeat.",
]
SOURCES = [
    "D-437: Azirssa's fight; 3 Faerie Dragons (new creature, flying): Bite and Fire Breath (the Hellhound's),",
    "  as they are. Fae (the PM's brief).",
    "The PM's brief: a small dragon with butterfly wings, iridescent.",
]
GUESSES = [
    "- its size: a little smaller than the heroes, mostly wing; a small body, a short neck, a long curling tail;",
    "- 'iridescent' drawn as hue: teal scales shading to violet with a pale-green sheen; wings pink to violet to blue;",
    "- butterfly wings in two pairs, a gold eye-spot with a white heart on each forewing, a small one on each hindwing;",
    "- the head: big gold eyes at its sides, little white horns, a fanged grin; a cream belly; white claws, tucked;",
    "- a spade at the tail's tip; it hovers over its shadow and never lands;",
    "- nothing shows the Fire Breath (no smoke or flame at the mouth).",
]


if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(G.ascii(build()[k], k))
