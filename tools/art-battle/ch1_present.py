"""Review sheets for Q-30, Chapter 1's monsters as 96x96 attack-scene sprites drawn to the user's own designs: the
SF2 enemy's battle frames the pose and proportions came from (SEGA, reference only), our idle and attack at 3x and
1x, the user's front and three-quarter views, and measure.py's table and base overlap.

    python3 -I ch1_present.py lemure     ->  ishetar/.snaps/art/battle/ch1-lemure-battle.png
    python3 -I ch1_present.py lemure-B   ->  ishetar/.snaps/art/battle/ch1-lemure-battle-B.png (the passes compared)
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import bgrid as B  # noqa: E402
import measure as M  # noqa: E402
import sheets as S  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(GAME, ".."))
SHEETS = os.path.join(GAME, ".snaps", "art", "battle")
ORIG = os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets", "Monster Sprites")
BG, INK, DIM = (88, 94, 104, 255), (236, 236, 228, 255), (170, 176, 186, 255)

# id -> (module, the user's sprite name, a palette variant in the module or None, the base's name)
CHARS = {
    "lemure": ("ch1_lemure", "Lemure", None, "the mud man (enemies/mud-man.png)"),
    "imp": ("ch1_imp", "Imp", None, "the demon (enemies/demon.png)"),
    "spined-devil": ("ch1_spined_devil", "Spined Devil", None, "the gargoyle (enemies/gargoyle.png)"),
    "ogre-club": ("ch1_ogre_club", "Ogre Club", None, "the cyclops (enemies/cyclops.png)"),
    "ogre-crossbow": ("ch1_ogre_crossbow", "Ogre Crossbow", None, "the cyclops (enemies/cyclops.png)"),
    "ogre-mage": ("ch1_ogre_mage", "Ogre Mage", None, "the cyclops (enemies/cyclops.png)"),
    "divine-wisp": ("ch1_divine_wisp", "Divine Wisp", None, "the dark smoke (enemies/dark-smoke.png)"),
    "dark-wisp": ("ch1_divine_wisp", "Divine Wisp Dark", "PAL_DARK", "the dark smoke (enemies/dark-smoke.png)"),
    "death-dog": ("ch1_death_dog", "Death Dog", None, "the hell hound (enemies/hell-hound.png)"),
    "hell-hound": ("ch1_hell_hound", "Hell Hound", None, "the hell hound (enemies/hell-hound.png)"),
    "vessan": ("ch1_vessan", "Vessan", None, "the necromancer (enemies/necromancer.png)"),
}


def font(n):
    try:
        return ImageFont.load_default(size=n)
    except TypeError:
        return ImageFont.load_default()


def mono():
    for p in ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, 12)
    return font(13)


def on(im, k):
    bg = Image.new("RGBA", im.size, BG)
    bg.alpha_composite(im)
    return bg.resize((im.width * k, im.height * k), Image.NEAREST)


def build_sheet(cid):
    modname, orig, palname, base_name = CHARS[cid]
    mod = importlib.import_module(modname)
    pal = getattr(mod, palname) if palname else mod.PAL
    fr = mod.frames()
    ours = {k: B.to_image(g, pal) for k, g in fr.items()}
    F, FS, MF = font(18), font(13), mono()
    W = 1700
    im = Image.new("RGBA", (W, 2000), BG)
    d = ImageDraw.Draw(im)
    y = 14
    d.text((16, y), "%s attack-scene sprite, Q-30 (96x96, facing right as SF2's enemies; the export mirrors it), drawn "
                    "to the user's own sprite. Base: Shining Force II %s (pose and proportion only)" % (orig, base_name),
           font=F, fill=INK)
    y += 30
    d.text((16, y), "Ours, 3x: " + ", ".join(ours), font=FS, fill=INK)
    d.text((16 + len(ours) * 300 + 20, y), "1x", font=FS, fill=INK)
    y += 18
    x = 16
    for k, o in ours.items():
        im.alpha_composite(on(o, 3), (x, y))
        x += 300
    x += 20
    for k, o in ours.items():
        im.alpha_composite(on(o, 1), (x, y))
        x += 104
    y += 300
    d.text((16, y), "Base: SF2 %s, battle frames %s (SEGA, reference only, never shipped): 3x" % (
        base_name, ", ".join("%s %d" % (k, v[1]) for k, v in mod.BASE_FRAMES.items())), font=FS, fill=INK)
    y += 18
    x = 16
    hmax = 0
    for k, (sheet, i) in mod.BASE_FRAMES.items():
        b = S.sprite_image(sheet, i)
        im.alpha_composite(on(b, 3), (x, y))
        x += b.width * 3 + 20
        hmax = max(hmax, b.height * 3)
    y += hmax + 20
    d.text((16, y), "The user's own sprite (Art Assets/Monster Sprites/%s *.png): South, East, North, West" % orig,
           font=FS, fill=INK)
    y += 18
    x = 16
    for dname in ("South", "East", "North", "West"):
        v = Image.open(os.path.join(ORIG, "%s %s.png" % (orig, dname))).convert("RGBA")
        v = v.crop(v.getbbox())
        v = v.resize((max(1, round(v.width * 260 / v.height)), 260), Image.LANCZOS)
        bg = Image.new("RGBA", v.size, (200, 200, 200, 255))
        bg.alpha_composite(v)
        im.alpha_composite(bg, (x, y))
        x += v.width + 10
    y += 276
    lines = M.report(modname)
    for line in lines:
        d.text((16, y), line, font=MF, fill=INK)
        y += 15
    im = im.crop((0, 0, W, y + 16))
    os.makedirs(SHEETS, exist_ok=True)
    out = os.path.join(SHEETS, "ch1-%s-battle.png" % cid)
    im.save(out)
    return out, lines


# id-tag -> the passes compared on one sheet, oldest first: (label, module)
PASSES = {
    "lemure-B": [("pass 1 (on the mud man's golem body; the user: it lost the hands)", "ch1_lemure_pass1"),
                 ("pass B (the user's own design leads; the mud man gives only the scale and the stance)",
                  "ch1_lemure")],
}


def build_passes(tag):
    """The passes of one monster side by side (3x and 1x), the SF2 base's frames and the user's four views, and
    measure.py's table for the newest pass."""
    cid = tag.split("-")[0]
    _, orig, _, base_name = CHARS[cid]
    F, FS, MF = font(18), font(13), mono()
    W = 1700
    im = Image.new("RGBA", (W, 2400), BG)
    d = ImageDraw.Draw(im)
    y = 14
    d.text((16, y), "%s attack-scene sprite, Q-30: the passes compared (96x96, facing right as SF2's enemies; the "
                    "export mirrors it)" % orig, font=F, fill=INK)
    y += 30
    for label, modname in PASSES[tag]:
        mod = importlib.import_module(modname)
        ours = {k: B.to_image(g, mod.PAL) for k, g in mod.frames().items()}
        d.text((16, y), "%s: %s, 3x and 1x  [%s.py]" % (label, ", ".join(ours), modname), font=FS, fill=INK)
        y += 18
        x = 16
        for o in ours.values():
            im.alpha_composite(on(o, 3), (x, y))
            x += 300
        x += 20
        for o in ours.values():
            im.alpha_composite(on(o, 1), (x, y))
            x += 104
        y += 300
    d.text((16, y), "The user's own sprite (Art Assets/Monster Sprites/%s *.png): South, East, North, West" % orig,
           font=FS, fill=INK)
    y += 18
    x = 16
    for dname in ("South", "East", "North", "West"):
        v = Image.open(os.path.join(ORIG, "%s %s.png" % (orig, dname))).convert("RGBA")
        v = v.crop(v.getbbox())
        v = v.resize((max(1, round(v.width * 260 / v.height)), 260), Image.LANCZOS)
        bg = Image.new("RGBA", v.size, (200, 200, 200, 255))
        bg.alpha_composite(v)
        im.alpha_composite(bg, (x, y))
        x += v.width + 10
    y += 276
    mod = importlib.import_module(PASSES[tag][-1][1])
    d.text((16, y), "Base: SF2 %s, battle frames %s (SEGA, reference only, never shipped; scale and stance only): "
                    "2x" % (base_name, ", ".join("%s %d" % (k, v[1]) for k, v in mod.BASE_FRAMES.items())),
           font=FS, fill=INK)
    y += 18
    x = 16
    hmax = 0
    for k, (sheet, i) in mod.BASE_FRAMES.items():
        b = S.sprite_image(sheet, i)
        im.alpha_composite(on(b, 2), (x, y))
        x += b.width * 2 + 20
        hmax = max(hmax, b.height * 2)
    y += hmax + 20
    lines = M.report(PASSES[tag][-1][1])
    for line in lines:
        d.text((16, y), line, font=MF, fill=INK)
        y += 15
    im = im.crop((0, 0, W, y + 16))
    os.makedirs(SHEETS, exist_ok=True)
    out = os.path.join(SHEETS, "ch1-%s-battle-%s.png" % (cid, tag.split("-", 1)[1]))
    im.save(out)
    return out, lines


if __name__ == "__main__":
    for cid in sys.argv[1:]:
        out, lines = build_passes(cid) if cid in PASSES else build_sheet(cid)
        print("wrote", out)
        print("\n".join(lines))
