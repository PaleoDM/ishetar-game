"""Chapter 2's condition icons, first drafts (the art conveyor's item 4; approved by default, D-379): 8x8 icons for
the six new conditions, drawn the way the game's current icons are (content/ishetar/art/icons.ts): a keyed grid in
ICON_PAL's letters, an ink ring ('o') round every shape, lit up and left, shaded down and right.

    python3 -I conditions.py          # writes .snaps/art/icons/ch2-conditions.png, a review sheet
    python3 -I conditions.py ascii    # prints the grids

The ids are the build's condition ids (chapter-2 branch, content/ishetar/conditions.json): spored (Spore Shot, D-358),
mending (healing over time: Regrowth and Rekindle, D-358, D-373), snared (Thorn Whip, D-297), fear (D-294), shielded
(Shield Ally's buff under a neutral name, D-374) and uncanny-dodge (Azrael's Uncanny Dodge, D-298). ICON_PAL and the
master palette are read from the game's own files (icons.ts, src/art/palette.ts), so the colours stay the game's; the
few colours ICON_PAL lacks are named from the master palette in EXTRA. All drawing is original.
"""
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
ICONS_TS = os.path.join(ROOT, "content", "ishetar", "art", "icons.ts")
PALETTE_TS = os.path.join(ROOT, "src", "art", "palette.ts")
SNAPS = os.path.join(ROOT, ".snaps", "art", "icons")


def master():
    """The master palette, name -> 0xRRGGBB, read from src/art/palette.ts."""
    src = open(PALETTE_TS, encoding="utf-8").read()
    return {k: int(v, 16) for k, v in re.findall(r"^\s+(\w+):\s*0x([0-9a-fA-F]{6})", src, re.M)}


def icon_pal():
    """ICON_PAL, letter -> 0xRRGGBB, read from icons.ts (its letters name master colours)."""
    src = open(ICONS_TS, encoding="utf-8").read()
    body = src[src.index("export const ICON_PAL"):]
    body = body[:body.index("};")]
    m = master()
    return {k: m[v] for k, v in re.findall(r"^\s+(\w):\s*C\.(\w+)", body, re.M)}


def slice_icons():
    """The game's current icons (SLICE_ICONS in icons.ts), name -> 8 rows, for the review sheet."""
    src = open(ICONS_TS, encoding="utf-8").read()
    return {k: [r.strip() for r in g.strip().splitlines()] for k, g in re.findall(r"(\w+): img\(`([^`]*)`\)", src)}


# Colours ICON_PAL lacks, named from the master palette
EXTRA = {
    "c": "wood3",   # the mushroom cap, lit
    "e": "leaf2",   # leaf, shade
    "h": "steel0",  # the face's shade
}

ICONS = {
    # A toadstool puffing spores: a brown cap flecked with gold, a pale stalk, green spores rising off it.
    "spored": """
        A..A...A
        ..oooo..
        .ocGcxo.
        ocxxxGwo
        owwwwwwo
        .ooWSoo.
        ..oWSo..
        ..oooo..
    """,
    # A green cross: healing, a little each turn (the turn counter beside it says how long).
    "mending": """
        ..oooo..
        ..oAAo..
        oooAaooo
        oAAAAaao
        oAaaaaeo
        oooaeooo
        ..oaeo..
        ..oooo..
    """,
    # A loop of bramble pulled tight, green-leaved, its pale thorns jutting: held in place, and it hurts.
    "snared": """
        .WooooW.
        .oxxxwo.
        oxAoowwo
        Wxo..owW
        oxo..oAo
        owwoowwo
        .owwwwo.
        .WooooW.
    """,
    # A pale face, eyes wide and mouth open in a scream.
    "fear": """
        .oooooo.
        oWWWWWSo
        oWoWWoSo
        oWoWWoSo
        oWWWWSSo
        oSWooSho
        .oSooho.
        ..oooo..
    """,
    # Two shields, one before the other: an ally's gold shield held up before the bearer's own (ice-blue, behind).
    "shielded": """
        ooooo...
        oIBbo...
        oBBooooo
        oBboYGgo
        .oboGGgo
        ..ooGggo
        ....ogo.
        .....o..
    """,
    # A hooked arrow swerving up and over: the blow dodged (Azrael's Uncanny Dodge halves the damage it takes).
    "uncanny-dodge": """
        .oooo...
        oIIIBo..
        oIoooBo.
        oBo.oBo.
        obo.oBo.
        .o.oBBbo
        ....oBo.
        .....o..
    """,
}
NAMES = {
    "spored": "Spored", "mending": "Mending", "snared": "Snared", "fear": "Fear", "shielded": "Shielded",
    "uncanny-dodge": "Uncanny Dodge",
}
NOTES = {
    "spored": "Spore Shot (D-358): a toadstool puffing spores; its own icon, so it reads apart from Poisoned's droplet",
    "mending": "healing over time, Regrowth and Rekindle (D-358, D-373): a green cross",
    "snared": "Thorn Whip (D-297): a bramble loop with pale thorns; Rooted keeps its sprout",
    "fear": "Fear (D-294): a pale face screaming",
    "shielded": "Shield Ally's buff (D-374): two shields, gold before ice-blue; Guarded and Barkskin keep theirs",
    "uncanny-dodge": "Uncanny Dodge (D-298): a hooked arrow swerving up and over, in ice; Blinking keeps the hood",
}


def grid(name):
    rows = [r.strip() for r in ICONS[name].strip().splitlines()]
    assert len(rows) == 8 and all(len(r) == 8 for r in rows), (name, rows)
    return rows


def palette():
    """Every letter the icons may use -> 0xRRGGBB: ICON_PAL plus EXTRA."""
    pal = icon_pal()
    m = master()
    for k, v in EXTRA.items():
        assert k not in pal, k
        pal[k] = m[v]
    return pal


def used(rows, pal):
    keys = sorted({c for r in rows for c in r if c != "."})
    missing = [k for k in keys if k not in pal]
    assert not missing, missing
    return {k: pal[k] for k in keys}


def sheet(path):
    """The review sheet: the five new icons beside the game's current ones, at 8x, 3x and 1x, on the battle panel's
    dark and on a light ground."""
    from PIL import Image, ImageDraw
    pal = palette()
    old = slice_icons()
    new = {k: grid(k) for k in ICONS}
    rowsets = [("new", new), ("current", old)]
    W = 1280
    im = Image.new("RGB", (W, 760), (40, 40, 48))
    d = ImageDraw.Draw(im)

    def put(rows, x0, y0, s, ground=None):
        if ground:
            d.rectangle([x0 - s, y0 - s, x0 + 9 * s - 1, y0 + 9 * s - 1], fill=ground)
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c != ".":
                    v = pal[c]
                    d.rectangle([x0 + x * s, y0 + y * s, x0 + x * s + s - 1, y0 + y * s + s - 1],
                                fill=(v >> 16, v >> 8 & 255, v & 255))

    d.text((10, 8), "Chapter 2 condition icons, first drafts: 8x on the panel's dark and on light; 3x; 1x", fill=(230, 230, 230))
    y = 30
    for i, name in enumerate(new):
        x = 10 + i * 210
        d.text((x, y), name, fill=(230, 230, 230))
        put(new[name], x + 8, y + 22, 8, (16, 16, 32))
        put(new[name], x + 96, y + 22, 8, (200, 200, 190))
    y = 130
    for i, name in enumerate(new):
        x = 10 + i * 210
        put(new[name], x + 8, y, 3, (16, 16, 32))
        put(new[name], x + 50, y, 3, (200, 200, 190))
        put(new[name], x + 92, y + 8, 1, (16, 16, 32))
        put(new[name], x + 110, y + 8, 1, (200, 200, 190))
    d.text((10, 180), "beside the game's current icons, at 3x (the new ones first)", fill=(230, 230, 230))
    allicons = list(new.items()) + list(old.items())
    for i, (name, rows) in enumerate(allicons):
        x = 10 + (i % 8) * 130
        yy = 200 + (i // 8) * 60
        put(rows, x + 4, yy + 4, 3, (16, 16, 32))
        d.text((x + 36, yy + 10), name, fill=(200, 200, 200))
    d.text((10, 360), "at 2x in a row, as a unit's conditions line up", fill=(230, 230, 230))
    for i, (name, rows) in enumerate(allicons):
        put(rows, 14 + i * 22, 384, 2, (16, 16, 32))
    y = 430
    for name in new:
        d.text((10, y), "%s: %s" % (name, NOTES[name]), fill=(200, 200, 200))
        y += 16
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    return path


if __name__ == "__main__":
    if sys.argv[1:] == ["ascii"]:
        for k in ICONS:
            print(k)
            print("\n".join(grid(k)))
            print()
    else:
        print(sheet(os.path.join(SNAPS, "ch2-conditions.png")))
