"""The imp's attack-scene sprite (96x96, facing right toward the heroes, front three-quarters): an original design
(D-103) after its approved map sprite (`tools/art-map/mon_imp.py`): a small flying devil in devil red, crimson bat
wings, yellow eyes, bone horns, fangs and claws, a pot belly, dangling legs and a tail with a stinger. It hovers
over a detached shadow. Grammar: planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I imp.py                    # writes out/imp-battle.png (idle, attack, cast) and out/peek-imp.png
    python3 -I imp.py idle 30 20 80 60   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import mkit as K  # noqa: E402
from mkit import ell, chain  # noqa: E402

# 12 colours, ink included, on the Mega Drive's 8 levels, after the map sprite. Shared tones: the skin's shadow is
# the wing bones' dark; the deep red is the membrane's and the skin's last step before ink; the bone's highlight
# is the fire's core, and the eyes' yellow is the fire's body.
PAL = {
    "#": 0x000000,  # ink
    "q": 0x442222,  # skin and membrane, deep
    "r": 0x882222,  # skin shadow, the wing bones' dark
    "R": 0xCC4422,  # skin, devil red
    "S": 0xEE6644,  # skin, lit
    "n": 0x662244,  # membrane shade
    "m": 0xAA2244,  # wing membrane
    "Y": 0xEEEE66,  # eyes; the fire
    "O": 0xEE8822,  # the fire's edge
    "b": 0x886644,  # bone shade
    "B": 0xCCCCAA,  # horns, fangs, claws, the stinger
    "W": 0xEEEECC,  # bone's highlight; the fire's core
}
SKIN = ["#", "q", "r", "R", "S"]
MEMB = ["#", "q", "n", "m"]
BONE = ("b", "B", "W")
REF_FRAMES = {"idle": (K.ENEMIES + "lesser-demon", 0), "attack": (K.ENEMIES + "lesser-demon", 2),
              "cast": (K.ENEMIES + "lesser-demon", 0)}


def limb(pts, radii, bias=0.0):
    part = B.new()
    K.shade(part, chain(pts, radii), SKIN, R=2.5, bias=bias)
    return part


def claws(part, hand, dirs, n=3):
    """Bone claws from a hand: short lit spikes along the given directions."""
    hx, hy = hand
    for dx, dy in dirs[:n]:
        K.lit_spike(part, (hx, hy), (hx + dx, hy + dy), 1.1, "W", "B", "b")
    return part


def horn(part, base, mid, tip):
    K.lit_spike(part, base, mid, 2.2, "W", "B", "b")
    K.lit_spike(part, mid, tip, 1.4, "W", "B", "b")
    return part


def head(hx, hy, mouth="grin"):
    """The head, turned toward the heroes: a round red skull lit on the crown, a pointed ear at the back, swept-back
    horns, two yellow eyes under a scowling brow (the far one at the face's front edge), a snub snout and a fanged
    grin (or the jaws wide for the fire)."""
    p = B.new()
    K.lit_spike(p, (hx - 5, hy), (hx - 13, hy - 3), 2.6, "S", "R", "r")             # the ear
    p[hy - 1][hx - 9] = "r"
    K.shade(p, ell(hx, hy, 8, 7.5) | ell(hx + 6, hy + 2, 3.5, 3), SKIN, R=4, bias=0.12)
    hn = B.new()
    horn(hn, (hx - 4, hy - 6), (hx - 7, hy - 11), (hx - 12, hy - 15))
    horn(hn, (hx + 3, hy - 6), (hx + 5, hy - 11), (hx + 4, hy - 16))
    B.layer(p, hn)
    K.ink(p, [(hx - 1, hy - 3), (hx + 2, hy - 1)])          # the scowl
    K.ink(p, [(hx + 4, hy - 1), (hx + 7, hy - 3)])
    K.dab(p, [(hx + 1, hy), (hx + 2, hy), (hx + 1, hy + 1)], "Y")
    p[hy + 1][hx + 2] = "#"
    K.dab(p, [(hx + 6, hy), (hx + 6, hy + 1)], "Y")
    p[hy + 1][hx + 7] = "#"
    p[hy + 2][hx + 9] = "#"                                # the nostril
    if mouth == "grin":
        K.ink(p, [(hx - 1, hy + 4), (hx + 1, hy + 5), (hx + 6, hy + 5), (hx + 8, hy + 4)])
        K.dab(p, [(hx + 1, hy + 6), (hx + 5, hy + 6)], "W")
        K.dab(p, [(hx + 3, hy + 6)], "B")
    else:
        B.paste(p, """
.######.
#WB#BW##
#OYYYYO#
#OYWYY#.
.#W#B#..
..###...
""", hx, hy + 3)
    return p


def shadow_spot(g, cx, w):
    B.shadow(g, 89, [(cx - w // 2 + 3, cx + w // 2 - 3), (cx - w // 2, cx + w // 2), (cx - w // 2 + 3, cx + w // 2 - 3)])
    return g


def tail(path, sting):
    p = B.new()
    K.shade(p, chain(path, [2.2] + [1.6] * (len(path) - 2) + [1.2]), SKIN, R=1.6)
    a, b = sting
    K.lit_spike(p, a, b, 3.2, "W", "B", "b")
    K.lit_spike(p, a, (a[0] - (b[1] - a[1]) // 2, a[1] + (b[0] - a[0]) // 2), 1.6, "B", "B", "b")  # the barb
    return p


def wing(shoulder, wrist, tips, root):
    p = B.new()
    K.bat_wing(p, shoulder, wrist, tips, root, MEMB, ("r", "R", "S"))
    return p


def body(c, lean_belly=0):
    """The torso: a narrow chest over a pot belly, the belly's skin creased."""
    (cx, cy), (bx, by) = c
    p = B.new()
    K.lumps(p, [(ell(cx, cy, 7, 5.5), {}), (ell(bx, by, 8.5, 8), {"bias": 0.05})], SKIN, span=0.5, R=4)
    K.ink(p, [(bx - 3, by + 2), (bx + 2, by + 3)])          # the belly's creases and navel
    p[by][bx + 3] = "#"
    return p


def fireball(cx, cy, r):
    """The fire spit: a ball of flame (a white core, yellow body, orange skin, a red rim), tongues of flame trailing
    back toward the imp."""
    p = B.new()
    blobs = [(cx, cy, r, 0.0), (cx - r - 1, cy - 2, r * 0.55, 0.45), (cx - r - 2, cy + 3, r * 0.45, 0.5),
             (cx - r * 1.6 - 2, cy, r * 0.35, 0.7)]
    for bx, by, br, add in blobs:
        for x, y in ell(bx, by, br, br * 0.8):
            d = ((x + 0.5 - bx - (1 if not add else 0)) ** 2 + (y + 0.5 - by + (1 if not add else 0)) ** 2) ** 0.5 / br + add
            k = "W" if d < 0.35 else ("Y" if d < 0.75 else ("O" if d < 1.05 else "R"))
            old = p[y][x]
            if old == "." or "RYOW".index(k) > "RYOW".index(old):
                p[y][x] = k
    for y in range(B.N):
        for x in range(B.N):
            if p[y][x] == "Y" and K.h(x, y, 5) % 5 == 0:
                p[y][x] = "O"
    return p


def sparks(pts):
    p = B.new()
    for x, y in pts:
        K.sparkle(p, x, y, ["W", "Y"], 1)
    return p


def imp(P):
    g = K.compose(
        wing(*P["far_wing"]),
        wing(*P["near_wing"]),
        tail(P["tail"], P["sting"]),
        limb(P["far_leg"], [2.6, 2.0, 1.6, 1.2], bias=-0.15),
        limb(P["far_arm"], [2.2, 1.8, 1.6], bias=-0.15),
        body(P["torso"]),
        limb(P["near_leg"], [3.0, 2.2, 1.8, 1.2]),
        head(*P["head"]),
        limb(P["near_arm"], [2.4, 2.0, 1.8]),
    )
    cl = B.new()
    claws(cl, P["far_arm"][-1], P["far_claws"])
    claws(cl, P["near_arm"][-1], P["near_claws"])
    for leg in ("near_leg", "far_leg"):
        claws(cl, P[leg][-1], P[leg + "_claws"], 2)
    B.layer(g, cl)
    for extra in P.get("extra", []):
        B.layer(g, extra)
    shadow_spot(g, *P["shadow"])
    return g


IDLE = {
    "head": (57, 41),
    "torso": ((53, 50), (52, 58)),
    "near_wing": ((49, 46), (31, 23), [(10, 24), (9, 37), (17, 48), (30, 54)], (46, 57)),
    "far_wing": ((56, 46), (70, 24), [(85, 19), (88, 31), (81, 42)], (60, 54)),
    "near_arm": [(48, 49), (49, 57), (57, 58)],
    "near_claws": [(4, -1), (4, 1), (3, 3)],
    "far_arm": [(60, 48), (66, 53), (70, 47)],
    "far_claws": [(1, -4), (3, -3), (4, -1)],
    "near_leg": [(47, 63), (50, 70), (46, 77), (45, 79)],
    "near_leg_claws": [(-2, 3), (1, 3)],
    "far_leg": [(56, 63), (60, 69), (58, 76), (59, 78)],
    "far_leg_claws": [(1, 3), (3, 2)],
    "tail": [(45, 62), (38, 66), (32, 71), (30, 77), (32, 82), (36, 83)],
    "sting": ((36, 83), (44, 81)),
    "shadow": (51, 22),
}

ATTACK = {
    # imp-sting: it dives at the heroes, claws out and legs trailing, the tail whipped up over its back to drive
    # the stinger down at them; the wings swept back
    "head": (65, 51),
    "torso": ((58, 57), (53, 63)),
    "near_wing": ((50, 53), (30, 34), [(7, 38), (8, 51), (18, 60), (31, 65)], (46, 64)),
    "far_wing": ((57, 52), (57, 30), [(65, 14), (75, 19), (72, 33)], (61, 56)),
    "near_arm": [(55, 56), (61, 63), (69, 62)],
    "near_claws": [(4, -2), (5, 0), (4, 2)],
    "far_arm": [(64, 54), (71, 56), (76, 52)],
    "far_claws": [(3, -3), (4, -1), (4, 1)],
    "near_leg": [(48, 68), (42, 73), (36, 76), (34, 77)],
    "near_leg_claws": [(-3, 1), (-3, 3)],
    "far_leg": [(53, 69), (50, 76), (44, 80), (42, 81)],
    "far_leg_claws": [(-3, 1), (-2, 3)],
    "tail": [(46, 64), (39, 58), (36, 48), (40, 38), (49, 31), (60, 28), (70, 30), (77, 35)],
    "sting": ((77, 35), (84, 44)),
    "shadow": (57, 26),
}

CAST = {
    # the fire spit: reared back on raised wings, the head thrust forward and the jaws wide, a ball of fire loosed
    "head": (61, 40, "open"),
    "torso": ((55, 49), (52, 57)),
    "near_wing": ((49, 45), (34, 16), [(14, 11), (7, 25), (13, 38), (26, 48)], (46, 55)),
    "far_wing": ((56, 45), (66, 18), [(80, 10), (86, 20), (80, 32)], (60, 53)),
    "near_arm": [(49, 49), (46, 57), (52, 61)],
    "near_claws": [(3, 1), (2, 3), (0, 3)],
    "far_arm": [(59, 48), (63, 55), (68, 56)],
    "far_claws": [(3, -1), (3, 1), (2, 3)],
    "near_leg": [(47, 63), (51, 69), (47, 75), (46, 77)],
    "near_leg_claws": [(-2, 3), (1, 3)],
    "far_leg": [(55, 63), (59, 68), (57, 75), (58, 77)],
    "far_leg_claws": [(1, 3), (3, 2)],
    "tail": [(45, 62), (38, 67), (33, 73), (32, 79), (36, 82)],
    "sting": ((36, 82), (44, 80)),
    "shadow": (51, 22),
}


def idle():
    return imp(IDLE)


def attack():
    return imp(ATTACK)


def cast():
    P = dict(CAST)
    P["extra"] = [fireball(82, 46, 6.5), sparks([(73, 39), (89, 37), (76, 55), (91, 50)])]
    return imp(P)


def frames():
    return {"idle": idle(), "attack": attack(), "cast": cast()}


if __name__ == "__main__":
    K.run("imp", frames, PAL, refs=[REF_FRAMES["idle"], REF_FRAMES["attack"]])
