"""Toolkit for the monsters' attack-scene sprites (96x96, facing RIGHT toward the heroes, front three-quarters, as
Shining Force II's enemies stand). The monsters are original designs (D-103), so there is no base underpainting:
each body is built from shaded volumes (lumps, limbs, wings, quills), each volume lit on its own crest from above
and laid as its own part with a 1 px ink ring (bgrid.layer), then detailed by hand (faces, claws, creases).

    shade(part, pts, ramp)       a volume: rounded by its distance to its own edge, lit from above, banded on the
                                 ramp (darkest first; '#' may lead it, so the deepest shadow is ink), dithered at
                                 the band edges
    capsule(a, b, ra, rb)        pixels of a tapered limb from a to b
    lumps(part, blobs, ramp)     a mass of overlapping lumps, each lit on its own crest, creased where they meet
    peek(name, frames, pal, refs) a scratch view at 3x beside the size reference, to out/peek-<name>.png

Plain Python and PIL; run with `python3 -I`.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402

N = B.N
LIGHT = (-0.35, -0.85, 0.55)   # from above, a little from the left (the grammar: each volume lit on its crest)
ENEMIES = "../enemies/"        # the SF2 enemy sheets, read through sheets.py (art-reference/sf2/enemies)


def h(x, y, s=0):
    return ((x * 73856093) ^ (y * 19349663) ^ (s * 83492791)) & 0xFFFF


def P(*pts):
    return B.poly_pts(list(pts))


def capsule(a, b, ra, rb):
    """Pixels within a limb tapering from radius ra at a to rb at b."""
    (ax, ay), (bx, by) = a, b
    L2 = (bx - ax) ** 2 + (by - ay) ** 2 or 1
    out = set()
    r = max(ra, rb) + 1
    for y in range(int(min(ay, by) - r), int(max(ay, by) + r) + 1):
        for x in range(int(min(ax, bx) - r), int(max(ax, bx) + r) + 1):
            px, py = x + 0.5, y + 0.5
            t = max(0.0, min(1.0, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / L2))
            cx, cy = ax + t * (bx - ax), ay + t * (by - ay)
            if math.hypot(px - cx, py - cy) <= ra + t * (rb - ra) and B.inside(x, y):
                out.add((x, y))
    return out


def chain(pts, radii):
    """A limb through several joints (pts), each joint with its radius."""
    out = set()
    for i in range(len(pts) - 1):
        out |= capsule(pts[i], pts[i + 1], radii[i], radii[i + 1])
    return out


def ell(cx, cy, rx, ry):
    return B.ellipse_pts(cx, cy, rx, ry)


def dist(pts):
    """Chamfer distance of each pixel to the nearest pixel outside the region."""
    S = set(pts)
    if not S:
        return {}
    xs = [p[0] for p in S]
    ys = [p[1] for p in S]
    x0, y0, x1, y1 = min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1
    BIG = 1e9
    d = {(x, y): (BIG if (x, y) in S else 0.0) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
    r2 = 1.414
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            if d[(x, y)]:
                d[(x, y)] = min(d[(x, y)], d[(x - 1, y)] + 1, d[(x, y - 1)] + 1, d[(x - 1, y - 1)] + r2, d[(x + 1, y - 1)] + r2)
    for y in range(y1 - 1, y0, -1):
        for x in range(x1 - 1, x0, -1):
            if d[(x, y)]:
                d[(x, y)] = min(d[(x, y)], d[(x + 1, y)] + 1, d[(x, y + 1)] + 1, d[(x + 1, y + 1)] + r2, d[(x - 1, y + 1)] + r2)
    return {p: d[p] for p in S}


def bands(ramp, weights=None):
    """Cumulative band edges over 0..1 for a ramp: the ink step (if the ramp starts with '#') and the top highlight
    are narrow, the middle tones share the rest."""
    n = len(ramp)
    if weights is None:
        weights = [1.0] * n
        if ramp[0] == "#":
            weights[0] = 0.45
        if n > 3:
            weights[-1] = 0.6
    tot = float(sum(weights))
    out, c = [], 0.0
    for w in weights:
        c += w / tot
        out.append(c)
    return out


def shade(part, pts, ramp, R=None, light=LIGHT, lift=0.2, dither=True, gain=0.55, bias=0.0, where=None, weights=None):
    """Paint a volume. The region is rounded by its distance to its own edge (a round profile over R px), lit by
    `light` (from above), lighter toward its top by `lift`, and banded on `ramp` (darkest first). `bias` brightens
    (+) or darkens (-) the whole volume. Band edges get a checker so the tones step as SF2's do."""
    pts = {p for p in pts if B.inside(*p) and (where is None or part[p[1]][p[0]] in where)}
    if not pts:
        return part
    d = dist(pts)
    R = R or max(2.0, max(d.values()))
    hh = {p: math.sqrt(max(0.0, 1 - (1 - min(1.0, d[p] / R)) ** 2)) for p in pts}
    lx, ly, lz = light
    ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ln, ly / ln, lz / ln
    ys = [p[1] for p in pts]
    ya, yb = min(ys), max(ys)
    n = len(ramp)
    edges = bands(ramp, weights)
    for (x, y) in pts:
        gx = (hh.get((x + 1, y), 0) - hh.get((x - 1, y), 0)) / 2 * R * gain
        gy = (hh.get((x, y + 1), 0) - hh.get((x, y - 1), 0)) / 2 * R * gain
        nx, ny, nz = -gx, -gy, 1.0
        nn = math.sqrt(nx * nx + ny * ny + nz * nz)
        I = (nx * lx + ny * ly + nz * lz) / nn
        I += lift * (0.5 - (y - ya) / max(1, yb - ya)) + bias
        t = max(0.0, min(0.999, (I + 0.25) / 1.25))
        i = next(j for j, e in enumerate(edges) if t < e or j == n - 1)
        lo = edges[i - 1] if i else 0.0
        fr = (t - lo) / max(1e-6, edges[i] - lo)
        if dither and i > 0 and fr < 0.22 and (x + y) % 2 and ramp[i - 1] != "#":
            i -= 1
        part[y][x] = ramp[max(0, min(n - 1, i))]
    return part


def lumps(part, blobs, ramp, crease="#", span=1.0, mass=None, **kw):
    """A mass of overlapping lumps [(pts, kwargs)], painted in order (later in front), each lit on its own crest. Where
    a later lump overlaps the mass, its lower edge inside the mass gets an ink crease (over the middle `span` of
    the lump's width, so a fold can fade out at its ends)."""
    mass = set(mass or ())
    for pts, extra in blobs:
        a = dict(kw)
        a.update(extra)
        pts = {p for p in pts if B.inside(*p)}
        shade(part, pts, ramp, **a)
        if crease:
            cy = sum(p[1] for p in pts) / max(1, len(pts))
            cx = sum(p[0] for p in pts) / max(1, len(pts))
            rx = max(1, max(abs(p[0] - cx) for p in pts))
            for x, y in pts:
                if y < cy or abs(x - cx) > span * rx:
                    continue
                for dx, dy in ((0, 1), (1, 0), (-1, 0)):
                    q = (x + dx, y + dy)
                    if q not in pts and q in mass:
                        part[y][x] = crease
                        break
        mass |= pts
    return mass


def sk(pts, L, y0, y1):
    """Lean a list of points: x shifts by L at row y0, falling to 0 at row y1 (the feet stay put)."""
    return [(x + L * max(0.0, min(1.0, (y1 - y) / max(1, y1 - y0))), y) for x, y in pts]


def ink(part, path, k="#", where=None):
    """A line of ink (or any key) through the points of path."""
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        B.line(part, int(round(ax)), int(round(ay)), int(round(bx)), int(round(by)), k, where)
    return part


def dab(part, pts, k, where=None):
    for x, y in pts:
        if B.inside(x, y) and (where is None or part[y][x] in where):
            part[y][x] = k
    return part


def speckle(part, pts, swap, every=7, seed=1):
    """Break a flat tone into small clusters: pixels whose hash falls on 1/every swap key a -> b by swap {a: b}."""
    for x, y in pts:
        if B.inside(x, y) and part[y][x] in swap and h(x, y, seed) % every == 0:
            part[y][x] = swap[part[y][x]]
    return part


def spike(a, b, w):
    """A tapered spike from base a (half-width w) to point b, as a polygon's pixels."""
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay) or 1
    nx, ny = -(by - ay) / L, (bx - ax) / L
    return B.poly_pts([(ax + nx * w, ay + ny * w), (bx, by), (ax - nx * w, ay - ny * w)])


def lit_spike(part, a, b, w, lit, mid, dark):
    """A spike lit on its upper edge, dark on its lower."""
    pts = spike(a, b, w)
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay) or 1
    nx, ny = -(by - ay) / L, (bx - ax) / L
    if ny > 0:
        nx, ny = -nx, -ny   # the normal pointing up
    for x, y in pts:
        s = (x + 0.5 - ax) * nx + (y + 0.5 - ay) * ny
        part[y][x] = lit if s > 0.35 else (dark if s < -0.6 else mid)
    return pts


def sparkle(part, x, y, keys, size=2):
    """A small four-point glint: a centre and arms of `size`, inner key first."""
    part[y][x] = keys[0]
    for i in range(1, size + 1):
        k = keys[min(len(keys) - 1, i)]
        for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)):
            if B.inside(x + dx, y + dy):
                part[y + dy][x + dx] = k
    return part


def compose(*parts):
    """Lay parts back to front, each with its own ink ring."""
    g = B.new()
    for p in parts:
        if p is not None:
            B.layer(g, p)
    return g


def floor_shadow(g, cx, w, rows=3, y_end=91):
    """A flat ink drop shadow, `w` wide, its last row on y_end, its first and last rows drawn in (painted only where
    clear, so the feet's outline flows into it)."""
    cuts = {1: [0], 2: [0, 2], 3: [2, 0, 3], 4: [3, 0, 0, 4]}.get(rows, [0] * rows)
    spans = [(cx - w // 2 + c, cx + w // 2 - c) for c in cuts]
    return B.shadow(g, y_end - rows + 1, spans)


def check(g, name):
    x0, y0, x1, y1 = B.bbox(g)
    msg = []
    if y1 != B.FEET:
        msg.append("lowest row %d, not %d" % (y1, B.FEET))
    if x0 <= 0 or x1 >= N - 1 or y0 <= 0:
        msg.append("touches the frame edge (%d,%d,%d,%d)" % (x0, y0, x1, y1))
    return "%s: box %dx%d%s" % (name, x1 - x0 + 1, y1 - y0 + 1, (" | " + "; ".join(msg)) if msg else "")


def ref_frame(sheet, i):
    import sheets as S
    return S.frame(sheet, i)


def peek(name, frames, pal, refs=(), k=3):
    """Scratch view: our frames, then the reference enemy frames, at k, on the review grey."""
    from PIL import Image
    ims = [B.to_image(g, pal) for g in frames.values()] + [ref_frame(*r) for r in refs]
    out = Image.new("RGBA", (len(ims) * (N * k + 6), N * k), (30, 30, 30, 255))
    for j, im in enumerate(ims):
        out.alpha_composite(B.preview(im, k), (j * (N * k + 6), 0))
    path = os.path.join(HERE, "out", "peek-%s.png" % name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)
    return path


MD = (0x00, 0x22, 0x44, 0x66, 0x88, 0xAA, 0xCC, 0xEE)


def off_grid(pal):
    """Palette keys with a channel off the Mega Drive's 8 levels."""
    return [k for k, v in pal.items() if any(((v >> s) & 255) not in MD for s in (16, 8, 0))]


def run(name, frames_fn, pal, refs=()):
    """The module's command line: no args writes out/<name>-battle.png and a peek; `<frame> x0 y0 x1 y1` prints ASCII."""
    a = sys.argv[1:]
    fr = frames_fn()
    if a and a[0] in fr:
        box = [int(v) for v in a[1:5]] if len(a) >= 5 else [0, 0, N - 1, N - 1]
        print(B.ascii(fr[a[0]], *box))
        return
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    B.strip([B.to_image(fr[k], pal) for k in fr]).save(os.path.join(HERE, "out", "%s-battle.png" % name))
    for k, g in fr.items():
        print(check(g, k))
    if off_grid(pal):
        print("OFF THE MEGA DRIVE LEVELS:", off_grid(pal))
    print("peek:", peek(name, fr, pal, refs))


def bat_wing(part, shoulder, wrist, tips, root, membrane, bone, scallop=0.32, arm_r=(2.2, 1.6)):
    """A bat wing: the membrane spans shoulder, wrist, the finger tips and a root on the body, its trailing edge
    scalloped between the fingers; the arm bone runs shoulder to wrist and a finger bone runs from the wrist to each
    tip. membrane: a ramp (darkest first); bone: (dark, mid, lit). Returns the wing's pixels."""
    pts = P(*([shoulder, wrist] + tips + [root]))
    wx, wy = wrist
    for a, b in zip(tips, tips[1:] + [root]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        c = math.hypot(b[0] - a[0], b[1] - a[1])
        ox, oy = mx - wx, my - wy
        on = math.hypot(ox, oy) or 1
        r = c / 2 * 1.15
        cx, cy = mx + ox / on * (r - scallop * c), my + oy / on * (r - scallop * c)
        pts -= {p for p in pts if math.hypot(p[0] + 0.5 - cx, p[1] + 0.5 - cy) < r}
    shade(part, pts, membrane, R=5, lift=0.35)
    # stretch folds: darker lines fanning from the wrist between the fingers
    for a, b in zip(tips, tips[1:]):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        e = (wx + (m[0] - wx) * 0.7, wy + (m[1] - wy) * 0.7)
        ink(part, [(int(wx), int(wy)), (int(e[0]), int(e[1]))], membrane[1], where=set(membrane))
    dk, md, lt = bone
    arm = capsule(shoulder, wrist, *arm_r)
    for x, y in arm:
        part[y][x] = md
    for x, y in arm:
        if (x, y - 1) not in arm:
            part[y][x] = lt
        elif (x, y + 1) not in arm:
            part[y][x] = dk
    for t in tips:
        fp = B.line_pts(int(wx), int(wy), int(t[0]), int(t[1]))
        for i, (x, y) in enumerate(fp):
            part[y][x] = md if i < len(fp) * 0.75 else dk
            if B.inside(x, y - 1) and part[y - 1][x] in membrane and i < len(fp) * 0.6:
                part[y - 1][x] = lt
    for x, y in ((wx, wy - 1), (wx - 1, wy - 1), (wx, wy - 2)):   # the thumb claw at the wrist
        if B.inside(int(x), int(y)):
            part[int(y)][int(x)] = lt
    return pts | arm
