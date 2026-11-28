"""Azrael's 24x24 map sprite, pass 1: a reskin of Shining Force II's Bowie (D-103), drawn as keyed grids to
the map-sprite grammar (planning/design/map-sprite-grammar.md), faces built the Lyra A way. Provenance:
README.md. No wings: this is his look before level 6.

    python3 -I azrael.py            # writes out/azrael-map.png and out/azrael-winged-map.png (SF2 order)
    python3 -I azrael.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")

# 12 colours, ink included. Shared tones: the blade's cyan is also the hair's light; the armour's light
# slate is also the blade's edge glow; the belt brown is also the boots.
PAL = {
    "#": 0x000000,  # ink
    "h": 0x1830A0,  # hair shadow
    "H": 0x2858D8,  # hair, bright blue
    "G": 0x50B8F0,  # hair light, the psychic blade
    "j": 0xC8F4FC,  # the blade's white-hot core
    "S": 0xF8E0D0,  # pale skin
    "s": 0xD0A898,  # skin shade
    "e": 0xE02030,  # red eyes
    "A": 0x343C4C,  # dark armour, the cloak
    "b": 0x586078,  # armour mid
    "B": 0x9098B0,  # armour light
    "L": 0x784828,  # belt, boots
    "Y": 0xE8B830,  # the gold buckle
}
ORDER = ["up_a", "up_b", "right_a", "right_b", "left_a", "left_b", "down_a", "down_b"]
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}  # centred on column 12, like the base


def finish(rows):
    return G.shadow(G.outline(rows), SHADOW)


# ---------------------------------------------------------------- down A (base: Bowie r0 f6, the low frame)
DOWN_A = G.parse("""
00 ........................
01 ........H..H..h.........
02 .......HG.HGH.Hh........
03 ......hHGHHGHHHHh.......
04 .......HGHHHHHHHhh......
05 ......hHHH#HH#HHh.......
06 .....hHHhH#HH#hHhh......
07 ........hH##S##Hh.......
08 ........h#seSes#h.......
09 .........#S#S#S#........
10 ........AA#sSs#AA.......
11 ......AbA#bBBBb#AbA.....
12 ......AA#BBbbbbA#AA.....
13 ......AA#########AA.....
14 ......AA#BbBbbbA#AA.....
15 ......AA#########AA.....
16 ......Ss#LLLYLLL#sS.....
17 .....j.A#bBb#bbb#A......
18 ....jG.A#bBb#bbb#A......
19 ...GG...#bb#.#bb#.......
20 ..G.....#LL#.#LL#.......
21 ........#LLL.#LL#.......
22 ........LLLL............
23 ........................
""")

# down B (base: Bowie r0 f7): 1 px higher, the other foot forward; the spike tips that would touch the
# top edge are trimmed (a small bounce in the hair)
DOWN_B = G.paste(["." * 24] + G.shift(G.norm(DOWN_A), 0, -1)[1:], [
    "_A#bBb#bbb#A_",
    "__#bb#_#bb#__",
    "__#LL#_#LL#__",
    "__#LL#_#LLL__",
    "______LLLL___",
], 6, 18)

# ---------------------------------------------------------------- up A / up B (base: Bowie r0 f0, f1)
# From behind: the spikes, the hood bunched at the nape, the cloak over the back, the blade low on the right.
UP_A = G.parse("""
00 ........................
01 ........h..H..H.........
02 .......hH.HGH.HG........
03 ......hHHHHGHHGHH.......
04 .....hhHHHHHHHGHH.......
05 ......hHHHHHHHHGHh......
06 .....hhHhHHHHHHHHh......
07 .......hHHhHHhHHh.......
08 ........hH#hH#Hh........
09 ........AA#AA#AA........
10 .......AbbA#bbA#A.......
11 ......Abb#AAb#AA#A......
12 ......Ab#AbA#AbA#A......
13 ......Ab#Ab#AAb#AA......
14 ......A#Ab#AAbA#AA......
15 ......A#Ab#AbA#AAA......
16 ......SA#AbA#AA#sS......
17 ......sA#AbA#AA#A..j....
18 .......A#AA#AA#AA..Gj...
19 .......#AA#AA#A#.....GG.
20 ........#LL#.#LL#.....G.
21 ........#LL#.#LLL.......
22 ........LLLL............
23 ........................
""")
UP_B = G.paste(G.shift(G.norm(UP_A[:21] + ["." * 24] * 3), 0, 1), [
    "_#AA#AA#A#_",
    "__#LL#_#LL#",
    "__#LLL_#LL#",
    "______LLLL_",
], 6, 19)

# ---------------------------------------------------------------- right B (base: Bowie r0 f3): the passing frame, high
# The spikes sweep back; one red eye over its ink lid; the cloak hangs behind; the blade angles down in front.
RIGHT_B = G.parse("""
00 ........................
01 ......H..H..H...........
02 .....HG.HGHHGH..........
03 ....hHHGHHGHHHH.........
04 .....hHHHHHHHHHh........
05 ....hHHHHHHH#HHH........
06 .....hHhHHH#Ss#H........
07 .......hHH#Se#SS........
08 .......hhH#S#SSs........
09 ........hh#ss##.........
10 .........AA#AbB.........
11 ........AAAbBBbA........
12 .......AAA#BbbbA........
13 .......AAA######........
14 .......AAA#BbBA#........
15 .......AAAA####Ss.......
16 .......AAAA#LYLsS.......
17 ........AAA#bBb#j.......
18 ........AA#bBb#..jG.....
19 .........#bb#bb#...GG...
20 .........#LL#LL#....G...
21 .........#LLLLL#........
22 .........LLLLLL.........
23 ........................
""")
# right A (base: Bowie r0 f2): the stride, 1 px lower
RIGHT_A = G.paste(G.shift(G.norm(RIGHT_B[:21] + ["." * 24] * 3), 0, 1), [
    "____AA#bB#bBb#",
    "____#bb#__#bb#",
    "___#LL#____#LL#",
    "__LLL#______#LLLL",
], 4, 19)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    out = {k: finish(G.norm(v)) for k, v in FRAMES.items()}
    out["left_a"] = G.mirror(out["right_a"])
    out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


# ================================================================ winged set: Wings of Dawn (from level 6)
# The approved wingless frames, untouched, with wings behind them. The wings' poses follow Shining Force II's
# Luke, the winged birdman (luke.png, row 0): his walk is a flap, wings raised in each pair's A frame (f0, f2, f6)
# and swept down and out in its B frame (f1, f3, f7). Azrael's B frames already ride 1 px higher, which is
# what a downstroke would do. Glowing pale-cyan feathers in the shared tones (j pale core, G cyan, H the hair's
# blue for the feather shadow), a serrated feather edge, ink between the feathers. Wings and body are outlined
# separately and stacked, so a line of ink always parts them (the SF2 rule).
# Left wing only, rows -> (x, keys); the front and back views mirror it around column 12.
# broad fans like Luke's: a serrated outer edge (a notch every third row = a feather tip), ink between the
# feather rows, the leading edge lit
FAN_UP = {1: (2, "j"), 2: (1, "jjG"), 3: (1, "jGGH"), 4: (2, "jG#H"), 5: (1, "jjGGH"), 6: (1, "jGGGHH"),
          7: (2, "jG#HH"), 8: (1, "jjGGGH"), 9: (1, "jGGGHHH"), 10: (2, "jG#HHH"), 11: (3, "jGGHHH"),
          12: (5, "GGHH"), 13: (7, "HH")}
FAN_DOWN = {10: (5, "jjGH"), 11: (3, "jjGGHH"), 12: (2, "jGGG#HH"), 13: (1, "jGG#GHH"), 14: (1, "jG#GGH"),
            15: (1, "jG#GH"), 16: (1, "G#GH"), 17: (2, "#GH"), 18: (2, "GH")}


def shifted(fan, dx):
    return {y: (x + dx, k) for y, (x, k) in fan.items()}


WING_UP, WING_DOWN = shifted(FAN_UP, 1), shifted(FAN_DOWN, 1)   # front and back: mirrored, so kept off the edge
SIDE_UP, SIDE_DOWN = FAN_UP, FAN_DOWN                           # side: the near wing only


def wings(left, dy=0, mirror_c=12):
    g = [["."] * G.N for _ in range(G.N)]
    for y, (x0, keys) in left.items():
        for i, ch in enumerate(keys):
            x = x0 + i
            g[y + dy][x] = ch
            if mirror_c is not None:
                g[y + dy][2 * mirror_c - x] = ch
    return ["".join(r) for r in g]


WINGS = {  # frame -> wing layer, by Luke's frame (A raised, B down)
    "up_a": wings(WING_UP, 0), "up_b": wings(WING_DOWN, 0),
    "right_a": wings(SIDE_UP, 1, None), "right_b": wings(SIDE_DOWN, 0, None),
    "down_a": wings(WING_UP, 0), "down_b": wings(WING_DOWN, -1),
}


# The up view (the user's fix): we see his back, so the wings sprout from his shoulder blades and lie IN FRONT
# of the cloak and the sides of his hair, roots on the upper back either side of the spine, as Luke's up frames
# attach at the back. Left wing, mirrored around column 12; drawn over the body.
BACK_UP = {1: (2, "j"), 2: (2, "jG"), 3: (2, "jGH"), 4: (3, "jGH"), 5: (2, "jjGH"), 6: (3, "jGGH"),
           7: (4, "jjGH"), 8: (5, "jGGH"), 9: (6, "jjGH"), 10: (7, "jGGH"), 11: (8, "jGHH"), 12: (9, "GH")}
BACK_DOWN = {11: (9, "jG"), 12: (7, "jjGH"), 13: (5, "jjGGH"), 14: (4, "jGG#H"), 15: (3, "jG#GH"),
             16: (2, "jG#H"), 17: (2, "G#H"), 18: (3, "GH"), 19: (3, "H")}
WINGS["up_a"] = wings(BACK_UP, 0)
WINGS["up_b"] = wings(BACK_DOWN, 1)
WINGS_OVER = {"up_a", "up_b"}  # the back view: the wings lie over the body


def build_winged():
    out = {}
    for k, body in FRAMES.items():
        layer, fig = G.outline(WINGS[k]), G.outline(G.norm(body))
        out[k] = G.shadow(G.paste(fig, layer) if k in WINGS_OVER else G.paste(layer, fig), SHADOW)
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
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "azrael-map.png"))
    print("wrote", os.path.join(OUT, "azrael-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
    wf = build_winged()
    G.strip([wf[k] for k in ORDER], PAL).save(os.path.join(OUT, "azrael-winged-map.png"))
    print("wrote", os.path.join(OUT, "azrael-winged-map.png"), "(Wings of Dawn)")
