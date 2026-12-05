"""Review sheet for Chapter 3's five fae creatures' map sprites (D-431, D-436, D-437, D-438, D-439): the Redcap,
the Sprite, the Dryad, the Faerie Dragon and the Quickling, each in its own mon_<id>.py.

Made the way the Chapter 2 enemies were, with an SF2 enemy as the base for pose, proportions and walk only: its
map frames sit on the sheet in our frame order, with the silhouette and ink overlap against them frame by frame.
Everything else is drawn by hand from the creature's name and role; there is no painting, so the whole look is a
guess for the user, listed on the sheet.

    python3 -I mon_redcap.py --sheet     ->  ishetar/.snaps/art/map/mon-redcap-pass1.png (never overwrites)

The sheet: 8x, 4x and 1x in SF2 order; the base's frames at 4x and 1x; the sprite beside Lyra and the other fae
drawn so far on the game's grass at 3x and 1x; the brief and the guesses; the measure.py table and the overlap.
The SF2 frames are read from the local enemy sheet at run time and only shown; the sheet lives in .snaps/.
"""
import contextlib
import importlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
SNAPS = os.path.join(GAME, ".snaps", "art", "map")
FAE = ["redcap", "sprite", "dryad", "faerie_dragon", "quickling"]   # the order they're drawn in
ORDER = K.ORDER


def base_frames(study):
    """The SF2 enemy's six map frames (down A, B; up A, B; side A, B facing left) in our eight: right = mirrored."""
    from present_mon import enemy_frames
    f = enemy_frames(study)[:6]
    m = lambda im: im.transpose(Image.FLIP_LEFT_RIGHT)  # noqa: E731
    return {"up_a": f[2], "up_b": f[3], "right_a": m(f[4]), "right_b": m(f[5]), "left_a": f[4], "left_b": f[5],
            "down_a": f[0], "down_b": f[1]}


def _masks_img(im):
    px = im.load()
    op = {(x, y) for y in range(24) for x in range(24) if px[x, y][3]}
    ink = {(x, y) for x, y in op if px[x, y][:3] == (0, 0, 0)}
    return op, ink


def overlap(frames, pal, study):
    """Silhouette and ink IoU per frame against the base (1.00 = identical)."""
    base = base_frames(study)
    out = []
    for k in ORDER:
        (oa, ia), (ob, ib) = _masks_img(G.to_image(frames[k], pal)), _masks_img(base[k])
        out.append((k, len(oa & ob) / max(1, len(oa | ob)), len(ia & ib) / max(1, len(ia | ib))))
    return out


def ink_share(frames):
    vals = []
    for k in ORDER:
        op = sum(c != "." for r in frames[k] for c in r)
        ink = sum(c == "#" for r in frames[k] for c in r)
        vals.append(100.0 * ink / max(1, op))
    return vals


def grass_scene(cast, cols=7, rows=3):
    """A patch of the game's grass with sprites on its squares. cast: [(image, x, y)]."""
    from present_townsfolk import tile
    im = Image.new("RGBA", (cols * 24, rows * 24))
    for j in range(rows):
        for i in range(cols):
            im.alpha_composite(tile("grass", (i + j) % 2), (i * 24, j * 24))
    for spr, x, y in sorted(cast, key=lambda c: c[2]):
        im.alpha_composite(spr, (x * 24, y * 24))
    return im


def others(me):
    """The fae drawn before this one (their modules exist), as (frames, pal)."""
    out = []
    for name in FAE:
        if name == me:
            break
        p = os.path.join(HERE, "mon_%s.py" % name)
        if os.path.exists(p):
            m = importlib.import_module("mon_%s" % name)
            out.append((m.build(), m.PAL))
    return out


def sheet(mon, name, note, frames, pal, study, sources, guesses, pass_n=1):
    from present import BG, DIM, F, FM, FS, INK, LABELS, mono, strip_of
    from present_townsfolk import hero
    import measure as M
    imgs = [G.to_image(frames[k], pal) for k in ORDER]
    hs = strip_of(imgs)
    os.makedirs(K.OUT, exist_ok=True)
    png = os.path.join(K.OUT, "mon-%s-map.png" % mon.replace("_", "-"))
    hs.save(png)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        M.report([png])
    table = buf.getvalue().rstrip().split("\n")[2:]
    base = base_frames(study)
    bs = strip_of([base[k] for k in ORDER])
    ov = overlap(frames, pal, study)
    sh = ink_share(frames)

    me = {k: G.to_image(frames[k], pal) for k in ORDER}
    ly = hero("lyra")
    cast = [(ly["down_a"], 1, 1), (me["down_a"], 2, 1), (me["right_b"], 4, 0), (me["up_a"], 5, 2), (me["left_a"], 3, 2)]
    for i, (fr, pl) in enumerate(others(mon)):
        cast.append((G.to_image(fr["down_a"], pl), 6 + i, 1))
    scene = grass_scene(cast, cols=7 + len(others(mon)))

    W = 1660
    out = Image.new("RGBA", (W, 4000), BG)
    d = ImageDraw.Draw(out)
    x0 = 32
    d.text((x0, 14), "%s map sprite, pass %d (24x24, SF2 order). Base: SF2's %s, for pose, proportions and walk only"
           % (name, pass_n, study), fill=INK, font=F)
    for i, line in enumerate(note):
        d.text((x0, 40 + i * 16), line, fill=DIM, font=FS)
    y = 44 + len(note) * 16
    d.text((x0, y), "8x", fill=INK, font=FS)
    y += 18
    out.alpha_composite(G.preview(hs, 8), (x0, y))
    for i, lab in enumerate(LABELS):
        d.text((x0 + i * 192 + 4, y + 194), lab, fill=DIM, font=FM)
    y += 192 + 22
    d.text((x0, y), "4x and 1x", fill=INK, font=FS)
    y += 18
    out.alpha_composite(G.preview(hs, 4, grid=False), (x0, y))
    out.alpha_composite(G.preview(hs, 1, grid=False), (x0 + 768 + 24, y + 36))
    y += 96 + 16
    d.text((x0, y), "The base (SEGA, not shipped): SF2's %s, its map frames in our order (its side frames face left; "
           "our right ones are them mirrored), 4x and 1x" % study, fill=DIM, font=FS)
    y += 18
    out.alpha_composite(G.preview(bs, 4, grid=False), (x0, y))
    out.alpha_composite(G.preview(bs, 1, grid=False), (x0 + 768 + 24, y + 36))
    y += 96 + 20
    cap = "On the game's grass beside Lyra" + (" and the fae drawn before it" if len(cast) > 5 else "") + ", 3x and 1x"
    d.text((x0, y), cap, fill=INK, font=FS)
    y += 18
    out.alpha_composite(scene.resize((scene.width * 3, scene.height * 3), Image.NEAREST), (x0, y))
    out.alpha_composite(scene, (x0 + scene.width * 3 + 24, y))
    y += scene.height * 3 + 20
    mf = mono()
    d.text((x0, y), "The brief", fill=INK, font=FS)
    for i, line in enumerate(sources):
        d.text((x0, y + 22 + i * 15), line, fill=INK, font=mf)
    y += 22 + len(sources) * 15 + 14
    d.text((x0, y), "Guesses: there's no painting, so all of the look is mine, for the user to confirm", fill=INK, font=FS)
    for i, line in enumerate(guesses):
        d.text((x0, y + 22 + i * 15), line, fill=INK, font=mf)
    y += 22 + len(guesses) * 15 + 20
    d.text((x0, y), "measure.py (a check, not a score; the ranges are SF2's heroes)", fill=INK, font=FS)
    for i, line in enumerate(table):
        d.text((x0, y + 20 + i * 15), line, fill=INK, font=mf)
    y += 20 + len(table) * 15 + 14
    d.text((x0, y), "Overlap with the base, frame by frame (1.00 = identical; two different SF2 heroes sit about "
           "0.6-0.86 in silhouette)", fill=INK, font=FS)
    for i, (k, s, n) in enumerate(ov):
        d.text((x0, y + 20 + i * 15), "%-8s silhouette IoU %.2f   ink IoU %.2f   ink share %.0f%%" % (k, s, n, sh[i]),
               fill=INK, font=mf)
    y += 20 + len(ov) * 15 + 20
    out = out.crop((0, 0, W, y))
    os.makedirs(SNAPS, exist_ok=True)
    n = pass_n
    path = os.path.join(SNAPS, "mon-%s-pass%d.png" % (mon.replace("_", "-"), n))
    while os.path.exists(path):
        n += 1
        path = os.path.join(SNAPS, "mon-%s-pass%d.png" % (mon.replace("_", "-"), n))
    out.save(path)
    print("wrote", path, out.size)
    for k, s, i in ov:
        print("  %-8s sil %.2f ink %.2f" % (k, s, i))
    print("  ink share %.1f%% (%.1f-%.1f)" % (sum(sh) / len(sh), min(sh), max(sh)))
    return path
