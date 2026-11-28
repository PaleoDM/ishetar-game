"""Scratch check while drawing: the base (mirrored when used so) beside ours at 6x, all six at 2x, and the
numbers that matter while drawing (cluster size, one-pixel count, colours, the base overlap).

    python3 -I cmp.py meris [out.png]      # any portrait module with BASE_SHEET / BASE_MIRROR
"""
import contextlib
import importlib
import io
import os
import sys

from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import measure  # noqa: E402
import pgrid as P  # noqa: E402
import sheet  # noqa: E402
import study  # noqa: E402


def base_images(name, mirror):
    out = []
    for i in study.expressions(name):
        if i is None:
            continue
        im = sheet.portrait(name, i).convert("RGB")
        out.append(ImageOps.mirror(im) if mirror else im)
    return out


def main(mod_name, path):
    mod = importlib.import_module(mod_name)
    mod.main()
    ims = mod.images()
    ours = [ims[e] for e in mod.EXPRS]
    base = base_images(mod.BASE_SHEET, mod.BASE_MIRROR)
    k, gap = 6, 8
    W = 2 * (48 * k + gap) + 3 * (96 + gap) + gap
    sh = Image.new("RGB", (W, 64 * k + 64 * 2 + 3 * gap), (30, 30, 36))
    sh.paste(P.preview(base[0], k), (0, 0))
    sh.paste(P.preview(ours[0], k), (48 * k + gap, 0))
    for i, t in enumerate(ours):
        sh.paste(t.resize((96, 128), Image.NEAREST), (2 * (48 * k + gap) + i * (96 + gap), 0))
        sh.paste(t, (2 * (48 * k + gap) + i * (56), 140))
    for i, t in enumerate(base):
        sh.paste(t.resize((96, 128), Image.NEAREST), (i * (96 + gap), 64 * k + gap))
    sh.save(path)
    strip = os.path.join(mod.OUT, "%s-portrait.png" % mod.KEY)
    rows, _ = measure.table(strip)
    for r in rows:
        print("%-13s %7s   %-13s %s" % (r[0], r[1], r[2], r[5]))
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        measure.base_overlap(strip, mod.BASE_SHEET, mod.BASE_MIRROR)
    print(buf.getvalue())
    print(path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "cmp.png"))
