"""Hrothgar's 24x24 map sprite, pass 1 (a Chapter 1 NPC): Old Hrothgar, the retired dwarf general who founded
Ishetar and fits gear and runes at Dirty Gerty's. A reskin of Shining Force II's Randolf, row 0 (the dwarf; D-103),
drawn as keyed grids to the map-sprite grammar, the face built the Lyra A way. Provenance: README.md.

    python3 -I npc_hrothgar.py            # writes out/npc-hrothgar-map.png (SF2 order)
    python3 -I npc_hrothgar.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")

# 11 colours, ink included. Shared tones: the beard's white is the sprite's highlight and also the shine on his
# crown; the leather browns are the apron, the bracers, the boots and the hammer's haft; brass is the buttons, the
# beard ring and the hammer's band.
PAL = {
    "#": 0x000000,
    "S": 0xECBC94,  # skin
    "s": 0xB47A58,  # skin shade
    "W": 0xF4F4EC,  # beard and brows, white (the highlight)
    "b": 0xA4A4A0,  # beard grey, the hair at his temples
    "R": 0xA83C2C,  # the old general's coat, faded red
    "r": 0x5C1E18,  # coat shadow
    "L": 0x946038,  # leather apron, bracers, boots
    "l": 0x4C3018,  # leather dark
    "I": 0x98A0B0,  # iron: the hammer's head
    "Y": 0xE8B44C,  # brass: buttons, the beard ring, the hammer's band
}
ORDER = ["up_a", "up_b", "right_a", "right_b", "left_a", "left_b", "down_a", "down_b"]
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}

def stack(*layers):
    """Each layer outlined on its own, then laid over the ones before it: a part in front gets its own ink ring."""
    out = ["." * 24] * 24
    for l in layers:
        out = G.paste(out, G.outline(G.norm(l)))
    return out

def touch(rows, edits):
    g = [list(r) for r in G.norm(rows)]
    for (x, y), k in edits.items():
        g[y][x] = k
    return ["".join(r) for r in g]

# ---------------------------------------------------------------- down A (base: Randolf r0 f6, the low frame)
# Bald with a lit crown, grey hair at the temples, bushy white brows, Lyra A's eye row, a big nose, the huge white
# beard to his belt with a brass ring; the faded red coat with brass buttons, the leather apron over it, bracers,
# the hammer hanging head-down in his right hand (the viewer's left; Randolf's axe is held up). The right foot steps.
DOWN_A = G.parse("""
00 ........................
01 ........................
02 ..........sSSs..........
03 .........sSSSSs.........
04 ........bsSSSSsb........
05 .......bbWWWSWWWbb......
06 .......b#S#S#S#S#b......
07 ........#SsSSSsS#.......
08 ......RRWWWbsbWWWRR.....
09 ....RRrRWbWWWWWbWRrRR...
10 ....RrYRbWbWWWbWbRYrR...
11 ...LlRRRWbWbWbWbWRRRlL..
12 ...SsrRLlWbWWWbWlLRrsS..
13 ...SsrLLLlbWbWblLLLrsS..
14 ...l#.lLLLlbWblLLLl.#...
15 ..lIl.#LLLLlYlLLLL#.....
16 .lIIIl#lLLLLLLLLLl#.....
17 .lIIIl#LlLLLLLLLlL#.....
18 ..lll.#rLLLlLLLLLr#.....
19 .......#rr###rrr##......
20 .......#lL#..#Ll#.......
21 .......#ll#..#LLl#......
22 ..............lll.......
23 ........................
""")

# folds, seams, strands and dabs (SF2 breaks every material up; see the README's Chapter 1 lesson)
DOWN_A = touch(DOWN_A, {(11, 3): "W", (13, 4): "s", (9, 16): "#", (9, 17): "#", (15, 16): "#", (15, 17): "#",
                        (11, 17): "l", (13, 16): "l", (12, 18): "l", (8, 14): "l", (16, 14): "l", (11, 12): "#",
                        (13, 11): "#", (10, 9): "b", (14, 9): "b", (12, 13): "b", (10, 15): "l", (14, 18): "l",
                        (7, 9): "#", (7, 10): "#", (7, 11): "#", (17, 9): "#", (17, 10): "#", (17, 11): "#",
                        (6, 12): "#", (6, 13): "#", (18, 12): "#", (18, 13): "#", (8, 12): "#", (16, 12): "#"})

# down B (Randolf r0 f7): 1 px higher, the left foot steps
DOWN_B = G.paste(["." * 24] + G.shift(G.norm(DOWN_A), 0, -1)[1:20] + ["." * 24] * 4, [
    ".......#lL#..#Ll#.......",
    "......#lLL#..#ll#.......",
    "......#lll..............",
], 0, 19)

# up A (Randolf r0 f0, the low frame): from behind, the bald crown and the grey fringe round the back of his
# head, the beard's edges at his cheeks, the coat's back with the apron's crossed straps, the hammer in his
# right hand (the viewer's right); the right foot steps
UP_A = G.parse("""
00 ........................
01 ........................
02 ..........sSSs..........
03 .........sSSSSs.........
04 ........bsSSSSsb........
05 .......bbsSSSSsbb.......
06 .......bWbbbbbbbWb......
07 ........WbbbbbbbW.......
08 ......RRWRrRRRrRWRR.....
09 ....RRrRRlRRRRRlRRrRR...
10 ....RrRRRRlRRRlRRRRrR...
11 ...LlRRRRRRlRlRRRRRRlL..
12 ...SsrRRrRRRlRRRrRRrsS..
13 ...SsrRRrRRlRlRRrRRrsS..
14 ...#.#RRlLlLlLlLlRR#.l..
15 .....#rRRrRRRRRrRRr#.l..
16 .....#RrRRrRRRrRRrR#III.
17 .....#RRrRRRRRRrRRR#III.
18 .....#rRRRrRRRrRRRr#lll.
19 .......#rr###rrr##......
20 .......#lL#..#Ll#.......
21 .......#ll#..#LLl#......
22 ..............lll.......
23 ........................
""")
UP_A = touch(UP_A, {(11, 3): "W", (13, 4): "s", (12, 15): "#", (12, 16): "#", (12, 17): "#", (12, 18): "#",
                    (8, 16): "#", (8, 17): "#", (16, 16): "#", (16, 17): "#", (10, 7): "W", (14, 7): "W", (12, 7): "#",
                    (9, 12): "r", (15, 12): "r", (7, 10): "r", (17, 10): "r", (10, 18): "r", (14, 15): "r",
                    (6, 11): "#", (6, 12): "#", (6, 13): "#", (18, 11): "#", (18, 12): "#", (18, 13): "#",
                    (9, 9): "#", (15, 9): "#", (10, 11): "#", (14, 11): "#"})
UP_B = G.paste(["." * 24] + G.shift(G.norm(UP_A), 0, -1)[1:20] + ["." * 24] * 4, [
    ".......#lL#..#Ll#.......",
    "......#lLL#..#ll#.......",
    "......#lll..............",
], 0, 19)

# right A (Randolf r0 f2): the pass, high. Profile: the bald dome, the bushy brow over one eye, the big nose,
# the beard jutting forward and down to his belt, the apron's bib, the near arm with the hammer hanging in front
RIGHT_A_BODY = G.parse("""
00 ........................
01 ..........sSSs..........
02 .........sSSSSS.........
03 ........bsSSSSSS........
04 ........bbsSSSSSS.......
05 ........bbbsWWW#S.......
06 ........#bbSS#SSS.......
07 ........#bbsSSSsSs......
08 .......RRRRRRRRRR.......
09 ......RRrRRRRRRLL.......
10 ......RrRRRRRRLLL.......
11 ......rRRRRRRLLLL.......
12 ......RRRRrRLLLLL.......
13 ......rRRRRRLLLLL.......
14 ......RrRRRrLLLLL.......
15 ......rRLLLLLLLLL.......
16 ......RrLlLLLLLLl.......
17 ......rRLLLLLlLLL.......
18 ......rRrLLLLLLLr.......
19 .........rrLLrr.........
20 .........lLL............
21 .........lLL............
22 ........lllL............
23 ........................
""")
RIGHT_A_BODY = touch(RIGHT_A_BODY, {(11, 2): "W", (13, 3): "s", (14, 2): "s", (12, 16): "#", (12, 17): "#",
                                    (14, 15): "l", (15, 17): "l", (13, 18): "l", (11, 14): "l", (7, 13): "r",
                                    (7, 15): "#", (7, 16): "#"})
RIGHT_A_ARM = ["." * 24] * 9 + [
    "........RRr.............",
    ".......rRRr.............",
    ".......rRRr.............",
    ".......rRr..............",
    "........LL..............",
    "........SS..............",
    ".......lSSl.............",
    "......lIIIl.............",
    "......lIIIl.............",
    ".......lll..............",
] + ["." * 24] * 5
RIGHT_A_BEARD = ["." * 24] * 8 + [
    "..........WWWWWbW.......",
    "..........WbWWbWbW......",
    "..........bWWbWWbW......",
    "...........bWbWWb.......",
    "...........WbWbW........",
    "............bWb.........",
    ".............Y..........",
] + ["." * 24] * 9
RIGHT_A = stack(RIGHT_A_BODY, RIGHT_A_ARM, RIGHT_A_BEARD)
RIGHT_B_BODY = G.paste(G.shift(G.norm(RIGHT_A_BODY[:19] + ["." * 24] * 5), 0, 1), [
    ".......lL....lL.........",
    "......lllL...lllL.......",
], 0, 21)
RIGHT_B = stack(RIGHT_B_BODY, G.shift(RIGHT_A_ARM, 0, 1), G.shift(RIGHT_A_BEARD, 0, 1))

FRAMES = {"up_a": UP_A, "up_b": UP_B, "down_a": DOWN_A, "down_b": DOWN_B}
STACKED = {"right_a": RIGHT_A, "right_b": RIGHT_B}

def build():
    out = {k: G.shadow(G.outline(G.norm(v)), SHADOW) for k, v in FRAMES.items()}
    out.update({k: G.shadow(v, SHADOW) for k, v in STACKED.items()})
    blank = ["." * 24] * 24
    if "right_a" in out:
        out["left_a"] = G.mirror(out["right_a"]); out["left_b"] = G.mirror(out["right_b"])
    return {k: out.get(k, blank) for k in ORDER}


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        for k in sys.argv[1:]:
            print(G.ascii(fr[k], k))
        sys.exit()
    os.makedirs(OUT, exist_ok=True)
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "npc-hrothgar-map.png"))
    print("wrote", os.path.join(OUT, "npc-hrothgar-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
