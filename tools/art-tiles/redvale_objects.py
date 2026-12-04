"""Chapter 2's two village map objects, pass 1 (DRAFT, not wired into the game).

    python3 -I redvale_objects.py    # writes drafts/redvale/objects/pinto-wagon.json and melora-statue.json, and
                                     # .snaps/art/map/chapter-2-objects-pass1.png

1. Pinto Gambino's wagon (D-306): his supply wagon, to stand beside him on the field maps (Ishetar's square, then the
   vegepygmy village). Two squares wide and 32 px tall (48x32), seen from the side, its front (the shafts) to the west:
   two iron-shod wheels (the back one larger), a planked bed, a canvas bonnet on four hoops with its side rolled up to
   show the stock (sacks, a crate, a red bedroll, a kettle), a lantern hung at the front, the shafts propped on the
   ground. Drawn in Pinto's own palette (npc_pinto.py: his coat browns, his hat's mustard, his cream, his red, his iron)
   plus two canvas shades, with the sprites' 1 px ink outline and an ink ground shadow, so the two read as a pair.
   It sits as the boat and the cave mouth do (objects.py): anchored bottom-centre on a 72 px sheet with the first cell
   clear, an entity at (x, y) covering x and x+1; the bonnet rises 8 px into the row above.
2. The Wildmother Melora's statue (D-316): the vegepygmy village's save shrine, the same kind of object as Pelor's
   (content/ishetar/art/sprites/pelor-statue-object.json, read only): one 24x24 cell, front view, ink outline. An old
   wooden figure of the goddess, calm, eyes closed, a crown of branches like antlers with leaves, her open hands at
   her sides (nothing held: no relic), a vine climbing her robe, the robe's hem turning to roots that grip a rough
   stone plinth, moss on the stone, toadstools at its foot in the village's cap colours. No text. In the vale's
   palette (redvale.VPAL: Chapter 1's wood, stone and greens, the village's mushroom reds).

Nothing here writes content/ or src/. Pinto's sprite (tools/art-map/npc_pinto.py) and Pelor's statue are read for the
sheet only.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "art-map"))
from kit import N, T, to_image  # noqa: E402
import objects as ob  # noqa: E402
import redvale as rv  # noqa: E402
import mock  # noqa: E402

OUT_DIR = os.path.join(rv.DRAFTS, "objects")
OUT_PNG = os.path.join(rv.ROOT, ".snaps", "art", "map", "chapter-2-objects-pass1.png")
PELOR = os.path.join(rv.ROOT, "content", "ishetar", "art", "sprites", "pelor-statue-object.json")

# ================================================================ 1. Pinto's wagon
# Pinto's palette (npc_pinto.PAL), less his skin and the box's glow, plus the canvas's two shades.
WPAL = {
    "#": 0x000000,
    "K": 0x4A2E1C,  # his coat's shade: the wagon's dark wood, the seams, the inside
    "C": 0x9C6438,  # his coat: the wagon's wood, the spokes
    "Y": 0xD8A840,  # his hat's mustard: the wood's lit edges, the lantern's flame
    "W": 0xF8F0D8,  # his cream: the canvas, lit
    "c": 0xD4C29C,  # canvas (new)
    "k": 0xA08A68,  # canvas, shaded (new)
    "R": 0xB03830,  # his red: the bedroll
    "I": 0xA0A8B4,  # his iron, lit: the tyres, the hubs, the kettle
    "i": 0x585E6C,  # iron, shaded
}
WW, WH = 48, 32
GROUND = 29                     # the wheels' lowest row; the ink shadow lies on rows 29-31
BONNET = {3: (13, 35), 4: (10, 38), 5: (8, 40), 6: (7, 41), 7: (7, 41), 8: (7, 41), 9: (8, 40), 10: (8, 40),
          11: (8, 40), 12: (9, 39), 13: (9, 39), 14: (9, 39), 15: (9, 39), 16: (9, 39)}
HOOPS = (14, 21, 28, 34)
OPEN = (15, 33, 11, 16)         # the rolled-up side: x0, x1, first row below the roll, last row
WHEELS = ((13.0, 24.5, 5.0), (34.0, 23.5, 6.0))  # (cx, cy, r): the front wheel and the larger back one


def wheel(c, cx, cy, r):
    """An iron-shod wheel: tyre (I lit to the upper left, i shaded), felloe (C lit, K shaded), eight spokes (C) on the
    dark under the wagon (ink), the hub (I, i)."""
    for y in range(WH):
        for x in range(WW):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy)
            if d > r + 0.35:
                continue
            if d > r - 0.9:
                k = "I" if dx + dy < -1.5 else "i"
            elif d > r - 1.9:
                k = "C" if dx + dy < 0 else "K"
            else:
                k = "#"                           # the dark under the wagon, between the spokes
            c.set(x, y, k)
    for s in range(8):                            # the spokes, one pixel wide, hub to felloe
        a = math.radians(s * 45 + 22.5)
        t = 1.0
        while t < r - 1.6:
            c.set(int(math.floor(cx + t * math.cos(a))), int(math.floor(cy + t * math.sin(a))), "C")
            t += 0.3
    hx, hy = int(math.floor(cx)), int(math.floor(cy))
    for (x, y, k) in ((hx - 1, hy - 1, "I"), (hx, hy - 1, "I"), (hx - 1, hy, "I"), (hx, hy, "i")):
        c.set(x, y, k)


def wagon():
    body = ob.C(WW, WH)
    # the bonnet: canvas on four hoops, lit from the upper left, the ends flared as a wagon's are
    for y, (x0, x1) in BONNET.items():
        for x in range(x0, x1 + 1):
            k = "W"
            if y >= 13 or x >= x1 - 1:
                k = "c"
            if y == 16 or (x == x1 and y > 5):
                k = "k"
            if x in HOOPS and 4 <= y <= 15:
                k = "c" if y < 13 else "k"        # the hoops press their ridge into the canvas
            if x in (x0, x0 + 1) and y >= 6:
                k = "c" if x == x0 else k         # the front end's edge, turned toward us
            body.set(x, y, k)
    x0, x1, y0, y1 = OPEN
    for x in range(x0, x1 + 1):                   # the side rolled up: the roll, then the dark inside
        body.set(x, y0 - 2, "W")
        body.set(x, y0 - 1, "k")
        for y in range(y0, y1 + 1):
            body.set(x, y, "K")
    # the bed: planks (C), a lit top rail (Y), a seam (K), posts (K), the shaded bottom board
    for x in range(7, 42):
        body.set(x, 17, "Y" if x < 30 else "C")
        for y in (18, 19, 20):
            body.set(x, y, "K" if y == 19 or x in (7, 16, 25, 33, 41) else "C")
        body.set(x, 21, "K")
    for x in range(11, 38):                       # the undercarriage beam, in the dark under the bed
        body.set(x, 22, "K")
    body.outline()
    # the stock in the open side, on the bed
    stock = [
        ("..Wc..", ".WWWc.", "WWWWck", "WWWcck", ".Wcck."), 15, 12,   # a sack, tied at the neck
        ("YYYYY", "C#C#K", "CCCCK", "C#C#K"), 21, 13,                 # a crate, lit lid, slats
        (".RRR.", "RRKRR", "RRKRR"), 26, 14,                           # Pinto's red bedroll, strapped
        ("..i..", ".IIi.", "IIIii", ".iii."), 30, 13,                  # a kettle
    ]
    for i in range(0, len(stock), 3):
        body.stamp(list(stock[i]), stock[i + 1], stock[i + 2])
    c = ob.C(WW, WH)
    c.stamp(body.rows(), 0, 0)
    # the shafts, propped on the ground at the front (the near one over the far one)
    shaft = ob.C(WW, WH)
    for x in range(0, 9):
        y = 22 + (8 - x) * 5 // 8
        shaft.set(x, y, "C")
        shaft.set(x, y + 1, "K")
    shaft.outline()
    c.stamp(shaft.rows(), 0, 0)
    # the lantern, hung from an iron bracket at the bonnet's front
    lamp = ob.C(WW, WH)
    lamp.stamp(["iii", "..i", ".iIi", ".YWY", ".YYY", ".iii"], 3, 7)
    lamp.outline()
    c.stamp(lamp.rows(), 0, 0)
    # the wheels, each with its own ink ring, in front of the bed
    for (cx, cy, r) in WHEELS:
        w = ob.C(WW, WH)
        wheel(w, cx, cy, r)
        w.outline()
        c.stamp(w.rows(), 0, 0)
    # the ground shadow in ink, as Pinto's, where nothing is drawn
    for y, (a, b) in {29: (9, 42), 30: (3, 44), 31: (6, 41)}.items():
        for x in range(a, b + 1):
            if c.get(x, y) == ".":
                c.set(x, y, "#")
    return c


# ================================================================ 2. Melora's statue
# The vale's palette keys: the wood (L M N, O the face's light), the stone (o p q r), the leaves (c d e), the
# toadstools' caps (A z) and their cream (x).
MELORA_FILL = [
    "........................",
    # the crown of branches, a pair of leaves at each tip
    ".....ed.ed.....de.de....",
    "......M.M.......M.M.....",
    ".......MM.......MM......",
    # the head: hair (L), the face lit from the left, eyes closed (L); the branches spring from the temples
    "........MMLLLLLMM.......",
    ".........LMOONML........",
    ".........LOLNLML........",
    ".........LLONMLL........",
    "........LLLLNLLLL.......",
    # sleeves, the robe between them (ink lines part them), a vine (c d e) climbing; the open hands
    ".......NNL#NNM#LML......",
    "......NNM#NMdML#MLL.....",
    "......NNM#NdeML#MLL.....",
    "......NNM#cMMdL#MLL.....",
    ".....NNNM#NMcML#MLLL....",
    ".....NLNM#NMMdL#MLML....",
    # the robe below the hands, its hem turning to roots over the stone
    ".......MNNMdMcMLLL......",
    "......MNNMNMMcdLLLL.....",
    ".....dMLNMLNMMLcLMLd....",
    # the plinth: rough stone, lit from the upper left, moss on its lip, roots down its face
    "....drrLrrqLqqMqqLqcd...",
    "....qrqLqqqpqqLqqqppo...",
    "....qqqqqpqqqqLqqppoo...",
    "....pqqpqqqpqqqqpppoo...",
    "....oppopppopppppoooo...",
    "........................",
]
# the toadstools at the plinth's foot, in front of it (their own ink ring)
TOADS = [
    "........................",
    "........................",
    "..AAAz..................",
    "..zzzz.............AAz..",
    "...xx...............x...",
    "........................",
]
MPAL = {k: rv.VPAL[k] for k in "LMNOopqrcdeAzx"}
MPAL["#"] = 0x000000


def melora():
    rows = [r.ljust(24, ".")[:24] for r in MELORA_FILL]
    c = ob.C(24, 24)
    c.stamp(rows, 0, 0)
    c.outline()
    t = ob.C(24, 24)
    t.stamp(TOADS, 0, 18)
    t.outline()
    c.stamp(t.rows(), 0, 0)
    return c


# ================================================================ 2b. Melora's statue, pass 2: an oak and a willow
# The user asked for the shrine to look more like an oak or a willow: two versions to pick from. Both keep pass 1's
# rough stone plinth with moss, the toadstools at its foot and a touch of vine; both are one 24x24 cell, front view,
# ink outline, no relic, no text. The goddess is the tree: her calm carved face (eyes closed) in the trunk, under a
# crown that is the tree's. Oak: a broad rounded crown held up on her raised arms (two boughs), a sturdy trunk
# flaring into roots. Willow: the crown is her hair, falling round her in long drooping fronds to the stone.
PLINTH = [
    "....drrLrrqLqqMqqLqcd...",
    "....qrqLqqqpqqLqqqppo...",
    "....qqqqqpqqqqLqqppoo...",
    "....pqqpqqqpqqqqpppoo...",
    "....oppopppopppppoooo...",
]
OPAL = {k: rv.VPAL[k] for k in "LMNObcdeopqAzx"}
OPAL["#"] = 0x000000
WPAL2 = {k: rv.VPAL[k] for k in "LMNOcdefopqAzx"}
WPAL2["#"] = 0x000000


def base_and_toads(c):
    """Pass 1's plinth (r, its lit lip, now q: one colour fewer) on rows 18-22, the toadstools in front."""
    c.stamp([r.replace("r", "q") for r in PLINTH], 0, 18)


def finish(c):
    c.outline()
    t = ob.C(24, 24)
    t.stamp(TOADS, 0, 18)
    t.outline()
    c.stamp(t.rows(), 0, 0)
    return c


def leaf_shade(x, y, cx, cy, rx, ry, keys):
    """Leaf colour lit from the upper left, in clumps: keys run lit to deep."""
    l = -(x + 0.5 - cx) / rx - (y + 0.5 - cy) / ry
    step = 0 if l > 0.7 else 1 if l > 0.0 else 2 if l > -0.7 else 3
    if (x * 3 + y * 5) % 7 == 0 and step < 3:
        step += 1                                         # a clump's shadow
    elif (x * 5 + y * 3) % 9 == 0 and step > 0:
        step -= 1                                         # a clump's lit edge
    return keys[min(step, len(keys) - 1)]


FACE = ["NOOOOM", "OLOOLM", "NOOOOM", ".NOOM."]          # her face: lit from the left, eyes closed (L)


def melora_oak():
    c = ob.C(24, 24)
    base_and_toads(c)
    # the trunk: her robe of bark, flaring into roots over the stone
    TRUNK = {11: (9, 14), 12: (9, 14), 13: (9, 14), 14: (9, 14), 15: (8, 15), 16: (7, 16), 17: (6, 17)}
    for y, (x0, x1) in TRUNK.items():
        for x in range(x0, x1 + 1):
            k = "N" if x <= x0 + 1 else ("L" if x >= x1 - 1 else "M")
            if y >= 14 and x in (11, 13) and k == "M":
                k = "L"                                   # the bark's furrows
            c.set(x, y, k)
    for (x, y, k) in ((5, 18, "L"), (6, 18, "M"), (8, 18, "L"), (15, 18, "L"), (17, 18, "L"), (18, 18, "L"),
                      (12, 19, "L"), (12, 20, "L"), (7, 19, "L")):
        c.set(x, y, k)                                    # the roots gripping the stone
    # her arms raised as two boughs into the crown
    for (x, y) in ((8, 12), (7, 11), (6, 10), (5, 9), (15, 12), (16, 11), (17, 10), (18, 9)):
        c.set(x, y, "M" if x < 12 else "L")
    # the crown: broad, rounded, lobed
    cx, cy, rx, ry = 12.0, 5.6, 10.6, 5.0
    BUMPS = {(1, 4), (1, 7), (22, 4), (22, 7), (2, 2), (21, 2), (6, 1), (17, 1), (11, 1), (12, 1), (3, 9), (20, 9)}
    for y in range(1, 11):
        for x in range(24):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 > 1 or (x, y) in BUMPS:
                continue
            if y == 10 and 8 <= x <= 15:
                continue                                  # her head comes up under it
            c.set(x, y, leaf_shade(x, y, cx, cy, rx, ry, "edcb"))
    # her face carved in the trunk's top, under the crown, eyes closed
    c.stamp(FACE, 9, 9)
    # a vine round the trunk
    for (x, y, k) in ((9, 15, "c"), (10, 16, "d"), (11, 16, "c"), (12, 15, "d"), (13, 14, "c"), (14, 13, "e")):
        c.set(x, y, k)
    return finish(c)


def melora_willow():
    c = ob.C(24, 24)
    base_and_toads(c)
    # the trunk: a slender robe of wood
    for y in range(9, 18):
        hw = 2.5 + max(0, y - 13) * 0.6
        for x in range(24):
            dx = x + 0.5 - 12
            if abs(dx) > hw:
                continue
            c.set(x, y, "N" if dx < -hw + 1.5 else ("L" if dx > hw - 1.5 else "M"))
    for (x, y, k) in ((6, 18, "L"), (7, 18, "M"), (16, 18, "L"), (17, 18, "L"), (12, 19, "L"), (12, 20, "L")):
        c.set(x, y, k)
    # her face, eyes closed, under the crown of her hair
    c.stamp(FACE, 9, 5)
    # the crown: a low dome of leaves on her head
    for y in range(1, 6):
        for x in range(24):
            if ((x + 0.5 - 12) / 7.2) ** 2 + ((y + 0.5 - 5.2) / 4.3) ** 2 > 1:
                continue
            if y == 5 and 9 <= x <= 14:
                continue
            c.set(x, y, leaf_shade(x, y, 12, 5.2, 7.2, 4.3, "fedc"))
    # the fronds: long strands falling from the crown on both sides, flaring a little, ragged at their tips; each
    # strand its own green, leafy (a step lighter or darker every few rows), darker low down and on the shaded east
    ENDS = [15, 18, 12, 17, 19, 14, 16]                   # each strand's last row, outer to inner
    TONE = [0, 1, 0, 2, 1, 0, 2]                          # each strand's green, 0 lit .. 3 deep
    for side in (-1, 1):
        for j, end in enumerate(ENDS):
            x0 = 12 + side * (9 - j) - (1 if side < 0 else 0)
            for y in range(3 + abs(3 - j) // 2, end + 1):
                x = x0 + side * ((y - 3) // 7)
                s = TONE[j] + (1 if y > 12 else 0) + (1 if side > 0 else 0)
                if (y + j * 2) % 4 == 0:
                    s += 1 if s < 2 else -1               # the leaves along the strand
                if 0 < x < 23 and not (abs(x + 0.5 - 12) < 3 and y < 9):
                    c.set(x, y, "fedc"[min(s, 3)])
    # a vine round the trunk
    for (x, y, k) in ((10, 15, "c"), (11, 14, "d"), (12, 13, "c"), (13, 12, "d")):
        c.set(x, y, k)
    return finish(c)


# ================================================================ output
def object_json(oid, c, pal, note):
    rows = c.rows()
    used = sorted({ch for r in rows for ch in r if ch != "."})
    assert set(used) <= set(pal), set(used) - set(pal)
    assert len(used) <= 15, (oid, len(used))
    return {"id": oid, "size": [c.w, c.h], "source": "tools/art-tiles/redvale_objects.py (draft, not wired)",
            "note": note, "palette": {k: "#%06X" % pal[k] for k in used}, "rows": rows}


def img(c, pal):
    from PIL import Image
    im = Image.new("RGBA", (c.w, c.h), (0, 0, 0, 0))
    for y, r in enumerate(c.rows()):
        for x, ch in enumerate(r):
            if ch != ".":
                v = pal[ch]
                im.putpixel((x, y), ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255))
    return im


def write_json(oid, c, pal, note):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, oid + "-object.json")
    with open(path, "w") as f:
        json.dump(object_json(oid, c, pal, note), f, indent=1)
        f.write("\n")
    json.load(open(path))
    return path


def patch(kind, w, h):
    """A w x h patch of ground at 1x: Ishetar's square (its plaza paving) or the vale's grass."""
    from PIL import Image
    im = Image.new("RGBA", (w * N, h * N), rv.BG + (255,))
    if kind == "plaza":
        S = mock.load_exported()  # content/ishetar/art/tiles, read only
        g = [["plaza"] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                im.paste(to_image(mock.compose_cell(S, g, x, y).rows()), (x * N, y * N))
    else:
        kit = {"valeGrass": {"variants": [rv.vale_grass(v) for v in range(3)], "edges": []}}
        g = [["valeGrass"] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                im.paste(to_image(rv.compose(kit, g, x, y).rows(), rv.VPAL), (x * N, y * N))
    return im


def on_cell(im, art, cx, cy, cells=1):
    """Anchor art bottom-centre on cells cx..cx+cells-1 of row cy, as the game does."""
    im.alpha_composite(art, (cx * N + (cells * N - art.width) // 2, (cy + 1) * N - art.height))


def sheet(w, m):
    from PIL import Image, ImageDraw, ImageFont
    import grid as G
    import npc_pinto
    pinto = G.to_image(npc_pinto.build()["down_a"], npc_pinto.PAL)
    pelor = pelor_image()
    wim, mim = img(w, WPAL), img(m, MPAL)
    # the wagon on the square, Pinto beside it; Pelor's statue and Melora's on the vale's grass
    a = patch("plaza", 5, 3)
    on_cell(a, wim, 1, 2, cells=2)
    on_cell(a, pinto, 3, 2)
    b = patch("grass", 5, 2)
    on_cell(b, pelor, 1, 1)
    on_cell(b, mim, 3, 1)
    big = lambda im, k: im.resize((im.width * k, im.height * k), Image.NEAREST)  # noqa: E731
    font = ImageFont.load_default(size=14)
    white, grey = (230, 230, 230, 255), (175, 175, 185, 255)
    pad, gap = 16, 28
    a2, b2 = big(a, 2), big(b, 2)
    bare = Image.new("RGBA", (48 + 8 + 24 + 8 + 24 + 8 + 24, 32), (0, 0, 0, 0))
    bare.alpha_composite(wim, (0, 0))
    bare.alpha_composite(pinto, (56, 8))
    bare.alpha_composite(pelor, (88, 8))
    bare.alpha_composite(mim, (120, 8))
    bare4 = big(bare, 4)
    Wd = pad + a.width + gap + a2.width + gap + b2.width + pad
    Wd = max(Wd, pad + bare4.width + pad)
    T1 = ("Chapter 2, village map objects, pass 1 (DRAFT, not wired): Pinto Gambino's wagon (D-306), 48x32, and the "
          "Wildmother Melora's statue (D-316), 24x24.")
    T2 = ("Each beside its reference: Pinto's map sprite (npc_pinto.py) by the wagon on Ishetar's square (the plaza "
          "paving); Pelor's statue (left) by Melora's (right) on the vale's grass.")
    Wd = max([Wd] + [pad + int(font.getlength(t)) + pad for t in [T1, T2] + NOTES_TEXT])
    top = 46
    row1 = top + 18
    Ht = row1 + max(a2.height, b2.height) + gap + 18 + bare4.height + 20 + 16 * 4 + pad
    c = Image.new("RGBA", (Wd, Ht), rv.BG + (255,))
    d = ImageDraw.Draw(c)
    d.text((pad, 6), T1, fill=white, font=font)
    d.text((pad, 24), T2, fill=grey, font=font)
    x = pad
    d.text((x, row1 - 16), "1x", fill=white, font=font)
    c.paste(a, (x, row1))
    c.paste(b, (x, row1 + a.height + 24))
    d.text((x, row1 + a.height + 8), "1x", fill=white, font=font)
    x += a.width + gap
    d.text((x, row1 - 16), "2x: the wagon, Pinto", fill=white, font=font)
    c.paste(a2, (x, row1))
    x += a2.width + gap
    d.text((x, row1 - 16), "2x: Pelor's statue, Melora's", fill=white, font=font)
    c.paste(b2, (x, row1))
    y = row1 + max(a2.height, b2.height, a.height + 24 + b.height) + gap
    d.text((pad, y), "4x, bare, for the pixels: the wagon, Pinto, Pelor's statue, Melora's statue", fill=white, font=font)
    c.alpha_composite(bare4, (pad, y + 18))
    y += 18 + bare4.height + 20
    for i, line in enumerate(NOTES_TEXT):
        d.text((pad, y + 16 * i), line, fill=grey, font=font)
    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
    c.save(OUT_PNG)
    return OUT_PNG


OUT_PNG2 = os.path.join(rv.ROOT, ".snaps", "art", "map", "chapter-2-objects-pass2.png")


def pelor_image():
    from PIL import Image
    pj = json.load(open(PELOR))
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    for y, r in enumerate(pj["rows"]):
        for x, ch in enumerate(r):
            if ch != ".":
                v = int(pj["palette"][ch][1:], 16)
                im.putpixel((x, y), ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255))
    return im


def sheet2(oak, willow):
    """Melora's statue, pass 2: the oak and the willow beside Pelor's statue on the vale's grass, at 1x, 2x and 4x."""
    from PIL import Image, ImageDraw, ImageFont
    b = patch("grass", 7, 2)
    on_cell(b, pelor_image(), 1, 1)
    on_cell(b, img(oak, OPAL), 3, 1)
    on_cell(b, img(willow, WPAL2), 5, 1)
    font = ImageFont.load_default(size=14)
    white, grey = (230, 230, 230, 255), (175, 175, 185, 255)
    T1 = ("Chapter 2, the Wildmother Melora's statue (D-316), pass 2 (DRAFT, not wired): two versions to pick from, "
          "one cell (24x24) each, the same kind of object as Pelor's. No relic, no text.")
    T2 = "On the vale's grass, left to right: Pelor's statue (the reference), Melora as an oak, Melora as a willow."
    pad, gap = 16, 24
    views = [(k, b.resize((b.width * k, b.height * k), Image.NEAREST)) for k in (1, 2, 4)]
    Wd = max([pad + int(font.getlength(t)) + pad for t in (T1, T2)] + [pad + views[-1][1].width + pad])
    Ht = 46 + sum(18 + im.height + gap for _, im in views) + 18 + pad
    c = Image.new("RGBA", (Wd, Ht), rv.BG + (255,))
    d = ImageDraw.Draw(c)
    d.text((pad, 6), T1, fill=white, font=font)
    d.text((pad, 24), T2, fill=grey, font=font)
    y = 50
    for k, im in views:
        d.text((pad, y), "%dx" % k, fill=white, font=font)
        c.paste(im, (pad, y + 18))
        if k == 4:
            for cx, name in ((1, "Pelor's statue"), (3, "Melora, the oak"), (5, "Melora, the willow")):
                d.text((pad + (cx * N + N // 2) * k, y + 18 + im.height + 4), name, fill=grey, font=font, anchor="mt")
        y += 18 + im.height + gap
    os.makedirs(os.path.dirname(OUT_PNG2), exist_ok=True)
    c.save(OUT_PNG2)
    return OUT_PNG2


OAK_NOTE = ("The Wildmother Melora's statue (D-316), pass 2, the oak: her face carved in a sturdy trunk under a broad "
            "rounded crown held up on her raised arms, roots over a mossy stone plinth, toadstools at its foot. One "
            "24x24 cell, as Pelor's. No relic, no text.")
WILLOW_NOTE = ("The Wildmother Melora's statue (D-316), pass 2, the willow: her face under a crown of leaves that falls "
               "round her in long drooping fronds to a mossy stone plinth, toadstools at its foot. One 24x24 cell, as "
               "Pelor's. No relic, no text.")


NOTES_TEXT = [
    "The wagon: two squares wide (48x32), anchored bottom-centre across its two cells as the boat and the cave mouth; "
    "the bonnet rises 8 px into the row above.",
    "Melora's statue: one cell (24x24), the same kind of object as Pelor's; no relic, no text.",
]
WAGON_NOTE = ("Pinto Gambino's supply wagon (D-306): 48x32, two cells wide, the front (shafts) to the west. Anchor it "
              "bottom-centre across its two cells, as the boat and the cave mouth (a 72 px sheet with the first cell "
              "clear); the bonnet rises 8 px into the row above.")
MELORA_NOTE = ("The Wildmother Melora's statue (D-316): the village's save shrine, one 24x24 cell, the same kind of "
               "object as Pelor's (pelor-statue-object.json). No relic, no text.")


# ================================================================ 2c. Melora's shrine, pass 3: a tree that is a shrine
# The user's note on pass 2: too much like a person (Pelor's statue is one; Melora's is different): a shrine that is a
# tree, with perhaps a basin for leaving offerings. Three variations on that one idea, for the user to pick: no face,
# no figure. What makes each a holy place rather than a tree: a stone offering basin of still, pale water (the teal
# 1 lit by 3, as the Old Maple's pond), pale cloth ribbons tied in the branches (x), and stones set by hand. One 24x24
# cell each, the same kind of object as Pelor's (front view, ink outline, nothing below row 22). No relic, no text.
BOWL = [                                                  # the offering basin, seen from a little above
    ".rrrrrr.",
    "rq3311qp",
    "rq1111pp",
    ".qqqqpp.",
    "..pppp..",
]


def layer(c, rows, x, y):
    """A part in front of what's drawn: on its own canvas, outlined, then laid over (its ink ring over the rest)."""
    p = ob.C(24, 24)
    p.stamp(rows, x, y)
    p.outline()
    c.stamp(p.rows(), 0, 0)


def crown(c, cx, cy, rx, ry, keys, bumps=(), y0=1, y1=12):
    for y in range(y0, y1):
        for x in range(24):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 > 1 or (x, y) in bumps:
                continue
            c.set(x, y, leaf_shade(x, y, cx, cy, rx, ry, keys))


def bark(x, x0, x1, y):
    """The trunk's wood lit from the west (N), its middle (M), its shaded east (L), a twisting furrow (L)."""
    if x <= x0:
        return "N"
    if x >= x1 - 1:
        return "L"
    return "L" if (x - y // 2) % 4 == 0 else "M"


def shrine_cradle():
    """An old gnarled oak, its broad crown hung with pale ribbons, its roots spread wide and curled round a stone
    basin at its foot; a toadstool by the roots."""
    tree = ob.C(24, 24)
    crown(tree, 12, 6.0, 10.6, 5.4, "edcb", bumps={(1, 4), (1, 8), (22, 4), (22, 8), (2, 2), (21, 2), (7, 1), (16, 1),
                                                    (11, 1), (12, 1), (3, 10), (20, 10)})
    TR = {10: (9, 14), 11: (9, 14), 12: (10, 14), 13: (10, 14), 14: (9, 14), 15: (9, 15), 16: (8, 16), 17: (6, 17),
          18: (4, 19)}
    for y, (x0, x1) in TR.items():
        for x in range(x0, x1 + 1):
            tree.set(x, y, bark(x, x0, x1, y))
    for (x, y, k) in ((8, 10, "M"), (7, 9, "M"), (15, 10, "L"), (16, 9, "L"), (6, 11, "x"), (6, 12, "x"),
                      (18, 11, "x"), (18, 12, "x"), (18, 13, "x"), (13, 11, "x"), (13, 12, "x")):
        tree.set(x, y, k)                                 # the boughs into the crown; ribbons tied in it
    for (x, y) in ((3, 19), (2, 20), (20, 19), (21, 20), (5, 19), (18, 19)):
        tree.set(x, y, "L")                               # the roots spreading
    tree.outline()
    c = ob.C(24, 24)
    c.stamp(tree.rows(), 0, 0)
    layer(c, BOWL, 8, 17)
    layer(c, ["L..", "LL.", ".LL"], 6, 18)               # roots curling round the basin's sides
    layer(c, ["..L", ".LL", "LL."], 15, 18)
    layer(c, ["AAA", "xAx"], 1, 19)
    c.set(2, 21, "x")
    return c


def shrine_willow():
    """A willow, its fronds falling round its trunk like a veil, ribbons tied in them; before it a stone basin of
    still water on a short pedestal, on a flat stone set in the grass."""
    c = ob.C(24, 24)
    crown(c, 12, 4.6, 7.6, 3.8, "fedc", y0=1, y1=8)
    for y in range(4, 18):                                # the trunk, seen between the fronds
        x0, x1 = (10, 13) if y < 14 else (9, 14)
        for x in range(x0, x1 + 1):
            c.set(x, y, bark(x, x0, x1, y))
    ENDS = [13, 16, 11, 15, 17, 14, 12]                   # each strand's last row, outer to inner
    TONE = [0, 1, 0, 2, 1, 0, 2]
    for side in (-1, 1):
        for j, end in enumerate(ENDS):
            x0 = 12 + side * (9 - j) - (1 if side < 0 else 0)
            for y in range(3 + abs(3 - j) // 2, end + 1):
                x = x0 + side * ((y - 3) // 7)
                s = TONE[j] + (1 if y > 10 else 0) + (1 if side > 0 else 0)
                if (y + j * 2) % 4 == 0:
                    s += 1 if s < 2 else -1
                if 0 < x < 23 and not (10 <= x <= 13 and y > 7):
                    c.set(x, y, "fedc"[min(s, 3)])
    for (x, y) in ((4, 9), (4, 10), (19, 8), (19, 9), (19, 10), (7, 12)):
        c.set(x, y, "x")                                  # ribbons tied in the fronds
    for (x, y) in ((7, 17), (8, 18), (15, 17), (16, 18)):
        c.set(x, y, "L")                                  # its roots
    c.outline()
    layer(c, ["..pqqp..", "qqqqqqpp", "pppppppo"], 8, 20)  # the flat stone it stands on
    layer(c, ["qp", "qp"], 11, 18)                         # the pedestal
    layer(c, BOWL[:4], 8, 14)                              # the basin
    return c


def shrine_stones():
    """A tree in a ring of standing stones, moss on their heads; before it, inside the ring, a stone basin."""
    c = ob.C(24, 24)
    crown(c, 12, 5.4, 7.2, 4.6, "edcc", bumps={(5, 3), (18, 3), (8, 1), (15, 1)}, y0=1, y1=11)
    for y in range(9, 17):
        x0, x1 = (10, 13) if y < 15 else (9, 14)
        for x in range(x0, x1 + 1):
            c.set(x, y, bark(x, x0, x1, y))
    for (x, y) in ((8, 16), (15, 16), (7, 17), (16, 17)):
        c.set(x, y, "L")
    c.outline()
    STONE_BACK = ["dd.", "rqp", "rqp", "qqp", "qpo", "qpo", "qpo"]
    STONE_FRONT = [".dd.", "rqqp", "rqqp", "rqpo", "qqpo", "qqpo", "qppo", "qppo"]
    layer(c, STONE_BACK, 6, 10)                           # the ring: two stones behind, close by the trunk,
    layer(c, STONE_BACK, 15, 10)                          # and two before, further out
    layer(c, STONE_FRONT, 1, 14)
    layer(c, STONE_FRONT, 19, 14)
    layer(c, BOWL, 8, 17)
    return c


SHRINE_PAL = {k: rv.VPAL[k] for k in "LMNbcdefopqr13xA"}
SHRINE_PAL["#"] = 0x000000
SHRINES = [("melora-shrine-cradle", shrine_cradle, "an old gnarled oak, a stone basin cradled in its roots"),
           ("melora-shrine-willow", shrine_willow, "a willow, a stone basin on a pedestal before it"),
           ("melora-shrine-stones", shrine_stones, "a tree in a ring of standing stones, a basin before it")]
OUT_PNG3 = os.path.join(rv.ROOT, ".snaps", "art", "map", "chapter-2-objects-pass3.png")


def sheet3(shrines):
    """Melora's shrine, pass 3: the three versions beside Pelor's statue on the vale's grass, at 1x, 2x and 4x."""
    from PIL import Image, ImageDraw, ImageFont
    b = patch("grass", 9, 2)
    on_cell(b, pelor_image(), 1, 1)
    for i, (oid, c, note) in enumerate(shrines):
        on_cell(b, img(c, SHRINE_PAL), 3 + 2 * i, 1)
    font = ImageFont.load_default(size=14)
    white, grey = (230, 230, 230, 255), (175, 175, 185, 255)
    T1 = ("Chapter 2, the Wildmother Melora's shrine (D-316), pass 3 (DRAFT, not wired): a shrine that is a tree, an "
          "offering basin at its foot; three versions to pick from, one cell (24x24) each. No face, no figure, no "
          "relic, no text.")
    T2 = ("On the vale's grass, left to right: Pelor's statue (the reference), then " +
          "; ".join(n for (_, _, n) in shrines) + ".")
    pad, gap = 16, 24
    views = [(k, b.resize((b.width * k, b.height * k), Image.NEAREST)) for k in (1, 2, 4)]
    Wd = max([pad + int(font.getlength(t)) + pad for t in (T1, T2)] + [pad + views[-1][1].width + pad])
    Ht = 46 + sum(18 + im.height + gap for _, im in views) + 18 + pad
    c = Image.new("RGBA", (Wd, Ht), rv.BG + (255,))
    d = ImageDraw.Draw(c)
    d.text((pad, 6), T1, fill=white, font=font)
    d.text((pad, 24), T2, fill=grey, font=font)
    y = 50
    labels = [(1, "Pelor's statue")] + [(3 + 2 * i, "%s. %s" % ("ABC"[i], n.split(",")[0]))
                                        for i, (_, _, n) in enumerate(shrines)]
    for k, im in views:
        d.text((pad, y), "%dx" % k, fill=white, font=font)
        c.paste(im, (pad, y + 18))
        if k == 4:
            for cx, name in labels:
                d.text((pad + (cx * N + N // 2) * k, y + 18 + im.height + 4), name, fill=grey, font=font, anchor="mt")
        y += 18 + im.height + gap
    os.makedirs(os.path.dirname(OUT_PNG3), exist_ok=True)
    c.save(OUT_PNG3)
    return OUT_PNG3


if __name__ == "__main__":
    w, m = wagon(), melora()
    for c, pal, oid in ((w, WPAL, "pinto-wagon"), (m, MPAL, "melora-statue")):
        used = sorted({ch for r in c.rows() for ch in r if ch != "."})
        print("  %-14s %dx%d, %d colours" % (oid, c.w, c.h, len(used)))
    print("wrote", write_json("pinto-wagon", w, WPAL, WAGON_NOTE))
    print("wrote", write_json("melora-statue", m, MPAL, MELORA_NOTE))
    print("wrote", sheet(w, m))
    oak, willow = melora_oak(), melora_willow()
    for c, oid in ((oak, "melora-statue-oak"), (willow, "melora-statue-willow")):
        print("  %-21s %dx%d, %d colours" % (oid, c.w, c.h, len({ch for r in c.rows() for ch in r if ch != "."})))
    print("wrote", write_json("melora-statue-oak", oak, OPAL, OAK_NOTE))
    print("wrote", write_json("melora-statue-willow", willow, WPAL2, WILLOW_NOTE))
    print("wrote", sheet2(oak, willow))
    shrines = [(oid, fn(), note) for (oid, fn, note) in SHRINES]
    for (oid, c, note) in shrines:
        used = {ch for r in c.rows() for ch in r if ch != "."}
        print("  %-21s %dx%d, %d colours" % (oid, c.w, c.h, len(used)))
        print("wrote", write_json(oid, c, SHRINE_PAL, "The Wildmother Melora's shrine (D-316), pass 3: " + note +
                                  ". A shrine that is a tree, with an offering basin; one 24x24 cell, the same kind of "
                                  "object as Pelor's. No face, no figure, no relic, no text."))
    print("wrote", sheet3(shrines))
