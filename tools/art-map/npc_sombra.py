"""Sombra's 24x24 map sprite, townsfolk pass (pass 2; pass 1 is commit 17cd513): the tabaxi librarian of the mage
academy, Rooker's foil, and the party's relearner. A reskin of Shining Force II's Kazin, row 0 (the hooded mage with a
staff; D-103), drawn as keyed grids to the map-sprite grammar. Provenance: README.md ("Townsfolk run").

Pass 2 follows the user's own sprite of her (Art Assets/Monster Sprites/Sombra *.png): a charcoal robe trimmed in
gold with the hood down as a cowl, the satchel with a red book at her left hip on a strap, and a wooden staff with a
gold orb. Pass 1's umber robe, gold staff and scroll came from the portrait alone.

    python3 -I npc_sombra.py            # writes out/npc-sombra-map.png (SF2 order)
    python3 -I npc_sombra.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")

# 13 colours, ink included. A black cat in a charcoal robe: the fur is a cool near-black and the robe a warm charcoal,
# so the two darks part at 1x, and the gold trim draws the robe's edges. Shared tones: her eyes' gold is also the
# trim, the hem and the staff's orb; the orb's light is the sprite's highlight and her whiskers; the leather is the
# satchel, its strap, the staff's wood lit and her belt; the red is the book in the satchel and the inside of her ears.
PAL = {
    "#": 0x000000,
    "K": 0x4C4860,  # fur, lit (a black cat's sheen)
    "k": 0x221E2A,  # fur
    "F": 0xA8A6BC,  # the fur's rim light (crown, cheeks, ear edges) and her pale muzzle, a cool grey
    "Y": 0xF8D048,  # gold: her eyes, the robe's trim, the orb
    "y": 0xA87428,  # gold shade
    "W": 0xFFF8D0,  # the orb's light (the highlight), whiskers
    "R": 0x7A6A5C,  # robe, warm charcoal
    "r": 0x443830,  # robe shadow
    "L": 0xA8703C,  # leather: the satchel, its strap, the staff's wood lit
    "l": 0x5C3A1C,  # leather dark, the staff's wood
    "B": 0xC83830,  # the red book; the inside of her ears
}
# Her guest-hero look ('sombra-guest', Chapter 3): the same pixels with the fur lifted two steps, so her head
# separates from the ink outline beside the heroes at 1x. Still a black cat: a slate fur with a cool sheen.
GUEST_PAL = dict(PAL, K=0x9C94BC, k=0x544C6C, F=0xD0CCE0)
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


def hold_orb(lifted, low, cols):
    """The staff's orb stays put in the high frame (rows 0-5 of these columns come from the low frame), so it never
    touches the frame's top edge; the shaft rides the bob below it."""
    g = [list(r) for r in lifted]
    for y in range(6):
        for x in cols:
            g[y][x] = low[y][x]
    return ["".join(r) for r in g]


# ---------------------------------------------------------------- down A (base: Kazin r0 f6, the low frame)
# A black cat's head: pointed ears red inside, gold eyes with black slits, a whisker either side; the hood down and
# bunched as a cowl at her neck with a gold edge; the charcoal robe, its front edged in gold, a gold hem; the satchel's
# strap across her chest from her right shoulder to the satchel at her left hip, a red book in it; the wooden staff
# with its gold orb in her right hand (the viewer's left; Kazin's staff is on the other side). The right foot steps.
DOWN_A = G.parse("""
00 ........................
01 ...YYy..F.......F.......
02 ..YWWYy.kF.....Fk.......
03 ..YWYYy.kBk...kBk.......
04 ...yYy..kBFFKKkBk.......
05 ....l..kFkKKKKKkFk......
06 ....L..kFY#kKk#YKk......
07 ....l..kKY#KFK#YKk......
08 ....l.FkkKFFBFFKkkF.....
09 ....L..YYkKF#FKkYY......
10 ....l..RRYyyyyyYRRR.....
11 ...kLkRRrYRRRRRYrRR.....
12 ...kLk#LLRrRYRRRrRRR#...
13 ....l.#RrLLRYRRRrRR#.BB.
14 ....L.#RrRRLLYRRrR#LBBL.
15 ....l.#RrRRRYLLRrRLLLLL.
16 ....l.#RrRRrYRRLLLLYLLl.
17 ....L#RRrRRrYRRrRlLLLLl.
18 ....l#RrRRRrYRRrRR#llll.
19 ....l#YyYyYyYyYyYY#.....
20 ....l..#kK#...#Kk#......
21 .......#kk#...#kkK#.....
22 ..............kkk.......
23 ........................
""")
# fur dabs, robe dabs (SF2 breaks every material up)
DOWN_A = touch(DOWN_A, {(12, 5): "k", (10, 16): "r", (9, 18): "r", (8, 13): "R"})

# down B (Kazin r0 f7): 1 px higher, the left foot steps
DOWN_B = hold_orb(lift(DOWN_A, 20, [
    "....l..#Kk#...#kK#......",
    "......#kKk#...#kk#......",
    "......#kkk..............",
], 19), G.norm(DOWN_A), range(0, 7))

# up A (Kazin r0 f0, the low frame): from behind, the ears, the back of her head lit on the crown, the cowl at her
# neck with its gold edge, the strap across her back from her right shoulder (the viewer's right) to the satchel at
# her left hip (the viewer's left), the staff in her right hand, her tail curling out from under the hem. The right
# foot steps.
UP_A = G.parse("""
00 ........................
01 ........F.......F..YYy..
02 .......kF......kF.YWWYy.
03 .......kkk....kkk.YWYYy.
04 .......kFFFKKKKKk..yYy..
05 .......kKkKKKKKkK...l...
06 .......kFKKKKKKKk...L...
07 .......kkKKkKKkkk...l...
08 .......YYkkkkkkYY...l...
09 ......RRYyyyyyyYRR..L...
10 ......RRrRRRRRRrRR..l...
11 ......RRrRRRRRLLRR#kLk..
12 .......#RRrRRLLrR#.kLk..
13 ...LLBB#RrRLLRRRr#..l...
14 ..LLLLLLLLLRRRRRR#..L...
15 ..lLYLLL#RrRRRrRR#..l...
16 ..lLLLLl#RrRRrRRrR#.l...
17 ...llll#RRrRRrRRrRR#L...
18 ......#RrRRRrRRrRRR#l...
19 ......#YyYyYyYyYyYY#l...
20 ....kk.#kK#...#Kk#..l...
21 ...kK..#kk#...#kKk......
22 ...k..........kkk.......
23 ........................
""")
UP_A = touch(UP_A, {(12, 4): "k",
                    (12, 15): "#", (12, 16): "#", (9, 17): "r", (15, 18): "r"})
UP_B = hold_orb(lift(UP_A, 20, [
    "....kk.#Kk#...#kK#..l...",
    "...kK.#kKk#...#kk#......",
    "...k..#kkk..............",
], 19), G.norm(UP_A), range(17, 24))

# right A (Kazin r0 f2): the stride, low. Profile: the ears, the gold eye with its slit, the small muzzle and
# whisker; the cowl; the robe edged in gold with a belt; the satchel riding at the back of her hip, the red book
# showing; the staff held upright in front in her near hand; her tail behind.
RIGHT_A_BODY = G.parse("""
00 ........................
01 ........F..F............
02 .......kF.kFk...........
03 .......kBkkBk...........
04 ......kFFFKKKk..........
05 ......kKKKKKKKk.........
06 .....kFKKKKY#Kk.........
07 .....kFkKKKY#FFF........
08 ......kkKKKKFFFB........
09 ......YYkkkF#F..........
10 ......RYyyyyyR..........
11 ......RRrRRRRYR.........
12 ......RrRRRRYRR.........
13 ......RrRRRRYR..........
14 ......llllLlll..........
15 ......RrRRRRYR..........
16 ......RrRRRrYRR.........
17 .....RRrRRRrYRR.........
18 .....RrRRRRrYRRR........
19 .....YyYyYyYyYyY........
20 ......#kK#..#Kk#........
21 .....#kKk#...#kKk.......
22 ....kkk.......kkk.......
23 ........................
""")
RIGHT_A_BODY = touch(RIGHT_A_BODY, {(9, 15): "r",
                                    (8, 17): "#", (8, 18): "#", (10, 16): "r", (13, 17): "r"})
RIGHT_A_BAG = [E] * 15 + [
    "............BB..........",
    "...........LLLL.........",
    "...........LYLL.........",
    "...........LLLl.........",
] + [E] * 5
RIGHT_A_TAIL = [E] * 16 + [
    "...k....................",
    "..kK....................",
    "..k.....................",
    "..kk....................",
    "...kk...................",
] + [E] * 3
RIGHT_A_ARM = [E] * 2 + [
    "................YYy.....",
    "...............YWWYy....",
    "...............YWYYy....",
    "................yYy.....",
    ".................l......",
    ".................L......",
    ".................l......",
    ".................l......",
    "..........RR.....L......",
    "..........RRr....l......",
    "..........RYR...kLk.....",
    "...........RRkkkkLk.....",
    ".................l......",
    ".................l......",
    ".................L......",
    ".................l......",
    ".................l......",
    ".................l......",
    ".................l......",
] + [E] * 3
RIGHT_A = stack(RIGHT_A_TAIL, RIGHT_A_BODY, RIGHT_A_BAG, RIGHT_A_ARM)
# right B (Kazin r0 f3): the pass, 1 px higher, the feet together
RIGHT_B_BODY = lift(RIGHT_A_BODY, 20, [
    ".........#kK#...........",
    ".........#kKk...........",
    "........kkkk............",
], 19)
RIGHT_B = stack(G.shift(RIGHT_A_TAIL, 0, -1), RIGHT_B_BODY, G.shift(RIGHT_A_BAG, 0, -1), G.shift(RIGHT_A_ARM, 0, -1))

FRAMES = {"up_a": UP_A, "up_b": UP_B, "down_a": DOWN_A, "down_b": DOWN_B}
STACKED = {"right_a": RIGHT_A, "right_b": RIGHT_B}

def build():
    out = {k: G.shadow(G.outline(G.norm(v)), SHADOW) for k, v in FRAMES.items()}
    out.update({k: G.shadow(v, SHADOW) for k, v in STACKED.items()})
    blank = ["." * 24] * 24
    # the ear tips of the high frames reach row 0: they close in ink there, as the outline would above them
    out = {k: ["".join("#" if c not in ".#" else c for c in v[0])] + v[1:] for k, v in out.items()}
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
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "npc-sombra-map.png"))
    print("wrote", os.path.join(OUT, "npc-sombra-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
