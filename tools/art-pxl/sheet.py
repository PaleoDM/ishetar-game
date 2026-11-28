# Trial 2 presentation sheet: Lyra A (idle) and B (attack key pose) at 1x, 2x and 4x, beside
# Shining Force II's Sarah at the same pixel scale (native crops), and the quality example.
# Run from ishetar/:  python3 tools/art-pxl/sheet.py   (after building lyra.px.js)
import os
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, ".snaps", "art", "rnd", "trial2-pxl-lyra.png")
SARAH = os.path.join(ROOT, ".snaps", "art", "bar", "sf2", "full", "sarah.png")
EXAMPLE = os.path.join(ROOT, ".snaps", "art", "bar", "lyra-quality-example.png")
BG, INK, CELL = (92, 100, 110, 255), (235, 235, 225, 255), 96


def sarah_cell(box):
    """A native crop of Sarah, teal keyed out, bottom-centred in a 96x96 cell (no resampling)."""
    im = np.array(Image.open(SARAH).convert("RGBA").crop(box))
    teal = (im[:, :, 0] == 0) & (im[:, :, 1] == 128) & (im[:, :, 2] == 128)
    im[teal, 3] = 0
    fig = Image.fromarray(im)
    fig = fig.crop(fig.getchannel("A").getbbox())
    cell = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    cell.alpha_composite(fig, ((CELL - fig.width) // 2, CELL - 5 - fig.height))
    return cell


cells = [
    ("Lyra A: idle", Image.open(os.path.join(HERE, "out", "sprites", "lyra_idle.png")).convert("RGBA")),
    ("Lyra B: attack key (anim frame 1)", Image.open(os.path.join(HERE, "out", "sprites", "lyra_attack.png")).convert("RGBA")),
    ("SF2 Sarah, priest (native)", sarah_cell((3, 70, 38, 138))),
    ("SF2 Sarah, vicar (native)", sarah_cell((3, 274, 52, 344))),
    ("SF2 Sarah, monk (native)", sarah_cell((2, 566, 46, 635))),
]

GAP, PAD, LAB = 16, 20, 18
scales = [1, 2, 4]
grid_w = sum(CELL * 4 for _ in cells) + GAP * (len(cells) - 1)
ex = Image.open(EXAMPLE).convert("RGBA")
ex_h = sum(CELL * s + LAB + GAP for s in scales) - GAP
ex = ex.resize((round(ex.width * ex_h / ex.height), ex_h), Image.LANCZOS)  # a painting, not pixel art
W = PAD * 2 + grid_w + GAP * 2 + ex.width
H = PAD * 2 + 26 + ex_h
sheet = Image.new("RGBA", (W, H), BG)
d = ImageDraw.Draw(sheet)
d.text((PAD, PAD), "Art trial 2 (pxl): Lyra battle sprite, 96x96 frame, 16 colours. Each row: same pixel scale for Lyra and Sarah.", fill=INK)

y = PAD + 26
for s in scales:
    x = PAD
    for label, img in cells:
        d.text((x, y), f"{label}  {s}x", fill=INK)
        big = img.resize((img.width * s, img.height * s), Image.NEAREST)
        sheet.alpha_composite(big, (x, y + LAB))
        x += CELL * 4 + GAP
    y += CELL * s + LAB + GAP

ex_x = PAD + grid_w + GAP * 2
d.text((ex_x, PAD + 26 - 14), "Quality example (the user's bar image, scaled to fit)", fill=INK)
sheet.alpha_composite(ex, (ex_x, PAD + 26 + 4))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
sheet.convert("RGB").save(OUT)
print(OUT, sheet.size)
