"""The Faerie Dragon's attack-scene sprite (96x96), pass 1 (DRAFT, not wired; D-437): flying, with Bite and Fire
Breath (the Hellhound's); three in Azirssa's fight. Drawn from its approved map sprite, pass 2 (tools/art-map/
mon_faerie_dragon.py, D-446): a small dragon, a little smaller than the heroes and mostly wing; teal scales shading to
violet with a pale-green sheen ("iridescent" drawn as hue); a head held high on a thick neck, little white horns swept
back, small gold eyes, a short muzzle with a fanged mouth; a cream throat and belly; a plump body with four short
clawed legs; two pairs of butterfly wings running pink to violet to blue, a gold eye-spot with a white heart on each;
a long curling tail with a spade at its tip. It hovers over a small shadow of its own. Shining Force II's wyvern
(enemies/wyvern.png, battle frames 0 and 4) gives only the scale and the stance: hovering with the wings spread and
the tail hanging in a curl at idle, the lunge with the jaws open in the attack. Facing right, as SF2's enemies stand;
the export mirrors it. Method: ch3_bkit.py (Chapter 2's).

    python3 -I ch3_faerie_dragon.py                    # writes out/ch3-faerie-dragon-battle.png
    python3 -I ch3_faerie_dragon.py idle 30 10 70 50   # ruled ASCII of a box of one frame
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

# 14 colours, ink included, on the Mega Drive's 8 levels: the map sprite's teal scales, their violet shade and
# pale-green sheen, with a deep violet below the shade; the cream belly in two; the wings' pink (with its lit edge),
# violet and blue; the gold of the eye-spots and the eyes; the white of the spots' hearts, the horns, claws and
# fangs; the mouth's red.
PAL = {
    "#": 0x000000,
    "L": 0xAAEECC,  # the scales' sheen, pale green
    "C": 0x44AAAA,  # scales, teal
    "c": 0x6644AA,  # scales in shade, violet
    "d": 0x442288,  # the deepest shade; the wings' veins
    "B": 0xEEEEAA,  # the throat and belly, cream
    "b": 0xCCAA88,  # the belly's plates
    "Q": 0xEEAAEE,  # the wings' lit edge
    "P": 0xEE88CC,  # wings: pink at the tips
    "p": 0xAA66CC,  # wings: violet
    "U": 0x66AAEE,  # wings: blue at the roots
    "Y": 0xEECC44,  # the eye-spots; its eyes
    "W": 0xEEEEEE,  # the eye-spots' hearts; horns, claws, fangs
    "R": 0xCC4466,  # the mouth
}
BASE_FRAMES = {"idle": (K.ENEMIES + "wyvern", 0), "attack": (K.ENEMIES + "wyvern", 4)}
NAME = "Faerie Dragon"
NOTE = [
    "D-437: flying, Bite and Fire Breath (the Hellhound's); three in Azirssa's fight. From its approved map sprite (pass 2): a small dragon, mostly wing;",
    "teal scales shading to violet with a pale-green sheen; head held high, white horns swept back, gold eyes, a fanged muzzle; cream throat and belly;",
    "four short clawed legs; butterfly wings pink to violet to blue with gold eye-spots; a long curling tail with a spade. Idle: hovering, wings spread.",
    "Attack (Bite): it lunges, the forewings raised, the head thrust forward with the jaws wide, the forelegs reaching, the tail whipped back in an S.",
]
GUESSES = [
    "The attack shows the Bite; nothing shows the Fire Breath (as on the map sprite).",
    "The far forewing peeks up behind its head (the V of the wyvern's spread wings); the far hindwing is hidden.",
    "The tail hangs in a curl below it at idle, the spade turned up, as the wyvern's tail hangs.",
    "Butterfly markings past the map sprite's eye-spots: a deep-violet border with pale dots along it, and dark veins from the root.",
    "Its size: with the wings up, about the heroes' height; head to tail-curl, a little smaller. The legs are tucked as it flies.",
]


# ================================================================ the wings
EYESPOT = """
..ddd..
.dYYYd.
dYYWYYd
dYWWWYd
dYYWYYd
.dYYYd.
..ddd..
"""
SPOT = """
.d.
dYd
YWY
dYd
"""


def forewing(w, o=(0, 0)):
    """A butterfly forewing: violet, blue at its root, pink at its tips, lit along its leading edge, a deep-violet
    border round its outer margin, veined in deep violet from the root, a gold eye-spot with a white heart."""
    g = part(mv(w["pts"], o), "p", [("U", mv(w["root"], o)), ("P", mv(w["tip"], o))],
             [("d", mv(v, o)) for v in w["veins"]] + [("d", mv(w["margin"], o)), ("Q", mv(w["edge"], o))])
    if w.get("spot"):
        patch(g, w["spot"][0] + o[0], w["spot"][1] + o[1], EYESPOT)
    for x, y in w.get("dots", []):          # pale dots along the border
        patch(g, round(x) + o[0], round(y) + o[1], "Q")
    return g


def turned(w, deg, d=(0, 0), k=1.0):
    """A wing turned about its root by deg (positive turns it clockwise), scaled k about the root and moved by d: the
    same hand-placed wing, drawn to the dragon's size and turned into the attack's flare."""
    rx, ry = w["pts"][0]
    a = math.radians(deg)
    ca, sa = math.cos(a) * k, math.sin(a) * k

    def t(p):
        x, y = p[0] - rx, p[1] - ry
        return (round(rx + x * ca - y * sa + d[0]), round(ry + x * sa + y * ca + d[1]))
    out = {}
    for key, v in w.items():
        if v is None:
            out[key] = v
        elif key == "spot":
            c = t((v[0] + 3, v[1] + 3))
            out[key] = (c[0] - 3, c[1] - 3)
        elif key == "veins":
            out[key] = [[t(p) for p in ln] for ln in v]
        else:
            out[key] = [t(p) for p in v]
    return out


def hindwing(w, o=(0, 0)):
    g = part(mv(w["pts"], o), "U", [("p", mv(w["tip"], o))],
             [("d", mv(v, o)) for v in w["veins"]] + [("d", mv(w["margin"], o))])
    patch(g, w["spot"][0] + o[0], w["spot"][1] + o[1], SPOT)
    return g


# idle: the near forewing up and back, the far one peeking up behind its head, the near hindwing down and back
NEAR_FORE = {   # up and back from its shoulder: the leading edge to the apex, the outer margin down, the inner back
    "pts": [(52, 46), (46, 35), (38, 24), (30, 15), (22, 8), (16, 5), (14, 9), (12, 11), (12, 15), (11, 18), (11, 22),
            (12, 25), (12, 29), (14, 33), (22, 38), (32, 43), (42, 47), (48, 48)],
    "root": [(52, 46), (46, 35), (43, 37), (40, 44), (46, 48)],
    "tip": [(30, 15), (22, 8), (16, 5), (14, 9), (12, 11), (11, 18), (11, 22), (12, 29), (14, 33), (20, 35), (21, 26),
            (24, 18)],
    "margin": [(16, 7), (14, 10), (13, 14), (12, 18), (12, 23), (13, 28), (15, 32), (20, 35)],
    "edge": [(46, 36), (38, 25), (30, 16), (22, 9), (17, 6)],
    "veins": [[(50, 45), (26, 13)], [(49, 46), (19, 20)], [(48, 47), (18, 30)], [(47, 47), (30, 40)]],
    "spot": (17, 14),
    "dots": [(14, 12), (13, 17), (13, 22), (14, 27)],
}
FAR_FORE = {    # rising behind the near one, its leading edge and tip clear of it
    "pts": [(56, 44), (57, 34), (58, 24), (59, 14), (61, 4), (57, 4), (54, 3), (50, 5), (47, 5), (44, 8), (44, 14),
            (46, 22), (49, 31), (52, 39), (53, 44)],
    "root": [(56, 44), (57, 35), (53, 37), (53, 44)],
    "tip": [(60, 6), (56, 3), (50, 4), (46, 8), (44, 14), (49, 16), (55, 12)],
    "margin": [(59, 6), (56, 4), (50, 5), (47, 8), (45, 14)],
    "edge": [(56, 35), (56, 24), (57, 14), (59, 7)],
    "veins": [[(55, 42), (53, 10)], [(55, 43), (48, 18)]],
    "spot": None,
}
NEAR_HIND = {   # small and round, down and back
    "pts": [(50, 52), (42, 51), (34, 52), (29, 55), (25, 57), (23, 61), (21, 64), (22, 68), (24, 71), (27, 74), (31, 74),
            (34, 75), (37, 72), (41, 67), (45, 60)],
    "tip": [(29, 55), (25, 57), (23, 61), (21, 64), (22, 68), (24, 71), (27, 74), (31, 74), (34, 75), (33, 70), (29, 63)],
    "margin": [(28, 56), (24, 60), (22, 65), (23, 69), (26, 72), (31, 73), (34, 74)],
    "veins": [[(48, 53), (30, 59)], [(48, 54), (34, 69)]],
    "spot": (27, 61),
}


# ================================================================ the head, neck and body
HEAD = [(62, 30), (66, 26), (72, 25), (77, 27), (81, 30), (84, 33), (84, 36), (80, 38), (74, 39), (68, 40), (63, 37)]
HEAD_LIT = [[(63, 30), (66, 27), (72, 26), (77, 28), (81, 31), (74, 30), (67, 31)]]
HEAD_SHADE = [[(63, 37), (68, 40), (74, 39), (80, 38), (84, 36), (76, 37), (68, 37)]]
# the gold eye set high under its brow, a glint and a slit; the nostril; the mouth's line and a fang
FACE = """
.###..........
#YYW#.........
#Y#Y#.......#.
.###..........
..............
..............
..............
....#########.
........W.....
"""
FACE_AT = (69, 28)


FAR_HORN = [(70, 28), (74, 27), (69, 23), (63, 19), (67, 24)]
NEAR_HORN = [(66, 30), (70, 29), (64, 25), (57, 23), (62, 27)]


def horns(o=(0, 0)):
    """The little white horns, broad at the skull and swept back to a point."""
    g = part(mv(FAR_HORN, o), "W")
    over(g, part(mv(NEAR_HORN, o), "W"))
    return g


def head(o=(0, 0), face=None):
    g = horns(o)
    over(g, part(mv(HEAD, o), "C", [("L", mv(p, o)) for p in HEAD_LIT] + [("c", mv(p, o)) for p in HEAD_SHADE]))
    patch(g, FACE_AT[0] + o[0], FACE_AT[1] + o[1], face or FACE)
    return g


NECK = [(55, 46), (60, 36), (64, 33), (69, 38), (67, 44), (63, 50), (58, 52)]
NECK_LIT = [[(55, 46), (60, 36), (64, 33), (63, 38), (58, 46)]]
THROAT = [(66, 39), (69, 38), (67, 44), (63, 50), (60, 51), (63, 45)]
THROAT_PLATES = [[(64, 43), (67, 44)], [(62, 47), (65, 47)]]


def neck(o=(0, 0)):
    return part(mv(NECK, o), "C", [("L", mv(p, o)) for p in NECK_LIT] + [("B", mv(THROAT, o))],
                [("b", mv(ln, o)) for ln in THROAT_PLATES])


BODY = [(38, 50), (44, 45), (54, 43), (62, 46), (66, 52), (64, 58), (56, 62), (46, 62), (38, 58)]
BODY_LIT = [[(39, 50), (44, 46), (54, 44), (61, 47), (54, 47), (45, 49)]]
BODY_SHADE = [[(38, 55), (38, 58), (46, 62), (50, 62), (44, 58)]]
BELLY = [(50, 62), (57, 58), (62, 54), (66, 52), (64, 58), (56, 62)]
BELLY_PLATES = [[(55, 59), (57, 62)], [(59, 57), (61, 60)], [(62, 55), (64, 57)]]


def body(o=(0, 0)):
    return part(mv(BODY, o), "C", [("L", mv(p, o)) for p in BODY_LIT] + [("c", mv(p, o)) for p in BODY_SHADE] +
                [("B", mv(BELLY, o))], [("b", mv(ln, o)) for ln in BELLY_PLATES])


CLAWS = """
.W
W.
.W
"""


def leg(pts, o=(0, 0), back=False):
    """A short leg tucked under it as it flies, the white claws at the foot's tip."""
    g = stroke(mv(pts, o), 4, "C", "L", "c")
    x, y = pts[-1]
    patch(g, x + (-2 if back else 1) + o[0], y - 1 + o[1], CLAWS[::-1] if back else CLAWS)
    return g


def tail(pts, o=(0, 0), w0=6):
    """The long tail, tapering from w0 px at the body to the spade: teal, the sheen along its top, violet beneath."""
    g = B.new()
    n = len(pts) - 1
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        w = max(2, round(w0 - (w0 - 2) * i / n))
        stroke(mv([a, b], o), w, "C", "L", "c", g)
    return g


SPADE = [(0, -5), (3, -1), (2, 1), (0, 0), (-2, 1), (-3, -1)]


def spade(at, o=(0, 0)):
    x, y = at[0] + o[0], at[1] + o[1]
    return part([(x + dx, y + dy) for dx, dy in SPADE], "C", [("L", [(x, y - 5), (x - 3, y - 1), (x, y - 2)])])


WK, HK = 0.78, 0.88   # the wings drawn to the dragon's size: a little smaller than the heroes, mostly wing


# ================================================================ idle (stance: wyvern 0; hovering, the wings spread)
def idle():
    g = B.new()
    over(g, forewing(turned(FAR_FORE, 0, (0, 0), WK)))
    over(g, tail([(40, 56), (33, 62), (29, 69), (30, 76), (35, 81), (42, 82), (47, 79), (48, 75)]))
    over(g, spade((48, 74)))
    over(g, leg([(63, 55), (66, 59), (70, 59)]))                   # the far foreleg, tucked
    over(g, hindwing(turned(NEAR_HIND, 0, (0, 0), HK)))
    over(g, body())
    over(g, neck())
    over(g, head())
    over(g, leg([(47, 58), (48, 63), (53, 64)]))                   # the near hind leg, tucked
    over(g, leg([(59, 57), (61, 62), (66, 62)]))                   # the near foreleg, tucked
    over(g, forewing(turned(NEAR_FORE, 0, (0, 0), WK)))
    return K.finish(g, [(40, 60), (38, 62), (42, 58)])


# ================================================================ attack (stance: wyvern 4; the lunge, jaws wide)
O = (6, 0)    # the body, lunging forward
# the head thrust forward and down, the jaws wide: the upper jaw and skull, the lower jaw dropped, the red mouth
UPPER = [(70, 35), (74, 31), (80, 30), (85, 32), (89, 34), (93, 36), (93, 39), (88, 40), (82, 40), (76, 42), (71, 41)]
UPPER_LIT = [[(71, 35), (74, 32), (80, 31), (85, 33), (89, 35), (82, 35), (75, 36)]]
LOWER = [(72, 42), (77, 44), (83, 46), (89, 49), (90, 52), (85, 52), (78, 50), (73, 47)]
LOWER_SHADE = [[(73, 47), (78, 50), (85, 52), (90, 52), (84, 50), (77, 48)]]
MOUTH = [(73, 42), (82, 40), (93, 39), (90, 49), (83, 46), (77, 44)]
FACE_A = """
####...
#YYW#..
#Y#Y#..
.###...
"""
FANGS = [(83, 41, "W\nW"), (88, 41, "W\nW"), (86, 45, "W\nW"), (80, 43, "W")]
FAR_HORN_A = [(76, 31), (80, 31), (74, 27), (68, 24), (72, 28)]
NEAR_HORN_A = [(72, 34), (76, 33), (70, 30), (63, 28), (68, 32)]
NECK_A = [(60, 46), (66, 37), (72, 34), (76, 40), (75, 45), (70, 50), (65, 54)]
NECK_A_LIT = [[(60, 46), (66, 37), (72, 34), (70, 38), (63, 46)]]
THROAT_A = [(74, 42), (76, 40), (75, 45), (70, 50), (66, 53), (70, 46)]
TAIL_A = [(46, 56), (38, 61), (30, 64), (22, 63), (16, 59), (13, 54), (13, 50)]


def head_attack():
    g = part(FAR_HORN_A, "W")
    over(g, part(NEAR_HORN_A, "W"))
    over(g, part(MOUTH, "R"))
    for x, y, t in FANGS:
        patch(g, x, y, t)
    over(g, part(LOWER, "C", [("c", p) for p in LOWER_SHADE]))
    over(g, part(UPPER, "C", [("L", p) for p in UPPER_LIT]))
    patch(g, 76, 32, FACE_A)
    patch(g, 90, 34, "#")    # the nostril
    return g


def attack():
    g = B.new()
    over(g, forewing(turned(FAR_FORE, -12, (4, 0), WK)))
    over(g, tail(TAIL_A))
    over(g, spade((13, 49)))
    over(g, leg([(69, 55), (74, 56), (79, 54)]))                   # the far foreleg, reaching
    over(g, hindwing(turned(NEAR_HIND, 26, (4, -2), HK)))
    over(g, body(O))
    over(g, part(NECK_A, "C", [("L", p) for p in NECK_A_LIT] + [("B", THROAT_A)],
                 [("b", ln) for ln in [[(71, 45), (74, 45)], [(68, 49), (71, 49)]]]))
    over(g, head_attack())
    over(g, leg([(53, 58), (50, 63), (45, 64)], back=True))       # the near hind leg, kicked back
    over(g, leg([(65, 57), (70, 61), (76, 59)]))                   # the near foreleg, reaching
    over(g, forewing(turned(NEAR_FORE, 14, (6, -3), WK)))
    return K.finish(g, [(46, 66), (44, 68), (48, 64)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("faerie-dragon", frames, PAL)
