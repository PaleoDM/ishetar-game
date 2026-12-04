"""The shieldbearer's attack-scene sprite (96x96), first draft (D-374; approved by default, D-379): the Breached
Hollow's tank, one of Kareth Varn's skeleton soldiers still guarding the farmhouses; Slam (a shield bash) and Shield
Ally. Drawn from its approved map sprite (tools/art-map/mon_shieldbearer.py), on the skeleton soldier as the map
sprite is (ch2_skeleton_soldier: the helm, the skull, the mail, the arms and the legs, imported): the shield is the
silhouette, a great heater shield in Kareth's crimson, iron-rimmed, an iron cross of bands and a boss, held square in
front so the skull peers over its top and only the helm, the eyes and the feet show. No sword: Slam is the shield.
Shining Force II's skeleton (enemies/skeleton.png, battle frames 0 and 4) gives only the scale and the stance:
standing square at idle, lunging in the attack, where the shield is turned and driven into the heroes. Facing right,
as SF2's enemies stand; the export mirrors it. Method: ch2_kit.py.

    python3 -I ch2_shieldbearer.py                    # writes out/ch2-shieldbearer-battle.png
    python3 -I ch2_shieldbearer.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch2_kit as K  # noqa: E402
import ch2_skeleton_soldier as SS  # noqa: E402
from ch2_kit import over, part, patch, lump  # noqa: E402

# 15 colours, ink included, on the Mega Drive's 8 levels: the soldier's bone, iron, rust and ember (the shield's
# dark shares the rust's dark), and the archer's crimson for the shield's face.
PAL = {k: SS.PAL[k] for k in "#XWBbjMmnRrEY"}
PAL.update({
    "P": 0xEE4444,  # crimson, lit
    "C": 0xAA2244,  # Kareth's crimson
})
BASE_FRAMES = {"idle": (K.ENEMIES + "skeleton", 0), "attack": (K.ENEMIES + "skeleton", 4)}
IRON = SS.IRON
CRIMSON = ("P", "C", "r")
NAME = "Shieldbearer"
NOTE = [
    "D-374: the Breached Hollow's tank, Kareth's soldiers still guarding the farmhouses; Slam (a shield bash) and Shield Ally. From its approved map sprite,",
    "on the soldier's body: a great heater shield in Kareth's crimson, iron-rimmed, an iron cross and boss, held square so the skull peers over it. No sword.",
    "Idle: square behind the shield. Attack: it lunges and drives the shield, turned on its edge, into the heroes.",
]
mv = SS.mv

# The heater's outline, placed by hand as fractions of its box (the flat top, the straight sides, the curves to the
# point), so the square face and the turned face are one shape
HEATER = [(0, 0), (1, 0), (1, .42), (.93, .62), (.78, .82), (.5, 1), (.22, .82), (.07, .62), (0, .42)]


def heater(x0, y0, w, h):
    return [(x0 + fx * w, y0 + fy * h) for fx, fy in HEATER]


def shield(x0, y0, w, h, edge=0):
    """The great shield, laid the SF2 way in parts each with its own ink ring: the iron rim (lit along its top, dark
    down its far side), the crimson field inside it (lit on its upper left, dark low on its right, gouged), the iron
    cross of bands over the field and the boss at the crossing; a nick in the rim; `edge` px of the rim's thickness
    shown down its right side when it is turned. The shape and the marks are placed by hand."""
    pts = heater(x0, y0, w, h)
    inner = [(x0 + 2 + fx * (w - 4), y0 + 2 + fy * (h - 4)) for fx, fy in HEATER]
    g = B.new()
    if edge:
        B.fill(g, B.poly_pts([(x + edge, y) for x, y in pts]), "n")
    rim = part(pts, "m", [("M", [(x0, y0), (x0 + w, y0), (x0 + w, y0 + 2), (x0, y0 + 2)]),
                          ("n", [(x0 + w * .7, y0 + h * .35), (x0 + w, y0 + h * .35), (x0 + w, y0 + h), (x0 + w * .5, y0 + h)])])
    over(g, rim)
    field = part(inner, "C", [("P", [(x0 + 2, y0 + 2), (x0 + w * .45, y0 + 2), (x0 + w * .3, y0 + h * .3), (x0 + 2, y0 + h * .5)]),
                              ("r", [(x0 + w, y0 + h * .4), (x0 + w * .93, y0 + h * .62), (x0 + w * .5, y0 + h),
                                     (x0 + w * .62, y0 + h * .7), (x0 + w * .85, y0 + h * .45)])])
    cx, cy = round(x0 + w * .5), round(y0 + h * .4)
    for dx, dy in ((-.3, .6), (-.25, .64), (.22, .2)):
        x, y = round(cx + dx * w), round(cy + dy * h * .5)
        if field[y][x] in CRIMSON:
            field[y][x] = "r"
            field[y + 1][x + 1] = "r"
    over(g, field)
    cross = B.new()
    band = (B.poly_pts([(cx - 1.5, y0 + 2), (cx + 1.5, y0 + 2), (cx + 1.5, y0 + h - 3), (cx - 1.5, y0 + h - 3)]) |
            B.poly_pts([(x0 + 2, cy - 1.5), (x0 + w - 2, cy - 1.5), (x0 + w - 2, cy + 1.5), (x0 + 2, cy + 1.5)]))
    band &= B.poly_pts(inner)
    B.fill(cross, band, "m")
    B.fill(cross, {(x, y) for x, y in band if (x - 1, y) not in band or (x, y - 1) not in band}, "M")
    B.fill(cross, {(x, y) for x, y in band if (x + 1, y) not in band and (x, y - 1) in band}, "n")
    lump(cross, cx, cy, 3, 3, "m", "M", "n")
    cross[cy - 1][cx - 1] = "X"
    over(g, cross)
    nx, ny = round(x0 + w), round(y0 + h * .2)
    g[ny][nx - 1] = "."
    g[ny + 1][nx - 1] = "."
    return g


# ================================================================ idle (stance: skeleton 0; square behind the shield)
def idle():
    g = B.new()
    over(g, SS.leg((56, 64), (60, 75), (62, 85), (58, 85)))
    over(g, SS.leg((46, 64), (43, 75), (41, 85), (36, 85)))
    over(g, SS.head())
    over(g, SS.torso())
    over(g, SS.skull())
    over(g, SS.helm())
    # the shield held square before him, its top under the skull's eyes; the near fist on its rim
    over(g, shield(37, 36, 31, 40))
    f = B.new()
    patch(f, 35, 50, SS.FIST)
    over(g, f)
    return K.finish(g, [(33, 71), (31, 73), (35, 69)])


# ================================================================ attack (stance: skeleton 4; the bash)
def attack():
    g = B.new()
    over(g, SS.leg((54, 68), (45, 77), (36, 84), (31, 85), SS.FOOT_TOE))
    over(g, SS.leg((62, 68), (70, 77), (71, 85), (67, 85)))
    over(g, SS.head((11, 5), SS.SKULL_OPEN))
    over(g, SS.torso(SS.LEAN))
    over(g, SS.sleeve(SS.lean_pts(SS.SLEEVE_FAR, 10, 10, dy=4)))
    over(g, SS.skull((11, 5), SS.SKULL_OPEN))
    over(g, SS.helm((11, 5)))
    # the near arm driving forward behind the shield
    over(g, SS.arm((52, 48), (62, 52), (70, 50)))
    # the shield turned on its edge and driven into the heroes, the full weight behind it
    over(g, shield(68, 34, 18, 42, edge=3))
    over(g, SS.sleeve(SS.lean_pts(SS.SLEEVE_NEAR, 12, 12, dy=4)))
    return K.finish(g, [(30, 79), (28, 81), (33, 77)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("shieldbearer", frames, PAL)
