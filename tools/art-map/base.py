"""Read a Shining Force II map sprite (the reskin's base body) as keyed text grids, for study and for
the provenance record. It reads the local reference PNG at run time; no SEGA pixels are stored here.

    python3 -I base.py karna 0            # the class row's 6 drawn frames (4 and 5 are mirrors of 2, 3)
    python3 -I base.py karna 0 6 7        # chosen frames

Keys are the SF2 map palette's 15 shared colours (see the grammar doc, rule 3).
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

REF = os.path.join(HERE, "..", "..", "..", "art-reference", "sf2", "map-sprites")
SF2_KEYS = {
    (0, 0, 0): "#", (0, 0x24, 0x80): "B", (0x48, 0x6C, 0xC8): "b", (0, 0x6C, 0x20): "G",
    (0, 0xB4, 0x40): "g", (0xD8, 0x24, 0x38): "R", (0xF8, 0x48, 0x98): "P", (0x48, 0x24, 0x08): "N",
    (0x90, 0x48, 0x10): "n", (0xF8, 0x90, 0x58): "o", (0xF8, 0xD8, 0xB8): "s", (0xF8, 0xD8, 0x58): "Y",
    (0x48, 0x48, 0x48): "D", (0x90, 0x90, 0x90): "d", (0xFF, 0xFF, 0xFF): "W", (255, 0, 255): ".",
}


def _fallback_keys(im):
    """Sheets ripped with their own palette (the town folk): any colour outside the shared 15 gets a digit,
    0 the darkest, by luminance, so its frames still read as shapes and tones."""
    cols = sorted({c for c in im.getdata() if c not in SF2_KEYS},
                  key=lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2])
    return {c: "0123456789abcdefghijklmnopqrstuvwxyz"[i] for i, c in enumerate(cols[:36])}


def base_frame(name, row, f):
    im = Image.open(os.path.join(REF, name + ".png")).convert("RGB")
    px = im.load()
    keys = dict(SF2_KEYS)
    keys.update(_fallback_keys(im))
    return ["".join(keys.get(px[f * 24 + x, row * 24 + y], "?") for x in range(24)) for y in range(24)]


def base_image(name, row, f):
    """The base frame as an RGBA image (magenta keyed out), for side-by-side presentation only."""
    im = Image.open(os.path.join(REF, name + ".png")).convert("RGBA").crop((f * 24, row * 24, f * 24 + 24, row * 24 + 24))
    px = im.load()
    for y in range(24):
        for x in range(24):
            if px[x, y][:3] == (255, 0, 255):
                px[x, y] = (0, 0, 0, 0)
    return im


if __name__ == "__main__":
    name, row = sys.argv[1], int(sys.argv[2])
    fs = [int(a) for a in sys.argv[3:]] or [0, 1, 2, 3, 6, 7]
    print(G.ascii_side([base_frame(name, row, f) for f in fs], ["%s r%d f%d" % (name, row, f) for f in fs]))
