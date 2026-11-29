"""The side-by-side for the two Chapter 1 stand-ins (Hrothgar, Quetzi; 2026-11-29): each new portrait beside its base,
the user's art or map sprite, and two approved portraits, at 4x and 1x, and in the dialogue box. It draws nothing of
the portraits.

    python3 -I standin_sheet.py          # writes .snaps/art/portrait-standins-hrothgar-quetzi.png (outside git)
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import present  # noqa: E402
import snes  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "..", ".snaps", "art"))
K = 4  # the big scale


def big(im, k=K):
    return im.convert("RGB").resize((im.width * k, im.height * k), Image.NEAREST)


def sprite_head(path, box, k):
    """A crop of an SF2 enemy sheet (the user's local reference, read at run time), keyed background kept."""
    return big(Image.open(path).convert("RGB").crop(box), k)


def label(d, x, y, s, f, fill=present.DIM):
    d.multiline_text((x, y), s, fill=fill, font=f)


def row(sh, d, y, title, base_tiles, mod, approved, f16, f14):
    d.text((20, y), title, fill=present.INK, font=f16)
    y += 26
    x = 20
    for im, lab in base_tiles:
        sh.paste(im, (x, y))
        label(d, x, y + im.height + 4, lab, f14)
        x += im.width + 16
    ims = mod.images()
    for e in mod.EXPRS:
        sh.paste(big(ims[e]), (x, y))
        label(d, x, y + 64 * K + 4, "%s, %s" % (mod.NAME, e), f14, present.INK)
        x += 48 * K + 10
    x += 10
    for k_, n in approved:
        m = __import__(k_)
        sh.paste(big(m.images()["neutral"]), (x, y))
        label(d, x, y + 64 * K + 4, "%s (approved)" % n, f14)
        x += 48 * K + 10
    y2 = y + 64 * K + 44
    # 1x strip: base-free, ours and the approved, as the game draws them
    x = 20
    label(d, x, y2, "1x:", f14)
    x += 30
    for e in mod.EXPRS:
        sh.paste(ims[e], (x, y2))
        x += 54
    for k_, n in approved:
        sh.paste(__import__(k_).images()["neutral"], (x + 10, y2))
        x += 54
    # the dialogue box at 1x and 2x (cropped to the box)
    scr = snes.dialogue(ims["talking"], mod.NAME, mod.LINES)
    sh.paste(scr, (450, y2))
    sh.paste(scr.crop((0, 92, 256, 224)).resize((512, 264), Image.NEAREST), (730, y2))
    label(d, 450, y2 + 228, "in the dialogue box, talking (1x)", f14)
    label(d, 730, y2 + 268, "2x, cropped to the box", f14)
    return y2 + 300


def main():
    import hrothgar
    import quetzi
    for m in (hrothgar, quetzi):
        m.main()
    f22, f16, f14 = present.font(22), present.font(16), present.font(14)
    sh = Image.new("RGB", (2350, 1340), present.BG)
    d = ImageDraw.Draw(sh)
    d.text((20, 12), "Chapter 1 stand-ins, drawn by hand (portrait-grammar section 10): Hrothgar and Quetzi", fill=present.INK, font=f22)
    d.text((20, 42), "Each at 4x: its base (SEGA's art, read at run time, comparison only), the user's art or map sprite, the three "
                     "expressions, and two approved portraits; then 1x and the dialogue box.", fill=present.DIM, font=f14)
    gyan = big(present.base_images("gyan", True)[0])
    hmap = present.load_ref(hrothgar.REFS[0][1], ("k", 8)).crop((6 * 24 * 8, 0, 7 * 24 * 8, 24 * 8))  # the down frame
    y = row(sh, d, 72, "Hrothgar, on SF2's Gyan (mirrored)",
            [(gyan, "base: Gyan, mirrored\n(SF2 portrait)"), (hmap, "his approved map\nsprite (8x; the\nuser has no art\nof him)")],
            hrothgar, [("rooker", "Rooker"), ("meris", "Meris")], f16, f14)
    wy = sprite_head(quetzi.BASES[0], (26, 14, 74, 78), K)    # the Wyvern's first frame, its head and body
    py = sprite_head(quetzi.BASES[1], (4, 4, 76, 60), 3)      # the Pyrohydra's first frame, its heads and coils
    art = present.load_ref(quetzi.ART, ("h", 256))
    row(sh, d, y + 10, "Quetzi, on SF2's Wyvern (the head and face) and Pyrohydra (the neck, plates, scales, barbels): the user's choice",
        [(wy, "base: the Wyvern\n(SF2 enemy, 4x)"), (py, "base: the Pyrohydra\n(SF2 enemy, 3x)"),
         (art, "the user's art of her\n(South, read-only)")],
        quetzi, [("vicas_e", "Vicas"), ("sombra", "Sombra")], f16, f14)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "portrait-standins-hrothgar-quetzi.png")
    sh.save(p)
    print(p)


if __name__ == "__main__":
    main()
