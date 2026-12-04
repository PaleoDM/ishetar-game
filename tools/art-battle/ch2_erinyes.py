"""The Erinyes's attack-scene sprite (96x96), first draft (D-378; approved by default, D-379): fight 5's boss, a winged
devil warrior with a sword and a bow; Sword Slash, Bow Shot and Hold, and Vessan's extra turn. Drawn from its approved
map sprite (tools/art-map/mon_erinyes.py): crimson skin and yellow eyes, dark hair to the shoulders under a gold
circlet, swept-back horns, black iron armour trimmed in gold (gold pauldrons, a plain cuirass, a gold belt, tassets),
broad grey feathered wings, a raised sword and a gilded bow. Shining Force II's harpy queen (enemies/harpy-queen.png,
battle frames 0 and 3) gives only the scale and the stance: hovering with the wings spread at idle, diving in with
the wings swept up in the attack, where the sword cuts down at the heroes. Facing right, as SF2's enemies stand; the
export mirrors it. Method: ch2_kit.py.

    python3 -I ch2_erinyes.py                    # writes out/ch2-erinyes-battle.png
    python3 -I ch2_erinyes.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch2_kit as K  # noqa: E402
from ch2_kit import over, part, stroke, patch, lump  # noqa: E402

# 14 colours, ink included, on the Mega Drive's 8 levels: the map sprite's palette snapped to the 8 levels (its lit
# iron and its feathers' mid fall on one tone, and its steel's mid on its feathers' light).
PAL = {
    "#": 0x000000,
    "S": 0xEE8866,  # skin, lit
    "s": 0xCC4444,  # skin
    "k": 0x662222,  # skin, shade; the lips
    "h": 0x222244,  # hair and horns; the iron's shade
    "H": 0x664466,  # hair and horns, lit
    "w": 0x666688,  # feathers; the iron, lit
    "W": 0xAAAACC,  # feathers, lit (the leading edges); the steel; the bowstring
    "v": 0x444466,  # feathers, shade; the splits between them
    "a": 0x444444,  # black iron
    "G": 0xEECC44,  # gold, lit
    "g": 0xAA8822,  # gold
    "X": 0xEEEEEE,  # the blade's edge, the glints
    "Y": 0xEEEE44,  # the eyes
}
BASE_FRAMES = {"idle": (K.ENEMIES + "harpy-queen", 0), "attack": (K.ENEMIES + "harpy-queen", 3)}
FEATHER = ("w", "W", "v")
IRON = ("a", "w", "h")
NAME = "Erinyes"
NOTE = [
    "D-378: fight 5's boss, a winged devil warrior with a sword and a bow; Sword Slash, Bow Shot, Hold, two turns a round. From its approved map sprite:",
    "crimson skin, yellow eyes, dark hair under a gold circlet, swept-back horns, black iron trimmed in gold, broad grey feathered wings, a sword and a",
    "gilded bow. Idle: hovering, the wings spread, the sword raised. Attack: she dives in, the wings swept up, the sword cutting down at the heroes.",
]


def mv(pts, o):
    return [(x + o[0], y + o[1]) for x, y in pts]


# ================================================================ the wings
def wing(pts, edge, splits, o=(0, 0)):
    """A feathered wing: its outline's points placed by hand (the leading edge from the shoulder to the tip, the
    trailing edge back in scallops), flat in the feathers' tone; the leading edge's band lit; the splits between the
    long feathers drawn by hand from the leading edge back to the trailing one, each an ink line with the shade on one
    side and a lit crest on the other, parted by ink as SF2 parts its pieces; a scalloped row of coverts under the leading edge."""
    g = part(mv(pts, o), "w")
    body = B.poly_pts(mv(pts, o))
    for ln in splits:
        K.polyline(g, mv([(x + 1, y) for x, y in ln], o), "v", where=FEATHER)
        K.polyline(g, mv([(x, y - 1) for x, y in ln], o), "W", where=("w",))
        K.polyline(g, mv(ln, o), "#", where=FEATHER)
    for a, b in zip(edge, edge[1:]):
        for dy in (0, 1, 2):
            B.fill(g, set(B.line_pts(a[0] + o[0], a[1] + o[1] + dy, b[0] + o[0], b[1] + o[1] + dy)) & body,
                   "W" if dy < 2 else "w")
        # the coverts: a scalloped row of the shade under the leading edge's band
        K.dotted(g, [(a[0] + o[0], a[1] + o[1] + 4), (b[0] + o[0], b[1] + o[1] + 4)], "v", 3, where=("w",))
    K.polyline(g, mv(edge, o), "W", where=FEATHER)
    return g


# idle: spread up and out behind her, as the map sprite's V
NEAR_WING = [(48, 42), (40, 32), (30, 21), (20, 12), (8, 5), (12, 13), (10, 18), (16, 23), (14, 30), (21, 34), (20, 41),
             (28, 44), (30, 50), (38, 51)]
NEAR_EDGE = [(48, 42), (40, 32), (30, 21), (20, 12), (8, 5)]
NEAR_SPLITS = [[(16, 10), (12, 16)], [(22, 14), (17, 23)], [(28, 19), (20, 33)], [(34, 25), (25, 42)], [(40, 32), (32, 49)],
               [(44, 38), (39, 50)]]
FAR_WING = [(60, 41), (67, 30), (75, 20), (84, 11), (93, 5), (90, 13), (93, 18), (86, 23), (89, 30), (81, 34), (83, 41),
            (75, 44), (74, 50), (66, 51)]
FAR_EDGE = [(60, 41), (67, 30), (75, 20), (84, 11), (93, 5)]
FAR_SPLITS = [[(87, 9), (90, 15)], [(81, 14), (86, 23)], [(76, 19), (84, 32)], [(71, 25), (79, 42)], [(66, 32), (73, 49)],
              [(62, 38), (67, 50)]]
# attack: both swept up and back as she dives
NEAR_WING_A = [(52, 46), (46, 34), (39, 22), (31, 11), (21, 2), (23, 9), (19, 12), (24, 18), (20, 23), (27, 28),
               (24, 34), (31, 38), (30, 45), (38, 48), (40, 55)]
NEAR_EDGE_A = [(52, 46), (46, 34), (39, 22), (31, 11), (21, 2)]
NEAR_SPLITS_A = [[(28, 8), (22, 13)], [(33, 14), (23, 21)], [(37, 20), (26, 30)], [(41, 27), (29, 38)], [(45, 34), (33, 46)],
                 [(49, 41), (40, 53)]]
FAR_WING_A = [(64, 44), (66, 32), (66, 20), (64, 8), (62, 0), (69, 5), (72, 4), (74, 12), (79, 13), (78, 21), (83, 24),
              (79, 31), (82, 36), (75, 40), (74, 48)]
FAR_EDGE_A = [(64, 44), (66, 32), (66, 20), (64, 8), (62, 0)]
FAR_SPLITS_A = [[(65, 8), (72, 9)], [(66, 15), (76, 17)], [(66, 22), (79, 26)], [(66, 29), (79, 34)], [(65, 36), (76, 42)]]


# ================================================================ the head
# The hair: a dark mass from the crown to the shoulders behind the face, its locks drawn by hand with the lit tone
HAIR = [(48, 20), (49, 15), (53, 12), (58, 11), (62, 13), (65, 17), (64, 20), (55, 18), (53, 24), (53, 30), (55, 36),
        (52, 39), (49, 36), (47, 39), (45, 34), (46, 27)]
HAIR_LOCKS = [[(50, 15), (48, 24), (47, 33)], [(52, 14), (50, 23), (50, 30), (51, 36)], [(55, 13), (52, 18)],
              [(59, 12), (62, 15)]]
# swept-back horns from the brow, lit along their tops
NEAR_HORN = [(53, 16), (49, 11), (44, 8), (39, 8), (35, 11), (34, 14), (37, 12), (41, 11), (45, 12), (49, 16)]
FAR_HORN = [(59, 13), (57, 8), (53, 5), (48, 5), (46, 7), (49, 7), (53, 9), (56, 13)]
# The face, three-quarter to the right under the circlet: the brow, a yellow eye and the far one at the edge, the
# nose, the mouth, the jaw; the circlet's gold band across the brow with a gem
FACE = """
GGGGgGGGGgGG.
gssSSSSSSSSs.
.ssSkkSSSkksk
.ssSYY#SSSY#s
.sssSSSSSSSsk
..ssSSSSSSSs.
..sssSSSSkSs.
...sssSkkSs..
....sssssss..
......kkkk...
"""
FACE_AT = (52, 16)
FACE_FURY = """
GGGGgGGGGgGG.
gssSSSSSSSSs.
.ssSk#SSS#ksk
.ssSYYYSSSYYs
.sssSSSSSSSsk
..ssSSSSSSSs.
..sssSk##kSs.
...sssk##ks..
....sssssss..
......kkkk...
"""


def head(o=(0, 0), face=FACE):
    g = part(mv(FAR_HORN, o), "h", [("H", mv(FAR_HORN[:4] + [(53, 7)], o))])
    hair = part(mv(HAIR, o), "h")
    for ln in HAIR_LOCKS:
        K.polyline(hair, mv(ln, o), "H", where=("h",))
    over(g, hair)
    f = B.new()
    patch(f, FACE_AT[0] + o[0], FACE_AT[1] + o[1], face)
    over(g, f)
    over(g, part(mv(NEAR_HORN, o), "h", [("H", mv(NEAR_HORN[:5] + [(44, 9)], o))]))
    return g


# ================================================================ the armour
NECK = [(54, 34), (59, 34), (59, 39), (54, 39)]
CUIRASS = [(44, 41), (50, 38), (61, 38), (67, 41), (67, 49), (64, 55), (62, 60), (49, 60), (46, 55), (44, 48)]
CUIRASS_SHAPES = [("w", [(45, 42), (50, 39), (55, 39), (53, 44), (48, 50), (45, 48)]),
                  ("h", [(64, 46), (67, 49), (64, 55), (62, 60), (60, 60), (62, 52)])]
PAULDRON_NEAR = [(39, 41), (45, 37), (50, 40), (49, 46), (41, 47)]
PAULDRON_FAR = [(61, 38), (67, 38), (71, 42), (70, 46), (64, 45)]
BELT = [(47, 58), (64, 57), (64, 61), (47, 62)]
TASSETS = [(46, 61), (65, 60), (67, 68), (63, 71), (59, 68), (55, 72), (51, 68), (47, 71), (44, 67)]


def armour(o=(0, 0)):
    g = part(mv(NECK, o), "s", [("k", mv([(54, 37), (59, 37), (59, 39), (54, 39)], o))])
    c = part(mv(CUIRASS, o), "a", [(k, mv(p, o)) for k, p in CUIRASS_SHAPES])
    K.polyline(c, mv([(55, 41), (55, 56)], o), "h", where=IRON)
    K.polyline(c, mv([(54, 41), (54, 55)], o), "w", where=IRON)
    K.polyline(c, mv([(47, 41), (52, 39), (60, 39), (65, 41)], o), "G", where=IRON)
    over(g, c)
    t = part(mv(TASSETS, o), "a", [("h", mv([(59, 64), (65, 60), (67, 68), (63, 71), (59, 68)], o))])
    for x in (51, 55, 59, 63):
        K.polyline(t, mv([(x, 62), (x, 70)], o), "#", where=IRON)
    K.dotted(t, mv([(45, 67), (51, 69), (55, 70), (59, 69), (66, 67)], o), "g", 2, where=IRON)
    over(g, t)
    over(g, part(mv(BELT, o), "g", [("G", mv([(47, 58), (64, 57), (64, 58), (47, 59)], o))]))
    over(g, part(mv(PAULDRON_FAR, o), "g", [("G", mv([(61, 38), (67, 38), (70, 41), (64, 41)], o))]))
    over(g, part(mv(PAULDRON_NEAR, o), "g", [("G", mv([(39, 41), (45, 37), (50, 40), (44, 41)], o))],
                 [("#", mv([(41, 44), (48, 43)], o))]))
    return g


# ================================================================ the limbs
def limb(pts, w, o=(0, 0)):
    return stroke(mv(pts, o), w, "s", "S", "k")


def leg(hip, knee, ankle, toe, o=(0, 0)):
    """A leg: the crimson thigh, a black iron greave from the knee down (lit along its front, gold at the knee), the
    foot pointed (she hovers)."""
    g = limb([hip, knee], 6, o)
    over(g, stroke(mv([knee, ankle], o), 5, "a", "w", "h"))
    over(g, stroke(mv([ankle, toe], o), 3, "a", "w", "h"))
    lump(g, knee[0] + o[0], knee[1] + o[1], 3, 2, "g", "G", "g")
    return g


FIST = """
.SSs.
SSSSk
SkSks
.sss.
"""


def arm(shoulder, elbow, wrist, fist_at, o=(0, 0)):
    g = limb([shoulder, elbow], 4, o)
    over(g, stroke(mv([elbow, wrist], o), 4, "a", "w", "h"))   # an iron vambrace on the forearm
    f = B.new()
    patch(f, fist_at[0] + o[0], fist_at[1] + o[1], FIST)
    over(g, f)
    return g


def sword(hilt, tip, guard_half=4):
    """Her sword: the blade a 4 px stroke (the white edge, the steel, the iron dark), a gold crossguard square to it, a
    gold grip and pommel."""
    hx, hy = hilt
    tx, ty = tip
    dx, dy = tx - hx, ty - hy
    n = max(1, (dx * dx + dy * dy) ** .5)
    ux, uy = dx / n, dy / n
    g = stroke([hilt, tip], 4, "W", "X", "v")
    over(g, stroke([(round(hx - ux * 2), round(hy - uy * 2)), (round(hx - ux * 7), round(hy - uy * 7))], 3, "g", "G", "g"))
    lump(g, round(hx - ux * 9), round(hy - uy * 9), 2, 2, "g", "G", "g")
    gx, gy = -uy, ux
    over(g, stroke([(round(hx + gx * guard_half), round(hy + gy * guard_half)),
                    (round(hx - gx * guard_half), round(hy - gy * guard_half))], 3, "g", "G", "g"))
    return g


def bow(limb_pts, string, grip):
    """The gilded bow: its limb a 3 px gold stroke through hand-chosen points, the string a line of the steel."""
    g = B.new()
    for a, b in zip(string, string[1:]):
        K.polyline(g, [a, b], "W")
    over(g, stroke(limb_pts, 3, "g", "G", "g"))
    gx, gy = grip
    B.fill(g, {(x, y) for x, y in B.ellipse_pts(gx, gy, 2.2, 3.2) if g[y][x] != "."}, "a")
    return g


# ================================================================ idle (stance: harpy queen 0; hovering, wings spread)
def idle():
    g = B.new()
    over(g, wing(FAR_WING, FAR_EDGE, FAR_SPLITS))
    over(g, wing(NEAR_WING, NEAR_EDGE, NEAR_SPLITS))
    # the legs hanging as she hovers, the toes pointed
    over(g, leg((59, 68), (61, 76), (60, 83), (62, 86)))
    over(g, leg((50, 68), (48, 76), (47, 83), (49, 86)))
    # the far arm down at her side, the gilded bow upright in its fist
    over(g, arm((66, 44), (71, 53), (73, 60), (71, 58)))
    over(g, bow([(71, 36), (75, 44), (77, 54), (77, 66), (75, 76), (71, 83)], [(71, 36), (71, 83)], (77, 60)))
    f = B.new()
    patch(f, 74, 58, FIST)
    over(g, f)
    over(g, armour())
    over(g, head())
    # the near arm raising the sword upright before the near wing
    over(g, arm((44, 44), (37, 53), (33, 48), (31, 46)))
    over(g, sword((32, 42), (29, 12)))
    f = B.new()
    patch(f, 30, 43, FIST)
    over(g, f)
    return K.finish(g, [(42, 64), (40, 66), (44, 62)])


# ================================================================ attack (stance: harpy queen 3; the dive and the cut)
O = (10, 6)


def attack():
    g = B.new()
    over(g, wing(FAR_WING_A, FAR_EDGE_A, FAR_SPLITS_A))
    over(g, wing(NEAR_WING_A, NEAR_EDGE_A, NEAR_SPLITS_A))
    # the legs trailing back behind the dive
    over(g, leg((66, 72), (60, 79), (52, 84), (47, 86)))
    over(g, leg((60, 73), (52, 77), (44, 81), (39, 83)))
    # the far arm drawn back with the bow
    over(g, arm((76, 50), (72, 58), (66, 63), (64, 61)))
    over(g, bow([(60, 52), (63, 58), (64, 64), (63, 70), (60, 76)], [(60, 52), (60, 76)], (64, 64)))
    over(g, armour(O))
    over(g, head((O[0] + 2, O[1]), FACE_FURY))
    # the near arm swung forward and down, the sword cutting at the heroes
    over(g, arm((54, 50), (64, 54), (73, 55), (71, 53)))
    over(g, sword((76, 56), (93, 78)))
    f = B.new()
    patch(f, 72, 53, FIST)
    over(g, f)
    return K.finish(g, [(44, 68), (42, 70), (46, 66)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("erinyes", frames, PAL)
