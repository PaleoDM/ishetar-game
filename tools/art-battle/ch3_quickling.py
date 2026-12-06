"""The Quickling's attack-scene sprite (96x96), pass 1 (DRAFT, not wired; D-438, D-439): fast melee, the skirmisher
move type, with Scratch, Expose Weakness and Steady Hands (Azrael's); three in Morgana's fight. Drawn from its approved
map sprite, pass 2 (tools/art-map/mon_quickling.py, D-446): a tiny, blur-fast fae, about three quarters of the heroes'
height, big-headed and thin-limbed, in a crouch; dusky blue-grey skin, wild white hair in spikes, long pointed ears
laid back, yellow eyes and a wide toothy grin; a ragged red-orange scarf and loincloth; a little blade in each hand.
"Blur-fast" is drawn as the map sprite draws it: pale speed streaks trailing it, laid on raw with no ring. Shining
Force II's goblin (enemies/goblin.png, battle frames 0 and 4) gives only the scale and the stance: the low crouch
with the weapon ready at idle, the wide slash in the attack. Facing right, as SF2's enemies stand; the export mirrors
it. Method: ch3_bkit.py (Chapter 2's).

    python3 -I ch3_quickling.py                    # writes out/ch3-quickling-battle.png
    python3 -I ch3_quickling.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch3_bkit as K  # noqa: E402
from ch3_bkit import over, part, stroke, patch, mv  # noqa: E402

# 12 colours, ink included, on the Mega Drive's 8 levels: the map sprite's blue-grey skin in three steps, its white
# hair in two (the white also the teeth and the blades' edge, the hair's shade also the streaks and the blades), the
# yellow eyes, the red-orange rag in three, the blades' steel.
PAL = {
    "#": 0x000000,
    "K": 0x88AAEE,  # skin, lit
    "S": 0x6688CC,  # skin, a dusky blue-grey
    "s": 0x444488,  # skin in shade
    "H": 0xEEEEEE,  # wild white hair; its teeth; the blades' edge
    "h": 0xAAAACC,  # hair in shade; the blades; the speed streaks
    "E": 0xEEEE44,  # its eyes, yellow
    "e": 0xEE8844,  # the rag, lit
    "R": 0xCC6622,  # a ragged red-orange scarf and loincloth
    "r": 0x884422,  # the rag in shade
    "i": 0x666688,  # the blades' spine; the hilts
    "m": 0x442244,  # the mouth
}
BASE_FRAMES = {"idle": (K.ENEMIES + "goblin", 0), "attack": (K.ENEMIES + "goblin", 4)}
NAME = "Quickling"
NOTE = [
    "D-438, D-439: fast melee, the skirmisher move type; Scratch, Expose Weakness and Steady Hands (Azrael's); three in Morgana's fight. From its approved",
    "map sprite (pass 2): tiny and blur-fast, three quarters of the heroes' height; blue-grey skin, wild white hair in spikes, long ears laid back, yellow",
    "eyes, a wide toothy grin; a ragged red-orange scarf and loincloth; a little blade in each hand. Idle: a low crouch, one blade forward, one back.",
    "Attack (Scratch): it dashes in low, the near blade slashing across in a pale arc, the scarf flying, speed streaks trailing it (raw, as on the map).",
]
GUESSES = [
    "The attack shows Scratch as a dashing slash with the near blade; nothing shows Expose Weakness or Steady Hands (as on the map sprite).",
    "The speed streaks are laid on raw with no ring, as on the map sprite, so the attack's edge ink is under 100% there.",
    "At idle the far blade is held back and up in a reverse grip, the near one forward: a knife fighter's guard.",
]


# ================================================================ the head
HEAD = [(50, 39), (54, 35), (61, 34), (67, 36), (70, 40), (71, 43), (73, 45), (71, 47), (70, 50), (65, 53), (57, 53),
        (52, 50), (50, 45)]
HEAD_LIT = [[(51, 39), (54, 36), (61, 35), (66, 37), (60, 38), (54, 41), (51, 44)]]
HEAD_SHADE = [[(50, 46), (52, 50), (57, 53), (62, 53), (56, 50), (52, 47)]]
# wild white hair: spikes up and streaming back
HAIR = [(50, 43), (43, 39), (48, 37), (41, 31), (49, 32), (47, 25), (54, 31), (57, 23), (60, 31), (65, 25), (65, 32),
        (71, 30), (69, 36), (65, 35), (60, 36), (55, 37), (52, 40)]
HAIR_SHADE = [[(50, 43), (43, 39), (48, 37), (52, 40)], [(49, 32), (47, 25), (50, 30), (51, 36)],
              [(57, 23), (56, 31), (58, 35)]]
# the long ear laid back from the side of the head
EAR = [(53, 44), (46, 41), (33, 37), (40, 42), (46, 47), (52, 49)]
EAR_SHADE = [[(52, 47), (46, 45), (40, 42), (46, 47), (52, 49)]]
EAR_LIT = [[(53, 44), (46, 41), (36, 38), (46, 43)]]
# yellow eyes under a heavy brow, the near one wide; the wide toothy grin
FACE = """
##.....##.....
.###..###.....
#EEE##EE#.....
#E#E#.#E#.....
.###...#......
..............
.............#
.###########..
#HHHHHHHHHH#..
#HmHmHmHmH#...
.#########....
"""
FACE_AT = (56, 38)


def head(o=(0, 0), face=None):
    g = part(mv(EAR, o), "S", [("K", mv(p, o)) for p in EAR_LIT] + [("s", mv(p, o)) for p in EAR_SHADE])
    over(g, part(mv(HEAD, o), "S", [("K", mv(p, o)) for p in HEAD_LIT] + [("s", mv(p, o)) for p in HEAD_SHADE]))
    patch(g, FACE_AT[0] + o[0], FACE_AT[1] + o[1], face or FACE)
    over(g, part(mv(HAIR, o), "H", [("h", mv(p, o)) for p in HAIR_SHADE]))
    return g


# ================================================================ the body
TORSO = [(52, 54), (60, 53), (63, 57), (63, 63), (61, 67), (53, 67), (51, 61)]
TORSO_LIT = [[(52, 54), (58, 53), (55, 57), (52, 61)]]
TORSO_SHADE = [[(60, 56), (63, 57), (63, 63), (61, 67), (58, 67), (60, 62)]]
LOIN = [(51, 64), (63, 64), (64, 70), (62, 68), (60, 72), (58, 68), (56, 71), (54, 68), (52, 70), (50, 67)]
LOIN_SHADE = [[(60, 64), (63, 64), (64, 70), (62, 68), (60, 72), (59, 66)]]
LOIN_LIT = [[(51, 64), (56, 64), (54, 67), (52, 70), (50, 67)]]
SCARF = [(51, 51), (58, 52), (64, 51), (65, 55), (58, 57), (51, 56)]
SCARF_LIT = [[(51, 51), (58, 52), (64, 51), (64, 53), (58, 54), (51, 53)]]


def scarf_ends(pts_a, pts_b, o=(0, 0)):
    """The scarf's two ragged ends flying out behind."""
    g = part(mv(pts_a, o), "R", [("r", mv(pts_a[len(pts_a) // 2:], o))])
    over(g, part(mv(pts_b, o), "r"))
    return g


def body(o=(0, 0)):
    g = part(mv(TORSO, o), "S", [("K", mv(p, o)) for p in TORSO_LIT] + [("s", mv(p, o)) for p in TORSO_SHADE])
    over(g, part(mv(LOIN, o), "R", [("r", mv(p, o)) for p in LOIN_SHADE] + [("e", mv(p, o)) for p in LOIN_LIT]))
    over(g, part(mv(SCARF, o), "R", [("e", mv(p, o)) for p in SCARF_LIT]))
    return g


def limb(pts, w=3, o=(0, 0)):
    return stroke(mv(pts, o), w, "S", "K", "s")


def leg(pts, foot, o=(0, 0)):
    """A thin leg, bent; a long bare foot."""
    g = limb(pts, 3, o)
    stroke(mv(foot, o), 3, "S", "K", "s", g)
    return g


def blade(hilt, point, o=(0, 0)):
    """A little blade: a short crossguard, then a narrow leaf of steel tapering to its point, bright along one edge,
    its spine dark."""
    (hx, hy), (px, py) = (hilt[0] + o[0], hilt[1] + o[1]), (point[0] + o[0], point[1] + o[1])
    L = math.hypot(px - hx, py - hy)
    ux, uy = (px - hx) / L, (py - hy) / L
    nx, ny = -uy, ux
    if ny > 0 or (ny == 0 and nx > 0):
        nx, ny = -nx, -ny
    c = (hx + .5, hy + .5)
    poly = [(c[0] + nx * 1.6, c[1] + ny * 1.6), (c[0] + ux * L * .65 + nx * 1.6, c[1] + uy * L * .65 + ny * 1.6),
            (px + .5, py + .5), (c[0] + ux * L * .65 - nx * 1.4, c[1] + uy * L * .65 - ny * 1.4),
            (c[0] - nx * 1.4, c[1] - ny * 1.4)]
    edge = [(round(hx + nx), round(hy + ny)), (round(hx + ux * L * .7 + nx), round(hy + uy * L * .7 + ny))]
    g = part(poly, "h", [], [("H", edge), ("i", [(hx, hy), (round(hx + ux * L * .6), round(hy + uy * L * .6))])])
    guard = B.new()
    B.line(guard, round(hx + nx * 2.5), round(hy + ny * 2.5), round(hx - nx * 2.5), round(hy - ny * 2.5), "i")
    over(g, guard)
    return g


HAND = """
KS
Ss
"""


def hand(g, x, y):
    f = B.new()
    patch(f, x, y, HAND)
    over(g, f)


# ================================================================ idle (stance: goblin 0; the low crouch, blades ready)
U = (2, 6)    # the head and body, low in the crouch


def idle():
    g = B.new()
    # the far arm raised back, its blade held reverse, point down behind it
    over(g, scarf_ends([(52, 52), (46, 56), (42, 60), (45, 59), (49, 57)], [(52, 55), (48, 61), (46, 64), (51, 59)], U))
    over(g, limb([(61, 56), (53, 48), (46, 46)], 3, U))
    over(g, blade((44, 48), (37, 58), U))
    hand(g, 44 + U[0], 45 + U[1])
    over(g, leg([(56, 74), (49, 79), (47, 86)], [(47, 86), (42, 87)]))      # the far leg, back
    over(g, leg([(62, 74), (70, 78), (68, 86)], [(68, 86), (74, 87)]))      # the near leg, forward, knee bent
    over(g, body(U))
    over(g, head(U))
    # the near arm low and forward, its blade out in front, point up
    over(g, limb([(54, 56), (59, 63), (67, 62)], 3, U))
    over(g, blade((69, 61), (80, 53), U))
    hand(g, 66 + U[0], 61 + U[1])
    return K.finish(g, [(38, 76), (36, 78), (40, 74)])


# ================================================================ attack (stance: goblin 4; the dash and the slash)
A = (10, 4)   # the head and body, flung forward in the dash
STREAKS = [(12, 38, 18), (20, 47, 14), (8, 58, 22), (18, 69, 16), (26, 80, 10)]   # x, y, length: raw, no ring


def slash(g):
    """The blade's path, a pale crescent from high in front of it down to the blade's point (the goblin's swoosh)."""
    pts = [(70, 20), (79, 24), (86, 31), (91, 40), (93, 50), (93, 60), (91, 68)]
    for (a, b) in zip(pts, pts[1:]):
        for (x, y) in B.line_pts(a[0], a[1], b[0], b[1]):
            for k, key in enumerate("Hhh"):
                xx = x - k
                if B.inside(xx, y) and g[y][xx] == ".":
                    g[y][xx] = key
    return g


def attack():
    g = B.new()
    slash(g)
    # the far arm flung back, its blade trailing
    over(g, scarf_ends([(52, 52), (40, 50), (28, 49), (32, 53), (42, 55)], [(52, 55), (40, 58), (30, 61), (38, 61)], A))
    over(g, limb([(60, 56), (52, 58), (45, 57)], 3, A))
    over(g, blade((43, 57), (33, 55), A))
    hand(g, 43 + A[0], 56 + A[1])
    over(g, leg([(64, 74), (55, 80), (46, 84)], [(46, 84), (40, 86)]))      # the back leg, thrust out behind
    over(g, leg([(70, 74), (79, 77), (78, 86)], [(78, 86), (84, 87)]))      # the front leg, bent under the dash
    over(g, body(A))
    over(g, head(A))
    # the near arm swung through, its blade down and forward at the end of the slash
    over(g, limb([(54, 56), (63, 60), (71, 62)], 3, A))
    over(g, blade((83, 66), (92, 72)))
    hand(g, 80, 65)
    K.finish(g, [(40, 78), (38, 80), (42, 76)])
    for x, y, n in STREAKS:      # blur-fast: pale streaks trailing it, laid on raw (as the map sprite's)
        for i in range(n):
            if g[y][x + i] == ".":
                g[y][x + i] = "h"
    return g


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("quickling", frames, PAL)
