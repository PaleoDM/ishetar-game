"""The ghast's attack-scene sprite (96x96), first draft (D-372; approved by default, D-379): the Braided Spear's tank,
a ghoul that kept more of its mind; Bite its only attack. Drawn from its approved map sprite, pass 2
(tools/art-map/mon_ghast.py): upright, its head in a rusted mail coif with an open maw of fangs and ember eyes in the
face's opening, bruised violet skin, Kareth's tattered crimson cloak from the shoulders to the knees, both clawed
arms hanging heavy at its sides; under the cloak the soldiers' mail (ch2_skeleton_soldier.torso, imported, so the
Spear's dead read as one army). Shining Force II's zombie (enemies/zombie.png, battle frames 0 and 3) gives only the
scale and the stance: standing heavy at idle, lunging in the attack, where the coifed head drives forward with the
jaws gaping and both claws reach to seize. Facing right, as SF2's enemies stand; the export mirrors it. Method:
ch2_kit.py.

    python3 -I ch2_ghast.py                    # writes out/ch2-ghast-battle.png
    python3 -I ch2_ghast.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch2_kit as K  # noqa: E402
import ch2_skeleton_soldier as SS  # noqa: E402
from ch2_kit import over, part, stroke, patch, lump  # noqa: E402

# 13 colours, ink included, on the Mega Drive's 8 levels: the map sprite's bruised violet skin in three steps,
# the soldiers' iron (the coif and the mail) and rust, Kareth's crimson in three, the ember eyes and the white of the
# fangs and claws (X is the same white, for the mail's buckle).
PAL = {
    "#": 0x000000,
    "S": 0xEEAACC,  # skin, lit
    "s": 0xAA66AA,  # skin
    "k": 0x442266,  # skin, shade; the hollows
    "M": SS.PAL["M"], "m": SS.PAL["m"], "n": SS.PAL["n"],
    "O": SS.PAL["O"],  # rust, lit (the mail's buckle side)
    "P": 0xEE4444,  # crimson, lit
    "R": 0xAA2244,  # the banner's crimson; the mail's rust
    "r": 0x662222,  # crimson, dark; the open maw
    "E": SS.PAL["E"], "Y": SS.PAL["Y"],
    "W": 0xEEEEEE,  # the fangs, the claws
    "X": 0xEEEEEE,
}
BASE_FRAMES = {"idle": (K.ENEMIES + "zombie", 0), "attack": (K.ENEMIES + "zombie", 3)}
SKIN = ("S", "s", "k")
IRON = SS.IRON
CRIMSON = ("P", "R", "r")
NAME = "Ghast"
NOTE = [
    "D-372: the Braided Spear's tank, a ghoul that kept more of its mind; Bite. From its approved map sprite (pass 2): upright in a rusted mail coif, an",
    "open maw of fangs and ember eyes in its opening, bruised violet skin, Kareth's tattered crimson cloak, both clawed arms hanging heavy. Idle: standing",
    "heavy. Attack: it lunges, the coifed head driven forward with the jaws gaping, both claws reaching to seize.",
]
mv = SS.mv


def skin(pts, lit=(), shade=(), lines=(), o=(0, 0)):
    return part(mv(pts, o), "s", [("S", mv(p, o)) for p in lit] + [("k", mv(p, o)) for p in shade],
                [("#", mv(ln, o)) for ln in lines])


# ================================================================ the coifed head
# The coif: a hood of mail over the skull, the neck and the tops of the shoulders, its rings in sagging rows (ink and
# iron dark in turn, glints dabbed above), lit on the crown; the face's opening on the side toward the heroes
COIF = [(44, 28), (46, 20), (51, 15), (57, 14), (63, 16), (67, 22), (69, 30), (71, 40), (67, 46), (56, 47), (45, 46),
        (40, 43), (42, 35)]
COIF_LIT = [[(46, 20), (51, 15), (57, 14), (62, 16), (55, 18), (48, 23)]]
COIF_SHADE = [[(40, 43), (42, 35), (44, 38), (47, 45)]]
COIF_ROWS = [[(44, 24), (52, 20), (64, 21)], [(43, 28), (52, 24), (66, 26)], [(42, 32), (50, 29)], [(42, 36), (50, 33)],
             [(41, 40), (52, 38), (70, 39)], [(42, 44), (56, 42), (70, 43)]]
OPENING = [(55, 25), (62, 22), (68, 25), (70, 33), (68, 38), (60, 39), (55, 35), (54, 29)]
# The face in the opening: the brow, the ember eyes, and the maw open on its fangs
FACE = """
..kkkkkkkkk.
.kEYkSSkEYk.
.kEEkSSkEEk.
..ksSSSSsk..
.kWkWkWkWkWk
.krrrrrrrrrk
.krrrrrrrrrk
.kWkWkWkWkWk
..kkkkkkkkk.
"""
FACE_WIDE = """
..kkkkkkkkk.
.kEYkSSkEYk.
.kEYkSSkEYk.
..ksSSSSsk..
WkWkWkWkWkWk
krrrrrrrrrrr
krrrrrrrrrrr
krrrrrrrrrrr
krrrrrrrrrrr
WkWkWkWkWkWk
.kkkkkkkkkk.
"""
FACE_AT = (56, 27)


def coif(o=(0, 0), face=FACE):
    g = part(mv(COIF, o), "m", [("M", mv(p, o)) for p in COIF_LIT] + [("n", mv(p, o)) for p in COIF_SHADE])
    for i, row in enumerate(COIF_ROWS):
        K.polyline(g, mv(row, o), "#" if i % 2 else "n", where=IRON)
        K.dotted(g, mv([(x, y - 1) for x, y in row], o), "M", 3, i, where=("m",))
    B.fill(g, B.poly_pts(mv([(46, 40), (49, 39), (50, 42)], o)), "R", where=IRON)
    B.erase(g, B.poly_pts(mv(OPENING, o)))
    f = skin(OPENING, [[(55, 25), (62, 22), (68, 25), (62, 26)]], [], [], o)
    patch(f, FACE_AT[0] + o[0], FACE_AT[1] + o[1], face)
    over(g, f)
    return g


# ================================================================ the cloak
# Kareth's crimson from the shoulders, hanging behind and down both sides to the knees, its hem torn; lit on the
# shoulders, the folds falling from them
CLOAK = [(36, 44), (44, 40), (56, 39), (68, 40), (76, 44), (79, 56), (81, 72), (77, 69), (74, 77), (70, 70), (68, 62),
         (42, 62), (40, 70), (36, 77), (33, 70), (29, 74), (31, 58)]
CLOAK_LIT = [[(36, 44), (44, 40), (56, 39), (68, 40), (75, 44), (66, 43), (56, 42), (44, 44)]]
CLOAK_SHADE = [[(76, 50), (79, 56), (81, 72), (77, 69), (76, 60)], [(31, 58), (36, 50), (36, 66), (33, 70), (29, 74)]]
CLOAK_FOLDS = [[(39, 48), (35, 62), (33, 70)], [(74, 48), (76, 60), (77, 68)], [(71, 52), (72, 66)]]


def cloak(o=(0, 0), sweep=0):
    def s(p):
        return [(x - (sweep * (y - 44) // 30 if y > 44 else 0) + o[0], y + o[1]) for x, y in p]
    g = part(s(CLOAK), "R", [("P", s(p)) for p in CLOAK_LIT] + [("r", s(p)) for p in CLOAK_SHADE])
    for ln in CLOAK_FOLDS:
        K.polyline(g, s(ln), "#", where=CRIMSON)
        K.polyline(g, [(x + 1, y) for x, y in s(ln)], "r", where=("R", "P"))
    return g


# ================================================================ the limbs
CLAW = """
.sSSs.
sSSSSs
sSkSks
W.W.W.
W.W.W.
.W.W..
"""
CLAW_FWD = """
.ssSS..
sSSSSWW
sSSSs..
sSSSSWW
.sss...
..WWW..
"""
FOOT = """
..sSSs....
.sSSSSSs..
ksssssssWW
kk#k#k#kWW
"""


def arm(shoulder, elbow, hand, claw_at, claw=CLAW, o=(0, 0)):
    g = stroke(mv([shoulder, elbow], o), 6, "s", "S", "k")
    over(g, stroke(mv([elbow, hand], o), 5, "s", "S", "k"))
    lump(g, elbow[0] + o[0], elbow[1] + o[1], 3, 2, "s", "S", "k")
    f = B.new()
    patch(f, claw_at[0] + o[0], claw_at[1] + o[1], claw)
    over(g, f)
    return g


def leg(hip, knee, ankle, foot_at, o=(0, 0)):
    g = stroke(mv([hip, knee], o), 7, "s", "S", "k")
    over(g, stroke(mv([knee, ankle], o), 5, "s", "S", "k"))
    lump(g, knee[0] + o[0], knee[1] + o[1], 3, 2, "s", "S", "k")
    f = B.new()
    patch(f, foot_at[0] + o[0], foot_at[1] + o[1], FOOT)
    over(g, f)
    return g


# ================================================================ idle (stance: zombie 0; standing heavy)
def idle():
    g = B.new()
    over(g, cloak())
    over(g, leg((60, 64), (63, 75), (64, 85), (60, 85)))
    over(g, leg((48, 64), (46, 75), (45, 85), (40, 85)))
    over(g, SS.torso((0, -2, 0)))
    over(g, coif())
    # both arms hanging heavy at its sides, the claws at the knees
    over(g, arm((69, 46), (73, 58), (73, 67), (70, 66)))
    over(g, arm((42, 46), (38, 58), (38, 67), (35, 66)))
    return K.finish(g, [(33, 76), (31, 78), (35, 74)])


# ================================================================ attack (stance: zombie 3; the lunge and the bite)
LEAN = (12, 6, 5)
HEAD_A = (16, 9)


def attack():
    g = B.new()
    over(g, cloak((6, 5), 10))
    over(g, arm((74, 52), (80, 58), (87, 62), (85, 60), CLAW_FWD))
    over(g, leg((55, 69), (45, 77), (36, 85), (31, 85)))
    over(g, leg((66, 69), (74, 77), (74, 85), (70, 85)))
    over(g, SS.torso(LEAN))
    over(g, coif(HEAD_A, FACE_WIDE))
    over(g, arm((54, 52), (66, 54), (78, 50), (77, 47), CLAW_FWD))
    return K.finish(g, [(29, 80), (27, 82), (32, 78)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("ghast", frames, PAL)
