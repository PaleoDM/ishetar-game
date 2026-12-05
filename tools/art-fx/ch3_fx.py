"""Chapter 3's ice overlay (DRAFT, not wired): Morgana's Entangle, reskinned to ice (D-438: "the same numbers as the
Torchbearer's ... under an icy name, with an ice overlay instead of thorns"). The name is the stat blocks' blank, so the
working id here is ice-entangle.

    python3 -I ch3_fx.py          # .snaps/art/ch3/ice-entangle-overlay-pass1.png, and the draft
                                  # tools/art-fx/drafts/ch3/ice-entangle-overlay.json

A 24 px tile drawn over each square of the zone's cross, like Spirit Guardians' overlay (ch2_fx.py): sparse on purpose
so the ground under it reads, two frames (the zone draws the first; the second is there if the map ever flickers
them). Coloured in the master palette's own Ice FX ramp (src/art/palette.ts, read here), hard bands, no blending.
Where Entangle's thorns are clumps of three upright spikes, this is clumps of three ice shards jutting from a patch
of rime: the middle one tallest, lit on its upper left, dark on its right, a glint on a tip.

The draft JSON has the shape of content/ishetar/art/sprites/spirit-guardians-overlay.json. Nothing goes into content/
(D-422): wiring it (overlays.ts, the zone's "overlay", catalog.json) is the build's.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ch2_fx as FX  # noqa: E402  (read only: the master palette, the Grid, Spirit Guardians' overlay)

ROOT = FX.ROOT
SNAPS = os.path.join(ROOT, ".snaps", "art", "ch3")
DRAFT = os.path.join(HERE, "drafts", "ch3")
PASS = 1
ICE_PAL = {"0": "ice0", "1": "ice1", "2": "ice2", "3": "ice3", "4": "ice4"}

# each clump: its base (x, y), the middle shard's height, the side shards' heights; sparse, three to a square
CLUMPS = [(7, 11, 8, 5, 4), (17, 19, 9, 4, 6), (18, 5, 5, 3, 3)]


def shard(g, bx, by, h, lean, w=3):
    """One ice shard: a narrow spike from a base `w` wide up `h` px, its tip leaning `lean` px; lit on the left."""
    for i in range(h):
        y = by - i
        f = i / max(1, h - 1)
        cx = bx + lean * f
        half = (w / 2) * (1 - f) + 0.35
        x0, x1 = int(round(cx - half)), int(round(cx + half))
        for x in range(x0, x1 + 1):
            if i == h - 1:
                k = "4"
            elif x == x0:
                k = "4"
            elif x == x1:
                k = "1"
            else:
                k = "3" if x - x0 < (x1 - x0) / 2 + 0.5 else "2"
            g.px(x, y, k)
    g.px(bx - 1, by + 1, "1")                                          # its foot in the rime
    g.px(bx, by + 1, "0")
    g.px(bx + 1, by + 1, "1")


def rime(g, cx, cy, rx, ry):
    """The frost under a clump: a flattened patch of specks, every other pixel, so the ground shows through; paler
    toward its middle, a few loose specks at its rim."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = u * u + v * v
            if d > 1.0 or (x + y) % 2:
                continue
            if d < 0.45:
                g.px(x, y, "4")
            elif d < 0.8:
                g.px(x, y, "3")
            elif (x * 7 + y * 3) % 3 == 0:
                g.px(x, y, "2")


def glint(g, x, y):
    """Light catching a shard's face: two bright pixels on the diagonal."""
    g.px(x, y, "4")
    g.px(x + 1, y - 1, "4")


def ice_overlay():
    frames = []
    for t in range(2):
        g = FX.Grid(24)
        for (bx, by, hm, hl, hr) in CLUMPS:
            rime(g, bx, by + 2, 7, 2)
        for (bx, by, hm, hl, hr) in CLUMPS:
            if hl:
                shard(g, bx - 3, by, hl, -2)
            if hr:
                shard(g, bx + 3, by, hr, 2)
            shard(g, bx, by, hm, 0 if hm > 6 else 1)
        if t == 0:                                                     # glints on a face, loose frost on the ground
            glint(g, 7, 7)
            g.px(3, 20, "4")
            g.px(22, 12, "3")
        else:
            glint(g, 17, 14)
            g.px(4, 19, "3")
            g.px(11, 17, "4")
        frames.append(g.rows())
    return 24, ICE_PAL, frames


NOTE = ("Morgana's Entangle reskinned to ice, D-438 (its icy name is the stat blocks' blank): the battle-map overlay "
        "for each square of the cross, clumps of ice shards on rime")


def write_draft():
    size, pal, frames = ice_overlay()
    keys = sorted({k for f in frames for r in f for k in r} - {"."})
    data = {"id": "ice-entangle", "size": size,
            "status": "DRAFT, not wired (D-422): the build exports it to content/ishetar/art/sprites/ and wires it",
            "source": "tools/art-fx/ch3_fx.py (Chapter 3 draft, pass %d: %s)" % (PASS, NOTE),
            "palette": {k: "#%06X" % FX.C[pal[k]] for k in keys},
            "frames": {str(i): f for i, f in enumerate(frames)}}
    os.makedirs(DRAFT, exist_ok=True)
    path = os.path.join(DRAFT, "ice-entangle-overlay.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
        fh.write("\n")
    return path, data


def overlay_image(pal, rows):
    from PIL import Image
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    px = im.load()
    for y, r in enumerate(rows):
        for x, k in enumerate(r):
            if k != ".":
                v = FX.C[pal[k]]
                px[x, y] = ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255)
    return im


def sheet(data):
    from PIL import Image, ImageDraw
    sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "art-tiles")))
    import ch3_kit as K
    import ch3_manor as M
    kit, S_, cells, S_c, S_i = M.kit_all()
    pal = {k: k for k in ICE_PAL}
    pal_c = dict(ICE_PAL)
    frames = [data["frames"]["0"], data["frames"]["1"]]
    ims = [overlay_image(pal_c, f) for f in frames]
    sg_size, sg_pal, sg_frames = FX.spirit_guardians_overlay()
    sg = []
    for f in sg_frames:
        im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
        px = im.load()
        for y, r in enumerate(f):
            for x, k in enumerate(r):
                if k != ".":
                    v = FX.C[sg_pal[k]]
                    px[x, y] = ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255)
        sg.append(im)

    W = 1500
    c = Image.new("RGBA", (W, 2200), K.BG + (255,))
    d = ImageDraw.Draw(c)
    pad = 16
    d.text((pad, 8), "Chapter 3: Morgana's Entangle reskinned to ice, its battle-map overlay, pass %d (DRAFT, not wired)"
           % PASS, fill=K.WHITE, font=K.font(18))
    y = K.text_block(d, pad, 34, [
        "D-438: Entangle as it is (a cross of difficult ground that hurts a hero who enters it or starts a turn in it), "
        "under an icy name, with an ice overlay instead of thorns. A 24 px tile over each square of the cross, sparse "
        "like Spirit Guardians' overlay; two frames, the zone draws the first. The master palette's Ice FX ramp, "
        "ice0 to ice4, nothing new."], W - 2 * pad) + 10

    # the two frames, at 6x on the dark and at 1x
    d.text((pad, y), "The overlay's two frames at 6x (on the sheet's dark), then 1x", fill=K.GOLD, font=K.font(15))
    y += 22
    x = pad
    for i, im in enumerate(ims):
        c.alpha_composite(K.up(im, 6), (x, y))
        c.alpha_composite(im, (x + 150, y))
        d.text((x, y + 148), "frame %d" % i, fill=K.WHITE, font=K.font(12))
        x += 200
    y += 175

    # over the Lily's grounds, the cross of five squares, at 3x, beside Entangle's thorns and Spirit Guardians
    grounds = [("the Lily's lawn", "lyLawn"), ("gravel", "lyPath"), ("the temple's floor", "tmFloor"),
               ("the manor's wood", "mnWood"), ("marble", "cyMarble"), ("the teal rug", "mnRug")]
    d.text((pad, y), "Frame 0 over the cross of five squares, on the grounds of the Lily's maps, at 3x (Lyra in the "
           "middle for scale)", fill=K.GOLD, font=K.font(15))
    y += 22
    lyra = K.cast("lyra")["down_a"]
    x = pad
    for name, tid in grounds:
        g = [[tid] * 5 for _ in range(5)]
        base = K.render(kit, g)
        for (cx, cy) in ((2, 1), (1, 2), (2, 2), (3, 2), (2, 3)):
            base.alpha_composite(ims[0], (cx * 24, cy * 24))
        K.place_object(base, lyra, 2, 2)
        c.alpha_composite(K.up(base, 3), (x, y))
        d.text((x, y + 364), name, fill=K.WHITE, font=K.font(12))
        x += 380
        if x + 360 > W:
            x = pad
            y += 390
    if x != pad:
        y += 390

    # density beside the game's own overlays
    d.text((pad, y), "Beside the overlays the game has (on the lawn, 3x): Spirit Guardians' (D-289), and Entangle's "
           "thorn tufts as drawn now (the placeholder, recoloured per zone)", fill=K.GOLD, font=K.font(15))
    y += 22
    thorns = thorn_image()
    x = pad
    for name, im in (("ice (this draft)", ims[0]), ("Spirit Guardians", sg[0]), ("Entangle's thorns", thorns)):
        g = [["lyLawn"] * 3 for _ in range(3)]
        base = K.render(kit, g)
        for cy in range(3):
            for cx in range(3):
                base.alpha_composite(im, (cx * 24, cy * 24))
        c.alpha_composite(K.up(base, 3), (x, y))
        d.text((x, y + 220), name, fill=K.WHITE, font=K.font(12))
        x += 240
    y += 250

    notes = [
        "Draft: tools/art-fx/drafts/ch3/ice-entangle-overlay.json, the shape of spirit-guardians-overlay.json (id, "
        "size 24, the palette as hex, frames \"0\" and \"1\"). Not in content/ (D-422). The build exports it and wires "
        "it: an overlays.ts entry like Spirit Guardians', the reskinned ability's zone pointing its \"overlay\" at it, "
        "a catalog.json key.",
        "Colours: %d of the Ice FX ramp (%s)." % (len(data["palette"]), ", ".join("%s %s" % (ICE_PAL[k], v) for k, v in
                                                                               data["palette"].items())),
    ]
    guesses = [
        "Ice shards in clumps of three, as Entangle's thorns are tufts of three spikes, so the zone reads as the same "
        "kind of ground (hurts to walk through) in ice; each clump on a patch of rime.",
        "Three clumps to a square, a little denser than Spirit Guardians' two spirits but sparser than the thorns, so "
        "the tile underneath still reads.",
        "The second frame only moves the glints, so if the map ever flickers the overlay the ice twinkles rather than "
        "shifting.",
    ]
    y = K.text_block(d, pad, y, notes, W - 2 * pad, head="Notes") + 8
    y = K.text_block(d, pad, y, guesses, W - 2 * pad, head="Guesses for the user to confirm", fill=K.GOLD)
    c = c.crop((0, 0, W, y + pad))
    os.makedirs(SNAPS, exist_ok=True)
    path = os.path.join(SNAPS, "ice-entangle-overlay-pass%d.png" % PASS)
    c.save(path)
    return path


def thorn_image():
    """Entangle's thorn tufts as overlays.ts draws them now (16 px, resampled to 24), for comparison only: the same
    bases and heights, the seeded jitter left out (its heights are 2 or 4, plus 0 or 1)."""
    from PIL import Image
    pal = {"o": 0x000000, "a": 0, "A": 0, "B": 0, "t": 0}
    src = open(os.path.join(ROOT, "src", "art", "palette.ts"), encoding="utf-8").read()
    pal = {"o": FX.C["leaf0"], "a": FX.C["leaf2"], "A": FX.C["leaf3"], "B": FX.C["leaf4"], "t": FX.C["bone2"]}
    g = [["."] * 16 for _ in range(16)]

    def put(x, y, k):
        if 0 <= x < 16 and 0 <= y < 16:
            g[y][x] = k
    for (bx, by) in ((3, 15), (11, 15), (7, 10), (13, 8), (2, 7), (8, 4)):
        for k in (-1, 0, 1):
            x = bx + k * 2
            h = (4 if k == 0 else 2) + ((bx + k) % 2)
            for i in range(h):
                yy = by - i
                put(x, yy, "t" if i == h - 1 else "B" if k == 0 else "A")
                if i < h - 1:
                    put(x + 1, yy, "o")
                    put(x - 1, yy, "a")
            put(x, by, "a")
        put(bx - 1, by, "o")
        put(bx + 1, by, "o")
    del src
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    for y in range(16):
        for x in range(16):
            if g[y][x] != ".":
                v = pal[g[y][x]]
                px[x, y] = ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255)
    return im.resize((24, 24), Image.NEAREST)


if __name__ == "__main__":
    path, data = write_draft()
    print("wrote", os.path.relpath(path, ROOT), "%d colours" % len(data["palette"]))
    print("wrote", sheet(data))
