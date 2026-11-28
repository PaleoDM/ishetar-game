"""The branded ogre's attack-scene sprite (96x96, facing right toward the heroes, front three-quarters): an original
design (D-103) after its approved map sprite (`tools/art-map/mon_ogre.py`): a hunched brute in olive-tan hide, the
small head low between huge shoulders, a heavy brow, tusks and a topknot, a hide loincloth, a knotted club, the
celestial brand (gold) on its right shoulder and the infernal brand (red) on its left. Grammar:
planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I ogre.py                    # writes out/ogre-battle.png (idle, attack)
    python3 -I ogre.py idle 30 20 80 60   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import mkit as K  # noqa: E402
from mkit import ell, chain, capsule  # noqa: E402

# 12 colours, ink included, on the Mega Drive's 8 levels, after the map sprite. Shared tones: the hide's browns are
# the club's wood; the skin's deep step is the wood's; bone is the tusks and nails (the highlight); each brand has
# its colour, the infernal one a dark step for its burn.
PAL = {
    "#": 0x000000,  # ink
    "z": 0x442222,  # skin, deep; the wood's deepest
    "s": 0x886644,  # skin shade
    "S": 0xCCAA66,  # skin, olive tan
    "U": 0xEECC88,  # skin, lit
    "h": 0x222222,  # its topknot
    "T": 0xEEEECC,  # tusks, nails (the highlight)
    "L": 0xAA6622,  # hide loincloth, the club's wood
    "l": 0x664422,  # hide and wood, dark
    "Y": 0xEECC44,  # the celestial brand
    "R": 0xEE4422,  # the infernal brand
    "r": 0x882222,  # the infernal brand's burn
}
SKIN = ["#", "z", "s", "S", "U"]
WOOD = ["#", "z", "l", "L"]
REF_FRAMES = {"idle": (K.ENEMIES + "cyclops", 0), "attack": (K.ENEMIES + "cyclops", 4)}


def vol(pts, ramp=SKIN, R=5, bias=0.0):
    p = B.new()
    K.shade(p, pts, ramp, R=R, bias=bias + 0.12)
    return p


def limb(pts, radii, bias=0.0):
    return vol(chain(pts, radii), R=4, bias=bias)


def fist(p, at, r=5.5, bias=0.0):
    x, y = at
    K.lumps(p, [(ell(x, y, r, r - 0.5), {"bias": bias})], SKIN, R=3)
    K.ink(p, [(x - 1, y - 2), (x - 1, y + 2)])          # the fingers' partings
    K.ink(p, [(x + 2, y - 2), (x + 2, y + 2)])
    for dx in (-2, 1, 4):
        if B.inside(x + dx, y - 3):
            p[y - 3][x + dx] = "T"                       # the nails
    return p


def foot(at, bias=0.0):
    x, y = at
    p = vol(ell(x, y, 7.5, 3.6), R=2, bias=bias)
    for dx in (2, 4, 6):
        p[y][x + dx] = "#"
        p[y - 1][x + dx + 1] = "T"
    return p


def head(hx, hy):
    """The small head, low and thrust toward the heroes: a heavy brow over small eyes, a broad nose, the jutting
    lower jaw with two tusks standing past the lip, a small ear at the back, the topknot tied up on the crown."""
    p = B.new()
    K.shade(p, ell(hx - 2, hy - 10, 4.5, 4) | K.spike((hx - 3, hy - 12), (hx - 8, hy - 18), 2.4), ["#", "h", "s"], R=2)
    p[hy - 7][hx - 3] = "L"
    p[hy - 7][hx - 2] = "L"
    p[hy - 7][hx - 1] = "l"
    K.shade(p, ell(hx, hy, 8, 8) | ell(hx + 5, hy + 4, 4.5, 4) | ell(hx + 3, hy + 6, 6, 3), SKIN, R=4, bias=0.18)
    K.lit_spike(p, (hx - 7, hy), (hx - 10, hy - 2), 1.8, "S", "s", "z")      # the ear
    for x in range(hx - 2, hx + 10):                                       # the heavy brow, lit on its ridge
        p[hy - 4][x] = "U"
        p[hy - 3][x] = "S" if x % 3 else "U"
    K.ink(p, [(hx - 2, hy - 2), (hx + 4, hy - 1), (hx + 10, hy - 2)])        # the brow's underside
    K.dab(p, [(hx + 1, hy), (hx + 2, hy), (hx + 3, hy), (hx + 6, hy), (hx + 7, hy)], "z")   # the sockets
    K.dab(p, [(hx + 2, hy), (hx + 7, hy)], "T")                              # small hard eyes
    K.dab(p, [(hx + 9, hy + 1), (hx + 9, hy + 2), (hx + 8, hy + 2)], "#")    # the nostril
    K.ink(p, [(hx + 1, hy + 5), (hx + 4, hy + 6), (hx + 9, hy + 5)])         # the mouth
    tk = B.new()
    K.lit_spike(tk, (hx + 3, hy + 7), (hx + 2, hy + 2), 1.4, "T", "T", "S")
    K.lit_spike(tk, (hx + 8, hy + 7), (hx + 8, hy + 3), 1.2, "T", "T", "S")
    for x, y in B.opaque(tk):
        p[y][x] = tk[y][x]
    return p


def brand_celestial(p, x, y):
    """A gold sunburst burned into the shoulder, a pale scar ring round it."""
    B.paste(p, """
...s...
.s.Y.s.
..YYY..
sYYUYYs
..YYY..
.s.Y.s.
...s...
""", x - 3, y - 3)
    return p


def brand_infernal(p, x, y):
    """A red horned sigil burned in, its burn dark round it."""
    B.paste(p, """
R.r.R
R.R.R
.RRR.
..R..
.rRr.
""", x - 2, y - 2)
    return p


def loincloth(top, hem, ragged=4):
    """The hide loincloth: a trapezoid with a ragged hem, folds from the belt, a rope belt with a knot."""
    (x0, x1, y0), (h0, h1, y1) = top, hem
    pts = K.P((x0, y0), (x1, y0), (h1, y1), (h0, y1))
    for x in range(int(h0), int(h1) + 1):              # the ragged hem
        if K.h(x, 1, 7) % ragged == 0:
            for j in range(1 + K.h(x, 2, 7) % 3):
                pts.add((x, int(y1) + j))
    p = B.new()
    K.shade(p, pts, WOOD, R=4, bias=0.2)
    for i, x in enumerate(range(int(x0) + 4, int(x1) - 2, 6)):     # folds from the belt
        x += K.h(i, 3, 5) % 3 - 1
        K.ink(p, [(x, int(y0) + 3), (x + (x - (x0 + x1) / 2) * 0.15, int(y1) - 1 - i % 3)], "l", where={"L"})
        K.ink(p, [(x - 1, int(y0) + 3), (x - 1, int(y0) + 6 + i % 3)], "L", where={"l"})
    for x in range(int(x0) - 1, int(x1) + 2):
        if B.inside(x, int(y0)):
            p[int(y0)][x] = "s" if x % 3 else "z"
            p[int(y0) + 1][x] = "#"
    return p


def club(a, b, ra=2.6, rb=6.5):
    """The knotted club: a tapered log of wood, lit along its top, knots and a crack."""
    p = vol(capsule(a, b, ra, rb), WOOD, R=3)
    (ax, ay), (bx, by) = a, b
    for t in (0.55, 0.75, 0.9):
        x, y = int(ax + (bx - ax) * t), int(ay + (by - ay) * t)
        K.dab(p, [(x, y), (x + 1, y)], "#")
        K.dab(p, [(x, y - 1)], "L")
    return p


def ogre(P):
    tor = B.new()
    K.lumps(tor, [(ell(*P["belly"]), {"bias": 0.05}), (ell(*P["chest"]), {"bias": 0.12}),
                  (ell(*P["far_sh"]), {"bias": 0.0}), (ell(*P["near_sh"]), {"bias": 0.15})], SKIN, span=0.6, R=6)
    cx, cy = P["chest"][:2]
    K.ink(tor, [(cx - 8, cy + 6), (cx - 2, cy + 9), (cx + 6, cy + 8)], where=set("zsSU"))   # the pecs' lower edge
    bx, by = P["belly"][:2]
    K.ink(tor, [(bx - 2, by + 4), (bx + 2, by + 5)], where=set("zsSU"))                       # the navel
    brand_infernal(tor, *P["brand_i"])
    parts = [
        club(*P["club"]) if P.get("club_behind") else None,
        limb(P["far_arm"], [7, 6, 5.5], bias=-0.15),
        limb(P["far_leg"], [8, 7, 6], bias=-0.15),
        foot(P["far_foot"], bias=-0.15),
        limb(P["near_leg"], [8.5, 7.5, 6.5]),
        foot(P["near_foot"]),
        tor,
        loincloth(*P["cloth"]),
        head(*P["head"]),
        club(*P["club"]) if not P.get("club_behind") else None,
        limb(P["near_arm"], [8, 7, 6]),
    ]
    g = K.compose(*parts)
    fs = B.new()
    fist(fs, P["far_arm"][-1], bias=-0.1)
    fist(fs, P["near_arm"][-1])
    B.layer(g, fs)
    # the hide's texture: warts and pits, a darker dab with its lit side above
    for y in range(1, B.N - 1):
        for x in range(B.N):
            if g[y][x] in "SU" and g[y - 1][x] in "SU" and K.h(x, y, 21) % 9 == 0:
                g[y][x] = "s"
                g[y - 1][x] = "U"
    brand_celestial(g, *P["brand_c"])    # on the near shoulder's cap, over the arm
    for extra in P.get("extra", []):
        B.layer(g, extra)
    K.floor_shadow(g, *P["shadow"], rows=3)
    return g


IDLE = {
    "belly": (50, 59, 17, 12), "chest": (48, 45, 20, 12), "near_sh": (30, 40, 11, 10), "far_sh": (66, 39, 9, 9),
    "brand_c": (28, 41), "brand_i": (67, 38),
    "head": (59, 26),
    "near_arm": [(28, 43), (21, 56), (25, 66)],
    "far_arm": [(68, 43), (75, 54), (73, 65)],
    "near_leg": [(40, 68), (37, 78), (36, 85)],
    "far_leg": [(57, 68), (61, 78), (61, 85)],
    "near_foot": (38, 87), "far_foot": (63, 87),
    "cloth": ((30, 66, 60), (28, 70, 76)),
    "club": ((25, 66), (12, 84)), "club_behind": False,
    "shadow": (46, 70),
}

ATTACK = {
    # ogre-club: the two-handed swing brought down at the heroes, the body twisted into it, the near foot thrown back
    "belly": (53, 60, 17, 12), "chest": (54, 46, 20, 12), "near_sh": (37, 41, 11, 10), "far_sh": (72, 41, 9, 9),
    "brand_c": (37, 42), "brand_i": (73, 40),
    "head": (66, 28),
    "near_arm": [(37, 44), (49, 52), (62, 49)],
    "far_arm": [(74, 44), (78, 53), (69, 52)],
    "near_leg": [(42, 68), (33, 77), (27, 85)],
    "far_leg": [(61, 68), (68, 77), (70, 85)],
    "near_foot": (28, 87), "far_foot": (72, 87),
    "cloth": ((33, 69, 60), (29, 73, 76)),
    "club": ((63, 49), (88, 72)), "club_behind": False,
    "shadow": (51, 76),
}


def idle():
    return ogre(IDLE)


def attack():
    return ogre(ATTACK)


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("ogre", frames, PAL, refs=[REF_FRAMES["idle"], REF_FRAMES["attack"]])
