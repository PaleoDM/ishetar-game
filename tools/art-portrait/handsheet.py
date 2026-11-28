"""The review sheet for a portrait drawn by hand on its SF2 base (portrait-grammar.md section 10), after
sombra.py's sheet: the base, ours and the user's art at one size; the three expressions at 4x and 1x; ours in
the dialogue box at 1x (and 2x to read it); ours beside the approved portraits at 2x and 1x; the measure and
overlap numbers. It draws nothing of the portrait.

    python3 -I meris.py sheet        # any module that sets TITLE, SUBTITLE and ART and calls handsheet.sheet
"""
import importlib
import os

from PIL import Image, ImageDraw

import measure
import pgrid as P
import present
import snes

# the approved portraits (status.json), shipped versions, for the side-by-side row
APPROVED = [("lyra", "Lyra"), ("azrael", "Azrael"), ("rooker", "Rooker"), ("thump", "Thump"), ("vicas_e", "Vicas"),
            ("miss_tibbets", "Miss Tibbets"), ("rowena", "Lady Rowena")]


def sheet(m):
    m.main()
    strip = os.path.join(m.OUT, "%s-portrait.png" % m.KEY)
    ims = m.images()
    f22, f16, f14 = present.font(22), present.font(16), present.font(14)
    sh = Image.new("RGB", (1500, 1700), present.BG)
    d = ImageDraw.Draw(sh)
    d.text((20, 12), m.TITLE, fill=present.INK, font=f22)
    d.text((20, 42), m.SUBTITLE, fill=present.DIM, font=f14)
    y = 72
    base = present.base_images(m.BASE_SHEET, m.BASE_MIRROR)[0]
    sh.paste(P.preview(base, 6), (20, y))
    sh.paste(P.preview(ims["neutral"], 6), (330, y))
    art = present.load_ref(m.ART, ("h", 384))
    sh.paste(art, (640, y))
    for x, lab in ((20, "base: SF2 %s, neutral\n(SEGA, comparison only)" % m.BASE_SHEET.capitalize()),
                   (330, "%s, neutral (6x)" % m.NAME), (640, "the user's art (read-only)")):
        d.multiline_text((x, y + 390), lab, fill=present.DIM, font=f14)
    x0 = 640 + art.width + 24
    d.text((x0, y), "expressions, 4x and 1x", fill=present.INK, font=f16)
    for i, e in enumerate(m.EXPRS):
        sh.paste(ims[e].resize((192, 256), Image.NEAREST), (x0 + (i % 2) * 200, y + 26 + (i // 2) * 290))
        d.text((x0 + (i % 2) * 200, y + 26 + (i // 2) * 290 + 258), e, fill=present.DIM, font=f14)
    for i, e in enumerate(m.EXPRS):
        sh.paste(ims[e], (x0 + 200 + i * 54, y + 26 + 290 + 60))
    d.text((x0 + 200, y + 26 + 290 + 130), "1x", fill=present.DIM, font=f14)
    y = 72 + 640
    d.text((20, y), "in the dialogue box: 1x (the game's 256x224 screen) and 2x", fill=present.INK, font=f16)
    scr = snes.dialogue(ims["neutral"], m.NAME, m.LINES)
    sh.paste(scr, (20, y + 26))
    sh.paste(snes.dialogue(ims["talking"], m.NAME, m.LINES), (290, y + 26))
    d.text((20, y + 254), "neutral, 1x", fill=present.DIM, font=f14)
    d.text((290, y + 254), "talking, 1x", fill=present.DIM, font=f14)
    sh.paste(scr.crop((0, 92, 256, 224)).resize((512, 264), Image.NEAREST), (580, y + 26))
    d.text((580, y + 294), "neutral, 2x (cropped to the box)", fill=present.DIM, font=f14)
    y += 330
    d.text((20, y), "beside the approved portraits (shipped versions): 2x, then 1x", fill=present.INK, font=f16)
    row = [(importlib.import_module(k).images()["neutral"], n) for k, n in APPROVED] + [(ims["neutral"], m.NAME)]
    for i, (im, n) in enumerate(row):
        sh.paste(im.resize((96, 128), Image.NEAREST), (20 + i * 106, y + 26))
        d.text((20 + i * 106, y + 158), n, fill=present.DIM, font=f14)
        sh.paste(im, (20 + i * 52, y + 186))
    y += 270
    tab = measure.table(strip)[0]
    d.text((20, y), "measure.py (a check, not a target): ours, SF2's p10-p90, where ours sits", fill=present.INK,
           font=f16)
    for j, r in enumerate(tab):
        d.text((20, y + 24 + j * 18), "%-13s %8s   %-14s %s" % (r[0], r[1], r[2], r[-1]), fill=present.DIM, font=f14)
    ov = present.overlap_lines(strip, m.BASE_SHEET, m.BASE_MIRROR)
    for j, ln in enumerate(ov):
        d.text((640, y + 24 + j * 18), ln, fill=present.DIM, font=f14)
    sh = sh.crop((0, 0, 1500, y + 24 + max(len(tab), len(ov)) * 18 + 20))
    os.makedirs(present.SNAPS, exist_ok=True)
    out = os.path.join(present.SNAPS, "%s-portrait-hand.png" % m.KEY)
    sh.save(out)
    print(os.path.normpath(out), sh.size)
