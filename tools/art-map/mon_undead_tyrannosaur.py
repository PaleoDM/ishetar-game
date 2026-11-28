"""The undead tyrannosaur's map sprite, pass 1 (Chapter 7: B13 `courtyard`, B14 `night-siege`): an original design,
drawn 48x48 (two cells by two), not 24x24. "Something enormous steps through. It has all its teeth and about half its
skin." At 24x24 it would stand no taller than Thump, and the scene needs it big (it lifts Thump in its jaws; Vicas runs
up its back), so it is a multi-tile sprite. The engine draws every unit in one 24x24 cell, so it needs large-monster
support before this can be wired (see README.md). Provenance: README.md.

It is drawn by code, not as typed grids: each part (tail, legs, body, neck, head, jaws, arms) is a filled shape on a
48x48 keyed grid, outlined on its own in SF2's 1 px ink and laid over the parts behind it, so a part in front gets its
own ink ring; then the inner ink, the bare bone, the teeth, the light pass and a rot texture go on.

    python3 -I mon_undead_tyrannosaur.py            # writes out/mon-undead-tyrannosaur-map.png (8 frames of 48x48)
    python3 -I mon_undead_tyrannosaur.py right_a    # ASCII of one frame
"""
import os
import sys

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
G = K.G

N = 48
SIZE = 48
ORDER = K.ORDER
# 9 colours, ink included, after the game's placeholder for it (rotted olive hide, old bone, a yellow eye, a dark red
# mouth). The hide runs three tones and the bone three, as SF2's grey family does; the gore is the mouth and the raw
# edges where the hide has torn away.
PAL = {
    "#": 0x000000,
    "G": 0x90A870,  # hide, lit
    "g": 0x5C7448,  # hide
    "d": 0x34482C,  # hide, shade; the dark inside the ribs
    "N": 0xF0E8C8,  # bone, lit; the teeth (the highlight)
    "B": 0xD0C098,  # bone
    "b": 0x9C8C68,  # bone, shade
    "m": 0x782020,  # gore: the mouth, the torn edges
    "y": 0xF8E850,  # the eye
}
MATS = [("g", "G", "d"), ("B", "N", "b")]


def blank():
    return [["."] * N for _ in range(N)]


def mask(draw):
    im = Image.new("1", (N, N), 0)
    draw(ImageDraw.Draw(im))
    px = im.load()
    return {(x, y) for y in range(N) for x in range(N) if px[x, y]}


def poly(pts):
    return mask(lambda d: d.polygon(pts, fill=1))


def ell(box):
    return mask(lambda d: d.ellipse(box, fill=1))


def line(pts, w=1):
    return mask(lambda d: d.line(pts, fill=1, width=w))


def part(cells, key):
    g = blank()
    for x, y in cells:
        g[y][x] = key
    return g


def ring(g):
    """SF2's 4-connected 1 px ink ring round a part."""
    out = [r[:] for r in g]
    for y in range(N):
        for x in range(N):
            if g[y][x] != ".":
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x + dx, y + dy
                if 0 <= a < N and 0 <= b < N and g[b][a] != ".":
                    out[y][x] = "#"
                    break
    return out


def lay(*parts):
    """Each part outlined on its own and laid over the ones before it."""
    out = blank()
    for p in parts:
        r = ring(p)
        for y in range(N):
            for x in range(N):
                if r[y][x] != ".":
                    out[y][x] = r[y][x]
    return out


def paint(g, cells, key, only=None):
    """Keys painted onto pixels already in the figure (inner lines, bare bone, teeth)."""
    for x, y in cells:
        if 0 <= x < N and 0 <= y < N and g[y][x] != "." and (only is None or g[y][x] in only):
            g[y][x] = key
    return g


def light(g, mats):
    def edge(x, y):
        return not (0 <= x < N and 0 <= y < N) or g[y][x] in ".#"
    out = [r[:] for r in g]
    for mid, lit, shade in mats:
        for y in range(N):
            for x in range(N):
                if g[y][x] != mid:
                    continue
                d = edge(x + 1, y) or edge(x, y + 1)
                lt = edge(x - 1, y) or edge(x, y - 1)
                if d and not lt:
                    out[y][x] = shade
                elif lt and not d:
                    out[y][x] = lit
    return out


def rot(g, seed):
    """Rot spots: interior hide pixels go to the shade where a fixed hash falls low (mon_kit.mottle's hash)."""
    out = [r[:] for r in g]
    for y in range(1, N - 1):
        for x in range(1, N - 1):
            if g[y][x] == "g" and all(g[y + b][x + a] not in ".#" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                if K._h(x, y, seed) < 0.12:
                    out[y][x] = "d"
    return out


def shadow(g, cx, y0, rx):
    """The drop shadow: a flat ink lozenge under the feet, painted only where the frame is empty."""
    for y, w in ((y0, rx - 2), (y0 + 1, rx), (y0 + 2, rx), (y0 + 3, rx - 3)):
        for x in range(cx - w, cx + w + 1):
            if 0 <= x < N and 0 <= y < N and g[y][x] == ".":
                g[y][x] = "#"
    return g


def shift(g, dx, dy):
    out = blank()
    for y in range(N):
        for x in range(N):
            a, b = x - dx, y - dy
            if 0 <= a < N and 0 <= b < N:
                out[y][x] = g[b][a]
    return out


def mv(cells, dx=0, dy=0):
    return {(x + dx, y + dy) for x, y in cells}


# ---------------------------------------------------------------- right (profile): the pass (A) and the stride (B)
# Facing right, head low and forward, the tail out straight behind for balance. The hide is torn away from the shoulder
# (a bare shoulder blade) and the flank (a cage of ribs over the dark inside), and from the cheek, where the skull shows
# round a yellow eye. The jaws hang open on all its teeth. Tiny arms at the chest. The near leg (its own layer) is a
# great thigh over a shin and a three-toed foot; the far leg shows dark behind it.
def side(stride):
    bob = 0 if stride else -1
    far = poly([(27, 30), (31, 30), (31, 41), (28, 41)]) | poly([(26, 40), (33, 41), (34, 44), (26, 44)])
    near_shin = poly([(20, 32), (26, 32), (24, 41), (20, 41)])
    near_foot = poly([(17, 40), (25, 40), (29, 42), (29, 44), (17, 44)])
    if stride:
        far = poly([(28, 30), (32, 31), (36, 40), (33, 41)]) | poly([(32, 39), (39, 41), (40, 44), (32, 44)])
        near_shin = poly([(18, 31), (24, 31), (17, 41), (13, 40)])
        near_foot = poly([(10, 40), (18, 40), (22, 42), (22, 44), (10, 44)])
    tail = poly([(14, 15), (8, 15), (2, 17), (1, 19), (3, 20), (8, 21), (14, 25)])
    body = ell((10, 12, 35, 32))
    thigh = ell((15, 19, 29, 35))
    neck = poly([(26, 13), (31, 9), (36, 11), (36, 20), (31, 25), (26, 22)])
    maw = poly([(31, 11), (45, 11), (44, 16), (32, 17)])
    upper = poly([(29, 8), (32, 5), (38, 4), (42, 5), (45, 8), (45, 11), (33, 12), (30, 12)])
    lower = poly([(32, 15), (43, 14), (42, 17), (37, 19), (32, 19)])
    arm = poly([(32, 23), (35, 23), (37, 26), (36, 27), (34, 26)])
    sh = lambda c: mv(c, 0, bob)  # noqa: E731 (the upper body rides the bob; the feet stay on the ground)
    g = lay(part(mv(far, 0, 0), "d"), part(sh(tail), "g"), part(sh(body), "g"), part(near_shin, "g"),
            part(near_foot, "g"), part(sh(thigh), "g"), part(sh(neck), "g"), part(sh(maw), "m"),
            part(sh(upper), "g"), part(sh(lower), "g"), part(sh(arm), "g"))
    # the bare shoulder blade and the rib cage (bone bars over the dark inside), torn hide edged in gore
    paint(g, sh(poly([(17, 18), (28, 18), (27, 27), (18, 28)])), "d", "g")
    for x0 in (18, 21, 24, 27):
        paint(g, sh(line([(x0, 18), (x0 - 1, 27)])), "B", "d")
    paint(g, sh(line([(17, 17), (28, 17)])), "m", "gd")
    paint(g, sh(poly([(26, 13), (31, 11), (32, 17), (27, 19)])), "B", "g")
    paint(g, sh(line([(26, 20), (31, 18)])), "#", "B")
    # the skull bare round the eye, the eye, the nostril, the teeth along both jaws
    paint(g, sh(poly([(33, 6), (39, 5), (40, 10), (34, 11)])), "B", "g")
    paint(g, sh({(36, 7), (37, 7)}), "y")
    paint(g, sh({(35, 7), (36, 8), (37, 8), (38, 7)}), "#")
    paint(g, sh({(43, 7)}), "#")
    paint(g, sh({(x, 12) for x in range(33, 45, 2)}), "N", "m#")
    paint(g, sh({(x, 14) for x in range(34, 43, 2)}), "N", "m#")
    # the inner ink: the jaw hinge, the thigh's crease, the toes' claws, the spine's knobs
    paint(g, sh(line([(30, 12), (32, 16)])), "#", "g")
    paint(g, sh({(x, 13 - (x - 12) // 6) for x in range(12, 27, 3)}), "B", "g")
    paint(g, sh(line([(34, 22), (30, 29), (22, 32), (14, 28), (10, 22)])), "#", "g")
    for a, b in (((29, 12), (31, 17)), ((32, 18), (34, 21))):
        paint(g, sh(line([a, b])), "#", "g")
    for x in (4, 7, 10):
        paint(g, sh(line([(x, 17 if x > 4 else 18), (x + 1, 20 + (x > 6))])), "#", "g")
    paint(g, sh(line([(17, 30), (21, 34), (26, 34)])), "#", "g")
    toes = {(28, 43), (25, 43), (22, 43)} if not stride else {(21, 43), (18, 43), (15, 43)}
    paint(g, toes, "N")
    paint(g, {(33, 43), (30, 43)} if not stride else {(39, 43), (36, 43)}, "b")
    g = light(rot(g, 3 + stride), MATS)
    return shadow(g, 21, 43, 17)


# ---------------------------------------------------------------- down (front): the head toward the viewer
# The great skull faces the viewer with the jaws hanging open on two rows of teeth; the hide is gone from its right
# cheek (the viewer's left), so half the face is bone round a yellow eye and the other eye glows in hide. Tiny arms
# under the chin, the bare ribs on its right flank, two thighs, shins and three-toed feet. The tail is hidden behind it.
def front(step):
    up = 0 if step else -1
    lthigh, rthigh = ell((7, 24, 19, 40)), ell((28, 24, 40, 40))
    lleg = poly([(10, 35), (16, 35), (15, 42), (11, 42)]) | poly([(8, 41), (17, 41), (18, 44), (7, 44)])
    rleg = poly([(31, 35), (37, 35), (36, 42), (32, 42)]) | poly([(30, 41), (39, 41), (40, 44), (29, 44)])
    if step:
        rleg = mv(rleg, 0, -2)
    else:
        lleg = mv(lleg, 0, -2)
    body = ell((12, 19, 35, 38))
    chest = poly([(18, 24), (29, 24), (31, 31), (16, 31)])
    maw = poly([(16, 12), (31, 12), (30, 22), (17, 22)])
    skull = poly([(17, 2), (30, 2), (34, 6), (35, 12), (31, 14), (16, 14), (12, 12), (13, 6)])
    jaw = poly([(15, 21), (32, 21), (30, 26), (17, 26)])
    larm, rarm = poly([(16, 27), (18, 27), (19, 31), (17, 31)]), poly([(29, 27), (31, 27), (30, 31), (28, 31)])
    sh = lambda c: mv(c, 0, up)  # noqa: E731
    g = lay(part(sh(body), "g"), part(lleg, "g"), part(rleg, "g"), part(sh(lthigh), "g"), part(sh(rthigh), "g"),
            part(sh(chest), "g"), part(sh(maw), "m"), part(sh(skull), "g"), part(sh(jaw), "g"),
            part(sh(larm), "g"), part(sh(rarm), "g"))
    # half the face bare bone (its right, the viewer's left), the eyes, the nostrils, the teeth
    paint(g, sh(poly([(13, 4), (23, 2), (23, 14), (13, 12)])), "B", "g")
    paint(g, sh(poly([(17, 22), (23, 22), (23, 26), (18, 26)])), "B", "g")
    paint(g, sh({(16, 7), (17, 7), (30, 7), (31, 7)}), "y")
    paint(g, sh({(16, 6), (17, 6), (15, 7), (18, 7), (16, 8), (17, 8), (21, 4), (26, 4), (21, 10), (26, 10)}), "#")
    paint(g, sh(line([(23, 3), (23, 12)])), "#")
    paint(g, sh({(x, 16) for x in range(17, 31, 2)}), "N", "m#")
    paint(g, sh({(x, 19) for x in range(18, 30, 2)}), "N", "m#")
    for y0 in (28, 30):
        paint(g, sh(line([(19, y0), (28, y0)])), "#", "g")
    paint(g, sh(line([(8, 30), (12, 36), (17, 37)])), "#", "g")
    paint(g, sh(line([(39, 30), (35, 36), (30, 37)])), "#", "g")
    # the ribs bare on its right flank (the viewer's left), torn hide edged in gore; the chest's ink
    paint(g, sh(poly([(10, 24), (15, 24), (15, 33), (11, 33)])), "d", "g")
    for y0 in (25, 28, 31):
        paint(g, sh(line([(10, y0), (15, y0)])), "B", "d")
    paint(g, sh(line([(10, 23), (15, 23)])), "m", "gd")
    for f in (lleg, rleg):
        xs = sorted({x for x, y in f})
        lo = max(y for x, y in f)
        paint(g, {(xs[1], lo - 1), (xs[len(xs) // 2], lo - 1), (xs[-2], lo - 1)}, "N")
    g = light(rot(g, 5 + step), MATS)
    return shadow(g, 23, 43, 18)


# ---------------------------------------------------------------- up (behind): the back and the tail toward the viewer
# The back of the skull and its bony crest, the spine's knobs bare all the way down the back and on along the tail,
# which comes toward the viewer and tapers to the ground between the legs; the ribs bare on its left flank.
def back(step):
    up = 0 if step else -1
    lthigh, rthigh = ell((6, 20, 18, 36)), ell((29, 20, 41, 36))
    lleg = poly([(9, 34), (15, 34), (14, 42), (10, 42)]) | poly([(8, 41), (16, 41), (16, 44), (8, 44)])
    rleg = poly([(32, 34), (38, 34), (37, 42), (33, 42)]) | poly([(31, 41), (39, 41), (39, 44), (31, 44)])
    if step:
        lleg = mv(lleg, 0, -2)
    else:
        rleg = mv(rleg, 0, -2)
    body = ell((9, 10, 38, 34))
    head = poly([(18, 3), (29, 3), (31, 9), (28, 13), (19, 13), (16, 9)])
    tail = poly([(17, 27), (30, 27), (28, 36), (25, 44), (22, 44), (19, 36)])
    sh = lambda c: mv(c, 0, up)  # noqa: E731
    g = lay(part(sh(head), "g"), part(sh(body), "g"), part(lleg, "g"), part(rleg, "g"), part(sh(lthigh), "g"),
            part(sh(rthigh), "g"), part(mv(tail, 0, up // 2), "g"))
    # the crest and the spine's knobs, bare, down the back and the tail
    paint(g, sh({(23, 2 + 3), (24, 2 + 3), (23, 7), (24, 7), (23, 9), (24, 9)}), "B")
    for y in range(12, 44, 3):
        paint(g, sh({(23, y), (24, y)}) if y < 27 else {(23, y + up // 2), (24, y + up // 2)}, "B", "g")
    paint(g, sh(line([(23, 13), (23, 26)])), "#", "g")
    # the ribs bare on its left flank (the viewer's left), torn hide edged in gore
    paint(g, sh(poly([(10, 16), (17, 15), (17, 26), (11, 25)])), "d", "g")
    for y0 in (17, 20, 23):
        paint(g, sh(line([(10, y0), (17, y0 - 1)])), "B", "d")
    paint(g, sh(line([(10, 15), (17, 14)])), "m", "gd")
    paint(g, sh(line([(7, 29), (11, 35), (16, 36)])), "#", "g")
    paint(g, sh(line([(40, 29), (36, 35), (31, 36)])), "#", "g")
    for y0 in (30, 34, 38):
        paint(g, {(x, y0 + up // 2) for x in range(17, 31) if (x - 23.5) ** 2 < 30 - (y0 - 30) * 2.4}, "#", "g")
    g = light(rot(g, 7 + step), MATS)
    return shadow(g, 23, 43, 18)


def build():
    old = G.N
    frames = {"up_a": back(0), "up_b": back(1), "right_a": side(0), "right_b": side(1), "down_a": front(0),
              "down_b": front(1)}
    frames = {k: ["".join(r) for r in v] for k, v in frames.items()}
    frames["left_a"] = [r[::-1] for r in frames["right_a"]]
    frames["left_b"] = [r[::-1] for r in frames["right_b"]]
    G.N = old
    return {k: frames[k] for k in ORDER}


def image(rows):
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    px = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".":
                v = PAL[ch]
                px[x, y] = ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255)
    return im


def strip(fr):
    im = Image.new("RGBA", (N * 8, N), (0, 0, 0, 0))
    for i, k in enumerate(ORDER):
        im.alpha_composite(image(fr[k]), (i * N, 0))
    return im


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        for k in sys.argv[1:]:
            print(k)
            print("   " + "".join(str(x % 10) for x in range(N)))
            for y, r in enumerate(fr[k]):
                print("%2d %s" % (y, r))
        sys.exit()
    os.makedirs(K.OUT, exist_ok=True)
    p = os.path.join(K.OUT, "mon-undead-tyrannosaur-map.png")
    strip(fr).save(p)
    print("wrote", p, "(8 frames of 48x48, SF2 order)")
