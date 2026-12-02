"""Review sheet for the training dummies' attack-scene sprite, pass 1: the front-facing design only (training_dummy.py;
D-059). Beside ours: an approved hero's battle sprite (Lyra) and an approved ogre's (the club ogre), the approved map
sprite the design follows, and the two SF2 battle sprites that give the scale and the stance (the Death Archer and the
Zombie, SEGA, reference only); then measure.py's table.

    python3 -I present_dummy.py         ->  ishetar/.snaps/art/battle/training-dummy-front-battle-pass1.png
    python3 -I present_dummy.py poses   ->  ishetar/.snaps/art/battle/training-dummy-battle-pass2.png: each prop's
                                            exported idle and attack at 3x and 1x beside the club ogre's
    python3 -I present_dummy.py sword   ->  ishetar/.snaps/art/battle/training-dummy-sword-battle-swing.png: the
                                            sword's idle, wind-up and slash beside Bowie's sword row, as the game draws them
"""
import contextlib
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import bgrid as B  # noqa: E402
import sheets as S  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(GAME, ".snaps", "art", "battle", "training-dummy-front-battle-pass1.png")
SPRITES = os.path.join(GAME, "content", "ishetar", "art", "sprites")
BG, INK, DIM = (88, 94, 104, 255), (236, 236, 228, 255), (170, 176, 186, 255)


def art_reference():
    """art-reference/ sits beside the game folder; a worktree outside Dropbox uses the main checkout's."""
    here = os.path.join(GAME, "..", "art-reference")
    if os.path.isdir(here):
        return os.path.abspath(here)
    common = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=HERE,
                            capture_output=True, text=True).stdout.strip()
    return os.path.join(os.path.dirname(os.path.dirname(common)), "art-reference")


S.REF = os.path.join(art_reference(), "sf2", "full")
import measure as M  # noqa: E402
import training_dummy as T  # noqa: E402


def font(n):
    from PIL import ImageFont
    try:
        return ImageFont.load_default(size=n)
    except TypeError:
        return ImageFont.load_default()


def mono():
    from PIL import ImageFont
    for p in ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, 12)
    return font(13)


def on(im, k):
    bg = Image.new("RGBA", im.size, BG)
    bg.alpha_composite(im)
    return bg.resize((im.width * k, im.height * k), Image.NEAREST)


def exported(name, frame):
    """An exported sprite's frame as an image (content/ishetar/art/sprites/<name>.json)."""
    d = json.load(open(os.path.join(SPRITES, name + ".json")))
    pal = {k: int(v[1:], 16) for k, v in d["palette"].items()}
    rows = d["frames"][frame]
    im = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0))
    px = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != ".":
                px[x, y] = tuple((pal[c] >> s) & 255 for s in (16, 8, 0)) + (255,)
    return im


def main():
    fr = T.frames()
    ours = {k: B.to_image(g, T.PAL) for k, g in fr.items()}
    F, FS, MF = font(18), font(13), mono()
    W = 1700
    im = Image.new("RGBA", (W, 2200), BG)
    d = ImageDraw.Draw(im)
    y = 14
    d.text((16, y), "Training dummy attack-scene sprite, pass 1: the front-facing design only (D-059). 96x96, one standing "
                    "frame per prop; no attack or rigged frames yet", font=F, fill=INK)
    y += 26
    d.text((16, y), "The approved map sprite's design and its 14 colours, unchanged: a burlap sack head tied at the neck (no face), "
                    "a straw trunk bound at the waist, a wooden crossbar with straw hands, skinny wooden legs.", font=FS, fill=DIM)
    y += 24
    d.text((16, y), "Ours at 3x: " + ", ".join("%s (%s)" % (T.ART_ID[k], {"bare": "the shared body, not used in the game",
                                                                          "sword": "Sword Slash", "bow": "Bow Shot",
                                                                          "hat": "the Ogre Shaman's spells"}[k])
                                             for k in T.KINDS), font=FS, fill=INK)
    y += 18
    x = 16
    for k in T.KINDS:
        im.alpha_composite(on(ours[k], 3), (x, y))
        x += 296
    x += 8
    for k in T.KINDS:
        im.alpha_composite(on(ours[k], 1), (x, y + 96))
        x += 100
    d.text((x - 400, y + 76), "1x", font=FS, fill=INK)
    y += 288 + 20

    # beside the approved art, at the same scale, feet on one line
    lyra = exported("lyra-battle", "idle0")
    ogre = exported("ogre-battle", "idle0")
    mapd = json.load(open(os.path.join(SPRITES, "training-dummy-sword-map.json")))
    mpal = {k: int(v[1:], 16) for k, v in mapd["palette"].items()}
    lineup = [("the club ogre (approved)", ogre)] + [(T.ART_ID[k], ours[k]) for k in ("sword", "bow", "hat")] + \
             [("Lyra (approved)", lyra)]
    d.text((16, y), "Beside the approved battle sprites, as exported, feet on one line: 2x, and 1x. In the attack scene the "
                    "dummies will face the heroes, as the ogre does", font=FS, fill=INK)
    y += 18
    row = Image.new("RGBA", (96 * len(lineup), 96), (0, 0, 0, 0))
    for i, (_, s) in enumerate(lineup):
        row.alpha_composite(s, (i * 96, 0))
    im.alpha_composite(on(row, 2), (16, y))
    for i, (lab, _) in enumerate(lineup):
        d.text((16 + i * 192 + 4, y + 194), lab, font=FS, fill=DIM)
    im.alpha_composite(on(row, 1), (16 + row.width * 2 + 24, y + 96))
    y += 192 + 30

    d.text((16, y), "The design they follow: the approved map sprites, down A, 4x", font=FS, fill=INK)
    d.text((640, y), "Scale and stance only (SEGA, not a base, not shipped): SF2's Death Archer and Zombie, battle frame 0, 2x",
           font=FS, fill=INK)
    y += 18
    mx = 16
    for k in ("sword", "bow", "hat"):
        md = json.load(open(os.path.join(SPRITES, "training-dummy-%s-map.json" % k)))
        rows = md["frames"]["down0"]
        mi = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
        px = mi.load()
        for yy, r in enumerate(rows):
            for xx, c in enumerate(r):
                if c != ".":
                    px[xx, yy] = tuple((mpal[c] >> s) & 255 for s in (16, 8, 0)) + (255,)
        im.alpha_composite(on(mi, 4), (mx, y))
        mx += 110
    bx = 640
    hmax = 0
    for name in ("death-archer", "zombie"):
        b = S.sprite_image("../enemies/" + name, 0)
        im.alpha_composite(on(b, 2), (bx, y))
        im.alpha_composite(on(b, 1), (bx + b.width * 2 + 8, y + b.height))
        bx += b.width * 3 + 40
        hmax = max(hmax, b.height * 2)
    y += max(hmax, 96) + 24

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        lines = M.report("training_dummy")
    # the arms' reference too: the same overlap against the Zombie's battle frame 0
    zb = M.masks_of(M.T.grid("../enemies/zombie", 0))
    extra = ["  %-7s vs zombie 0    silhouette %.2f  ink %.2f" % ((k,) + M.iou_pair(M.masks_of(M.crop(M.grid_of(g, T.PAL))), zb))
             for k, g in fr.items()]
    lines = lines + extra
    d.text((16, y), "measure.py's numbers (a check, not a score; the ranges are SF2's battle sprites)", font=FS, fill=INK)
    y += 20
    for line in lines:
        d.text((16, y), line, font=MF, fill=INK)
        y += 15
    im = im.crop((0, 0, W, y + 16))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    im.save(OUT)
    print("wrote", OUT, im.size)
    return lines


def main_poses():
    """Pass 2: the exported idle (the approved front) and attack of each prop, beside the club ogre's, as the game
    will draw them (the exported frames, already mirrored to the monsters' facing)."""
    F, FS = font(18), font(13)
    rows_ = [("the club ogre (approved)", "ogre-battle")] + [(T.ART_ID[k], "%s-battle" % T.ART_ID[k]) for k in T.EXPORTED]
    W = 16 + 2 * 300 + 30 + 2 * 100 + 16
    im = Image.new("RGBA", (W, 60 + len(rows_) * 318), BG)
    d = ImageDraw.Draw(im)
    d.text((16, 14), "Training dummy attack-scene sprites: idle (the approved front) and attack, 3x and 1x, as exported", font=F, fill=INK)
    d.text((16, 38), "Facing the heroes as the game draws monsters. The attack pose also serves for cast.", font=FS, fill=DIM)
    y = 64
    for lab, name in rows_:
        d.text((16, y), lab + ": idle, attack", font=FS, fill=INK)
        x = 16
        for fr in ("idle0", "attack0"):
            s_ = exported(name, fr)
            im.alpha_composite(on(s_, 3), (x, y + 18))
            im.alpha_composite(on(s_, 1), (16 + 2 * 300 + 30 + (0 if fr == "idle0" else 100), y + 18 + 96))
            x += 300
        y += 318
    os.makedirs(os.path.dirname(OUT_POSES), exist_ok=True)
    im.save(OUT_POSES)
    print("wrote", OUT_POSES, im.size)
    return []


OUT_POSES = os.path.join(GAME, ".snaps", "art", "battle", "training-dummy-battle-pass2.png")
OUT_SWORD = os.path.join(GAME, ".snaps", "art", "battle", "training-dummy-sword-battle-swing.png")


def main_sword():
    """The sword dummy's swing (pass 3): its idle, wind-up and slash as the game draws them (the exported frames, facing
    left: the heroes are on the left), beside Bowie's sword row (SEGA, reference only; he faces left too, so his swing
    reads the same way)."""
    F, FS = font(18), font(13)
    ours = [("idle", exported("training-dummy-sword-battle", "idle0")),
            ("attack0: the wind-up", exported("training-dummy-sword-battle", "attack0")),
            ("attack1, attack2: the slash", exported("training-dummy-sword-battle", "attack1"))]
    bowie = [("Bowie idle (5)", S.sprite_image("bowie", 5)), ("Bowie wind-up (8)", S.sprite_image("bowie", 8)),
             ("Bowie slash (9)", S.sprite_image("bowie", 9))]
    W = 16 + 3 * 300 + 16
    im = Image.new("RGBA", (W, 80 + 2 * 400), BG)
    d = ImageDraw.Draw(im)
    d.text((16, 14), "Training dummy, sword: the swing on Bowie's pattern, as the game draws it (heroes on the left)",
           font=F, fill=INK)
    d.text((16, 38), "Up and back, then down and forward at the heroes, ending low in front. 3x, and 1x below each", font=FS, fill=DIM)
    y = 64
    for row in (ours, bowie):
        for i, (lab, s_) in enumerate(row):
            c = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
            c.alpha_composite(s_, ((96 - s_.width) // 2, 92 - s_.height))
            d.text((16 + i * 300, y), lab, font=FS, fill=INK)
            im.alpha_composite(on(c, 3), (16 + i * 300, y + 18))
            im.alpha_composite(on(c, 1), (16 + i * 300, y + 18 + 288 + 8))
        y += 400
    os.makedirs(os.path.dirname(OUT_SWORD), exist_ok=True)
    im.save(OUT_SWORD)
    print("wrote", OUT_SWORD, im.size)
    return []


if __name__ == "__main__":
    for line in {"poses": main_poses, "sword": main_sword}.get((sys.argv[1:] or [""])[0], main)():
        print(line)
