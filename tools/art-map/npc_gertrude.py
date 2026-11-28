"""Gertrude's 24x24 map sprite, townsfolk pass (pass 2; pass 1 is commit 0d41bc0): the keeper of Dirty Gerty's.
A reskin of Shining Force II's town folk, row 0 (the stout matron; D-103), drawn as keyed grids to the map-sprite
grammar, the face built the Lyra A way. Provenance: README.md ("Townsfolk run").

Pass 2 follows the user's own sprite of her (the original game's "Gertrude", Art Assets/Monster Sprites/Villager
Female *.png): brown hair in a bun, a cream blouse with puffed sleeves, a brown dress, a cream apron, boots. Pass 1's
mustard kerchief and green dress were the PM's inventions. Her stout build and the tankard stay from pass 1.

    python3 -I npc_gertrude.py            # writes out/npc-gertrude-map.png (SF2 order)
    python3 -I npc_gertrude.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")

# 12 colours, ink included. Shared tones: the apron's cream is the sprite's highlight and the tankard's foam; the
# hair's dark is also her boots and the tankard's hoops; the skin's shade is her ruddy cheeks.
PAL = {
    "#": 0x000000,
    "S": 0xF4C4A0,  # skin
    "s": 0xD07C68,  # skin shade, ruddy cheeks
    "H": 0x8C5428,  # hair, brown
    "h": 0x4C2814,  # hair dark; boots; the tankard's hoops
    "B": 0xF0E4B0,  # the blouse, pale cream (its puffed sleeves)
    "b": 0xC0AC78,  # blouse shade
    "D": 0xA8743C,  # the dress, a warm tan brown (a step lighter than her hair, as the source has it)
    "d": 0x5C3C1C,  # dress shadow
    "A": 0xF8F0DC,  # apron, cream (the highlight); the tankard's foam
    "a": 0xB8A88A,  # apron shade, stains
    "P": 0x9CA4B0,  # pewter tankard
}
# Pass 2 recolours pass 1's grids to the user's sprite of her: the kerchief keys become her hair (a cap of brown hair
# with the bun on top), the dress's shoulders and sleeves become the cream blouse, and her bare feet become boots.
KEYS_P1 = {"K": "H", "k": "h"}


def recolour(frame, view):
    """Pass 1's grids in pass 2's design: kerchief to hair, sleeves to blouse (the dress keys outside the bodice, in
    the shoulder rows), feet to boots (skin keys in the bottom rows)."""
    g = [[KEYS_P1.get(c, c) for c in r] for r in frame]
    for y in range(24):
        for x in range(24):
            c = g[y][x]
            if view in ("down", "up") and c in "Dd" and 8 <= y <= 11 and (x <= 8 or x >= 16):
                g[y][x] = "B" if c == "D" else "b"
            if c in "Ss" and y >= 20:
                g[y][x] = "H" if c == "S" else "h"
    return ["".join(r) for r in g]


ORDER = ["up_a", "up_b", "right_a", "right_b", "left_a", "left_b", "down_a", "down_b"]
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}
E = "." * 24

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

# ---------------------------------------------------------------- down A (base: town folk r0 f6)
# Brown hair up in a bun (pass 2), Lyra A's face with ruddy cheeks (pass 2: the eyes either side of the nose); a green dress
# with a laced bodice, sleeves rolled to the elbow, a stained cream apron from the waist; a pewter tankard of
# foam in her right hand (the viewer's left). The right foot steps.
DOWN_A = G.parse("""
00 ........................
01 ........................
02 ........................
03 ........hHHhHHhHh.......
04 .......hHHhHHHhHHh......
05 .......hHH##S##HHh......
06 ......hH#SS#S#SS#Hh.....
07 ......hh#sS#S#Ss#hh.....
08 ........h#sSSs#h........
09 .....bBBBB#SSS#BBBBb....
10 ....bBBb#BBBbBBB#bBBb...
11 ....SsDDdDDkDkDDdDDsS...
12 ...SSs#DDdDDkDDdDD#sSS..
13 ...sSPP#aAAAAAAAAa#Ss...
14 ...PAAP#AAAaAAAAaA#.....
15 ...PPPP#aAAAAaAAAA#.....
16 ...kPPk#AAaAAAAaAA#.....
17 ....kk.#AAAaAAAaAAd#....
18 .....#dAAaAAAAaAAAd#....
19 .....#dDaAAAAAAaADDd#...
20 ....#ddDDDDDDDDDDDdd#...
21 ......#sS#....#Ss#......
22 ......#ss...............
23 ........................
""")

# folds, seams and dabs: the kerchief's folds, ink between the apron and the dress, the skirt's folds
DOWN_A = touch(DOWN_A, {
                        (7, 13): "#", (7, 14): "#", (18, 13): "#", (18, 14): "#", (10, 15): "#", (10, 16): "#",
                        (14, 16): "#", (14, 17): "#", (12, 18): "a", (6, 18): "#", (19, 18): "#", (8, 20): "#",
                        (12, 20): "#", (16, 20): "#", (6, 11): "#", (18, 11): "#",
                        (12, 15): "a", (11, 13): "#", (13, 13): "#"})

# down B (town folk r0 f7): the same height (no bob front-on), the legs swap
DOWN_B = G.paste(DOWN_A, [
    "......#Ss#....#sS#......",
    "..............#ss.......",
], 0, 21)

# up A (town folk r0 f0): from behind, the kerchief's knot and her bun, auburn hair at the nape; the dress's
# back with the apron strings tied in a bow at her waist; the tankard in her right hand (the viewer's right)
UP_A = G.parse("""
00 ........................
01 ........................
02 ........................
03 ........hHhHHhHHh.......
04 .......hHhHHHhHHhH......
05 .......hHhHhHhHhHh......
06 ......hHhHhHHhHhHhh.....
07 ......hhHhHhhHhHhhh.....
08 ........hHhHhHhHh.......
09 .....bBBBBhHhHBBBBb.....
10 ....bBBbBBBBBBBbBBBb....
11 ....SsDDdDDDdDDDdDDsS...
12 ...SSs#DDdDDdDDDdD#sSS..
13 ...sS.#dDDAaAaADDd#PPs..
14 ......#DDdDaAaDDdD#PAAP.
15 ......#DdDDAdADDdD#PPPP.
16 ......#DDdDAdADdDD#kPPk.
17 .....#dDDdDDdDDdDDd#kk..
18 .....#dDdDDDdDDDdDDd#...
19 .....#dDDdDDdDDdDDDd#...
20 ....#ddDDDDDDDDDDDdd#...
21 ......#sS#....#Ss#......
22 ......#ss...............
23 ........................
""")
UP_A = touch(UP_A, {(9, 16): "#", (9, 17): "#", (15, 16): "#",
                    (15, 17): "#", (12, 17): "#", (12, 18): "#", (7, 18): "#", (17, 18): "#", (8, 20): "#",
                    (12, 20): "#", (16, 20): "#", (8, 11): "#", (16, 11): "#", (6, 11): "#", (18, 11): "#",
                    })
UP_B = G.paste(UP_A, [
    "......#Ss#....#sS#......",
    "..............#ss.......",
], 0, 21)

# right A (town folk r0 f2): the pass, high. Profile: the kerchief and bun, a ruddy cheek, the laced bodice
# and the apron's front; the tankard held out in her near hand (its own layer)
RIGHT_A_BODY = G.parse("""
00 ........................
01 ........................
02 ........hHHHh...........
03 .......hHhHHHhh.........
04 ......hHhHHhHHh.........
05 ......hhHhHHhHH.........
06 .....hHhhHh#S#S.........
07 .....hhHhh#sS#SS........
08 ......hhh#sSsS..........
09 ......bBBBB#SS..........
10 .....bBBbBBBBBB.........
11 .....dDDdDDkDDD.........
12 .....dDdDDDDkDDD........
13 .....dDdDDaAAAAA........
14 .....dDdDDAaAAAA........
15 .....dDdDDAAaAAA........
16 ....dDdDDDAAAaAAA.......
17 ....dDdDDDAaAAAAA.......
18 ....dDdDDDAAaAAAAA......
19 ....dDDdDDaAAAaAAA......
20 ....ddDDDDDDDDDDDD......
21 ........sS..............
22 ........ss..............
23 ........................
""")
RIGHT_A_BODY = touch(RIGHT_A_BODY, {(9, 13): "#", (9, 14): "#", (9, 15): "#",
                                    (13, 17): "#", (13, 18): "#", (7, 17): "#", (7, 18): "#", (11, 20): "#",
                                    (15, 20): "#", (6, 12): "d", (15, 16): "a", (6, 6): "#", (8, 10): "#", (6, 15): "#",
                                    (6, 16): "#"})
RIGHT_A_ARM = ["." * 24] * 10 + [
    ".......BBb..............",
    "......bBBb..............",
    ".......dSSs.............",
    "........sSSSS...........",
    "............SPPP........",
    "............PAAPk.......",
    "............PPPPk.......",
    "............kPPk........",
] + ["." * 24] * 6
RIGHT_B_BODY = G.paste(G.shift(G.norm(RIGHT_A_BODY[:20] + ["." * 24] * 4), 0, 1), [
    "......sS.....sS.........",
    "......ss.....ss.........",
], 0, 21)

# the bun: a round knot of hair with its own ink ring, so it sits on the round skull instead of tapering into a
# point (the user, on pass 2: "her head is a cone"). On top from the front and behind, at the back in profile.
BUN = [E,
       "...........HHh..........",
       "..........hHHHh.........",
       "..........hhHhh.........",
       ] + [E] * 20
BUN_SIDE = [E,
            "....hHh.................",
            "...hHHHh................",
            "...hhHhh................",
            ] + [E] * 20
RIGHT_A = stack(RIGHT_A_BODY, BUN_SIDE, RIGHT_A_ARM)
RIGHT_B = stack(RIGHT_B_BODY, G.shift(BUN_SIDE, 0, 1), G.shift(RIGHT_A_ARM, 0, 1))

FRAMES = {"up_a": UP_A, "up_b": UP_B, "down_a": DOWN_A, "down_b": DOWN_B}
STACKED = {"right_a": RIGHT_A, "right_b": RIGHT_B}

def build():
    out = {k: G.shadow(G.paste(G.outline(G.norm(v)), G.outline(BUN)), SHADOW) for k, v in FRAMES.items()}
    out.update({k: G.shadow(v, SHADOW) for k, v in STACKED.items()})
    out = {k: recolour(v, k.split("_")[0]) for k, v in out.items()}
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
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "npc-gertrude-map.png"))
    print("wrote", os.path.join(OUT, "npc-gertrude-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
