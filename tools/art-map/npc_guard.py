"""The Town Guard's 24x24 map sprite, townsfolk run (one sprite for every gate of Ishetar): a reskin of the spear
soldier on Shining Force II's NPC sheet (`npcs/npcs.png`, band 3, second figure; D-103) for pose, proportions and
walk only, drawn as keyed grids to the map-sprite grammar, the face built the Lyra A way. Its design is the user's
own guard sprite from the original game (Art Assets/Monster Sprites/Guard *.png). Provenance: README.md
("Townsfolk run").

    python3 -I npc_guard.py            # writes out/npc-guard-map.png (SF2 order)
    python3 -I npc_guard.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")

# 12 colours, ink included. Shared tones: the steel's light is the sprite's highlight, the helm, the spearhead and
# the shield's boss; the leather is the belt, the boots, the spear's shaft and the shield's planks; the leather's
# dark is his hair and the shield's rim shade.
PAL = {
    "#": 0x000000,
    "S": 0xF0C8A0,  # skin
    "s": 0xB4784C,  # skin shade
    "I": 0xE0E4EC,  # steel, lit (the highlight)
    "i": 0x8C94A4,  # steel
    "B": 0x6C94CC,  # the gambeson, pale blue
    "b": 0x3C5890,  # blue shade
    "W": 0xECE2C8,  # cream: the quilted sleeves, the trousers
    "w": 0xB0A486,  # cream shade, the quilting
    "L": 0xA06A34,  # leather and wood: belt, boots, the spear's shaft, the shield
    "l": 0x5A3618,  # leather dark; his hair
    "Y": 0xD8A848,  # brass: the buckle, the shield's rivets
}
ORDER = ["up_a", "up_b", "right_a", "right_b", "left_a", "left_b", "down_a", "down_b"]
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}
E = "." * 24


def stack(*layers):
    """Each layer outlined on its own, then laid over the ones before it: a part in front gets its own ink ring."""
    out = [E] * 24
    for l in layers:
        out = G.paste(out, G.outline(G.norm(l)))
    return out


def lift(rows, keep, legs, at):
    """The high frame of a pair: rows[0:keep] moved 1 px up, the new legs pasted from row `at`."""
    up = G.shift(G.norm(rows), 0, -1)[:keep]
    return G.paste(up + [E] * (24 - keep), legs, 0, at)


def close_top(rows):
    """What a high frame lifts into row 0 closes in ink there, as the outline would above it."""
    return ["".join("#" if c not in ".#" else c for c in rows[0])] + list(rows[1:])


# ---------------------------------------------------------------- down A (base: the spear soldier's down, low)
# A steel kettle helm with a wide brim over brown hair, Lyra A's face; a pale blue gambeson with quilted cream
# sleeves, a brown belt with a brass buckle, cream trousers, brown boots; the spear upright in his right hand (the
# viewer's left), a round wooden shield with a steel boss on his left arm (the viewer's right). The right foot steps.
DOWN_BODY = G.parse("""
00 ........................
01 ..........iiii..........
02 .........iIIIIi.........
03 ........iIIIIIii........
04 ........iIIIiiii........
05 ......iiIiiiiiiii.......
06 ........ll##S##ll.......
07 .........#S#S#s#........
08 .........#s#S#s#........
09 ..........#sSs#.........
10 .......WWBBWBBbWW.......
11 ......WwWBBBWBbbWwW.....
12 ......wW#BbBWBbb#Ww.....
13 ......WwbBBBWBbbbwW.....
14 ......Ss#BbBWBbb#sS.....
15 .......#LLLLYLLLL#......
16 ........wWWW#WWww.......
17 ........WwWW#WwWw.......
18 ........wWW#.#Wwww......
19 ........WWw#.#WWw.......
20 .........lL#.#Ll........
21 .........ll#.#lLl.......
22 ..............lll.......
23 ........................
""")
SPEAR_DOWN = [
    "....I...................",
    "...IIi..................",
    "...IIi..................",
    "....i...................",
    "....L...................",
    "....l...................",
    "....L...................",
    "....L...................",
    "....l...................",
    "....L...................",
    "....L...................",
    "....l...................",
    "....L...................",
    "...SsS..................",
    "....L...................",
    "....l...................",
    "....L...................",
    "....L...................",
    "....l...................",
    "....L...................",
    "....l...................",
] + [E] * 3
SPEAR_DOWN = [E] + SPEAR_DOWN[:23]  # the tip from row 1, clear of the frame's top
SHIELD_DOWN = [E] * 10 + [
    "................LLLL....",
    "...............LLlLLl...",
    "...............LlIILl...",
    "...............LLIiLl...",
    "...............LlLLll...",
    "................llll....",
] + [E] * 8
DOWN_A = stack(DOWN_BODY, SHIELD_DOWN, SPEAR_DOWN)
# down B: 1 px higher, the left foot steps
DOWN_B = close_top(stack(lift(DOWN_BODY, 19, [
    ".........lL#.#Ll........",
    "........lLl#.#ll........",
    "........lll.............",
], 19), G.shift(SHIELD_DOWN, 0, -1), G.shift(SPEAR_DOWN, 0, -1)))

# up A (the soldier's up, low): from behind, the helm's dome and brim, his hair at the nape, the gambeson's back,
# the shield's rim showing at his left side (the viewer's left), the spear in his right hand (the viewer's right).
UP_BODY = G.parse("""
00 ........................
01 ..........iiii..........
02 .........iIIIIi.........
03 ........iIIIIIii........
04 ........iIIIiiii........
05 ......iiIiiiiiiii.......
06 .........llllll.........
07 .........lllllll........
08 .........llllll.........
09 ..........lSSl..........
10 .......WWBBBBBbWW.......
11 ......WwWBBBBBbbWwW.....
12 ......wW#BbBBBbb#Ww.....
13 ......WwbBBBBBbbbwW.....
14 ......Ss#BbBBBbb#sS.....
15 .......#LLLLLLLLL#......
16 ........wWWW#WWww.......
17 ........WwWW#WwWw.......
18 ........wWW#.#Wwww......
19 ........WWw#.#WWw.......
20 .........lL#.#Ll........
21 .........ll#.#lLl.......
22 ..............lll.......
23 ........................
""")
SPEAR_UP = [G.mirror([r])[0] for r in SPEAR_DOWN]
SHIELD_UP = [E] * 10 + [
    "....ll..................",
    "...lLLl.................",
    "...lLLl.................",
    "...lLLl.................",
    "...lLLl.................",
    "....ll..................",
] + [E] * 8
UP_A = stack(SHIELD_UP, UP_BODY, SPEAR_UP)
UP_B = close_top(stack(G.shift(SHIELD_UP, 0, -1), lift(UP_BODY, 19, [
    ".........lL#.#Ll........",
    "........lLl#.#ll........",
    "........lll.............",
], 19), G.shift(SPEAR_UP, 0, -1)))

# right A (the soldier's side, mirrored): the stride, low. Profile: the helm with its brim jutting fore and aft,
# hair at the nape, one ink eye and the nose on the face's front edge; the gambeson; the shield on his far arm,
# its face showing behind him; the spear upright in front in his near hand. Toes point the way he walks.
SIDE_BODY = G.parse("""
00 ........................
01 ..........iiii..........
02 .........iIIIIi.........
03 ........iIIIIIii........
04 ........iIIIiiii........
05 ......iiiiiiiiiiiii.....
06 .........lll#SSS........
07 .........llS#S#S........
08 .........ll#SsSS........
09 ..........l#sSs.........
10 ..........WBBBB.........
11 .........WwBBBBb........
12 .........wWBBBbb........
13 .........WwBBBbb........
14 .........WwBBBbb........
15 .........LLLYLLL........
16 .........wWWWWww........
17 ........WwWw.WWw........
18 .......wWW...wWWw.......
19 .......WWw....wWWw......
20 .......lL......lLl......
21 .......lll.....lLLl.....
22 ......llll.....llll.....
23 ........................
""")
SHIELD_SIDE = [E] * 10 + [
    ".....llll...............",
    "....lLLlLl..............",
    "....LlYLLl..............",
    "....lLLLll..............",
    "....lLlLLl..............",
    ".....llll...............",
] + [E] * 8
ARM_SIDE = [E] * 10 + [
    "...........WW...........",
    "...........WwW..........",
    "............wWW.........",
    ".............wWW........",
    "..............Ss........",
] + [E] * 9
SPEAR_SIDE = ["." * 15 + r[3:12] for r in SPEAR_DOWN]
RIGHT_A = stack(SHIELD_SIDE, SIDE_BODY, SPEAR_SIDE, ARM_SIDE)
RIGHT_B = close_top(stack(G.shift(SHIELD_SIDE, 0, -1), lift(SIDE_BODY, 16, [
    ".........wWWWWww........",
    ".........WwWwWWw........",
    "........wWWwWWw.........",
    "........WWwWWw..........",
    "........lLlLl...........",
    "........llLLll..........",
    ".......lllllll..........",
], 16), G.shift(SPEAR_SIDE, 0, -1), G.shift(ARM_SIDE, 0, -1)))

STACKED = {"up_a": UP_A, "up_b": UP_B, "down_a": DOWN_A, "down_b": DOWN_B, "right_a": RIGHT_A, "right_b": RIGHT_B}


def build():
    out = {k: G.shadow(v, SHADOW) for k, v in STACKED.items()}
    out["left_a"] = G.mirror(out["right_a"])
    out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        for k in sys.argv[1:]:
            print(G.ascii(fr[k], k))
        sys.exit()
    os.makedirs(OUT, exist_ok=True)
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "npc-guard-map.png"))
    print("wrote", os.path.join(OUT, "npc-guard-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
