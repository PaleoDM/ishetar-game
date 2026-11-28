"""The hellhound's attack-scene sprite (96x96, facing right toward the heroes, front three-quarters): an original
design (D-103) after its approved map sprite (`tools/art-map/mon_hellhound.py`): a heavy black hound with a furnace in
its throat, red eyes, flames standing off its spine and embers smoking off its back. Built on the hounds' shared
body (hound.py), heavier than the death dog, with one big blunt head and a crest of fire where the death dog has
mange and a second head. Grammar: planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I hellhound.py                    # writes out/hellhound-battle.png (idle, attack)
    python3 -I hellhound.py idle 30 20 80 60   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import mkit as K  # noqa: E402
import hound as HD  # noqa: E402
from mkit import ell, capsule  # noqa: E402

SCALE = 0.8   # the body drawn at this scale of the pose tables (the heads keep their size), near SF2's hound

# 10 colours, ink included, on the Mega Drive's 8 levels, after the map sprite. A black hound is mostly fur tones
# with a cool sheen; the furnace light is the highlight; the fire's red is also its eyes and the embers' rims.
PAL = {
    "#": 0x000000,  # ink
    "q": 0x000022,  # fur, deep
    "k": 0x222244,  # fur
    "K": 0x444466,  # fur, the sheen
    "M": 0x666688,  # the sheen's crest
    "R": 0xCC2222,  # embers, its eyes, the fire's rim
    "D": 0x882222,  # embers, dark
    "f": 0xEE8822,  # fire
    "F": 0xEEEE88,  # the furnace light (the highlight)
    "T": 0xEEEECC,  # fangs, claws
}
FUR = ["#", "q", "k", "K", "M"]
CLAW = ("T", "K", "k")
REF_FRAMES = {"idle": (K.ENEMIES + "hell-hound", 0), "attack": (K.ENEMIES + "hell-hound", 2)}


def flame(p, base, tip, w):
    """A tongue of fire from base to tip: a white-gold core up its middle, orange body, red rim at the base."""
    pts = K.spike(base, tip, w)
    (ax, ay), (bx, by) = base, tip
    L = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5 or 1
    for x, y in pts:
        t = ((x + 0.5 - ax) * (bx - ax) + (y + 0.5 - ay) * (by - ay)) / (L * L)
        off = abs((x + 0.5 - ax) * (by - ay) - (y + 0.5 - ay) * (bx - ax)) / L
        k = "f"
        if off < w * (1 - t) * 0.45 and 0.15 < t < 0.8:
            k = "F"
        elif t < 0.25 or off > w * (1 - t) * 0.8:
            k = "R"
        p[y][x] = k
    return pts


def crest(path, length, seed, lean=-0.5):
    """Flames standing off the spine along a path, leaning back, each its own part with an ink ring."""
    p = B.new()
    pts = []
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        pts += B.line_pts(ax, ay, bx, by)
    for i, (x, y) in enumerate(pts[::4]):
        ln = length + K.h(x, y, seed) % 6 - (3 if i % 2 else 0)
        q = B.new()
        flame(q, (x, y + 2), (x + (lean - 0.3 * (i % 3)) * ln, y - ln), 2.4 + (i % 2) * 0.8)
        B.layer(p, q)
    return p


def head(hx, hy, gape, bias=0.0):
    """One big blunt head: a broad skull and a heavy muzzle, the lower jaw dropped by `gape` on the furnace in its
    throat, fangs, short ears laid back, a heavy brow over a red eye with a hot pupil."""
    p = B.new()
    jaw = B.new()
    K.shade(jaw, capsule((hx + 2, hy + 6), (hx + 11, hy + 6 + gape), 3.2, 2.4), FUR, R=2, bias=bias - 0.1)
    B.layer(p, jaw)
    mouth = K.P((hx + 3, hy + 3), (hx + 14, hy + 4), (hx + 12, hy + 5 + gape), (hx + 3, hy + 7))
    K.dab(p, mouth, "f")
    K.dab(p, {(x, y) for x, y in mouth if x < hx + 9 and hy + 4 < y < hy + 5 + gape}, "F")
    up = B.new()
    K.lit_spike(up, (hx - 3, hy - 3), (hx - 8, hy - 9), 2.6, "K", "k", "q")      # the far ear
    K.shade(up, ell(hx, hy, 8, 7) | capsule((hx + 3, hy + 1), (hx + 13, hy + 3), 4.6, 3.6), FUR, R=3, bias=bias + 0.1)
    K.lit_spike(up, (hx - 1, hy - 4), (hx - 5, hy - 11), 2.6, "M", "K", "k")      # the near ear
    K.ink(up, [(hx, hy - 3), (hx + 3, hy - 2), (hx + 6, hy - 2)])                 # the heavy brow
    K.dab(up, [(hx + 3, hy), (hx + 4, hy), (hx + 3, hy - 1)], "R")
    up[hy][hx + 4] = "F"
    up[hy + 2][hx + 15] = "#"                                                     # the nose
    up[hy + 1][hx + 15] = "#"
    K.ink(up, [(hx + 4, hy + 3), (hx + 8, hy + 4)])                               # the lip's line
    B.layer(p, up)
    fangs = B.new()
    for x in (hx + 6, hx + 10, hx + 13):
        K.lit_spike(fangs, (x, hy + 5), (x, hy + 7 + (1 if gape > 2 else 0)), 1.0, "T", "T", "K")
    for x in (hx + 7, hx + 11):
        K.lit_spike(fangs, (x, hy + 5 + gape), (x, hy + 3 + gape), 1.0, "T", "T", "K")
    for x, y in B.opaque(fangs):
        p[y][x] = fangs[y][x]
    return p


def embers(pts):
    p = B.new()
    for x, y in pts:
        p[y][x] = "R"
        p[y - 1][x] = "f"
        p[y + 1][x] = "D"
    return p


def breath(x0, y0, x1, spread):
    """The furnace let out: a cone of fire from the jaws toward the heroes, a gold core along its axis, orange,
    a red rim, its edge licking."""
    p = B.new()
    for x in range(x0, x1 + 1):
        t = (x - x0) / max(1, x1 - x0)
        hw = 2 + spread * t + (K.h(x, 3, 9) % 3 - 1)
        for y in range(int(y0 - hw), int(y0 + hw) + 1):
            off = abs(y + 0.5 - y0) / max(1, hw)
            k = "F" if off < 0.4 else ("f" if off < 0.8 else "R")
            if B.inside(x, y):
                p[y][x] = k
    for x in range(x0 + 4, x1, 5):                    # licks off the cone's edges
        hw = 2 + spread * (x - x0) / max(1, x1 - x0)
        K.dab(p, [(x, int(y0 - hw) - 1), (x + 1, int(y0 - hw) - 2)], "R")
        K.dab(p, [(x + 2, int(y0 + hw) + 1)], "R")
    return p


def hound(P):
    P = HD.scale_pose(P, SCALE)
    r = lambda *v: [x * SCALE for x in v]
    tor = HD.torso(P["chest"], P["waist"], P["haunch"], FUR)
    tail = B.new()
    K.shade(tail, K.chain(P["tail"], r(3.2, 2.4, 2.0, 1.5)), FUR, R=2)
    nk = HD.neck(*P["neck"], FUR, bias=0.05)
    parts = [
        crest(P["back"], P["flame"], 5),
        tail,
        HD.leg(P["far_hind"], r(4.6, 3.4, 2.5, 2.2), FUR, CLAW, bias=-0.2),
        HD.leg(P["far_fore"], r(4.2, 3.0, 2.5, 2.2), FUR, CLAW, bias=-0.2),
        nk,
        tor,
        HD.leg(P["near_hind"], r(5.6, 3.8, 2.7, 2.4), FUR, CLAW),
        HD.leg(P["near_fore"], r(5.0, 3.4, 2.7, 2.4), FUR, CLAW),
        head(*P["head"]),
    ]
    tip = B.new()
    tx, ty = P["tail"][-1]
    flame(tip, (tx, ty), (tx - 4, ty - 8), 2.6)
    parts.insert(2, tip)
    g = K.compose(*parts)
    for extra in P.get("extra", []):
        B.layer(g, extra)
    K.floor_shadow(g, *P["shadow"], rows=3)
    return g


IDLE = {
    "chest": (58, 58, 14, 13), "waist": (42, 61, 11, 8.5), "haunch": (27, 58, 12, 12),
    "back": [(19, 48), (31, 46), (44, 51), (55, 46), (63, 42)], "flame": 6,
    "tail": [(17, 55), (10, 53), (6, 57), (5, 63)],
    "neck": ((62, 52), (70, 48), 9, 8),
    "far_hind": [(31, 62), (37, 71), (30, 80), (32, 88)],
    "far_fore": [(62, 66), (64, 75), (63, 83), (65, 88)],
    "near_hind": [(24, 62), (30, 72), (21, 80), (23, 88)],
    "near_fore": [(54, 66), (53, 76), (54, 83), (56, 88)],
    "head": (75, 50, 2),
    "shadow": (44, 58),
}

ATTACK = {
    # hellhound-bite and -breath in one key frame: braced and crouched, the head thrust low at the heroes, the jaws
    # wide and the furnace let out
    "chest": (50, 61, 14, 12.5), "waist": (35, 62, 11, 8.5), "haunch": (21, 59, 12, 11.5),
    "back": [(13, 49), (25, 47), (37, 52), (48, 49), (57, 45)], "flame": 8,
    "tail": [(12, 55), (6, 50), (4, 45), (6, 40)],
    "neck": ((54, 56), (62, 53), 9, 8),
    "far_hind": [(25, 63), (31, 72), (24, 81), (26, 88)],
    "far_fore": [(55, 67), (60, 75), (64, 82), (68, 88)],
    "near_hind": [(18, 63), (24, 72), (15, 80), (17, 88)],
    "near_fore": [(48, 68), (52, 76), (56, 83), (60, 88)],
    "head": (66, 53, 7),
    "shadow": (40, 64),
}


def idle():
    P = dict(IDLE)
    P["extra"] = [embers([(30, 38), (47, 40), (58, 34), (22, 36)])]
    return hound(P)


def attack():
    P = dict(ATTACK)
    P["extra"] = [breath(77, 67, 93, 8), embers([(26, 41), (44, 42), (84, 55), (90, 78)])]
    return hound(P)


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("hellhound", frames, PAL, refs=[REF_FRAMES["idle"], REF_FRAMES["attack"]])
