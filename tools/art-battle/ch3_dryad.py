"""The Dryad's attack-scene sprite (96x96), pass 1 (DRAFT, not wired; D-436): Shillelagh (Thump's free attack, melee)
and Poison Spit (the Death Dog's); three in Greensong's fight. Drawn from its approved map sprite (tools/art-map/
mon_dryad.py, D-446): a slim woman of bark, the heroes' height; a face of lighter bark with glowing sap-green eyes,
furrowed cheeks and a small dark mouth; leafy hair in clumps to below her shoulders, with a few pink blossoms; a gown
of bark, its grain running down, flaring into mossy roots at the hem; arms of lit bark; a knobbed blackthorn cudgel in
her right hand. Shining Force II's witch (enemies/witch.png, battle frames 0 and 3) gives only the scale and the
stance: standing tall with the staff held up before her at idle, the long sweep forward in the attack. Facing right,
as SF2's enemies stand; the export mirrors it. Method: ch3_bkit.py (Chapter 2's).

    python3 -I ch3_dryad.py                    # writes out/ch3-dryad-battle.png
    python3 -I ch3_dryad.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch3_bkit as K  # noqa: E402
from ch3_bkit import over, part, stroke, patch, lump, mv  # noqa: E402

# 14 colours, ink included, on the Mega Drive's 8 levels: the map sprite's leaves in three steps, its pink blossoms,
# its bark in four (the lit bark of her face and arms with its shine, the bark of her gown, the furrows), the glowing
# eyes (also the blossoms' hearts), the blackthorn cudgel in three and the moss.
PAL = {
    "#": 0x000000,
    "K": 0xCCEE66,  # leaves, the shine
    "L": 0x88CC44,  # leaves, lit
    "l": 0x448822,  # leaves in shade
    "F": 0xEEAACC,  # the blossoms
    "E": 0xEECC88,  # bark's shine: her brow, her cheek, her knuckles
    "H": 0xCCAA66,  # bark, lit: her face, her arms
    "B": 0x886644,  # bark: her gown
    "b": 0x664422,  # bark's furrows
    "G": 0xEEEE88,  # her eyes, glowing sap-green; the blossoms' hearts
    "R": 0x884444,  # the cudgel, lit
    "T": 0x664444,  # the cudgel, blackthorn
    "t": 0x442222,  # the cudgel in shade
    "M": 0x668844,  # moss on the roots
}
BASE_FRAMES = {"idle": (K.ENEMIES + "witch", 0), "attack": (K.ENEMIES + "witch", 3)}
NAME = "Dryad"
NOTE = [
    "D-436: Shillelagh (Thump's free attack, melee) and Poison Spit (the Death Dog's); three in Greensong's fight. From its approved map sprite: a slim woman",
    "of bark, the heroes' height; a face of lighter bark, glowing sap-green eyes, furrowed cheeks; leafy hair in clumps with pink blossoms; a gown of bark",
    "flaring into mossy roots; a knobbed blackthorn cudgel in her right hand. Idle: tall, the cudgel raised before her, her other hand reaching out.",
    "Attack (Shillelagh): she leans in and brings the cudgel down two-handed in front of her, the leaves of her hair thrown back, a few torn loose.",
    "Pass 2, the face only: glowing sap-green eyes with a pale glint in sockets of dark bark, and bark furrows across her brow and cheeks.",
]
GUESSES = [
    "The attack shows Shillelagh (her melee): a two-handed blow with the cudgel; nothing shows the Poison Spit (as on the map sprite).",
    "The blow's trail is green, nature's power in the wood (Shillelagh), where the Redcap's is pale.",
    "Her free hand has twig fingers; her face is lit bark with a brow of darker bark, a small nose in profile, a small dark mouth.",
    "Her size: the heroes' height at idle (76 px with the leaves); the attack's area is past SF2's largest, the trail and loose leaves included.",
]


# ================================================================ the head
FACE = [(50, 22), (56, 20), (61, 22), (62, 26), (63, 29), (64, 31), (62, 32), (62, 34), (60, 37), (56, 38), (52, 37),
        (50, 33), (49, 27)]
FACE_LIT = [[(51, 22), (56, 21), (60, 22), (57, 25), (52, 26), (50, 29)]]
FACE_SHADE = [[(50, 33), (52, 37), (56, 38), (60, 37), (55, 36), (51, 33)]]
# bark furrows: across her brow, down her cheeks
FACE_GRAIN = [[(50, 30), (51, 34)], [(53, 31), (54, 34)], [(58, 31), (60, 32)], [(55, 23), (57, 24)], [(52, 24), (53, 23)]]
# the glowing sap-green eyes, a pale glint in each, set in sockets of dark bark under a furrowed brow: the near one
# wide, the far one turned; a small dark mouth
EYES = """
.bbbb...bb.
#KGKK#.#GK#
bLKKLb.bKLb
.bbbb...bb.
"""
EYES_AT = (50, 26)
MOUTH = """
b##
"""
MOUTH_AT = (58, 34)


def face(o=(0, 0)):
    g = part(mv(FACE, o), "H", [("E", mv(p, o)) for p in FACE_LIT] + [("B", mv(p, o)) for p in FACE_SHADE],
             [("b", mv(ln, o)) for ln in FACE_GRAIN])
    patch(g, EYES_AT[0] + o[0], EYES_AT[1] + o[1], EYES)
    patch(g, MOUTH_AT[0] + o[0], MOUTH_AT[1] + o[1], MOUTH)
    return g


# the leaves of her hair: a dark mass of leaves in shade, then each leaf laid by hand, back to front (centre x, y, the
# way its tip points in degrees, 0 ahead and 90 down; its length): pointing up and out at the crown, falling down her
# back in locks; a few over her brow; three blossoms
HAIR_MASS = [(44, 15), (52, 12), (60, 12), (66, 15), (68, 21), (64, 24), (56, 22), (50, 25), (49, 31), (50, 40),
             (49, 50), (45, 56), (38, 55), (34, 47), (34, 36), (36, 26), (39, 19)]
LEAVES = [(40, 18, -145, 8), (37, 26, 175, 8), (36, 34, 155, 8), (35, 42, 135, 8), (36, 50, 115, 8), (40, 55, 100, 8),
          (46, 54, 85, 7), (46, 14, -115, 7), (52, 13, -95, 6), (58, 13, -70, 6), (64, 15, -40, 7), (67, 19, -5, 7),
          (44, 20, -120, 7), (50, 16, -95, 7), (56, 15, -65, 7), (61, 18, -35, 7), (42, 27, 150, 7), (40, 36, 125, 7),
          (41, 45, 110, 7), (44, 50, 100, 7), (46, 41, 100, 7), (46, 33, 110, 7), (47, 25, -110, 6), (45, 46, 95, 6)]
FRINGE = [(52, 21, 70, 7), (57, 21, 45, 6), (61, 23, 25, 5)]
BLOSSOM = """
.F.
FGF
.F.
"""
BLOSSOMS = [(48, 13), (38, 37), (60, 17)]


def leaf(cx, cy, deg, n):
    """One leaf: a pointed almond n px long and 3 wide; its half toward the light lit, a shaded underside."""
    a = math.radians(deg)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    if ny > 0 or (ny == 0 and nx > 0):
        nx, ny = -nx, -ny
    h, w = n / 2, 1.9
    c = (cx + .5, cy + .5)
    pts = [(c[0] + ux * h, c[1] + uy * h), (c[0] + ux * h * .3 + nx * w, c[1] + uy * h * .3 + ny * w),
           (c[0] - ux * h * .5 + nx * w * .8, c[1] - uy * h * .5 + ny * w * .8), (c[0] - ux * h, c[1] - uy * h),
           (c[0] - ux * h * .5 - nx * w * .8, c[1] - uy * h * .5 - ny * w * .8),
           (c[0] + ux * h * .3 - nx * w, c[1] + uy * h * .3 - ny * w)]
    g = B.new()
    body = B.poly_pts(pts) | set(B.line_pts(round(cx - ux * (h - 1)), round(cy - uy * (h - 1)), round(cx + ux * (h - 1)),
                                            round(cy + uy * (h - 1))))
    B.fill(g, body, "L")
    lit = {(x, y) for x, y in body if (x + .5 - c[0]) * nx + (y + .5 - c[1]) * ny > .6}
    shade = {(x, y) for x, y in body if (x + .5 - c[0]) * nx + (y + .5 - c[1]) * ny < -.6}
    B.fill(g, lit, "K")
    B.fill(g, shade, "l")
    return g


def leaves(lst, o=(0, 0)):
    g = B.new()
    for cx, cy, deg, n in lst:
        over(g, leaf(cx + o[0], cy + o[1], deg, n))
    return g


def hair_back(o=(0, 0)):
    g = part(mv(HAIR_MASS, o), "l")
    over(g, leaves(LEAVES, o))
    for x, y in BLOSSOMS[:2]:
        patch(g, x + o[0], y + o[1], BLOSSOM)
    return g


def fringe(o=(0, 0)):
    g = leaves(FRINGE, o)
    x, y = BLOSSOMS[2]
    patch(g, x + o[0], y + o[1], BLOSSOM)
    return g


# ================================================================ the body
NECK = [(53, 37), (58, 37), (58, 43), (53, 43)]
BODICE = [(49, 42), (55, 40), (61, 42), (63, 46), (61, 52), (59, 57), (60, 60), (48, 60), (49, 55), (47, 49)]
BODICE_LIT = [[(49, 42), (55, 40), (58, 41), (52, 44), (49, 49), (48, 48)]]
BODICE_SHADE = [[(60, 44), (63, 46), (61, 52), (59, 57), (60, 60), (57, 60), (58, 52)]]
BODICE_GRAIN = [[(53, 45), (52, 52), (53, 59)], [(57, 44), (56, 51)]]
# the gown of bark flaring from her waist to the ground, the hem split into roots
GOWN = [(48, 58), (60, 58), (62, 64), (64, 72), (67, 79), (70, 84), (72, 88), (68, 89), (65, 87), (61, 89), (57, 87),
        (53, 89), (49, 87), (45, 89), (41, 87), (37, 89), (34, 88), (37, 80), (41, 71), (45, 63)]
GOWN_LIT = [[(48, 58), (51, 58), (47, 66), (43, 75), (40, 82), (37, 87), (34, 86), (37, 80), (41, 71), (45, 63)]]
GOWN_SHADE = [[(58, 58), (60, 58), (62, 64), (64, 72), (67, 79), (70, 84), (72, 87), (68, 89), (65, 80), (61, 70)]]
GOWN_GRAIN = [[(52, 61), (49, 70), (47, 79), (45, 86)], [(56, 61), (56, 72), (57, 85)], [(59, 63), (62, 73), (64, 84)],
              [(49, 63), (45, 72), (41, 81)]]
# the roots the hem splits into, crawling out over the ground, moss on them
ROOTS = [[(64, 82), (72, 86), (80, 88)], [(43, 82), (34, 86), (25, 88)], [(58, 85), (64, 88)]]
MOSS = [(29, 85, "MM.\n.MM"), (46, 85, ".MM\nMM."), (58, 86, "MM\n.M"), (73, 85, ".MM\nMMM")]


# the attack: the gown leans with her, its hem swept back, the roots dragged behind
GOWN_A = [(54, 61), (66, 61), (68, 67), (70, 74), (72, 80), (74, 85), (76, 88), (72, 89), (68, 87), (64, 89), (60, 87),
          (56, 89), (52, 87), (48, 89), (44, 87), (40, 89), (36, 87), (32, 89), (28, 88), (33, 82), (40, 74), (47, 67),
          (51, 63)]
GOWN_A_LIT = [[(54, 61), (57, 61), (52, 67), (45, 74), (38, 81), (33, 87), (28, 88), (33, 82), (40, 74), (47, 67),
               (51, 63)]]
GOWN_A_SHADE = [[(64, 61), (66, 61), (68, 67), (70, 74), (72, 80), (74, 85), (76, 88), (72, 89), (70, 80), (67, 70)]]
GOWN_A_GRAIN = [[(58, 64), (53, 72), (49, 80), (46, 86)], [(62, 64), (62, 74), (63, 86)],
                [(65, 66), (68, 75), (70, 85)], [(55, 65), (48, 72), (40, 82)]]
ROOTS_A = [[(66, 83), (73, 87), (80, 88)], [(38, 83), (28, 86), (18, 88)], [(60, 85), (66, 88)]]
MOSS_A = [(22, 85, "MM.\n.MM"), (44, 86, ".MM\nMM."), (61, 86, "MM\n.M"), (75, 85, ".MM\nMMM")]


def body(o=(0, 0), attack=False):
    gown, lit, shade, grain = ((GOWN_A, GOWN_A_LIT, GOWN_A_SHADE, GOWN_A_GRAIN) if attack else
                               (GOWN, GOWN_LIT, GOWN_SHADE, GOWN_GRAIN))
    g = B.new()
    for r in (ROOTS_A if attack else ROOTS):
        over(g, stroke(r, 3, "B", "H", "b"))
    over(g, part(gown, "B", [("H", p) for p in lit] + [("b", p) for p in shade], [("b", ln) for ln in grain]))
    for x, y, t in (MOSS_A if attack else MOSS):
        patch(g, x, y, t)
    over(g, part(mv(BODICE, o), "B", [("H", mv(p, o)) for p in BODICE_LIT] + [("b", mv(p, o)) for p in BODICE_SHADE],
                 [("b", mv(ln, o)) for ln in BODICE_GRAIN]))
    return g


def neck(o=(0, 0)):
    return part(mv(NECK, o), "H", [("B", mv([(53, 39), (58, 39), (58, 43), (53, 43)], o))])


def arm(pts, o=(0, 0)):
    """A slim arm of lit bark, in one piece."""
    return stroke(mv(pts, o), 4, "H", "E", "B")


# a fist of bark round the cudgel's grip; an open hand of twig fingers
FIST = """
EHH.
HHHb
bHbb
.bb.
"""
TWIGS = """
....H.H
..H.H.H.
.HHHHH..
HHHHb...
.HBb....
"""


def cudgel(butt, knob):
    """The blackthorn club, a 3 px shaft thickening to its knob, two thorny spurs along it."""
    g = stroke([butt, knob], 3, "T", "R", "t")
    kx, ky = knob
    k = B.new()
    lump(k, kx + 1, ky + 1, 3, 3, "T", "R", "t")
    over(g, k)
    k = B.new()
    lump(k, kx - 1, ky - 1, 3, 3, "T", "R", "t")
    over(g, k)
    patch(g, kx - 3, ky - 2, ".R\nR.")  # a gleam on the knob
    return g


# ================================================================ idle (stance: witch 0; tall, the cudgel up before her)
U = (0, 3)    # at idle her head and body sit 3 px lower on the gown: the heroes' height


def idle():
    g = B.new()
    over(g, hair_back(U))
    # her far arm reaching out ahead of her, the twig fingers spread
    over(g, arm([(60, 47), (65, 53), (70, 52)]))
    t = B.new()
    patch(t, 69, 47, TWIGS)
    over(g, t)
    over(g, body(U))
    over(g, neck(U))
    over(g, face(U))
    over(g, fringe(U))
    # the near arm down and forward to the cudgel, raised before her, the knob up and forward
    over(g, arm([(50, 47), (52, 57), (60, 59)]))
    over(g, cudgel((57, 67), (72, 33)))
    f = B.new()
    patch(f, 59, 56, FIST)
    over(g, f)
    return K.finish(g, [(26, 82), (24, 84), (30, 78)])


# ================================================================ attack (stance: witch 3; the blow forward)
OB = (6, 5)   # her body, leaning into the blow
OH = (9, 7)   # her head, forward over it
FLYING = [(29, 18, -160, 7), (24, 31, 175, 7), (31, 44, 160, 6)]   # leaves torn loose behind her
SWEPT = [(41, 24, -165, 8), (39, 33, 178, 8), (39, 42, 165, 8), (41, 52, 150, 7)]   # her leaves thrown back


def trail(g):
    """The blow's path, a green crescent from over her head down to the knob: nature's power in the wood."""
    pts = [(54, 11), (63, 9), (72, 10), (80, 15), (86, 22), (90, 30), (93, 40), (93, 50), (92, 58), (90, 63)]
    for (a, b) in zip(pts, pts[1:]):
        for (x, y) in B.line_pts(a[0], a[1], b[0], b[1]):
            dx, dy = 62 - x, 48 - y
            n = (dx * dx + dy * dy) ** .5
            for k, key in enumerate("GKL"):
                xx, yy = round(x + dx / n * k), round(y + dy / n * k)
                if B.inside(xx, yy) and g[yy][xx] == ".":
                    g[yy][xx] = key
    return g


def attack():
    g = B.new()
    trail(g)
    over(g, leaves(FLYING))
    over(g, leaves(SWEPT))
    over(g, hair_back(OH))
    over(g, body(OB, attack=True))
    over(g, neck(OB))
    over(g, face(OH))
    over(g, fringe(OH))
    # both hands on the cudgel, brought down in front of her, the knob low and forward
    over(g, arm([(67, 49), (73, 55), (78, 59)]))
    over(g, cudgel((72, 56), (89, 70)))
    over(g, arm([(56, 50), (64, 58), (73, 59)]))
    for x, y in ((76, 58), (72, 57)):
        f = B.new()
        patch(f, x, y, FIST)
        over(g, f)
    return K.finish(g, [(16, 82), (14, 86), (20, 80)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("dryad", frames, PAL)
