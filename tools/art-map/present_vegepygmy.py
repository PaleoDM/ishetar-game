"""Review sheets for Chapter 2's vegepygmy village's map sprites. Five new sprites, each drawn on one of our approved
sprites:

    vegepygmy man    on the male Baker (npc_baker_male.py, exported as villager-male)
    vegepygmy woman  on Gertrude (npc_gertrude.py; the original game's villager_female)
    vegepygmy boy    on the Young Boy (npc_young_boy.py)
    vegepygmy girl   on the Young Girl (npc_young_girl.py)
    thorny           on the hell hound (ch1_hell_hound.py)

Pass 2, all 8 frames (the default): each character's 8 frames (SF2 order) at 4x and 1x with its base's at 2x, all
five beside Elder Sprigg (npc_sprigg.py, their people's approved sprite) on the game's grass facing all four ways at
1x and 3x, and measure.py's numbers for ours and the bases against the SF2 heroes' range.

    python3 -I present_vegepygmy.py          ->  ishetar/.snaps/art/map/vegepygmy-village-pass2.png

Pass 1, the fronts only (down A; D-059; approved): each at 8x, 4x and 1x beside its base, the five beside Sprigg on
grass at 1x and 3x, and the measure table.

    python3 -I present_vegepygmy.py front    ->  ishetar/.snaps/art/map/vegepygmy-village-fronts-pass1.png

The game's grass tile is read from content/ (read only). The user's reference picture is not copied anywhere.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import grid as G  # noqa: E402
import measure as M  # noqa: E402
import npc_baker_male  # noqa: E402
import npc_gertrude  # noqa: E402
import npc_young_boy  # noqa: E402
import npc_young_girl  # noqa: E402
import ch1_hell_hound  # noqa: E402
import npc_sprigg  # noqa: E402
import npc_vegepygmy_man  # noqa: E402
import npc_vegepygmy_woman  # noqa: E402
import npc_vegepygmy_boy  # noqa: E402
import npc_vegepygmy_girl  # noqa: E402
import npc_thorny  # noqa: E402
from present_townsfolk import BG, DIM, INK, font, mono, tile  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(GAME, ".snaps", "art", "map", "vegepygmy-village-fronts-pass1.png")
OUT_FULL = os.path.join(GAME, ".snaps", "art", "map", "vegepygmy-village-pass2.png")
ORDER = ["up_a", "up_b", "right_a", "right_b", "left_a", "left_b", "down_a", "down_b"]
LABELS = ["up A", "up B", "right A", "right B", "left A", "left B", "down A", "down B"]
F, FS = font(18), font(13)

# each: label, our module, base module, base label, what was kept and what was repainted
ROWS = [
    ("Vegepygmy man", npc_vegepygmy_man, npc_baker_male, "the male Baker (villager-male)", [
        "Kept: his body, size and stance; the arms hanging, the right foot stepping; a prop in the loaf's hand.",
        "Repainted: a bald gourd head with one wisp curling off the crown; Sprigg's brow, pale eyes in ink",
        "sockets, lit nose, downturned mouth; bare mottled sage skin; roots off the shoulders and hands;",
        "a straw loincloth on a bark cord; bare feet; a red toadstool where the loaf was.",
    ]),
    ("Vegepygmy woman", npc_vegepygmy_woman, npc_gertrude, "Gertrude (villager_female)", [
        "Kept: her stout build, the wide hem to the ankle, her stance; a prop in the tankard's hand.",
        "Repainted: the gourd head (its crown where her bun was), the same face; her hair becomes long",
        "lichen-tipped tendrils framing her face; bare shoulders and arms; one straw wrap from chest to",
        "ankle with a bark sash; a bark basket of pale mushrooms where the tankard was.",
    ]),
    ("Vegepygmy boy", npc_vegepygmy_boy, npc_young_boy, "the Young Boy", [
        "Kept: his size (19 rows, a head under the adults), body and stance; the right foot stepping.",
        "Repainted: a small gourd head with the man's wisp and face; bare mottled skin with a pot belly;",
        "the straw loincloth where the breeches' waist was; bare shins and feet; a root off each hand.",
    ]),
    ("Vegepygmy girl", npc_vegepygmy_girl, npc_young_girl, "the Young Girl", [
        "Kept: her size, body and stance; her two bunches at the sides, as their own layer.",
        "Repainted: the boy's gourd head without his wisp; the bunches become two locks of lichen-tipped",
        "tendrils; her shirt and knee skirt become one straw wrap with a bark sash, as the woman wears.",
    ]),
    ("Thorny", npc_thorny, ch1_hell_hound, "the hell hound", [
        "Kept: its chest, forelegs and hind legs at its width, on its feet; the head low in front.",
        "Changed: the body sits 2 rows lower on shorter legs, so the hound is low.",
        "Repainted: thin sage stalks with lichen tips bristle off its back and shoulders where the tail",
        "burned; a broad head, ears laid out, pale eyes in ink sockets, nostrils, a mauve mouth and tongue",
        "tendrils; dark green-black hide lit in the vegepygmies' moss, pocked. No collar, no fire.",
    ]),
]


def img(mod):
    return G.to_image(mod.build()["down_a"], mod.PAL)


def big(im, k, grid=True):
    return G.preview(im, k, grid=grid)


def grass_scene(sprites, cols, rows_, at_row):
    """The game's grass tile (both variants, checkered), the sprites side by side on one row."""
    im = Image.new("RGBA", (24 * cols, 24 * rows_))
    for j in range(rows_):
        for i in range(cols):
            im.alpha_composite(tile("grass", (i + j) % 2), (i * 24, j * 24))
    for i, s in enumerate(sprites):
        im.alpha_composite(s, (i * 24, at_row * 24))
    return im


def table_lines(pairs):
    """measure.py's numbers for each down A and its base's, beside the SF2 heroes' p10-p90 and min-max."""
    ranges, n = M.ref_ranges()
    ms = [(name, M.metrics(M.load_frames_from(a)[0]), M.metrics(M.load_frames_from(b)[0])) for name, a, b in pairs]
    head = "%-12s" % "metric" + "".join("%-15s" % name for name, _, _ in ms) + "SF2 heroes p10-p90 (min-max)"
    out = ["Each cell: ours / its base. The range is %d SF2 hero frames (all directions)." % n, head, "-" * len(head)]
    for key in M.KEYS:
        r = ranges[key]
        cells = "".join("%-15s" % ("%s / %s" % (M.fmt(a[key]).strip(), M.fmt(b[key]).strip())) for _, a, b in ms)
        out.append("%-12s%s%s-%s (%s-%s)" % (key, cells, M.fmt(M.pct(r, 10)).strip(), M.fmt(M.pct(r, 90)).strip(),
                                            M.fmt(min(r)).strip(), M.fmt(max(r)).strip()))
    return out


def main_front():
    W, H = 1640, 1760
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    x0 = 24
    d.text((x0, 14), "Vegepygmy village, map sprites pass 1: the fronts only (down A; D-059). "
                     "The other 7 frames follow once these are approved.", fill=INK, font=F)
    d.text((x0, 40), "Each is drawn on one of our approved sprites (body, size, stance) and repainted by hand from the "
                     "user's reference and Elder Sprigg, whose skin palette (sage, moss,", fill=DIM, font=FS)
    d.text((x0, 56), "lichen white) and face (heavy ink brow, eyes either side of a lit nose) they share. Pale fungal "
                     "skin, gourd heads, pale eyes, downturned mouths; no bark, no leaves.", fill=DIM, font=FS)

    y = 88
    pairs = []
    for name, mod, base, base_name, notes in ROWS:
        ours, theirs = img(mod), img(base)
        pairs.append((name.replace("Vegepygmy ", ""), ours, theirs))
        d.text((x0, y), "%s  (%s.py)  beside its base, %s" % (name, mod.__name__, base_name), fill=INK, font=FS)
        y += 18
        x = x0
        sheet.alpha_composite(big(ours, 8), (x, y))
        x += 192 + 8
        sheet.alpha_composite(big(theirs, 8), (x, y))
        x += 192 + 20
        sheet.alpha_composite(big(ours, 4, False), (x, y))
        sheet.alpha_composite(big(theirs, 4, False), (x + 96 + 6, y))
        sheet.alpha_composite(big(ours, 1, False), (x, y + 104))
        sheet.alpha_composite(big(theirs, 1, False), (x + 30, y + 104))
        d.text((x, y + 132), "4x and 1x: ours, base", fill=DIM, font=FS)
        x += 96 * 2 + 6 + 24
        for i, line in enumerate(notes):
            d.text((x, y + 4 + i * 17), line, fill=INK if i == 0 else DIM, font=FS)
        y += 192 + 18

    # all five beside Sprigg on the game's grass, 1x and 3x
    spr = [img(npc_sprigg)] + [p[1] for p in pairs]
    sc = grass_scene(spr, 8, 3, 1)
    d.text((x0, y), "Beside Elder Sprigg (left, approved) on the game's grass: man, woman, boy, girl, thorny. "
                    "1x, and 3x (about the phone's 2.6x)", fill=INK, font=FS)
    y += 20
    sheet.alpha_composite(sc, (x0, y))
    sheet.alpha_composite(sc.resize((sc.width * 3, sc.height * 3), Image.NEAREST), (x0 + sc.width + 24, y))
    y += sc.height * 3 + 22

    mf = mono()
    d.text((x0, y), "measure.py's numbers (a check, not a score), down A only", fill=INK, font=FS)
    for i, line in enumerate(table_lines(pairs)):
        d.text((x0, y + 20 + i * 15), line, fill=INK, font=mf)
    y += 20 + 14 * 15 + 10

    sheet = sheet.crop((0, 0, W, min(H, y + 10)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sheet.save(OUT)
    print("wrote", OUT)


# ------------------------------------------------------------------ pass 2: all 8 frames
FULL_NOTES = {
    "Vegepygmy man": "down B 1 px high, the left foot steps; from behind, the spine, the cord and the loincloth's back "
                     "flap, the toadstool in his left hand; in profile, the gourd leaning forward, the toadstool held "
                     "out, a stride then a pass. In the high frames the wisp's tip flops down (no room above it).",
    "Vegepygmy woman": "no bob front-on, as Gertrude: the feet swap; from behind, the sash knotted at her back "
                       "with two tails, the basket in her right hand; in profile, the tendrils down her back, the "
                       "basket held forward, a pass then a stride (1 px lower).",
    "Vegepygmy boy": "down B 1 px high, the left foot steps; from behind, the spine, the cord and the flap; in "
                     "profile, the pot belly and the wisp curling back, a stride then a pass.",
    "Vegepygmy girl": "down B 1 px high; from behind, the locks either side and the sash's knot; in profile, the near "
                      "lock behind her head where her bunch was, a stride then a pass.",
    "Thorny": "down B 1 px high, its right forefoot lifted; from behind, the haunches and the long back bristling, "
              "the head's ears beyond, a ragged tail; in profile, the long low hound, stalks all along its back, the "
              "head thrust low with the tongue's tendrils hanging, the hell hound's stride then its pass.",
}


def frames(mod):
    fr = mod.build()
    return [G.to_image(fr[k], mod.PAL) for k in ORDER]


def row_strip(ims, k, gap):
    out = Image.new("RGBA", ((24 * k + gap) * len(ims) - gap, 24 * k), (0, 0, 0, 0))
    for i, im in enumerate(ims):
        out.alpha_composite(G.preview(im, k, grid=False), (i * (24 * k + gap), 0))
    return out


def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur]


def table_full(pairs):
    """measure.py's numbers over all 8 frames: ours and the base's min-max, beside the SF2 heroes' range."""
    ranges, n = M.ref_ranges()
    ms = []
    for name, ours, base in pairs:
        ms.append((name, [M.metrics(M.load_frames_from(im)[0]) for im in ours],
                   [M.metrics(M.load_frames_from(im)[0]) for im in base]))

    def span(vals):
        lo, hi = min(vals), max(vals)
        return M.fmt(lo).strip() if lo == hi else "%s-%s" % (M.fmt(lo).strip(), M.fmt(hi).strip())
    head = "%-12s" % "metric" + "".join("%-24s" % name for name, _, _ in ms) + "SF2 p10-p90 (min-max)"
    out = ["Each cell: ours over 8 frames | its base over 8 frames. The range is %d SF2 hero frames." % n, head,
           "-" * len(head)]
    for key in M.KEYS:
        r = ranges[key]
        cells = "".join("%-24s" % ("%s | %s" % (span([m[key] for m in a]), span([m[key] for m in b])))
                        for _, a, b in ms)
        out.append("%-12s%s%s-%s (%s-%s)" % (key, cells, M.fmt(M.pct(r, 10)).strip(), M.fmt(M.pct(r, 90)).strip(),
                                            M.fmt(min(r)).strip(), M.fmt(max(r)).strip()))
    return out


def grass_all_ways(chars):
    """The game's grass, the characters side by side facing down, up, right and left (A frames), one row each."""
    cols, rows_ = len(chars) + 1, 5
    im = Image.new("RGBA", (24 * cols, 24 * rows_))
    for j in range(rows_):
        for i in range(cols):
            im.alpha_composite(tile("grass", (i + j) % 2), (i * 24, j * 24))
    for j, k in enumerate(["down_a", "up_a", "right_a", "left_a"]):
        for i, (mod, fr) in enumerate(chars):
            im.alpha_composite(G.to_image(fr[k], mod.PAL), (i * 24 + 12, j * 24 + 10))
    return im


def main_full():
    W, H = 1500, 2400
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    x0 = 24
    d.text((x0, 14), "Vegepygmy village, map sprites pass 2: all 8 frames (SF2 order). "
                     "The fronts (down A) are pass 1's, approved as drawn.", fill=INK, font=F)
    d.text((x0, 40), "Each on its base's frames: the same walk timing, which foot steps, which frame is high. Left is "
                     "right mirrored. Not wired, not exported.", fill=DIM, font=FS)
    y = 70
    pairs = []
    for name, mod, base, base_name, _ in ROWS:
        ours, theirs = frames(mod), frames(base)
        pairs.append((name.replace("Vegepygmy ", ""), ours, theirs))
        d.text((x0, y), "%s  (%s.py), 4x and 1x; its base, %s, at 2x" % (name, mod.__name__, base_name), fill=INK,
               font=FS)
        y += 18
        s4 = row_strip(ours, 4, 6)
        sheet.alpha_composite(s4, (x0, y))
        for i, lab in enumerate(LABELS):
            d.text((x0 + i * 102 + 2, y + 98), lab, fill=DIM, font=FS)
        bx = x0 + s4.width + 24
        s2 = row_strip(theirs, 2, 4)
        sheet.alpha_composite(s2, (bx, y))
        sheet.alpha_composite(row_strip(ours, 1, 4), (bx, y + 58))
        d.text((bx + 8 * 28 + 6, y + 62), "1x", fill=DIM, font=FS)
        for i, line in enumerate(wrap(FULL_NOTES[name], 64)):
            d.text((bx, y + 120 + i * 16), line, fill=DIM, font=FS)
        y += 96 + 22 + 16 * len(wrap(FULL_NOTES[name], 64)) + 10

    chars = [(npc_sprigg, npc_sprigg.build())] + [(m, m.build()) for _, m, _, _, _ in ROWS]
    sc = grass_all_ways(chars)
    d.text((x0, y), "Beside Elder Sprigg (left, approved) on the game's grass: man, woman, boy, girl, thorny, "
                    "facing down, up, right and left. 1x, and 3x (about the phone's 2.6x)", fill=INK, font=FS)
    y += 20
    sheet.alpha_composite(sc, (x0, y))
    sheet.alpha_composite(sc.resize((sc.width * 3, sc.height * 3), Image.NEAREST), (x0 + sc.width + 24, y))
    y += sc.height * 3 + 22

    mf = mono()
    d.text((x0, y), "measure.py's numbers (a check, not a score), all 8 frames", fill=INK, font=FS)
    lines = table_full(pairs)
    for i, line in enumerate(lines):
        d.text((x0, y + 20 + i * 15), line, fill=INK, font=mf)
    y += 20 + len(lines) * 15 + 12

    sheet = sheet.crop((0, 0, W, min(H, y)))
    os.makedirs(os.path.dirname(OUT_FULL), exist_ok=True)
    sheet.save(OUT_FULL)
    print("wrote", OUT_FULL)


if __name__ == "__main__":
    if sys.argv[1:2] == ["front"]:
        main_front()
    else:
        main_full()
