"""Elder Sprigg's 24x24 map sprite, pass 1 (Chapter 2's guest hero): the vegepygmy elder who wants his people made
citizens of Ishetar and fights beside the party in the Breached Hollow. A reskin of Shining Force II's Jaha, row 0
(the dwarf warrior; D-103), drawn as keyed grids to the map-sprite grammar. Provenance: README.md.

    python3 -I npc_sprigg.py            # writes out/npc-sprigg-map.png (SF2 order)
    python3 -I npc_sprigg.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")

# 10 colours, ink included. Shared tones: the sage of his skin is also the shade of his lichen beard and fronds; the
# lichen white is the sprite's highlight, the toadstool's spots and his nose; the bark's light is also the straw
# kilt's shade.
PAL = {
    "#": 0x000000,
    "W": 0xE8ECD0,  # lichen white: beard, frond tips, the cap's spots (the highlight)
    "G": 0x9CB080,  # skin and fronds, sage (also the beard's shade)
    "g": 0x5C7450,  # skin shade, moss
    "B": 0xA87C48,  # bark, lit: staff, pauldrons, bracers, belt (also the kilt's shade)
    "b": 0x5E4028,  # bark shade
    "Y": 0xD8B860,  # straw: the reed kilt, the toadstool's gills, the buckle
    "R": 0xC84830,  # the toadstool cap
    "r": 0x7C2818,  # cap shade
}
ORDER = ["up_a", "up_b", "right_a", "right_b", "left_a", "left_b", "down_a", "down_b"]
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}


def stack(*layers):
    """Each layer outlined on its own, then laid over the ones before it: a part in front gets its own ink ring."""
    out = ["." * 24] * 24
    for l in layers:
        out = G.paste(out, G.outline(G.norm(l)))
    return out


def lift(rows, keep, legs, at):
    """The B frame of a pair: rows[0:keep] moved 1 px up (or down, see drop), the new legs pasted from row `at`."""
    up = G.shift(G.norm(rows), 0, -1)[:keep]
    return G.paste(up + ["." * 24] * (24 - keep), legs, 0, at)


def drop(rows, keep, legs, at):
    down = G.shift(G.norm(rows[:keep] + ["." * 24] * (24 - keep)), 0, 1)
    return G.paste(down, legs, 0, at)


# ---------------------------------------------------------------- down A (base: Jaha r0 f6, the low frame)
# A crest of four lichen-tipped fronds, a sage face with a heavy ink brow, a long white lichen beard; bark
# pauldrons and bracers, a straw reed kilt, stubby fungal legs. His toadstool staff in his right hand (the viewer's
# left, where Jaha bears his shield); his left hand hangs empty. The right foot steps.
DOWN_A = G.parse("""
00 ........................
01 ........................
02 ..RRR..W..WG.GW..W......
03 .rRWRr.GW#Gg#gG#WG......
04 .rRRRr..gGgGWGgGg.......
05 ..YYY...G##GGG##g.......
06 ...B....GG#GGG#Gg.......
07 ...b....gG#GWG#gg.......
08 ...B....gWWW#WWGg.......
09 ...b..BBb#WGWGW#BBb.....
10 ...B.Bbbb#WWGWW#bBbb....
11 ...b.Gg#Gg#WGW#gG#Gg....
12 ..GGGgg#gG#WGW#Gg#Gg....
13 ..ggg...gGg#W#Ggg#BB....
14 ...b....bBBbYbBBb#bB....
15 ...B....YB#YYB#YB.GG....
16 ...b....YB#BYB#YB.gg....
17 ...B....Bb#bBb#Bb.......
18 ...b.....Gg..Gg.........
19 ...B.....Gg..Gg.........
20 ...b....GGg..Gg.........
21 ...B.........Gg.........
22 ...b.........GGg........
23 ........................
""")
# down B (Jaha r0 f7): 1 px higher, the left foot steps
DOWN_B = lift(DOWN_A, 17, [
    "...b.....Gg..Gg.........",
    "...B.....Gg..Gg.........",
    "...b.....Gg..Gg.........",
    "...B.....Gg..GGg........",
    "...b....GGg.............",
    "........GGg.............",
], 17)

# ---------------------------------------------------------------- up A (base: Jaha r0 f0, the low frame)
# From behind: the frond crest, the back of his head lit on the crown, the beard's ends at his jaw; the bark
# pauldrons, a mossy back with lichen dabs and a spine line, belt and kilt; the staff in his right hand (the
# viewer's right). The left foot steps.
UP_A = G.parse("""
00 ........................
01 ........................
02 .......W..WG.GW..W..RR..
03 .......GW#Gg#gG#WG.rRWR.
04 ........gGgGWGgGg..rRRr.
05 ........GGgGGGgGg...YY..
06 ........gGGgGgGgg....B..
07 ........ggGggGggg....b..
08 ........WgggggggW....B..
09 ......BBb#gGgGg#BBb..b..
10 .....Bbbb#Gg#gG#bBbb.B..
11 .....Gg#GgGW#gGg#Gg..b..
12 .....Gg#gGg#GgWg#ggGGG..
13 .....BB#ggGg#gGgg...ggg.
14 .....bB#bBBbbBBbb....b..
15 .....GG.YB#YBY#YB....B..
16 .....gg.YB#BYB#YB....b..
17 ........Bb#bBb#Bb....B..
18 .........Gg..Gg......b..
19 .........Gg..Gg......B..
20 .........Gg..Ggg.....b..
21 ........GGg..........B..
22 ........Ggg..........b..
23 ........................
""")
# up B (Jaha r0 f1): 1 px higher, the right foot steps
UP_B = lift(UP_A, 17, [
    ".........Gg..Gg......b..",
    ".........Gg..Gg......B..",
    ".........Gg..Gg......b..",
    "........GGg..Gg......B..",
    ".............GGg.....b..",
    ".............ggG........",
], 17)

# ---------------------------------------------------------------- right A (base: Jaha r0 f2, the pass, high)
# Profile: the fronds swept back, the brow and one eye, the lit nose tip; the beard hangs forward over his chest.
# The near arm and the staff are their own layer, held upright in front of him; the feet pass under the body.
RIGHT_A_BODY = G.parse("""
00 ........................
01 .....W..W..W............
02 .....GW#GW#GW...........
03 ......gG#gG#gGG.........
04 .......gGGGGWGGG........
05 .......gGgGGGGG##G......
06 .......ggGGGGGGG#G......
07 .......gggGGGGGG#W......
08 ........gggG#GWWG.......
09 .......gggggg#WGW.......
10 .......gGggGg#WWG.......
11 .......gGgGgG#WG........
12 .......ggGggG#W.........
13 .......gGggGgG..........
14 .......bBBbBBYb.........
15 .......YB#YB#YB.........
16 .......YB#BY#YB.........
17 .......Bb#bB#Bb.........
18 .........Gg.............
19 .........Gg.............
20 .........GGg............
21 .........Gg.............
22 .........GGgg...........
23 ........................
""")
RIGHT_A_ARM = G.norm([
    "........................",
    ".................RRR....",
    "................rRWRr...",
    "................rRRRr...",
    ".................YYY....",
    "..................b.....",
    "..................B.....",
    "..................b.....",
    "..................B.....",
    "........BBb.......b.....",
    "........bBbb......B.....",
    ".........Gg.......b.....",
    ".........Gg.......B.....",
    "..........GGgbBB.GGG....",
    "...........gg....ggg....",
    "..................B.....",
    "..................b.....",
    "..................B.....",
    "..................b.....",
    "..................B.....",
    "..................b.....",
    "..................B.....",
    "........................",
    "........................",
])
RIGHT_A = stack(RIGHT_A_BODY, RIGHT_A_ARM)
# right B (Jaha r0 f3): the stride, 1 px lower, the feet apart
RIGHT_B_BODY = drop(RIGHT_A_BODY, 18, [
    "........Gg..Gg..........",
    ".......Gg...Gg..........",
    "......Gg.....Gg.........",
    ".....GGg.....GGg........",
], 19)
RIGHT_B = stack(RIGHT_B_BODY, G.shift(RIGHT_A_ARM, 0, 1))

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
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "npc-sprigg-map.png"))
    print("wrote", os.path.join(OUT, "npc-sprigg-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
