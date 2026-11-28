"""Build the pass sheet for Lyra's klad map sprite from klad's own exports.

  python3 -I present.py [out.png]

Lyra's eight frames at 1x, 4x and 8x; the same scales for three SEGA priest rows beside hers (study
only: the reference pixels are pasted into this local comparison sheet, never into the klad bundle);
the final `klad check --all`; and Lyra standing on a 3x3 patch of klad's grass tile at 1x and 4x.
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ISHETAR = os.path.normpath(os.path.join(HERE, "..", ".."))
ROOT = os.path.normpath(os.path.join(ISHETAR, ".."))
KLAD = os.path.join(HERE, "..", "vendor", "klad", "target", "release", "klad")
ENV = dict(os.environ, KLAD_UPDATE_FEED="/dev/null")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ISHETAR, ".snaps", "art", "map", "lyra-map-klad-pass1.png")
REFS = os.path.join(ROOT, "art-reference", "sf2", "map-sprites")
# (name, sheet row) of the priest rows nearest Lyra
STUDIES = [("frayja", 0), ("karna", 1), ("sarah", 1)]
ORDER = ["up", "up", "right", "right", "left", "left", "down", "down"]

BG = (34, 36, 44)
PANEL = (52, 56, 68)
INK = (236, 232, 220)
DIM = (150, 150, 160)
GREEN = (78, 128, 56)


def klad(*args):
    r = subprocess.run([KLAD, *args], capture_output=True, text=True, env=ENV)
    return r.returncode, (r.stdout + r.stderr).strip()


def font(size):
    for path in ("/System/Library/Fonts/SFNSMono.ttf", "/System/Library/Fonts/Menlo.ttc"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def lyra_frames(tmp):
    code, msg = klad("export", os.path.join(HERE, "lyra.klad"), "--frames", "all", "-o", tmp)
    if code:
        sys.exit(msg)
    return [Image.open(os.path.join(tmp, f"lyra-{i:04d}.png")).convert("RGBA") for i in range(8)]


def study_frames(name, row):
    sheet = Image.open(os.path.join(REFS, name + ".png")).convert("RGBA")
    key = sheet.getpixel((0, row * 24))
    frames = []
    for i in range(8):
        f = sheet.crop((i * 24, row * 24, i * 24 + 24, row * 24 + 24))
        f.putdata([(0, 0, 0, 0) if p == key else p for p in f.getdata()])
        frames.append(f)
    return frames


def strip(frames, scale, gap=0):
    w = 24 * scale
    im = Image.new("RGBA", (len(frames) * (w + gap) - gap, w), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        im.alpha_composite(f.resize((w, w), Image.NEAREST), (i * (w + gap), 0))
    return im


def on(color, im, pad=0):
    back = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), color + (255,))
    back.alpha_composite(im, (pad, pad))
    return back


def main():
    with tempfile.TemporaryDirectory() as tmp:
        lyra = lyra_frames(tmp)
        grass_png = os.path.join(tmp, "grass.png")
        code, msg = klad("export", os.path.join(HERE, "grass.klad"), "-o", grass_png)
        if code:
            sys.exit(msg)
        grass = Image.open(grass_png).convert("RGBA")
    _, check = klad("check", os.path.join(HERE, "lyra.klad"), "--all")

    W = 1600
    sheet = Image.new("RGBA", (W, 1600), BG + (255,))
    d = ImageDraw.Draw(sheet)
    f_title, f_label, f_small = font(22), font(15), font(12)
    y = 14
    d.text((20, y), "Lyra map sprite, klad pass 1: 24x24, 14 colours, frames in SEGA's order (up, right, left, down; 2 walk poses each)", fill=INK, font=f_label)
    y += 40

    # Lyra at 1x and 8x (her 4x is the first comparison row)
    d.text((20, y), "Lyra  1x", fill=DIM, font=f_label)
    sheet.alpha_composite(on(GREEN, strip(lyra, 1, 4), 4), (110, y - 4))
    sheet.alpha_composite(on(PANEL, strip(lyra, 1, 4), 4), (356, y - 4))
    d.text((20, y + 30), "8x", fill=DIM, font=f_label)
    for i, label in enumerate(ORDER):
        d.text((40 + i * 192 + 4, y + 30), f"{i} {label}", fill=DIM, font=f_small)
    y += 48
    sheet.alpha_composite(on(PANEL, strip(lyra, 8, 0), 0), (40, y))
    y += 192 + 18

    # comparison rows: 1x and 4x of all eight frames, 8x of down and right (frames 6 and 2)
    d.text((20, y), "Beside SEGA's priests, same scales: all eight frames at 1x and 4x, the down and right frames at 8x (study only)", fill=INK, font=f_label)
    y += 26
    rows = [("lyra", lyra)] + [(n, study_frames(n, r)) for n, r in STUDIES]
    for name, frames in rows:
        d.text((20, y + 4), name, fill=INK if name == "lyra" else DIM, font=f_label)
        sheet.alpha_composite(on(GREEN, strip(frames, 1, 4), 4), (20, y + 30))
        sheet.alpha_composite(on(PANEL, strip(frames, 4, 6), 4), (272, y + 46))
        sheet.alpha_composite(on(PANEL, strip([frames[6], frames[2]], 8, 8), 0), (1192, y))
        y += 192 + 12

    # grass patch and the check, side by side
    y += 6
    top = y
    d.text((20, y), "3x3 grass patch, 1x and 4x", fill=INK, font=f_label)
    patch = Image.new("RGBA", (72, 72))
    for gy in range(3):
        for gx in range(3):
            patch.alpha_composite(grass, (gx * 24, gy * 24))
    patch.alpha_composite(lyra[6], (24, 24))
    sheet.alpha_composite(patch, (20, y + 26))
    sheet.alpha_composite(patch.resize((288, 288), Image.NEAREST), (110, y + 26))
    walk = Image.new("RGBA", (72, 72))
    for gy in range(3):
        for gx in range(3):
            walk.alpha_composite(grass, (gx * 24, gy * 24))
    walk.alpha_composite(lyra[2], (24, 24))
    sheet.alpha_composite(walk, (20, y + 110))
    d.text((430, y), "klad check lyra.klad --all (final)", fill=INK, font=f_label)
    lines = []
    for line in check.splitlines():
        if not line.strip() or not (line.startswith("pixel") or line.startswith("  ")):
            continue
        line = line.replace("pixel 1 (l1), ", "").replace(": single pixels among other colours, most likely details (--json lists them)", " (among other colours)")
        line = line.replace(": where two shades meet, not in a drawn line (--json lists them)", " (where two shades meet)")
        lines.append(("  " if line.startswith("  ") else "") + " ".join(line.split()))
    col_w, line_h = 385, 13
    per_col = max(1, (1590 - (y + 26)) // line_h)
    for i, line in enumerate(lines):
        c, r = divmod(i, per_col)
        if c > 2:
            break
        d.text((430 + c * col_w, y + 26 + r * line_h), line[:56], fill=INK if not line.startswith(" ") else DIM, font=font(11))
    used = min(len(lines), per_col)
    y = max(y + 26 + 288, y + 26 + used * line_h) + 10

    sheet = sheet.crop((0, 0, W, min(1592, y)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sheet.convert("RGB").save(OUT)
    print(OUT, sheet.size)


if __name__ == "__main__":
    main()
