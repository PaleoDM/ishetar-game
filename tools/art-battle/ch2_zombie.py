"""The zombie's attack-scene sprite (96x96), first draft (D-366; approved by default, D-379): fight 1's tank, one of
Kareth Varn's soldiers who didn't rot down to bone. Drawn from its approved map sprite (tools/art-map/mon_zombie.py):
a hulking, hunched corpse in dusky mauve flesh blotched with green rot, the skeleton soldier's dented half-helm
(ch2_skeleton_soldier.helm, imported) and his rusted mail torn open on the belly, ember eyes, bared teeth, a broken
spear haft for Club Smash and a great fist hanging at the knee. Shining Force II's zombie (enemies/zombie.png,
battle frames 0 and 3) gives only the scale and the stance: hunched and heavy at idle, lurching forward in the attack.
Facing right, as SF2's enemies stand; the export mirrors it. Method: ch2_kit.py.

    python3 -I ch2_zombie.py                    # writes out/ch2-zombie-battle.png
    python3 -I ch2_zombie.py idle 30 10 70 50   # ruled ASCII of a box of one frame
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

# 14 colours, ink included, on the Mega Drive's 8 levels: the map sprite's dusky flesh in four steps and its rot,
# the soldier's iron, rust (the mail, the belt and the haft's wood), bone (the teeth, the splinters) and ember.
PAL = {
    "#": 0x000000,
    "F": 0xCCAAAA,  # flesh, lit
    "f": 0xAA8888,  # flesh
    "k": 0x886666,  # flesh, shade
    "d": 0x664444,  # flesh, deep: the creases, the bruising, the mouth
    "g": 0x888844,  # rot
    "W": SS.PAL["W"],  # the teeth; the haft's splinters
    "E": SS.PAL["E"], "Y": SS.PAL["Y"],
    "M": SS.PAL["M"], "m": SS.PAL["m"], "n": SS.PAL["n"],
    "R": SS.PAL["R"], "r": SS.PAL["r"],
}
BASE_FRAMES = {"idle": (K.ENEMIES + "zombie", 0), "attack": (K.ENEMIES + "zombie", 3)}
FLESH = ("F", "f", "k", "d", "g")
IRON = SS.IRON
NAME = "Zombie"
NOTE = [
    "D-366: fight 1's tank, one of Kareth's soldiers who didn't rot down to bone; Club Smash. From its approved map sprite: a hulking, hunched corpse in",
    "dusky mauve flesh blotched with rot, the soldier's dented half-helm and torn rusted mail, ember eyes, bared teeth, a broken spear haft, a great",
    "fist at the knee. Idle: hunched, the haft on the shoulder. Attack: it lurches in and brings the haft down in both hands.",
]
mv = SS.mv


def flesh(pts, lit=(), shade=(), lines=(), rot=()):
    """A mass of flesh: flat in the mid tone, its lit and shaded masses and its rot placed by hand, its creases and
    muscle breaks drawn in ink (SF2's)."""
    return part(pts, "f", [("F", p) for p in lit] + [("k", p) for p in shade] + [("g", p) for p in rot],
                [("#", ln) for ln in lines])


# ================================================================ the head, low between the shoulders
# The face under the brim: the brow's shadow, ember eyes sunk in bruised sockets, a broken nose, the lips rotted back
# off the teeth and the jaw hanging; FACE_OPEN gapes wider for the attack
FACE = """
dkkkkkkkkkkkkd
kFFkdEYdkFdEYk
kFkdEEEdkFdEEk
kFFkddkFFkkddk
kFFFFFfdFFFFk.
kfFFFFfddFFFk.
kfFdWWdWWdWWd.
kfFd#d#d#d#dd.
kkfdWdWWdWWdk.
.kkfddddddddk.
..kkkkkkkkkk..
"""
FACE_OPEN = """
dkkkkkkkkkkkkd
kFFkdEYdkFdEYk
kFkdEEYdkFdEYk
kFFkddkFFkkddk
kFFFFFfdFFFFk.
kfFdWWdWWdWWd.
kfFd########d.
kfFd########d.
kfFd########d.
kkfdWdWWdWWdk.
.kkfddddddddk.
..kkkkkkkkkk..
"""
FACE_AT = (52, 36)
HELM_O = (7, 9)


def head(o=(0, 0), face=FACE):
    g = B.new()
    patch(g, FACE_AT[0] + o[0], FACE_AT[1] + o[1], face)
    over(g, SS.helm((HELM_O[0] + o[0], HELM_O[1] + o[1])))
    return g


# ================================================================ the body
# The hulk: the back humped high behind the head, the chest heavy; flesh under the mail, the mail torn open in a
# ragged mouth over the belly where the rot shows; a rust belt low on the hips; the mail's skirt over the thighs
TORSO = [(33, 50), (35, 42), (41, 36), (49, 34), (58, 38), (66, 39), (72, 44), (73, 52), (71, 60), (70, 68),
         (60, 71), (48, 71), (39, 69), (34, 62)]
MAIL = [(33, 50), (35, 42), (41, 36), (49, 34), (58, 38), (66, 39), (72, 44), (73, 52), (71, 60), (69, 63),
        (66, 58), (63, 60), (61, 53), (58, 57), (55, 51), (51, 56), (48, 52), (46, 58), (42, 60), (40, 66), (35, 62)]
MAIL_SHAPES = [("M", [(35, 42), (41, 36), (49, 34), (55, 36), (48, 38), (41, 41), (36, 46)]),
               ("n", [(69, 46), (73, 52), (71, 60), (69, 63), (68, 55)])]
MAIL_ROWS = [[(34, 44), (50, 40), (72, 46)], [(33, 48), (52, 44), (73, 50)], [(33, 52), (50, 49), (73, 54)],
             [(34, 56), (46, 54)], [(66, 56), (72, 58)]]
MAIL_RUST = [("R", [(38, 46), (42, 45), (43, 49), (39, 50)]), ("r", [(62, 43), (65, 42), (66, 46), (63, 46)]),
             ("R", [(66, 52), (69, 51), (70, 55), (67, 55)]), ("r", [(45, 37), (48, 37), (47, 40)])]
BELLY_LIT = [[(48, 53), (51, 56), (55, 51), (58, 57), (61, 53), (63, 60), (52, 61), (46, 60)]]
BELLY_ROT = [[(52, 57), (56, 56), (57, 60), (53, 61)], [(44, 61), (47, 60), (47, 64), (44, 64)]]
BELT = [(36, 63), (52, 65), (71, 62), (71, 66), (52, 69), (36, 67)]
SKIRT = [(36, 66), (52, 68), (71, 65), (72, 72), (67, 70), (62, 74), (57, 71), (52, 75), (47, 71), (42, 74), (38, 70),
         (35, 72)]


def body(o=(0, 0)):
    g = flesh(mv(TORSO, o), [mv(p, o) for p in BELLY_LIT], [mv([(60, 64), (70, 61), (70, 68), (60, 70)], o)],
              [mv([(50, 58), (54, 60)], o), mv([(57, 61), (60, 63)], o), mv([(47, 62), (52, 63), (58, 62)], o)],
              [mv(p, o) for p in BELLY_ROT])
    mail = part(mv(MAIL, o), "m", [(k, mv(p, o)) for k, p in MAIL_SHAPES])
    for i, row in enumerate(MAIL_ROWS):
        K.polyline(mail, mv(row, o), "#" if i % 2 else "n", where=IRON)
        K.dotted(mail, mv([(x, y - 1) for x, y in row], o), "M", 3, i, where=("m",))
    for k, p in MAIL_RUST:
        B.fill(mail, B.poly_pts(mv(p, o)), k, where=IRON)
    over(g, mail)
    skirt = part(mv(SKIRT, o), "m", [("n", mv([(60, 68), (71, 65), (72, 72), (67, 70), (62, 74)], o))])
    K.polyline(skirt, mv([(36, 70), (52, 72), (71, 69)], o), "#", where=IRON)
    B.fill(skirt, B.poly_pts(mv([(44, 68), (48, 68), (48, 71)], o)), "R", where=IRON)
    over(g, skirt)
    over(g, part(mv(BELT, o), "r", [("R", mv([(36, 63), (52, 65), (71, 62), (71, 63), (52, 66), (36, 64)], o))]))
    return g


# ================================================================ the legs and the feet
FOOT = """
..ffFF....
.kffffFF..
kfffffffFf
kkdkdkdkkk
"""


def leg(pts, foot_at, lit, shade, knee):
    g = flesh(pts, [lit], [shade], [knee])
    f = B.new()
    patch(f, foot_at[0], foot_at[1], FOOT)
    over(g, f)
    return g


# ================================================================ the arms, the fist and the haft
FIST = """
..kfFFk..
.kfFFFFk.
kfFdFdFfk
kfFdFdFfk
kffdfdffk
.kkfffkk.
..kkkkk..
"""


def haft(butt, top):
    """The broken spear haft: a 4 px stroke of the rust's wood (dark along the far side), its top snapped off in a
    splintered end of bone-white."""
    g = stroke([butt, top], 4, "R", None, "r")
    tx, ty = top
    patch(g, tx - 2, ty - 2, "W.W\n.WW\nRWR")
    return g


# ================================================================ idle (stance: zombie 0; hunched, the haft shouldered)
NEAR_UPPER = [(36, 40), (44, 41), (42, 50), (36, 56), (31, 52), (32, 45)]
NEAR_FORE = [(31, 52), (36, 56), (41, 52), (44, 46), (39, 44), (34, 48)]
FAR_UPPER = [(64, 40), (71, 42), (75, 50), (75, 58), (69, 58), (67, 49)]
FAR_FORE = [(69, 57), (75, 57), (76, 65), (74, 70), (69, 69), (68, 62)]


def idle():
    g = B.new()
    # the haft on the shoulder, slanting back behind the head; drawn first so the arm and the hump cover it
    over(g, haft((45, 60), (27, 14)))
    over(g, leg([(56, 68), (66, 67), (67, 75), (68, 81), (68, 86), (60, 86), (60, 79), (58, 74)], (59, 84),
                [(57, 68), (64, 68), (63, 72), (58, 72)], [(66, 70), (67, 75), (68, 85), (66, 85)], [(61, 77), (65, 77)]))
    over(g, leg([(40, 68), (50, 68), (49, 75), (47, 81), (47, 86), (39, 86), (40, 79), (39, 74)], (37, 84),
                [(41, 68), (48, 68), (47, 72), (41, 72)], [(46, 74), (49, 74), (47, 85), (45, 85)], [(42, 77), (46, 77)]))
    over(g, body())
    over(g, head())
    # the far arm hanging long, the great fist at the knee
    over(g, flesh(FAR_UPPER, [[(64, 40), (71, 42), (72, 46), (66, 45)]], [[(73, 50), (75, 50), (75, 58), (72, 58)]], [[(70, 52), (72, 55)]]))
    over(g, flesh(FAR_FORE, [[(69, 57), (75, 57), (74, 60), (69, 60)]], [[(74, 62), (76, 65), (74, 70), (72, 66)]], [],
                  [[(70, 62), (72, 61), (73, 64), (70, 65)]]))
    f = B.new()
    patch(f, 68, 67, FIST)
    over(g, f)
    # the near arm: the elbow down at its side, the forearm up, the fist round the haft at the chest
    over(g, flesh(NEAR_UPPER, [[(36, 40), (44, 41), (43, 44), (36, 44)]], [[(31, 52), (34, 48), (36, 56)]],
                  [[(38, 47), (40, 50)]], [[(38, 42), (41, 42), (41, 45), (38, 45)]]))
    over(g, flesh(NEAR_FORE, [[(34, 48), (39, 44), (44, 46), (40, 48)]], [[(31, 52), (36, 56), (38, 53)]]))
    f = B.new()
    patch(f, 37, 43, FIST)
    over(g, f)
    return K.finish(g, [(33, 73), (31, 75), (35, 71)])


# ================================================================ attack (stance: zombie 3; it lurches in and smashes)
O = (6, 5)
HEAD_A = (13, 5)


def attack():
    g = B.new()
    # the back leg dragged behind, the front leg planted forward
    over(g, leg([(46, 72), (55, 72), (52, 78), (45, 83), (42, 86), (34, 86), (37, 81), (43, 76)], (31, 84),
                [(47, 72), (54, 72), (52, 75), (47, 75)], [(48, 79), (52, 78), (45, 85), (42, 85)], [(45, 78), (49, 78)]))
    over(g, leg([(62, 72), (72, 71), (74, 77), (75, 81), (75, 86), (67, 86), (67, 80), (64, 76)], (66, 84),
                [(63, 72), (70, 72), (70, 75), (64, 75)], [(73, 74), (74, 77), (75, 85), (73, 85)], [(68, 78), (72, 78)]))
    over(g, body(O))
    # the head thrust out ahead of the hump, the jaw gaping
    over(g, head(HEAD_A, FACE_OPEN))
    # the far arm swung down ahead of him to the haft
    over(g, flesh([(70, 47), (78, 48), (84, 56), (85, 63), (79, 63), (74, 55)], [[(70, 47), (78, 48), (80, 51), (72, 50)]],
                  [[(83, 56), (85, 63), (82, 63)]], [[(78, 55), (80, 57)]]))
    # the haft brought down at the heroes, its splintered end leading
    over(g, haft((70, 55), (94, 73)))
    # the near arm swung across from the shoulder, low under the face, to the haft
    over(g, flesh([(46, 50), (55, 47), (64, 52), (74, 58), (77, 64), (71, 66), (61, 61), (51, 58), (45, 55)],
                  [[(46, 50), (55, 47), (64, 52), (70, 55), (60, 54), (50, 53)]], [[(61, 61), (71, 66), (68, 62)]],
                  [[(58, 54), (61, 56)]], [[(50, 52), (53, 51), (54, 54), (51, 55)]]))
    f = B.new()
    patch(f, 72, 59, FIST)
    patch(f, 79, 58, FIST)
    over(g, f)
    return K.finish(g, [(30, 79), (28, 81), (33, 77)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("zombie", frames, PAL)
