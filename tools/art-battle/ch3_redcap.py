"""The Redcap's attack-scene sprite (96x96), pass 1 (DRAFT, not wired; D-431, D-436 to D-438): melee, heavy, with Sword
Slash, four in every one of Chapter 3's five fights. Drawn from its approved map sprite, pass 2 (tools/art-map/
mon_redcap.py, D-446): a squat, heavy fae under a tall blood-red cap; ashen grey-green skin, glowing red eyes under
grey brows slanting down to the nose, a wide black maw with four white fangs, grey tufts of hair; broad hunched
shoulders rising beside the head, thick arms and big fists, a barrel chest in a leather jerkin, short thick legs in
big iron boots; a scythe slanted across his body, the blade standing up behind his shoulder. Shining Force II's dark
dwarf (enemies/dark-dwarf.png, battle frames 0 and 4) gives only the scale and the stance: squat with the weapon up
at idle, the big downward sweep in the attack. Facing right, as SF2's enemies stand; the export mirrors it. Method:
ch3_bkit.py (Chapter 2's).

    python3 -I ch3_redcap.py                    # writes out/ch3-redcap-battle.png
    python3 -I ch3_redcap.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch3_bkit as K  # noqa: E402
from ch3_bkit import over, part, stroke, patch, lump, mv  # noqa: E402

# 14 colours, ink included, on the Mega Drive's 8 levels: the map sprite's blood-red cap in three steps (its lit red
# also the eyes' glow), the ashen skin in three, the grey of the hair and fangs with the shared white, the jerkin's
# leather in three (its light the scythe's haft), the iron in two.
PAL = {
    "#": 0x000000,
    "P": 0xEE4444,  # the cap, lit; the eyes' glow
    "R": 0xCC2222,  # the cap, blood red
    "r": 0x882222,  # the cap in shade
    "K": 0xCCCCAA,  # skin, lit
    "S": 0xAAAA88,  # skin, ashen
    "s": 0x668866,  # skin in shade
    "H": 0xCCCCCC,  # grey hair and brows
    "W": 0xEEEEEE,  # the fangs; iron's shine
    "w": 0xCC8844,  # the leather's light; the scythe's haft
    "T": 0x886644,  # the jerkin's leather; the haft in shade
    "t": 0x443322,  # leather in shade, the belt
    "I": 0xAAAAAA,  # iron: the boots, the blade; the hair in shade
    "i": 0x444466,  # iron in shade, the soles
}
BASE_FRAMES = {"idle": (K.ENEMIES + "dark-dwarf", 0), "attack": (K.ENEMIES + "dark-dwarf", 4)}
NAME = "Redcap"
NOTE = [
    "D-431: melee, heavy, Sword Slash; four in every fight. From its approved map sprite (pass 2): the tall blood-red cap, ashen skin, red eyes under",
    "slanting grey brows, a wide black maw with four fangs, broad hunched shoulders, thick arms and big fists, a leather jerkin, iron boots, the scythe.",
    "Idle: planted on his boots, the scythe slanted across him, its blade up behind his shoulder. Attack: he lunges and sweeps the blade down in front.",
]
GUESSES = [
    "Sword Slash drawn as a scythe sweep (the map sprite's weapon); a pale arc marks the blade's path, like the dark dwarf's axe trail.",
    "The cap's tip flops back over his shoulder, as tall as his head and body's squatness allows: about a quarter of his height.",
]


# ================================================================ the head and the cap
HEAD = [(41, 35), (45, 30), (56, 29), (62, 33), (64, 40), (62, 47), (55, 51), (46, 50), (41, 45)]
HEAD_LIT = [[(42, 34), (45, 30), (56, 29), (61, 32), (55, 33), (47, 34)]]
HEAD_SHADE = [[(41, 43), (46, 49), (55, 50), (60, 47), (52, 47), (45, 45)]]
# the face, turned to the heroes (right): the grey brows slanting down to the nose, the glowing eyes, the nose's bump,
# the wide black maw with four fangs
FACE = """
.HHH.....HHH..
..HHH#..#HHH..
...#PP##PP#...
....#PP.PP#...
.......sKKs#..
..............
.############.
.#WW######WW#.
.#W########W#.
.##W######W##.
..#WW####WW#..
...########...
"""
FACE_AT = (49, 33)
TUFTS = """
HH..
HIH.
IHH.
.HI.
.I..
"""


def head(o=(0, 0)):
    g = part(mv(HEAD, o), "S", [("K", mv(p, o)) for p in HEAD_LIT] + [("s", mv(p, o)) for p in HEAD_SHADE])
    patch(g, FACE_AT[0] + o[0], FACE_AT[1] + o[1], FACE)
    patch(g, 38 + o[0], 37 + o[1], TUFTS)
    return g


# the cap: a brim band round the head, then a tall cone leaning back, its tip flopping over behind him
BRIM = [(39, 30), (42, 25), (50, 23), (59, 24), (64, 28), (63, 32), (56, 29), (48, 29), (41, 32)]
BRIM_LIT = [[(40, 29), (42, 25), (50, 23), (58, 24), (52, 26), (44, 27)]]
BRIM_SHADE = [[(42, 30), (56, 28), (63, 30), (63, 32), (56, 30), (41, 32)]]
CAP = [(41, 27), (60, 26), (57, 19), (52, 13), (45, 9), (37, 8), (30, 10), (26, 14), (25, 18), (28, 19), (30, 15),
       (34, 14), (38, 18), (40, 23)]
CAP_LIT = [[(41, 26), (40, 23), (38, 18), (34, 14), (30, 15), (28, 18), (27, 14), (31, 11), (37, 10), (42, 12), (40, 16),
            (43, 22), (45, 26)]]
CAP_SHADE = [[(52, 26), (60, 26), (57, 19), (52, 13), (48, 11), (51, 17), (54, 22)]]
CAP_CREASES = [[(36, 12), (39, 14)], [(46, 17), (49, 22)]]


def cap(o=(0, 0)):
    g = part(mv(CAP, o), "R", [("P", mv(p, o)) for p in CAP_LIT] + [("r", mv(p, o)) for p in CAP_SHADE],
             [("r", mv(ln, o)) for ln in CAP_CREASES])
    over(g, part(mv(BRIM, o), "R", [("P", mv(p, o)) for p in BRIM_LIT] + [("r", mv(p, o)) for p in BRIM_SHADE]))
    return g


# ================================================================ the body
# the barrel chest in its leather jerkin, the shoulders hunched up beside the head; laced down the front, belted
TORSO = [(33, 50), (36, 42), (44, 40), (60, 40), (68, 42), (71, 50), (70, 62), (67, 73), (37, 73), (33, 63)]
TORSO_LIT = [[(34, 49), (36, 42), (44, 40), (60, 40), (68, 42), (69, 47), (61, 44), (45, 44), (37, 49)]]
TORSO_SHADE = [[(63, 56), (70, 55), (70, 62), (67, 73), (62, 73), (65, 64)], [(34, 62), (37, 73), (41, 73), (37, 64)]]
LACES = [[(56, 50), (55, 55), (56, 60), (55, 64)]]
BELT = [(36, 66), (68, 66), (68, 70), (36, 70)]
HEM = [(37, 70), (67, 70), (66, 76), (63, 74), (60, 77), (57, 74), (54, 77), (51, 74), (48, 77), (45, 74), (42, 77),
       (39, 74)]


def body(o=(0, 0)):
    g = part(mv(TORSO, o), "T", [("w", mv(p, o)) for p in TORSO_LIT] + [("t", mv(p, o)) for p in TORSO_SHADE],
             [("t", mv(ln, o)) for ln in LACES])
    over(g, part(mv(HEM, o), "T", [("t", mv([(37, 72), (67, 72), (66, 76), (39, 74)], (0, 0)))]))
    over(g, part(mv(BELT, o), "t", [("I", mv([(51, 66), (56, 66), (56, 70), (51, 70)], (0, 0)))],
                 [("W", mv([(51, 66), (55, 66)], (0, 0)))]))
    return g


# ================================================================ the limbs, fists and boots
FIST = """
.KKKS.
KSSSSs
SS#S#s
SSSSSs
.sssss
"""
BOOT = """
...WWIII.....
..WIIIIIIi...
.WIIIIIIIIIi.
WIIIIIIIIIIIi
IIIIIIIIIIIIi
iiiiiiiiiiiii
"""


def limb(pts, w, o=(0, 0)):
    return stroke(mv(pts, o), w, "S", "K", "s")


def arm(shoulder, elbow, hand, fist_at, o=(0, 0)):
    g = limb([shoulder, elbow], 8, o)
    over(g, limb([elbow, hand], 7, o))
    lump(g, elbow[0] + o[0], elbow[1] + o[1], 3, 3, "S", "K", "s")
    f = B.new()
    patch(f, fist_at[0] + o[0], fist_at[1] + o[1], FIST)
    over(g, f)
    return g


def leg(hip, knee, foot, boot_at, o=(0, 0)):
    g = limb([hip, knee], 10, o)
    over(g, limb([knee, foot], 9, o))
    f = B.new()
    patch(f, boot_at[0] + o[0], boot_at[1] + o[1], BOOT)
    over(g, f)
    return g


# ================================================================ the scythe
def snath(a, b):
    """The scythe's wooden snath: a 3 px stroke, lit along its top."""
    return stroke([a, b], 3, "w", "w", "T")


def blade(pts, w0=6):
    """The scythe's blade through hand-chosen points, tapering from w0 px at the snath to its point: iron, its spine
    in shade, its edge bright."""
    g = B.new()
    n = len(pts) - 1
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        w = max(1, round(w0 - (w0 - 1) * (i + 1) / n))
        over(g, stroke([a, b], w if w % 2 else w + 1, "I", "W", "i"))
    return g


# ================================================================ idle (stance: dark dwarf 0; the scythe slanted across him)
def idle():
    g = B.new()
    # the blade standing up behind his left shoulder, out to the side, and the snath's top end behind him
    over(g, blade([(30, 20), (24, 15), (16, 14), (9, 17), (5, 22)], 6))
    over(g, snath((30, 20), (40, 40)))
    # the legs, short and thick, planted wide on the big boots
    over(g, leg((44, 71), (42, 78), (41, 82), (33, 81)))
    over(g, leg((60, 71), (62, 78), (63, 82), (56, 81)))
    over(g, body())
    # the far arm (his left) down to its fist at his chest, on the snath
    over(g, arm((38, 47), (32, 57), (42, 57), (40, 54)))
    over(g, snath((40, 40), (66, 86)))
    over(g, head())
    over(g, cap())
    # the near arm (his right) across to the snath low at his belly
    over(g, arm((66, 47), (72, 58), (60, 66), (56, 63)))
    return K.finish(g, [(28, 74), (26, 76), (30, 72)])


# ================================================================ attack (stance: dark dwarf 4; the sweep down in front)
O = (8, 4)


def arc(g):
    """The blade's path, a pale crescent from over his head down to the front (the dark dwarf's axe trail)."""
    pts = [(58, 9), (66, 10), (73, 13), (79, 18), (84, 25), (88, 33), (90, 41), (90, 49), (88, 57)]
    for (a, b) in zip(pts, pts[1:]):
        for (x, y) in B.line_pts(a[0], a[1], b[0], b[1]):
            for dx in range(0, 3):
                xx = x - dx
                if B.inside(xx, y) and g[y][xx] == ".":
                    g[y][xx] = "W" if dx == 0 else "H" if dx == 1 else "I"
    return g


def attack():
    g = B.new()
    arc(g)
    # the back leg driving off behind him, the front leg bent under the lunge
    over(g, leg((44, 72), (36, 78), (30, 82), (22, 81), (2, 0)))
    over(g, leg((62, 72), (70, 77), (70, 82), (63, 81), (2, 0)))
    over(g, body(O))
    over(g, head((O[0] + 3, O[1] + 3)))
    over(g, cap((O[0] + 3, O[1] + 3)))
    # the far arm reaching forward along the snath
    over(g, arm((70, 53), (78, 57), (82, 64), (78, 61)))
    # the snath swung forward and down under his chin, the blade hooked back under it, sweeping low in front
    over(g, snath((46, 54), (90, 71)))
    over(g, blade([(90, 71), (92, 77), (89, 83), (83, 87), (76, 88)], 6))
    # the near arm driving the snath, its fist at his belly
    over(g, arm((44, 53), (46, 64), (58, 62), (56, 58)))
    return K.finish(g, [(18, 74), (16, 78), (20, 72)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("redcap", frames, PAL)
