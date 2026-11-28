"""Father Assam's 24x24 map sprite, pass 1 (Chapters 5-6): the priest of the Dawnfather, the Duchess's healer of the
Sun, "bitter, and angrier than he should be". A reskin of Shining Force II's Kazin, row 2 (the robed mage; D-103),
drawn as keyed grids to the map-sprite grammar. The robe's light is `mon_kit.light()`. Provenance: README.md.

Chapter 6's boss form (`father-assam`) is the same body with horns through the hood and the robe gone to devil's red:
`build_devil()` with `DEVIL_PAL` (presented by present_npc.py as `father-assam`).

    python3 -I npc_assam.py              # writes out/npc-assam-map.png and out/mon-father-assam-map.png
    python3 -I npc_assam.py down_a       # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 10 colours, ink included, after the game's placeholder for him (a saffron robe, white trim) and the dialogue's grey
# hair. Shared tones: the skin's shade is the robe's deepest fold and the coal in the censer; white is the hood's
# lining and the cuffs; gold is the sun at his breast, the rope belt and the censer.
PAL = {
    "#": 0x000000,
    "S": 0xE8B890,  # skin
    "s": 0xA86848,  # skin shade; the coal
    "d": 0xC0C0C0,  # grey hair and beard
    "D": 0x787878,  # grey, shade
    "R": 0xC87020,  # the robe and hood, saffron
    "Q": 0xF0A838,  # saffron, lit
    "r": 0x804010,  # saffron, shade
    "W": 0xF8F8F0,  # the hood's lining, the cuffs (the highlight)
    "Y": 0xF8D050,  # gold: the sun, the belt, the censer
}
# The boss form: the same keys, the saffron burned to devil's red, the skin gone ashen, the grey hair to horn, and
# the eyes (keyed 'E', ink in the priest) burning yellow. 11 colours.
DEVIL_PAL = dict(PAL, R=0xB02818, Q=0xF06030, r=0x581008, S=0xC89878, s=0x784838, W=0xF8D8A0, E=0xF8F060,
                 h=0x382018, H=0x887058)
ORDER = K.ORDER
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}
MATS = [("R", "Q", "r")]

# ---------------------------------------------------------------- down A (base: Kazin r2 f6, the low frame)
# A raised saffron hood with a white rim over the brow and deep shade inside, grey hair at the temples, heavy brows over 1x2 eyes, a short grey beard with
# a hard mouth line in it; the hood's lining runs down to a gold sun clasp at the breast and on in a white V; white
# cuffs, a gold rope belt, the robe straight to the ground in folds. The censer swings on its chain from his right
# hand, the viewer's left, where Kazin carries nothing (Kazin's staff on the other side is gone).
BODY = sym(1,
    ".............",
    "..........RRR",
    ".........RRRR",
    "........RRRRR",
    "........RWWWW",
    ".......Rrd##S",
    ".......Rr#S#S",
    ".......RrdS#s",
    ".......Rrdd##",
    ".....RRRRW#dd",
    ".....RRRRRWYY",
    ".....RR#RRRWY",
    ".....RR#RRRRW",
    ".....WW#RRRRR",
    ".....SS#RRRRR",
    ".....s.YYYYYY",
)
BODY = touch(BODY, {(5, 15): ".", (6, 15): ".", (5, 16): ".", (12, 12): "Y", (11, 12): "W", (13, 12): "W"})
FRONT = K.legs(BODY, 17, [
    ".......RRR#RRR#RRR......",
    "......RRRR#RRR#RRRR.....",
    ".....RRRR#RRRRR#RRRR....",
    "....RRRRR#RRRRR#RRRRR...",
    ".........ss.............",
])
CENSER = rows(15,
    ".....SS.................",
    ".....s..................",
    ".....Y..................",
    "....YYY.................",
    "....YsY.................",
    ".....Y..................")
FRONT_B = K.legs(FRONT, 19, [
    "....RRRRR#RRRRR#RRRRR...",
    ".............ss.........",
], dy=-1)
# the B frame: the censer swings a column out on its chain as he steps
CENSER_B = rows(14,
    ".....SS.................",
    ".....s..................",
    "....Y...................",
    "...YYY..................",
    "...YsY..................",
    "....Y...................")
DOWN_A = K.light(stack(FRONT, CENSER), MATS)
DOWN_B = K.light(stack(FRONT_B, CENSER_B), MATS)

# ---------------------------------------------------------------- up A (base: Kazin r2 f0)
# From behind: the hood falls to a point between the shoulder blades, its white lining showing at the edge; the
# robe's back, the gold belt, the cuffs, the free hand, the censer on the viewer's right.
BBODY = sym(1,
    ".............",
    "..........RRR",
    ".........RRRR",
    "........RRRRR",
    "........RRRRR",
    "........RRRRR",
    "........RRRRR",
    "........RRRRR",
    "........RRRRR",
    ".....RRRRRRRR",
    ".....RRRWRRRR",
    ".....RR#RWRRR",
    ".....RR#RRWRR",
    ".....WW#RRRWR",
    ".....SS#RRRRR",
    ".....s.YYYYYY",
)
BBODY = touch(BBODY, {(18, 15): ".", (17, 15): ".", (18, 16): ".", (12, 14): "#"})
BACK = K.legs(BBODY, 17, [
    ".......RRR#RRR#RRR......",
    "......RRRR#RRR#RRRR.....",
    ".....RRRR#RRRRR#RRRR....",
    "....RRRRR#RRRRR#RRRRR...",
    "........................",
])
BACK = K.streaks(BACK, "R", [12], 17, 21)
BCENSER = G.mirror(CENSER)
BACK_B = K.legs(BACK, 19, [
    "....RRRRR#RRRRR#RRRRR...",
    "........................",
], dy=-1)
UP_A = K.light(stack(BACK, BCENSER), MATS)
UP_B = K.light(stack(BACK_B, G.mirror(CENSER_B)), MATS)

# ---------------------------------------------------------------- right A (base: Kazin r2 f2, the stride, low)
# Profile: the hood's fall behind his head, its white rim over the brow, a grey temple, the heavy brow, one eye, the
# nose, the grey beard jutting at the chin; the robe, the belt; the near arm is its own layer, holding the censer
# out in front of him on its chain.
SIDE = rows(1,
    "........................",
    "........RRRR............",
    ".......RRRRRR...........",
    ".......RRRRRRW..........",
    ".......RRRW##S..........",
    ".......RRW#d#S#S........",
    ".......RRWd#sS#SS.......",
    ".......RRWddd#d.........",
    ".......RRRWddd..........",
    ".......RRRRRRRR.........",
    ".......RRRRRRRR.........",
    ".......RRRRRRRR.........",
    ".......RRRRRRRR.........",
    ".......RRRRRRRR.........",
    ".......RRRRRRRR.........",
    ".......YYYYYYYY.........",
    ".......RRR#RRRRR........",
    "......RRR#RRRRRR........",
    "......RRR#RRRRRR........",
    ".....RRRR#RRRRRRR.......",
    "...............ss.......")
ARM = rows(11,
    ".........RRR............",
    ".........RRRR...........",
    "..........RRRRRW........")
SCENSER = rows(13,
    "................SS......",
    ".................s......",
    ".................Y......",
    "................YYY.....",
    "................YsY.....",
    ".................Y......")
SIDE_B = K.legs(SIDE, 17, [
    ".......RRR#RRRRR........",
    ".......RRR#RRRRR........",
    "......RRRR#RRRRR........",
    "......RRRR#RRRRRR.......",
    "............ss..........",
], dy=-1)
RIGHT_A = K.light(stack(SIDE, ARM, SCENSER), MATS)
RIGHT_B = K.light(stack(SIDE_B, G.shift(ARM, 0, -1), G.shift(SCENSER, 1, -1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


# ---------------------------------------------------------------- the boss form (art id father-assam)
# "Horns push through his hood. His shadow stands up without him." Each frame gains two horns through the hood
# (their own layers, dark horn with a lit ridge, out and up from the hood's sides; in profile one curls forward over the brow), the eyes burn ('E'), and the palette turns.
HORNS = {
    "down": rows(2,
        "......H...........H.....",
        "......hH.........Hh.....",
        ".......hH.......Hh......"),
    "up": rows(2,
        "......H...........H.....",
        "......hH.........Hh.....",
        ".......hH.......Hh......"),
    "right": rows(2,
        ".............H..........",
        "............Hh.........."),
}
EYES = {"down": [(11, 7), (13, 7)], "right": [(14, 6)]}


def build_devil():
    base = build()
    out = {}
    for k in ("up_a", "up_b", "right_a", "right_b", "down_a", "down_b"):
        view = k.split("_")[0]
        dy = -1 if k.endswith("_b") else 0
        f = base[k]
        eyes = [(x, y + dy) for x, y in EYES.get(view, [])]
        f = touch(f, {p: "E" for p in eyes})
        horns = G.outline(G.shift(HORNS[view], 0, dy)) if dy else G.outline(HORNS[view])
        out[k] = G.paste(f, horns)
    out["left_a"] = G.mirror(out["right_a"])
    out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        dv = build_devil()
        for k in sys.argv[1:]:
            print(G.ascii(dv[k[6:]] if k.startswith("devil:") else fr[k], k))
        sys.exit()
    os.makedirs(K.OUT, exist_ok=True)
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "npc-assam-map.png"))
    dv = build_devil()
    G.strip([dv[k] for k in ORDER], DEVIL_PAL).save(os.path.join(K.OUT, "mon-father-assam-map.png"))
    print("wrote", os.path.join(K.OUT, "npc-assam-map.png"), "and mon-father-assam-map.png")
