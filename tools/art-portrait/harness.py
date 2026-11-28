"""The shared run harness for the hand-built Chapter 1 portraits (meris.py and the rest).

Each character module defines NAME, KEY, BASE_SHEET, BASE_MIRROR, REFS, LINES, PAL, BACKDROP, DITHER and
compose(expr), then calls bind(globals()) for frames(), images() and main(), and cli(globals()) under
__main__. Nothing here draws: it only resolves the hand-placed dither keys, fills the backdrop and writes
the strip, as lyra.py does inline.
"""
import os
import sys

import pgrid as P

EXPRS = ["neutral", "talking", "closed"]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ISH = os.path.join(ROOT, "ishetar")
ARCHIVE = os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets")
MAP_OUT = os.path.join(ISH, "tools", "art-map", "out")


def bind(g):
    def frames():
        return {e: P.dither(P.fill_bg(g["compose"](e), g["BACKDROP"]), g.get("DITHER", {})) for e in EXPRS}

    def images():
        return {e: P.to_image(r, g["PAL"]) for e, r in frames().items()}

    def main():
        from PIL import Image
        os.makedirs(OUT, exist_ok=True)
        ims = images()
        strip = Image.new("RGB", (48 * 3, 64))
        for i, e in enumerate(EXPRS):
            strip.paste(ims[e], (48 * i, 0))
        strip.save(os.path.join(OUT, "%s-portrait.png" % g["KEY"]))
        fr = frames()
        print("colours used:", len({c for f in fr.values() for r in f for c in r}))
        print("talking changes %d px, eyes closed %d px" % (P.diff_count(fr["neutral"], fr["talking"]),
                                                             P.diff_count(fr["neutral"], fr["closed"])))

    return frames, images, main


def cli(g):
    if len(sys.argv) > 1:
        print(P.ruled(g["frames"]()[sys.argv[1]], sys.argv[1]))
    else:
        g["main"]()
