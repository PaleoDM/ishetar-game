"""A stand-in for the game's dialogue box, for review sheets: the real layout from src/ui/dialogue.ts,
the window frame and banded fill from src/art/uiArt.ts and src/ui/window.ts, the colours from
src/art/palette.ts, and the 6x8 font parsed from src/art/font.ts. Read at run time; the engine is
not touched.

Layout (native 256x224): the box is a window at (4, 168), 248 x 52. The portrait frame stands on the
box's top-left corner, at box-local (6, -70): an ink rectangle 52x68, a light bevel, a mid line, then
the 48x64 portrait at box-local (8, -68). Name in gold at (8, 7), the text at (8, 19), lines 10 px apart.
"""
import os
import re

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "src")
SW, SH = 256, 224

C = {"winInk": 0x080820, "winHi": 0xF0F0F8, "winLt": 0xB8B8D8, "winMid": 0x7070A0, "winDeep": 0x101848,
     "win0": 0x283C98, "win1": 0x22348A, "win2": 0x1C2C7C, "win3": 0x18266E, "win4": 0x142060, "win5": 0x101A52,
     "white": 0xF8F8F8, "gold": 0xF8D860}


def rgb(v):
    return ((v >> 16) & 255, (v >> 8) & 255, v & 255)


def _font():
    text = open(os.path.join(SRC, "art", "font.ts")).read()
    body = text[text.index("const G"):text.index("};")]
    glyphs = {}
    for m in re.finditer(r"^\s*(?:'((?:\\\\|\\'|[^'])+)'|\"(.)\"|(\w)):\s*'([.# ]*)',", body, re.M):
        k = m.group(1) or m.group(2) or m.group(3)
        k = k.replace("\\\\", "\\").replace("\\'", "'")
        glyphs[k] = [r for r in m.group(4).split(" ") if r]
    glyphs[" "] = []
    return glyphs


FONT = _font()


def text(im, x, y, s, colour, shadow=True):
    px = im.load()
    for i, ch in enumerate(s):
        g = FONT.get(ch, FONT.get("?"))
        for gy, row in enumerate(g):
            for gx, c in enumerate(row):
                if c != "#":
                    continue
                X, Y = x + i * 6 + gx, y + gy
                if shadow and 0 <= X + 1 < im.width and 0 <= Y + 1 < im.height:
                    px[X + 1, Y + 1] = rgb(C["winInk"])
        for gy, row in enumerate(g):
            for gx, c in enumerate(row):
                X, Y = x + i * 6 + gx, y + gy
                if c == "#" and 0 <= X < im.width and 0 <= Y < im.height:
                    px[X, Y] = rgb(colour)


def window(im, x0, y0, w, h):
    """The 24x24 nine-slice frame's rings (rounded corner, light bevel top-left, darker bottom-right,
    a deep inner line), then the banded fill with a checker at each seam."""
    px = im.load()
    inner_h = h - 8
    bands = [C["win%d" % i] for i in range(6)]
    n = max(2, min(6, round(inner_h / 7)))
    use = [bands[round(i * 5 / max(1, n - 1))] for i in range(n)]
    for y in range(h):
        for x in range(w):
            cx, cy = min(x, w - 1 - x), min(y, h - 1 - y)
            if cx + cy < 2:
                continue
            if cx + cy == 2 and cx < 2 and cy < 2:
                c = C["winInk"]
            else:
                ring = min(cx, cy)
                top_left = (y < h / 2) if ring == cy else (x < w / 2)
                if ring == 0:
                    c = C["winInk"]
                elif ring == 1:
                    c = C["winHi"] if top_left else C["winLt"]
                elif ring == 2:
                    c = C["winLt"] if top_left else C["winMid"]
                elif ring == 3:
                    c = C["winDeep"]
                else:
                    iy = y - 4
                    v = (iy + 0.5) / inner_h * n
                    i = min(n - 1, int(v))
                    f = v - i
                    seam = i < n - 1 and f > 1 - 1.5 / (inner_h / n) and (x + y) % 2 == 0
                    c = use[i + 1] if seam else use[i]
            px[x0 + x, y0 + y] = rgb(c)


def field(seed_colour=(56, 120, 56)):
    """A plain grass field to stand the box on (not a game map)."""
    im = Image.new("RGB", (SW, SH), seed_colour)
    px = im.load()
    for y in range(SH):
        for x in range(SW):
            if (x * 7 + y * 13) % 23 == 0 or ((x // 3) * 5 + (y // 2) * 3) % 41 == 0:
                px[x, y] = (40, 96, 44)
            elif (x * 11 + y * 5) % 37 == 0:
                px[x, y] = (88, 152, 72)
    return im


def dialogue(portrait, name, lines, bg=None):
    """The native 256x224 screen with the dialogue box and the portrait standing on its corner."""
    im = bg.copy() if bg is not None else field()
    bx, by, bw, bh = 4, SH - 52 - 4, SW - 8, 52
    window(im, bx, by, bw, bh)
    fx, fy = bx + 6, by - 70
    for inset, col, ww, hh in ((0, "winInk", 52, 68), (1, "winLt", 50, 66), (2, "winMid", 49, 65), (2, "winDeep", 48, 64)):
        for y in range(hh):
            for x in range(ww):
                im.putpixel((fx + inset + x, fy + inset + y), rgb(C[col]))
    im.paste(portrait.convert("RGB"), (fx + 2, fy + 2))
    text(im, bx + 8, by + 7, name, C["gold"])
    for i, ln in enumerate(lines[:3]):
        text(im, bx + 8, by + 19 + 10 * i, ln, C["white"])
    # the blinking "more" arrow
    ax, ay = bx + bw - 13, by + bh - 11
    for (x, y, w) in ((0, 0, 5), (1, 1, 3), (2, 2, 1)):
        for i in range(w):
            im.putpixel((ax + x + i, ay + y), rgb(C["gold"]))
    return im
