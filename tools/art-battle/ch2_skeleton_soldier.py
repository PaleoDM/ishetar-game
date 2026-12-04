"""The skeleton soldier's attack-scene sprite (96x96), first draft (D-364; approved by default, D-379): one of Kareth
Varn's oath-bound soldiers, risen dead and still holding the line. Drawn from its approved map sprite
(tools/art-map/mon_skeleton_soldier.py): bone, a dented iron half-helm with a broad brim, ember eyes, a rusted mail
shirt to mid-thigh on a rust-dark belt, a sword in the right hand and a wooden shield on the left arm. Shining Force
II's skeleton (enemies/skeleton.png, battle frames 0 and 4) gives only the scale and the stance: standing square with
the sword up at idle, lunging into a forward cut in the attack. Facing right, as SF2's enemies stand; the export
mirrors it. Method: ch2_kit.py.

The body is shared, as the map sprites' is: the archer, shieldbearer, torchbearer and Burning Lieutenant build on
helm(), skull(), torso(), legs() and arm() here, so the Red Vale's dead read as one army.

    python3 -I ch2_skeleton_soldier.py                    # writes out/ch2-skeleton-soldier-battle.png
    python3 -I ch2_skeleton_soldier.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch2_kit as K  # noqa: E402
from ch2_kit import over, part, stroke, dotted, patch, lump  # noqa: E402

# 14 colours, ink included, every channel on the Mega Drive's 8 levels: the map sprite's bone, iron and rust snapped
# to the 8 levels, a deep bone for the sockets and partings, the ember of the eyes with its hot core, and the shared
# white for the blade's edge and the glints.
PAL = {
    "#": 0x000000,
    "X": 0xEEEEEE,  # the blade's edge; the glints
    "W": 0xEEEECC,  # bone, lit
    "B": 0xCCCCAA,  # bone
    "b": 0x888866,  # bone, shade
    "j": 0x444422,  # bone, deep: the sockets, the partings between the bones
    "M": 0xAAAACC,  # iron, lit
    "m": 0x8888AA,  # iron
    "n": 0x444466,  # iron, dark: the mail's rows, the dents
    "O": 0xCC6644,  # rust, lit; the shield's wood
    "R": 0xAA4422,  # rust
    "r": 0x662222,  # rust, dark; the belt and the grip
    "E": 0xEE8844,  # the ember eyes
    "Y": 0xEEEE66,  # the ember's hot core
}
BASE_FRAMES = {"idle": (K.ENEMIES + "skeleton", 0), "attack": (K.ENEMIES + "skeleton", 4)}
BONE = ("W", "B", "b", "j")
IRON = ("M", "m", "n")
RUST = ("O", "R", "r")
NAME = "Skeleton Soldier"
NOTE = [
    "D-364: one of Kareth Varn's oath-bound soldiers, the melee core of all four Red Vale fights; Sword Slash. From its approved map sprite: bone, a dented",
    "iron half-helm with a broad brim, ember eyes, rusted mail to mid-thigh, a sword and a wooden shield. Idle: square, the sword up, the shield forward.",
    "Attack: a lunging forward cut, the sword arm straight and the blade driven down at the heroes, the shield swung back, the jaw dropped.",
]


def mv(pts, o):
    return [(x + o[0], y + o[1]) for x, y in pts]


# ================================================================ the head
# The half-helm: a kettle hat, its dome lit on the crown, the broad brim seen a little from above (lit along its top
# edge, dark under it), two dents and a bloom of rust, each placed by hand
DOME = [(44, 23), (45, 19), (48, 16), (52, 15), (56, 16), (59, 18), (61, 23)]
DOME_SHAPES = [("M", [(45, 20), (47, 17), (51, 15), (54, 16), (50, 18), (46, 22)]),
               ("n", [(57, 18), (59, 18), (61, 23), (56, 23), (58, 21)])]
DOME_LINES = [("n", [(50, 20), (51, 21)]), ("n", [(55, 17), (56, 18)]), ("R", [(58, 21), (59, 22)]),
              ("M", [(52, 18), (53, 18)])]
BRIM = [(38, 25), (42, 23), (52, 22), (62, 23), (67, 25), (63, 27), (52, 27), (42, 27)]
BRIM_SHAPES = [("n", [(38, 26), (42, 27), (52, 27), (63, 27), (67, 25), (63, 26), (52, 26), (42, 26)])]
BRIM_LINES = [("M", [(40, 24), (44, 23), (52, 22), (58, 22)]), ("R", [(62, 24), (64, 25)]), ("n", [(46, 24), (47, 25)])]


def helm(o=(0, 0)):
    g = part(mv(DOME, o), "m", [(k, mv(p, o)) for k, p in DOME_SHAPES], [(k, mv(p, o)) for k, p in DOME_LINES])
    over(g, part(mv(BRIM, o), "m", [(k, mv(p, o)) for k, p in BRIM_SHAPES], [(k, mv(p, o)) for k, p in BRIM_LINES]))
    return g


# The skull under the brim, three-quarter to the right: the cranium's side on the left, the near socket, the nasal
# hole, the far socket at the face's edge, each socket deep with an ember eye and its hot core; the cheekbone, the
# teeth in two rows and the jaw. SKULL_OPEN drops the jaw for the attack.
SKULL = """
bbbbbbbbbbbbbbb
BBBBbjjjjBjjjBb
BBBbjjEYjBjEYjb
WBBbjEEEjBjEEjb
WBBBbjjjBBBjjB.
BBBBBBBBjjBBBB.
bBBBBBBjjjjBBB.
bBBBBBBBBBBBBB.
.bBBBj#X#X#X#B.
.bBBBbXBXBXBXB.
..bBBj#X#X#X#b.
...bbBBBBBBBb..
....bbbbbbbb...
"""
SKULL_OPEN = """
bbbbbbbbbbbbbbb
BBBBbjjjjBjjjBb
BBBbjjEYjBjEYjb
WBBbjEEYjBjEYjb
WBBBbjjjBBBjjB.
BBBBBBBBjjBBBB.
bBBBBBBjjjjBBB.
bBBBBBBBBBBBBB.
.bBBBj#X#X#X#B.
.bBBBj#######b.
..bBBj#######..
..bBBj#X#X#X#..
...bbBXBXBXBb..
....bbbbbbbb...
"""
SKULL_AT = (45, 26)


def skull(o=(0, 0), face=SKULL):
    g = B.new()
    patch(g, SKULL_AT[0] + o[0], SKULL_AT[1] + o[1], face)
    return g


# The neck: two vertebrae under the jaw, down into the mail's collar
NECK = """
.bWb.
bBBBb
.jjj.
bBWBb
.bbb.
"""
NECK_AT = (50, 36)


def head(o=(0, 0), face=SKULL):
    """The neck, the skull over it and the helm over that (each part's ring parts them)."""
    g = B.new()
    patch(g, NECK_AT[0] + o[0], NECK_AT[1] + o[1], NECK)
    over(g, skull(o, face))
    over(g, helm(o))
    return g


# ================================================================ the mail shirt
# To mid-thigh, its outline's points chosen by hand; lit along the shoulders, shaded down the far side; rows of
# rings drawn by hand as sagging lines of the dark with glints dabbed above them; rust in blooms placed by hand
TORSO = [(39, 40), (44, 38), (51, 37), (58, 38), (63, 40), (65, 46), (64, 53), (65, 60), (64, 66), (60, 65),
         (57, 67), (53, 65), (49, 67), (45, 65), (41, 67), (38, 64), (38, 58), (39, 52), (38, 46)]
TORSO_SHAPES = [("M", [(39, 41), (44, 38), (51, 37), (58, 38), (63, 40), (57, 41), (51, 40), (44, 41)]),
                ("n", [(61, 44), (65, 46), (64, 53), (65, 60), (64, 66), (61, 66), (62, 58), (61, 51)]),
                ("n", [(46, 38), (51, 37), (56, 38), (54, 40), (49, 40)])]
MAIL_ROWS = [43, 46, 49, 52, 58, 61, 64]
RUST_SPOTS = [("R", [(41, 46), (44, 45), (45, 48), (42, 49)]), ("r", [(42, 47), (43, 47), (43, 48)]),
              ("R", [(55, 58), (58, 57), (59, 60), (56, 61)]), ("r", [(47, 61), (49, 60), (50, 63), (47, 63)]),
              ("R", [(57, 43), (60, 42), (61, 45), (58, 45)]), ("R", [(45, 64), (47, 64), (46, 66)])]
BELT = [(38, 53), (51, 54), (65, 52), (65, 56), (51, 57), (38, 56)]
BELT_SHAPES = [("R", [(38, 53), (51, 54), (65, 52), (65, 53), (51, 55), (38, 54)])]
BUCKLE = """
nnnnn
nMXMn
nM#Mn
nnnnn
"""
BUCKLE_AT = (48, 53)
SLEEVE_NEAR = [(36, 42), (41, 39), (44, 43), (43, 48), (36, 48), (35, 45)]
SLEEVE_FAR = [(60, 40), (64, 40), (67, 43), (67, 48), (62, 48)]


def lean_pts(pts, dx_top, dx_bot, y_top=37, y_bot=67, dy=0):
    """The hand-placed outline leant into the blow: each point moved right by an amount that runs from dx_top at the
    shoulders to dx_bot at the hem (as bgrid.lean shears a figure)."""
    out = []
    for x, y in pts:
        t = min(1, max(0, (y - y_top) / (y_bot - y_top)))
        out.append((x + round(dx_top + (dx_bot - dx_top) * t), y + dy))
    return out


def torso(lean=(0, 0, 0), rust=True):
    """The mail shirt; lean = (dx at the shoulders, dx at the hem, dy)."""
    L = lambda p: lean_pts(p, lean[0], lean[1], dy=lean[2])  # noqa: E731
    g = part(L(TORSO), "m", [(k, L(p)) for k, p in TORSO_SHAPES])
    for i, y in enumerate(MAIL_ROWS):
        row = L([(37, y), (51, y + 1), (66, y)])
        K.polyline(g, row, "#" if i % 2 else "n", where=("m", "M", "n"))
        dotted(g, L([(37, y - 1), (51, y), (66, y - 1)]), "M", 3, i % 3, where=("m",))
    if rust:
        for k, p in RUST_SPOTS:
            B.fill(g, B.poly_pts(L(p)), k, where=IRON)
    belt = part(L(BELT), "r", [(k, L(p)) for k, p in BELT_SHAPES])
    bx, by = L([BUCKLE_AT])[0]
    patch(belt, bx, by, BUCKLE)
    over(g, belt)
    return g


def sleeve(pts):
    g = part(pts, "m", [("M", pts[:3] + [(pts[2][0] - 2, pts[2][1] + 2)]), ("n", pts[3:5] + [(pts[4][0] + 2, pts[4][1] - 2)])])
    K.polyline(g, [pts[0], (pts[0][0] + 4, pts[0][1] + 3), pts[3]], "n", where=("m", "M"))
    return g


# ================================================================ the bones
def bone(pts, w=3, knobs=(), part_line=False):
    """A limb's bones through joints chosen by hand: the shaft stroke (lit edge up, shaded edge down), a knob at each
    joint given (cx, cy, rx, ry), and for a forearm or shin a deep parting line down its middle (the two bones)."""
    g = stroke(pts, w, "B", "W", "b")
    for cx, cy, rx, ry in knobs:
        lump(g, cx, cy, rx, ry, "B", "W", "b")
    if part_line:
        a, b = pts[-2], pts[-1]
        mid = [(a[0] + (b[0] - a[0]) // 5, a[1] + (b[1] - a[1]) // 5), (b[0] - (b[0] - a[0]) // 5, b[1] - (b[1] - a[1]) // 5)]
        K.polyline(g, mid, "j", where=BONE)
    return g


# The bony foot, facing right: the heel, the arch and the toes splayed, lit on top; FOOT_TOE stands on its toes
FOOT = """
..bBBW....
.bBBBBWB..
bBBbBBBWBB
bjbjbjbjbb
"""
FOOT_TOE = """
.bBW...
.bBBW..
..bBBWB
..bjbjb
"""


def leg(hip, knee, ankle, foot_at, foot=FOOT):
    """Thigh, knee, shin and foot: the femur 4 px, a knob at the knee, the shin's two bones parted by a deep line."""
    g = bone([hip, knee], 4)
    over(g, bone([knee, ankle], 3, part_line=True))
    lump(g, knee[0], knee[1], 3, 2, "B", "W", "b")
    f = B.new()
    patch(f, foot_at[0], foot_at[1], foot)
    over(g, f)
    return g


# The bony fist round a grip: the knuckles lit on top, the fingers parted by deep lines
FIST = """
.WBB.
WBBBb
BjBjb
BBBBb
.bbb.
"""


def arm(shoulder, elbow, wrist, fist_at=None, fist=FIST):
    g = bone([shoulder, elbow], 3)
    over(g, bone([elbow, wrist], 3, part_line=True))
    lump(g, elbow[0], elbow[1], 2, 2, "B", "W", "b")
    if fist_at:
        f = B.new()
        patch(f, fist_at[0], fist_at[1], fist)
        over(g, f)
    return g


# ================================================================ the sword and the shield
def sword(hilt, tip, guard_half=4):
    """A soldier's sword, code-drawn as Lyra's mace is: the blade a 4 px stroke from the guard to the point (the white
    edge toward the light, the iron, the dark edge), a fuller line, an iron crossguard square to it, the rust-dark
    grip and an iron pommel. hilt is where the guard crosses the blade."""
    hx, hy = hilt
    tx, ty = tip
    dx, dy = tx - hx, ty - hy
    n = max(1, (dx * dx + dy * dy) ** .5)
    ux, uy = dx / n, dy / n
    g = stroke([hilt, tip], 4, "M", "X", "n")
    K.polyline(g, [(round(hx + ux * 3), round(hy + uy * 3)), (round(tx - ux * 6), round(ty - uy * 6))], "m", where=IRON + ("X",))
    grip = stroke([(round(hx - ux * 2), round(hy - uy * 2)), (round(hx - ux * 7), round(hy - uy * 7))], 3, "r", "R", "r")
    over(g, grip)
    lump(g, round(hx - ux * 9), round(hy - uy * 9), 2, 2, "m", "M", "n")
    gx, gy = -uy, ux
    guard = stroke([(round(hx + gx * guard_half), round(hy + gy * guard_half)),
                    (round(hx - gx * guard_half), round(hy - gy * guard_half))], 3, "m", "M", "n")
    over(g, guard)
    return g


# The shield: a round-topped heater of planks, held forward on the far arm; the wood lit on its upper left and dark
# low on the right, the planks parted by hand-drawn lines, an iron rim and an iron boss, a gouge and rust on the rim
SHIELD = [(60, 43), (64, 41), (69, 40), (74, 41), (77, 44), (77, 52), (75, 59), (70, 65), (68, 66), (65, 63), (61, 57),
          (59, 50)]
SHIELD_SHAPES = [("O", [(61, 44), (64, 42), (69, 41), (72, 42), (68, 45), (63, 50), (61, 52)]),
                 ("r", [(77, 50), (75, 59), (70, 65), (68, 66), (69, 61), (74, 55)])]
SHIELD_PLANKS = [[(64, 42), (63, 50), (65, 61)], [(69, 41), (68, 52), (68, 64)], [(73, 41), (73, 52), (71, 61)]]


def shield(o=(0, 0), boss=(68, 51)):
    pts = mv(SHIELD, o)
    g = part(pts, "R", [(k, mv(p, o)) for k, p in SHIELD_SHAPES])
    for ln in SHIELD_PLANKS:
        K.polyline(g, mv(ln, o), "#", where=RUST)
    rim = B.poly_pts(pts) - B.poly_pts([(x + (68 + o[0] - x) * 0.12, y + (53 + o[1] - y) * 0.12) for x, y in pts])
    B.fill(g, rim, "m")
    B.fill(g, {(x, y) for x, y in rim if y < 50 + o[1] and x < 70 + o[0]}, "M")
    B.fill(g, {(x, y) for x, y in rim if y > 57 + o[1]}, "n")
    b = (boss[0] + o[0], boss[1] + o[1])
    lump(g, b[0], b[1], 3, 3, "m", "M", "n")
    g[b[1] - 1][b[0] - 1] = "X"
    K.polyline(g, mv([(62, 55), (64, 57)], o), "r", where=RUST)
    K.polyline(g, mv([(75, 47), (76, 49)], o), "R", where=IRON)
    return g


# ================================================================ idle (stance: skeleton 0; the sword up, the shield forward)
def idle():
    g = B.new()
    # the far leg, then the near; the mail's hem over both thighs
    over(g, leg((56, 64), (60, 75), (62, 85), (58, 85)))
    over(g, leg((46, 64), (43, 75), (41, 85), (36, 85)))
    over(g, head())
    over(g, torso())
    over(g, sleeve(SLEEVE_FAR))
    # the sword arm, near: the elbow down at the side, the forearm up, the fist at the chest, the blade upright
    over(g, arm((40, 44), (35, 55), (31, 50)))
    over(g, sword((30, 44), (27, 13)))
    f = B.new()
    patch(f, 28, 45, FIST)
    over(g, f)
    over(g, sleeve(SLEEVE_NEAR))
    over(g, skull())
    over(g, helm())
    over(g, shield())
    return K.finish(g, [(33, 71), (31, 73), (35, 69)])


# ================================================================ attack (stance: skeleton 4; a lunging forward cut)
LEAN = (10, 5, 4)      # the shoulders 10 px forward, the hem 5, all 4 px lower


def attack():
    g = B.new()
    # the shield swung back behind him, seen past his shoulder
    over(g, shield((-26, 2), (68, 51)))
    # the back leg driven out behind on its toes, the front leg stepping in, bent
    over(g, leg((54, 68), (45, 77), (36, 84), (31, 85), FOOT_TOE))
    over(g, leg((62, 68), (70, 77), (71, 85), (67, 85)))
    over(g, head((11, 5), SKULL_OPEN))
    over(g, torso(LEAN))
    over(g, sleeve(lean_pts(SLEEVE_FAR, 10, 10, dy=4)))
    over(g, skull((11, 5), SKULL_OPEN))
    over(g, helm((11, 5)))
    # the sword arm thrown forward straight from the shoulder, the blade driven down at the heroes
    over(g, arm((52, 48), (62, 51), (71, 52)))
    over(g, sword((74, 53), (90, 77), 4))
    f = B.new()
    patch(f, 69, 50, FIST)
    over(g, f)
    over(g, sleeve(lean_pts(SLEEVE_NEAR, 12, 12, dy=4)))
    return K.finish(g, [(30, 77), (28, 79), (33, 75)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("skeleton-soldier", frames, PAL)
