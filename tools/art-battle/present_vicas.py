"""Review sheet for Vicas's attack-scene sprite, pass 3 (on Zynk): his idle and attack exactly as the game draws them
(the exported frames, facing right), beside Zynk's two base frames mirrored to face right (SEGA, reference only) and
Lyra's approved battle sprite for the view, at 3x and 1x.

    python3 -I present_vicas.py    ->  ishetar/.snaps/art/battle/vicas-battle-pass3.png
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import sheets as S  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(GAME, ".snaps", "art", "battle", "vicas-battle-pass3.png")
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


def font(n):
    try:
        return ImageFont.load_default(size=n)
    except TypeError:
        return ImageFont.load_default()


def on(im, k):
    bg = Image.new("RGBA", im.size, BG)
    bg.alpha_composite(im)
    return bg.resize((im.width * k, im.height * k), Image.NEAREST)


def exported(name, frame):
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


def cell(im):
    """A sprite bottom-centred in a 96x96 cell (the SF2 frames are ripped to their own boxes)."""
    c = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    c.alpha_composite(im, ((96 - im.width) // 2, 92 - im.height))
    return c


def main():
    F, FS = font(18), font(13)
    rows_ = [
        ("Vicas, pass 3, as the game draws him (exported, facing right): idle, attack. The punch is his RIGHT hand",
         [exported("vicas-battle", "idle0"), exported("vicas-battle", "attack0")]),
        ("The base: SF2's Zynk, idle (sprite 0) and punch (sprite 4), mirrored to face right (SEGA, reference only)",
         [cell(S.sprite_image("zynk", 0).transpose(Image.FLIP_LEFT_RIGHT)),
          cell(S.sprite_image("zynk", 4).transpose(Image.FLIP_LEFT_RIGHT))]),
        ("Lyra (approved), as the game draws her: idle, attack (for the view)",
         [exported("lyra-battle", "idle0"), exported("lyra-battle", "attack0")]),
    ]
    W = 16 + 2 * 300 + 24 + 2 * 100 + 16
    im = Image.new("RGBA", (W, 60 + len(rows_) * 330), BG)
    d = ImageDraw.Draw(im)
    d.text((16, 14), "Vicas attack-scene sprite, pass 3: on Zynk, turned toward us; 3x, and 1x on the right", font=F, fill=INK)
    y = 44
    for lab, ims in rows_:
        d.text((16, y), lab, font=FS, fill=INK)
        for i, s in enumerate(ims):
            im.alpha_composite(on(s, 3), (16 + i * 300, y + 20))
            im.alpha_composite(on(s, 1), (16 + 2 * 300 + 24 + i * 100, y + 20 + 96))
        y += 330
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    im.save(OUT)
    print("wrote", OUT, im.size)


if __name__ == "__main__":
    main()
