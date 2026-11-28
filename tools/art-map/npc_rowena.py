"""Lady Rowena's 24x24 map sprite, townsfolk pass (pass 2; pass 1 is commit 5d02c5c, its guest look 23fcb45): the
governor, keeper of Ishetar. A reskin of Shining Force II's Lemon, row 0 (the plate knight; D-103), drawn as keyed
grids to the map-sprite grammar, the face built the Lyra A way. Provenance: README.md ("Townsfolk run").

Pass 2 follows the user's own sprite of her (Art Assets/Monster Sprites/Rowena *.png): silver plate trimmed in gold
with a gold emblem on the breast, brown leather belts, a long white cape, long black locs, pointed ears, and a wooden
staff in leaf. Pass 1's purple tabard and cape and her sheathed sword were the PM's inventions.

    python3 -I npc_rowena.py            # writes out/npc-rowena-map.png (SF2 order)
    python3 -I npc_rowena.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")

# 13 colours per frame, ink included (the palette also keeps pass 3's amber). The plate runs three greys, as SF2's grey-white family does; the cape is its own warm
# white so it parts from the plate, folded in the plate's mid grey. Shared tones: the skin's shade is also the
# leather's dark and the staff's wood; the leather's light is the staff lit; the gold is the emblem, the trim and the
# buckle. The locs are a near-black brown with a lit strand tone, so her head reads apart from the ink at 1x.
PAL = {
    "#": 0x000000,
    "S": 0xB87C50,  # skin, deep brown
    "s": 0x6C4024,  # skin shade; leather dark; the staff's wood
    "H": 0x4C3C38,  # locs, lit strands
    "h": 0x1E1410,  # locs
    "A": 0xE4E8F0,  # plate, light (the highlight)
    "a": 0x9098AC,  # plate; the cape's folds
    "g": 0x50546C,  # plate, dark
    "C": 0xF4F0E0,  # the white cape
    "L": 0x9C6434,  # leather: belts and tassets, the staff lit
    "Y": 0xF0C048,  # gold: the emblem on her breast, trim, buckle
    "G": 0x58B040,  # the staff's leaves
    "E": 0xE8A030,  # her eyes in pass 3, amber (kept so that pass can be rebuilt)
    "V": 0xC4A4EC,  # her eyes, lilac (pass 4): a soft light violet against her deep brown skin
}
# Her guest look (art id `rowena-guest`, Chapter 5's palace garden): the same pixels, the locs a deep navy with a
# blue sheen and her skin a step lighter, as the first guest pass did. Kept so present_npc.py's entry still builds.
GUEST_PAL = dict(PAL, h=0x2A3A6C, H=0x5C74B4, S=0xC08A5A, s=0x7C4A30)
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


# ---------------------------------------------------------------- down A (base: Lemon r0 f6, the low frame)
# Long black locs falling either side of her face and over her shoulders; pointed ears out at eye level; soft eyes
# on deep brown skin (the user, after pass 2: "softer more visible eyes"): each a warm dark iris two pixels tall with
# a light catch at its outer corner, brows in the skin's shade instead of ink; silver pauldrons and breastplate with a gold emblem; brown belt and tassets; plate
# greaves; the white cape showing behind her legs; the wooden staff in leaf in her left hand (the viewer's right),
# where Lemon held a sword and shield. The right foot steps.
DOWN_A = G.parse("""
00 ........................
01 ..........hhhh..........
02 .........hHhHhh.........
03 ........hHhHhHhh........
04 ........hHhHhHhH........
05 .......hHhSSSSShH.......
06 .....SShHhssSsshHSS.....
07 ......shH#AsSsA#Hs......
08 .......hH#SsSsS#H.......
09 .......hHh#sSs#hHh......
10 ....gaAAah#aAa#haAAag...
11 ....aAAAahAAYaahaAAag...
12 ....gaAagHAYYYaHgaAag...
13 .....aAa#haAYagh#aAa....
14 .....gag#aAaaaag#gag....
15 .....sSs#LLLYLLL#sSs....
16 ......CC#LsLsLsL#CC.....
17 ......Ca#aAa#aAa#aC.....
18 ......CC#aAa#aAa#CC.....
19 .......a#gaA#aAg#a......
20 .........#ga#ag#........
21 .........#gg#gga#.......
22 .............ggg........
23 ........................
""")
STAFF_DOWN = [
    "....................G...",
    "...................GgG..",
    "..................GGLGG.",
    "...................GLG..",
    "....................L...",
    "....................s...",
    "....................L...",
    "....................s...",
    "....................s...",
    "....................L...",
    "....................s...",
    "....................s...",
    "....................L...",
    "....................s...",
    "...................sSs..",
    "....................s...",
    "....................L...",
    "....................s...",
    "....................s...",
    "....................L...",
    "....................s...",
] + [E] * 3
STAFF_DOWN = [E] + [r.replace("g", "G") for r in STAFF_DOWN][:23]  # leaves from row 1, clear of the frame's top
DOWN_RAW = DOWN_A
DOWN_A = stack(DOWN_RAW, STAFF_DOWN)
# down B (Lemon r0 f7): 1 px higher, the left foot steps
DOWN_B = stack(lift(DOWN_RAW, 18, [
    ".......a#gaA#aAg#a......",
    ".........#ag#ga#........",
    "........#agg#gg#........",
    "........#ggg............",
], 18), G.shift(STAFF_DOWN, 0, -1))

# up A (base: Lemon r0 f0): from behind, the locs down her back over the white cape, the ears' tips, the pauldrons,
# the cape to her calves, the staff in her left hand (the viewer's left).
UP_A = G.parse("""
00 ........................
01 ..........hhhh..........
02 .........hHhHhh.........
03 ........hHhHhHhh........
04 ........hHhHhHhH........
05 .......hHhHhHhHhH.......
06 .....SShHhHhHhHhHSS.....
07 ......shHhHhHhHhHs......
08 .......hHhHhHhHhH.......
09 .......hHhHhHhHhH.......
10 ....gaAAhHhHhHhHhAAag...
11 ....aAAAhHhHhHhHhAAAa...
12 ....gaAahHhHhHhHhaAag...
13 .....aAaChHhHhHhCaAa....
14 .....gagCChHhHhCCgag....
15 .....sSsCCChhhCCCsSs....
16 ......CCCaCCCCCaCCC.....
17 ......CaCCCaCCCaCaC.....
18 ......CCaCCCaCCCaCC.....
19 .......aCCaCCCaCCa......
20 .........#ga#ag#........
21 .........#gg#gga#.......
22 .............ggg........
23 ........................
""")
STAFF_UP = [G.mirror([r])[0] for r in STAFF_DOWN]
UP_RAW = UP_A
UP_A = stack(UP_RAW, STAFF_UP)
UP_B = stack(lift(UP_RAW, 18, [
    ".......aCCaCCCaCCa......",
    ".........#ag#ga#........",
    "........#agg#gg#........",
    "........#ggg............",
], 18), G.shift(STAFF_UP, 0, -1))

# right A (base: Lemon r0 f2): the stride, low. Profile: the locs falling down her back, the ear's point out behind
# them, the face turned right (Lyra A's profile: one ink eye, the nose on the front edge); the pauldron and
# breastplate; the belt and tassets; the white cape streaming behind her legs; the near arm reaching forward to the
# staff, held upright in front of her. The feet stride, toes forward.
RIGHT_A_BODY = G.parse("""
00 ........................
01 ..........hhhh..........
02 .........hHhHhh.........
03 ........hhHhHhhh........
04 ......SshHhHhhhhh.......
05 .......SshHhhh#ssS......
06 .......hHhHhh#SsAS......
07 ......hHhHhh#SSsSS......
08 ......hHhHhh#sSSs.......
09 ......hHhHhhh#ss........
10 .....hHhhaAAAaAA........
11 .....hCCgaAAYYAa........
12 ....hCCCgaAYYYAa........
13 ....CCCCgaAaYAa.........
14 ....CaCCgaaaaag.........
15 ....CCaCLLLLYLL.........
16 ....CaCCLsLsLsL.........
17 ...CCaCCCaAa.aAa........
18 ...CaCCCCaAa..aAa.......
19 ...CCCaCCgaA..gaA.......
20 ......aCCgaA...gaA......
21 .........gga...gga......
22 .........gggg..gggg.....
23 ........................
""")
RIGHT_A_ARM = [E] * 10 + [
    ".........aAAa...........",
    ".........gAAa...........",
    "..........aAg...........",
    "..........gaAa..........",
    ".............gaAag......",
] + [E] * 9
STAFF_SIDE = [r[1:] + "." for r in STAFF_DOWN]  # the same staff, a column nearer: the shaft on x 19
RIGHT_A = stack(RIGHT_A_BODY, STAFF_SIDE, RIGHT_A_ARM)
# right B (Lemon r0 f3): the pass, 1 px higher, the feet together under her
RIGHT_B_BODY = lift(RIGHT_A_BODY, 16, [
    "...CCaCCCaAaaAa.........",
    "...CaCCCCaAaaAa.........",
    "...CCCaCCgaAgaA.........",
    "......aCCgaAgaA.........",
    ".........gaAgaA.........",
    ".........ggagga.........",
    ".........gggggggg.......",
], 16)
RIGHT_B = stack(RIGHT_B_BODY, G.shift(STAFF_SIDE, 0, -1), G.shift(RIGHT_A_ARM, 0, -1))

FRAMES = {}
STACKED = {"up_a": UP_A, "up_b": UP_B, "down_a": DOWN_A, "down_b": DOWN_B, "right_a": RIGHT_A, "right_b": RIGHT_B}


def strands(rows):
    """The locs as hanging ropes: a locs pixel takes the lit tone on every third column, broken at varied heights, with
    a few dabs between, and the dark elsewhere; so the hair runs in dark locs with a sheen, not a striped dome (and
    not the checker that read as mail at 1x)."""
    out = []
    for y, r in enumerate(rows):
        out.append("".join(
            ("H" if (x % 3 == 1 and (y + 2 * x) % 5 != 0) or (x % 3 == 2 and (y * 3 + x) % 7 == 0) else "h")
            if c in "hH" else c for x, c in enumerate(r)))
    return out


# Her eyes, by pass. "catch" is pass 2 (a warm dark iris with a white catch; the user: "awkwardly white"). "amber"
# is pass 3, the user's ask for an iris "that popped off her darker skin": each eye three amber pixels round a single
# dark pupil, the pupil toward her nose (front) or her brow (side). Edits on the A frames; the B frames are lifted
# 1 px, so they take the same edits a row higher; the left frames mirror the right. "lilac" is pass 4 (the user:
# "let's try like a lilac maybe"), the same construction in a soft light violet.
EYES = {
    "catch": ({}, {}),
    "amber": ({(10, 7): "E", (11, 7): "s", (11, 8): "E", (14, 7): "E", (13, 7): "s", (13, 8): "E"},
              {(15, 6): "s", (16, 6): "E", (15, 7): "E"}),
}
EYES["lilac"] = tuple({xy: ("V" if c == "E" else c) for xy, c in d.items()} for d in EYES["amber"])


def build(eyes="lilac"):
    out = {k: G.shadow(G.outline(G.norm(v)), SHADOW) for k, v in FRAMES.items()}
    out.update({k: G.shadow(v, SHADOW) for k, v in STACKED.items()})
    out = {k: strands(v) for k, v in out.items()}
    # what the high frames lift into row 0 closes in ink there, as the outline would above it
    out = {k: ["".join("#" if c not in ".#" else c for c in v[0])] + v[1:] for k, v in out.items()}
    front, side = EYES[eyes]
    for k, edits, dy in (("down_a", front, 0), ("down_b", front, -1), ("right_a", side, 0), ("right_b", side, -1)):
        g = [list(r) for r in out[k]]
        for (x, y), c in edits.items():
            g[y + dy][x] = c
        out[k] = ["".join(r) for r in g]
    out["left_a"] = G.mirror(out["right_a"]); out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        for k in sys.argv[1:]:
            print(G.ascii(fr[k], k))
        sys.exit()
    os.makedirs(OUT, exist_ok=True)
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "npc-rowena-map.png"))
    print("wrote", os.path.join(OUT, "npc-rowena-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
