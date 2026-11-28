"""The A/B (or A/B/C) sheet for one portrait: the versions stacked, beside the player's portrait. Under 1600 px
tall and laid out to be read on a phone.

    python3 -I ab.py lyra             # lyra.py (A), lyra_b.py (B) -> .snaps/art/portrait/lyra-portrait-AB.png
    python3 -I ab.py lyra abc         # adds lyra_c.py (C) -> lyra-portrait-ABC.png
    python3 -I ab.py miss_tibbets ac  # A and C only -> miss-tibbets-portrait-AC.png
    python3 -I ab.py miss_tibbets acd # A, C and D (a reskin on a new base) -> miss-tibbets-portrait-ACD.png
    python3 -I ab.py vicas ad         # A and D -> vicas-portrait-AD.png
    python3 -I ab.py vicas ade        # A, D and E -> vicas-portrait-ADE.png

Laid out:
  - A's three expressions (neutral, talking, eyes closed) at 4x, then 1x; B's below them
  - the player's portrait (B's first REFS entry) on the right, with a detail of the head when the head is
    small in it (B's HEAD_CROP)
  - the dialogue mock for each version (snes.py, the real layout) at 2x, cropped to the box and portrait
  - a line of measure.py numbers under each version
  - when a D (a version on its own SF2 base) is on the sheet, that base's three portraits at 2x under the
    player's portrait (SEGA's art, read from the local reference at run time, shown for comparison only)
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
from present import BG, DIM, INK, base_images, font, load_ref  # noqa: E402

SNAPS = os.path.join(HERE, "..", "..", ".snaps", "art", "portrait")


def stats(mod):
    rows, _ = measure.table(os.path.join(mod.OUT, "%s-portrait.png" % mod.KEY))
    r = {row[0]: row[1] for row in rows}
    return "%s colours, mean cluster %s px, %s one-px details, talking %s px, eyes closed %s px" % (
        r["colours"], r["cluster px"], r["orphans"], r["talk px"], r["closed px"])


def build(key, which="ab"):
    # A is the character's own module, or <key>_a when another version has shipped under the character's key
    try:
        A = importlib.import_module("%s_a" % key)
    except ModuleNotFoundError:
        A = importlib.import_module(key)
    A = getattr(A, "PORTRAIT", A)
    mods = {"a": A}
    for v in which[1:]:
        mods[v] = importlib.import_module("%s_%s" % (key, v))
    for m in mods.values():
        m.main()
    ref = mods.get("b", mods[which[-1]])
    B = ref
    f22, f18, f15 = font(22), font(18), font(15)
    W, H = 1640, 1600
    sh = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sh)
    title = {"ab": "A (current) above B (from the player's portrait)", "abc": "A (current), B (from the player's portrait), C (the middle ground)",
             "ac": "A (current) above C (the middle-ground style)",
             "acd": "A, C and D (a reskin on a new SF2 base)", "ad": "A (current) above D (a reskin on a new SF2 base)",
             "ade": "A (current), D (on a new SF2 base) and E (A's layout, D's scales)"}[which]
    d.text((20, 12), "%s portrait: %s" % (B.NAME, title), fill=INK, font=f22)
    y = 52
    notes = {"a": getattr(B, "A_NOTE", getattr(mods.get("c"), "A_NOTE", getattr(mods.get("d"), "A_NOTE", ""))),
             "b": getattr(B, "B_NOTE", ""), "c": getattr(mods.get("c"), "C_NOTE", ""),
             "d": getattr(mods.get("d"), "D_NOTE", ""), "e": getattr(mods.get("e"), "E_NOTE", "")}
    for v in which:
        tag, m, note = v.upper(), mods[v], notes[v]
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
    # the newest version's own SF2 base, at 2x, under the player's portrait
    yb = 52 + ph + 28 + (318 if crop else 0)
    newest = mods.get("d")
    if newest is not None and getattr(newest, "BASE_SHEET", None):
        for i, t in enumerate(base_images(newest.BASE_SHEET, newest.BASE_MIRROR)):
            sh.paste(t.resize((96, 128), Image.NEAREST), (rx + i * 104, yb))
        d.text((rx, yb + 132), "D's base: SF2's %s%s" % (newest.BASE_SHEET.capitalize(),
                                                          ", mirrored" if newest.BASE_MIRROR else ""), fill=DIM, font=f15)
        d.text((rx, yb + 150), "(SEGA's art, for comparison only)", fill=DIM, font=f15)
        yb += 176
    # dialogue mocks at 2x, cropped to the box and the portrait frame (the field above them is empty)
    y2 = max(y, 52 + (600 if not crop else 640), yb) + 6
    for i, v in enumerate(which):
        m = mods[v]
        scr = snes.dialogue(m.images()["neutral"], m.NAME, m.LINES).crop((0, 92, 256, 224))
        sh.paste(scr.resize((512, 264), Image.NEAREST), (20 + i * 540, y2))
        d.text((20 + i * 540, y2 + 266), "%s in the dialogue box (2x)" % v.upper(), fill=DIM, font=f15)
    used_w = max(rx + im.width + 20, 20 + len(which) * 540)
    sh = sh.crop((0, 0, min(W, used_w), y2 + 292))
    os.makedirs(SNAPS, exist_ok=True)
    out = os.path.join(SNAPS, "%s-portrait-%s.png" % (A.KEY[:-2] if A.KEY.endswith("-a") else A.KEY, which.upper()))
    sh.save(out)
    print(out, sh.size)
    return out


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "lyra", sys.argv[2] if len(sys.argv) > 2 else "ab")
