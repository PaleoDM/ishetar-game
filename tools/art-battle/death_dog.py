"""The death dog's attack-scene sprite (96x96, facing right toward the heroes, front three-quarters): an original
design (D-103) after its approved map sprite (`tools/art-map/mon_death_dog.py`): a lean, mangy two-headed hound in
dun fur, the second head higher and further back on the same thick neck, red eyes, gums and festering drool, the
ribs showing. Built on the hounds' shared body (hound.py), as its map sprite stands on the hellhound's.
Grammar: planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I death_dog.py                    # writes out/death_dog-battle.png (idle, attack)
    python3 -I death_dog.py idle 30 20 80 60   # ruled ASCII of a box of one frame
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

# 10 colours, ink included, on the Mega Drive's 8 levels, after the map sprite. Shared tones: the fur's light is the
# claws' middle; the bone is the fangs, the claws' tips and the ribs' light; the fur's deep step is the throat.
PAL = {
    "#": 0x000000,  # ink
    "q": 0x442222,  # fur, deep; the throat
    "k": 0x664422,  # fur, mangy shadow
    "K": 0xAA8866,  # fur, dun
    "L": 0xCCAA88,  # fur, lit
    "R": 0xCC2222,  # eyes
    "p": 0xAA4466,  # gums
    "G": 0x668822,  # drool, shade
    "g": 0xAACC44,  # festering drool and sores
    "T": 0xEEEECC,  # fangs, claws, the ribs' light
}
FUR = ["#", "q", "k", "K", "L"]
CLAW = ("T", "L", "k")
REF_FRAMES = {"idle": (K.ENEMIES + "hell-hound", 0), "attack": (K.ENEMIES + "hell-hound", 2)}


def head(hx, hy, gape, bias=0.0):
    """A long lupine head: the skull, a long upper jaw and a lower jaw dropped by `gape`, pink gums and a dark throat
    between them, fangs top and bottom, a torn ear laid back, a red eye under a brow, the nose at the tip, and green
    drool hanging from the jaw."""
    p = B.new()
    jaw = B.new()
    K.shade(jaw, capsule((hx + 2, hy + 5), (hx + 10, hy + 5 + gape), 2.6, 1.7), FUR, R=2, bias=bias - 0.1)
    B.layer(p, jaw)
    mouth = K.P((hx + 3, hy + 3), (hx + 13, hy + 3), (hx + 11, hy + 4 + gape), (hx + 3, hy + 6))
    K.dab(p, mouth, "q")
    K.dab(p, {(x, y) for x, y in mouth if y <= hy + 3 or x > hx + 9}, "p")
    up = B.new()
    K.shade(up, ell(hx, hy, 7, 6) | capsule((hx + 3, hy + 1), (hx + 12, hy + 2), 3.8, 2.6), FUR, R=3, bias=bias + 0.05)
    K.lit_spike(up, (hx - 2, hy - 3), (hx - 8, hy - 10), 2.4, "L", "K", "k")      # the ear, laid back
    up[hy - 7][hx - 5] = "."                                                      # a tear in it
    K.ink(up, [(hx + 1, hy - 2), (hx + 4, hy - 1)])                               # the brow
    K.dab(up, [(hx + 3, hy), (hx + 4, hy)], "R")
    up[hy + 1][hx + 4] = "#"
    up[hy + 1][hx + 13] = "#"                                                     # the nose
    up[hy][hx + 13] = "#"
    K.ink(up, [(hx + 2, hy + 3), (hx + 12, hy + 3)], "p")                         # the gum line
    B.layer(p, up)
    fangs = B.new()
    for x in (hx + 5, hx + 8, hx + 11):
        K.lit_spike(fangs, (x, hy + 4), (x, hy + 6 + (1 if gape > 2 else 0)), 0.9, "T", "T", "L")
    for x in (hx + 6, hx + 9):
        K.lit_spike(fangs, (x, hy + 4 + gape), (x, hy + 2 + gape), 0.9, "T", "T", "L")
    for x, y in B.opaque(fangs):
        p[y][x] = fangs[y][x]
    for j in range(4):                                                            # drool from the jaw's corner
        p[hy + 6 + gape // 2 + j][hx + 4] = "g" if j < 3 else "G"
    return p


def ribs(p, chest):
    """The ribs showing through the mange on the chest's side: curved ink lines, each with a bone-light above it."""
    cx, cy, rx, ry = chest
    for i in range(4):
        x0 = int(cx - rx * 0.55 + i * 4)
        for j in range(6):
            x, y = x0 + j // 3, int(cy - 3 + j)
            if B.inside(x, y) and p[y][x] not in ".#":
                p[y][x] = "#"
                if p[y][x - 1] not in ".#":
                    p[y][x - 1] = "T" if j < 2 else "L"
    return p


def sores(p, pts, seed):
    for x, y in pts:
        if p[y][x] in "Kk" and K.h(x, y, seed) % 41 == 0:
            p[y][x] = "g"
            if p[y + 1][x] in "KkL":
                p[y + 1][x] = "G"
    return p


def dog(P):
    P = HD.scale_pose(P, SCALE)
    r = lambda *v: [x * SCALE for x in v]
    tor = HD.torso(P["chest"], P["waist"], P["haunch"], FUR)
    ribs(tor, P["chest"])
    sores(tor, B.opaque(tor), 7)
    HD.tufts(tor, P["back"], "L", "k", every=4, length=3, seed=2)
    tail = B.new()
    K.shade(tail, K.chain(P["tail"], r(2.6, 2.0, 1.7, 1.3)), FUR, R=2)
    HD.tufts(tail, P["tail"][1:], "K", "k", every=3, length=2, seed=4)
    nk = HD.neck(*P["neck"], FUR)
    HD.tufts(nk, P["mane"], "L", "k", every=3, length=4, seed=3)
    g = K.compose(
        tail,
        HD.leg(P["far_hind"], r(4.0, 2.8, 2.0, 1.8), FUR, CLAW, bias=-0.2),
        HD.leg(P["far_fore"], r(3.6, 2.4, 2.0, 1.8), FUR, CLAW, bias=-0.2),
        head(*P["far_head"], bias=-0.15),
        nk,
        tor,
        HD.leg(P["near_hind"], r(5.0, 3.2, 2.2, 2.0), FUR, CLAW),
        HD.leg(P["near_fore"], r(4.2, 2.8, 2.2, 2.0), FUR, CLAW),
        head(*P["near_head"]),
    )
    K.floor_shadow(g, *P["shadow"], rows=3)
    return g


IDLE = {
    "chest": (60, 60, 13, 12), "waist": (44, 61, 10, 7.5), "haunch": (29, 59, 11, 11),
    "back": [(20, 49), (34, 48), (46, 54), (56, 49)],
    "tail": [(19, 54), (12, 50), (8, 55), (6, 62)],
    "neck": ((63, 54), (72, 46), 8, 6.5),
    "mane": [(60, 47), (68, 40), (74, 37)],
    "far_hind": [(33, 63), (38, 71), (31, 80), (33, 88)],
    "far_fore": [(63, 66), (65, 75), (64, 83), (66, 88)],
    "near_hind": [(26, 62), (31, 72), (22, 80), (24, 88)],
    "near_fore": [(56, 66), (55, 76), (56, 83), (58, 88)],
    "far_head": (72, 33, 2),
    "near_head": (77, 47, 3),
    "shadow": (46, 56),
}

ATTACK = {
    # death-dog-bite: the pounce, the forelegs reaching, the hind legs thrown back, both heads lunging with jaws wide
    "chest": (63, 54, 13, 11), "waist": (46, 58, 10, 7.5), "haunch": (31, 61, 11, 10.5),
    "back": [(22, 52), (36, 51), (48, 51), (58, 44)],
    "tail": [(21, 57), (13, 52), (8, 50), (4, 53)],
    "neck": ((66, 48), (75, 42), 8, 6.5),
    "mane": [(63, 41), (71, 34), (77, 31)],
    "far_hind": [(34, 65), (32, 74), (25, 82), (21, 88)],
    "far_fore": [(67, 59), (74, 62), (80, 66), (86, 67)],
    "near_hind": [(27, 64), (21, 73), (13, 80), (9, 88)],
    "near_fore": [(60, 61), (66, 68), (73, 73), (79, 75)],
    "far_head": (77, 28, 6),
    "near_head": (80, 43, 7),
    "shadow": (44, 64),
}


def idle():
    return dog(IDLE)


def attack():
    return dog(ATTACK)


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("death_dog", frames, PAL, refs=[REF_FRAMES["idle"], REF_FRAMES["attack"]])
