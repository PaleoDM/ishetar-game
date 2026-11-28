"""The A/B sheet for one portrait: version A above version B, beside the player's portrait. Under 1600 px tall
and laid out to be read on a phone.

    python3 -I ab.py lyra             # lyra.py (A) and lyra_b.py (B) -> .snaps/art/portrait/lyra-portrait-AB.png
    python3 -I ab.py azrael
    python3 -I ab.py miss_tibbets

Laid out:
  - A's three expressions (neutral, talking, eyes closed) at 4x, then 1x; B's below them
  - the player's portrait (B's first REFS entry) on the right, with a detail of the head when the head is
    small in it (B's HEAD_CROP)
  - the dialogue mock for A and for B (snes.py, the real layout) at 2x
  - a line of measure.py numbers under each version
"""
import importlib
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import measure  # noqa: E402
import snes  # noqa: E402
from present import BG, DIM, INK, font, load_ref  # noqa: E402

SNAPS = os.path.join(HERE, "..", "..", ".snaps", "art", "portrait")


def stats(mod):
    rows, _ = measure.table(os.path.join(mod.OUT, "%s-portrait.png" % mod.KEY))
    r = {row[0]: row[1] for row in rows}
    return "%s colours, mean cluster %s px, %s one-px details, talking %s px, eyes closed %s px" % (
        r["colours"], r["cluster px"], r["orphans"], r["talk px"], r["closed px"])


def build(key):
    A = importlib.import_module(key)
    A = getattr(A, "PORTRAIT", A)
    B = importlib.import_module(key + "_b")
    for m in (A, B):
        m.main()
    f22, f18, f15 = font(22), font(18), font(15)
    W, H = 1380, 1240
    sh = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sh)
    d.text((20, 12), "%s portrait: A (current) above B (from the player's portrait)" % B.NAME, fill=INK, font=f22)
    y = 52
    for tag, m, note in (("A", A, getattr(B, "A_NOTE", "")), ("B", B, getattr(B, "B_NOTE", ""))):
        ims = m.images()
        d.text((20, y), "%s  %s" % (tag, note), fill=INK, font=f18)
        y += 26
        for i, e in enumerate(m.EXPRS):
            sh.paste(ims[e].resize((192, 256), Image.NEAREST), (20 + i * 200, y))
        x1 = 20 + 3 * 200 + 14
        for i, e in enumerate(m.EXPRS):
            sh.paste(ims[e], (x1 + i * 54, y))
        d.text((x1, y + 70), "1x", fill=DIM, font=f15)
        d.text((x1, y + 96), "4x: neutral,", fill=DIM, font=f15)
        d.text((x1, y + 116), "talking,", fill=DIM, font=f15)
        d.text((x1, y + 136), "eyes closed", fill=DIM, font=f15)
        d.text((20, y + 260), stats(m), fill=DIM, font=f15)
        y += 290
    # the player's portrait, and the head in detail when it is small in the picture
    rx = 20 + 3 * 200 + 14 + 3 * 54 + 24
    label, path, _ = B.REFS[0]
    crop = getattr(B, "HEAD_CROP", None)
    ph = 300 if crop else 600
    im = load_ref(path, ("h", ph))
    sh.paste(im, (rx, 52))
    d.text((rx, 52 + ph + 4), label, fill=DIM, font=f15)
    if crop:
        src = Image.open(path).convert("RGBA")
        c = src.crop(crop)
        c = c.resize((round(c.width * 290 / c.height), 290), Image.LANCZOS)
        flat = Image.new("RGB", c.size, (70, 74, 84))
        flat.paste(c, (0, 0), c)
        sh.paste(flat, (rx, 52 + ph + 28))
        d.text((rx, 52 + ph + 28 + 292), "the same, the head in detail", fill=DIM, font=f15)
    # dialogue mocks, A then B, at 2x
    y2 = y + 6
    for i, (tag, m) in enumerate((("A", A), ("B", B))):
        scr = snes.dialogue(m.images()["neutral"], m.NAME, m.LINES)
        sh.paste(scr.resize((512, 448), Image.NEAREST), (20 + i * 540, y2))
        d.text((20 + i * 540, y2 + 450), "%s in the dialogue box (2x)" % tag, fill=DIM, font=f15)
    sh = sh.crop((0, 0, W, y2 + 476))
    os.makedirs(SNAPS, exist_ok=True)
    out = os.path.join(SNAPS, "%s-portrait-AB.png" % A.KEY)
    sh.save(out)
    print(out, sh.size)
    return out


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "lyra")
