"""The restless spirit's attack-scene sprite (96x96), first draft (D-367; approved by default, D-379): fight 1's caster,
the ghost of one of Kareth Varn's fallen, casting Arcane Bolt and Hold. Drawn from its approved map sprite
(tools/art-map/mon_restless_spirit.py): a pale soldier's ghost in spectral mint, the skeleton soldier's half-helm in
silhouette (ch2_skeleton_soldier's DOME and BRIM, redrawn in the ghost's tones), a gaunt wailing face with white
pinpoint eyes, one hand raised with a spell's spark, and below the waist no legs, only wisps. Shining Force II's dark
smoke (enemies/dark-smoke.png, battle frames 0 and 4) gives only the scale and the stance, as it did for Chapter 1's
divine wisp: hovering at idle, surging forward in the attack. Facing right, as SF2's enemies stand; the export
mirrors it. Method: ch2_kit.py.

Translucency is faked as the map sprite fakes it: the body darkens from a bright core to deep teal as it trails
away, the tail's outline is softened to the deep teal instead of ink, and the wisps' tips break into a checker of
see-through pixels in hand-placed patches.

    python3 -I ch2_restless_spirit.py                    # writes out/ch2-restless-spirit-battle.png
    python3 -I ch2_restless_spirit.py idle 30 10 70 50   # ruled ASCII of a box of one frame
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

# 7 colours, ink included, on the Mega Drive's 8 levels: the map sprite's spectral mint from the white core down to
# deep teal, and the spell's glow.
PAL = {
    "#": 0x000000,
    "W": 0xEEEEEE,  # the core, the eyes, the spark
    "G": 0xCCEECC,  # mint, lit
    "g": 0x88CCAA,  # mint
    "t": 0x44AA88,  # teal, the fade
    "T": 0x224466,  # deep teal: the brim, the sockets and mouth, the tail's softened outline
    "S": 0xAAEEEE,  # the spell's glow
}
BASE_FRAMES = {"idle": (K.ENEMIES + "dark-smoke", 0), "attack": (K.ENEMIES + "dark-smoke", 4)}
GHOST = ("W", "G", "g", "t", "T", "S")
NAME = "Restless Spirit"
NOTE = [
    "D-367: fight 1's caster, the ghost of one of Kareth's fallen; Arcane Bolt and Hold. From its approved map sprite: a soldier's ghost in spectral mint,",
    "the half-helm in silhouette, a gaunt wailing face with pinpoint eyes, a hand raised with a spark, no legs below the waist, only wisps. Idle: hovering,",
    "the spark held up. Attack: it surges forward, the hand thrust at the heroes and a bolt bursting from the palm, the wisps streaming back.",
]
mv = SS.mv
FADE_Y = 64      # from this row down the outline softens to the deep teal


# ================================================================ the head
def helm(o=(0, 0)):
    """The soldier's half-helm in silhouette, in the ghost's own tones: lit mint on the crown, deep teal under the brim."""
    g = part(mv(SS.DOME, o), "g", [("G", mv(SS.DOME_SHAPES[0][1], o)), ("t", mv(SS.DOME_SHAPES[1][1], o))])
    over(g, part(mv(SS.BRIM, o), "g", [("T", mv(SS.BRIM_SHAPES[0][1], o))], [("G", mv(SS.BRIM_LINES[0][1], o))]))
    return g


# The gaunt wailing face: deep sockets each with a white pinpoint, hollow cheeks, the long mouth dropped open
FACE = """
TTTTTTTTTTTTTT
gGGGtTTtGGtTTt
gGGtTWTtGGtWTt
gGGtTTTtGGtTTg
gGGGtttGGGGttg
tgGGGGGgGGGGg.
tgGGGGtgtGGGg.
tggGGtTTTtGGg.
.tgGGtTTTtGg..
.tggGtTTTtgg..
..tggtTTTtg...
..ttggtTtgg...
...ttgggggt...
....tttttt....
"""
FACE_OPEN = """
TTTTTTTTTTTTTT
gGGGtTTtGGtTTt
gGGtTWTtGGtWTt
gGGtTTTtGGtTTg
gGGGtttGGGGttg
tgGGGtTTtGGGg.
tgGGtTTTTtGGg.
tggGtTTTTtGGg.
.tgGtTTTTtGg..
.tggtTTTTtgg..
..tggtTTTtg...
..ttggtTTgg...
...ttgtTtgt...
....tttttt....
"""
FACE_AT = (47, 26)
HELM_O = (2, 0)


def head(o=(0, 0), face=FACE):
    g = B.new()
    patch(g, FACE_AT[0] + o[0], FACE_AT[1] + o[1], face)
    over(g, helm((HELM_O[0] + o[0], HELM_O[1] + o[1])))
    return g


# ================================================================ the body and its wisps
# The chest and shoulders, a bright core down the breastbone, ghost-mail in faint rows; below the waist the body
# trails into wisps that stream back and down, darkening as they go
TORSO = [(38, 44), (44, 40), (52, 39), (60, 40), (66, 43), (66, 50), (63, 56), (60, 61), (57, 66), (50, 67), (46, 64),
         (42, 58), (39, 51)]
TORSO_SHAPES = [("G", [(40, 43), (44, 40), (52, 39), (60, 40), (64, 43), (56, 44), (48, 44)]),
                ("W", [(50, 44), (54, 44), (55, 47), (52, 50), (49, 47)]),
                ("t", [(38, 51), (40, 58), (44, 64), (50, 67), (58, 66), (62, 62), (52, 63), (44, 60)])]
TORSO_LINES = [("t", [(41, 50), (48, 51)]), ("t", [(57, 51), (65, 49)]), ("t", [(43, 55), (49, 56)]),
               ("t", [(56, 56), (63, 54)]), ("G", [(42, 49), (47, 50)]), ("G", [(44, 54), (48, 55)])]
TAIL = [(42, 60), (61, 62), (58, 69), (53, 74), (47, 78), (41, 81), (34, 83), (37, 79), (30, 79), (36, 75), (31, 72),
        (38, 70), (39, 65)]
TAIL_SHAPES = [("g", [(42, 60), (61, 62), (56, 66), (46, 66)]),
               ("T", [(47, 78), (41, 81), (34, 83), (37, 79), (30, 79), (35, 77), (42, 76)])]
TAIL_LINES = [("T", [(54, 67), (46, 73), (38, 78)]), ("g", [(50, 66), (43, 71), (36, 74)])]
TAIL_CHECKER = [[(28, 76), (40, 76), (40, 85), (28, 85)], [(28, 70), (36, 70), (36, 75), (28, 75)]]


def wisps(dx=0, dy=0, sweep=0):
    """The tail: its hand-placed outline, swept back `sweep` px further at its tips (the attack streams it)."""
    def s(p):
        return [(x + dx - (sweep if y > 70 else sweep // 2 if y > 64 else 0), y + dy) for x, y in p]
    g = part(s(TAIL), "t", [(k, s(p)) for k, p in TAIL_SHAPES], [(k, s(p)) for k, p in TAIL_LINES])
    return g, [s(p) for p in TAIL_CHECKER]


def torso(o=(0, 0)):
    return part(mv(TORSO, o), "g", [(k, mv(p, o)) for k, p in TORSO_SHAPES], [(k, mv(p, o)) for k, p in TORSO_LINES])


# ================================================================ the arms and the spell
HAND = """
.gG.
gGGg
gGgt
.tt.
"""


def arm(shoulder, elbow, hand, hand_at, tone="g"):
    """A gaunt ghost arm: two 3 px strokes, lit along the light side, fading to teal; an open hand placed by hand."""
    g = stroke([shoulder, elbow], 4, tone, "G", "t")
    over(g, stroke([elbow, hand], 3, tone, "G", "t"))
    h = B.new()
    patch(h, hand_at[0], hand_at[1], HAND)
    over(g, h)
    return g


def spark(cx, cy, r, rays):
    """The spell's light: a white core and a glow ring placed by hand, rays drawn by hand."""
    g = B.new()
    for ln in rays:
        K.polyline(g, ln, "S")
        g[ln[0][1]][ln[0][0]] = "W"
    B.fill(g, B.ellipse_pts(cx, cy, r + 1.5, r + 1.5), "S")
    B.fill(g, B.ellipse_pts(cx, cy, r, r), "W")
    return g


def finish(g, checker, shadow):
    """The single silhouette ring; below FADE_Y the ring softened to the deep teal; the wisps' tips broken into a
    checker in the hand-placed patches; the small detached shadow of a thing that floats."""
    B.outline(g, colour_only=True)
    for y in range(FADE_Y, B.N):
        for x in range(B.N):
            if g[y][x] == "#":
                g[y][x] = "T"
    for p in checker:
        for x, y in B.poly_pts(p):
            if (x + y) % 2 and g[y][x] in ("T", "t"):
                g[y][x] = "."
    B.shadow(g, 89, shadow)
    return g


# ================================================================ idle (stance: dark smoke 0; hovering, the spark held up)
def idle():
    g = B.new()
    tail, chk = wisps()
    over(g, tail)
    over(g, arm((41, 45), (35, 55), (36, 62), (34, 61)))
    over(g, torso())
    over(g, head())
    # the far hand raised beside the head, the spark over the palm
    over(g, arm((63, 44), (71, 41), (74, 32), (72, 29)))
    over(g, spark(75, 24, 2, [[(75, 19), (75, 15)], [(79, 21), (82, 18)], [(71, 21), (68, 18)], [(80, 25), (84, 25)]]))
    return finish(g, chk, [(42, 56), (40, 58), (44, 54)])


# ================================================================ attack (stance: dark smoke 4; it surges, the bolt flies)
O = (8, 2)


def attack():
    g = B.new()
    tail, chk = wisps(O[0], O[1], 8)
    over(g, tail)
    # the near arm swept back behind it
    over(g, arm((48, 48), (40, 52), (33, 49), (30, 47)))
    over(g, torso(O))
    over(g, head((O[0] + 2, O[1]), FACE_OPEN))
    # the far arm thrust straight at the heroes, the bolt bursting from the open palm
    over(g, arm((71, 47), (79, 46), (85, 45), (84, 43)))
    over(g, spark(90, 44, 3, [[(90, 38), (90, 33)], [(94, 40), (95, 38)], [(94, 48), (95, 50)], [(90, 50), (90, 55)],
                              [(86, 39), (84, 36)], [(86, 49), (84, 52)]]))
    return finish(g, chk, [(44, 60), (42, 62), (46, 58)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("restless-spirit", frames, PAL)
