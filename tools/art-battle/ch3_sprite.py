"""The Sprite's attack-scene sprite (96x96), pass 1 (DRAFT, not wired; D-431, D-432, D-436 to D-438): ranged, a glass
cannon, flying, with Bow Shot; five in every one of Chapter 3's five fights. Drawn from its approved map sprite
(tools/art-map/mon_sprite.py, D-446, "with its sweet face"): a tiny winged fae archer, about two thirds of the heroes'
height, a big head on a small body; a gold bob over pointed ears, big dark eyes, peach skin; a violet tunic cut like
petals, bare arms and legs; two pairs of pale clear wings like a dragonfly's, lit white along their edges and veined
in blue; a short wooden bow in its left hand and a quiver on its back. It hovers over a small shadow of its own.
Shining Force II's harpy (enemies/harpy.png, battle frames 0 and 1) gives only the scale and the stance: hovering
with the wings raised in a V at idle, the wings swept back in the attack. Facing right, as SF2's enemies stand; the
export mirrors it. Method: ch3_bkit.py (Chapter 2's).

    python3 -I ch3_sprite.py                    # writes out/ch3-sprite-battle.png
    python3 -I ch3_sprite.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch3_bkit as K  # noqa: E402
from ch3_bkit import over, part, stroke, patch, mv  # noqa: E402

# 14 colours, ink included, on the Mega Drive's 8 levels: the map sprite's gold hair in three steps, its peach skin
# in two, its violet tunic in three, the wings' white, pale blue and blue vein (the white also the bowstring and the
# eyes' glint, the vein's blue also the eyes), and the bow's wood in two.
PAL = {
    "#": 0x000000,
    "L": 0xEEEE88,  # the hair's shine
    "Y": 0xEECC66,  # the hair, gold
    "y": 0xCC8822,  # the hair in shade
    "S": 0xEECCAA,  # skin, peach
    "s": 0xCC8888,  # skin in shade; the cheeks and the mouth
    "a": 0xCC88EE,  # the tunic, lit
    "V": 0xAA66EE,  # the tunic, violet petals; the fletchings
    "v": 0x6644AA,  # the tunic in shade
    "W": 0xEEEEEE,  # the wings' lit edge; the bowstring; the eyes' glint
    "w": 0xAACCEE,  # the wings, pale and clear
    "c": 0x6688CC,  # the wings' veins; the eyes
    "T": 0xAA8844,  # the bow and the arrows' shafts
    "t": 0x664422,  # the bow in shade; the quiver
}
BASE_FRAMES = {"idle": (K.ENEMIES + "harpy", 0), "attack": (K.ENEMIES + "harpy", 1)}
NAME = "Sprite"
NOTE = [
    "D-431: ranged, a glass cannon, flying, Bow Shot; five in every fight. From its approved map sprite (D-446, 'with its sweet face'): a tiny fae archer,",
    "about two thirds of the heroes' height, a big head on a small body: a gold bob over pointed ears, big dark eyes, a violet petal tunic, bare arms and",
    "legs, two pairs of pale clear dragonfly wings, a short bow in its left hand, a quiver on its back. Idle: hovering, wings up in a V, the bow held out.",
    "Attack (Bow Shot): it leans in, wings swept back and legs trailing, and draws the bow to its chin, the arrow aimed at the heroes.",
]
GUESSES = [
    "Bow Shot drawn at full draw, the arrow nocked and aimed (as our skeleton archer's attack), not the arrow in flight; the near eye shut to aim.",
    "Its height: about two thirds of a hero's, head to toe, hovering about 9 px off its shadow; the raised wings make it look taller.",
    "Far wings: the far upper wing peeks up behind its head (the V of the map sprite's front view); the far lower wing is hidden behind the body.",
]


# ================================================================ the wings
def wing(root, tip, lead, trail, veins=(0.3, 0.52, 0.74), n=14):
    """One dragonfly wing from its root at the shoulder to its rounded tip: narrow at the root, broadest two thirds
    out; `lead` and `trail` are the half-widths on the leading (lit) and the trailing side. Pale and clear, lit white
    along the leading edge, a blue vein along it with cross veins to the trailing edge, a blue mark near the tip."""
    (rx, ry), (tx, ty) = root, tip
    L = math.hypot(tx - rx, ty - ry)
    ux, uy = (tx - rx) / L, (ty - ry) / L
    nx, ny = -uy, ux                         # the leading side: toward the light (up, then right, ahead of it)
    if ny > 0 or (ny == 0 and nx < 0):
        nx, ny = -nx, -ny

    def f(t):
        return (t / .66) ** .55 if t < .66 else math.sqrt(max(0, 1 - ((t - .66) / .34) ** 2))

    def at(t, side):
        return (rx + ux * L * t + nx * side * f(t), ry + uy * L * t + ny * side * f(t))
    ts = [i / n for i in range(n + 1)]
    poly = [at(t, lead) for t in ts] + [at(t, -trail) for t in reversed(ts)]
    edge = [at(t, lead - 1) for t in ts[1:-1]]
    vein = [at(t, lead * .25) for t in ts[:-1]]
    cross = [[at(t, lead * .25), at(t + .08, -trail + .5)] for t in veins]
    rnd = lambda pts: [(round(x), round(y)) for x, y in pts]  # noqa: E731
    mark = [at(.86, lead - 1.5), at(.9, lead - 1.5)]
    return part(poly, "w", [], [("W", rnd(edge))] + [("c", rnd(vein))] + [("c", rnd(c)) for c in cross] +
                [("c", rnd(mark))])


# ================================================================ the head
# the face, three quarters to the right: a round cheek, a button nose, a small chin
FACE = [(54, 37), (62, 35), (68, 36), (70, 40), (70, 45), (71, 46), (70, 48), (69, 50), (66, 52), (62, 54), (58, 54),
        (55, 52), (53, 46)]
FACE_SHADE = [[(53, 48), (55, 52), (58, 54), (62, 54), (66, 52), (60, 52), (56, 49)]]
# the gold bob: the dome, the back hanging to the jaw, the fringe in strands over the brow, the front lock on the cheek
HAIR = [(48, 52), (44, 49), (42, 43), (43, 37), (46, 32), (51, 29), (57, 28), (63, 29), (67, 32), (70, 35), (71, 39),
        (69, 40), (67, 38), (65, 41), (63, 38), (61, 41), (59, 38), (57, 41), (56, 41), (55, 45), (56, 50), (54, 53),
        (51, 53)]
HAIR_LIT = [[(45, 36), (48, 32), (53, 30), (59, 30), (64, 32), (66, 34), (60, 33), (53, 33), (48, 36), (46, 39)]]
HAIR_SHADE = [[(42, 43), (44, 48), (48, 52), (51, 53), (52, 50), (49, 48), (46, 44), (45, 40)],
              [(56, 41), (55, 45), (56, 50), (54, 53), (54, 46)]]
HAIR_LINES = [[(50, 38), (48, 44), (49, 49)], [(60, 34), (59, 37)], [(65, 34), (66, 37)]]
# the near ear, long and pointed, through the bob and up behind
EAR = [(53, 45), (47, 41), (40, 36), (42, 39), (46, 44), (51, 48)]
EAR_SHADE = [[(52, 47), (46, 43), (42, 39), (46, 44), (51, 48)]]
# big dark eyes with a glint, the near one wide, the far one turned; a little smile
EYES = """
####.....###
#WW#.....WW#
#Wc#.....Wc#
#cc#.....cc#
.##.......#.
"""
EYES_AT = (58, 42)
SMILE = """
#...
.##s
"""
SMILE_AT = (64, 49)
# taking aim: the near eye shut, the far one open; the mouth set
AIM = """
.........###
####.....WW#
.##......Wc#
.........cc#
..........#.
"""
SET = """
.##s
"""
CHEEK = """
ss
"""
CHEEK_AT = (58, 48)


def head(o=(0, 0), aim=False):
    g = part(mv(FACE, o), "S", [("s", mv(p, o)) for p in FACE_SHADE])
    patch(g, EYES_AT[0] + o[0], EYES_AT[1] + o[1], AIM if aim else EYES)
    patch(g, SMILE_AT[0] + o[0], SMILE_AT[1] + o[1], SET if aim else SMILE)
    patch(g, CHEEK_AT[0] + o[0], CHEEK_AT[1] + o[1], CHEEK)
    over(g, part(mv(HAIR, o), "Y", [("L", mv(p, o)) for p in HAIR_LIT] + [("y", mv(p, o)) for p in HAIR_SHADE],
                 [("y", mv(ln, o)) for ln in HAIR_LINES]))
    over(g, part(mv(EAR, o), "S", [("s", mv(p, o)) for p in EAR_SHADE]))
    return g


# ================================================================ the body
# the violet tunic cut like petals, the petals of the hem pointing down
TUNIC = [(54, 54), (61, 53), (64, 56), (65, 60), (66, 64), (68, 70), (65, 67), (63, 72), (61, 67), (59, 72), (57, 67),
         (55, 72), (53, 67), (51, 71), (50, 66), (50, 61), (51, 57)]
TUNIC_LIT = [[(54, 54), (61, 53), (63, 55), (57, 57), (52, 59), (51, 58)], [(57, 66), (58, 66), (59, 72), (57, 68)],
             [(53, 66), (54, 66), (55, 72), (53, 68)], [(61, 66), (62, 66), (63, 72), (61, 68)]]
TUNIC_SHADE = [[(62, 58), (65, 60), (66, 64), (68, 70), (65, 67), (63, 64)], [(50, 64), (52, 67), (51, 71), (50, 69)]]
TUNIC_LINES = [[(65, 67), (64, 64)], [(61, 67), (61, 64)], [(57, 67), (57, 64)], [(53, 67), (53, 64)]]


def neck(o=(0, 0)):
    return part(mv([(57, 50), (62, 50), (62, 55), (57, 55)], o), "s")


def body(o=(0, 0)):
    return part(mv(TUNIC, o), "V", [("a", mv(p, o)) for p in TUNIC_LIT] + [("v", mv(p, o)) for p in TUNIC_SHADE],
                [("v", mv(ln, o)) for ln in TUNIC_LINES])


def limb(pts, w, o=(0, 0)):
    return stroke(mv(pts, o), w, "S", None, "s")


def arm(shoulder, elbow, hand, o=(0, 0)):
    return limb([shoulder, elbow, hand], 3, o)


def leg(hip, knee, foot, toe, o=(0, 0)):
    """A bare leg, slim, in one piece: the thigh 4 px, the shin 3, the pointed foot 2."""
    g = limb([hip, knee], 4, o)
    stroke(mv([knee, foot], o), 3, "S", None, "s", g)
    stroke(mv([foot, toe], o), 2, "S", None, "s", g)
    return g


# the quiver on its back, slung from the near shoulder: the fletchings, violet and white, over the top
def quiver(o=(0, 0)):
    g = part(mv([(40, 50), (44, 48), (51, 62), (48, 64)], o), "t", [("T", mv([(40, 50), (42, 49), (49, 63), (48, 64)], o))])
    f = B.new()
    patch(f, 37 + o[0], 45 + o[1], "V.W.\nVWV.\n.VWV\n..T.")
    over(f, g)
    return f


# ================================================================ the bow
def bow(top, belly, bottom, string):
    """The short wooden bow: its stave curved through three points, the string through `string` (its two ends at the
    tips, and the draw hand's point when drawn)."""
    g = B.new()
    for a, b in zip(string, string[1:]):
        B.line(g, a[0], a[1], b[0], b[1], "W")
    over(g, stroke([top, ((top[0] + belly[0]) // 2 + 1, (top[1] + belly[1]) // 2), belly,
                    ((bottom[0] + belly[0]) // 2 + 1, (bottom[1] + belly[1]) // 2), bottom], 2, "T", None, "t"))
    return g


HAND = """
SS
Ss
"""


def hand(g, x, y):
    f = B.new()
    patch(f, x, y, HAND)
    over(g, f)


# ================================================================ idle (stance: harpy 0; hovering, the wings up in a V)
def idle():
    g = B.new()
    over(g, wing((57, 50), (78, 10), 3, 4))                    # the far upper wing, up behind its head
    over(g, wing((50, 58), (20, 72), 3, 4, (.35, .6)))          # the near lower wing, down and back
    over(g, wing((51, 55), (16, 20), 4, 5))                    # the near upper wing, up and back
    over(g, quiver())
    over(g, leg((54, 67), (53, 73), (55, 78), (57, 81)))      # the far leg, dangling
    # the far arm (its left) out in front with the bow, held low
    over(g, arm((62, 56), (67, 61), (73, 60)))
    over(g, bow((74, 45), (78, 59), (74, 73), [(74, 45), (74, 73)]))
    hand(g, 73, 58)
    over(g, leg((60, 67), (63, 72), (62, 77), (64, 80)))      # the near leg
    over(g, body())
    over(g, neck())
    over(g, arm((53, 57), (50, 63), (53, 67)))                 # the near arm, hanging
    over(g, head())
    return K.finish(g, [(50, 64), (48, 66), (52, 62)])


# ================================================================ attack (stance: harpy 1; wings swept, the bow drawn)
OB = (1, 2)   # the body, leaning into the shot
OH = (2, 0)   # the head, forward over the arrow


def arrow(g, y, x0, x1):
    """The nocked arrow: the violet and white fletching at the string, the shaft, the iron head glinting."""
    a = B.new()
    B.line(a, x0, y, x1 - 3, y, "T")
    patch(a, x0 - 1, y - 1, "V.V\nWWV\nV.V")
    patch(a, x1 - 3, y - 1, ".c..\ncWWW\n.c..")
    over(g, a)


def attack():
    g = B.new()
    over(g, wing((55, 52), (30, 12), 3, 4))                    # the far upper wing, swept up and back
    over(g, wing((50, 59), (16, 80), 3, 4, (.35, .6)))          # the near lower wing, swept down and back
    over(g, wing((51, 56), (8, 38), 4, 5))                     # the near upper wing, swept back
    over(g, quiver(OB))
    over(g, leg((55, 69), (50, 74), (44, 74), (40, 72)))      # the far leg, kicked up behind
    # the far arm (its left) thrust out straight with the bow, the string drawn to its cheek
    over(g, arm((64, 58), (73, 57), (82, 56)))
    over(g, bow((80, 38), (85, 55), (80, 72), [(80, 38), (61, 55), (80, 72)]))
    hand(g, 82, 54)
    over(g, leg((61, 69), (57, 77), (52, 82), (48, 84)))      # the near leg, trailing down
    over(g, body(OB))
    over(g, neck(OB))
    over(g, head(OH, aim=True))
    arrow(g, 55, 59, 93)
    # the near arm drawn back, the elbow raised behind, the hand under its chin on the string
    over(g, arm((55, 59), (47, 55), (59, 55)))
    hand(g, 59, 54)
    return K.finish(g, [(46, 62), (44, 64), (48, 60)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("sprite", frames, PAL)
