"""Cheeks's 24x24 map sprite, pass 1 (Chapter 3): the squirrel who lives with Ambrosia in the Restful Lily's
Courtyard (D-474, D-475). He hoards shiny things and he talks (Thump speaks with animals). No painting of him exists:
drawn by hand from that brief. Base for pose, proportions and walk only: Shining Force II's town cat (the NPC sheet,
npcs/npcs.png: a small animal sitting up front and back, walking on all fours in profile, its tail raised; D-103).

    python3 -I npc_cheeks.py            # writes out/npc-cheeks-map.png (SF2 order)
    python3 -I npc_cheeks.py down_a     # ASCII of one frame
    python3 -I npc_cheeks.py --sheet    # the review sheet, .snaps/art/ch3/npc-cheeks-passN.png (never overwrites)

The sheet is built here (not in present_npc.py, which this file only reads): the frames at 8x, 4x and 1x beside the
SF2 cat, beside Lyra and Morty on the game's grass, on the Courtyard's lawn under Ambrosia at 1x and 3x, the measure
table with the base-overlap check, and the guesses.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")

PAL = {
    "#": 0x000000,  # ink; also the eyes and the nose
    "W": 0xF6E8C8,  # cream: the belly, the muzzle, the eye rings
    "w": 0xD2B68A,  # cream, shade
    "O": 0xF09C50,  # russet, lit: the sheen on his head and back, the tail's lit fur
    "R": 0xC8662A,  # russet
    "r": 0x8C4218,  # russet, shade
    "d": 0x50220E,  # the deepest fur: the ear tufts, the tail's core
}
ORDER = ["up_a", "up_b", "right_a", "right_b", "left_a", "left_b", "down_a", "down_b"]
SHADOW = {22: (5, 14), 23: (6, 13)}           # front and back, under the body (the tail stands clear of it)
SHADOW_SIDE = {22: (6, 20), 23: (7, 19)}      # in profile, the length of him


def patch(text):
    """Rows for G.paste from a block like G.parse's, but any height ('.' keeps, '_' erases)."""
    return [ln.strip()[3:] if ln.strip()[:2].isdigit() else ln.strip() for ln in text.strip("\n").split("\n")]


def finish(rows, shadow=SHADOW):
    return G.shadow(G.outline(G.norm(rows)), shadow)


def art(text):
    """A frame from numbered rows, each padded on the right to 24 (rows not given are empty)."""
    g = ["." * 24 for _ in range(24)]
    for ln in text.strip("\n").split("\n"):
        ln = ln.strip()
        y, r = int(ln[:2]), ln[3:]
        assert len(r) <= 24, (y, r)
        g[y] = r + "." * (24 - len(r))
    return g


# Pass 2 (sent back: pass 1 stood as tall as Morty): half Morty's height, the tail's curl on row 7, his ears' tufts on
# row 12, the body ten rows.
# Front: sitting up on his haunches, his cheeks stuffed round, his forepaws at his chest, the tail standing up behind
# him on his left (the viewer's right), bushy, curling over at its tip.
DOWN_A = art("""
07 ..............OOR
08 .............OORRr
09 ............ORr.RRr
10 ............Rr..ORr
11 ...............ORRr
12 .......d...d...ORRr
13 .......RdORd..ORRr
14 ......ORRRRRr.ORr
15 ......R#WRW#r.ORr
16 .....RWWW#WWWrRRr
17 .....rRWWWWWRrRr
18 ......rWRWRWr#Rr
19 ......RWWWWWRRr
20 ......RWWWWWRr
21 ......rRwwwwRr
22 .......WW..WW
""")

# Behind: the back of his round head and its two tufted ears; the bushy tail rising from his rump up his back on the
# viewer's left (his left, as the front's curl is on the viewer's right), over his head and curling out, an ink seam
# between the tail and his back so the two read apart.
UP_A = art("""
07 ......OOOR
08 .....OORRRr
09 .....rRr.RRr
10 .....rr..ORr
11 .........ORr
12 ........ORRr#d...d
13 ........ORRr#RdORd
14 ........ORRr#ORRRRr
15 ........OORRr#RRRRr
16 ........OORRr#RRRRr
17 .......rOORRr#RRRRr
18 .......rROORRr#RRRRr
19 .......rRRORRr#RRRRr
20 .......rRRRRRRRRRRRr
21 ........rrRRRRRRRrr
22 ..........WW...WW
""")

# In profile, facing right: hunched on all fours, mid-hop; a round head, a blunt nose, a stuffed cheek, short forelegs
# and long hind feet. A gathers (paws together under him, the back arched a row higher); B is the stride (forepaws
# reaching, hind feet pushing off, the body long and low), on the cat's timing. The tail rises from his rump, bushy,
# and curls forward over his back, its tip flicking back.
RIGHT_A = art("""
08 .......OOOR
09 ......OORRRr
10 ......rRr.RRr
11 ......rr..ORr
12 ..........ORr....d
13 .........ORRr#..dRd
14 .........ORRr#.ORORr
15 .........ORRRR#OR#WRr
16 ........rRRRRRRRRWWW#
17 ........rRRRRRRRWWWW
18 ........rRRRRRRwWWr
19 ........rRRRrRRWWr
20 .........rRRrrRWr
21 .........rWWWrRWW
22 ..........WWW..WW
""")

RIGHT_B = art("""
09 .......OOOR
10 ......OORRRr
11 ......rRr.RRr
12 ......rr..ORr.......d
13 ..........ORRr#....dRd
14 .........ORRRr#...ORORr
15 ........rRRRRRR#.OR#WRr
16 .......rRRRRRRRRRRRWWW#
17 .......rRRRRRRRRRWWWWr
18 ......rRRRRrrRRwwWWr
19 ......rRRr....rRWr
20 .....rRr.......rRr
21 ....rWWr........rWW
22 ....WW............W
""")


def edit(rows, changes):
    """Set single pixels: changes [(x, y, key)] ('.' clears)."""
    g = [list(r) for r in G.norm(rows)]
    for (x, y, c) in changes:
        g[y][x] = c
    return ["".join(r) for r in g]


# The B frames, front and back: he hops in place, the whole of him a row higher (the shadow stays on the ground), and
# the tail's tip flicks in a pixel.
DOWN_FLICK = [(12, 10, "."), (13, 10, "."), (11, 9, "O")]
UP_FLICK = [(5, 10, "."), (6, 10, "."), (4, 9, "r")]


def build():
    """The eight frames in SF2 order; left is right mirrored."""
    down_b = G.shift(edit(DOWN_A, DOWN_FLICK), 0, -1)
    up_b = G.shift(edit(UP_A, UP_FLICK), 0, -1)
    out = {"down_a": finish(DOWN_A), "down_b": finish(down_b), "up_a": finish(UP_A), "up_b": finish(up_b),
           "right_a": finish(RIGHT_A, SHADOW_SIDE), "right_b": finish(RIGHT_B, SHADOW_SIDE)}
    out["left_a"] = G.mirror(out["right_a"])
    out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


# ================================================================ the review sheet
CAT = (488, 532, 208, 284)        # the SF2 town cat on npcs/npcs.png: down pair, up pair, side pair (facing left)
NOTE = ("Cheeks, the squirrel who lives with Ambrosia in the Courtyard (D-474, D-475): a red squirrel in russet with a "
        "cream belly and tufted ears, his cheeks stuffed round, his bushy tail curling over his back. He sits up facing "
        "you and from behind, and hops in profile. Pass 2 (sent back: pass 1 stood as tall as Morty): half Morty's "
        "height, the tail included; the coin dropped (two pixels at this size, it no longer read as a coin).")
SOURCES = [
    "The brief (D-474, D-475, D-477): a squirrel who lives with Ambrosia",
    "  in the Courtyard; he hoards shiny things (the temple key is in his",
    "  stash) and he talks (Thump speaks with animals). No painting of him.",
    "Base: SF2's town cat (NPC sheet), for a small animal's pose only:",
    "  sitting up front and back, walking in profile, the tail raised.",
    "Size (pass 2): half Morty's height. The tail's curl on row 7 and his",
    "  feet on row 22 (16 px, the tail included); his ears' tufts on row 12",
    "  (the body 11 px; Morty's head on row 5); in profile 15-17 px long.",
    "Guesses (no painting), for the user to confirm:",
    "  - a red squirrel: russet coat, cream belly and muzzle, tufted ears;",
    "  - his cheeks drawn stuffed round (his name);",
    "  - his forepaws held at his chest (no coin: pass 1's read as a coin",
    "    at its size; at this size it was a two-pixel speck);",
    "  - he sits up when he faces you or turns away, and hops on all fours",
    "    in profile; front and back, his B frame is a hop in place;",
    "  - the tail rises on his left and curls out at the tip.",
    "Doubt: at 1x his face is three pixels of eye and nose; he reads by",
    "  his shape (the tail's curl, the ear tufts) more than his face.",
]


def courtyard_scene(me):
    """A crop of the Courtyard (ch3_lily.py's own render, read only) round Ambrosia, Cheeks and Lyra on its lawn."""
    import contextlib
    import io
    sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "art-tiles")))
    with contextlib.redirect_stdout(io.StringIO()):
        import ch3_kit as K
        import ch3_lily as L
        kit, S_, cells, S_c = L.cy_kit()
        g, _ = L.cy_grid()
        im = L.cy_render(kit, g)
    lyra = K.cast("lyra")
    crop = im.crop((7 * 24, 10 * 24, 17 * 24, 19 * 24))
    for (spr, x, y) in ((me["down_a"], 6, 6), (me["right_a"], 1, 4), (lyra["down_a"], 3, 6),
                        (me["left_b"], 8, 5)):
        crop.alpha_composite(spr, (x * 24, y * 24))
    return crop


def sheet():
    import contextlib
    import io
    from PIL import Image, ImageDraw
    import measure as M
    import present_townsfolk as PT
    from present import BG, DIM, F, FM, FS, INK, LABELS, mono, strip_of
    fr = build()
    frames = [G.to_image(fr[k], PAL) for k in ORDER]
    me = dict(zip(ORDER, frames))
    base = PT.npc_sheet_frames(*CAT)
    hs, bs = strip_of(frames), strip_of(base)
    tmp = os.path.join(OUT, "npc-cheeks-map.png")
    os.makedirs(OUT, exist_ok=True)
    hs.save(tmp)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        M.report([tmp])
        print("Base overlap: npc-cheeks-map.png against the SF2 town cat's frames (npcs/npcs.png)")
        print("\n".join(PT.overlap_lines(frames, base)))
    table = buf.getvalue().rstrip().split("\n")
    snaps = os.path.normpath(os.path.join(HERE, "..", "..", ".snaps", "art", "ch3"))
    n = 1
    while os.path.exists(os.path.join(snaps, "npc-cheeks-pass%d.png" % n)):
        n += 1
    out = os.path.join(snaps, "npc-cheeks-pass%d.png" % n)

    W, H = 1660, 2600
    im = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(im)
    x0 = 32
    d.text((x0, 14), "Cheeks map sprite, pass %d (24x24, SF2 order). Base body: Shining Force II's town cat (npcs.png; "
                     "pose, proportions, walk timing only). No painting: drawn from the brief." % n, fill=INK, font=F)
    line, ly = "", 38
    for wd in NOTE.split():
        if d.textlength(line + wd, font=FS) > W - 2 * x0:
            d.text((x0, ly), line, fill=DIM, font=FS)
            ly += 17
            line = ""
        line += wd + " "
    d.text((x0, ly), line, fill=DIM, font=FS)
    y = ly + 28
    for title, s_ in (("Cheeks, pass %d: 8x" % n, hs), ("Base: the SF2 town cat (SEGA, reference only, not shipped): 8x", bs)):
        d.text((x0, y), title, fill=INK, font=FS)
        y += 18
        im.alpha_composite(G.preview(s_, 8), (x0, y))
        for i, lab in enumerate(LABELS):
            d.text((x0 + i * 192 + 4, y + 194), lab, fill=DIM, font=FM)
        y += 192 + 22
    d.text((x0, y), "4x: Cheeks (left), base (right)", fill=INK, font=FS)
    y += 18
    im.alpha_composite(G.preview(hs, 4, grid=False), (x0, y))
    im.alpha_composite(G.preview(bs, 4, grid=False), (x0 + 768 + 32, y))
    y += 96 + 16
    top = y
    d.text((x0, y), "1x: Cheeks, base", fill=INK, font=FS)
    im.alpha_composite(G.preview(hs, 1, grid=False), (x0, y + 22))
    im.alpha_composite(G.preview(bs, 1, grid=False), (x0 + 200, y + 22))
    hero = PT.hero("lyra")
    import npc_morty
    mf = npc_morty.build()
    morty = {k: G.to_image(v, npc_morty.PAL) for k, v in mf.items()}
    sc = Image.new("RGBA", (24 * 9, 24 * 3))
    for j in range(3):
        for i in range(9):
            sc.alpha_composite(PT.tile("grass", (i + j) % 2), (i * 24, j * 24))
    for i, spr in enumerate([hero["down_a"], me["down_a"], me["right_a"], me["up_a"], morty["down_a"], me["left_a"],
                             hero["left_a"], me["down_b"], morty["right_a"]]):
        sc.alpha_composite(spr, (i * 24, 24))
    d.text((x0, y + 60), "Beside Lyra and Morty (approved) on the game's grass tile: 1x, and 3x (about the phone's 2.6x)",
           fill=INK, font=FS)
    im.alpha_composite(sc, (x0, y + 82))
    d.text((x0 + sc.width + 12, y + 90), "Lyra, then Cheeks down A, right A, up A, Morty,", fill=DIM, font=FM)
    d.text((x0 + sc.width + 12, y + 106), "Cheeks left A, Lyra, Cheeks down B, Morty", fill=DIM, font=FM)
    big = sc.resize((sc.width * 3, sc.height * 3), Image.NEAREST)
    im.alpha_composite(big, (x0, y + 82 + sc.height + 10))
    yy = max(y + 82 + sc.height + 10 + big.height + 16, top + 22 + 126 + len(SOURCES) * 15 + 16)
    cy = courtyard_scene(me)
    d.text((x0, yy), "On the Courtyard's lawn under Ambrosia (the Lily's approved art), with Lyra: 1x and 3x. For scale "
                     "only: where he stands is not decided here.", fill=INK, font=FS)
    im.alpha_composite(cy, (x0, yy + 22))
    im.alpha_composite(cy.resize((cy.width * 3, cy.height * 3), Image.NEAREST), (x0 + cy.width + 24, yy + 22))
    yy += 22 + cy.height * 3 + 16
    dx = x0 + 760
    d.text((dx, top), "Design sources", fill=INK, font=FS)
    sy = top + 22
    im.alpha_composite(G.preview(frames[6], 4, grid=False), (dx, sy))
    im.alpha_composite(G.preview(frames[2], 4, grid=False), (dx + 104, sy))
    im.alpha_composite(G.preview(frames[0], 4, grid=False), (dx + 208, sy))
    d.text((dx, sy + 100), "Cheeks down A, right A, up A at 4x", fill=DIM, font=FM)
    mf_ = mono()
    for i, line in enumerate(SOURCES):
        d.text((dx, sy + 126 + i * 15), line, fill=INK, font=mf_)
    ty = yy
    d.text((x0, ty), "measure.py (a check, not a score)", fill=INK, font=FS)
    lines = table[2:]
    for i, line in enumerate(lines):
        d.text((x0, ty + 20 + i * 15), line, fill=INK, font=mf_)
    bottom = ty + 20 + len(lines) * 15 + 20
    im = im.crop((0, 0, W, min(H, bottom)))
    os.makedirs(snaps, exist_ok=True)
    im.save(out)
    return out


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:] == ["--sheet"]:
        print("wrote", sheet())
        sys.exit()
    if sys.argv[1:]:
        for k in sys.argv[1:]:
            print(G.ascii(fr[k], k))
        sys.exit()
    os.makedirs(OUT, exist_ok=True)
    G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(OUT, "npc-cheeks-map.png"))
    print("wrote", os.path.join(OUT, "npc-cheeks-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
