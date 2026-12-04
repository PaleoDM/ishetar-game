"""Kareth Varn's release on his map, first drafts (approved by default, D-379): the visual change D-345 asks for (the
user: "Release probably does need a visual change, at least the spear disappearing or something"), as two one-shot
strips over the approved pike sprite (content/ishetar/art/sprites/kareth-varn-pike-object.json, D-339: 72x72,
anchored bottom-centre on the pike's square), in its palette and on its anchor, so either plays where the pike stands.

    python3 -I kareth_release.py           # writes .snaps/art/fx/kareth-release.png, the review sheet
    python3 -I kareth_release.py export    # writes the two strips to content/ishetar/art/sprites/

  kareth-varn-pike-release  six frames: the pike as it stands with the crows lifted off (they have their own strip); a
                            pale flash through Kareth and the shaft; then an ordered dither eating them away, Kareth
                            first and the shaft after; the last frame a few pale motes, and then nothing (the pike's
                            square keeps its mound tile, pikeMound).
  kareth-varn-crows-scatter six frames: the crows as they sit in the pike's first frame, then taking off with three
                            more from behind Kareth, flapping (their wing poses are the pike sprite's own), flying out
                            and up past the sprite's edges. Played over the release's first frame, the two together
                            look like the pike sprite as it stands.

The crows are the pike sprite's own drawing, lifted out of its frames (the shapes not joined to Kareth and the pike);
nothing is redrawn. When the release plays, and whether it plays at all, is the release scene's, which the user sets
(D-345: "The details come with the release scene"). The engine has no one-shot object animation yet: playing these
is build work (a step that plays a strip over an object and removes it).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
SPR = os.path.join(ROOT, "content", "ishetar", "art", "sprites")
SNAPS = os.path.join(ROOT, ".snaps", "art", "fx")
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def load():
    return json.load(open(os.path.join(SPR, "kareth-varn-pike-object.json"), encoding="utf-8"))


def parts(rows):
    """The frame's shapes (8-connected, '.' empty): the biggest is Kareth on the pike; the rest are crows."""
    h, w = len(rows), len(rows[0])
    seen = set()
    out = []
    for y in range(h):
        for x in range(w):
            if rows[y][x] == "." or (x, y) in seen:
                continue
            stack, comp = [(x, y)], []
            seen.add((x, y))
            while stack:
                cx, cy = stack.pop()
                comp.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and rows[ny][nx] != ".":
                            seen.add((nx, ny))
                            stack.append((nx, ny))
            out.append(comp)
    out.sort(key=len, reverse=True)
    return out[0], out[1:]


def crow_shape(rows, comp):
    xs, ys = [p[0] for p in comp], [p[1] for p in comp]
    x0, y0 = min(xs), min(ys)
    g = [["."] * (max(xs) - x0 + 1) for _ in range(max(ys) - y0 + 1)]
    for x, y in comp:
        g[y - y0][x - x0] = rows[y][x]
    return ["".join(r) for r in g], (x0, y0)


def blank(w, h):
    return [["."] * w for _ in range(h)]


PERCH_Y = 8  # in the pike sprite's first frame a crow perches on Kareth's hands, above this row


def standing(d):
    """Kareth on the pike as the first frame draws him, the crows lifted off: the free-flying ones, and the one
    perched on his hands (its rows are above PERCH_Y). Returns the pixels and the crows (shape, top-left)."""
    rows = d["frames"][0]
    body, crows = parts(rows)
    perch = [p for p in body if p[1] <= PERCH_Y]
    body = set(body) - set(perch)
    return body, [crow_shape(rows, c) for c in crows] + [crow_shape(rows, perch)]


def release(d):
    w, h = d["size"]
    rows = d["frames"][0]
    body, _ = standing(d)
    top = min(y for _, y in body)
    bottom = max(y for _, y in body)
    frames = []
    # 0: as it stands, the crows gone (they have their own strip)
    g = blank(w, h)
    for x, y in body:
        g[y][x] = rows[y][x]
    frames.append(g)
    # 1: the pale flash: every colour but the ink goes pale, Kareth whitest
    g = blank(w, h)
    for x, y in body:
        k = rows[y][x]
        g[y][x] = "#" if k == "#" else ("A" if y < top + 22 else "H")
    frames.append(g)
    # 2-4: an ordered dither eats them away, Kareth first: a pixel goes when its Bayer value is under the frame's
    # tide, which runs higher the nearer the top; what stays keeps its colour
    for t in (0.3, 0.55, 0.8):
        g = blank(w, h)
        for x, y in body:
            bias = 0.25 * (1 - (y - top) / max(1, bottom - top))
            if (BAYER[y & 3][x & 3] + 0.5) / 16 >= t + bias:
                g[y][x] = rows[y][x]
        frames.append(g)
    # 5: a few pale motes where Kareth was, rising
    g = blank(w, h)
    for x, y in ((34, 4), (38, 9), (31, 13), (41, 17), (36, 22), (33, 30), (37, 40)):
        g[y][x] = "A"
    frames.append(g)
    return w, h, [["".join(r) for r in f] for f in frames]


def scatter(d):
    """The crows as they sit in the first frame, then taking off: the three there and three more from behind Kareth
    flap out and up past the edges. Their wing poses are the pike sprite's own (its crows with their wings spread)."""
    w, h = d["size"]
    poses = []
    for rows in d["frames"]:
        _, crows = parts(rows)
        for comp in crows:
            shape, _ = crow_shape(rows, comp)
            if len(shape[0]) >= len(shape) + 2:
                poses.append(shape)
    _, sitting = standing(d)
    extra = [(24, 12), (42, 8), (28, 20)]
    # each crow's flight: (dx, dy) per frame, outward and up, placed by hand
    flights = [(4, -2), (-4, -2), (1, -4), (-5, -3), (5, -3), (-3, -4)]
    frames = []
    for t in range(6):
        g = blank(w, h)
        birds = [(shape, at, i) for i, (shape, at) in enumerate(sitting)]
        if t > 0:
            birds += [(None, at, len(sitting) + j) for j, at in enumerate(extra)]
        for shape, (sx, sy), i in birds:
            if t > 0 or shape is None:
                shape = poses[(i + t) % len(poses)]
            fx, fy = flights[i % len(flights)]
            k = t if i < len(sitting) else t - 1
            ox, oy = sx + fx * k * (1 + k * 0.3), sy + fy * k * (1 + k * 0.3)
            if fx < 0:
                shape = [r[::-1] for r in shape]
            for yy, r in enumerate(shape):
                for xx, c in enumerate(r):
                    X, Y = round(ox) + xx, round(oy) + yy
                    if c != "." and 0 <= X < w and 0 <= Y < h:
                        g[Y][X] = c
        frames.append(["".join(r) for r in g])
    return w, h, frames


STRIPS = {
    "kareth-varn-pike-release": (release, "Kareth Varn's release (D-345): the pike as it stands, a pale flash, an "
                                 "ordered dither eating Kareth and the shaft away from the top, pale motes"),
    "kareth-varn-crows-scatter": (scatter, "Kareth Varn's release (D-345): the pike's crows and three more taking "
                                  "off together and flying out past the sprite's edges, their wing poses the pike "
                                  "sprite's own"),
}


def sheet(path):
    from PIL import Image, ImageDraw
    d = load()
    pal = {k: (int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16)) for k, v in d["palette"].items()}
    im = Image.new("RGB", (6 * 3 * 72 + 70, 2 * (3 * 72 + 30) + 40), (40, 40, 48))
    dr = ImageDraw.Draw(im)
    dr.text((10, 6), "Kareth's release, first drafts: the two strips at 3x over the vale's olive (one frame each, left to right)", fill=(230, 230, 230))
    for n, (sid, (fn, _)) in enumerate(STRIPS.items()):
        w, h, frames = fn(d)
        y0 = 24 + n * (3 * 72 + 30)
        dr.text((10, y0), sid, fill=(230, 230, 230))
        for i, f in enumerate(frames):
            tile = Image.new("RGB", (w, h), (138, 126, 52))
            for y, r in enumerate(f):
                for x, k in enumerate(r):
                    if k != ".":
                        tile.putpixel((x, y), pal[k])
            im.paste(tile.resize((w * 3, h * 3), Image.NEAREST), (10 + i * (w * 3 + 10), y0 + 14))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    return path


def export():
    d = load()
    for sid, (fn, note) in STRIPS.items():
        w, h, frames = fn(d)
        keys = sorted({k for f in frames for r in f for k in r} - {"."})
        out = {"id": sid, "size": [w, h],
               "source": "tools/art-fx/kareth_release.py (first draft, approved by default, D-379: %s)" % note,
               "note": "One-shot, %d frames, on the pike sprite's anchor (bottom-centre on the pike's square); "
                       "the pike sprite's palette." % len(frames),
               "palette": {k: d["palette"][k] for k in keys},
               "frames": frames}
        path = os.path.join(SPR, "%s.json" % sid)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)
            f.write("\n")
        print(os.path.relpath(path, ROOT), "%d frames, %d colours" % (len(frames), len(keys)))


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        export()
    else:
        print(sheet(os.path.join(SNAPS, "kareth-release.png")))
