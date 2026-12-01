"""Review sheets for the training dummy's map sprite (mon_training_dummy.py), on present_mon.py's pattern.

Pass 2, all 8 frames of the three exported props (the default):
- each prop's 8 frames (SF2 order) at 4x and 1x
- the three on the training arena's dirt (the `path` tile) beside an approved hero (Lyra), facing down and turned, at
  1x and 3x
- measure.py's table for each prop against the SF2 heroes' range

    python3 -I present_dummy.py          ->  ishetar/.snaps/art/map/mon-training-dummy-map-pass2.png

Pass 1, the front only (D-059; approved): the bare body and the three props' down A at 8x, 4x and 1x, the two SF2
bases' down frames (the Death Archer for the body, the Zombie for the arms), the four beside Lyra on the dirt, the
measure table with the bases' numbers, and the base check.

    python3 -I present_dummy.py front    ->  ishetar/.snaps/art/map/mon-training-dummy-front-pass1.png

The SF2 frames are read from the local reference sheets at run time and only shown; the sheet lives in .snaps/.
"""
import contextlib
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import grid as G  # noqa: E402
import measure as M  # noqa: E402
import mon_training_dummy as D  # noqa: E402
from present import BG, DIM, F, FM, FS, INK, mono  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(GAME, ".snaps", "art", "map", "mon-training-dummy-front-pass1.png")
OUT_FULL = os.path.join(GAME, ".snaps", "art", "map", "mon-training-dummy-map-pass2.png")


def art_reference():
    """art-reference/ sits beside the game folder. A git worktree elsewhere (outside Dropbox) has no such neighbour,
    so fall back to the main checkout's: the folder that holds the repository's common .git."""
    here = os.path.join(GAME, "..", "art-reference")
    if os.path.isdir(here):
        return os.path.abspath(here)
    common = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=HERE,
                            capture_output=True, text=True).stdout.strip()
    return os.path.join(os.path.dirname(os.path.dirname(common)), "art-reference")


REF = art_reference()
M.REF_DIR = os.path.join(REF, "sf2", "map-sprites")
ENEMIES = os.path.join(REF, "sf2", "enemies")

# The bases' map-size frames: the block at the top right of each enemy sheet, three rows of two (down, then the
# other views). Each box is (x, y, w, h) on the sheet; the frame is pasted bottom-centred into a 24x24 cell, as
# present_mon.enemy_frames() does.
BASES = {
    "Death Archer (body)": ("death-archer", [(115, 2, 18, 24), (135, 2, 18, 24)]),
    "Zombie (arms)": ("zombie", [(146, 2, 20, 23), (168, 2, 20, 23)]),
}


def base_frames(sheet, boxes):
    im = Image.open(os.path.join(ENEMIES, sheet + ".png")).convert("RGBA")
    bg = im.getpixel((0, 0))
    out = []
    for (x, y, w, h) in boxes:
        src = im.crop((x, y, x + w, y + h))
        px = src.load()
        for j in range(h):
            for i in range(w):
                if px[i, j] == bg:
                    px[i, j] = (0, 0, 0, 0)
        cell = Image.new("RGBA", (24, 24))
        cell.alpha_composite(src, ((24 - w) // 2, 24 - h))
        out.append(cell)
    return out


def strip_of(frames):
    im = Image.new("RGBA", (24 * len(frames), 24))
    for i, f in enumerate(frames):
        im.alpha_composite(f, (i * 24, 0))
    return im


def dirt(cols, rows_):
    """The training arena's dirt: the game's own `path` tile (content/ishetar/art/tiles/path.json), each cell's
    variant picked by the kit's hash, as the battle map draws it."""
    t = json.load(open(os.path.join(GAME, "content", "ishetar", "art", "tiles", "path.json")))
    pal = {k: int(v[1:], 16) for k, v in t["palette"].items()}
    im = Image.new("RGBA", (cols * 24, rows_ * 24))
    for y in range(rows_):
        for x in range(cols):
            h = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
            h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
            v = t["variants"][((h ^ (h >> 16)) & 0xFFFFFFFF) % len(t["variants"])]
            tile = Image.new("RGBA", (24, 24))
            px = tile.load()
            for j, r in enumerate(v):
                for i, c in enumerate(r):
                    px[i, j] = tuple((pal[c] >> s) & 255 for s in (16, 8, 0)) + (255,)
            im.alpha_composite(tile, (x * 24, y * 24))
    return im


def table(frames_by_name):
    """measure.py's numbers: ours and the bases', each beside the SF2 heroes' p10-p90."""
    ranges, n = M.ref_ranges()
    head = "%-12s %-24s %-24s %s" % ("metric", "ours: bare/sword/bow/hat", "bases: archer/zombie", "SF2 heroes p10-p90 (min-max)")
    lines = ["%d SF2 hero frames give the range; the bases are SF2 enemies, shown for comparison" % n, head, "-" * len(head)]
    ms = {k: [M.metrics(f) for f in v] for k, v in frames_by_name.items()}
    for key in M.KEYS:
        r = ranges[key]
        ours = "/".join(M.fmt(m[key]).strip() for m in ms["ours"])
        base = "/".join(M.fmt(m[key]).strip() for m in ms["bases"])
        lines.append("%-12s %-24s %-24s %s-%s (%s-%s)" % (key, ours, base, M.fmt(M.pct(r, 10)).strip(), M.fmt(M.pct(r, 90)).strip(),
                                                          M.fmt(min(r)).strip(), M.fmt(max(r)).strip()))
    return lines


def overlap(ours, bases):
    """The base check: each kind's silhouette and ink IoU against each base's down A, beside the same numbers for two
    different SF2 characters (measure.base_overlap's pairs)."""
    names = ["sarah", "karna", "frayja", "janet", "kazin", "chaz", "taya", "sheela", "tyrin", "bowie"]
    sheets = {n: M.load_frames(os.path.join(M.REF_DIR, n + ".png"))[:8] for n in names}
    sil, ink = [], []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            for f in range(8):
                (oa, ia), (ob, ib) = M._masks(sheets[a][f]), M._masks(sheets[b][f])
                sil.append(M._jac(oa, ob))
                ink.append(M._jac(ia, ib))
    lines = ["Base check (1.00 = identical). Two different SF2 characters: silhouette IoU p10-p90 %.2f-%.2f, ink IoU p10-p90 %.2f-%.2f"
             % (M.pct(sil, 10), M.pct(sil, 90), M.pct(ink, 10), M.pct(ink, 90))]
    for bname, bf in bases.items():
        cells = []
        for kind, f in zip(D.KINDS, ours):
            (oa, ia), (ob, ib) = M._masks(f), M._masks(bf)
            cells.append("%s %.2f/%.2f" % (kind, M._jac(oa, ob), M._jac(ia, ib)))
        lines.append("  vs %-20s %s" % (bname + " A:", "   ".join(cells)))
    return lines


def main_front():
    ours = [G.to_image(D.frame(k, "down"), D.PAL) for k in D.KINDS]
    hs = strip_of(ours)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    bases = {name: base_frames(sheet, boxes) for name, (sheet, boxes) in BASES.items()}
    bs = strip_of([f for fs in bases.values() for f in fs])

    W, H = 1660, 1500
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    x0 = 32
    d.text((x0, 14), "Training dummy map sprite, pass 1: the front only (down A; D-059). One body, three props", fill=INK, font=F)
    d.text((x0, 38), "A wooden training dummy: a burlap sack for a head tied off at the neck, a straw trunk bound at the waist, a wooden "
                     "crossbar for arms with straw hands, skinny wooden legs. No face.", fill=DIM, font=FS)
    y = 66
    d.text((x0, y), "Ours at 8x: " + ", ".join(D.ART_ID[k] for k in D.KINDS), fill=INK, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(hs, 8), (x0, y))
    for i, k in enumerate(D.KINDS):
        d.text((x0 + i * 192 + 4, y + 194), D.ART_ID[k], fill=DIM, font=FM)
    bx = x0 + 4 * 192 + 40
    d.text((bx, y - 18), "The bases' down frames (A, B) at 8x: SEGA, read at run time, not shipped", fill=DIM, font=FS)
    sheet.alpha_composite(G.preview(bs, 8), (bx, y))
    for i, name in enumerate(n for n in bases for _ in (0, 1)):
        d.text((bx + i * 192 + 4, y + 194), "%s %s" % (name.split(" (")[0], "AB"[i % 2]), fill=DIM, font=FM)
    y += 192 + 26
    d.text((x0, y), "4x and 1x", fill=INK, font=FS)
    d.text((bx, y), "4x and 1x", fill=DIM, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(hs, 4, grid=False), (x0, y))
    sheet.alpha_composite(G.preview(hs, 1, grid=False), (x0 + hs.width * 4 + 12, y + 36))
    sheet.alpha_composite(G.preview(bs, 4, grid=False), (bx, y))
    sheet.alpha_composite(G.preview(bs, 1, grid=False), (bx + bs.width * 4 + 12, y + 36))
    y += 96 + 24

    # on the arena's dirt beside Lyra: a strip of 6 x 2 dirt cells, Lyra then the four, at 1x and 3x
    import lyra
    ly = G.to_image(lyra.build("A")["down_a"], lyra.PAL)
    pt = dirt(6, 2)
    pt.alpha_composite(ly, (0, 12))
    for i, im in enumerate(ours):
        pt.alpha_composite(im, ((i + 1) * 24 + (i % 2) * 0, 12))
    d.text((x0, y), "On the training arena's dirt (the game's path tile) beside Lyra: 1x, and 3x", fill=INK, font=FS)
    sheet.alpha_composite(pt, (x0, y + 22))
    sheet.alpha_composite(pt.resize((pt.width * 3, pt.height * 3), Image.NEAREST), (x0 + pt.width + 24, y + 22))
    y += 22 + pt.height * 3 + 24

    mf = mono()
    lines = table({"ours": [M.load_frames_from(im)[0] for im in ours],
                   "bases": [M.load_frames_from(fs[0])[0] for fs in bases.values()]})
    lines += [""] + overlap([M.load_frames_from(im)[0] for im in ours], {k: M.load_frames_from(v[0])[0] for k, v in bases.items()})
    d.text((x0, y), "measure.py's numbers (a check, not a score)", fill=INK, font=FS)
    for i, line in enumerate(lines):
        d.text((x0, y + 20 + i * 15), line, fill=INK, font=mf)
    y += 20 + len(lines) * 15 + 20
    sheet = sheet.crop((0, 0, W, min(H, y)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sheet.save(OUT)
    print("wrote", OUT, sheet.size)
    return lines


LABELS = ["up A", "up B", "right A", "right B", "left A", "left B", "down A", "down B"]


def main_full():
    """Pass 2: the three exported props' 8 frames, on the dirt beside Lyra, and the measure table."""
    import lyra
    builds = {k: D.build(k) for k in D.EXPORTED}
    strips = {k: G.strip([builds[k][f] for f in D.K.ORDER], D.PAL) for k in D.EXPORTED}
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    paths = []
    for k, im in strips.items():
        p = os.path.join(HERE, "out", "mon-%s-map.png" % D.ART_ID[k])
        im.save(p)
        paths.append(p)
    W, H = 1660, 1900
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    x0 = 32
    d.text((x0, 14), "Training dummy map sprites, pass 2: all 8 frames (SF2 order) of the three props, on the approved front",
           fill=INK, font=F)
    d.text((x0, 38), "Down A is the approved front, unchanged. Left mirrors right. The walk is a dummy's: B is A one pixel lower "
                     "with the legs a pixel shorter and one foot lifted a pixel; no stride, no arm swing.", fill=DIM, font=FS)
    y = 66
    for k in D.EXPORTED:
        d.text((x0, y), "%s: 4x, and 1x" % D.ART_ID[k], fill=INK, font=FS)
        y += 18
        sheet.alpha_composite(G.preview(strips[k], 4, grid=False), (x0, y))
        for i, lab in enumerate(LABELS):
            d.text((x0 + i * 96 + 4, y + 98), lab, fill=DIM, font=FM)
        sheet.alpha_composite(G.preview(strips[k], 1, grid=False), (x0 + 768 + 24, y + 36))
        y += 96 + 26
    # on the dirt: Lyra and the three facing down (row 1), the three turned right, up and left (row 2)
    ly = G.to_image(lyra.build("A")["down_a"], lyra.PAL)
    pt = dirt(5, 3)
    pt.alpha_composite(ly, (24, 12))
    for i, k in enumerate(D.EXPORTED):
        pt.alpha_composite(G.to_image(builds[k]["down_a"], D.PAL), (48 + i * 24, 12))
    for i, (k, f) in enumerate(zip(D.EXPORTED, ("right_a", "up_a", "left_a"))):
        pt.alpha_composite(G.to_image(builds[k][f], D.PAL), (36 + i * 30, 42))
    y += 4
    d.text((x0, y), "On the training arena's dirt (the game's path tile) beside Lyra: facing down, then turned right, up "
                    "and left. 1x, and 3x", fill=INK, font=FS)
    sheet.alpha_composite(pt, (x0, y + 22))
    sheet.alpha_composite(pt.resize((pt.width * 3, pt.height * 3), Image.NEAREST), (x0 + pt.width + 24, y + 22))
    y += 22 + pt.height * 3 + 24
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        M.report(paths)
    lines = [l for l in buf.getvalue().rstrip().split("\n")[1:] if l.strip() or True]
    d.text((x0, y), "measure.py's numbers for each prop's 8 frames (a check, not a score; the ranges are SF2's heroes')",
           fill=INK, font=FS)
    mf = mono()
    for i, line in enumerate(lines):
        d.text((x0, y + 20 + i * 15), line, fill=INK, font=mf)
    y += 20 + len(lines) * 15 + 20
    sheet = sheet.crop((0, 0, W, min(H, y)))
    os.makedirs(os.path.dirname(OUT_FULL), exist_ok=True)
    sheet.save(OUT_FULL)
    print("wrote", OUT_FULL, sheet.size)
    return lines


if __name__ == "__main__":
    for line in (main_front() if sys.argv[1:] == ["front"] else main_full()):
        print(line)
