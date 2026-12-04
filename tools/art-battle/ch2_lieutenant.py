"""The Burning Lieutenant's attack-scene sprite (96x96), first draft (D-373; approved by default, D-379): the Braided
Spear's elite, a burning, regenerating skeleton officer; Sword Slash, Flame Sphere and Rekindle. Drawn from its
approved map sprite, pass 2 (tools/art-map/mon_lieutenant.py), on the skeleton soldier's bones (ch2_skeleton_soldier:
the skull, the arms and the legs, imported): a legionnaire's bronze helm with a crimson transverse crest, fire
licking up behind it, the fire burning inside him and glowing between his ribs (Rekindle), a crimson sash and a
skirt of crimson strips, bronze greaves, a burning sword in one hand and a small flame sphere in the other. Shining
Force II's skeleton (enemies/skeleton.png, battle frames 0 and 4) gives only the scale and the stance, as for the
soldier: standing with the sword up at idle, lunging into a cut in the attack. The art id is `lieutenant`. Facing
right, as SF2's enemies stand; the export mirrors it. Method: ch2_kit.py.

    python3 -I ch2_lieutenant.py                    # writes out/ch2-lieutenant-battle.png
    python3 -I ch2_lieutenant.py idle 30 10 70 50   # ruled ASCII of a box of one frame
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

# 12 colours, ink included, on the Mega Drive's 8 levels: the soldier's bone, the map sprite's bronze and crimson
# snapped to the 8 levels, and the fire in three (the soldier's ember and hot core, and a white heart).
PAL = {k: SS.PAL[k] for k in "#XWBbjEY"}
PAL.update({
    "H": 0xCCAA44,  # bronze
    "h": 0x884422,  # bronze, shade
    "R": 0xCC2244,  # the crest, the sash, the fire's red
    "r": 0x662222,  # crimson, shade
})
BASE_FRAMES = {"idle": (K.ENEMIES + "skeleton", 0), "attack": (K.ENEMIES + "skeleton", 4)}
BONE = SS.BONE
FIRE = ("X", "Y", "E", "R")
NAME = "Burning Lieutenant"
NOTE = [
    "D-373: the Braided Spear's elite, a burning, regenerating skeleton officer; Sword Slash, Flame Sphere, Rekindle. From its approved map sprite (pass 2),",
    "on the soldier's bones: a bronze legionnaire's helm with a crimson transverse crest, fire licking up behind it and glowing between his ribs, a crimson",
    "sash and skirt of strips, bronze greaves, a burning sword and a small flame sphere. Idle: the sword up, the sphere held out. Attack: a lunging cut.",
]
mv = SS.mv


# ================================================================ fire
def flames(tongues, o=(0, 0)):
    """Tongues of fire, each placed by hand as a shape: a red outer tongue, an ember one inside it, a yellow core."""
    g = B.new()
    for pts in tongues:
        pts = mv(pts, o)
        B.fill(g, B.poly_pts(pts), "R")
        cx = sum(x for x, _ in pts) / len(pts)
        cy = sum(y for _, y in pts) / len(pts)
        inner = [(x + (cx - x) * .35, y + (cy - y) * .35 + 1) for x, y in pts]
        B.fill(g, B.poly_pts(inner), "E")
        core = [(x + (cx - x) * .65, y + (cy - y) * .65 + 2) for x, y in pts]
        B.fill(g, B.poly_pts(core), "Y")
    return g


BACK_FIRE = [[(33, 30), (31, 18), (35, 22), (35, 8), (40, 17), (43, 28)],
             [(62, 27), (65, 14), (68, 19), (71, 5), (73, 18), (72, 29)],
             [(45, 12), (47, 3), (50, 7), (53, 0), (56, 6), (59, 3), (60, 12)]]


def sphere(cx, cy, r=4):
    """The flame sphere: a ball of fire placed by hand, the white heart, the yellow, the ember and a red rim, and
    licks of flame off its top."""
    g = flames([[(cx - 3, cy - r), (cx - 1, cy - r - 5), (cx + 1, cy - r - 1), (cx + 3, cy - r - 6), (cx + 4, cy - r)]])
    B.fill(g, B.ellipse_pts(cx, cy, r + 1, r + 1), "R")
    B.fill(g, B.ellipse_pts(cx, cy, r, r), "E")
    B.fill(g, B.ellipse_pts(cx - .5, cy - .5, r - 1.5, r - 1.5), "Y")
    B.fill(g, B.ellipse_pts(cx - 1, cy - 1, 1.3, 1.3), "X")
    return g


def fire_sword(hilt, tip, guard_half=4):
    """The burning sword, as the soldier's sword: the blade a 4 px stroke (the yellow core, a white-hot edge, an ember
    edge), flames licking off its back edge, a bronze crossguard and grip."""
    hx, hy = hilt
    tx, ty = tip
    dx, dy = tx - hx, ty - hy
    n = max(1, (dx * dx + dy * dy) ** .5)
    ux, uy = dx / n, dy / n
    g = B.new()
    gx, gy = -uy, ux
    licks = []
    for t in (0.3, 0.55, 0.8):
        bx, by = hx + dx * t, hy + dy * t
        licks.append([(bx + gx * 2, by + gy * 2), (bx + gx * 7 - ux * 3, by + gy * 7 - uy * 3), (bx + ux * 4, by + uy * 4)])
    over(g, flames([[(round(x), round(y)) for x, y in p] for p in licks]))
    over(g, stroke([hilt, tip], 4, "Y", "X", "E"))
    grip = stroke([(round(hx - ux * 2), round(hy - uy * 2)), (round(hx - ux * 7), round(hy - uy * 7))], 3, "h", "H", "h")
    over(g, grip)
    lump(g, round(hx - ux * 9), round(hy - uy * 9), 2, 2, "H", "Y", "h")
    guard = stroke([(round(hx + gx * guard_half), round(hy + gy * guard_half)),
                    (round(hx - gx * guard_half), round(hy - gy * guard_half))], 3, "H", "Y", "h")
    over(g, guard)
    return g


# ================================================================ the helm
# The legionnaire's helm: a bronze bowl lit on the crown, a neck guard flaring behind, a cheek guard down the side
# of the face, the brow band; the crimson crest across the top from side to side, its bristles drawn by hand
BOWL = [(44, 24), (45, 19), (49, 15), (55, 14), (61, 16), (64, 21), (65, 26), (60, 25), (50, 25)]
BOWL_SHAPES = [("Y", [(46, 19), (49, 16), (54, 15), (52, 17), (48, 20)]), ("h", [(62, 19), (65, 26), (60, 25), (63, 23)])]
NECK_GUARD = [(41, 25), (46, 24), (50, 26), (48, 30), (42, 31), (39, 29)]
CHEEK = [(56, 26), (61, 26), (62, 32), (60, 36), (57, 33)]
BROW = [(44, 24), (65, 25), (66, 27), (44, 27)]
CREST = [(38, 15), (42, 9), (49, 6), (55, 6), (61, 8), (67, 13), (64, 16), (55, 12), (46, 13), (41, 17)]
CREST_LINES = [[(42, 11), (44, 15)], [(46, 8), (47, 13)], [(50, 7), (50, 12)], [(54, 7), (54, 12)], [(58, 8), (57, 12)],
               [(62, 10), (60, 14)]]


def helm(o=(0, 0)):
    g = part(mv(NECK_GUARD, o), "H", [("h", mv([(39, 29), (42, 31), (48, 30), (46, 28)], o))])
    over(g, part(mv(BOWL, o), "H", [(k, mv(p, o)) for k, p in BOWL_SHAPES]))
    over(g, part(mv(BROW, o), "h", [("H", mv([(44, 24), (65, 25), (65, 26), (44, 25)], o))]))
    over(g, part(mv(CHEEK, o), "H", [("h", mv([(60, 30), (62, 32), (60, 36), (59, 33)], o))]))
    crest = part(mv(CREST, o), "R", [("r", mv([(41, 17), (46, 13), (55, 12), (64, 16), (60, 16), (50, 15)], o))])
    for ln in CREST_LINES:
        K.polyline(crest, mv(ln, o), "r", where=("R",))
    over(g, crest)
    return g


# ================================================================ the body
# The ribcage with the fire inside it: the soldier's ribs, but the gaps between them glow ember and yellow
RIBS_FIRE = """
....bjBjb.....
..bBBEWEBBb...
.bWWBEBEBWWb..
.jYYEEBEEYYj..
.bBBBEWEBBBb..
.bWBBEBEBBWb..
..jYYEBEYYj...
..bBBEWEBBb...
..bWBEBEBWb...
...jEEBEEj....
....bEBEb.....
.....jWj......
.....jBj......
"""
RIBS_AT = (44, 41)
PAULDRON = [(36, 41), (41, 38), (46, 39), (46, 44), (40, 46), (35, 45)]
PAULDRON_FAR = [(58, 39), (63, 38), (68, 41), (67, 45), (60, 44)]
SASH = [(42, 53), (52, 54), (62, 53), (62, 57), (52, 58), (42, 57)]
SKIRT = [(41, 57), (63, 56), (64, 66), (41, 67)]
SKIRT_STRIPS = [44, 48, 52, 56, 60]


def torso(o=(0, 0)):
    g = B.new()
    patch(g, RIBS_AT[0] + o[0], RIBS_AT[1] + o[1], RIBS_FIRE)
    skirt = part(mv(SKIRT, o), "R", [("r", mv([(41, 63), (64, 62), (64, 66), (41, 67)], o))])
    for x in SKIRT_STRIPS:
        K.polyline(skirt, mv([(x, 58), (x, 67)], o), "#", where=("R", "r"))
        skirt[57 + o[1]][x + 2 + o[0]] = "H"
    over(g, skirt)
    over(g, part(mv(SASH, o), "R", [("r", mv([(42, 56), (62, 56), (62, 57), (52, 58), (42, 57)], o))],
                 [("H", mv([(50, 55), (53, 55)], o))]))
    over(g, part(mv(PAULDRON_FAR, o), "H", [("h", mv([(66, 41), (68, 41), (67, 45), (64, 44)], o))]))
    over(g, part(mv(PAULDRON, o), "H", [("Y", mv([(36, 41), (41, 38), (46, 39), (41, 40)], o)),
                                        ("h", mv([(35, 45), (40, 46), (46, 44), (40, 44)], o))]))
    return g


def greave(knee, ankle, o=(0, 0)):
    """A bronze greave on the shin, lit down its front."""
    (kx, ky), (ax, ay) = knee, ankle
    pts = [(kx - 2, ky + 1), (kx + 3, ky + 1), (ax + 2, ay - 1), (ax - 2, ay - 1)]
    return part(mv(pts, o), "H", [("h", mv([(kx + 1, ky + 1), (kx + 3, ky + 1), (ax + 2, ay - 1), (ax, ay - 1)], o))])


# ================================================================ idle (stance: skeleton 0; the sword up, the sphere out)
def idle():
    g = B.new()
    over(g, flames(BACK_FIRE))
    over(g, SS.leg((57, 64), (60, 75), (62, 85), (58, 85)))
    over(g, greave((60, 75), (62, 85)))
    over(g, SS.leg((47, 64), (44, 75), (42, 85), (37, 85)))
    over(g, greave((44, 75), (42, 85)))
    over(g, torso())
    # the far arm held out toward the heroes, the flame sphere over the open hand
    over(g, SS.arm((63, 43), (70, 50), (76, 47)))
    over(g, sphere(78, 40))
    # the near arm: the burning sword upright before him
    over(g, SS.arm((40, 44), (35, 55), (31, 50)))
    over(g, fire_sword((30, 44), (27, 13)))
    f = B.new()
    patch(f, 28, 45, SS.FIST)
    over(g, f)
    over(g, SS.skull())
    over(g, helm())
    # the eyes burn: the skull's ember sockets lit yellow-white
    return K.finish(g, [(34, 71), (32, 73), (36, 69)])


# ================================================================ attack (stance: skeleton 4; the lunging cut)
O = (10, 4)


def attack():
    g = B.new()
    over(g, flames([[(x - 6, y) for x, y in p] for p in BACK_FIRE], O))
    # the far arm swung back, the sphere trailing fire behind
    over(g, SS.arm((63 + O[0], 44 + O[1]), (60, 40), (52, 36)))
    over(g, sphere(48, 32, 3))
    over(g, SS.leg((54, 68), (45, 77), (36, 84), (31, 85), SS.FOOT_TOE))
    over(g, greave((45, 77), (37, 84)))
    over(g, SS.leg((62, 68), (70, 77), (71, 85), (67, 85)))
    over(g, greave((70, 77), (71, 85)))
    over(g, torso(O))
    over(g, SS.skull((11, 5), SS.SKULL_OPEN))
    over(g, helm((11, 5)))
    # the sword arm thrown forward, the burning blade driven down at the heroes
    over(g, SS.arm((52, 48), (62, 51), (71, 52)))
    over(g, fire_sword((74, 53), (90, 77), 4))
    f = B.new()
    patch(f, 69, 50, SS.FIST)
    over(g, f)
    return K.finish(g, [(30, 77), (28, 79), (33, 75)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("lieutenant", frames, PAL)
