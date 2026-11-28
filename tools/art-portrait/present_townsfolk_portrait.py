"""Review sheets for the townsfolk run's portraits (Lady Rowena and Sombra, D-149): present.py's sheet (the base, the
three expressions at 8x, 4x and 1x, the references, the dialogue mock, the measure table), with a row added under it:
ours beside the six approved hero portraits (D-129) at 3x and 1x, read from content/ (read only).

    python3 -I present_townsfolk_portrait.py rowena    ->  .snaps/art/portrait/townsfolk-rowena-portrait.png
    python3 -I present_townsfolk_portrait.py sombra

The sheets live in .snaps/ (outside git).
"""
import importlib
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import measure  # noqa: E402
import present  # noqa: E402

SPRITES = os.path.join(HERE, "..", "..", "content", "ishetar", "art", "sprites")
HEROES = ["lyra", "rooker", "azrael", "thump", "vicas", "miss-tibbets"]


def approved(hid):
    """An approved portrait's neutral frame, from the game's data."""
    d = json.load(open(os.path.join(SPRITES, hid + "-portrait.json")))
    pal = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in d["palette"].items()}
    frames = d["frames"]
    rows = frames["neutral"] if isinstance(frames, dict) else frames[0]
    im = Image.new("RGBA", (d["width"], d["height"]), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in pal:
                im.putpixel((x, y), pal[ch] + (255,))
    return im


def strip_overlap(a_path, b_path):
    """Dark-line IoU (and ink only) between two 3-expression strips, expression by expression (measure.py's terms)."""
    a = Image.open(a_path).convert("RGB")
    b = Image.open(b_path).convert("RGB")
    out = []
    for i in range(3):
        ga = measure.grid_of(a.crop((i * 48, 0, i * 48 + 48, 64)))
        gb = measure.grid_of(b.crop((i * 48, 0, i * 48 + 48, 64)))
        out.append((measure._jac(measure._line_mask(ga), measure._line_mask(gb)),
                    measure._jac(measure._line_mask(ga, 30), measure._line_mask(gb, 30))))
    return out


def base_numbers(path, base):
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        vals, _ = measure.base_overlap(path, base, False)
    return vals


def main(name):
    # present.build writes <SHEET_KEY>-portrait-pass1.png, which this script removes; a kept sheet by that name
    # (a before) is saved first and put back
    mod0 = importlib.import_module(name)
    keep = os.path.join(present.SNAPS, "%s-portrait-pass1.png" % getattr(mod0, "SHEET_KEY", mod0.KEY))
    kept = open(keep, "rb").read() if os.path.exists(keep) else None
    tmp = present.build(name)
    mod = importlib.import_module(name)
    ours = mod.images()
    sheet = Image.open(tmp).convert("RGB")
    os.remove(tmp)
    top = None
    before = getattr(mod, "BEFORE_STRIP", None)
    if before and os.path.exists(before):
        b = Image.open(before).convert("RGB")
        top = Image.new("RGB", (sheet.width, 64 * 8 + 70), present.BG)
        dt = ImageDraw.Draw(top)
        dt.text((20, 8), "Before and after at 8x, neutral: %s (left); this pass, on %s (right)" % (
            mod.BEFORE_LABEL, mod.BASE_SHEET.capitalize()), fill=present.INK, font=present.font(16))
        top.paste(b.crop((0, 0, 48, 64)).resize((384, 512), Image.NEAREST), (20, 40))
        top.paste(ours["neutral"].convert("RGB").resize((384, 512), Image.NEAREST), (424, 40))
        lines = []
        for other in getattr(mod, "ALSO_AGAINST", []):
            strip = os.path.join(mod.OUT, "%s-portrait.png" % mod.KEY)
            ov = strip_overlap(strip, os.path.join(mod.OUT, "%s-portrait.png" % other))
            lines.append("%s against %s: dark-line IoU %s (ink only %s)" % (
                mod.NAME, other, " / ".join("%.2f" % v for v, _ in ov), " / ".join("%.2f" % w for _, w in ov)))
            vals = base_numbers(os.path.join(mod.OUT, "%s-portrait.png" % other), mod.BASE_SHEET)
            lines.append("%s against %s: dark-line IoU %s" % (other, mod.BASE_SHEET, " / ".join("%.2f" % v for v in vals)))
        vals = base_numbers(os.path.join(mod.OUT, "%s-portrait.png" % mod.KEY), mod.BASE_SHEET)
        lines.insert(0, "%s against %s: dark-line IoU %s (neutral / talking / closed); two different SF2 faces: p10-p90 0.13-0.29" % (
            mod.NAME, mod.BASE_SHEET, " / ".join("%.2f" % v for v in vals)))
        for i, l in enumerate(lines):
            dt.text((840, 60 + i * 20), l, fill=present.INK, font=present.font(13))
        print("\n".join(lines))
    heroes = [(h, approved(h)) for h in HEROES if os.path.exists(os.path.join(SPRITES, h + "-portrait.json"))]
    tiles = [(mod.NAME, ours["neutral"]), (mod.NAME + " (talking)", ours["talking"])] + heroes
    row_h = 64 * 3 + 60
    th = top.height if top else 0
    out = Image.new("RGB", (max(sheet.width, len(tiles) * (48 * 3 + 14) + 40), th + sheet.height + row_h), present.BG)
    if top:
        out.paste(top, (0, 0))
    out.paste(sheet, (0, th))
    d = ImageDraw.Draw(out)
    y = th + sheet.height + 6
    d.text((20, y), "Beside the six approved portraits (D-129), neutral, at 3x and 1x", fill=present.INK, font=present.font(13))
    y += 20
    for i, (label, im) in enumerate(tiles):
        im = im.convert("RGBA")
        x = 20 + i * (48 * 3 + 14)
        out.paste(im.resize((144, 192), Image.NEAREST), (x, y), im.resize((144, 192), Image.NEAREST))
        out.paste(im, (x, y + 196), im)
        d.text((x + 52, y + 200), label, fill=present.DIM, font=present.font(12))
    path = os.path.join(present.SNAPS, "%s-portrait.png" % mod.SHEET_KEY)
    out.save(path)
    if kept is not None:
        open(keep, "wb").write(kept)
    print("wrote", path, out.size)


FULL = os.path.join(HERE, "..", "..", "..", "art-reference", "sf2", "full")


def gerhalt_promoted():
    """Gerhalt's promoted portraits (the full sheet's second row), mirrored so he turns toward the text box, in the
    order neutral, talking, eyes closed (study.expressions gives the sheet's order as 0, 2, 1)."""
    sheet_im = Image.open(os.path.join(FULL, "gerhalt.png")).convert("RGB")
    ims = [sheet_im.crop((x, 70, x + 48, 134)).transpose(Image.FLIP_LEFT_RIGHT) for x in (251, 301, 351)]
    return [ims[0], ims[2], ims[1]]


def slade():
    import sheet
    import study
    nt, tk, cl = study.expressions("slade")
    return [sheet.portrait("slade", i).convert("RGB") for i in (nt, tk, cl)]


def ab_sombra():
    import contextlib
    import io
    import snes
    import study
    sys.path.insert(0, HERE)
    versions = [("A, on Slade", importlib.import_module("sombra"), slade()),
                ("B, on Gerhalt promoted (mirrored)", importlib.import_module("sombra_b"), gerhalt_promoted())]
    faces = [n for n in __import__("sheet").names() if n not in study.NONHUMAN and study.expressions(n)[2] is not None]
    masks = {n: measure._line_mask(study.grid(n, 0)) for n in faces}
    pairs = [measure._jac(masks[a], masks[b]) for i, a in enumerate(faces) for b in faces[i + 1:]]
    inks = {n: measure._line_mask(study.grid(n, 0), 30) for n in faces}
    pairs30 = [measure._jac(inks[a], inks[b]) for i, a in enumerate(faces) for b in faces[i + 1:]]
    W, row = 48 * 8 * 3 + 20 * 4 + 48 * 2 * 3 + 300, 64 * 8 + 420
    out = Image.new("RGB", (W, 60 + row * 2), present.BG)
    d = ImageDraw.Draw(out)
    f16, f13 = present.font(16), present.font(13)
    d.text((20, 10), "Sombra A/B: each beside its base at 8x and the user's art of her, the three expressions at 2x "
           "(ours above, the base below) and the dialogue mock at 1x", fill=present.INK, font=f16)
    d.text((20, 32), "Two different SF2 faces, %d pairs: dark-line IoU p10-p90 %.2f-%.2f (min-max %.2f-%.2f); ink only "
           "p10-p90 %.2f-%.2f (min-max %.2f-%.2f)" % (len(pairs), measure.pct(pairs, 10), measure.pct(pairs, 90),
                                                      min(pairs), max(pairs), measure.pct(pairs30, 10),
                                                      measure.pct(pairs30, 90), min(pairs30), max(pairs30)),
           fill=present.DIM, font=f13)
    report = []
    for j, (label, mod, base) in enumerate(versions):
        mod.main()
        ims = mod.images()
        ours = [ims[e].convert("RGB") for e in mod.EXPRS]
        y = 60 + j * row
        d.text((20, y), "Sombra %s" % label, fill=present.INK, font=f16)
        y += 24
        out.paste(base[0].resize((384, 512), Image.NEAREST), (20, y))
        out.paste(ours[0].resize((384, 512), Image.NEAREST), (424, y))
        art = Image.open(os.path.join(present.HERE if hasattr(present, "HERE") else HERE, "..", "..", "..", "Archive",
                                      "Ishetar Web Game", "Art Assets", "Monster Portraits", "Sombra Portrait.png")).convert("RGB")
        art.thumbnail((384, 512))
        out.paste(art, (828, y))
        for t, lab in ((20, "base, neutral (SEGA, comparison only)"), (424, "Sombra, neutral"), (828, "the user's art of her")):
            d.text((t, y + 515), lab, fill=present.DIM, font=f13)
        x2 = 1232
        for i, (e, im) in enumerate(zip(mod.EXPRS, ours)):
            out.paste(im.resize((96, 128), Image.NEAREST), (x2 + i * 104, y))
            out.paste(base[i].resize((96, 128), Image.NEAREST), (x2 + i * 104, y + 140))
            d.text((x2 + i * 104, y + 270), e, fill=present.DIM, font=f13)
        scr = snes.dialogue(ims["neutral"], "Sombra", mod.LINES)
        out.paste(scr, (x2, y + 290))
        out.paste(snes.dialogue(ims["talking"], "Sombra", mod.LINES), (x2 + 264, y + 290))
        lines = []
        gs = [measure.grid_of(im) for im in ours]
        gb = [measure.grid_of(im) for im in base]
        for e, a, b in zip(mod.EXPRS, gs, gb):
            lines.append("%-8s dark-line IoU %.2f   ink only %.2f" % (
                e, measure._jac(measure._line_mask(a), measure._line_mask(b)),
                measure._jac(measure._line_mask(a, 30), measure._line_mask(b, 30))))
        strip = os.path.join(mod.OUT, "%s-portrait.png" % mod.KEY)
        rows, _ = measure.table(strip)
        for r in rows:
            if r[0] in ("L spread", "talk px", "closed px", "colours x3", "cluster px", "dark share %"):
                lines.append("%-13s %7s   refs p10-p90 %-13s %s" % (r[0], r[1], r[2], r[5]))
        for i, l in enumerate(lines):
            d.text((x2, y + 290 + 232 + i * 17), l, fill=present.INK, font=f13)
        report.append((label, lines))
    path = os.path.join(present.SNAPS, "townsfolk-sombra-portrait-AB.png")
    out.save(path)
    print("wrote", path, out.size)
    for label, lines in report:
        print(label)
        print("\n".join("  " + l for l in lines))


if __name__ == "__main__":
    if sys.argv[1] == "sombra-ab":
        ab_sombra()
    else:
        main(sys.argv[1])
