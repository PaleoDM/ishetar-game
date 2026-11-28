"""The review sheet for one portrait, under 1600 px tall.

    python3 -I present.py lyra          # writes .snaps/art/portrait/lyra-portrait-pass1.png (outside git)

A module may set SHEET_KEY to name the sheet differently from its KEY (the Chapter 2-4 cast: npc-<id>).

Laid out:
  - the base's three portraits (as used: mirrored when the base was) beside ours, at 8x, 4x and 1x
  - the design references (each character module's REFS)
  - the dialogue mock: the portrait on the box's corner at 3x and 1x (snes.py, the real layout)
  - the measure.py table
The base is SEGA's art, read from the local reference sheets at run time and shown for comparison only.
"""
import importlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import measure  # noqa: E402
import pgrid as P  # noqa: E402
import sheet  # noqa: E402
import snes  # noqa: E402
import study  # noqa: E402

SNAPS = os.path.join(HERE, "..", "..", ".snaps", "art", "portrait")
BG = (34, 36, 44)
INK = (232, 232, 240)
DIM = (150, 152, 170)


def font(size):
    for f in ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/SFNSMono.ttf",
              "/Library/Fonts/Courier New.ttf"):
        if os.path.exists(f):
            try:
                return ImageFont.truetype(f, size)
            except OSError:
                pass
    return ImageFont.load_default()


def base_images(name, mirror):
    if not name:
        return []
    nt, tk, cl = study.expressions(name)
    out = []
    for i in (nt, tk, cl):
        if i is None:
            continue
        im = sheet.portrait(name, i).convert("RGB")
        out.append(ImageOps.mirror(im) if mirror else im)
    return out


def load_ref(path, how):
    im = Image.open(path).convert("RGBA")
    kind, v = how
    if kind == "k":
        im = im.resize((im.width * v, im.height * v), Image.NEAREST)
    else:
        im = im.resize((max(1, round(im.width * v / im.height)), v), Image.LANCZOS)
    flat = Image.new("RGB", im.size, (70, 74, 84))
    flat.paste(im, (0, 0), im)
    return flat


def overlap_lines(strip_path, name, mirror):
    """The reskin check (D-103) for the sheet: ours against the base, dark lines and ink only, beside the
    range for two different SF2 faces (measure.base_overlap prints the same numbers)."""
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        measure.base_overlap(strip_path, name, mirror)
    return [l.strip() for l in buf.getvalue().splitlines()]


def build(mod_name):
    mod = importlib.import_module(mod_name)
    mod = getattr(mod, "PORTRAIT", mod)
    mod.main()
    ims = mod.images()
    ours = [ims[e] for e in mod.EXPRS]
    base = base_images(mod.BASE_SHEET, mod.BASE_MIRROR)
    strip_path = os.path.join(mod.OUT, "%s-portrait.png" % mod.KEY)
    rows, nref = measure.table(strip_path)

    f16, f13, f12 = font(16), font(13), font(12)
    tiles = base + ours
    W8 = len(tiles) * (48 * 8 + 10) + 20
    W = max(W8, 2200)
    H = 1580
    sh = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sh)
    title = "%s portrait, pass 1: a reskin on %s's construction%s (D-103). Base left (SEGA, shown for comparison only), ours right." % (
        mod.NAME, mod.BASE_SHEET.capitalize() if mod.BASE_SHEET else "-", ", mirrored" if mod.BASE_MIRROR else "")
    d.text((20, 8), title, fill=INK, font=f16)

    labels = (["base: neutral", "base: talking", "base: eyes closed"][:len(base)] +
              ["%s: neutral" % mod.NAME, "%s: talking" % mod.NAME, "%s: eyes closed" % mod.NAME])
    y = 36
    for i, t in enumerate(tiles):
        x = 20 + i * (48 * 8 + 10) + (20 if i >= len(base) else 0)
        sh.paste(P.preview(t, 8), (x, y))
        d.text((x, y + 64 * 8 + 3), labels[i] + "  (8x)", fill=DIM, font=f13)
    y = 36 + 512 + 26
    for i, t in enumerate(tiles):
        x = 20 + i * (48 * 4 + 8) + (16 if i >= len(base) else 0)
        sh.paste(t.resize((192, 256), Image.NEAREST), (x, y))
    d.text((20, y + 258), "4x", fill=DIM, font=f13)
    x1 = 20 + len(tiles) * 200 + 30
    for i, t in enumerate(tiles):
        sh.paste(t, (x1 + i * 54 + (8 if i >= len(base) else 0), y))
    d.text((x1, y + 68), "1x", fill=DIM, font=f13)
    # design references: the first beside the 1x row, the rest in the free area right of the 1x mocks
    rx = x1 + len(tiles) * 54 + 40
    refs = [(l, p_, h) for l, p_, h in mod.REFS if os.path.exists(p_)]
    later = []
    for label, path, how in refs:
        im = load_ref(path, how)
        if rx + im.width <= W - 10 and im.height <= 256:
            sh.paste(im, (rx, y))
            d.text((rx, y + im.height + 3), label, fill=DIM, font=f12)
            rx += im.width + 24
        else:
            later.append((label, im))

    # dialogue mock
    y2 = y + 256 + 36
    screen = snes.dialogue(ours[0], mod.NAME, mod.LINES)
    talk = snes.dialogue(ours[1], mod.NAME, mod.LINES)
    sh.paste(screen.resize((768, 672), Image.NEAREST), (20, y2))
    d.text((20, y2 + 674), "in-game mock at 3x (native 256x224; the box is 248x52 at (4,168), the portrait frame on its corner; stand-in field)",
           fill=DIM, font=f12)
    mx = 20 + 768 + 30
    sh.paste(screen, (mx, y2))
    sh.paste(talk, (mx + 256 + 16, y2))
    d.text((mx, y2 + 226), "1x: neutral, talking", fill=DIM, font=f12)
    # measure table
    ty = y2 + 260
    d.text((mx, ty), "measure.py: %s against %d SF2 faces (3 expressions each)" % (mod.NAME, nref), fill=INK, font=f13)
    ty += 20
    head = "%-13s %7s   %-13s %-13s %7s   %s" % ("metric", "ours", "refs p10-p90", "refs min-max", "median", "")
    d.text((mx, ty), head, fill=DIM, font=f13)
    ty += 18
    for r in rows:
        line = "%-13s %7s   %-13s %-13s %7s   %s" % r
        d.text((mx, ty), line, fill=(255, 150, 120) if "OUTSIDE" in r[5] else INK, font=f13)
        ty += 17
    lx, ly = mx + 2 * 256 + 50, y2
    for label, im in later:
        if ly + im.height + 20 > H:
            break
        sh.paste(im, (lx, ly))
        d.text((lx, ly + im.height + 3), label, fill=DIM, font=f12)
        ly += im.height + 26
        rx = max(rx, lx + im.width + 10)
    notes = list(getattr(mod, "SHEET_NOTES", []))
    if mod.BASE_SHEET:
        notes = overlap_lines(strip_path, mod.BASE_SHEET, mod.BASE_MIRROR) + notes
    ty += 10
    for n in notes:
        d.text((mx, ty), n, fill=DIM, font=f12)
        ty += 16
    os.makedirs(SNAPS, exist_ok=True)
    out = os.path.join(SNAPS, "%s-portrait-pass1.png" % getattr(mod, "SHEET_KEY", mod.KEY))
    used_w = max(W8 + 20, rx + 10, mx + 2 * 256 + 40)
    sh = sh.crop((0, 0, min(W, used_w), H))
    sh.save(out)
    print(out, sh.size)
    return out


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "lyra")
