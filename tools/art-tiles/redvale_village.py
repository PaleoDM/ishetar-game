"""Chapter 2's Vegepygmy Village, pass 1 (DRAFT, not wired into the game): the field (hub) map mock, for approval.

    python3 -I redvale_village.py    # writes the map to drafts/redvale/village/vegepygmy-village.json, the new
                                     # objects to drafts/redvale/village/objects/, the sheet to
                                     # .snaps/art/map/vegepygmy-village-pass1.png, and prints the checks

The user's frame (D-346) and approved layout (D-347): 28x22, a little smaller than Ishetar (32x24). The entrance on the
south, where the party arrives from the Red Vale; the three elders' huts in a row at the north, Sprigg's the biggest
in the middle with Sprigg before it, Truffle's (an anvil out front) and Toad's either side; to the east Pinto's
wagon (approved, D-344) with Pinto beside it, and trading stalls round a communal fungal instrument (the user's "a
communal djidirido or otherwise weird fungal instrumant"); to the west Melora's shrine, version A, the cradle
(approved, D-333) in a quiet grove, with the wake spot before it (a defeat in the Red Vale wakes the party there);
in the middle the Great Toadstool Circle (the user's recap) with the compost pit beside it, where the villagers and
the thornys gather; giant mushroom caps for shade instead of trees (the sun harms vegepygmies).

The look follows the approved overworld icon of the village (redvale_places.village): giant red toadstool houses with
lichen-white spots, straw gills and pale stems with round bark doors, moss-and-frond domes, a ring of toadstools.
The ground is the approved Red Vale set (redvale.py: the olive grass, weeds, scrub, the path with its olive lip, the
crater's ridge for the map's edge); the people are their approved map sprites (tools/art-map: npc_sprigg, the
vegepygmy man, woman, boy and girl, the thorny, npc_pinto); Truffle and Toad wear the generic adult sprites (D-316).

New pieces, all objects drawn here by hand (literal rows, ellipses and hand-placed stamps, no rng), outlined in ink
like the town's objects, lit from the upper left, at most 16 colours each, every colour a kit key (redvale.VPAL) or
the vegepygmies' sage '_' (redvale_places.PPAL, the icon's one new key):
- the elders' huts: Sprigg's (120x96, the grandest: the icon's red toadstool, a smaller one grown on its side, a
  shelf-fungus stair, a sprig of leaves on its crown), Truffle's (72x72, a knobbly brown cap with a smoking tube
  chimney: the smith's) and Toad's (72x72, a tall warty sage cap hung with drying herbs, a teal glow in the window:
  the arcanist's);
- the villagers' huts: moss-and-frond domes (72x48, two variants);
- the giant mushroom caps for shade: broad parasols on tall stems (72x72 and 72x48), their shade on the ground
  round the stem's foot, where the party can walk;
- the Great Toadstool Circle's toadstools (24x24, three variants), the compost pit (72x24, steaming, a leaf-wrapped
  bundle cooking in it), two trading stalls (72x48), the fungal instrument (72x72) and Truffle's anvil (24x24).

Every object is anchored bottom-centre on its square, as the game draws them, and is solid there. The squares its art
covers are blocked with `valeBlocked` (the vale's grass, blocked: as the town's plazaWell under the well), except
the squares beside a cap's stem, which are its walkable shade. Wiring later: the objects into objects.build() and the
catalog, `valeBlocked` into terrain.json; the map's legend chars as the build assigns them.
"""
import json
import math
import os
import sys
from collections import deque

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "art-map"))
from kit import N, to_image  # noqa: E402
import objects as ob  # noqa: E402
import redvale as rv  # noqa: E402
import redvale_places as rp  # noqa: E402  (PPAL: the vale's keys and the vegepygmies' sage '_')

NAME = "vegepygmy-village"
OUT_DIR = os.path.join(rv.DRAFTS, "village")
OUT_OBJ = os.path.join(OUT_DIR, "objects")
OUT_JSON = os.path.join(OUT_DIR, NAME + ".json")
OUT_PNG = os.path.join(rv.ROOT, ".snaps", "art", "map", NAME + "-pass1.png")
PAL = rp.PPAL
SHADE = "/"                                               # the vale's dark olive: shade on the ground


# ================================================================ drawing helpers
def inside_ell(x, y, cx, cy, rx, ry):
    return ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1


def fill_ell(c, cx, cy, rx, ry, key):
    for y in range(c.h):
        for x in range(c.w):
            if inside_ell(x, y, cx, cy, rx, ry):
                c.set(x, y, key)


def ramp(l, keys, cuts=(0.85, 0.25, -0.35, -0.85)):
    """keys lit to deep; l the light (upper left high)."""
    for k, cut in zip(keys, cuts):
        if l > cut:
            return k
    return keys[-1] if len(keys) > len(cuts) else keys[-1]


def layer(c, part):
    """A part in front: its own canvas outlined in ink, laid over what's drawn (its ink ring over the rest)."""
    part.outline()
    c.stamp(part.rows(), 0, 0)


def cap(c, cx, cy, rx, ry, keys, rim=2.0, cuts=(0.95, 0.3, -0.3, -0.85), bell=False):
    """A mushroom cap seen from a little above: the dome (an upper half-ellipse on (cx, cy), or with bell a
    pointed bell like a wizard's hat), its front rim bowing down `rim` px in the middle; lit from the upper left,
    keys hi, lit, mid, shade, deep."""
    for y in range(c.h):
        for x in range(c.w):
            dx = (x + 0.5 - cx) / rx
            if abs(dx) > 1:
                continue
            dy = (y + 0.5 - cy) / ry
            if y + 0.5 < cy:
                if bell and (dy < -1 or abs(dx) > (1 - abs(dy)) ** 0.62):
                    continue
                if not bell and dx * dx + dy * dy > 1:
                    continue
            elif y + 0.5 >= cy + rim * (1 - dx * dx) + 0.5:
                continue
            l = -0.75 * dx - 1.1 * ((y + 0.5 - (cy - 0.55 * ry)) / ry)
            if y + 0.5 >= cy - 0.5:
                l = min(l, -0.5)                          # the rim's front, under the dome's curve
            c.set(x, y, ramp(l, keys, cuts))


def rim_y(x, cx, cy, rx, rim):
    dx = (x + 0.5 - cx) / rx
    return cy + rim * (1 - dx * dx)


def gills(c, cx, cy, rx, rim, depth, keys="kj", x0=None, x1=None):
    """The gills under the cap's front rim: a band `depth` px deep in stripes, narrower than the cap."""
    for x in range(c.w):
        dx = (x + 0.5 - cx) / rx
        if abs(dx) > 0.86 or (x0 is not None and not x0 <= x <= x1):
            continue
        top = int(rim_y(x, cx, cy, rx, rim))
        d = max(1, int(round(depth * (1 - dx * dx * 1.1))))
        for y in range(top, top + d):
            c.set(x, y, keys[0] if x % 2 == 0 else keys[1])


def spot(c, x, y, rows, keys="xw"):
    """A lichen spot: rows of 'a' (lit) and 'b' (its shaded edge)."""
    for dy, r in enumerate(rows):
        for dx, ch in enumerate(r):
            if ch == "a":
                c.set(x + dx, y + dy, keys[0])
            elif ch == "b":
                c.set(x + dx, y + dy, keys[1])


SPOT_L = [".aa.", "aaab", "aabb", ".bb."]
SPOT_M = [".aa", "aab", "ab."]
SPOT_S = ["ab"]
SPOT_W = [".aaa.", "aaaab", ".abb."]                      # flattened, near the rim


def stem(c, x0, x1, y0, y1, keys="xwvu", flare=0):
    """A pale stem, a cylinder lit from the left: x0..x1 wide from y0 to y1, its foot flaring `flare` px."""
    for y in range(y0, y1 + 1):
        f = 0
        if flare and y > y1 - flare:
            f = (y - (y1 - flare)) // 1
        a, b = x0 - f, x1 + f
        for x in range(a, b + 1):
            t = (x - a) / max(1, b - a)
            c.set(x, y, keys[0] if t < 0.18 else keys[1] if t < 0.62 else keys[2] if t < 0.88 else keys[3])


def round_door(c, x0, w, y0, y1, frame="j", wood="i", gap="h", knob=None):
    """A round-topped bark door, w wide, from y0 (the arch's top) to y1: its frame, planks with gaps, a knob."""
    cx = x0 + w / 2
    r = w / 2
    for y in range(y0, y1 + 1):
        for x in range(x0, x0 + w):
            if y < y0 + r and ((x + 0.5 - cx) ** 2 + (y + 0.5 - (y0 + r)) ** 2) > r * r:
                continue
            edge = (x in (x0, x0 + w - 1)) or (y < y0 + r and ((x + 0.5 - cx) ** 2 + (y + 0.5 - (y0 + r)) ** 2) >
                                                  (r - 1.2) ** 2)
            c.set(x, y, frame if edge else (gap if (x - x0) % 3 == 0 else wood))
    if knob:
        c.set(x0 + w - 3, y0 + int(r) + (y1 - y0 - int(r)) // 2, knob)


def round_window(c, x, y, d, glass, frame="j"):
    cx, cy, r = x + d / 2, y + d / 2, d / 2
    for yy in range(y, y + d):
        for xx in range(x, x + d):
            q = (xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2
            if q <= r * r:
                c.set(xx, yy, frame if q > (r - 1.1) ** 2 else glass)


def ground_shade(c, cx, cy, rx, ry):
    """The shade on the ground (no ink): an ellipse in the vale's dark olive, drawn first, under everything."""
    for y in range(c.h):
        for x in range(c.w):
            if inside_ell(x, y, cx, cy, rx, ry):
                c.set(x, y, SHADE)


def finish(c, shade):
    """Lay the outlined art over its ground shade."""
    out = ob.C(c.w, c.h)
    out.stamp(shade.rows(), 0, 0)
    c.outline()
    out.stamp(c.rows(), 0, 0)
    return out


# ================================================================ the elders' huts
RED = "BAAzz"          # hi, lit, mid, shade, deep: the icon's red cap (A, z), a warm sheen (B)
BROWN = "NNMLh"        # Truffle's knobbly cap
SAGE = "__><;"         # Toad's warty cap: the vegepygmies' sage into the vale's mosses


def hut_toad():
    """Toad's hut (72x72): a tall warty sage cap like a toad's back on a pale stem, a round bark door, a round
    window with a teal glow (the arcanist's), drying herbs hung under the rim, a cluster of teal-glowing little
    fungi by the door."""
    sh = ob.C(72, 72)
    ground_shade(sh, 44, 69, 30, 3.6)
    c = ob.C(72, 72)
    body = ob.C(72, 72)
    stem(body, 20, 51, 38, 69, keys="xwvv", flare=4)
    round_door(body, 30, 12, 50, 69, knob="k")
    round_window(body, 23, 43, 7, "2")
    body.set(25, 45, "3"), body.set(26, 45, "3"), body.set(25, 46, "3")
    for (x, y) in ((44, 44), (45, 45), (47, 56), (48, 57), (22, 60), (23, 61)):
        body.set(x, y, "v")                               # the stem's grain
    layer(c, body)
    g = ob.C(72, 72)
    gills(g, 36, 36, 34, 4.0, 4)
    layer(c, g)
    top = ob.C(72, 72)
    cap(top, 36, 36, 35.5, 36, SAGE, rim=4.0, cuts=(1.0, 0.35, -0.25, -0.8), bell=True)
    for (x, y) in ((33, 9), (38, 15), (30, 19), (43, 22), (24, 26), (35, 26), (50, 29), (16, 31), (28, 32),
                   (58, 33), (42, 34), (9, 35)):
        k = top.get(x, y)
        if k and k != ".":                                # the warts: a dark bump with a lit cap
            top.set(x, y, "_" if k in "_>" else ">"), top.set(x + 1, y + 1, ";"), top.set(x + 1, y, ";")
    layer(c, top)
    herbs = ob.C(72, 72)                                  # bundles of drying herbs tied under the rim
    for (x, y, n) in ((17, 39, 7), (52, 39, 8), (57, 38, 5)):
        herbs.set(x, y - 1, "j")
        for i in range(n):
            herbs.set(x, y + i, "c" if i % 2 else "k"), herbs.set(x + 1, y + i, "k" if i % 2 else "c")
    layer(c, herbs)
    glow = ob.C(72, 72)                                   # the little teal fungi by the door
    for (x, y) in ((44, 64), (47, 66), (50, 63)):
        glow.stamp([".33.", "3322", ".vv.", ".vv."], x, y)
    layer(c, glow)
    return finish(c, sh)


def hut_truffle():
    """Truffle's hut (72x72): a squat knobbly brown cap like a truffle's on a broad pale stem, a stubby tube-fungus
    chimney through the cap with an ember's glow and smoke (the smith's), a round bark door, a round window."""
    sh = ob.C(72, 72)
    ground_shade(sh, 44, 69, 30, 3.6)
    c = ob.C(72, 72)
    body = ob.C(72, 72)
    stem(body, 14, 57, 33, 69, keys="xwvv", flare=4)
    round_door(body, 30, 12, 47, 69, knob="k")
    round_window(body, 47, 40, 7, "h")
    body.set(49, 42, "k")
    for (x, y) in ((22, 40), (23, 41), (52, 58), (19, 60), (40, 38)):
        body.set(x, y, "v")
    layer(c, body)
    tube = ob.C(72, 72)                                   # the chimney, behind the cap's crown
    stem(tube, 47, 54, 5, 18, keys="xwvv")
    for x in range(46, 56):
        tube.set(x, 4, "v")
    for x in range(48, 54):
        tube.set(x, 4, "h")
    tube.set(50, 4, "B"), tube.set(51, 4, "P"), tube.set(52, 4, "B")
    layer(c, tube)
    smoke = ob.C(72, 72)
    for (x, y, rr) in ((52, 1.5, 1.8), (57, 0.5, 1.4)):
        fill_ell(smoke, x, y, rr + 0.6, rr, "q")
    smoke.set(51, 1, "r"), smoke.set(56, 0, "r")
    c.stamp(smoke.rows(), 0, 0)                           # smoke has no ink
    g = ob.C(72, 72)
    gills(g, 36, 31, 34, 3.0, 3)
    layer(c, g)
    top = ob.C(72, 72)
    cap(top, 36, 31, 35.5, 22, BROWN, rim=3.0, cuts=(1.05, 0.35, -0.3, -0.85))
    for (x, y) in ((20, 14), (33, 10), (14, 23), (27, 20), (43, 17), (56, 20), (38, 27), (24, 28), (61, 27),
                   (8, 30), (48, 26)):
        k = top.get(x, y)
        if k and k != ".":                                # the knobs: lit on top, a shaded underside
            top.set(x, y, "N"), top.set(x + 1, y, "N" if k == "N" else "M"), top.set(x, y + 1, "L"),
            top.set(x + 1, y + 1, "h")
    for (x, y) in ((17, 18), (30, 15), (40, 22), (52, 25), (12, 27), (35, 31), (58, 30)):
        if top.get(x, y) not in (None, "."):
            top.set(x, y, "k")                            # speckles
    layer(c, top)
    tongs = ob.C(72, 72)                                  # tongs hung by the door
    for i in range(7):
        tongs.set(25, 52 + i, "q"), tongs.set(27, 52 + i, "r" if i < 5 else "q")
    tongs.set(26, 52, "q")
    layer(c, tongs)
    return finish(c, sh)


def hut_sprigg():
    """Sprigg's hut (120x96), the grandest: the overworld icon's red toadstool, lichen-spotted, on a tall pale stem
    with a wide round door and two windows; a smaller toadstool grown on its west side as a second room, its own
    door; a stair of shelf fungi climbing the stem's east side; a sprig of leaves sprouting from the crown."""
    sh = ob.C(120, 96)
    ground_shade(sh, 70, 93, 52, 4.2)
    c = ob.C(120, 96)
    main = ob.C(120, 96)
    stem(main, 44, 93, 36, 93, keys="xwvv", flare=5)
    round_door(main, 61, 16, 66, 93, knob="k")
    round_window(main, 50, 48, 9, "h")
    round_window(main, 82, 46, 8, "h")
    main.set(53, 50, "k"), main.set(84, 48, "k")
    for (x, y) in ((56, 42), (57, 43), (88, 64), (89, 65), (50, 72), (51, 73), (78, 80), (90, 84)):
        main.set(x, y, "v")
    layer(c, main)
    g = ob.C(120, 96)
    gills(g, 69, 33, 50, 5.0, 5)
    layer(c, g)
    top = ob.C(120, 96)
    cap(top, 69, 33, 50.5, 27, RED, rim=5.0, cuts=(0.8, 0.25, -0.35, -0.8))
    for (x, y, s) in ((44, 14, SPOT_L), (58, 10, SPOT_M), (75, 13, SPOT_L), (92, 16, SPOT_M), (31, 24, SPOT_M),
                      (52, 22, SPOT_W), (66, 25, SPOT_M), (84, 26, SPOT_W), (103, 25, SPOT_M), (40, 31, SPOT_W),
                      (96, 33, SPOT_S), (26, 33, SPOT_S), (110, 31, SPOT_S), (72, 34, SPOT_W)):
        spot(top, x, y, s)
    layer(c, top)
    sprig = ob.C(120, 96)                                 # the sprig sprouting from the crown
    for (x, y) in ((68, 7), (68, 6), (69, 5), (69, 4), (70, 3)):
        sprig.set(x, y, "i")
    sprig.stamp([".dd..", "dddc.", ".ccc."], 63, 1)
    sprig.stamp(["..dd", ".ddc", "..c."], 70, 0)
    sprig.stamp(["dd.", "dcc"], 70, 4)
    layer(c, sprig)
    stair = ob.C(120, 96)                                 # shelf fungi up the stem's east side
    for (x, y, w) in ((92, 84, 9), (95, 74, 8), (92, 64, 8), (95, 54, 7)):
        for i in range(w):
            stair.set(x + i, y, "k"), stair.set(x + i, y + 1, "j")
        stair.set(x + w - 1, y + 1, "i")
    layer(c, stair)
    side = ob.C(120, 96)                                  # the second room: a smaller toadstool on the west side
    stem(side, 9, 33, 62, 93, keys="xwvv", flare=3)
    round_door(side, 16, 10, 76, 93, knob="k")
    layer(c, side)
    g2 = ob.C(120, 96)
    gills(g2, 21, 60, 20, 3.0, 3)
    layer(c, g2)
    top2 = ob.C(120, 96)
    cap(top2, 21, 60, 21, 15, RED, rim=3.0, cuts=(1.0, 0.25, -0.35, -0.8))
    for (x, y, s) in ((10, 50, SPOT_M), (20, 47, SPOT_M), (29, 52, SPOT_S), (14, 57, SPOT_W), (32, 58, SPOT_S)):
        spot(top2, x, y, s)
    layer(c, top2)
    moss = ob.C(120, 96)                                  # moss at the stems' feet
    for (x, y, w) in ((38, 92, 6), (95, 92, 8), (5, 92, 5)):
        for i in range(w):
            moss.set(x + i, y, ">" if i % 3 else ";")
            if 0 < i < w - 1:
                moss.set(x + i, y - 1, ">")
    layer(c, moss)
    return finish(c, sh)


# ================================================================ the villagers' huts: moss domes
MOSS = "__>>;"


def dome(v):
    """A villager's hut (72x48): a dome of moss and fronds (the icon's), lichen specks, a round bark door; v0 has
    a round window and fronds along its crown, v1 a little red toadstool grown on its side and a frond crest."""
    sh = ob.C(72, 48)
    ground_shade(sh, 42, 45, 31, 3.2)
    c = ob.C(72, 48)
    fr = ob.C(72, 48)
    fronds = (((29, 11), -1), ((36, 9), 0), ((44, 11), 1)) if v == 0 else (((28, 12), -1), ((41, 10), 1))
    for (x, y), side in fronds:                           # fern fronds arching from the crown, lichen-tipped
        for i in range(12):
            fx = x + side * (i * i) // 12 + (0 if side else (i % 2))
            fy = y - i + (i * i) // 18
            fr.set(fx, fy, ">")
            if i % 2 == 0 and i > 0:                      # its leaflets
                fr.set(fx - 1, fy, "_"), fr.set(fx + 1, fy + 1, ">")
        fr.set(x + side * 121 // 12, y - 11 + 121 // 18 - 1, "x")
    layer(c, fr)
    d = ob.C(72, 48)
    for y in range(48):
        for x in range(72):
            if not inside_ell(x, y, 36, 47, 34.5, 39) or y > 45:
                continue
            h = ((x // 3) * 73856093 ^ (y // 2) * 19349663) % 7
            l = -0.8 * (x + 0.5 - 36) / 34.5 - 1.0 * ((y + 0.5 - 20) / 39) + (h - 3) * 0.09
            d.set(x, y, ramp(l, MOSS, (0.8, 0.3, -0.2, -0.6)))
    for (x, y) in ((24, 14), (37, 10), (48, 16), (18, 26), (55, 24), (30, 22), (61, 33), (12, 36), (43, 28)):
        d.set(x, y, "x")                                  # lichen
    round_door(d, 30, 12, 26, 45, knob="k")
    if v == 0:
        round_window(d, 50, 25, 7, "h")
    layer(c, d)
    if v == 1:
        t = ob.C(72, 48)
        cap(t, 15, 30, 7, 5, "BAAzz", rim=1.5)
        spot(t, 12, 27, ["ab"]), spot(t, 16, 26, ["a"])
        stem(t, 13, 16, 31, 36, keys="xwvv")
        layer(c, t)
    return finish(c, sh)


# ================================================================ the giant mushroom caps (shade)
PARASOL = "xxwvu"


def parasol(h):
    """A giant parasol mushroom for shade (72 x h, h 72 or 48): a broad flat cap with brown scales and a nub on
    top, high over a tall thin stem with a ring; its shade on the ground round the stem's foot (the squares beside
    the stem are walkable: the hero stands in the shade, under the cap's edge)."""
    tall = h == 72
    cy = 20 if tall else 16
    sh = ob.C(72, h)
    ground_shade(sh, 41, h - 4, 30, 4.5)
    c = ob.C(72, h)
    s = ob.C(72, h)
    stem(s, 32, 39, cy, h - 3, keys="xwvv", flare=3)
    for x in range(30, 42):                               # the ring on the stem
        s.set(x, cy + (16 if tall else 9), "w"), s.set(x, cy + (17 if tall else 10), "v")
    for i, y in enumerate(range(cy + 2, h - 6, 3)):        # the stem's snakeskin bands
        s.set(34 + i % 3, y, "v")
    layer(c, s)
    g = ob.C(72, h)
    gills(g, 36, cy, 34, 3.0, 3)
    layer(c, g)
    top = ob.C(72, h)
    cap(top, 36, cy, 35.5, cy - 2 if tall else cy - 3, PARASOL, rim=3.0, cuts=(0.9, 0.3, -0.3, -0.8))
    for (x, y) in ((18, 9), (27, 7), (44, 7), (53, 10), (12, 14), (24, 12), (36, 12), (48, 13), (60, 15),
                   (8, 18), (19, 17), (31, 17), (42, 18), (55, 19), (64, 19)):
        yy = y if tall else max(3, y - 3)
        if top.get(x, yy) not in (None, "."):             # the brown scales
            top.set(x, yy, "M"), top.set(x + 1, yy, "L")
    for (x, y) in ((33, 2), (34, 1), (35, 1), (36, 1), (37, 2)) if tall else ((34, 1), (35, 1), (36, 1)):
        top.set(x, y, "M")                                # the nub
    top.set(34, 2 if tall else 2, "N")
    layer(c, top)
    return finish(c, sh)


# ================================================================ the Great Toadstool Circle
def toadstool(v):
    """One of the circle's big toadstools (24x24, the icon's red with lichen spots): v0 one tall, v1 one with a
    small one at its foot, v2 a squat broad one."""
    sh = ob.C(24, 24)
    ground_shade(sh, 14, 21.5, 8, 2.2)
    c = ob.C(24, 24)
    if v == 1:
        sm = ob.C(24, 24)
        stem(sm, 17, 19, 17, 21, keys="xwvv")
        cap(sm, 18, 16, 4.5, 3, RED, rim=1.0)
        sm.set(17, 14, "x")
        layer(c, sm)
    s = ob.C(24, 24)
    x0, x1, top = (9, 13, 10) if v != 2 else (8, 14, 12)
    stem(s, x0, x1, top, 21, keys="xwvv", flare=1)
    layer(c, s)
    t = ob.C(24, 24)
    if v == 2:
        gills(t, 11.5, 11, 10.5, 1.5, 2)
        cap(t, 11.5, 11, 11, 7, RED, rim=1.5)
        spot(t, 6, 7, SPOT_M), spot(t, 13, 5, SPOT_M), spot(t, 17, 9, SPOT_S), spot(t, 10, 10, ["aab"])
    else:
        gills(t, 11, 10, 9, 1.5, 2)
        cap(t, 11, 10, 9.5, 8, RED, rim=1.5)
        spot(t, 6, 5, SPOT_M), spot(t, 12, 3, SPOT_M), spot(t, 15, 8, SPOT_S), spot(t, 9, 9, ["aab"])
    layer(c, t)
    if v == 1:
        c.stamp(["a"], 0, 0) if False else None
    return finish(c, sh)


# ================================================================ the compost pit
def compost_pit():
    """The compost pit (72x24) where meat slow-cooks: a long oval pit rimmed with stones and woven sticks, dark
    compost heaped in it, a big leaf-wrapped bundle tied with twine half buried in the middle, steam rising."""
    c = ob.C(72, 24)
    pit = ob.C(72, 24)
    for y in range(24):
        for x in range(72):
            if inside_ell(x, y, 36, 15.5, 34, 7.5):
                pit.set(x, y, "h")
    for y in range(24):
        for x in range(72):
            if inside_ell(x, y, 36, 15, 30, 5.5):
                l = -0.6 * (x + 0.5 - 36) / 30 - 1.0 * (y + 0.5 - 13) / 5.5
                pit.set(x, y, "i" if l > 0.5 else "h" if l > -0.4 else "U")
    for (x, y) in ((14, 13), (22, 12), (31, 11), (47, 11), (55, 12), (60, 14), (19, 16), (51, 17), (40, 17)):
        pit.set(x, y, "j")                                # crumbs of turned compost
    layer(c, pit)
    rim = ob.C(72, 24)                                    # the rim: stones and woven sticks round the front
    for x in range(72):
        if not inside_ell(x, 21, 36, 15.5, 34.5, 7.8):
            continue
        y = int(15.5 + 7.0 * math.sqrt(max(0.0, 1 - ((x + 0.5 - 36) / 34.5) ** 2)))
        if (x // 5) % 3 == 0:
            rim.set(x, y, "q"), rim.set(x, y - 1, "r" if x % 5 < 2 else "q"), rim.set(x, y + 1, "p")
        else:
            rim.set(x, y, "j" if x % 2 else "i"), rim.set(x, y - 1, "j" if x % 2 == 0 else "i")
    layer(c, rim)
    bundle = ob.C(72, 24)
    for y in range(24):
        for x in range(72):
            if inside_ell(x, y, 37, 13, 9, 4.2):
                l = -0.7 * (x + 0.5 - 37) / 9 - 1.0 * (y + 0.5 - 12) / 4.2
                bundle.set(x, y, "d" if l > 0.4 else "c" if l > -0.4 else "b")
    for x in (32, 38, 43):                                # twine round it
        for y in range(9, 18):
            if bundle.get(x, y) not in (None, "."):
                bundle.set(x, y, "k")
    for (x, y) in ((30, 11), (35, 10), (41, 11), (45, 13)):
        bundle.set(x, y, "e")                             # leaf veins catching the light
    layer(c, bundle)
    steam = ob.C(72, 24)
    for (x, y) in ((20, 4), (21, 3), (21, 2), (20, 1), (50, 5), (51, 4), (51, 3), (50, 2), (36, 2), (37, 1),
                   (28, 6), (29, 5), (58, 6), (59, 5), (44, 3), (45, 2)):
        steam.set(x, y, "s" if y < 4 else "r")
    c.stamp(steam.rows(), 0, 0)                           # steam has no ink
    return c


# ================================================================ the trading stalls
def stall(v):
    """A trading stall (72x48): a counter of shelf fungus on two stumps under a flat cap stretched on two stalks as
    an awning. v0: a tan cap; baskets of mushrooms and roots, gourds. v1: a moss-green cap; strings of drying fungi
    hung from its edge, clay jars, leaf-wrapped parcels."""
    sh = ob.C(72, 48)
    ground_shade(sh, 40, 45, 32, 3.0)
    c = ob.C(72, 48)
    posts = ob.C(72, 48)
    for x0 in (6, 62):
        stem(posts, x0, x0 + 3, 12, 45, keys="xwvv" if v == 0 else "xxvv")
    layer(c, posts)
    counter = ob.C(72, 48)
    for y in range(30, 46):
        for x in range(4, 68):
            if y < 34:
                counter.set(x, y, "k" if y == 30 else "j" if y < 33 else "i")
            elif x in range(8, 14) or x in range(58, 64):
                counter.set(x, y, "i" if (x - 8) % 6 < 3 else "h")   # the stumps under it
    for x in range(4, 68, 7):
        counter.set(x, 31, "i")
    layer(c, counter)
    goods = ob.C(72, 48)
    if v == 0:
        for bx in (10, 30, 50):                           # baskets
            goods.stamp(["jkjkjkjkjk", "ijkjkjkjki", ".iiiiiiii."], bx, 27)
        goods.stamp([".AA.AA..", "AxAAAxA.", ".vv.vv.."], 11, 24)  # red toadstools in one
        goods.stamp(["B.BB.B..", "BBBBBBB.", ".B.B.B.."], 31, 25)  # roots in the next
        goods.stamp([".ON.", "ONNM", ".MM."], 52, 24), goods.stamp([".ON", "ONM"], 57, 25)  # gourds
    else:
        for jx in (12, 22, 46):                           # clay jars
            goods.stamp([".pp.", "qqpp", "qppp", "qppp", ".pp."], jx, 25)
        goods.stamp(["cdc.cdc", "dcckdcc", "ccccccc"], 30, 27)       # leaf parcels, tied
        goods.stamp(["ccd", "ckc"], 54, 27)
    layer(c, goods)
    roof = ob.C(72, 48)
    keys = "xxwvu" if v == 0 else "__>><"
    cap(roof, 36, 12, 36, 11, keys, rim=2.5, cuts=(0.95, 0.3, -0.3, -0.8))
    if v == 0:
        for (x, y) in ((16, 6), (28, 4), (42, 4), (54, 6), (10, 10), (22, 9), (34, 9), (47, 9), (60, 10)):
            roof.set(x, y, "M"), roof.set(x + 1, y, "L")
    else:
        for (x, y) in ((20, 5), (38, 3), (52, 6), (12, 10), (30, 9), (45, 10), (61, 11)):
            roof.set(x, y, "x")
    layer(c, roof)
    if v == 1:
        hang = ob.C(72, 48)                               # strings of drying fungi from the awning's edge
        for x in (14, 24, 48, 58):
            for i, y in enumerate(range(15, 23)):
                hang.set(x, y, "k" if i % 3 == 2 else "j")
            hang.set(x - 1, 17, "k"), hang.set(x + 1, 20, "k")
        layer(c, hang)
    return finish(c, sh)


# ================================================================ the fungal instrument
PIPE = "xwvu"


def sweep(c, pts, radius, keys=PIPE, bands=None):
    """A tube swept along the polyline pts, its radius radius(t) for t 0..1 along it, lit from the upper left
    across its length (keys lit to deep); growth bands every `bands` px along it."""
    samples = []
    total = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    acc = 0.0
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        seg = math.dist(pts[i], pts[i + 1])
        nx, ny = -(y1 - y0) / seg, (x1 - x0) / seg        # the normal, turned to face the shaded lower right
        if nx + ny < 0:
            nx, ny = -nx, -ny
        for j in range(int(seg * 3)):
            f = j / (seg * 3)
            samples.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, (acc + seg * f) / total, acc + seg * f, nx, ny))
        acc += seg
    for y in range(c.h):
        for x in range(c.w):
            best = None
            for (sx, sy, t, d, nx, ny) in samples:
                r = radius(t)
                ox, oy = x + 0.5 - sx, y + 0.5 - sy
                if ox * ox + oy * oy <= r * r and (best is None or t > best[0]):
                    best = (t, (ox * nx + oy * ny) / r, d)
            if best:
                t, u, d = best
                k = keys[0] if u < -0.55 else keys[1] if u < 0.15 else keys[2] if u < 0.7 else keys[3]
                if bands and int(d) % bands == 0 and 0.08 < t < 0.8:
                    k = "k" if u < 0.15 else "j"
                c.set(x, y, k)


def mouth(c, cx, cy, rx, ry):
    """An open pipe mouth seen from a little above: a lit rim, dark inside, a teal glow on its far inner wall."""
    for y in range(c.h):
        for x in range(c.w):
            q = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
            if q > 1:
                continue
            inner = ((x + 0.5 - cx) / (rx - 1.3)) ** 2 + ((y + 0.5 - cy) / max(0.8, ry - 1.0)) ** 2
            if inner > 1:
                c.set(x, y, "x" if (x + 0.5 < cx and y + 0.5 < cy + ry * 0.3) else "w" if y + 0.5 < cy else "v")
            else:
                wall = y + 0.5 < cy - ry * 0.05 and inner > 0.3
                c.set(x, y, "2" if wall else "U")
    c.set(int(cx - rx * 0.3), int(cy - ry * 0.45), "3")


def instrument():
    """The communal fungal instrument (72x72): hollow fungal pipes of graded heights grown together from one gnarled
    root like an organ's, ringed with growth bands, open at the top with a faint teal
    glow down inside; on the west a great horn grown from the same root climbs and curls west, flaring into a wide
    trumpet's bell. Round the root three short mouthpiece tubes poke out at a vegepygmy's height, for the players
    to blow together (a communal didgeridoo)."""
    sh = ob.C(72, 72)
    ground_shade(sh, 40, 68, 32, 3.8)
    c = ob.C(72, 72)
    # the pipes, tallest at the back, graded down to the east: (x centre, width, mouth y, mouth rx)
    PIPES = [(37, 8, 9, 5.5), (46, 7, 18, 5.0), (54, 6, 27, 4.5), (61, 5, 36, 4.0)]
    for (px, w, my, mr) in PIPES:
        p = ob.C(72, 72)
        sweep(p, [(px, 60), (px, my + 6), (px, my)], lambda t, w=w, mr=mr: w / 2 + (mr - w / 2) * max(0, t - 0.75) / 0.25,
              bands=6)
        mouth(p, px, my, mr, mr * 0.45)
        layer(c, p)
    horn = ob.C(72, 72)                                   # the great horn: up from the root, curling west to a bell
    sweep(horn, [(26, 60), (22, 47), (21, 34), (20, 26), (17, 19), (12, 15), (7, 13)],
          lambda t: 4.0 + 6.5 * max(0.0, (t - 0.62) / 0.38) ** 1.7, bands=6)
    for y in range(c.h):                                  # its bell's mouth, side on: a tall narrow oval
        for x in range(10):
            q = ((x + 0.5 - 6.2) / 2.6) ** 2 + ((y + 0.5 - 13) / 10.3) ** 2
            if q <= 1:
                inner = ((x + 0.5 - 6.6) / 1.4) ** 2 + ((y + 0.5 - 13) / 8.8) ** 2
                horn.set(x, y, ("2" if y < 12 else "U") if inner <= 1 else "x" if y < 13 else "v")
    horn.set(6, 8, "3"), horn.set(6, 9, "3")
    layer(c, horn)
    root = ob.C(72, 72)                                   # the gnarled root they grow from
    for y in range(50, 70):
        for x in range(72):
            if inside_ell(x, y, 38, 66, 26, 13) and y <= 69:
                l = -0.7 * (x + 0.5 - 38) / 26 - 1.0 * (y + 0.5 - 58) / 13
                root.set(x, y, "j" if l > 0.5 else "i" if l > -0.3 else "h")
    for (x, y, w) in ((15, 68, 6), (52, 67, 7), (30, 69, 5)):
        for i in range(w):
            root.set(x + i, y, ">" if i % 2 else ";")     # moss on the root
    for (x, y) in ((22, 59), (27, 56), (45, 56), (51, 59), (36, 61), (41, 64)):
        root.set(x, y, "h")
    layer(c, root)
    tubes = ob.C(72, 72)                                  # three mouthpieces: west, south and east
    tubes.stamp(["Uxxxxww", "Uwwwwvv", "Uvvvvvv"], 6, 60)
    tubes.stamp(["xwwvv", "xwwvv", "UUUUU"], 36, 66)
    tubes.stamp(["xwwwwvU", "wwwwvvU", "vvvvvvU"], 60, 60)
    layer(c, tubes)
    return finish(c, sh)


# ================================================================ Truffle's anvil
def anvil():
    """Truffle's anvil (24x24): an old iron anvil, rust-spotted (the vale's iron), on a squat stump of shelf
    fungus."""
    sh = ob.C(24, 24)
    ground_shade(sh, 13.5, 21.5, 10, 2.4)
    c = ob.C(24, 24)
    st = ob.C(24, 24)
    stem(st, 7, 16, 13, 21, keys="kjii", flare=1)
    for (x, y, w) in ((5, 16, 4), (16, 18, 3)):           # shelf fungi on the stump
        for i in range(w):
            st.set(x + i, y, "k"), st.set(x + i, y + 1, "i")
    layer(c, st)
    a = ob.C(24, 24)
    a.stamp(["sssrrrrrrrrrrrq....",
             "rrrrqqqqqqqqqqqpp...",
             ".qqqqqqqqqqqqqqqpp..",
             "...pppqqqqqppppo....",
             ".....pqqqqqpo.......",
             "....pqqqqqqppo......",
             "...ppppppppppoo....."], 2, 6)
    a.set(9, 8, "?"), a.set(10, 8, "`"), a.set(14, 9, "?"), a.set(8, 11, "?")
    layer(c, a)
    return finish(c, sh)


# ================================================================ the pieces
PIECES = [  # (id, builder, note)
    ("hut-sprigg", hut_sprigg, "Elder Sprigg's hut, the grandest: a red toadstool house with a smaller one grown "
                               "on its west side, a shelf-fungus stair, a sprig on its crown (120x96)"),
    ("hut-truffle", hut_truffle, "Truffle's hut, the smith's: a knobbly brown cap, a smoking tube chimney (72x72)"),
    ("hut-toad", hut_toad, "Toad's hut, the arcanist's: a tall warty sage cap, drying herbs, a teal glow (72x72)"),
    ("hut-dome-a", lambda: dome(0), "a villager's hut: a moss-and-frond dome with a window (72x48)"),
    ("hut-dome-b", lambda: dome(1), "a villager's hut: a moss dome with a toadstool on its side (72x48)"),
    ("cap-tall", lambda: parasol(72), "a giant parasol mushroom for shade, tall (72x72; its stem's row walkable)"),
    ("cap-low", lambda: parasol(48), "a giant parasol mushroom for shade, low (72x48; its stem's row walkable)"),
    ("toadstool-a", lambda: toadstool(0), "the Great Toadstool Circle: a tall toadstool (24x24)"),
    ("toadstool-b", lambda: toadstool(1), "the Great Toadstool Circle: a toadstool and a small one (24x24)"),
    ("toadstool-c", lambda: toadstool(2), "the Great Toadstool Circle: a squat broad toadstool (24x24)"),
    ("compost-pit", compost_pit, "the compost pit, steaming, a leaf-wrapped bundle cooking in it (72x24)"),
    ("stall-a", lambda: stall(0), "a trading stall: a tan cap awning, baskets of mushrooms, roots, gourds (72x48)"),
    ("stall-b", lambda: stall(1), "a trading stall: a moss cap awning, drying fungi, jars, parcels (72x48)"),
    ("fungal-horn", instrument, "the communal fungal instrument: hollow pipes and a great horn grown from one "
                                "root, mouthpieces round its foot (72x72)"),
    ("anvil-vegepygmy", anvil, "Truffle's anvil: old rusted iron on a stump of shelf fungus (24x24)"),
]


def img(c, pal=PAL):
    from PIL import Image
    im = Image.new("RGBA", (c.w, c.h), (0, 0, 0, 0))
    for y, r in enumerate(c.rows()):
        for x, ch in enumerate(r):
            if ch != ".":
                v = pal[ch]
                im.putpixel((x, y), ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255))
    return im


def colours(c):
    return sorted({ch for r in c.rows() for ch in r if ch != "."})


# ================================================================ the map
W, H = 28, 22
LEGEND = {"G": "valeRidge", ".": "valeGrass", ",": "valeWeeds", "s": "valeScrub", "=": "path", "X": "valeBlocked"}
NEW_TERRAIN = [{"id": "valeBlocked", "kind": "blocked", "tile": "valeGrass",
                "note": "the vale's grass, blocked: under the village's buildings, stalls and the caps' crowns (as "
                        "the town's plazaWell under the well)"}]
KIND = {"valeRidge": "blocked", "valeGrass": "open", "valeWeeds": "open", "valeScrub": "rough", "path": "open",
        "valeBlocked": "blocked"}
TILE_OF = {"valeRidge": "valeRidge", "valeGrass": "valeGrass", "valeWeeds": "valeWeeds", "valeScrub": "valeScrub",
           "path": "path", "valeBlocked": "valeGrass"}

# the objects: (entity id, art, at). Each anchored bottom-centre on `at`, solid there.
OBJECTS = [
    # the north: the elders' huts in a row (Toad's west, Sprigg's the middle, Truffle's east), shade caps between
    # them, a villager's dome at each end
    ("hut-west", "hut-dome-a", (3, 3)), ("hut-toad", "hut-toad", (6, 4)), ("cap-nw", "cap-tall", (9, 4)),
    ("hut-sprigg", "hut-sprigg", (13, 5)), ("cap-ne", "cap-tall", (17, 4)), ("hut-truffle", "hut-truffle", (20, 4)),
    ("anvil", "anvil-vegepygmy", (21, 5)), ("hut-east", "hut-dome-b", (23, 3)),
    # the west: Melora's shrine in a grove of caps
    ("cap-grove-w", "cap-tall", (2, 9)), ("shrine", "melora-shrine-cradle", (4, 10)),
    ("cap-grove-e", "cap-tall", (6, 9)), ("cap-grove-s", "cap-low", (2, 13)),
    # the middle: the Great Toadstool Circle, the compost pit beside it
    ("toadstool-1", "toadstool-a", (11, 8)), ("toadstool-2", "toadstool-b", (15, 8)),
    ("toadstool-3", "toadstool-c", (10, 9)), ("toadstool-4", "toadstool-a", (16, 9)),
    ("toadstool-5", "toadstool-b", (9, 10)), ("toadstool-6", "toadstool-c", (17, 10)),
    ("toadstool-7", "toadstool-a", (9, 12)), ("toadstool-8", "toadstool-b", (17, 12)),
    ("toadstool-9", "toadstool-c", (10, 13)), ("toadstool-10", "toadstool-a", (16, 13)),
    ("toadstool-11", "toadstool-b", (11, 14)), ("toadstool-12", "toadstool-c", (15, 14)),
    ("compost-pit", "compost-pit", (7, 13)),
    # the east: two stalls and the instrument between them, Pinto's wagon
    ("stall-west", "stall-a", (19, 8)), ("stall-east", "stall-b", (25, 8)),
    ("fungal-horn", "fungal-horn", (22, 11)), ("pinto-wagon", "pinto-wagon", (24, 14)),
    # the south: villagers' domes and shade caps round the entrance
    ("hut-sw", "hut-dome-a", (4, 17)), ("cap-sw", "cap-tall", (8, 18)), ("cap-sw-low", "cap-low", (4, 20)),
    ("cap-se", "cap-tall", (18, 17)), ("hut-se", "hut-dome-b", (22, 18)), ("cap-se-low", "cap-low", (24, 20)),
]
# the people: (entity id, who, sprite module, at, facing)
NPCS = [
    ("sprigg", "Sprigg", "npc_sprigg", (13, 6), "down"),
    ("toad", "Toad", "npc_vegepygmy_woman", (6, 5), "down"),
    ("truffle", "Truffle", "npc_vegepygmy_man", (20, 5), "down"),
    ("pinto", "Pinto", "npc_pinto", (23, 14), "down"),
    ("villager-man", "man", "npc_vegepygmy_man", (11, 10), "right"),
    ("villager-woman", "woman", "npc_vegepygmy_woman", (15, 12), "left"),
    ("villager-boy", "boy", "npc_vegepygmy_boy", (12, 12), "up"),
    ("villager-girl", "girl", "npc_vegepygmy_girl", (14, 10), "down"),
    ("thorny-1", "thorny", "npc_thorny", (10, 12), "right"),
    ("thorny-2", "thorny", "npc_thorny", (16, 10), "left"),
]
SPOTS = {"from-vale": (13, 20, "up"),        # the arrival, just inside the south entrance
         "shrine-front": (4, 11, "up")}      # the wake spot, before Melora's shrine (as Ishetar's shrine-front)
INSTRUMENT_FRONT = (22, 12)                  # the square before the instrument, where the party would play it


def ground():
    g = [["."] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 2 or y == H - 1 or x in (0, W - 1):
                g[y][x] = "G"
    for (x, y) in ((1, 2), (1, 3), (25, 2), (25, 3), (26, 2), (26, 3)):
        g[y][x] = "G"                                     # the crater wall's foot, thicker in the north corners
    paths = [(x, y) for y in range(15, H) for x in (13, 14)]                       # the entrance and its approach
    paths += [(x, 6) for x in range(5, 22)] + [(x, 7) for x in (12, 13, 14)]       # the elders' row
    ring = {8: (12, 14), 9: (11, 15), 10: (10, 16), 11: (9, 17), 12: (10, 16), 13: (11, 15), 14: (12, 14)}
    paths += [(x, y) for y, (a, b) in ring.items() for x in range(a, b + 1)]      # the circle's trodden floor
    paths += [(x, 11) for x in range(5, 9)]                                        # west to the shrine
    paths += [(x, 11) for x in range(18, 21)] + [(x, 12) for x in range(20, 24)] + [(22, 13), (22, 14)]
    paths += [(x, y) for x in (21, 22, 23) for y in (7, 8)]                        # the market's square
    for (x, y) in paths:
        g[y][x] = "="
    weeds = [(x, y) for y in range(9, 13) for x in range(1, 9)] + [
        (4, 4), (8, 4), (10, 4), (16, 4), (18, 4), (22, 4), (26, 4), (2, 5), (9, 5), (17, 5), (25, 5), (4, 7),
        (4, 8), (17, 8), (19, 10), (25, 10), (12, 16), (15, 17), (6, 15), (20, 15), (11, 18), (16, 18), (2, 19),
        (26, 18), (8, 20), (19, 20)]
    for (x, y) in weeds:
        if g[y][x] == ".":
            g[y][x] = ","
    scrub = [(1, 4), (25, 4), (1, 15), (1, 16), (2, 16), (26, 14), (26, 15), (10, 19), (11, 20), (16, 20),
             (17, 19), (26, 20), (1, 20), (6, 19), (20, 13), (19, 14), (10, 16), (11, 15)]
    for (x, y) in scrub:
        if g[y][x] in ".,":
            g[y][x] = "s"
    return g


ART = {}


def art():
    """Every object's art, keyed by id: the new pieces, and the approved wagon and shrine from their drafts."""
    if ART:
        return ART
    for pid, f, _ in PIECES:
        ART[pid] = f()
    for pid, path in (("pinto-wagon", "objects/pinto-wagon-object.json"),
                      ("melora-shrine-cradle", "objects/melora-shrine-cradle-object.json")):
        d = json.load(open(os.path.join(rv.DRAFTS, path)))
        c = ob.C(*d["size"])
        c.stamp(d["rows"], 0, 0)
        if c.w == 48:                                     # two cells: a 72 px sheet, its first cell clear (the boat's)
            c = c.pad_left(24)
        ART[pid] = (c, {k: int(v[1:], 16) for k, v in d["palette"].items()})
    for pid in list(ART):
        if not isinstance(ART[pid], tuple):
            ART[pid] = (ART[pid], PAL)
    return ART


def span(at, w, h):
    """checks.ts checkHidesHero: the squares an object's art covers (left, right, top)."""
    x, y = at
    left = math.floor((x * N + N / 2 - w / 2) / N)
    right = math.ceil((x * N + N / 2 + w / 2) / N) - 1
    top = math.floor(((y + 1) * N - h) / N)
    return left, right, top


def footprint(at, c):
    """The squares to block under an object: every square above its own row that its art covers (checks.ts), and
    on its own row every square beside it where its art stands on the ground (not just its shade on the grass)."""
    left, right, top = span(at, c.w, c.h)
    ox = at[0] * N + N // 2 - c.w // 2
    oy = (at[1] + 1) * N - c.h
    out = []
    for y in range(top, at[1] + 1):
        for x in range(left, right + 1):
            if (x, y) == at:
                continue
            if y < at[1]:
                out.append((x, y))
                continue
            px = [c.get(xx - ox, yy - oy) for yy in range(y * N, (y + 1) * N) for xx in range(x * N, (x + 1) * N)]
            if any(k not in (None, ".", SHADE) for k in px):
                out.append((x, y))
    return out


def build_map():
    g = ground()
    A = art()
    for (eid, aid, at) in OBJECTS:
        for (x, y) in footprint(at, A[aid][0]):
            assert g[y][x] not in "=", (eid, x, y, "a path under", aid)
            if g[y][x] != "G":
                g[y][x] = "X"
    for (eid, aid, at) in OBJECTS:
        assert g[at[1]][at[0]] not in "GX", (eid, at)
    for (_, _, _, at, _) in NPCS:
        assert g[at[1]][at[0]] not in "GX", at
    return ["".join(r) for r in g]


def walk_grid(rows):
    solid = {at for (_, _, at) in OBJECTS} | {n[3] for n in NPCS}
    return lambda x, y: (0 <= x < W and 0 <= y < H and KIND[LEGEND[rows[y][x]]] != "blocked" and (x, y) not in solid)


def reach(ok, start):
    seen = {start}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in seen and ok(*n):
                seen.add(n)
                q.append(n)
    return seen


def checks(rows):
    out = []
    ok = walk_grid(rows)
    arrive = SPOTS["from-vale"][:2]
    seen = reach(ok, arrive)
    walk = [(x, y) for y in range(H) for x in range(W) if ok(x, y)]
    cut = [p for p in walk if p not in seen]
    out.append("reachability: %d walkable squares, %s" % (
        len(walk), "every one reachable from the arrival spot (13,20)" if not cut else "! cut off: %s" % cut))
    for name, (x, y, f) in SPOTS.items():
        assert (x, y) in seen, name
    near = lambda p: [n for n in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1))
                      if n in seen]
    bad = [(who, at) for (_, who, _, at, _) in NPCS if not near(at)]
    out.append("people: %s" % ("every one of the %d has a reachable square beside them to talk from" % len(NPCS)
                               if not bad else "! no square to talk from: %s" % bad))
    for (_, who, _, at, _) in NPCS:
        out.append("  %-7s at %2d,%-2d talk from %s" % (who, at[0], at[1], " ".join("%d,%d" % n for n in near(at))))
    out.append("the spots: arrival from-vale (13,20) facing up, just inside the entrance; wake shrine-front (4,11) "
               "facing up, before the shrine (4,10); the instrument's front (22,12): all reachable"
               if INSTRUMENT_FRONT in seen else "! the instrument's front is not reachable")
    # hides-hero (checks.ts): every square an object's art reaches over, above its own row, must not be walkable
    A = art()
    hide = []
    for (eid, aid, at) in OBJECTS:
        c = A[aid][0]
        left, right, top = span(at, c.w, c.h)
        for y in range(top, at[1]):
            for x in range(left, right + 1):
                if ok(x, y):
                    hide.append((eid, x, y))
    out.append("hides-hero (checks.ts' rule): %s" % ("no object's art reaches over a square the party can walk on"
                                                     if not hide else "! %s" % hide))
    # the wagon (D-344): both its squares blocked, the row behind it not walkable
    wx, wy = dict((e, at) for (e, _, at) in OBJECTS)["pinto-wagon"]
    wagon = [(wx, wy), (wx + 1, wy)]
    behind = [(x, wy - 1) for x in (wx - 1, wx, wx + 1)]
    out.append("Pinto's wagon (D-344): its squares %s blocked, the row behind it (%s) not walkable" % (
        " and ".join("%d,%d" % p for p in wagon), ", ".join("%d,%d" % p for p in behind))
        if not any(ok(*p) for p in wagon + behind) else "! the wagon's squares or the row behind are walkable")
    shade = sorted({(x, at[1]) for (eid, aid, at) in OBJECTS if aid.startswith("cap-")
                    for x in (at[0] - 1, at[0] + 1) if ok(x, at[1])})
    out.append("the caps' shade: %d squares beside their stems are walkable, under the caps' edges" % len(shade))
    return out


# ================================================================ output
def object_json(oid, c, pal, note):
    rows = c.rows()
    used = sorted({ch for r in rows for ch in r if ch != "."})
    assert set(used) <= set(pal), (oid, set(used) - set(pal))
    assert len(used) <= 16, (oid, len(used))
    return {"id": oid, "size": [c.w, c.h], "source": "tools/art-tiles/redvale_village.py (draft, not wired)",
            "note": note, "palette": {k: "#%06X" % pal[k] for k in used}, "rows": rows}


def write_objects():
    os.makedirs(OUT_OBJ, exist_ok=True)
    A = art()
    ids = [pid for pid, _, _ in PIECES]
    for f in os.listdir(OUT_OBJ):
        if f.endswith("-object.json") and f[:-12] not in ids:
            os.remove(os.path.join(OUT_OBJ, f))
    for pid, _, note in PIECES:
        path = os.path.join(OUT_OBJ, pid + "-object.json")
        with open(path, "w") as f:
            json.dump(object_json(pid, A[pid][0], PAL, note), f, indent=1)
            f.write("\n")
        json.load(open(path))
    return OUT_OBJ


def write_json(rows):
    os.makedirs(OUT_DIR, exist_ok=True)
    who = {n[0]: (n[1], n[2]) for n in NPCS}
    ents = [{"id": e, "kind": "object", "art": a, "at": {"x": at[0], "y": at[1]}} for (e, a, at) in OBJECTS]
    ents += [{"id": e, "kind": "npc", "npc": e, "at": {"x": at[0], "y": at[1]}, "facing": f,
              "sprite": m.replace("npc_", "").replace("_", "-")} for (e, _, m, at, f) in NPCS]
    with open(OUT_JSON, "w") as f:
        f.write("{\n")
        for k, v in (("id", NAME), ("name", "Vegepygmy Village"),
                     ("status", "DRAFT pass 1, not loaded by the game (the stand-in content/ishetar/maps/"
                                "vegepygmy-village.json is untouched): the layout, its objects, the people and the "
                                "spots for approval. tools/art-tiles/redvale_village.py writes it"),
                     ("music", "overland"), ("kind", "hub"), ("size", [W, H]), ("legend", LEGEND)):
            f.write(' %s: %s,\n' % (json.dumps(k), json.dumps(v)))
        f.write(' "newTerrain": [\n' + ",\n".join("  " + json.dumps(t) for t in NEW_TERRAIN) + "\n ],\n")
        f.write(' "objectArt": %s,\n' % json.dumps({
            "new": "drafts/redvale/village/objects/", "pinto-wagon": "drafts/redvale/objects/ (approved, D-344)",
            "melora-shrine-cradle": "drafts/redvale/objects/ (approved, D-333)"}))
        f.write(' "rows": [\n' + ",\n".join("  " + json.dumps(r) for r in rows) + "\n ],\n")
        f.write(' "entities": [\n' + ",\n".join("  " + json.dumps(e) for e in ents) + "\n ],\n")
        f.write(' "spots": %s,\n' % json.dumps({k: {"x": x, "y": y, "facing": fc} for k, (x, y, fc) in SPOTS.items()}))
        f.write(' "marks": %s\n}\n' % json.dumps({"instrument": {"x": INSTRUMENT_FRONT[0], "y": INSTRUMENT_FRONT[1],
                                                                "note": "the square before the fungal instrument"}}))
    json.load(open(OUT_JSON))
    return OUT_JSON


def npc_frame(mod, facing):
    import importlib
    import grid as G
    m = importlib.import_module(mod)
    return G.to_image(m.build()[facing + "_a"], m.PAL).convert("RGBA")


def render_map(rows, people=True):
    from PIL import Image
    kit = rv.kit_with_drafts(rv.build())
    g = [[TILE_OF[LEGEND[ch]] for ch in r] for r in rows]
    im = Image.new("RGBA", (W * N, H * N), rv.BG + (255,))
    for y in range(H):
        for x in range(W):
            im.paste(to_image(rv.compose(kit, g, x, y, 0).rows(), rv.VPAL), (x * N, y * N))
    A = art()
    draw = [(at[1], 0, at, A[aid]) for (_, aid, at) in OBJECTS]
    if people:
        draw += [(at[1], 1, at, npc_frame(m, f)) for (_, _, m, at, f) in NPCS]
    for (_, kind, at, a) in sorted(draw, key=lambda d: (d[0], d[1])):
        sp = img(a[0], a[1]) if kind == 0 else a
        im.alpha_composite(sp, (at[0] * N + N // 2 - sp.width // 2, (at[1] + 1) * N - sp.height))
    return im


def sheet(rows, lines):
    from PIL import Image, ImageDraw, ImageFont
    k = 2
    base = render_map(rows)
    big = base.resize((base.width * k, base.height * k), Image.NEAREST)
    cell = N * k
    marked = big.copy()
    over = Image.new("RGBA", big.size, (0, 0, 0, 0))
    o = ImageDraw.Draw(over)
    for i in range(1, W):
        o.line((i * cell, 0, i * cell, big.height), fill=(255, 255, 255, 60))
    for i in range(1, H):
        o.line((0, i * cell, big.width, i * cell), fill=(255, 255, 255, 60))
    small = ImageFont.load_default(size=13)
    font = ImageFont.load_default(size=18)
    ok = walk_grid(rows)
    for y in range(H):                                    # the blocked squares, lightly hatched
        for x in range(W):
            if rows[y][x] == "X":
                o.rectangle((x * cell + 1, y * cell + 1, (x + 1) * cell - 1, (y + 1) * cell - 1),
                            fill=(0, 0, 0, 70))

    def tag(x, y, text, col, f=small, box=True):
        if box:
            o.rectangle((x * cell + 3, y * cell + 3, (x + 1) * cell - 3, (y + 1) * cell - 3), outline=col + (255,),
                        width=3)
        tw = o.textlength(text, font=f)
        cx, cy = (x + 0.5) * cell, (y + 1) * cell - 10
        o.rectangle((cx - tw / 2 - 3, cy - 8, cx + tw / 2 + 3, cy + 7), fill=(10, 10, 20, 200))
        o.text((cx, cy), text, fill=col + (255,), font=f, anchor="mm")
    for (_, who, _, at, _) in NPCS:
        tag(at[0], at[1], who, (250, 230, 120))
    tag(*SPOTS["from-vale"][:2], "ARRIVE", (110, 200, 255))
    tag(*SPOTS["shrine-front"][:2], "WAKE", (120, 240, 160))
    tag(*INSTRUMENT_FRONT, "play", (240, 150, 230))
    hx, hy = dict((e, at) for (e, _, at) in OBJECTS)["fungal-horn"]
    tag(hx, hy, "HORN", (240, 150, 230))
    marked.alpha_composite(over)
    # the pieces alone at 4x, on the vale's grass
    grass = to_image(rv.vale_grass(0).rows(), rv.VPAL)
    A = art()

    def piece(pid):
        c, pal = A[pid]
        im = Image.new("RGBA", (c.w, c.h), (0, 0, 0, 0))
        for gy in range(0, c.h, N):
            for gx in range(0, c.w, N):
                im.paste(grass, (gx, gy))
        im.alpha_composite(img(c, pal))
        return im.resize((c.w * 4, c.h * 4), Image.NEAREST)
    groups = [["hut-sprigg", "hut-truffle", "hut-toad", "hut-dome-a", "hut-dome-b"],
              ["cap-tall", "cap-low", "fungal-horn", "stall-a", "stall-b"],
              ["compost-pit", "toadstool-a", "toadstool-b", "toadstool-c", "anvil-vegepygmy"]]
    pad, m, top = 30, 34, 44
    strips = []
    for grp in groups:
        ims = [(pid, piece(pid)) for pid in grp]
        w = sum(i.width for _, i in ims) + pad * (len(ims) - 1) + 80
        h = max(i.height for _, i in ims) + 38
        st = Image.new("RGBA", (w, h), rv.BG + (255,))
        sd = ImageDraw.Draw(st)
        x = 0
        for pid, i in ims:
            st.paste(i, (x, h - i.height))
            sd.text((x, 2), pid, fill=(230, 230, 230, 255), font=small)
            sd.text((x, 17), "%dx%d" % (A[pid][0].w, A[pid][0].h), fill=(175, 175, 185, 255), font=small)
            x += i.width + pad
        strips.append(st)
    Wd = max(pad + big.width + pad + m + big.width + m, pad + max(s.width for s in strips) + pad)
    text_h = 17 * (len(lines) + 2)
    Ht = top + m + big.height + m + text_h + sum(s.height + pad for s in strips) + pad
    c = Image.new("RGBA", (Wd, Ht), rv.BG + (255,))
    d = ImageDraw.Draw(c)
    white, grey = (230, 230, 230, 255), (175, 175, 185, 255)
    d.text((pad, 6), "Chapter 2, Vegepygmy Village, pass 1 (DRAFT, not wired): the field map mock, %dx%d in the "
                     "Red Vale's tiles, 2x, the people in place (D-346, D-347)." % (W, H), fill=white, font=small)
    d.text((pad, 22), "left: the map. right: columns and rows from 0; ARRIVE the arrival spot, WAKE the wake spot "
                      "before Melora's shrine, each person by name, HORN the instrument and 'play' the square "
                      "before it; the darkened squares are blocked under the art. below: the checks, then the new "
                      "pieces alone at 4x.", fill=grey, font=small)
    c.paste(big, (pad, top + m))
    x0, y0 = pad + big.width + pad + m, top + m
    c.paste(marked, (x0, y0))
    for i in range(W):
        cx = x0 + i * cell + cell // 2
        d.text((cx, y0 - 6), str(i), fill=white, font=small, anchor="ms")
        d.text((cx, y0 + big.height + 6), str(i), fill=white, font=small, anchor="mt")
    for i in range(H):
        cy = y0 + i * cell + cell // 2
        d.text((x0 - 6, cy), str(i), fill=white, font=small, anchor="rm")
        d.text((x0 + big.width + 6, cy), str(i), fill=white, font=small, anchor="lm")
    ty = top + m + big.height + m
    for i, line in enumerate(lines):
        d.text((pad, ty + 17 * i), line, fill=grey, font=small)
    y = ty + text_h
    for st in strips:
        c.paste(st, (pad, y))
        y += st.height + pad
    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
    c.save(OUT_PNG)
    return OUT_PNG


if __name__ == "__main__" and sys.argv[1:] == ["preview"]:
    from PIL import Image
    built = [(pid, f()) for pid, f, _ in PIECES]
    for pid, c in built:
        print("%-16s %dx%d %2d colours %s" % (pid, c.w, c.h, len(colours(c)), "".join(colours(c))))
    grass = rv.vale_grass(0)
    k = 4
    W = sum(c.w for _, c in built) + 8 * len(built)
    H = max(c.h for _, c in built)
    rowsplit = [built[:3], built[3:7], built[7:]]
    ims = []
    for part in rowsplit:
        w = sum(c.w + 8 for _, c in part)
        h = max(c.h for _, c in part)
        im = Image.new("RGBA", (w, h), (24, 20, 32, 255))
        x = 0
        for _, c in part:
            for gy in range(0, c.h, N):
                for gx in range(0, c.w, N):
                    im.paste(to_image(grass.rows(), rv.VPAL), (x + gx, h - c.h + gy))
            im.alpha_composite(img(c), (x, h - c.h))
            x += c.w + 8
        ims.append(im)
    out = Image.new("RGBA", (max(i.width for i in ims), sum(i.height + 8 for i in ims)), (24, 20, 32, 255))
    y = 0
    for i in ims:
        out.paste(i, (0, y))
        y += i.height + 8
    out = out.resize((out.width * k // 2, out.height * k // 2), Image.NEAREST)
    out.save(sys.argv[0].replace("redvale_village.py", "") + "/../../.snaps/art/map/_vv-preview.png"
             if False else "/private/tmp/claude-502/s/673987703310/scratchpad/rv/vv-preview.png")


if __name__ == "__main__" and not sys.argv[1:]:
    rows = build_map()
    lines = checks(rows)
    for pid, _, _ in PIECES:
        c = art()[pid][0]
        lines.append("  %-16s %3dx%-3d %2d colours" % (pid, c.w, c.h, len(colours(c))))
    print("\n".join(rows))
    print("\n".join(lines))
    print("wrote", write_objects())
    print("wrote", write_json(rows))
    print("wrote", sheet(rows, lines))
