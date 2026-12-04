"""The wraith's attack-scene sprite (96x96), first draft (D-369; approved by default, D-379): the Helm-Faced Pool's
tank, summoned by the trickster spirits; Scratch and Expose Weakness. Drawn from its approved map sprite
(tools/art-map/mon_wraith.py): a dark, cloaked, hooded shape, a void in the hood with two cold eyes, clawed hands
spread wide, a tattered hem that never touches the ground; bigger and more solid than the other two spirits.
Shining Force II's reaper (enemies/reaper.png, battle frames 0 and 4) gives only the scale and the stance: standing
tall at idle, sweeping in low in the attack (the reaper's scythe is not drawn: the wraith's weapon is its claws).
Facing right, as SF2's enemies stand; the export mirrors it. Method: ch2_kit.py.

    python3 -I ch2_wraith.py                    # writes out/ch2-wraith-battle.png
    python3 -I ch2_wraith.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch2_kit as K  # noqa: E402
from ch2_kit import over, part, patch  # noqa: E402

# 9 colours, ink included, on the Mega Drive's 8 levels: the map sprite's dusk violet in four steps, the cold eyes'
# ice and white, the claws' pale grey in two.
PAL = {
    "#": 0x000000,
    "C": 0x8866AA,  # cloak, lit
    "m": 0x664488,  # cloak, the lit side's mid
    "c": 0x442266,  # cloak
    "k": 0x220044,  # cloak, shade; the hood's void
    "I": 0x88EEEE,  # the cold eyes' glow
    "X": 0xEEEEEE,  # the eyes' core; the claws' tips
    "B": 0xCCCCCC,  # claws, lit
    "b": 0x888888,  # claws
}
BASE_FRAMES = {"idle": (K.ENEMIES + "reaper", 0), "attack": (K.ENEMIES + "reaper", 4)}
CLOAK = ("C", "m", "c", "k")
NAME = "Wraith"
NOTE = [
    "D-369: the Helm-Faced Pool's tank; Scratch and Expose Weakness. From its approved map sprite: a dark hooded cloak in dusk violet, a void in the hood",
    "with two cold eyes, pale clawed hands spread wide, a tattered hem that never touches the ground. Idle: looming, the claws spread. Attack: it sweeps",
    "in low, the near claw raking at the heroes, the cloak streaming back, the eyes flaring.",
]


def mv(pts, o):
    return [(x + o[0], y + o[1]) for x, y in pts]


def cloth(pts, lit=(), mid=(), shade=(), folds=(), o=(0, 0)):
    """A piece of the cloak: flat in its base tone, lit, mid and shaded masses placed by hand, folds drawn by hand
    the SF2 way (an ink crease, the mid on its lit side, the shade on the other)."""
    g = part(mv(pts, o), "c", [("C", mv(p, o)) for p in lit] + [("m", mv(p, o)) for p in mid] +
             [("k", mv(p, o)) for p in shade])
    for ln in folds:
        K.polyline(g, mv([(x - 1, y) for x, y in ln], o), "m", where=("c", "C"))
        K.polyline(g, mv([(x + 1, y) for x, y in ln], o), "k", where=("c", "m"))
        K.polyline(g, mv(ln, o), "#", where=CLOAK)
    return g


# ================================================================ the hood
HOOD = [(44, 27), (47, 19), (52, 13), (58, 11), (63, 14), (67, 20), (69, 28), (68, 36), (63, 40), (50, 40), (45, 35)]
HOOD_LIT = [[(47, 19), (52, 13), (58, 11), (60, 13), (54, 16), (49, 22), (46, 28)]]
HOOD_SHADE = [[(44, 27), (46, 28), (48, 34), (51, 40), (45, 35)]]
VOID = [(52, 24), (57, 21), (63, 22), (67, 27), (66, 33), (61, 37), (55, 36), (51, 31)]
RIM = [[(52, 24), (57, 21), (63, 22), (67, 27)]]
EYES = """
IXI...IXI
.I.....I.
"""
EYES_BLAZE = """
.I.....I.
IXXI..IXXI
.IXI...IXI
..I.....I.
"""


def hood(o=(0, 0), eyes=EYES, eyes_at=(55, 27)):
    g = cloth(HOOD, HOOD_LIT, [], HOOD_SHADE, [[(50, 18), (47, 26)], [(63, 16), (66, 24)]], o)
    B.fill(g, B.poly_pts(mv(VOID, o)), "k")
    for ln in RIM:
        K.polyline(g, mv(ln, o), "C")
    patch(g, eyes_at[0] + o[0], eyes_at[1] + o[1], eyes)
    return g


# ================================================================ the cloak
# From the shoulders it flares to a hem torn into long tatters, which hang clear of the ground
ROBE = [(44, 38), (52, 37), (62, 38), (70, 42), (73, 52), (75, 64), (78, 76), (73, 74), (71, 81), (66, 76), (62, 83),
        (57, 77), (52, 84), (47, 77), (42, 82), (39, 75), (33, 79), (35, 68), (37, 56), (40, 46)]
ROBE_LIT = [[(44, 38), (52, 37), (62, 38), (68, 41), (58, 42), (48, 43), (42, 48)]]
ROBE_MID = [[(40, 46), (42, 48), (40, 60), (38, 72), (35, 68), (37, 56)]]
ROBE_SHADE = [[(70, 50), (73, 52), (75, 64), (78, 76), (73, 74), (72, 64)], [(52, 70), (57, 77), (52, 84), (47, 77)]]
ROBE_FOLDS = [[(48, 46), (46, 62), (43, 78)], [(55, 46), (55, 64), (52, 80)], [(62, 45), (64, 62), (66, 74)],
              [(68, 50), (71, 66), (72, 78)], [(42, 54), (39, 68), (37, 74)], [(51, 56), (49, 70), (48, 76)],
              [(59, 58), (60, 70), (61, 78)]]


def robe(o=(0, 0), sweep=0):
    """The cloak; sweep drags its lower half back (left) as it surges."""
    def s(p):
        return [(x - (sweep * (y - 50) // 34 if y > 50 else 0), y) for x, y in p]
    return cloth(s(ROBE), [s(p) for p in ROBE_LIT], [s(p) for p in ROBE_MID], [s(p) for p in ROBE_SHADE],
                 [s(p) for p in ROBE_FOLDS], o)


# ================================================================ the sleeves and the claws
def sleeve(pts, o=(0, 0)):
    """A wide sleeve: lit along its top, shaded under, its mouth dark."""
    return cloth(pts, [pts[:2] + [(pts[1][0], pts[1][1] + 3), (pts[0][0], pts[0][1] + 3)]],
                 [], [pts[-3:] + [(pts[-3][0] - 2, pts[-3][1] - 3)]], [], o)


def claws(palm, fingers):
    """A clawed hand: the palm a hand-placed shape; each finger a hand-drawn stroke 2 px thick, lit along its top,
    hooking to a white claw tip; laid back to front so a line of ink parts them."""
    hand = B.new()
    B.fill(hand, B.poly_pts(palm), "b")
    B.fill(hand, B.poly_pts(palm[:3]), "B")
    for pts in fingers:
        f = B.new()
        K.polyline(f, pts, "b")
        K.polyline(f, [(x, y + 1) for x, y in pts[:-1]], "b")
        K.polyline(f, pts[:-1], "B")
        x, y = pts[-1]
        f[y][x] = "X"
        over(hand, f)
    return hand


# ================================================================ idle (stance: reaper 0; looming, claws spread)
def idle():
    g = B.new()
    # the far sleeve and claw, reaching out ahead at the side
    over(g, sleeve([(64, 41), (72, 44), (79, 54), (80, 60), (74, 61), (68, 52)]))
    over(g, claws([(74, 59), (81, 58), (82, 63), (76, 64)],
                  [[(76, 63), (76, 68), (75, 71)], [(78, 63), (79, 68), (79, 72)], [(80, 62), (82, 66), (83, 69)],
                   [(81, 59), (85, 60), (87, 62)]]))
    over(g, robe())
    over(g, hood())
    # the near sleeve hanging wide, the claw spread low at the side
    over(g, sleeve([(42, 41), (49, 42), (44, 52), (39, 62), (31, 62), (35, 52)]))
    over(g, claws([(31, 61), (38, 61), (37, 66), (32, 66)],
                  [[(32, 65), (30, 70), (30, 73)], [(34, 66), (34, 71), (35, 74)], [(36, 66), (38, 70), (39, 72)],
                   [(31, 62), (27, 64), (26, 67)]]))
    return K.finish(g, [(42, 62), (40, 64), (44, 60)])


# ================================================================ attack (stance: reaper 4; it sweeps in, raking)
O = (8, 4)


def attack():
    g = B.new()
    # the far claw low and forward under the near one
    over(g, sleeve([(70, 46), (78, 50), (84, 58), (84, 64), (78, 63), (74, 56)]))
    over(g, claws([(78, 61), (85, 61), (86, 66), (80, 66)],
                  [[(80, 65), (81, 70), (80, 73)], [(83, 66), (85, 70), (86, 72)], [(85, 63), (89, 66), (91, 68)]]))
    over(g, robe(O, 10))
    over(g, hood(O, EYES_BLAZE, (54, 26)))
    # the near sleeve thrown forward across the body, the claw raking at the heroes, fingers splayed
    over(g, sleeve([(50, 45), (58, 44), (72, 42), (80, 44), (78, 50), (64, 52), (54, 54)]))
    over(g, claws([(78, 43), (84, 42), (85, 48), (79, 50)],
                  [[(84, 42), (89, 38), (92, 37)], [(85, 44), (90, 42), (94, 42)], [(85, 47), (90, 47), (93, 49)],
                   [(83, 49), (86, 53), (88, 56)]]))
    return K.finish(g, [(38, 66), (36, 68), (40, 64)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("wraith", frames, PAL)
