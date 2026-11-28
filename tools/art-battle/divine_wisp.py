"""The divine wisp's attack-scene sprite (96x96, facing right toward the heroes): an original design (D-103) after its
approved map sprite (`tools/art-map/mon_divine_wisp.py`): a spark of Vessan's rotten divinity, a white core with two
dark eyes in pale and tarnished gold, flickering in Vessan's blue, the rot he carries clinging to its lower edge,
motes round it. It floats over a detached shadow. Grammar: planning/design/battle-sprite-grammar.md. Provenance:
README.md.

    python3 -I divine_wisp.py                    # writes out/divine_wisp-battle.png (idle, attack, cast)
    python3 -I divine_wisp.py idle 30 20 80 60   # ruled ASCII of a box of one frame
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import mkit as K  # noqa: E402
from mkit import ell  # noqa: E402

# 8 colours, ink included, on the Mega Drive's 8 levels, after the map sprite. The light runs inward from Vessan's
# blue at the rim through tarnished and pale gold to the white core (the highlight); the rot is two mossy tones.
PAL = {
    "#": 0x000000,  # ink
    "l": 0x6688CC,  # the blue glow, deep
    "L": 0xAACCEE,  # Vessan's blue glow
    "y": 0xCCAA44,  # tarnished gold
    "Y": 0xEEEEAA,  # pale gold light
    "W": 0xEEEEEE,  # the white core (the highlight)
    "g": 0x888866,  # the rot at its edges
    "G": 0x444422,  # the rot, deep
}
BANDS = [(1.3, "l"), (2.6, "L"), (4.0, "y"), (5.6, "Y"), (99, "W")]
REF_FRAMES = {"idle": (K.ENEMIES + "soulsower", 0), "attack": (K.ENEMIES + "soulsower", 3),
              "cast": (K.ENEMIES + "soulsower", 0)}


def light(pts, core=None, rcore=0):
    """A shape of light, banded inward by its depth from its own edge (blue rim, gold, white), checkered between
    bands; pixels within rcore of `core` are white."""
    p = B.new()
    d = K.dist(pts)
    for (x, y), v in d.items():
        i = next(j for j, (e, _) in enumerate(BANDS) if v <= e)
        lo = BANDS[i - 1][0] if i else 0
        if i and v - lo < 0.5 and (x + y) % 2:
            i -= 1
        k = BANDS[i][1]
        if core and math.hypot(x + 0.5 - core[0], y + 0.5 - core[1]) < rcore:
            k = "W"
        if k == "W" and K.h(x, y, 13) % 9 == 0:
            k = "Y"   # the core flickers
        p[y][x] = k
    return p


def flame_shape(cx, cy, r, tongues, sq=1.0):
    """An orb of radius r with tongues of flame [(angle_deg, length, half_width)] off its rim."""
    pts = ell(cx, cy, r * sq, r / sq)
    for ang, ln, w in tongues:
        a = math.radians(ang)
        bx, by = cx + math.cos(a) * (r - 2), cy + math.sin(a) * (r - 2)
        tx, ty = cx + math.cos(a) * (r + ln), cy + math.sin(a) * (r + ln)
        pts |= K.spike((bx, by), (tx, ty), w)
    return pts


def rot(p, pts, cy, tendrils):
    """The rot clinging to the lower rim: mossy crust where the light is thin, and tendrils hanging off it."""
    d = K.dist(pts)
    for (x, y), v in d.items():
        if y > cy + 3 and v < 3.2 and K.h(x, y, 11) % 3 != 0:
            p[y][x] = "g" if (K.h(x, y, 12) % 4 or v > 2) else "G"
    for path in tendrils:
        pp = []
        for a, b in zip(path, path[1:]):
            pp += B.line_pts(a[0], a[1], b[0], b[1])
        for i, (x, y) in enumerate(pp):
            p[y][x] = "g" if i < len(pp) - 2 else "G"
            if i < len(pp) // 2 and p[y][x + 1] == ".":
                p[y][x + 1] = "G"
    return p


def eyes(p, x, y, kind="open"):
    """Two dark eyes in the core, turned toward the heroes (the far one narrower)."""
    if kind == "open":
        B.paste(p, [".#..#.", "###.##", "###.##", ".#..#."], x - 1, y - 1)
    elif kind == "slit":
        B.paste(p, ["####.##", ".##...#"], x - 1, y)
    else:   # closed in the mending, two arcs
        B.paste(p, ["#..#.#.#", ".##...#."], x - 1, y)
    return p


def motes(pts):
    p = B.new()
    for i, (x, y) in enumerate(pts):
        K.sparkle(p, x, y, ["W", "L"] if i % 2 else ["W", "Y"], 1)
    return p


def shadow(g, cx, w):
    return B.shadow(g, 89, [(cx - w // 2 + 2, cx + w // 2 - 2), (cx - w // 2, cx + w // 2), (cx - w // 2 + 2, cx + w // 2 - 2)])


def idle():
    cx, cy = 48, 50
    pts = flame_shape(cx, cy, 13, [(-90, 14, 4), (-118, 9, 3.5), (-62, 10, 3.5), (-145, 6, 3), (-35, 6, 3),
                                   (100, 8, 3), (75, 5, 2.5)])
    body = light(pts, (cx + 1, cy - 1), 4.5)
    rot(body, pts, cy, [[(43, 62), (41, 65)], [(49, 63), (50, 68), (48, 71)], [(55, 61), (57, 64)]])
    eyes(body, cx + 1, cy - 2)
    g = K.compose(body, motes([(26, 36), (70, 32), (22, 60), (74, 58), (60, 22)]))
    return shadow(g, cx, 16)


def attack():
    # divine-wisp-touch: it darts at the heroes, stretched into a comet, its light streaming back in tongues, the
    # eyes narrowed
    cx, cy = 60, 52
    pts = flame_shape(cx, cy, 12, [(180, 22, 5), (160, 16, 4), (200, 15, 4), (140, 9, 3), (222, 9, 3),
                                   (-90, 5, 3)], sq=1.12)
    body = light(pts, (cx + 3, cy), 4.5)
    rot(body, pts, cy, [[(50, 62), (46, 66), (42, 67)], [(58, 63), (55, 68)]])
    eyes(body, cx + 3, cy - 1, "slit")
    g = K.compose(body, motes([(20, 40), (14, 58), (32, 70), (84, 40)]))
    return shadow(g, cx - 4, 18)


def rays(cx, cy, r0, r1, n=8):
    """Spokes of light round it as it mends its master, long and short in turn, each its own part."""
    p = B.new()
    for i in range(n):
        a = math.radians(i * 360 / n - 90)
        ln = r1 if i % 2 == 0 else r0 + (r1 - r0) * 0.55
        q = B.new()
        pts = K.spike((cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * ln, cy + math.sin(a) * ln), 2.2)
        for x, y in pts:
            q[y][x] = "Y" if math.hypot(x + 0.5 - cx, y + 0.5 - cy) < (r0 + ln) / 2 else "L"
        B.layer(p, q)
    return p


def cast():
    # divine-wisp-mend: it flares, spokes of light round it, motes rising, the eyes closed
    cx, cy = 48, 48
    pts = flame_shape(cx, cy, 14, [(-90, 12, 4), (-125, 8, 3.5), (-55, 8, 3.5), (0, 5, 3), (180, 5, 3), (90, 6, 3)])
    body = light(pts, (cx, cy - 1), 6)
    rot(body, pts, cy, [[(44, 62), (43, 68)]])
    eyes(body, cx, cy - 1, "closed")
    g = K.compose(rays(cx, cy, 18, 30), body, motes([(36, 14), (62, 12), (24, 26), (74, 30), (48, 8)]))
    return shadow(g, cx, 20)


def frames():
    return {"idle": idle(), "attack": attack(), "cast": cast()}


if __name__ == "__main__":
    K.run("divine_wisp", frames, PAL, refs=[REF_FRAMES["idle"], REF_FRAMES["attack"]])
