"""Hrothgar's 24x24 map sprite, townsfolk pass (pass 2; pass 1 is commit 0d7684c): Old Hrothgar,
the retired dwarf veteran who founded Ishetar and keeps the smithy. A reskin of Shining Force II's Randolf, row 0
(the dwarf; D-103), drawn as keyed grids to the map-sprite grammar, the face built the Lyra A way. Provenance:
README.md ("Townsfolk run").

    python3 -I npc_hrothgar.py            # writes out/npc-hrothgar-map.png (SF2 order)
    python3 -I npc_hrothgar.py down_a     # ASCII of one frame

Pass 2 against pass 1: two rows shorter (a dwarf stands under the heroes' heads, between Thump and the humans),
the front face rebuilt (bushy brows over two ink eyes, a big nose, the moustache over the mouth), the beard forked
into two braids with brass rings, the hammer's head bigger, and more folds in the coat.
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
# beard rings and the hammer's band.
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
    "Y": 0xE8B44C,  # brass: buttons, the beard rings, the hammer's band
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


def touch(rows, edits):
    g = [list(r) for r in G.norm(rows)]
    for (x, y), k in edits.items():
        g[y][x] = k
    return ["".join(r) for r in g]


def lift(rows, keep, legs, at):
    """The high frame of a pair: rows[0:keep] moved 1 px up, the new legs pasted from row `at`."""
    up = G.shift(G.norm(rows), 0, -1)[:keep]
    return G.paste(up + [E] * (24 - keep), legs, 0, at)


# ---------------------------------------------------------------- down A (base: Randolf r0 f6, the low frame)
# Bald with a lit crown and grey hair at the temples; bushy white brows over two ink eyes, a big nose, the moustache
# over his mouth; the beard flaring over his chest and forking into two braids, each in a brass ring; the faded red
# coat with brass buttons, the leather apron over it, bracers, the hammer hanging head-down in his right hand (the
# viewer's left; Randolf's axe is held up). The right foot steps.
DOWN_A = G.parse("""
00 ........................
01 ........................
02 ........................
03 ..........sSSSs.........
04 .........sSWSSSs........
05 ........bsSSSSSsb.......
06 ........bWWWsWWWb.......
07 ........bS#SSS#sb.......
08 ......RRWSSSSssWRR......
09 ....RRrWWWbSsbWWWrRR....
10 ....RYRWbWWW#WWWbWRYR...
11 ...LlRRbWWbWWWbWWbRrlL..
12 ...SsrRLWbWWbWWbWLLrsS..
13 ...SsrLLlWWbWbWWlLLrsS..
14 ...l#.lLLlWbW#WblLLl.#..
15 ..lIl.#LLLWb#lbWLLL#....
16 .lIIIl#LLlYYlLYYLlL#....
17 .lIIIl#LlLWblLbWLlL#....
18 ..lYl.#rLLLlLlLLLr#.....
19 ..lll..#rr###rrr##......
20 .......#lL#..#Ll#.......
21 .......#ll#..#LLl#......
22 ..............lll.......
23 ........................
""")
# down B (Randolf r0 f7): 1 px higher, the left foot steps
DOWN_A = touch(DOWN_A, {(5, 11): "#", (19, 11): "#", (6, 12): "#", (18, 12): "#", (8, 18): "#", (16, 18): "#",
                        (12, 17): "#"})
DOWN_B = lift(DOWN_A, 19, [
    ".......#lL#..#Ll#.......",
    "......#lLL#..#ll#.......",
    "......#lll..............",
], 19)

# up A (Randolf r0 f0, the low frame): from behind, the bald crown and the grey fringe round the back of his head,
# the beard's two braids showing either side of his neck, the coat's back with the apron's crossed straps, the
# hammer in his right hand (the viewer's right). The right foot steps.
UP_A = G.parse("""
00 ........................
01 ........................
02 ........................
03 ..........sSSSs.........
04 .........sSWSSSs........
05 ........bsSSSSSsb.......
06 ........bbsSSSsbb.......
07 ........bWbbbbbWb.......
08 ......RRWbWb#bWbWRR.....
09 ....RRrRR#RR#RR#RRrRR...
10 ....RrRRRRl#R#lRRRRrR...
11 ...LlRRrR#RlRlR#RrRRlL..
12 ...SsrRRrRR#l#RRrRRrsS..
13 ...SsrRRrRRlRlRRrRRrsS..
14 ...#.#RRlLlLlLlLlRR#.l..
15 .....#rRRrRR#RrrRRr#.l..
16 .....#Rr#RrR#RrR#rR#III.
17 .....#RR#RRR#RRr#RR#III.
18 .....#rRRRrR#RrRRRr#....
19 .......#rr###rrr##......
20 .......#lL#..#Ll#.......
21 .......#ll#..#LLl#......
22 ..............lll.......
23 ........................
""")
UP_A = touch(UP_A, {(10, 18): "r", (14, 15): "r", (7, 10): "r", (17, 10): "r",
                    (6, 11): "#", (6, 12): "#", (6, 13): "#", (18, 11): "#", (18, 12): "#", (18, 13): "#",
                    (8, 15): "#", (16, 15): "#", (12, 18): "#"})
UP_B = lift(UP_A, 19, [
    ".......#lL#..#Ll#.......",
    "......#lLL#..#ll#.......",
    "......#lll..............",
], 19)

# right A (Randolf r0 f2): the pass, high. Profile: the bald dome, the bushy brow over one eye, the big nose,
# the beard jutting forward and down to his belt in one braid with its ring, the apron's bib, the near arm with
# the hammer hanging in front.
RIGHT_A_BODY = G.parse("""
00 ........................
01 ........................
02 ..........sSSs..........
03 .........sSWSSs.........
04 ........bsSSSSSS........
05 ........bbsSSSSSS.......
06 ........bbbsWWW#S.......
07 ........#bbSS#SSS.......
08 ........#bbsSSSsSs......
09 .......RRRRRRRRRR.......
10 ......RRrRRRRRRLL.......
11 ......RrRRRRRRLLL.......
12 ......rRRRRrRLLLL.......
13 ......RrRRRlLLLLL.......
14 ......r#LLLLLLlLL.......
15 ......R#LlLL#LLLl.......
16 ......rRLLLL#lLlL.......
17 ......rRrLLLLlLLr.......
18 .........rrLLrr.........
19 .........lLL............
20 .........lLL............
21 .........lLL............
22 ........lllL............
23 ........................
""")
RIGHT_A_BODY = touch(RIGHT_A_BODY, {(13, 4): "s", (14, 3): "s", (7, 13): "r"})
RIGHT_A_ARM = [E] * 10 + [
    "........RRr.............",
    ".......rRRr.............",
    ".......rRRr.............",
    "........LL..............",
    "........SS..............",
    ".......lSSl.............",
    "......lIIIl.............",
    "......lIIIl.............",
    ".......lYl..............",
] + [E] * 5
RIGHT_A_BEARD = [E] * 9 + [
    "..........WWWWWbW.......",
    "..........WbWWbWbW......",
    "..........bWWbWWbW......",
    "...........bWbWWb.......",
    "............WbW.........",
    "............YY..........",
    "............bW..........",
] + [E] * 8
# the beard grows straight from his cheek: its top outline under the face is opened to white (no chin strap)
JAW = {(11, 8): "W", (12, 8): "W", (13, 8): "b", (14, 8): "W", (15, 8): "W", (16, 8): "b"}
RIGHT_A = touch(stack(RIGHT_A_BODY, RIGHT_A_ARM, RIGHT_A_BEARD), JAW)
RIGHT_B_BODY = G.paste(G.shift(G.norm(RIGHT_A_BODY[:18] + [E] * 6), 0, 1), [
    ".......lL....lL.........",
    "......lllL...lllL.......",
], 0, 21)
RIGHT_B_BODY = G.paste(RIGHT_B_BODY, [".........lL.lL..........", "........lL...lL........."], 0, 19)
RIGHT_B = touch(stack(RIGHT_B_BODY, G.shift(RIGHT_A_ARM, 0, 1), G.shift(RIGHT_A_BEARD, 0, 1)),
               {(x, y + 1): k for (x, y), k in JAW.items()})

FRAMES = {"up_a": UP_A, "up_b": UP_B, "down_a": DOWN_A, "down_b": DOWN_B}
STACKED = {"right_a": RIGHT_A, "right_b": RIGHT_B}


def build():
    out = {k: G.shadow(G.outline(G.norm(v)), SHADOW) for k, v in FRAMES.items()}
    out.update({k: G.shadow(v, SHADOW) for k, v in STACKED.items()})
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
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "npc-hrothgar-map.png"))
    print("wrote", os.path.join(OUT, "npc-hrothgar-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
