"""The skeleton archer's attack-scene sprite (96x96), first draft (D-365; approved by default, D-379): Kareth Varn's
bowmen. Drawn from its approved map sprite (tools/art-map/mon_skeleton_archer.py), on the skeleton soldier's bones as
the map sprite is (ch2_skeleton_soldier.py: the skull, the arms and the legs, imported): Kareth's crimson in a peaked
hood and a ragged mantle, a sleeveless leather jerkin open on the ribs, a quiver on the back, a leather-wrapped
longbow. Shining Force II's death archer (enemies/death-archer.png, battle frames 0 and 3) gives only the scale and
the stance: standing with the bow lowered at idle, braced and aiming in the attack. Facing right, as SF2's enemies
stand; the export mirrors it. Method: ch2_kit.py.

    python3 -I ch2_skeleton_archer.py                    # writes out/ch2-skeleton-archer-battle.png
    python3 -I ch2_skeleton_archer.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch2_kit as K  # noqa: E402
import ch2_skeleton_soldier as SS  # noqa: E402
from ch2_kit import over, part, stroke, patch  # noqa: E402

# 14 colours, ink included, on the Mega Drive's 8 levels: the soldier's bone and ember, the map sprite's crimson and
# leather snapped to the 8 levels, and the shared white (the arrowhead's glint).
PAL = {k: SS.PAL[k] for k in "#XWBbjEY"}
PAL.update({
    "P": 0xEE4444,  # crimson, lit
    "C": 0xAA2244,  # crimson
    "D": 0x662222,  # crimson, dark
    "L": 0xAA8866,  # leather, lit; the bow
    "l": 0x886644,  # leather; the arrows' shafts
    "d": 0x442222,  # leather, dark
})
BASE_FRAMES = {"idle": (K.ENEMIES + "death-archer", 0), "attack": (K.ENEMIES + "death-archer", 3)}
BONE = SS.BONE
CRIMSON = ("P", "C", "D")
LEATHER = ("L", "l", "d")
NAME = "Skeleton Archer"
NOTE = [
    "D-365: Kareth Varn's bowmen, the ranged core of all four Red Vale fights; Bow Shot. From its approved map sprite, on the soldier's bones: a peaked",
    "crimson hood and ragged mantle, a leather jerkin open on the ribs, a quiver on the back, a longbow. Idle: the bow lowered in the far hand. Attack:",
    "braced wide, the far arm straight toward the heroes, the string drawn to the jaw and an arrow nocked level.",
]
mv = SS.mv


# ================================================================ the hood and the mantle
# The peaked hood: its back hangs behind the skull to the shoulders; its rim frames the face (drawn over the skull)
HOOD_BACK = [(42, 24), (44, 19), (48, 16), (53, 14), (58, 15), (62, 19), (63, 25), (62, 33), (58, 38), (44, 40),
             (38, 41), (39, 34), (40, 28)]
HOOD_BACK_SHAPES = [("P", [(44, 19), (48, 16), (53, 14), (58, 15), (55, 17), (49, 19), (45, 23)]),
                    ("D", [(38, 41), (39, 34), (41, 30), (43, 36), (46, 40)])]
HOOD_RIM = [(43, 25), (46, 21), (51, 19), (57, 20), (61, 24), (62, 27), (59, 25), (55, 23), (50, 23), (46, 25),
            (45, 30), (46, 36), (44, 38), (42, 33)]
HOOD_RIM_SHAPES = [("P", [(46, 21), (51, 19), (57, 20), (55, 21), (50, 21), (46, 23)])]
HOOD_FOLDS = [("D", [(50, 17), (47, 22)]), ("D", [(41, 32), (40, 38)]), ("D", [(57, 16), (60, 21)])]


def hood(o=(0, 0)):
    g = part(mv(HOOD_BACK, o), "C", [(k, mv(p, o)) for k, p in HOOD_BACK_SHAPES], [(k, mv(p, o)) for k, p in HOOD_FOLDS])
    return g


def hood_rim(o=(0, 0)):
    return part(mv(HOOD_RIM, o), "C", [(k, mv(p, o)) for k, p in HOOD_RIM_SHAPES])


# The mantle over the shoulders, its hem torn into points, lit along the shoulders, folds falling from the neck
MANTLE = [(36, 42), (41, 38), (51, 37), (60, 38), (66, 42), (67, 47), (64, 46), (62, 50), (59, 47), (55, 50), (51, 47),
          (47, 50), (43, 47), (39, 50), (37, 47), (34, 48)]
MANTLE_SHAPES = [("P", [(37, 42), (41, 39), (51, 38), (60, 39), (65, 42), (58, 41), (51, 40), (42, 41)]),
                 ("D", [(62, 45), (67, 47), (64, 46), (62, 50), (60, 47)])]
MANTLE_FOLDS = [("D", [(44, 42), (43, 47)]), ("D", [(51, 42), (51, 47)]), ("D", [(57, 42), (59, 47)]),
                ("D", [(39, 43), (37, 47)])]


def mantle(o=(0, 0)):
    return part(mv(MANTLE, o), "C", [(k, mv(p, o)) for k, p in MANTLE_SHAPES], [(k, mv(p, o)) for k, p in MANTLE_FOLDS])


# ================================================================ the ribs, the jerkin, the pelvis
# The ribcage between the jerkin's open halves: the spine down the middle, the ribs curving out from it, each lit on
# its top edge, the gaps deep; drawn by hand
RIBS = """
....bjBjb.....
..bBBjWjBBb...
.bWWBjBjBWWb..
.j##jjBjj##j..
.bBBBjWjBBBb..
.bWBBjBjBBWb..
..j##jBj##j...
..bBBjWjBBb...
..bWBjBjBWb...
...j#jBj#j....
....bjBjb.....
.....jWj......
.....jBj......
"""
RIBS_AT = (44, 46)
# the jerkin's two halves, open on the ribs: leather lit at the shoulders, dark at the hem, stitched down the edges
JERKIN_NEAR = [(37, 44), (44, 44), (45, 50), (44, 56), (45, 61), (38, 61), (37, 54)]
JERKIN_FAR = [(58, 44), (65, 44), (66, 52), (65, 61), (57, 61), (58, 55), (57, 50)]
BELT = [(38, 58), (65, 57), (65, 60), (38, 61)]
PELVIS = """
..bBBBjBjBBBb..
.bWBBBjWjBBBWb.
.bBBj#jBj#jBBb.
..bBj#.j.#jBb..
...bb.....bb...
"""
PELVIS_AT = (44, 60)


def jerkin(o=(0, 0)):
    g = B.new()
    patch(g, RIBS_AT[0] + o[0], RIBS_AT[1] + o[1], RIBS)
    p = B.new()
    patch(p, PELVIS_AT[0] + o[0], PELVIS_AT[1] + o[1], PELVIS)
    over(g, p)
    for pts in (JERKIN_NEAR, JERKIN_FAR):
        pts = mv(pts, o)
        x0, y0 = pts[0]
        half = part(pts, "l", [("L", [pts[0], pts[1], (pts[1][0], y0 + 3), (x0, y0 + 3)]),
                               ("d", [(x0 - 1, y0 + 13), (pts[1][0] + 2, y0 + 13), (pts[1][0] + 2, y0 + 18), (x0 - 1, y0 + 18)])])
        K.dotted(half, [(pts[1][0] - 1, y0 + 1), (pts[2][0] - 1, pts[2][1])] if pts is not None else [], "d", 2,
                 where=LEATHER)
        over(g, half)
    over(g, part(mv(BELT, o), "d", [("l", mv([(38, 58), (65, 57), (65, 58), (38, 59)], o))]))
    return g


# The quiver on his back, poking up past the near shoulder, three crimson-fletched arrows in it (its strap runs
# under the mantle)
QUIVER = [(34, 32), (39, 30), (44, 46), (39, 48)]
QUIVER_SHAPES = [("L", [(34, 32), (39, 30), (40, 33), (35, 35)]), ("d", [(41, 40), (44, 46), (39, 48), (38, 44)])]
FLETCH = """
.P..P.
PCP.CP.P
.CPCP.PC
..CCCCC.
"""
FLETCH_AT = (31, 26)
def quiver(o=(0, 0)):
    g = B.new()
    patch(g, FLETCH_AT[0] + o[0], FLETCH_AT[1] + o[1], FLETCH)
    over(g, part(mv(QUIVER, o), "l", [(k, mv(p, o)) for k, p in QUIVER_SHAPES],
                 [("d", mv([(36, 36), (41, 34)], o)), ("d", mv([(38, 42), (42, 40)], o))]))
    return g


# ================================================================ the bow and the arrow
def bow(limb, string, grip):
    """The longbow, code-drawn as the soldier's sword is: its limb a 3 px leather-wood stroke through the hand-chosen
    points (lit along the light side), a dark wrap at the grip, the string a 1 px line of bone from tip to tip (or to
    the drawing hand)."""
    g = B.new()
    for a, b in zip(string, string[1:]):
        K.polyline(g, [a, b], "B")
    over(g, stroke(limb, 3, "l", "L", "d"))
    gx, gy = grip
    B.fill(g, {(x, y) for x, y in B.ellipse_pts(gx, gy, 2.2, 3.2) if g[y][x] != "."}, "d")
    for tip in (limb[0], limb[-1]):
        g[tip[1]][tip[0]] = "W"
    return g


def arrow(nock, head):
    """An arrow: a leather shaft, crimson fletching at the nock, a bone-white head with a glint."""
    g = B.new()
    K.polyline(g, [nock, head], "l")
    hx, hy = head
    patch(g, hx - 1, hy - 1, "bW.\nbXW\nbW.")
    nx, ny = nock
    patch(g, nx, ny - 1, "PCP\n.l.\nCPC")
    return g


# ================================================================ idle (stance: death archer 0; the bow lowered)
def idle():
    g = B.new()
    over(g, quiver())
    over(g, hood())
    over(g, SS.leg((56, 64), (60, 75), (62, 85), (58, 85)))
    over(g, SS.leg((47, 64), (44, 75), (41, 85), (36, 85)))
    over(g, jerkin())
    # the far arm down at the side, the bow held upright in its fist
    over(g, SS.arm((62, 44), (66, 52), (70, 58)))
    over(g, bow([(68, 30), (72, 38), (74, 48), (74, 62), (72, 72), (68, 80)], [(68, 30), (68, 80)], (74, 58)))
    f = B.new()
    patch(f, 71, 56, SS.FIST)
    over(g, f)
    # the near arm hanging, an arrow ready in its fist, point down
    over(g, arrow((36, 54), (33, 74)))
    over(g, SS.arm((40, 44), (37, 54), (37, 61)))
    f = B.new()
    patch(f, 34, 60, SS.FIST)
    over(g, f)
    over(g, mantle())
    over(g, SS.skull())
    over(g, hood_rim())
    return K.finish(g, [(33, 71), (31, 73), (35, 69)])


# ================================================================ attack (stance: death archer 3; drawn and aiming)
O = (2, 1)


def attack():
    g = B.new()
    over(g, quiver(O))
    over(g, hood(O))
    # braced wide: the front leg forward and bent, the back leg straight behind
    over(g, SS.leg((57, 65), (65, 74), (68, 85), (65, 85)))
    over(g, SS.leg((49, 65), (42, 75), (36, 85), (31, 85)))
    over(g, jerkin(O))
    # the far arm straight out at the heroes, the bow upright in its fist; the string drawn back to the jaw
    over(g, SS.arm((63, 45), (72, 44), (80, 44)))
    nock = (54, 40)
    over(g, bow([(79, 17), (83, 25), (86, 36), (86, 52), (83, 63), (79, 71)], [(79, 17), nock, (79, 71)], (86, 44)))
    over(g, arrow(nock, (92, 41)))
    f = B.new()
    patch(f, 83, 42, SS.FIST)
    over(g, f)
    over(g, mantle(O))
    # the near arm drawing: the elbow cocked high behind, the fist at the jaw on the string
    over(g, SS.arm((44, 44), (36, 38), (51, 40)))
    over(g, SS.skull(O))
    over(g, hood_rim(O))
    f = B.new()
    patch(f, 51, 38, SS.FIST)
    over(g, f)
    return K.finish(g, [(29, 71), (27, 73), (31, 69)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("skeleton-archer", frames, PAL)
