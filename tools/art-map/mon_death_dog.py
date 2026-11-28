"""The death dog's 24x24 map sprite, pass 1 (a Chapter 1 monster, the two-headed hunting hound): an original design
on the hellhound's walking body (mon_hellhound.py), recoloured and given a second head. Drawn as keyed grids to
the map-sprite grammar. Provenance: README.md.

    python3 -I mon_death-dog.py            # writes out/mon-death-dog-map.png (SF2 order)
    python3 -I mon_death-dog.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")

import mon_hellhound as HH  # noqa: E402  (the shared walking body)

# 7 colours, ink included: dun mangy fur in two tones, red eyes, gums, festering drool, and bone for the fangs,
# claws and the ribs' light (the sprite's highlight).
PAL = {
    "#": 0x000000,
    "K": 0xA88E6C,  # fur, dun (lit)
    "k": 0x5E4A36,  # fur, mangy shadow
    "R": 0xD02828,  # eyes
    "p": 0xB4505C,  # gums
    "g": 0xA8BC44,  # festering drool and sores
    "T": 0xF0E8D0,  # fangs, claws, ribs' light (the highlight)
}
ORDER = HH.ORDER
SHADOW = HH.SHADOW
touch = HH.touch


def recolour(rows, keymap):
    return ["".join(keymap.get(c, c) for c in r) for r in G.norm(rows)]


def behind(rows, layer):
    """Lay an outlined layer behind a frame: its pixels only where the frame is empty."""
    lay = G.outline(G.norm(layer))
    return ["".join(b if a == "." else a for a, b in zip(r, l)) for r, l in zip(rows, lay)]


# side: the hellhound's walking body and legs, its embers turned to ragged tufts and its fire to a drooling mouth;
# a second head behind the first, higher and further back on the same neck
SIDE_MAP = {"F": "K", "f": "k", "R": "k"}
RIGHT_A = recolour(HH.RIGHT_A, SIDE_MAP)
RIGHT_A = touch(RIGHT_A, {(17, 8): "R", (20, 10): "p", (21, 10): "T", (22, 10): "T", (20, 11): "g", (21, 11): "p",
                          (22, 11): "T", (19, 12): "g", (20, 12): "g", (21, 12): "T", (8, 6): "K", (11, 5): "K",
                          (9, 12): "T", (11, 12): "T", (7, 11): "T", (5, 9): "k", (9, 9): "k", (13, 10): "k",
                          (4, 11): "k", (15, 11): "k", (6, 8): "#", (10, 8): "#"})
HEAD2 = [
    "................kK.k....",
    "...............kKKkKk...",
    "..............kKKR#KKk..",
    "..............kKKKKKpT..",
    "...............kKkkgT...",
] + ["." * 24] * 19
RIGHT_B = recolour(HH.RIGHT_B, SIDE_MAP)
RIGHT_B = touch(RIGHT_B, {(17, 7): "R", (20, 9): "p", (21, 9): "T", (22, 9): "T", (20, 10): "g", (21, 10): "p",
                          (22, 10): "T", (19, 11): "g", (20, 11): "g", (21, 11): "T", (8, 5): "K", (11, 4): "K",
                          (9, 11): "T", (11, 11): "T", (7, 10): "T", (5, 8): "k", (9, 8): "k", (13, 9): "k",
                          (4, 10): "k", (15, 10): "k", (6, 7): "#", (10, 7): "#"})

DOWN_A = G.parse("""
00 ........................
01 ........................
02 ........................
03 ........................
04 ...kK..Kk....kK..Kk.....
05 ...kKkkKk....kKkkKk.....
06 ..kKKKKKKk..kKKKKKKk....
07 ..kKR#KR#k..kR#KR#Kk....
08 ..kKKkKKKk..kKKKkKKk....
09 ...kKKKKk....kKKKKk.....
10 ...k#TpT#k..k#TpT#k.....
11 ....#gpg#kKKk#gpg#......
12 ....kKgKKKKKKKKKKk......
13 ...kKKkKTkTkTkKkKKk.....
14 ...kKk.kKKkkKKk.kKk.....
15 ...kKk..kk..kk..kKk.....
16 ...kKk..........kKk.....
17 ...kKk...kKk.kKk.kKk....
18 ...kKk...kKk.kKk.kKk....
19 ..TTkk...kKk.kKk.kkTT...
20 .........TTk.kTT........
21 ........................
22 ........................
23 ........................
""")
DOWN_A = touch(DOWN_A, {(4, 6): "k", (15, 6): "k", (5, 9): "k", (16, 8): "k", (4, 14): "k", (17, 16): "k",
                        (10, 12): "k", (15, 13): "#"})
DOWN_B = G.paste(["." * 24] + G.shift(G.norm(DOWN_A[:15] + ["." * 24] * 9), 0, -1)[1:], [
    "...kKk..........kKk.....",
    "...kKk...kKk.kKk.kKk....",
    "...kKk...kKk.kKk.kKk....",
    "...kKk...kKk.kKk.kkTT...",
    "..TTkk...TTk.kTT........",
], 0, 15)

UP_A = G.parse("""
00 ........................
01 ........................
02 ........................
03 ....kK..Kk..kK..Kk......
04 ....kKkkKk..kKkkKk......
05 ...kKKKKKKk.kKKKKKk.....
06 ...kKKKKKKkkKKKKKKk.....
07 ....kKKKKk..kKKKKk......
08 .....kKKk.k..kKKk.......
09 ....kKkKkKkgkKkKkKk.....
10 ....kKKkKKKKKKKkKKk.....
11 ....kKKKKkKKKKkKKKk.....
12 ....kKKKKKkkkkkKKKk.....
13 ....kKKKKk.kKk.kKKKk....
14 ....kKKKk..kKk..kKKk....
15 ....kKKk...kgk...kKk....
16 ....kKk....kKk...kKk....
17 ....kKk....kKk...kKk....
18 ....kKk..........kKk....
19 ....kTT..........kTT....
20 ........................
21 ........................
22 ........................
23 ........................
""")
UP_A = touch(UP_A, {(10, 10): "#", (14, 10): "#", (9, 13): "#", (15, 13): "#", (12, 12): "#", (7, 11): "g",
                    (6, 6): "k", (15, 5): "k", (8, 12): "k", (16, 11): "k", (6, 15): "k", (18, 14): "k"})
UP_B = G.paste(["." * 24] + G.shift(G.norm(UP_A[:15] + ["." * 24] * 9), 0, -1)[1:], [
    "....kKk...kKk....kKk....",
    "....kKk...kKk....kKk....",
    "....kKk..........kKk....",
    "....kTT..........kTT....",
], 0, 15)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    out = {}
    for k, v in FRAMES.items():
        dy = 2 if k.startswith("down") else 3
        g = G.outline(G.shift(G.norm(v), 0, dy))
        if k.startswith("right"):
            g = behind(g, G.shift(HEAD2, 0, dy - (1 if k == "right_b" else 0)))
        out[k] = G.shadow(g, SHADOW)
    out["left_a"] = G.mirror(out["right_a"]); out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        for k in sys.argv[1:]:
            print(G.ascii(fr[k], k))
        sys.exit()
    os.makedirs(OUT, exist_ok=True)
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "mon-death-dog-map.png"))
    print("wrote", os.path.join(OUT, "mon-death-dog-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
