"""The underlay for a version-B portrait: the player's portrait downscaled to the 48x64 crop, for checking the
face's width, the jaw, the age, the pose, the turn and the light against. It is never shipped, pasted or
quantized into a grid: every pixel of a B portrait is keyed by hand.

    python3 -I guide.py lyra_b            # writes out/<key>-guide.png (1x) and out/<key>-guide@9x.png (ruled)

A B module names its guide as GUIDE = (source, crop x, crop y, crop width) in source pixels; the crop's
height is width x 64/48. The sources are the read-only player portraits in Archive/.
"""
import importlib
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as R  # noqa: E402

SRC = {
    "lyra": os.path.join(R.ARCHIVE, "Character Portraits", "Lyra Portrait.png"),
    "azrael": os.path.join(R.ARCHIVE, "Character Portraits", "Azrael Portrait.png"),
    "tib": os.path.join(R.ARCHIVE, "Monster Portraits", "Miss Tibbets.png"),
}


def guide(name, x0, y0, w):
    im = Image.open(SRC[name]).convert("RGBA")
    flat = Image.new("RGB", im.size, (60, 60, 60))
    flat.paste(im, (0, 0), im)
    h = w * 64 / 48
    return flat.crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((48, 64), Image.LANCZOS)


def ruled(im, k=9):
    """The guide at k x with a 4 px grid (magenta every 8) and the column and row numbers."""
    b = im.resize((48 * k, 64 * k), Image.NEAREST)
    d = ImageDraw.Draw(b)
    for x in range(0, 49, 4):
        d.line([(x * k, 0), (x * k, 64 * k)], fill=(255, 0, 255) if x % 8 == 0 else (90, 90, 90))
    for y in range(0, 65, 4):
        d.line([(0, y * k), (48 * k, y * k)], fill=(255, 0, 255) if y % 8 == 0 else (90, 90, 90))
    for x in range(0, 48, 8):
        d.text((x * k + 2, 2), str(x), fill=(255, 255, 0))
    for y in range(8, 64, 8):
        d.text((2, y * k + 2), str(y), fill=(255, 255, 0))
    return b


if __name__ == "__main__":
    mod = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "lyra_b")
    g = guide(*mod.GUIDE[:4])
    os.makedirs(R.OUT, exist_ok=True)
    g.save(os.path.join(R.OUT, "%s-guide.png" % mod.KEY))
    ruled(g).save(os.path.join(R.OUT, "%s-guide@9x.png" % mod.KEY))
    print(os.path.join(R.OUT, "%s-guide@9x.png" % mod.KEY))
