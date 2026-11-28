"""The spined devil's attack-scene sprite (96x96, facing right toward the heroes, front three-quarters): an original
design (D-103) after its approved map sprite (`tools/art-map/mon_spined_devil.py`): a bruised-red devil on walking
legs with a bristling mantle of bone quills where the imp has wings. Kept apart from the imp: it stands on the
ground, hunched and long-armed, the quills fanning up and back into a spiked crown behind it, its horns hooked
forward. Grammar: planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I spined_devil.py                    # writes out/spined_devil-battle.png (idle, attack)
    python3 -I spined_devil.py idle 30 20 80 60   # ruled ASCII of a box of one frame
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import mkit as K  # noqa: E402
from mkit import ell, chain  # noqa: E402

# 9 colours, ink included, on the Mega Drive's 8 levels, after the map sprite. Shared tones: the bone is the quills,
# horns, fangs and claws; its shade is the quills' underside; the hide's deep step is the mouth.
PAL = {
    "#": 0x000000,  # ink
    "q": 0x442244,  # hide, deep; the mouth
    "r": 0x662244,  # hide shadow
    "R": 0xAA4466,  # hide, a bruised devil red
    "S": 0xCC6688,  # hide, lit
    "Y": 0xEEEE66,  # eyes
    "b": 0x886644,  # spine shade
    "B": 0xCCCCAA,  # spines, horns, fangs, claws
    "W": 0xEEEECC,  # the bone's highlight
}
HIDE = ["#", "q", "r", "R", "S"]
REF_FRAMES = {"idle": (K.ENEMIES + "gargoyle", 3), "attack": (K.ENEMIES + "gargoyle", 3)}


def limb(pts, radii, bias=0.0):
    p = B.new()
    K.shade(p, chain(pts, radii), HIDE, R=3, bias=bias)
    return p


def bone(p, a, b, w):
    return K.lit_spike(p, a, b, w, "W", "B", "b")


def claws(p, hand, dirs, w=1.2):
    for dx, dy in dirs:
        bone(p, hand, (hand[0] + dx, hand[1] + dy), w)
    return p


def quills(centre, angles, lengths, base_r, w=2.4, flare=0):
    """The mantle: quills radiating from the back, each rooted on a ring of radius base_r round `centre`, laid back to
    front (the longest, in the middle of the fan, first), each with its own ink ring."""
    cx, cy = centre
    p = B.new()
    K.shade(p, ell(cx, cy, base_r + 3, base_r + 2), HIDE, R=4, bias=-0.15)   # the mantle's root, under the quills
    order = sorted(range(len(angles)), key=lambda i: -lengths[i])
    for i in order:
        a = math.radians(angles[i] + flare)
        bx, by = cx + math.cos(a) * base_r, cy + math.sin(a) * base_r
        tx, ty = cx + math.cos(a) * (base_r + lengths[i]), cy + math.sin(a) * (base_r + lengths[i])
        q = B.new()
        bone(q, (bx, by), (tx, ty), w)
        # a dark band near the root, as a porcupine's quill
        for t in (0.18, 0.24):
            x, y = int(bx + (tx - bx) * t), int(by + (ty - by) * t)
            if q[y][x] != ".":
                q[y][x] = "b"
        B.layer(p, q)
    return p


def head(hx, hy, open_jaw=False):
    """The head, turned toward the heroes: a heavy brow, a long jutting jaw, horns hooking forward (where the imp's
    sweep back), yellow eyes, a row of fangs, and a frill of short spines at the jowl."""
    p = B.new()
    fr = B.new()
    for a, b in (((hx - 4, hy + 3), (hx - 11, hy + 1)), ((hx - 4, hy + 5), (hx - 10, hy + 7)), ((hx - 5, hy), (hx - 11, hy - 4))):
        bone(fr, a, b, 1.6)
    B.layer(p, fr)
    K.shade(p, ell(hx, hy, 9, 7.5) | ell(hx + 6, hy + 3, 5, 4), HIDE, R=4, bias=0.1)
    hn = B.new()
    bone(hn, (hx - 3, hy - 5), (hx - 3, hy - 12), 2.4)
    bone(hn, (hx - 3, hy - 12), (hx + 3, hy - 16), 1.4)
    bone(hn, (hx + 4, hy - 5), (hx + 7, hy - 10), 2.0)
    bone(hn, (hx + 7, hy - 10), (hx + 11, hy - 12), 1.2)
    B.layer(p, hn)
    K.ink(p, [(hx - 1, hy - 2), (hx + 3, hy - 1), (hx + 5, hy - 1), (hx + 8, hy - 2)])   # the brow ridge
    K.dab(p, [(hx + 1, hy), (hx + 2, hy), (hx + 6, hy)], "Y")
    K.dab(p, [(hx + 2, hy + 1), (hx + 7, hy)], "#")
    p[hy + 2][hx + 10] = "#"
    if open_jaw:
        B.paste(p, """
#########
#WBWBWBW#
#qqqqqqq#
#WBWBWB#.
.######..
""", hx + 1, hy + 3)
    else:
        K.ink(p, [(hx, hy + 4), (hx + 3, hy + 5), (hx + 10, hy + 5)])
        K.dab(p, [(hx + 2, hy + 6), (hx + 5, hy + 6), (hx + 8, hy + 6)], "W")
        K.dab(p, [(hx + 4, hy + 4), (hx + 7, hy + 4)], "B")
    return p


def torso(chest, waist, hips):
    p = B.new()
    K.lumps(p, [(ell(*hips, 9, 6), {"bias": -0.1}), (ell(*waist, 9.5, 7.5), {}), (ell(*chest, 11.5, 9), {"bias": 0.05})],
            HIDE, span=0.55, R=4)
    cx, cy = chest
    K.ink(p, [(cx - 3, cy + 3), (cx + 1, cy + 5), (cx + 6, cy + 4)])    # the chest's lower edge
    wx, wy = waist
    K.ink(p, [(wx - 2, wy + 1), (wx + 3, wy + 2)])                       # a belly crease
    return p


def tail(path):
    p = B.new()
    K.shade(p, chain(path, [3.2] + [2.4] * (len(path) - 2) + [1.4]), HIDE, R=2.5, bias=-0.05)
    sp = B.new()
    x, y = path[-1]
    for dx, dy in ((-6, -3), (-5, 2), (-1, -6)):
        bone(sp, (x, y), (x + dx, y + dy), 1.4)
    B.layer(p, sp)
    return p


def forearm_spines(p, elbow, hand, side):
    (ex, ey), (hx, hy) = elbow, hand
    for t in (0.3, 0.6):
        x, y = ex + (hx - ex) * t, ey + (hy - ey) * t
        bone(p, (x, y), (x + side[0], y + side[1]), 1.2)
    return p


def devil(P):
    g = K.compose(
        quills(*P["quills"]),
        tail(P["tail"]),
        limb(P["far_leg"], [3.4, 2.6, 2.0, 1.6], bias=-0.15),
        limb(P["far_arm"], [3.0, 2.4, 2.0], bias=-0.15),
        torso(*P["torso"]),
        limb(P["near_leg"], [4.0, 3.0, 2.2, 1.8]),
        head(*P["head"]),
        limb(P["near_arm"], [3.4, 2.6, 2.2]),
    )
    cl = B.new()
    claws(cl, P["near_arm"][-1], P["near_claws"])
    claws(cl, P["far_arm"][-1], P["far_claws"])
    forearm_spines(cl, P["near_arm"][1], P["near_arm"][2], P["arm_spine"])
    for leg in ("near_leg", "far_leg"):
        claws(cl, P[leg][-1], [(3, 1), (2, 2)], 1.0)
    B.layer(g, cl)
    for extra in P.get("extra", []):
        B.layer(g, extra)
    K.floor_shadow(g, *P["shadow"], rows=3)
    return g


IDLE = {
    "quills": ((49, 49), [150, 165, 180, 195, 210, 225, 240, 255, 270, 285, 300],
               [13, 17, 21, 24, 26, 28, 28, 26, 23, 18, 13], 8),
    "tail": [(43, 66), (35, 72), (29, 79), (24, 84)],
    "torso": ((56, 50), (51, 59), (49, 64)),
    "head": (68, 42),
    "near_leg": [(45, 64), (50, 73), (43, 81), (46, 88)],
    "far_leg": [(55, 64), (61, 72), (55, 80), (59, 88)],
    "near_arm": [(52, 48), (51, 59), (59, 65)],
    "near_claws": [(5, 0), (5, 2), (3, 4)],
    "arm_spine": (-5, -1),
    "far_arm": [(63, 46), (72, 53), (78, 48)],
    "far_claws": [(2, -5), (4, -4), (5, -2)],
    "shadow": (51, 40),
}

ATTACK = {
    # spined-devil-volley: lunging, the near arm flung forward at the heroes, the mantle flared upright, three
    # quills in flight
    "quills": ((52, 47), [160, 175, 190, 205, 220, 235, 250, 265, 280, 295, 310],
               [12, 16, 20, 24, 27, 29, 30, 28, 24, 19, 14], 8),
    "tail": [(45, 65), (36, 70), (28, 74), (21, 75)],
    "torso": ((60, 49), (54, 58), (51, 64)),
    "head": (72, 40),
    "near_leg": [(47, 64), (43, 73), (33, 80), (34, 88)],
    "far_leg": [(57, 64), (66, 71), (63, 80), (68, 88)],
    "near_arm": [(56, 51), (66, 53), (77, 52)],
    "near_claws": [(5, -2), (6, 0), (5, 2)],
    "arm_spine": (-3, -5),
    "far_arm": [(66, 46), (63, 55), (56, 58)],
    "far_claws": [(-3, 3), (-1, 4)],
    "shadow": (52, 46),
}


def volley():
    p = B.new()
    for (x0, y0), ln in (((84, 34), 11), ((84, 46), 10), ((80, 57), 12)):
        q = B.new()
        bone(q, (x0, y0), (x0 + ln, y0 - 1), 1.6)
        B.layer(p, q)
        for j in range(3):                        # the streaks behind each quill
            y = y0 + (j - 1) * 2
            for x in range(x0 - 9 + j * 2, x0 - 4 + j):
                if p[y][x] == ".":
                    p[y][x] = "b" if j != 1 else "B"
    return p


def idle():
    return devil(IDLE)


def attack():
    P = dict(ATTACK)
    P["head"] = (72, 40, True)
    P["extra"] = [volley()]
    return devil(P)


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("spined_devil", frames, PAL, refs=[REF_FRAMES["idle"]])
