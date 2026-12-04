"""The torchbearer's attack-scene sprite (96x96), first draft (D-375; approved by default, D-379): the Breached
Hollow's ranged attacker, one of Kareth Varn's skeleton soldiers who have been lighting the Hollow's torches; Fire
Spit and Entangle. Drawn from its approved map sprite (tools/art-map/mon_torchbearer.py), on the skeleton soldier as
the map sprite is (ch2_skeleton_soldier: the helm, the skull, the mail, the arms and the legs, imported): the
silhouette is a lit torch held high above the helm, pitch-wrapped, its flame in the Burning Lieutenant's fire
colours; the other hand hangs empty. No sword, no shield. Shining Force II's skeleton (enemies/skeleton.png, battle
frames 0 and 4) gives only the scale and the stance: standing at idle, lunging in the attack, where the torch is
thrust at the heroes and spits a gout of fire. Facing right, as SF2's enemies stand; the export mirrors it. Method:
ch2_kit.py.

    python3 -I ch2_torchbearer.py                    # writes out/ch2-torchbearer-battle.png
    python3 -I ch2_torchbearer.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch2_kit as K  # noqa: E402
import ch2_skeleton_soldier as SS  # noqa: E402
from ch2_kit import over, stroke, patch  # noqa: E402

# 14 colours, ink included, on the Mega Drive's 8 levels: the soldier's bone, iron, rust (also the torch's wood) and
# ember (also the flame's orange), the hot core and white heart, and the Lieutenant's fire red for the flame's edge.
PAL = {k: SS.PAL[k] for k in "#XWBbjMmnRrEY"}
PAL.update({"Q": 0xCC2244})  # the flame's red edge (the Lieutenant's fire red)
BASE_FRAMES = {"idle": (K.ENEMIES + "skeleton", 0), "attack": (K.ENEMIES + "skeleton", 4)}
NAME = "Torchbearer"
NOTE = [
    "D-375: the Breached Hollow's ranged attacker, Kareth's soldiers who've been lighting the Hollow's torches; Fire Spit and Entangle. From its approved",
    "map sprite, on the soldier's body: a pitch-wrapped torch held high above the helm, its flame in the Lieutenant's fire colours; the other hand empty.",
    "Idle: the torch raised. Attack: it lunges and thrusts the torch at the heroes, the flame spitting a gout of fire ahead of it.",
]


def flames(tongues):
    """Tongues of fire, each placed by hand as a shape: a red outer tongue, an ember one inside it, a yellow core."""
    g = B.new()
    for pts in tongues:
        B.fill(g, B.poly_pts(pts), "Q")
        cx = sum(x for x, _ in pts) / len(pts)
        cy = sum(y for _, y in pts) / len(pts)
        B.fill(g, B.poly_pts([(x + (cx - x) * .35, y + (cy - y) * .35 + 1) for x, y in pts]), "E")
        B.fill(g, B.poly_pts([(x + (cx - x) * .65, y + (cy - y) * .65 + 2) for x, y in pts]), "Y")
    return g


def torch(butt, head, tongues):
    """The torch: a 3 px shaft of the rust's wood from the butt to the head, the pitch-soaked wrapping at its head
    (dark, with a band of bone-shade cord), and the flame's tongues over it."""
    g = stroke([butt, head], 3, "R", None, "r")
    hx, hy = head
    patch(g, hx - 2, hy - 1, "jjjjj\njbbbj\njjjjj\n.jjj.")
    over(g, flames(tongues))
    return g


# The empty hand, open and hanging: bony fingers parted by deep lines
HAND = """
.BWB.
BBBBb
BjBjb
BjBjb
.j.j.
"""


# ================================================================ idle (stance: skeleton 0; the torch held high)
def idle():
    g = B.new()
    over(g, SS.leg((56, 64), (60, 75), (62, 85), (58, 85)))
    over(g, SS.leg((46, 64), (43, 75), (41, 85), (36, 85)))
    # the far arm hanging empty at his side
    over(g, SS.arm((63, 44), (66, 54), (67, 62)))
    f = B.new()
    patch(f, 65, 61, HAND)
    over(g, f)
    over(g, SS.head())
    over(g, SS.torso())
    over(g, SS.sleeve(SS.SLEEVE_FAR))
    over(g, SS.skull())
    over(g, SS.helm())
    # the near arm raised, the torch held high above the helm's brim
    over(g, torch((35, 34), (35, 14), [[(29, 13), (28, 5), (31, 8), (33, 0), (36, 5), (39, 1), (40, 8), (42, 13)],
                                       [(31, 12), (34, 4), (37, 12)]]))
    over(g, SS.arm((40, 44), (31, 37), (34, 28)))
    f = B.new()
    patch(f, 33, 24, SS.FIST)
    over(g, f)
    over(g, SS.sleeve(SS.SLEEVE_NEAR))
    return K.finish(g, [(33, 71), (31, 73), (35, 69)])


# ================================================================ attack (stance: skeleton 4; the torch thrust, the spit)
def attack():
    g = B.new()
    # the far arm swung back, empty
    over(g, SS.arm((60, 47), (54, 56), (46, 58)))
    f = B.new()
    patch(f, 42, 56, HAND)
    over(g, f)
    over(g, SS.leg((54, 68), (45, 77), (36, 84), (31, 85), SS.FOOT_TOE))
    over(g, SS.leg((62, 68), (70, 77), (71, 85), (67, 85)))
    over(g, SS.head((11, 5), SS.SKULL_OPEN))
    over(g, SS.torso(SS.LEAN))
    over(g, SS.sleeve(SS.lean_pts(SS.SLEEVE_FAR, 10, 10, dy=4)))
    over(g, SS.skull((11, 5), SS.SKULL_OPEN))
    over(g, SS.helm((11, 5)))
    # the near arm thrust forward, the torch levelled at the heroes, its flame blown ahead
    over(g, torch((66, 50), (79, 40), [[(78, 36), (84, 31), (83, 35), (90, 32), (87, 38), (92, 40), (84, 43), (79, 43)]]))
    over(g, SS.arm((52, 48), (61, 50), (68, 46)))
    f = B.new()
    patch(f, 66, 44, SS.FIST)
    over(g, f)
    over(g, SS.sleeve(SS.lean_pts(SS.SLEEVE_NEAR, 12, 12, dy=4)))
    # the spat gout of fire flying ahead
    over(g, flames([[(86, 26), (90, 22), (95, 24), (95, 29), (90, 30)]]))
    return K.finish(g, [(30, 77), (28, 79), (33, 75)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("torchbearer", frames, PAL)
