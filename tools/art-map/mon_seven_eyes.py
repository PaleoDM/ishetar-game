"""The Seven Eyes cultists' 24x24 map sprites, pass 1 (Chapter 6, B11 `mushin-majilis`): "a grey figure with seven
pale eyes stitched on its hood". One hooded body, a reskin of Shining Force II's Slade, row 1 (the hooded ninja;
D-103), with three weapons and three palettes:

  seven-eyes-assassin   grey, two crescent moon-knives held low       (`build_assassin()`, `PAL_ASSASSIN`)
  seven-eyes-crossbow   teal-grey, a crossbow and a quiver of bolts   (`build_marksman()`, `PAL_MARKSMAN`)
  seven-eyes-hexer      indigo, a long robe and an eclipse staff      (`build_hexer()`, `PAL_HEXER`)

Drawn as keyed grids to the map-sprite grammar, on `mon_kit.py`'s layers and light. Provenance: README.md.

    python3 -I mon_seven_eyes.py                    # writes out/mon-seven-eyes-<kind>-map.png for all three
    python3 -I mon_seven_eyes.py hexer down_a       # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym  # noqa: E402
G = K.G

ORDER = K.ORDER
# The shared keys: C cloak (c lit, K shade, by mon_kit.light), k the dark under-tunic, trousers and the hood's
# shadowed eye band, E the seven pale eyes (also the blades' edge and the eclipse's corona: the highlight),
# S/s skin, L leather (belt, boots, wraps, the crossbow's stock), A the cell's accent (sash, buckle, fletching),
# M steel. 11 colours, ink included.
BASE_PAL = {"#": 0x000000, "E": 0xF0ECE0, "S": 0xD8A888, "s": 0x905840, "L": 0x6C4C34, "M": 0xA8A8B4}
# Grey with a violet cast, after the game's placeholder for the assassin.
PAL_ASSASSIN = dict(BASE_PAL, C=0x88809C, c=0xBCB4D0, K=0x544C68, k=0x2C2638, A=0x8C5CB0)
# Teal-grey, after the placeholder for the marksman.
PAL_MARKSMAN = dict(BASE_PAL, C=0x6C9098, c=0xA4C8D0, K=0x3C5C68, k=0x1C3038, A=0xC89838)
# Indigo, after the placeholder for the hexer; the accent is a pale violet.
PAL_HEXER = dict(BASE_PAL, C=0x5C50A8, c=0x9488E0, K=0x342C70, k=0x1C1440, A=0xC8B0F8)
MATS = [("C", "c", "K")]
SHADOW = {21: (5, 19), 22: (5, 19), 23: (6, 18)}


# ---------------------------------------------------------------- down (base: Slade r1 f6 high, f7 low)
# The hood comes to a soft point; a dark band across its brow carries the seven pale eyes (four over three);
# the opening is shadow, with the chin lit at its foot. A short mantle over the shoulders, a dark tunic, a
# leather belt with the cell's buckle. The arms are their own layer.
HEAD_F = sym(1,
    "...........CC",
    ".........CCCC",
    "........CCCCC",
    "........CC###",
    "........C#s#s",
    "........C#s#S",
    "........CC#sS",
    "......CC#####",
    ".....CCCCCCCC",
    ".....CCCCCCCC",
    "......C#CCCCC",
    "......#kC#CCC",
    "......#kkk#CC",
    "......#LLLLLA",
    "......#kkkk#k",
    ".......kkkk#k",
)
EYES_F = [(12, 2), (10, 3), (14, 3), (8, 4), (16, 4), (8, 6), (16, 6)]
HEAD_F = K.touch(HEAD_F, {p: "E" for p in EYES_F})
CROUCH_A = [
    "........kk....kk........",
    ".......kk......kk.......",
    ".......LL......LL.......",
    "......LLL......LLL......",
    "......LLL...............",
]
CROUCH_B = [
    "........kk....kk........",
    ".......kk......kk.......",
    ".......LL......LL.......",
    "......LLL......LLL......",
    "...............LLL......",
]
ROBE = [
    "......CCCC#CkC#CCCC.....",
    "......CCC#CCkCC#CCC.....",
    ".....CCCC#CCkCC#CCCC....",
    ".....CCCC#CCkCC#CCCC....",
    ".....CCCCCCCkCCCCCCC....",
]
ROBE_B = [
    "......CCCC#CkC#CCCC.....",
    "......CCC#CCkCC#CCC.....",
    ".....CCCC#CCkCC#CCCC....",
    ".....CCCCCCCkCCCCCCC....",
    "........................",
]
ARMS_F = rows(10,
    ".....C.............C....",
    "....CC.............CC...",
    "....CC.............CC...",
    "....CC.............CC...",
    "....CC.............CC...",
    "....SS.............SS...")

def down(legs, legs_b):
    a = K.legs(HEAD_F, 17, legs)
    b = K.bob(K.legs(HEAD_F, 17, legs_b), 0, 17, 1)
    return a, b


# ---------------------------------------------------------------- up (base: Slade r1 f0 low, f1 high)
# From behind: the seven eyes are a rosette on the back of the hood (one in the middle, six round it), the
# cell's sigil; the mantle, the tunic's back, the belt.
HEAD_U = sym(1,
    "...........CC",
    ".........CCCC",
    "........CCCCC",
    "........CCCCC",
    "........CCCCC",
    "........CCCCC",
    "........CCCCC",
    "......C##CCCC",
    ".....CCCC##CC",
    ".....CCCCCC#C",
    "......C#CCCCC",
    "......#kC#CCC",
    "......#kkk#CC",
    "......#LLLLLL",
    "......#kkkk#k",
    ".......kkkk#k",
)
EYES_U = [(12, 5), (12, 3), (10, 4), (14, 4), (10, 6), (14, 6), (12, 7)]
HEAD_U = K.touch(HEAD_U, {p: "E" for p in EYES_U})
ARMS_U = ARMS_F


def up(legs, legs_b):
    a = K.bob(K.legs(HEAD_U, 17, legs), 0, 17, 1)
    b = K.legs(HEAD_U, 17, legs_b)
    return a, b


# ---------------------------------------------------------------- right (base: Slade r1 f2 stride, f3 pass)
# Profile: the hood's fall behind, the band of eyes along its side, the opening at the front with the chin and
# the nose tip lit at its edge; the mantle, the tunic, the belt; the near arm is its own layer.
HEAD_R = rows(1,
    ".........CCC............",
    "........CCCCCC..........",
    ".......CCCCCCCC.........",
    ".......CCCCCC###........",
    ".......CCCC#s#s.........",
    ".......CCCC#s#sS........",
    ".......CCCCC#sS.........",
    "......CC#####C#.........",
    "......CCCCCCCC..........",
    "......CCCCCCCC..........",
    ".......C#CCCCC..........",
    ".......#kkC#CC..........",
    ".......#kkkk#C..........",
    ".......#LLLLAL..........",
    ".......#kkkkkk..........",
    "........kkkkkk..........")
HEAD_R = K.touch(HEAD_R, {p: "E" for p in [(12, 2), (10, 3), (9, 5), (10, 7)]})
STRIDE = [
    "........kk..kk..........",
    ".......kk....kk.........",
    "......LL......LL........",
    ".....LL........LL.......",
    "....LLL........LLL......",
]
PASS = [
    ".........kkkk...........",
    ".........kkkk...........",
    ".........LLLL...........",
    ".........LLLLL..........",
    "........................",
]
ROBE_R = [
    ".......CCC#CCCCC........",
    ".......CCC#CCCCCC.......",
    "......CCCC#CCCCCC.......",
    "......CCC#CCCCCCCC......",
    ".....CCCC#CCCCCCCC......",
]
ROBE_R_B = [
    ".......CCC#CCCCC........",
    ".......CCC#CCCCC........",
    "......CCCC#CCCCC........",
    "......CCCC#CCCCCC.......",
    "......CCC#CCCCCCC.......",
]
ARM_R = rows(9,
    ".........CC.............",
    ".........CC.............",
    "..........CC............",
    "..........CCC...........",
    "...........CC...........",
    "...........SS...........")


def right(legs, legs_b):
    a = K.legs(HEAD_R, 17, legs)
    b = K.bob(K.legs(HEAD_R, 17, legs_b), 0, 17, -1)
    return a, b


# ---------------------------------------------------------------- the three weapons
def knives():
    """Two crescent moon-knives, one in each hand, the blades curving out and down: the assassin."""
    return {
        "down": rows(15, "...M...............M....", "..EM...............ME...", "..E.................E...", "..EM...............ME...", "...M...............M...."),
        "up": rows(15, "...M...............M....", "..EM...............ME...", "..E.................E...", "..EM...............ME...", "...M...............M...."),
        # in profile the near hand holds its knife forward and low, the far one shows behind the hip
        "right": rows(13, "............MEE.........", ".............M.E........", "...............E........", "..............E........."),
        "far": rows(13, "......M.................", ".....EM.................", "....E...................", "....E..................."),
    }


def crossbow():
    """The marksman's crossbow, a steel prod on a leather stock, held at the chest; a quiver on the back."""
    return {
        "down": rows(11, "....MMMMMMMMMMMMMMMMM...", "...M.......LLL.......M..", "..........SLLLS.........", "...........LLL..........", "............L..........."),
        "up": rows(4, "..................A.A...", "..................LLL...", "..................LLL...", ".................LLL....", ".................LLL....", "................LLL.....",
                   "................LLL....."),
        "up_bow": rows(12, "...MM..............MM..."),
        "right": rows(11, ".........MMMM...........", "..........SLLLLLLE......", "..........MMMM..........", ".........M..............", ),
    }


def eclipse_staff():
    """The hexer's staff: a dark wooden shaft topped by an eclipse, a black disc in a pale corona."""
    head = [".EEE.", "E###E", "E#k#E", "E###E", ".EEE."]
    return head


ARMS_MARKSMAN = rows(11,
    "....CCC..........CCC....",
    ".....CCC........CCC.....",
    "......CCC......CCC......")


def build_kind(kind):
    if kind == "hexer":
        da, db = down(ROBE, ROBE_B)
        ua, ub = up(ROBE, ROBE_B)
        ra, rb = right(ROBE_R, ROBE_R_B)
    else:
        da, db = down(CROUCH_A, CROUCH_B)
        ua, ub = up(CROUCH_B, CROUCH_A)
        ra, rb = right(STRIDE, PASS)
    fr = {}
    if kind == "assassin":
        kv = knives()
        fr["down_a"] = stack(da, ARMS_F, kv["down"])
        fr["down_b"] = stack(db, G.shift(ARMS_F, 0, 1), G.shift(kv["down"], 0, 1))
        fr["up_a"] = stack(ua, G.shift(ARMS_U, 0, 1), G.shift(kv["up"], 0, 1))
        fr["up_b"] = stack(ub, ARMS_U, kv["up"])
        fr["right_a"] = stack(kv["far"], ra, ARM_R, kv["right"])
        fr["right_b"] = stack(G.shift(kv["far"], 0, -1), rb, G.shift(ARM_R, 0, -1), G.shift(kv["right"], 0, -1))
    elif kind == "marksman":
        cb = crossbow()
        fr["down_a"] = stack(da, ARMS_MARKSMAN, cb["down"])
        fr["down_b"] = stack(db, G.shift(ARMS_MARKSMAN, 0, 1), G.shift(cb["down"], 0, 1))
        fr["up_a"] = stack(G.shift(cb["up_bow"], 0, 1), ua, G.shift(ARMS_U, 0, 1), G.shift(cb["up"], 0, 1))
        fr["up_b"] = stack(cb["up_bow"], ub, ARMS_U, cb["up"])
        fr["right_a"] = stack(ra, ARM_R, cb["right"])
        fr["right_b"] = stack(rb, G.shift(ARM_R, 0, -1), G.shift(cb["right"], 0, -1))
    else:
        head = eclipse_staff()

        def staff(x, top, bottom, dy=0):
            lay = [list(r) for r in rows(0, *([K.E] * 24))]
            for j, r in enumerate(head):
                for i, ch in enumerate(r):
                    if ch != "." and 0 <= top + j + dy < 24:
                        lay[top + j + dy][x - 2 + i] = ch
            for y in range(top + 5 + dy, bottom + dy):
                if 0 <= y < 24:
                    lay[y][x] = "L"
            return ["".join(r) for r in lay]
        fr["down_a"] = stack(da, ARMS_F, staff(20, 1, 21), rows(14, "...................SS..."))
        fr["down_b"] = stack(db, G.shift(ARMS_F, 0, 1), staff(20, 1, 22, 1), rows(15, "...................SS..."))
        fr["up_a"] = stack(staff(4, 1, 21, 1), ua, G.shift(ARMS_U, 0, 1), rows(15, "....SS.................."))
        fr["up_b"] = stack(staff(4, 1, 21), ub, ARMS_U, rows(14, "....SS.................."))
        fr["right_a"] = stack(ra, ARM_R, staff(15, 1, 21), rows(13, "..............SS........"))
        fr["right_b"] = stack(rb, G.shift(ARM_R, 0, -1), staff(15, 2, 20, -1), rows(12, "..............SS........"))
    fr = {k: K.light(v, MATS) for k, v in fr.items()}
    return K.finish(fr, SHADOW)


def build_assassin():
    return build_kind("assassin")


def build_marksman():
    return build_kind("marksman")


def build_hexer():
    return build_kind("hexer")


build = build_assassin
PAL = PAL_ASSASSIN
KINDS = {"assassin": (build_assassin, PAL_ASSASSIN), "crossbow": (build_marksman, PAL_MARKSMAN),
         "hexer": (build_hexer, PAL_HEXER)}

if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        b, _ = KINDS[{"marksman": "crossbow"}.get(a[0], a[0])]
        fr = b()
        for k in a[1:]:
            print(G.ascii(fr[k], k))
        sys.exit()
    os.makedirs(K.OUT, exist_ok=True)
    for kind, (b, pal) in KINDS.items():
        fr = b()
        p = os.path.join(K.OUT, "mon-seven-eyes-%s-map.png" % kind)
        G.strip([fr[k] for k in ORDER], pal).save(p)
        print("wrote", p)
