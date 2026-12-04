"""The ghoul's attack-scene sprite (96x96), first draft (D-370; approved by default, D-379): one of Kareth Varn's
banner dead at the Braided Spear, a fast melee glass cannon whose signature is Paralyzing Tongue. Drawn from its
approved map sprite, pass 2 (tools/art-map/mon_ghoul.py): a gaunt grave-green corpse up on its haunches, claws raised
either side of its head, yellow eyes under a heavy brow, bared teeth and a long red tongue lolling down its chest,
Kareth's crimson in a rag at its waist. Shining Force II's zombie (enemies/zombie.png, battle frames 0 and 3) gives
only the scale and the stance: hunched with the claws up at idle, lunging low in the attack, where the tongue lashes
out at the heroes. Facing right, as SF2's enemies stand; the export mirrors it. Method: ch2_kit.py.

    python3 -I ch2_ghoul.py                    # writes out/ch2-ghoul-battle.png
    python3 -I ch2_ghoul.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch2_kit as K  # noqa: E402
from ch2_kit import over, part, stroke, patch, lump  # noqa: E402

# 11 colours, ink included, on the Mega Drive's 8 levels: the map sprite's grave-green skin in four steps, Kareth's
# crimson in two (the archer's), the yellow eyes, the white of the teeth and claws, the tongue's pink.
PAL = {
    "#": 0x000000,
    "S": 0xCCEEAA,  # skin, lit
    "s": 0x88AA88,  # skin
    "k": 0x446644,  # skin, shade
    "d": 0x224422,  # skin, deep: the sockets, the mouth's dark
    "P": 0xEE4444,  # crimson, lit
    "R": 0xAA2244,  # the banner's crimson; the tongue's shade
    "r": 0x662222,  # crimson, dark; the open mouth
    "Y": 0xEEEE66,  # the eyes
    "W": 0xEEEEEE,  # the teeth, the claws
    "T": 0xEE6688,  # the tongue
}
BASE_FRAMES = {"idle": (K.ENEMIES + "zombie", 0), "attack": (K.ENEMIES + "zombie", 3)}
SKIN = ("S", "s", "k", "d")
NAME = "Ghoul"
NOTE = [
    "D-370: one of Kareth's banner dead at the Braided Spear, a fast melee glass cannon; Scratch and Paralyzing Tongue. From its approved map sprite: a",
    "gaunt grave-green corpse up on its haunches, claws raised either side of its head, yellow eyes, bared teeth, a long red tongue, a crimson rag. Idle:",
    "crouched to spring, the claws up. Attack: it lunges low and the tongue lashes out at the heroes, the near claw reaching under it.",
]


def mv(pts, o):
    return [(x + o[0], y + o[1]) for x, y in pts]


def skin(pts, lit=(), shade=(), lines=(), o=(0, 0)):
    """A mass of skin: flat in the mid tone, lit and shaded masses placed by hand, creases and the ribs' lines in ink."""
    return part(mv(pts, o), "s", [("S", mv(p, o)) for p in lit] + [("k", mv(p, o)) for p in shade],
                [("#", mv(ln, o)) for ln in lines])


def limb(pts, w, o=(0, 0)):
    return stroke(mv(pts, o), w, "s", "S", "k")


# ================================================================ the head
HEAD = [(48, 31), (52, 26), (58, 25), (64, 27), (68, 32), (68, 38), (65, 44), (58, 46), (52, 45), (48, 40)]
HEAD_LIT = [[(49, 30), (52, 26), (58, 25), (64, 27), (60, 28), (53, 29)]]
HEAD_SHADE = [[(48, 36), (48, 40), (52, 45), (58, 46), (54, 43), (50, 39)]]
# The face: the heavy brow, the yellow eyes deep under it, the slit nose, the mouth gaping on two rows of teeth
FACE = """
..####kk####.
.kdYYdkkdYYd.
..dYdkSSkdYd.
..kkkSSSSkkk.
....sS#Ss....
..#WWWWWWWW#.
..#rrTTTTrr#.
..#WrTTTTrW#.
...#WTTTTW#..
....#TTTT#...
"""
FACE_AT = (53, 30)
FACE_WIDE = """
..####kk####.
.kdYYdkkdYYd.
..dYYdSSdYYd.
..kkkSSSSkkk.
....sS#Ss....
..#WWWWWWWW#.
..#rrrrrrrr#.
..#rrTTTTTTT.
..#rrrrrrrr#.
..#WWWWWWWW#.
...########..
"""


def head(o=(0, 0), face=FACE):
    g = skin(HEAD, HEAD_LIT, HEAD_SHADE, [], o)
    patch(g, FACE_AT[0] + o[0], FACE_AT[1] + o[1], face)
    return g


def tongue(pts):
    """The long tongue: a 3 px stroke of the pink through hand-chosen points, shaded crimson along its far edge, its
    tip forked."""
    g = stroke(pts, 3, "T", None, "R")
    x, y = pts[-1]
    g[y][x] = "R"
    return g


# ================================================================ the body
# Hunched: the shoulders high and wide, the spine knuckled, the ribs drawn by hand, the belly hollow; the crimson
# rag knotted at the waist, hanging in tatters
TORSO = [(40, 44), (46, 39), (56, 40), (66, 39), (72, 43), (71, 50), (67, 56), (64, 62), (50, 63), (45, 58), (41, 51)]
TORSO_LIT = [[(40, 44), (46, 39), (56, 40), (66, 39), (71, 43), (62, 43), (52, 44), (44, 46)]]
TORSO_SHADE = [[(66, 52), (71, 50), (67, 56), (64, 62), (62, 58)], [(45, 58), (50, 63), (56, 63), (50, 60)]]
RIBS = [[(51, 48), (55, 49), (58, 48)], [(60, 48), (64, 49), (67, 48)], [(51, 51), (55, 52), (58, 51)],
        [(60, 51), (64, 52), (66, 51)], [(52, 54), (55, 55), (58, 54)], [(60, 54), (63, 55), (65, 54)]]
RAG = [(46, 60), (56, 61), (66, 60), (67, 64), (65, 70), (62, 66), (59, 72), (56, 67), (52, 71), (50, 66), (46, 68)]
RAG_LIT = [[(46, 60), (56, 61), (66, 60), (66, 62), (56, 63), (46, 62)]]
RAG_SHADE = [[(62, 64), (65, 70), (62, 66)], [(52, 66), (52, 71), (50, 66)]]


def body(o=(0, 0)):
    g = skin(TORSO, TORSO_LIT, TORSO_SHADE, RIBS, o)
    over(g, part(mv(RAG, o), "R", [("P", mv(p, o)) for p in RAG_LIT] + [("r", mv(p, o)) for p in RAG_SHADE]))
    return g


# ================================================================ the limbs, claws and feet
CLAW_UP = """
W..W..W
W..W.W.
WsSWsW.
sSsSsS.
sSSSSs.
.sSSs..
..ss...
"""
CLAW_FWD = """
....WWW
sSSSs..
sSSSSWWW
sSSSs..
.sssWWW
"""
FOOT = """
..sSSs....
.sSSSSs...
ksssssSsW.
kk#k#k#kWW
"""


def leg(hip, knee, ankle, foot_at, o=(0, 0)):
    g = limb([hip, knee], 6, o)
    over(g, limb([knee, ankle], 4, o))
    lump(g, knee[0] + o[0], knee[1] + o[1], 3, 2, "s", "S", "k")
    f = B.new()
    patch(f, foot_at[0] + o[0], foot_at[1] + o[1], FOOT)
    over(g, f)
    return g


def arm(shoulder, elbow, hand, claw_at, claw=CLAW_UP, o=(0, 0)):
    g = limb([shoulder, elbow], 5, o)
    over(g, limb([elbow, hand], 4, o))
    lump(g, elbow[0] + o[0], elbow[1] + o[1], 2, 2, "s", "S", "k")
    f = B.new()
    patch(f, claw_at[0] + o[0], claw_at[1] + o[1], claw)
    over(g, f)
    return g


# ================================================================ idle (stance: zombie 0; on its haunches, claws up)
def idle():
    g = B.new()
    # the far claw raised beside its head, behind the shoulder
    over(g, arm((68, 44), (79, 44), (77, 30), (74, 24)))
    # the legs bent wide under it, ready to spring
    over(g, leg((61, 64), (71, 73), (66, 84), (62, 84)))
    over(g, leg((48, 64), (37, 73), (42, 84), (37, 84)))
    over(g, body())
    over(g, head())
    # the tongue lolling over the lip and down the chest
    over(g, tongue([(60, 40), (61, 46), (59, 51), (61, 55)]))
    # the near claw raised beside its head
    over(g, arm((44, 44), (33, 46), (34, 31), (31, 24)))
    return K.finish(g, [(32, 74), (30, 76), (34, 72)])


# ================================================================ attack (stance: zombie 3; the lunge, the tongue lashes)
O = (12, 9)


def attack():
    g = B.new()
    # the far claw drawn back behind the shoulder
    over(g, arm((76, 54), (70, 46), (64, 38), (62, 33)))
    # the back leg driving off behind it, the front leg folded under
    over(g, leg((56, 72), (44, 76), (33, 84), (28, 84)))
    over(g, leg((70, 72), (78, 78), (72, 84), (68, 84)))
    over(g, body(O))
    over(g, head((O[0] + 4, O[1] + 2), FACE_WIDE))
    # the tongue lashed straight out at the heroes from the gaping mouth, rippling as it flies
    over(g, tongue([(79, 48), (84, 46), (88, 49), (92, 47), (95, 48)]))
    # the near claw reaching forward under the tongue
    over(g, arm((58, 54), (68, 60), (80, 58), (80, 55), CLAW_FWD))
    return K.finish(g, [(26, 74), (24, 76), (28, 72)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("ghoul", frames, PAL)
