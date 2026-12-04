"""Chapter 2's new ability effects, first drafts (the art conveyor's item 5; approved by default, D-379): the attack-scene
effects for the new abilities, and Spirit Guardians' battle-map overlay (D-289: "it will need a visual overlay").

    python3 -I ch2_fx.py              # writes .snaps/art/fx/ch2-fx.png, the review sheet
    python3 -I ch2_fx.py <id> ...     # the same, for those
    python3 -I export.py              # writes content/ishetar/art/sprites/<id>-fx.json (and the overlay)

Drawn the way the game's own effects are (src/art/fx.ts): four frames each, played over the target (centred on its
body, frame by frame), drawn with geometry but coloured in hard bands of the master palette (src/art/palette.ts, read
here), no blending and no glow: each pixel picks one ramp colour. The engine doesn't flip effects, so the ones that
come from a side are drawn from their user's side: the ghoul's tongue from the right (the monsters stand right),
Thump's whip and Sprigg's spore pellet from the left (the heroes stand left).

  spirit-guardians  48 px. Lyra's guardian spirits (D-289): gold-white wisps circling the enemy, closing in and
                    striking with a radiant flash, then motes rising. Its overlay, spirit-guardians, is a 24 px tile
                    for each of the twelve squares round her: sparse wisps circling, two frames (the zone draws the
                    first; the second is there if the map ever flickers them).
  flame-sphere      48 px. The Burning Lieutenant's hellfire (D-373): a dark crimson sphere swelling, lit on its
                    upper left with a white-hot heart, then bursting into a ring of tongues, embers and dark smoke.
  paralyzing-tongue 48 px. The ghoul's tongue (D-370): a long pink tongue lashing in from the right and hooking
                    round the target, then yellow-green sparks of paralysis crackling out from the hit.
  spore-shot        32 px. Sprigg's spore pellet (D-358): a brown pellet flying in from the left trailing spores,
                    bursting into a pale cloud of spores and drifting green motes.
  thorn-whip        48 px. Thump's Thorn Whip (D-297): a thorned vine lashing in from the left, then coiling round
                    the target in a loop that pulls tight, thorns and torn leaves flying.
  fear              48 px. Rooker's Fear (D-294): dark violet dread welling up round the target into a hooded shade,
                    its face a void with slanted pale eyes and a gaping mouth, which looms larger, then thins to
                    wisps.
"""
import math
import os
import random
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
SNAPS = os.path.join(ROOT, ".snaps", "art", "fx")


def master():
    src = open(os.path.join(ROOT, "src", "art", "palette.ts"), encoding="utf-8").read()
    return {k: int(v, 16) for k, v in re.findall(r"^\s+(\w+):\s*0x([0-9a-fA-F]{6})", src, re.M)}


C = master()


class Grid:
    def __init__(self, s):
        self.s = s
        self.g = [["."] * s for _ in range(s)]

    def px(self, x, y, k, where=None):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.s and 0 <= y < self.s and (where is None or self.g[y][x] in where):
            self.g[y][x] = k

    def at(self, x, y):
        return self.g[y][x] if 0 <= x < self.s and 0 <= y < self.s else None

    def each(self, f):
        """Paint every pixel f(x, y) gives a key for (pixel centres)."""
        for y in range(self.s):
            for x in range(self.s):
                k = f(x + 0.5, y + 0.5)
                if k:
                    self.g[y][x] = k

    def stamp(self, rows, x, y):
        for dy, r in enumerate(rows):
            for dx, k in enumerate(r):
                if k != ".":
                    self.px(x + dx, y + dy, k)

    def rows(self):
        return ["".join(r) for r in self.g]


def disc(g, cx, cy, r, ramp, light=(-0.6, -0.7), squash=1.0):
    """A shaded disc: ramp runs dark rim -> lit; lit toward `light` (upper left), in hard bands."""
    lx, ly = light
    def f(x, y):
        dx, dy = (x - cx) / r, (y - cy) / (r * squash)
        d = dx * dx + dy * dy
        if d > 1:
            return None
        z = math.sqrt(max(0, 1 - d))
        lit = max(0, -(dx * lx + dy * ly) * 0.7 + z * 0.6)
        if d > 0.8:
            return ramp[0]
        i = min(len(ramp) - 1, 1 + int(lit * (len(ramp) - 1)))
        return ramp[i]
    g.each(f)


def thick_line(g, pts, w, k, where=None):
    """A polyline `w` px thick (round brush)."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1) * 2)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            y = y0 + (y1 - y0) * i / n
            rr = w / 2
            for yy in range(int(y - rr) - 1, int(y + rr) + 2):
                for xx in range(int(x - rr) - 1, int(x + rr) + 2):
                    if (xx + 0.5 - x) ** 2 + (yy + 0.5 - y) ** 2 <= rr * rr:
                        g.px(xx, yy, k, where)


def bezier(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def spark(g, x, y, k, k2=None, big=False):
    g.px(x, y, k)
    if big:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            g.px(x + dx, y + dy, k2 or k)


# ================================================================ Spirit Guardians
SG_PAL = {"W": "ice4", "w": "holy4", "h": "holy3", "g": "gold3", "G": "gold2", "o": "gold1"}
# a spirit wisp: a bright head and a tail along its circling, white at the heart, gold at the rim
WISP = ["..g..", ".gWg.", "gWWWg", "gWwWg", ".gGg."]


def wisp(g, cx, cy, rx, ry, a, tail, head=True):
    """A wisp circling (cx, cy) on an ellipse, at angle `a`, its tail `tail` radians long behind it."""
    for i in range(int(tail * 18), 0, -1):
        t = a - i / 18
        x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
        u = i / max(1, tail * 18)
        k = "h" if u < 0.3 else "G" if u < 0.65 else "o"
        g.px(x, y, k)
        if u < 0.35:
            g.px(x, y + 1, "g")
    if head:
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        g.stamp(WISP, round(x) - 2, round(y) - 3)


def spirit_guardians():
    s, c = 48, 24
    frames = []
    # frame 0: three spirits far out, circling; frame 1: five, closer, tails long; frame 2: they strike, a radiant
    # flash at the heart; frame 3: the flash gone, motes rising
    for t in range(4):
        g = Grid(s)
        if t == 0:
            for i in range(3):
                wisp(g, c, c + 2, 20, 9, i * 2.1 + 0.4, 0.9)
        elif t == 1:
            for i in range(5):
                wisp(g, c, c + 1, 15, 8, i * 1.26 + 1.1, 1.3)
        elif t == 2:
            def star(x, y):
                dx, dy = x - c, y - c
                r = math.hypot(dx, dy)
                a = math.atan2(dy, dx)
                spike = abs(math.cos(a * 4)) ** 6
                edge = 4 + spike * 13
                if r > edge:
                    return None
                return "W" if r < 3.5 else "w" if r < edge * 0.55 else "g" if r < edge * 0.8 else "G"
            g.each(star)
            for i in range(5):
                wisp(g, c, c, 8, 5, i * 1.26 + 2.0, 1.0, head=False)
            for i in range(5):
                a = i * 1.26 + 2.0
                g.stamp(WISP, round(c + 9 * math.cos(a)) - 2, round(c + 5 * math.sin(a)) - 2)
        else:
            r = random.Random(4)
            for i in range(11):
                x = c + r.uniform(-15, 15)
                y = c + r.uniform(-16, 8)
                spark(g, x, y, "W" if i % 3 == 0 else "g", "G", big=i % 4 == 0)
                g.px(x, y + 1, "o")
            for i in range(4):
                wisp(g, c, c - 4, 12, 4, i * 1.57 + 0.5, 0.6, head=False)
        frames.append(g.rows())
    return 48, SG_PAL, frames


def spirit_guardians_overlay():
    """24 px, one per square in the aura: two small spirits circling, sparse so the ground stays readable."""
    frames = []
    for t in range(2):
        g = Grid(24)
        for i, (cx, cy, ph) in enumerate(((7, 8, 0.3), (16, 16, 2.4))):
            a = ph + t * 0.9
            for j in range(11, 0, -1):
                u = a - j / 7
                x, y = cx + 5 * math.cos(u), cy + 3 * math.sin(u)
                g.px(x, y, "W" if j < 3 else "h" if j < 6 else "g" if j < 9 else "G")
            x, y = round(cx + 5 * math.cos(a)), round(cy + 3 * math.sin(a))
            g.stamp([".g.", "gWg", "gWg", ".G."], x - 1, y - 2)
        for x, y in ((20, 3), (3, 20), (12, 1)) if t == 0 else ((19, 5), (4, 18), (13, 22)):
            g.px(x, y, "g")
            g.px(x, y + 1, "G")
        frames.append(g.rows())
    return 24, SG_PAL, frames


# ================================================================ Flame Sphere
FS_PAL = {"Y": "fire4", "y": "fire3", "f": "fire2", "r": "fire1", "R": "fire0", "m": "maw", "e": "emberInk",
          "s": "stone1", "S": "stone0"}


def tongues(g, cx, cy, r0, r1, n, seed, ramp=("R", "r", "f", "y")):
    """A ring of flame tongues licking out from radius r0 to r1, taller upward, in hard bands."""
    rng = random.Random(seed)
    bumps = [rng.random() for _ in range(n)]

    def f(x, y):
        dx, dy = x - cx, y - cy
        a = (math.atan2(dy, dx) + math.pi) / (2 * math.pi) * n
        i = int(a) % n
        t = a - int(a)
        tip = 0.5 + 0.5 * math.cos((t - 0.5) * math.pi * 2)
        reach = r0 + (r1 - r0) * (0.45 + 0.55 * bumps[i]) * tip * (1.2 if dy < 0 else 0.85)
        d = math.hypot(dx, dy)
        if d < r0 - 1 or d > reach:
            return None
        u = (d - r0) / max(1, reach - r0)
        return ramp[3] if u < 0.25 else ramp[2] if u < 0.55 else ramp[1] if u < 0.8 else ramp[0]
    g.each(f)


def flame_sphere():
    s, c = 48, 24
    frames = []
    for t in range(4):
        g = Grid(s)
        if t == 0:
            disc(g, c, c + 2, 6, ["e", "m", "r", "f"])
            g.px(c - 2, c, "y")
        elif t == 1:
            tongues(g, c, c, 9, 17, 9, 3)
            disc(g, c, c, 11, ["e", "R", "m", "r", "f", "y"])
            disc(g, c - 3, c - 3, 3, ["y", "y", "Y"])
        elif t == 2:
            tongues(g, c, c, 6, 23, 13, 5)
            def hole(x, y):
                return "m" if math.hypot(x - c, y - c) < 6 else None
            g.each(hole)
            def heart(x, y):
                return "e" if math.hypot(x - c, y - c) < 3.5 else None
            g.each(heart)
        else:
            r = random.Random(7)
            for i in range(7):
                x, y, rr = c + r.uniform(-13, 13), c + r.uniform(-16, 0), r.uniform(3, 5.5)
                disc(g, x, y, rr, ["S", "S", "s"])
            tongues(g, c, c + 6, 2, 9, 7, 9)
            for i in range(10):
                spark(g, c + r.uniform(-20, 20), c + r.uniform(-20, 14), "y" if i % 2 else "f", "r", big=i % 3 == 0)
        frames.append(g.rows())
    return 48, FS_PAL, frames


# ================================================================ Paralyzing Tongue
PT_PAL = {"p": "red2", "P": "skin2", "q": "maw", "Q": "red0", "v": "grass5", "V": "eye1", "x": "eye2"}


def tongue(g, pts, w0, w1):
    """The tongue along `pts`, from the root (thick) to the tip: its pink body, lit along its top edge, a dark
    groove down its middle, the dark underside."""
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        w = w0 + (w1 - w0) * i / max(1, n - 1)
        rr = w / 2
        for yy in range(int(y - rr) - 1, int(y + rr) + 2):
            for xx in range(int(x - rr) - 1, int(x + rr) + 2):
                d = (yy + 0.5 - y) / max(0.5, rr)
                if (xx + 0.5 - x) ** 2 + (yy + 0.5 - y) ** 2 <= rr * rr:
                    g.px(xx, yy, "P" if d < -0.45 else "Q" if d > 0.55 else "p")
    for i, (x, y) in enumerate(pts[: int(n * 0.8)]):
        if i % 2 == 0:
            g.px(x, y, "q")


def zigzag(g, x, y, a, n, k, seed):
    r = random.Random(seed)
    for i in range(n):
        g.px(x, y, k)
        a2 = a + (0.9 if i % 2 else -0.9)
        x, y = x + math.cos(a2) * 1.6, y + math.sin(a2) * 1.6
        if r.random() < 0.3:
            g.px(x + 1, y, k)


def paralyzing_tongue():
    s, c = 48, 24
    frames = []
    for t in range(4):
        g = Grid(s)
        if t == 0:
            tongue(g, bezier((50, 30), (40, 18), (30, 22), 20), 7, 4)
        elif t == 1:
            pts = bezier((50, 32), (36, 10), (18, 22), 30) + bezier((18, 22), (12, 30), (20, 33), 10)[1:]
            tongue(g, pts, 7, 3)
            for i in range(4):
                zigzag(g, c - 2, c + 4, -1.2 + i * 0.9, 5, "V", i)
        elif t == 2:
            tongue(g, bezier((50, 33), (40, 22), (32, 28), 16), 6, 4)
            for i in range(7):
                a = i * 0.9
                zigzag(g, c + math.cos(a) * 4, c + math.sin(a) * 4, a, 8, "v" if i % 2 else "V", i + 10)
            spark(g, c, c, "x", "V", big=True)
        else:
            for i in range(6):
                a = i * 1.05 + 0.3
                zigzag(g, c + math.cos(a) * 10, c + math.sin(a) * 9, a, 5, "v", i + 20)
            for i in range(5):
                a = i * 1.25 + 1
                spark(g, c + math.cos(a) * 16, c + math.sin(a) * 13, "V", "v", big=i % 2 == 0)
        frames.append(g.rows())
    return 48, PT_PAL, frames


# ================================================================ Spore Shot
SS_PAL = {"b": "wood1", "B": "wood2", "c": "wood3", "a": "leaf4", "A": "grass5", "d": "dirt4", "D": "holy4",
          "k": "dirt2"}
PELLET = [".cB.", "cBBb", "BBbb", ".bb."]


def puff(g, x, y, r):
    """A puff of spores: pale, lit on its upper left, its shade the earth's tan."""
    disc(g, x, y, r, ["k", "d", "d", "D"])


def spore_shot():
    s, c = 32, 16
    frames = []
    for t in range(4):
        g = Grid(s)
        if t == 0:
            for i in range(7):
                g.px(2 + i * 1.6, 15 + (i % 2), "A" if i % 2 else "a")
            g.stamp(PELLET, 12, 13)
        elif t == 1:
            puff(g, c - 1, c, 5)
            g.stamp(PELLET, 12, 13)
            for i in range(6):
                a = i * 1.05
                spark(g, c + math.cos(a) * 8, c + math.sin(a) * 7, "A", "a", big=i % 2 == 0)
        elif t == 2:
            for x, y, r in ((c - 5, c + 1, 5), (c + 4, c - 2, 6), (c + 1, c + 5, 4.5), (c - 3, c - 5, 4)):
                puff(g, x, y, r)
            rr = random.Random(3)
            for i in range(9):
                spark(g, c + rr.uniform(-13, 13), c + rr.uniform(-12, 12), "A" if i % 2 else "a")
        else:
            for x, y, r in ((c - 6, c - 2, 3.5), (c + 6, c - 5, 4), (c + 1, c + 3, 3)):
                puff(g, x, y, r)
            rr = random.Random(5)
            for i in range(12):
                spark(g, c + rr.uniform(-14, 14), c + rr.uniform(-14, 10), "A" if i % 3 else "a")
        frames.append(g.rows())
    return 32, SS_PAL, frames


# ================================================================ Thorn Whip
TW_PAL = {"l": "leaf3", "L": "leaf4", "k": "leaf1", "K": "leaf0", "n": "bone2", "N": "bone1"}


def vine(g, pts, w, thorns=True, seed=0):
    """A vine along `pts`: dark under, lit along its top, pale thorns jutting every few pixels, side to side."""
    thick_line(g, pts, w, "k")
    thick_line(g, [(x, y - 0.5) for x, y in pts], max(1, w - 1), "l")
    thick_line(g, [(x - 0.3, y - 1) for x, y in pts], 1, "L")
    if thorns:
        for i in range(3, len(pts) - 1, 3):
            (x0, y0), (x1, y1) = pts[i - 1], pts[i + 1]
            nx, ny = -(y1 - y0), (x1 - x0)
            ln = math.hypot(nx, ny) or 1
            side = 1 if (i // 3) % 2 else -1
            tx, ty = pts[i][0] + side * nx / ln * (w / 2 + 1), pts[i][1] + side * ny / ln * (w / 2 + 1)
            g.px(tx, ty, "N")
            g.px(tx + side * nx / ln, ty + side * ny / ln, "n")


def loop(g, cx, cy, rx, ry, w, a0=0.0, turns=1.0):
    pts = [(cx + rx * math.cos(a0 + t / 40 * turns * 2 * math.pi), cy + ry * math.sin(a0 + t / 40 * turns * 2 * math.pi))
           for t in range(41)]
    vine(g, pts, w)


def thorn_whip():
    s, c = 48, 24
    frames = []
    for t in range(4):
        g = Grid(s)
        if t == 0:
            vine(g, bezier((-2, 30), (10, 14), (22, 20), 22), 3)
        elif t == 1:
            vine(g, bezier((-2, 32), (14, 6), (30, 18), 22) + bezier((30, 18), (40, 26), (36, 32), 10)[1:], 3)
        elif t == 2:
            vine(g, bezier((-2, 34), (6, 30), (12, 26), 8), 3)
            loop(g, c, c + 2, 14, 7, 3, a0=math.pi, turns=1.15)
        else:
            vine(g, bezier((-2, 36), (6, 32), (13, 28), 8), 3)
            loop(g, c, c + 2, 10, 5, 3, a0=math.pi, turns=1.1)
            rr = random.Random(2)
            for i in range(6):
                a = i * 1.05 + 0.4
                x, y = c + math.cos(a) * 17, c + math.sin(a) * 12
                g.stamp(["Ll", ".l"] if i % 2 else ["n"], round(x), round(y))
        frames.append(g.rows())
    return 48, TW_PAL, frames


# ================================================================ Fear
FE_PAL = {"z": "inkPurple", "u": "fiend0", "U": "fiend1", "i": "fiend2", "I": "fiend3", "x": "eye2", "X": "ice4"}


def shade(g, cx, cy, w, h, seed, eye_k="x"):
    """The looming shade: a tall dark violet wraith, its hood pointed, flaring wider to a ragged hem, its edge
    wavering; only its upper-left rim catches the light; the face a black void under the hood with slanted pale eyes
    and a gaping mouth."""
    rng = random.Random(seed)
    rag = [rng.uniform(0.4, 1.0) for _ in range(8)]
    ph = rng.uniform(0, 6)

    def inside(x, y):
        dx, dy = (x - cx) / (w / 2), (y - cy) / (h / 2)
        if dy < -1 or dy > 1:
            return False
        half = 0.16 + (dy + 1) / 2 * 0.84
        if dy < -0.55:
            half *= math.sqrt(max(0.0, (dy + 1) / 0.45))
        if abs(dx) > half * (1 + 0.07 * math.sin(dy * 10 + ph)):
            return False
        if dy > 0.55:
            u = (dx + 1) / 2 * 8
            i = min(7, max(0, int(u)))
            tooth = 1 - abs((u - i) - 0.5) * 2
            return dy <= 0.55 + 0.45 * tooth * rag[i]
        return True

    def f(x, y):
        if not inside(x, y):
            return None
        dy = (y - cy) / (h / 2)
        rim = not inside(x - 1.5, y) or not inside(x, y - 1.5)
        far = not inside(x + 1.5, y) or not inside(x, y + 1.5)
        if rim and dy < 0.3:
            return "I" if dy < -0.6 else "i"
        if far or dy > 0.5:
            return "u"
        return "U"
    g.each(f)
    fx_, fy_ = cx, cy - h * 0.2

    def void(x, y):
        dx, dy = (x - fx_) / (w * 0.2), (y - fy_) / (h * 0.2)
        return "z" if dx * dx + dy * dy <= 1 else None
    g.each(void)
    ek = "X" if eye_k == "X" else "x"
    g.stamp([ek + ek + ".", "." + ek + ek], round(fx_ - w * 0.12) - 1, round(fy_ - h * 0.08))
    g.stamp(["." + ek + ek, ek + ek + "."], round(fx_ + w * 0.12) - 1, round(fy_ - h * 0.08))

    def mouth(x, y):
        dx, dy = (x - fx_) / (w * 0.07), (y - (fy_ + h * 0.1)) / (h * 0.06)
        d = dx * dx + dy * dy
        return "u" if 0.55 <= d <= 1.3 else None
    g.each(mouth)


def fear():
    s, c = 48, 24
    frames = []
    for t in range(4):
        g = Grid(s)
        if t == 0:
            rr = random.Random(1)
            for i in range(7):
                x = c + (i - 3) * 6 + rr.uniform(-1, 1)
                h = rr.randint(6, 12)
                for j in range(h):
                    g.px(x + math.sin(j * 0.7 + i) * 1.2, 44 - j, "U" if j < h - 3 else "i")
                    g.px(x + 1 + math.sin(j * 0.7 + i) * 1.2, 44 - j, "u")
        elif t == 1:
            shade(g, c, c + 4, 24, 34, 3)
        elif t == 2:
            shade(g, c, c + 1, 36, 46, 4, eye_k="X")
        else:
            rr = random.Random(6)
            for i in range(8):
                x = c + (i - 3.5) * 5
                h = rr.randint(5, 14)
                y0 = rr.randint(10, 24)
                for j in range(h):
                    g.px(x + math.sin(j * 0.6 + i) * 1.5, y0 - j * 0.9 + 14, "i" if j < h // 2 else "U")
            for sx in (c - 6, c + 6):
                g.px(sx, 16, "x")
        frames.append(g.rows())
    return 48, FE_PAL, frames


EFFECTS = {
    "spirit-guardians": spirit_guardians,
    "flame-sphere": flame_sphere,
    "paralyzing-tongue": paralyzing_tongue,
    "spore-shot": spore_shot,
    "thorn-whip": thorn_whip,
    "fear": fear,
}
OVERLAYS = {"spirit-guardians": spirit_guardians_overlay}
NOTES = {
    "spirit-guardians": "Lyra's Spirit Guardians, D-289: gold-white spirits circling the enemy, closing in, a radiant "
                        "flash, motes rising",
    "spirit-guardians overlay": "Lyra's Spirit Guardians, D-289: the battle-map overlay for each square of the aura, "
                                "two small spirits circling",
    "flame-sphere": "the Burning Lieutenant's Flame Sphere, D-373: a dark crimson sphere of hellfire swelling, "
                    "bursting into a ring of tongues, embers and smoke",
    "paralyzing-tongue": "the ghoul's Paralyzing Tongue, D-370: a pink tongue lashing in from the right and hooking "
                         "round the target, yellow-green sparks of paralysis",
    "spore-shot": "Sprigg's Spore Shot, D-358: a brown pellet flying in from the left, bursting into a pale spore "
                  "cloud and green motes",
    "thorn-whip": "Thump's Thorn Whip, D-297: a thorned vine lashing in from the left, coiling round the target "
                  "and pulling tight",
    "fear": "Rooker's Fear, D-294: dark violet dread welling up into a hooded shade with pale eyes and a gaping "
            "mouth, which lunges, then thins to wisps",
}


def rgb(pal, k):
    v = C[pal[k]]
    return (v >> 16, v >> 8 & 255, v & 255)


def sheet(ids, path):
    """Each effect's four frames at 3x over a dark ground and over the Red Vale's olive, then played over a fighter
    at 2x as the attack scene shows it (centred on the body); the overlay tiled over the vale's grass in the
    diamond round Lyra."""
    import json
    from PIL import Image, ImageDraw
    spr = os.path.join(ROOT, "content", "ishetar", "art", "sprites")

    def sprite(name, frame="idle0"):
        d = json.load(open(os.path.join(spr, name), encoding="utf-8"))
        p = {k: (int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16)) for k, v in d["palette"].items()}
        return d["frames"][frame], p

    row_h = 3 * 48 + 2 * 96 + 30
    im = Image.new("RGB", (1240, row_h * len(ids) + 40 + (24 * 5 * 3 + 40 if "spirit-guardians" in ids else 0)), (40, 40, 48))
    d = ImageDraw.Draw(im)
    d.text((10, 6), "Chapter 2 ability effects, first drafts: frames at 3x on dark and on the vale's olive; played over a fighter at 2x", fill=(230, 230, 230))
    y0 = 24
    for eid in ids:
        size, pal, frames = EFFECTS[eid]()
        d.text((10, y0), "%s (%d px, %d colours)" % (eid, size, len({k for f in frames for r in f for k in r} - {"."})), fill=(230, 230, 230))
        for i, f in enumerate(frames):
            for gi, ground in enumerate(((16, 16, 32), (138, 126, 52))):
                tile = Image.new("RGB", (size, size), ground)
                for y, r in enumerate(f):
                    for x, k in enumerate(r):
                        if k != ".":
                            tile.putpixel((x, y), rgb(pal, k))
                im.paste(tile.resize((size * 3, size * 3), Image.NEAREST), (10 + i * (size * 3 * 2 + 16) + gi * (size * 3 + 4), y0 + 16))
        # played over a fighter: the target is the side the effect's user isn't on
        target = "lyra-battle.json" if eid in ("flame-sphere", "paralyzing-tongue") else "zombie-battle.json"
        rows, p = sprite(target)
        for i, f in enumerate(frames):
            sc = Image.new("RGB", (96, 96), (138, 126, 52))
            for y, r in enumerate(rows):
                for x, k in enumerate(r):
                    if k != ".":
                        sc.putpixel((x, y), p[k])
            ox, oy = 48 - size // 2, 50 - size // 2
            for y, r in enumerate(f):
                for x, k in enumerate(r):
                    if k != "." and 0 <= ox + x < 96 and 0 <= oy + y < 96:
                        sc.putpixel((ox + x, oy + y), rgb(pal, k))
            im.paste(sc.resize((192, 192), Image.NEAREST), (10 + i * 204, y0 + 16 + size * 3 + 8))
        y0 += row_h
    if "spirit-guardians" in ids:
        size, pal, frames = OVERLAYS["spirit-guardians"]()
        d.text((10, y0), "spirit-guardians overlay (24 px, two frames): the twelve squares round Lyra, over the vale's grass, at 3x", fill=(230, 230, 230))
        for fi, f in enumerate(frames):
            board = Image.new("RGB", (24 * 5, 24 * 5), (138, 126, 52))
            for ty in range(5):
                for tx in range(5):
                    if 0 < abs(tx - 2) + abs(ty - 2) <= 2:
                        for y, r in enumerate(f):
                            for x, k in enumerate(r):
                                if k != ".":
                                    board.putpixel((tx * 24 + x, ty * 24 + y), rgb(pal, k))
            im.paste(board.resize((360, 360), Image.NEAREST), (10 + fi * 380, y0 + 16))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    return path


if __name__ == "__main__":
    ids = sys.argv[1:] or list(EFFECTS)
    print(sheet(ids, os.path.join(SNAPS, "ch2-fx.png" if len(ids) > 1 else "%s.png" % ids[0])))
