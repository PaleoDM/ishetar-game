"""The branded ogre's 24x24 map sprite, pass 1 (a Chapter 1 monster, the toll-taker on the hunting paths, O1): an
original design, drawn as keyed grids to the map-sprite grammar. Provenance: README.md.

    python3 -I mon_ogre.py            # writes out/mon-ogre-map.png (SF2 order)
    python3 -I mon_ogre.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")

# 9 colours, ink included. Shared tones: the hide's browns are also the club's wood; bone is the tusks, teeth and
# nails (the sprite's highlight); the two brands, celestial gold and infernal red, have a colour each.
PAL = {
    "#": 0x000000,
    "S": 0xB89C64,  # skin, olive tan
    "s": 0x6C5634,  # skin shade
    "h": 0x2E2620,  # its topknot
    "T": 0xF0E8D0,  # tusks, teeth, nails (the highlight)
    "L": 0x9C6834,  # hide loincloth, the club's wood
    "l": 0x4E3218,  # hide and wood, dark
    "Y": 0xF8D048,  # the celestial brand
    "R": 0xD83020,  # the infernal brand
}
ORDER = ["up_a", "up_b", "right_a", "right_b", "left_a", "left_b", "down_a", "down_b"]
SHADOW = {21: (3, 21), 22: (3, 21), 23: (5, 19)}

def touch(rows, edits):
    g = [list(r) for r in G.norm(rows)]
    for (x, y), k in edits.items():
        g[y][x] = k
    return ["".join(r) for r in g]

# down A: hunched, the small head low between huge shoulders, a heavy brow over small eyes, tusks; the celestial
# brand on its right shoulder (the viewer's left), the infernal on its left; a hide loincloth; the club dragging
# from its right hand. The left foot steps.
DOWN_A = G.parse("""
00 ........................
01 ...........hh...........
02 ..........hhhh..........
03 .........sSSSSs.........
04 ........sSSSSSSs........
05 ........S##SS##S........
06 ........sS#SS#Ss........
07 .......sSSSsSsSSs.......
08 .......sT#####TTs.......
09 ....sSSssSTSTSSssSSs....
10 ...sSSYSSSSsSsSSSRSSs...
11 ..sSSYYYSSSSSSSSSRRSSs..
12 ..sSSSYSsSSSsSSSsSRSSs..
13 ..sSSs.#sSSSsSSSs#.sSSs.
14 ..sSs..#sSSSSSSSs#..sSs.
15 ..sSs..#llLLLLLll#..sSs.
16 ..TSs..#lLLlLLLlL#..sST.
17 ..lLl..#lLLlLlLlL#...T..
18 .lLLLl..#sS#.#Ss#.......
19 .lLlLl..#SS#.#SS#.......
20 .lLLLl..#sS#.#sSs#......
21 ..lll..#TTT#..#ss#......
22 ...............TT.......
23 ........................
""")
DOWN_A = touch(DOWN_A, {(12, 4): "s", (10, 12): "#", (14, 12): "#", (12, 14): "s", (5, 13): "#", (19, 13): "#",
                        (10, 16): "#", (14, 16): "#"})
# down B: 1 px higher, the right foot steps
DOWN_B = G.paste(["." * 24] + G.shift(G.norm(DOWN_A), 0, -1)[1:18] + ["." * 24] * 6, [
    ".lLLLl..#sS#.#Ss#.......",
    ".lLlLl..#SS#.#SS#.......",
    ".lLLLl.#sSs#.#sS#.......",
    "..lll..#ss#..#TTT#......",
    "........TT..............",
], 0, 17)

# up A: from behind, the topknot and the bald back of its head, the huge back and shoulders with both brands,
# the loincloth's back, the club dragging on the viewer's right
UP_A = G.parse("""
00 ........................
01 ...........hh...........
02 ..........hhhh..........
03 .........shhhhs.........
04 ........sSShhSSs........
05 ........sSSSSSSs........
06 ........sSSSSSSs........
07 .......sSSSSSSSSs.......
08 .......ssSSSSSSss.......
09 ....sSSSSSSsSSSSSSSs....
10 ...sSRSSSSSsSSSSSYSSs...
11 ..sSRRSSSSSSsSSSYYYSSs..
12 ..sSSRSSSSSSsSSSSYSSSs..
13 ..sSSs.#sSSSsSSSs#.sSSs.
14 ..sSs..#sSSSSSSSs#..sSs.
15 ..sSs..#llLLLLLll#..sSs.
16 ..sSs..#lLLlLLLlL#.sST..
17 ...T...#lLLlLlLlL#.lLl..
18 ........#sS#.#Ss#.lLLLl.
19 ........#SS#.#SS#.lLlLl.
20 .......#sSs#.#sS#.lLLLl.
21 .......#ss#..#TTT#.lll..
22 ........TT..............
23 ........................
""")
UP_A = touch(UP_A, {(12, 13): "#", (12, 14): "#", (10, 16): "#", (14, 16): "#", (5, 13): "#", (19, 13): "#",
                    (10, 6): "s", (14, 7): "s"})
UP_B = G.paste(["." * 24] + G.shift(G.norm(UP_A), 0, -1)[1:18] + ["." * 24] * 6, [
    "........#sS#.#Ss#.lLLLl.",
    "........#SS#.#SS#.lLlLl.",
    "........#sS#.#sSs#lLLLl.",
    "........#TTT#.#ss#.lll..",
    "...............TT.......",
], 0, 17)

# right A: the stride, low. Profile: the hunch, the jutting jaw with a tusk, the brow over a small eye, the
# celestial brand on the near shoulder, the club hanging from the near hand and trailing on the ground
RIGHT_A = G.parse("""
00 ........................
01 ............hh..........
02 ...........hhh..........
03 ..........sSSSs.........
04 .........sSSSSSS........
05 .......sSSSS##SS........
06 ......sSSSSS#SSS........
07 .....sSSSSSSSSSSs.......
08 ....sSSSSSSSTsSs........
09 ....sSSSSSSS#TT.........
10 ...sSSSSSSSSSS..........
11 ...sSSSSSSSYSSs.........
12 ...sSSSSSSYYYSs.........
13 ...sSSSs#SSYSSs.........
14 ....sSSs#SSSSSs.........
15 ....lLLl#sSSSSs.........
16 ....lLLLl#sSSTs.........
17 ....lLlLl..lLLl.........
18 .....sSs...lLLLl........
19 ....sSs.....lLLLl.......
20 ...sSs.......lLLLl......
21 ..TTs.....ss..llll......
22 .........TTT............
23 ........................
""")
RIGHT_A = touch(RIGHT_A, {(8, 9): "s", (6, 11): "#", (6, 12): "#", (9, 11): "s", (7, 16): "#", (10, 6): "s"})
RIGHT_B = G.paste(["." * 24] + G.shift(G.norm(RIGHT_A), 0, -1)[1:17] + ["." * 24] * 7, [
    "....lLlLl.lLLl..........",
    ".....sSs...lLLLl........",
    ".....sSs....lLLLl.......",
    ".....sSs.....lLLLl......",
    "....TTs.......llll......",
], 0, 17)

def muscle(rows, lines=()):
    """Shade dabs over the skin (only on lit skin, every few pixels in a staggered pattern) and ink muscle lines,
    breaking the big skin areas the way SF2 breaks its brutes."""
    g = [list(r) for r in G.norm(rows)]
    for y in range(3, 18):
        for x in range(24):
            if g[y][x] == "S" and (x * 3 + y * 5) % 7 == 0:
                g[y][x] = "s"
    for x, y in lines:
        if g[y][x] in "Ss":
            g[y][x] = "#"
    return ["".join(r) for r in g]


PECS = [(9, 11), (10, 11), (14, 11), (15, 11), (12, 10), (4, 12), (20, 12)]
DOWN_A, DOWN_B = muscle(DOWN_A, PECS), muscle(DOWN_B, [(x, y - 1) for x, y in PECS])
UP_A, UP_B = muscle(UP_A, [(12, 10), (12, 11), (4, 12), (20, 12)]), muscle(UP_B, [(12, 9), (12, 10), (4, 11), (20, 11)])
RIGHT_A, RIGHT_B = muscle(RIGHT_A, [(7, 10), (8, 12), (5, 9)]), muscle(RIGHT_B, [(7, 9), (8, 11), (5, 8)])

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}

def build():
    out = {k: G.shadow(G.outline(G.norm(v)), SHADOW) for k, v in FRAMES.items()}
    out["left_a"] = G.mirror(out["right_a"]); out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        for k in sys.argv[1:]:
            print(G.ascii(fr[k], k))
        sys.exit()
    os.makedirs(OUT, exist_ok=True)
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "mon-ogre-map.png"))
    print("wrote", os.path.join(OUT, "mon-ogre-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
