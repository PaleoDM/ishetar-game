"""The den's cave mouth on the world map (playtest note 47): three one-square options for the user to pick from.
NOT WIRED. Nothing here is exported, and nothing in tiles.build() imports it; the world map and its `den-mouth-rock`
object are left as they are until the user picks.

    python3 -I cave_options.py     # writes .snaps/art/cave-options/cave-options.png (outside git)

The user's words: today's `cave-mouth` object (a big grey boulder with a black hole over 2x2 squares) is "garish and
weird", and the mouth "should only be one square". Their reference is a Shining Force II screenshot: a single rounded
arched opening about one tile wide, near-black inside with a few grey ridge highlights curving over the arch, cut straight
into a tall streaky grey-and-white rock face that is the mountain terrain itself, a short strip of grass leading up to it.

Where it would sit: on (15,21), today's cave-floor square at the foot of the den's 2x2 block. Its south neighbour (15,22)
is open highland and its west neighbour (14,21) grass, so the party walks up to it from the south or the west, and the
den's walk-on location shrinks to that one square. The rock round it: (15,20) above it (today cave floor, so open; it
would become rock), and (16,20) and (16,21) beside it (today cave wall, blocked, so only their art changes). Those three
squares join the hills that start at x 17. A mouth drawn as terrain is under the hero, so it can never hide him (note 16).

    1. close to the reference: grey streaky rock with diagonal strokes, the arch with ridge highlights over it, grass in
       front; the three squares round it are the same grey rock (a new tile, `mouthRock1`).
    2. our world map's cliffs: the ridge's brown broken rock and strata (coast.py), a two-tier face with the arch in its
       lower tier; the three squares round it are the existing `ridge`, which draws its own cliff face.
    3. the PM's pick: the mouth cut into one of our tan hills, the mountain terrain this map already has, the arch's ridge
       highlights in the hills' own light; the three squares round it are the existing `hills`.

Drawn by hand like coast.py: hand-written rows and runs, hand-chosen spans and coordinates, no rng and no formula
shading. The arch's shape is a list of hand-chosen half-widths; the rings over it follow those spans out by a pixel each.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402
from kit import N, T, to_image  # noqa: E402
from coast import runs, grid, specks  # noqa: E402
import mock  # noqa: E402
import tiles as tl  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, ".snaps", "art", "cave-options")
MOUTH = (15, 21)
AROUND = [(15, 20), (16, 20), (16, 21)]

# The arch: half-width per row from its crown down to the threshold (hand-chosen), centred between x 11 and 12.
ARCH_TOP = 7
ARCH_HW = [2, 4, 5, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7]   # rows 7..20; row 21 is the threshold


def arch_cells(top=ARCH_TOP, hw=ARCH_HW, grow=0):
    """The pixels of the opening (grow=0) or of the ring `grow` pixels outside it."""
    cells = set()
    rows = [(top + i, w) for i, w in enumerate(hw)]
    for (y, w) in rows:
        for x in range(12 - w - grow, 12 + w + grow):
            cells.add((x, y))
    for g in range(1, grow + 1):  # the ring also rises over the crown
        w0 = hw[0] + grow - g
        for x in range(12 - w0, 12 + w0):
            cells.add((x, top - g))
    return cells


def carve(t, inside, rings, foot):
    """Cut the arch into a face: the rings over it (outermost first), the dark inside, the threshold row."""
    for grow, key in rings:
        ring = arch_cells(grow=grow) - arch_cells(grow=grow - 1)
        for (x, y) in ring:
            if 0 <= x < N and 0 <= y < N and y <= 20:
                t.set(x, y, key(x, y) if callable(key) else key)
    for (x, y) in arch_cells():
        t.set(x, y, inside(x, y) if callable(inside) else inside)
    for x in range(5, 19):
        t.set(x, 21, foot)
    return t


def grass_strip(t, y0):
    """The short strip of grass in front of the mouth (rows y0..23): the base green, a lit tuft, the lip on the rock."""
    for y in range(y0, N):
        for x in range(N):
            t.set(x, y, "d")
    for (x, y, k) in [(3, y0 + 1, "e"), (4, y0 + 2, "c"), (19, y0 + 1, "c"), (20, y0 + 1, "e"), (12, N - 1, "c"), (8, N - 1, "e")]:
        if y < N:
            t.set(x, y, k)
    return t


# ---------------------------------------------------------------- 1: close to the reference (grey streaky rock)
# Cool stone n o p q r s, the SF2 mountain's near-monochrome grey and white. Each streak climbs to a lit edge (q r s) and
# drops to its shadow (o n); the row below is the row above slid one pixel east, so the strokes run diagonally and the
# square meets itself on every side. Breaks and cracks placed by hand keep it from reading as a print.
STREAK = "pqrsqonppqrsrqonpqsqonpp"
assert len(STREAK) == N


def mouth_rock1():
    """Grey streaky rock for the squares round the mouth (blocked)."""
    t = T("p")
    for y in range(N):
        row = STREAK[-y:] + STREAK[:-y] if y else STREAK
        for x, k in enumerate(row):
            t.set(x, y, k)
    # breaks in the strokes and a few cracks, by hand, so the face reads as rock and not as a print
    specks(t, [(6, 3, "q"), (15, 9, "q"), (2, 16, "q"), (20, 19, "q"), (9, 21, "r"), (17, 4, "n"), (4, 11, "n"),
               (13, 15, "n"), (22, 12, "o"), (3, 0, "q"), (4, 1, "p"), (12, 1, "p"), (13, 2, "q"), (21, 5, "p"),
               (22, 6, "q"), (8, 7, "p"), (9, 8, "q"), (18, 10, "p"), (1, 9, "o"), (2, 10, "n"), (11, 12, "p"),
               (12, 13, "q"), (19, 14, "o"), (20, 15, "n"), (6, 17, "p"), (7, 18, "q"), (15, 19, "p"), (16, 20, "q"),
               (0, 21, "o"), (23, 22, "p"), (10, 23, "q")])
    return t


def mouth1():
    """The mouth, option 1: the arch cut into the grey streaky face, near-black inside, grey ridge highlights curving
    over it, an ink foot, grass in front."""
    t = mouth_rock1()
    carve(t, lambda x, y: "#" if y > ARCH_TOP + 1 or 10 <= x <= 13 else "n",
          [(4, "o"), (3, lambda x, y: "s" if (x + y) % 3 else "r"), (2, "q"), (1, "n")], "n")
    for y in range(ARCH_TOP + 2, 21):  # the inside's faint far wall
        if y % 4 == 1:
            t.set(11, y, "n")
    for x in range(N):  # the face's foot either side of the mouth
        if t.get(x, 21) not in ("n", "#"):
            t.set(x, 21, "#")
    return grass_strip(t, 22)


# ---------------------------------------------------------------- 2: our world map's cliffs (the ridge's brown rock)
# The ridge's ramp: i base, j and k lit, l the crest, h and U shade. A two-tier face: the ridge's broken top across rows
# 0-3, its lit crest, then strata over the arch, an ink foot, grass in front.
FACE2 = [
    "iijiiiiihiiiijiiiiiihiii",
    "ijkjiiihUiiikjjiiihUiiii",
    "ijjiiihhiiiijjiiihhiiiji",
    "iiiiihUiiiiiiiiihiiiiiii",
    "iikiiiiikkiiiiiikiiiikii",
    "kkklkkkkkklkkkkkkkllkkkk",
    "jjjjjjhjjjjjjjjhjjjjjjhj",
    "jjijjjhjjjijjjjhjjjijjhi",
    "jiijjhhjjiijjjhhjjiijjhi",
    "iiijjhijjiiijjhijjiiijhi",
    "iihjjhiijihijjhiijihijhh",
    "ihhijhiiihhhijhiihihhihh",
    "hhhiihhihhhhhihhhhhhhhhh",
    "jjijjjhjjjijjjjhjjjijjhi",
    "jiijjhhjjiijjjhhjjiijjhi",
    "iiijjhijjiiijjhijjiiijhi",
    "iihjjhiijihijjhiijihijhh",
    "ihhijhiiihhhijhiihihhihh",
    "hhhiihhihhhhhihhhhhhhhhh",
    "UhhhhUhhhUhhhhUhhhhUhhhU",
    "UhhhUhhhhUhhhhUhhhUhhhhU",
    "########################",
]


def mouth2():
    """The mouth, option 2: the arch in the lower tier of a two-tier brown ridge face, its rings in the ridge's light."""
    assert all(len(r) == N for r in FACE2)
    t = T.of(FACE2 + ["d" * N] * (N - len(FACE2)))
    carve(t, lambda x, y: "#" if y > ARCH_TOP + 1 or 10 <= x <= 13 else "U",
          [(3, "h"), (2, lambda x, y: "l" if (x + y) % 3 else "k"), (1, "U")], "U")
    for x in range(N):
        if t.get(x, 21) not in ("U", "#"):
            t.set(x, 21, "#")
    return grass_strip(t, 22)


# ---------------------------------------------------------------- 3: cut into one of our tan hills (the PM's pick)
# The hills' ramp: j base (the highland), k and l the lit west face, m the light on the crest, i and h the shaded east
# face and rim. One broad mound fills the square, the arch at its foot, the ridge highlights over the arch in l and m
# (the SF2 brown mountain's cave, in our hills' own light), its inside in the cave dark U and ink.
HILL3 = [
    "j24",
    "j7 k l6 i2 j8",
    "j5 k l4 m l3 k i j2 i j5",
    "j4 k l5 k4 l k i j3 i j3",
    "j3 k l4 k8 l k i j2 i j2",
    "j2 k l3 k12 i j2 i j2",
    "j k l3 k5 l k9 i j i j",
    "j k l2 k16 i j2 i",
    "k l2 k18 i j i",
    "k l k19 i j h",
    "k l k19 i i h",
    "k2 k19 i i h",
    "k k20 i i h",
    "k k20 i h h",
    "k k20 i h h",
    "k k20 i h h",
    "k k19 i i h h",
    "i k19 i i h h",
    "i k18 i i h3",
    "i2 k17 i h4",
    "i3 i17 h4",
]


def mouth3():
    """The mouth, option 3: a tan hill with the arch at its foot, the ridges over it in the hill's own light."""
    t = grid(HILL3 + ["j24"] * (N - len(HILL3)))
    carve(t, lambda x, y: "#" if y > ARCH_TOP + 1 or 10 <= x <= 13 else "U",
          [(4, "k"), (3, lambda x, y: "m" if (x + y) % 3 == 0 else "l"), (2, "k"), (1, "h")], "h")
    for (x, y) in [(3, 4), (20, 6), (2, 12), (21, 15)]:   # a fold or two on the hill's flanks
        t.set(x, y, "i")
    for x in range(N):
        if t.get(x, 21) not in ("h", "#"):
            t.set(x, 21, "i")
    return grass_strip(t, 22)


# ---------------------------------------------------------------- the review sheet

OPTIONS = [
    ("1  close to the reference", mouth1, "mouthRock1",
     "Grey streaky rock, arch with grey ridges over it, grass in front. Round it: the same grey rock (new). Reads as SF2, but grey among our tan hills."),
    ("2  our map's cliffs", mouth2, "ridge",
     "The ridge's brown rock and strata, the arch in the lower tier. Round it: the existing ridge, which draws its own cliff face."),
    ("3  cut into our hills (PM's pick)", mouth3, "hills",
     "One of our tan hills with the arch at its foot, ridges in the hill's own light. Round it: the existing hills."),
]


def place(S, grid_rows, mouth_tile, around_tile):
    g = [row[:] for row in grid_rows]
    g[MOUTH[1]][MOUTH[0]] = "_mouth"
    for (x, y) in AROUND:
        g[y][x] = around_tile
    S = dict(S)
    S["_mouth"] = {"variants": [mouth_tile], "edges": []}
    return g, S


def scene(S, g, m, objs, spr, with_den_object=False):
    """The world map with its objects and the hero on the approach; an option replaces the den's object, so it's left out."""
    im = mock.render_map(S, g)
    things = [{"at": e["at"], "art": e["art"]} for e in m["entities"] if e.get("kind") == "object" and e.get("art") in objs
              and (with_den_object or e["id"] != "den-mouth-rock")]
    things.append({"at": {"x": 15, "y": 22}, "hero": "azrael", "frame": "up0"})
    mock.draw_things(im, things, objs, spr)
    return im


def cave_mouth_object():
    """Today's object, for the 'today' panel: the exported sprite on its 72x48 sheet, as sprites.ts registers it."""
    import json
    j = json.load(open(os.path.join(ROOT, "content", "ishetar", "art", "sprites", "cave-mouth-object.json")))
    pal = {k: int(v[1:], 16) for k, v in j["palette"].items()}
    art = Image.new("RGBA", (72, 48), (0, 0, 0, 0))
    px = art.load()
    for y, r in enumerate(j["rows"]):
        for x, c in enumerate(r):
            if c != ".":
                v = pal[c]
                px[24 + x, y] = ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255)
    return art


def main():
    os.makedirs(OUT, exist_ok=True)
    S = mock.load_exported()
    g0, m = mock.load_map("world-map")
    objs = mock.load_objects()
    objs["cave-mouth"] = cave_mouth_object()
    spr = mock.all_heroes()
    S["mouthRock1"] = {"variants": [mouth_rock1()], "edges": []}
    box = (11, 16, 21, 24)   # the den and the squares round it
    k, pad = 3, 14
    panels = [("today", scene(S, g0, m, objs, spr, with_den_object=True),
               "Today: the 2x2 'cave-mouth' object over (15-16, 20-21), the den's walk-on 3x2 at (14,20).", None)]
    for (title, fn, around, line) in OPTIONS:
        g, S2 = place(S, g0, fn(), around)
        panels.append((title, scene(S2, g, m, objs, spr), line, fn()))
    crops = [p[1].crop((box[0] * N, box[1] * N, box[2] * N, box[3] * N)) for p in panels]
    cw, ch = crops[0].width * k, crops[0].height * k
    W = pad + len(panels) * (cw + pad)
    H = pad + 20 + ch + pad + 24 * 6 + 46 + pad
    sheet = Image.new("RGB", (W, H), mock.BG)
    d = ImageDraw.Draw(sheet)
    d.text((pad, 4), "Note 47: the den's cave mouth, one square at (15,21), three options in place on the world map (3x), "
                     "the hero on the approach at (15,22). Not wired; the user picks.", fill=(235, 235, 235))
    for i, ((title, _, line, tile), crop) in enumerate(zip(panels, crops)):
        x = pad + i * (cw + pad)
        d.text((x, pad + 6), title, fill=(250, 230, 120))
        sheet.paste(crop.resize((cw, ch), Image.NEAREST), (x, pad + 20))
        # the mouth square outlined, so it is plain which square is the den
        mx, my = (MOUTH[0] - box[0]) * N * k + x, (MOUTH[1] - box[1]) * N * k + pad + 20
        if tile is not None:
            d.rectangle((mx, my, mx + N * k - 1, my + N * k - 1), outline=(250, 230, 120))
            big = to_image(tile.rows()).resize((N * 6, N * 6), Image.NEAREST)
            sheet.paste(big, (x, pad + 20 + ch + pad))
            d.text((x + N * 6 + 10, pad + 20 + ch + pad), "the mouth alone, 6x", fill=(200, 200, 200))
        y = pad + 20 + ch + pad + 24 * 6 + 6
        words, lines, cur = line.split(), [], ""
        for w in words:
            if len(cur) + len(w) + 1 > 52:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        for j, ln in enumerate(lines):
            d.text((x, y + j * 12), ln, fill=(225, 225, 225))
    out = os.path.join(OUT, "cave-options.png")
    sheet.save(out)
    print("wrote", out, sheet.size)
    for (title, fn, _, _) in OPTIONS:
        n = len({c for r in fn().rows() for c in r})
        print("  %-36s %2d colours" % (title, n))


if __name__ == "__main__":
    main()
