"""The Red Vale's overland tiles (DRAFT, not wired into the game), pass 2, for the user's review.

    python3 -I redvale.py            # writes the draft tiles to drafts/redvale/, the review sheet to
                                     # .snaps/art/tiles/red-vale-tiles-pass2.png, and prints the checks
    python3 -I redvale.py --check    # prints the checks only
    python3 -I redvale.py map        # the overworld layout mock from drafts/redvale/red-vale-map.json: writes
                                     # .snaps/art/tiles/red-vale-map-mock.png and red-vale-map-grid.png, and
                                     # prints the walking check

The look is the user's concept art (art-reference/red-vale/concept.webp, read for colour and mood only, never sampled):
a crater valley, braided red channels through dull yellow-olive ground, bare dead trees and low scrub, pines massed in
the north-east, a trail down the west side. The red is the user's: swampy and boggy, red with the rust of thousands of
iron gear left to rot after a battle.

What is new and what is reused (the user's approved plan):
- recoloured, not redrawn: the overland's grass and its flowers, from tiles.py with the same seeds, so every tuft,
  flower and bush sits where it does in Chapter 1: `valeGrass` (grass), `valeWeeds` (the flowers, as dry seed heads),
  `valeScrub` (the forest's bushes in the cliff-top's dull olive scrub, for the open ground). The woods stay Chapter
  1's as drawn (the user's call on pass 1): `valeForest` is the forest's own green bushes with only the ground under
  them in olive, for the edge of the north-east woods, so no bright green ground shows there.
- recoloured (pass 2): `valeRidge`, the crater's cliffs, Chapter 1's ridge with its crack tufts in olive.
- new: the rust bog, `rustBog0`/`rustBog1` (two frames, as water0/water1), standing water stained with iron: dark still
  pools with a dull oily sheen, still wavelets, flat mats of floating rust, gas bubbles; frame 1 moves only the sheen,
  the catch of light and a bubble, and terrain plays it at half the water's rate. `rustBogGear0`/`rustBogGear1`, the
  same bog with rotted battle gear breaking the surface (a helm, spear shafts, a shield), a separate id so the map
  places it by hand. Its edge bleeds instead of meeting the ground at a clean bank: a thin lip of red mud on the bog,
  and on the vale's flat ground beside it the mud runs on, with puddles of rust, fading through the rust's stain into
  the olive (GROUND_BLEED).
- new: `bogFord`, a causeway of packed earth and flat stepping stones, where the bog blocks walking; the bog laps at its
  flanks, so it reads as running across the channel whichever way the channel runs.
- new: `deadTree`, one bare tree on the vale's ground (every existing tree has a full crown), two shapes.
- reused as they are: the pines (the north-east woods) and the path (the trail). The path's grass lip fires only on
  Chapter 1's grass ids (tiles.GRASSY), so it gets a vale version in olive (PATH_EDGES, appended after its own edges
  when wired); the pines have no edges and a dark floor. The forest's own ground is bright grass, so the woods' edge
  uses `valeForest`.

Drawn by hand where it is new (literal rows and hand-placed stamps, no rng); the recolours run tiles.py's own
builders. The grammar holds (planning/design/tile-grammar.md): ground in the middle values with no ink, objects
outlined like the sprites, lit from the upper left, at most 15 colours a tile, marks never cross a tile's edge.

New colours: seven keys (NEW below), the vale's olive, the rust and its stain; everything else is kit.PAL's. Pass 2
pushed the rust a step toward the concept's brick red and took the orange accents off it (the stain was the wood's M,
the catch of light N). Nothing here is read
by the game: the tiles live in tools/art-tiles/drafts/redvale/, outside content/. Wiring it in later: NEW into
kit.PAL, build()'s tiles into tiles.build(), PATH_EDGES onto path, the TERRAIN entries into
terrain.json, the ids into keys.ts TILE_INDEX and catalog.json.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import N, PAL, T, to_image  # noqa: E402
import tiles as tl  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
DRAFTS = os.path.join(HERE, "drafts", "redvale")
SNAPS = os.path.join(ROOT, ".snaps", "art", "tiles")

# ================================================================ the palette: seven new keys
NEW = {
    # the vale's ground, the concept's dull yellow-olive: shade (tuft roots, the lip's edge), base, lit blade tips
    "/": 0x686028, ",": 0x8A7E34, "'": 0xACA04C,
    # the rust, brick red as the concept's channels (pass 2: a step redder than pass 1's 5C2814 8C3E1C A85A28): the
    # bog's dark (pool rims, sediment), its base, its lit rust (mud, wavelets, floating mats)
    "`": 0x5A2216, "|": 0x923A22, "?": 0xAA4E2C,
    # the rust's stain on the earth, a dull brick-brown (pass 2: in place of the wood's ochre M, which read orange)
    '"': 0x8A5034,
}
STAIN = '"'
assert not set(NEW) & set(PAL), set(NEW) & set(PAL)
VPAL = dict(PAL)
VPAL.update(NEW)

# Chapter 1's greens -> the vale's olive. Ground only: d base, c tuft roots, e tips, f glints, b a shadows. The darks
# are the cliff-top's olive earth ( ) and the glint its pale straw }.
OLIVE = str.maketrans({"a": "(", "b": ")", "c": "/", "d": ",", "e": "'", "f": "}", "g": "}"})
GROUND = (",", "/", "'", "}")


def recolour(t, table):
    return T.of([r.translate(table) for r in t.rows()])


def put(t, rows, x, y):
    """Stamp literal rows ('.' skips); marks never cross the tile's edge."""
    assert 0 <= x and x + max(len(r) for r in rows) <= N and 0 <= y and y + len(rows) <= N, (x, y, rows)
    t.stamp(rows, x, y)
    return t


def dots(t, pts):
    for (x, y, c) in pts:
        t.set(x, y, c)
    return t


# ================================================================ 1. the recolours
def vale_grass(v):
    """Chapter 1's grass (tiles.build(): grass(1), grass(2), grass(3, patch=True)) in the vale's olive."""
    return recolour([tl.grass(1), tl.grass(2), tl.grass(3, patch=True)][v], OLIVE)


# the flowers as dry seed heads: white -> bleached bone, yellow -> straw, pink -> rust, violet -> grey
SEEDS = str.maketrans({"S": "w", "P": "k", "W": "?", "X": "u"})


def vale_weeds(v):
    """Chapter 1's flowers (grassFlowers: flowers(21), flowers(22)) on the vale's olive, the heads gone to seed."""
    t = [tl.flowers(21, ["white", "yellow"]), tl.flowers(22, ["pink", "white", "violet"])][v]
    return recolour(recolour(t, SEEDS), OLIVE)


def bush_on(t, r, cx, cy, rx, ry, ramp, glint):
    """tiles.bush_on with its colours as parameters (the same rng draws, so the same bush): `ramp` dark to lit,
    `glint` the lit specks; the shadow falls on the vale's ground as ')' and on another bush as ramp[1]."""
    m = tl.blob_mask(r, cx, cy, rx, ry, bumps=6, bump_r=min(rx, ry) * 0.55)
    m = {(x, y) for (x, y) in m if 1 <= x <= 22 and 1 <= y <= 22}
    for (x, y) in m:
        for (sx, sy) in ((x + 1, y + 2), (x, y + 2)):
            if (sx, sy) not in m:
                k = t.get(sx, sy)
                if k in GROUND:
                    t.set(sx, sy, ")")
                elif k in (ramp[2], ramp[3], ramp[4], glint):
                    t.set(sx, sy, ramp[1])
    tl.shade_balls(t, m, r, ramp, spacing=3.4, ball_r=2.3, gw=0.5, bias=0.12)
    tl.outline(t, m)
    for (x, y) in m:
        if t.get(x, y) == ramp[0] and r.random() < 0.3:
            t.set(x, y, "#")
        elif t.get(x, y) == ramp[4] and r.random() < 0.12:
            t.set(x, y, glint)
    return m


FOREST = [(41, [(8, 9, 6.5, 5), (16, 15, 6.2, 5)]), (42, [(15, 8, 6.2, 4.8), (7, 16, 6.0, 4.8)]),
          (43, [(12, 7, 5.2, 4.2), (6, 16, 4.6, 3.8), (17, 16, 5.0, 4.2)])]  # tiles.build()'s forest seeds and layouts


def vale_bushes(v, ramp, glint):
    seed, layout = FOREST[v]
    r = tl.rng(seed)
    t = recolour(tl.grass(seed + 3, tufts=4, specks=6, glints=1), OLIVE)
    for (cx, cy, rx, ry) in layout:
        bush_on(t, r, cx, cy, rx, ry, ramp, glint)
    return t


def vale_scrub(v):
    """The forest's bushes as the vale's low scrub: the cliff-top's dull olive scrub ramp, lit in the vale's olive."""
    return vale_bushes(v, ":;<>'", "}")


def vale_forest(v):
    """The forest's bushes as they are (green) on the vale's ground: the edge of the north-east woods."""
    return vale_bushes(v, "abcde", "f")


# ================================================================ 4. the dead tree
# A bare tree on the vale's ground, tall and spindly as the concept's: a thin trunk (u lit, t shaded) in its ink outline,
# limbs forking from it as dark strokes (u, with ink on their shaded side), the fine twigs in dark wood alone (t), and
# its thin shadow on the ground to the south-east. Two shapes, so a scatter of them doesn't read as one stamp. '.' is the
# ground. Drawn by hand: the limbs and twigs were laid out as hand-placed strokes and the rows below kept as drawn.
DEAD = [
    [
        "........................",
        ".....t.....t............",
        ".....t..tt.t.......ttt..",
        "......tt..tt..t.t.tt....",
        "...t..t...tu#t..t.t.....",
        "....t..u#..u#t...u#..t..",
        ".....tt.u#..u#..u#..t...",
        ".......tu#..u#..u#tt....",
        "..tt.....u#.u#.u#.......",
        "....tt...tu#u#u#........",
        "......ttt.u#u#u#........",
        "...........uuu#.........",
        "..........#ut#..........",
        "..........#ut#..........",
        "..........#ut#..........",
        "..........#ut#..........",
        "..........#ut#..........",
        "..........#ut#..........",
        "..........#ut#..........",
        ".........#uttt#.........",
        ".........#utttt#........",
        "..........#####.........",
        "........................",
        "........................",
    ],
    [
        ".....t........t.........",
        ".....t.t.......tt.......",
        ".....tt....t....t.......",
        "..t..t.....t....t..ttt..",
        "...t..t.t.t.....u#t.....",
        "....ttu#.tt....u#...t...",
        "......tu#.t....u#.tt....",
        ".......u#.t...u#tt......",
        "...tt..tu#.t.u#.........",
        ".....tt..u#tu#..........",
        "..........uu#......t....",
        ".........#ut#.....t.....",
        ".........#ut#uu#tt......",
        ".........#utu#..t.......",
        ".........#ut#....t......",
        ".........#ut#...........",
        ".........#ut#...........",
        ".........#ut#...........",
        ".........#ut#...........",
        "........#uttt#..........",
        "........#utttt#.........",
        ".........#####..........",
        "........................",
        "........................",
    ],
]
DEAD_SHADOW = [  # the trunk's shadow on the ground, falling to the south-east
    [(x, 21) for x in range(10, 17)] + [(x, 20) for x in range(15, 18)] + [(x, 22) for x in range(12, 15)],
    [(x, 21) for x in range(9, 16)] + [(x, 20) for x in range(15, 18)] + [(x, 22) for x in range(11, 14)],
]
DEAD_GROUND = [181, 182]  # grass seeds for the ground under each (3 tufts), as tiles.tree's ground


def dead_tree(v):
    t = recolour(tl.grass(DEAD_GROUND[v], tufts=3, specks=5, glints=0), OLIVE)
    for (x, y) in DEAD_SHADOW[v]:
        t.set(x, y, ")")
    put(t, DEAD[v], 0, 0)
    return t


# ================================================================ 2. the rust bog
# Standing water red with rust, on the water's structure (tiles.water: a flat base, darker swell, still lit lines over
# their dark, and the two frames), but it doesn't flow: no ripples sliding. Dark stagnant pools (` and J) carry a dull
# oily sheen (p q, the film iron leaves on still water); a few still reflections (? over `, M where the light catches);
# flat mats of floating rust (?); a bubble. Frame 1 moves only the sheen and the catch of light a pixel and lets a bubble
# rise or burst: slower and subtler than the water (and terrain animates it at half the water's rate, TERRAIN below).
MARK = {
    "deep": [".``````.", "``J`````", ".``````."],      # a still dark pool (its sheen on the middle row)
    "deep2": [".````.", "``J```", ".````."],
    "scum": [".??.", "????", ".??."],                    # a flat mat of floating rust
    "scum2": ["..??...", ".?????.", "??????.", ".???..."],
    "swell": ["``"],
    "swell3": ["```"],
    "tussock": [".}.}.", "}/}/'", ".)/))"],              # a hummock of dead sedge standing out of the bog
}
GLINT = {  # still wavelets, the light lying on them; frame 1 moves where it catches (v, pale: no orange) a pixel
    "w4": (["??v?"], ["?v??"]),
    "w3": (["?v?"], ["??v"]),
    "w2": (["??"], ["??"]),
    "w3b": (["???"], ["???"]),
}
SHEEN = (["up"], [".up"])   # the oily film on a pool, dull grey: frame 1 slides it a pixel
BUBBLE = ([".v.", ".?`"], [".??.", "?..?", ".??."])  # a bubble on the surface; in the other frame, the ring it leaves
# each variant: (marks, sheens, swell specks, bubbles (x, y, the frame the bubble shows in; the other shows its ring))
BOG = [
    ([("deep", 2, 4), ("w4", 13, 2), ("w3", 7, 11), ("w2", 18, 9), ("w3b", 3, 17), ("w4", 14, 20), ("scum", 16, 13),
      ("swell3", 11, 6), ("swell", 20, 4), ("swell", 2, 13), ("swell3", 9, 22), ("swell", 21, 17)],
     [(4, 5)], [(10, 1), (1, 9), (12, 16), (22, 12), (6, 20), (18, 23)],
     [(18, 5, 0), (7, 14, 1)]),
    ([("deep", 13, 10), ("w4", 2, 2), ("w3", 16, 4), ("w2", 9, 7), ("w3b", 4, 13), ("w4", 3, 21), ("w3", 15, 18),
      ("scum2", 3, 6), ("swell3", 20, 1), ("swell", 11, 15), ("swell", 19, 22), ("swell3", 8, 18)],
     [(15, 11)], [(13, 1), (22, 7), (1, 16), (11, 23), (22, 15), (7, 10)],
     [(20, 14, 0), (11, 3, 1)]),
    ([("tussock", 15, 12), ("deep2", 3, 4), ("w4", 10, 2), ("w3", 2, 15), ("w2", 18, 6), ("w3b", 9, 9), ("w4", 13, 20),
      ("scum", 4, 19), ("swell3", 17, 3), ("swell", 21, 10), ("swell", 8, 13), ("swell3", 2, 11)],
     [(4, 5)], [(1, 1), (14, 6), (22, 17), (11, 17), (20, 22), (1, 22)],
     [(9, 4, 0), (19, 16, 1)]),
]


def bog_surface(frame, layout):
    marks, sheens, swell, bubbles = layout
    t = T("|")
    for (x, y) in swell:
        t.set(x, y, "`")
    for (k, x, y) in marks:
        put(t, GLINT[k][frame] if k in GLINT else MARK[k], x, y)
    for (x, y) in sheens:
        put(t, SHEEN[frame], x, y)
    for (x, y, f) in bubbles:  # a bubble on the surface in one frame, the ring it leaves in the other
        put(t, BUBBLE[0] if f == frame else BUBBLE[1], x, y)
    return t


def bog_water(frame, v):
    return bog_surface(frame, BOG[v])


# ---------------------------------------------------------------- the rotted gear (rustBogGear)
# Iron gone to rust breaking the surface, outlined in ink like every object: rust-brown (L h) lit orange on the upper
# left (M N), here and there the grey of the iron still showing (p q); weathered shafts (v u t); where a piece meets
# the water, a dark ring (`) with rust caught against it (?). The bog round each is drawn for it, its pools and
# wavelets kept clear of the piece.
HELM = [  # a kettle helm, crown up, sunk to its brim
    "....######....",
    "...#qNMMLh#...",
    "..#qNMMMLLh#..",
    "..#pNMMLLLh#..",
    "..#NMMLLLhh#..",
    ".##MLLLLhhh##.",
    "#NNMMMLLLLhhh#",
    "#MMLLLLLhhhhh#",
    ".############.",
    "..`?``????``..",
]
SPEARS = [  # three spears leaning out of the bog: one with its leaf blade (grey iron, a rust spot), two snapped shafts
    "...#............",
    "..#q#...........",
    ".#qqp#..........",
    ".#qMp#..........",
    ".#qpp#..........",
    "..#p#...........",
    "..#v#.......#...",
    "..#vt#.....#v#..",
    "..#vt#.....#vt#.",
    "...#vt#....#vt#.",
    "...#vt#....#vt#.",
    "...#vt#....#vt#.",
    "...#vt#.....#vt#",
    "....#vt#....#vt#",
    "#...#vt#....#vt#",
    "v#..#vt#....#vt#",
    "vt#.#vt#...#vt#.",
    "vt#.`##`...`##`.",
    "##`..?.?....?.?.",
    "?.?.............",
]
SHIELD = [  # a round shield lying in the bog, tilted to us: the iron rim, the planks of its face, the boss
    "....######....",
    "..##qqqqpp##..",
    ".#qMMJNMJLLp#.",
    "#qMNMJMMJLLLp#",
    "#qMMJM###JLLp#",
    "#pMLJ#qqp#JLp#",
    "#pLLJ#qpo#JLo#",
    ".#pLJL###JLo#.",
    "..#pLLJLLJo#..",
    "`..##poooo##.`",
    ".````######``.",
    "...?.``??`.?..",
]
GEAR = [  # (piece, x, y, the bog under it)
    (HELM, 5, 6, ([("deep2", 15, 17), ("w4", 13, 2), ("w3", 2, 19), ("w2", 19, 9), ("scum", 2, 2), ("swell3", 8, 21)],
                  [(16, 18)], [(10, 1), (21, 4), (1, 9), (22, 14), (13, 21), (19, 22)], [(19, 5, 1)])),
    (SPEARS, 4, 2, ([("deep2", 15, 16), ("w4", 14, 2), ("w3", 2, 1), ("scum", 18, 9), ("w2", 1, 10), ("swell3", 9, 22)],
                    [(16, 17)], [(9, 1), (22, 6), (22, 12), (21, 21), (1, 14)], [(10, 11, 0)])),
    (SHIELD, 5, 6, ([("deep2", 15, 2), ("w4", 3, 3), ("w4", 14, 20), ("scum", 2, 18), ("w3", 10, 4), ("swell3", 19, 9)],
                    [(16, 3)], [(1, 1), (1, 12), (22, 15), (8, 21), (22, 22)], [(20, 12, 0)])),
]


def gear_water(frame, g):
    piece, x, y, layout = GEAR[g]
    t = bog_surface(frame, layout)
    rows = piece
    if frame:  # the rust caught against the piece shifts a pixel, as the sheen does
        rows = piece[:-1] + [piece[-1][1:] + "."]
    put(t, rows, x, y)
    return t


# ---------------------------------------------------------------- the bog's edge: red-stained mud, no clean bank
# The colour runs from the water into the ground rather than stopping at a line: the dark of the shallows (`), wet mud
# (L) and red mud the colour of the rust (?) on the bog's side; on the land's side, more red mud with puddles of rust
# water in it (|), then the rust's stain on the earth (M), fading out into the olive in patches. The bog's own lip stays
# thin, so where two lips meet at a corner of the bog they don't cut across each other; the wide stain is on the land's
# side (GROUND_BLEED), where two of them at a corner just merge. Each lip entry is one position along the side, read
# from the side inward; both repeat every 24 px, so a run of bog meets itself.
LIP = ["?L`", "??L`", "?L`", "??L`", "???L`", "??L`", "?L`", "?L``", "??L`", "?L`", "??L`", "???L`", "??L`", "?L`",
       "??L`", "?L`", "?L``", "??L`", "???L`", "??L`", "?L`", "?L`", "??L`", "?L`"]


def bog_lip(side):
    return tl.side_rows(side, lambda i: list(LIP[i]))


# the stain on the land's side, as rows from the edge inward ('.' leaves the ground as it is); drawn for the north side
# and turned for the others
GROUND_BLEED = [
    "??L???M??|??L??M???L??|?",
    "?M?|?MM?M?M??M?MM?M?M?M?",
    "M?MM.MM.MM.M?MM.MM.?M.MM",
    ".M...M..M.....MM.M...M..",
    "..M.......M.....M.......",
]


def ground_bleed(side):
    """GROUND_BLEED is written with M for the stain; it is drawn in STAIN."""
    return tl.side_rows(side, lambda i: [r[i].replace("M", STAIN) for r in GROUND_BLEED])


# ================================================================ 3. the ford
# A causeway across the bog: packed earth (j, lit grains k, dark grains i) stained with rust near the water (M), and a
# cluster of flat stepping stones in the middle (warm grey: v lit on the top and west, u body, t shaded on the bottom and
# east, their shadow on the earth i). It fills the square; where bog lies beside it, an edge cuts its flank back into the
# water (the bog's own base at the square's side, so the two meet), so a ford with bog north and south reads as a
# causeway running east-west, and the other way round. The stones keep to the middle 12 px, which no flank reaches.
STONE = {
    "A": [".vvvv.", "vvuuuu", "vuuuut", "vuuutt", ".tttt.", "..iiii"],
    "B": [".vvv.", "vuuuu", "vuuut", ".ttt.", "..iii"],
    "C": [".vv.", "vuuu", "vuut", ".tt.", "..ii"],
}
FORD_MARKS = [
    [("A", 6, 6), ("B", 13, 8), ("C", 8, 12), ("A", 12, 13)],
    [("B", 7, 7), ("A", 12, 5), ("A", 6, 12), ("C", 14, 13)],
]
FORD_SPECKS = [
    [(2, 2, "k"), (19, 3, "i"), (3, 19, "M"), (20, 20, "k"), (1, 11, "i"), (21, 10, "M"), (10, 1, "M"), (11, 21, "i"),
     (4, 4, "i"), (17, 1, "k"), (22, 15, "i"), (5, 22, "k"), (19, 18, "M"), (1, 6, "k")],
    [(3, 3, "i"), (18, 2, "k"), (2, 18, "k"), (21, 21, "i"), (1, 9, "M"), (22, 12, "k"), (11, 2, "i"), (12, 22, "M"),
     (20, 6, "i"), (5, 20, "i"), (16, 21, "k"), (2, 14, "i"), (21, 17, "M"), (8, 1, "k")],
]


def ford(v):
    t = T("j")
    dots(t, [(x, y, STAIN if k == "M" else k) for (x, y, k) in FORD_SPECKS[v]])
    for (k, x, y) in FORD_MARKS[v]:
        put(t, STONE[k], x, y)
    return t


FORD_WATER = [6, 6, 7, 7, 6, 5, 5, 6, 7, 7, 6, 6, 5, 6, 6, 7, 7, 6, 5, 5, 6, 6, 7, 6]


def ford_water(side):
    """The bog lapping at the causeway's flank: rust water from the square's side, the dark at the flank's foot, the
    wet line, then the flank's red mud and its rust stain on the earth."""
    def f(i):
        d = FORD_WATER[i]
        keys = ["|"] * (d - 4) + ["`", "h", "L", STAIN]
        if i % 7 == 3:
            keys[0] = "?"
        if side == "n":  # seen from the south, the flank facing north shows no face: the earth runs to the water
            keys[-1] = "j" if i % 3 else STAIN
        return keys
    return tl.side_rows(side, f)


# ================================================================ the set
BOG_IDS = ["rustBog0", "rustBog1", "rustBogGear0", "rustBogGear1"]
WET = BOG_IDS + ["bogFord"]  # the bog draws no mud lip toward these; the flat ground takes the stain where they lie
VALE_GROUND = ["valeGrass", "valeWeeds", "valeScrub", "valeForest", "deadTree"]
ON_GROUND = ["valeScrub", "valeForest", "deadTree"]  # the vale tiles with something standing on them: no stain edge,
# since it would cut across the bushes and the tree; a ford reaching one grows the olive lip on its end instead


def vale_fringe(side):
    """tiles.grass_fringe (the path's ragged grass lip) in the vale's olive."""
    return recolour(tl.grass_fringe(side), OLIVE)


def ridge_lip_vale(side):
    """coast.ridge_lip(side, grassy=True) with the vale's olive blades over the lip's foot."""
    import coast
    return recolour(coast.ridge_lip(side, True), OLIVE)


# the vale version of the path's grass lip, appended after the path's own edges when wired (keyed on the vale's ground)
PATH_EDGES = [{"side": s, "when": VALE_GROUND, "rows": vale_fringe(s).rows()} for s in "nesw"]

# the crater's cliffs (pass 2): Chapter 1's ridge (coast.ridge) as drawn, its two crack tufts per variant in the vale's
# olive instead of bright green, under its own id; its edges are the ridge's, keyed so a run of ridge (either id) draws
# no lip or face inside it, the olive blades over its lip where vale ground lies, the bare lip elsewhere
RIDGES = ["valeRidge", "ridge"]


def vale_ridge(v):
    import coast
    return recolour(coast.ridge(v), OLIVE)


def vale_ridge_edges():
    import coast
    lips = []
    for s in "nwe":
        lips.append({"side": s, "when": VALE_GROUND, "rows": ridge_lip_vale(s).rows()})
        lips.append({"side": s, "whenNot": VALE_GROUND + RIDGES, "rows": coast.ridge_lip(s, False).rows()})
    return lips + [{"side": "s", "whenNot": RIDGES, "rows": coast.ridge_face().rows()}]


def build():
    """The draft's new tiles, in the shape tiles.build() returns."""
    lip = [{"side": s, "whenNot": WET, "rows": bog_lip(s).rows()} for s in "nesw"]
    bleed = [{"side": s, "when": WET, "rows": ground_bleed(s).rows()} for s in "nesw"]
    S = {}
    S["valeGrass"] = {"variants": [vale_grass(v) for v in range(3)], "edges": bleed,
                      "note": "the Red Vale's ground: Chapter 1's grass recoloured to the concept's dull yellow-olive; "
                              "where bog or a ford lies beside it, the bog's red mud and rust stain bleed into it"}
    S["valeWeeds"] = {"variants": [vale_weeds(v) for v in range(2)], "edges": bleed,
                      "note": "Chapter 1's flowers on the vale's olive, gone to seed (bone, straw, rust, grey); the bog's "
                              "stain where bog lies"}
    S["valeScrub"] = {"variants": [vale_scrub(v) for v in range(3)],
                      "note": "the forest's low bushes, recoloured to dull olive scrub on the vale's ground"}
    S["valeForest"] = {"variants": [vale_forest(v) for v in range(3)],
                       "note": "the forest's green bushes on the vale's ground: the edge of the north-east woods"}
    S["valeRidge"] = {"variants": [vale_ridge(v) for v in range(2)], "edges": vale_ridge_edges(),
                      "note": "the crater's cliffs: Chapter 1's ridge with its crack tufts in the vale's olive; a lit lip "
                              "north and west, a dark one east, a cliff face where its south neighbour isn't ridge"}
    S["deadTree"] = {"variants": [dead_tree(v) for v in range(2)],
                     "note": "a bare dead tree on the vale's ground, ink outline (blocked, as the tree)"}
    for f in (0, 1):
        S["rustBog%d" % f] = {"variants": [bog_water(f, v) for v in range(3)], "edges": lip,
                              "note": "the rust bog, frame %d of 2 (variant k animates to variant k): stagnant water red "
                                      "with rust, dark pools with an oily sheen, floating rust; a thin lip of red mud "
                                      "where it meets anything but bog or a ford" % f}
        S["rustBogGear%d" % f] = {"variants": [gear_water(f, g) for g in range(3)], "edges": lip,
                                  "note": "the rust bog with rotted gear breaking the surface (a helm, spear shafts, a "
                                          "shield), frame %d of 2; placed by hand" % f}
    S["bogFord"] = {"variants": [ford(0), ford(1)],
                    "edges": [{"side": s, "when": BOG_IDS, "rows": ford_water(s).rows()} for s in "nesw"] +
                             [{"side": s, "when": ON_GROUND, "rows": vale_fringe(s).rows()} for s in "nesw"],
                    "note": "a causeway of packed earth and flat stepping stones across the bog; the bog laps at its "
                            "flanks, so it runs between the sides where no bog lies; the olive lip where scrub, forest "
                            "or a dead tree lies at its end (flat ground stains its end with mud instead)"}
    return S


# ================================================================ terrain (proposed; the user decides)
# The bog blocks walking as water does, crossed at the fords; it animates at half the water's rate (each frame twice).
TERRAIN = [
    {"id": "valeGrass", "kind": "open", "tile": "valeGrass"},
    {"id": "valeWeeds", "kind": "open", "tile": "valeWeeds"},
    {"id": "valeScrub", "kind": "rough", "cover": "plants", "tile": "valeScrub"},
    {"id": "valeForest", "kind": "rough", "cover": "plants", "tile": "valeForest"},
    {"id": "deadTree", "kind": "blocked", "tile": "deadTree"},
    {"id": "valeRidge", "kind": "blocked", "tile": "valeRidge"},
    {"id": "rustBog", "kind": "water", "tile": "rustBog0", "animate": ["rustBog0", "rustBog0", "rustBog1", "rustBog1"]},
    {"id": "rustBogGear", "kind": "water", "tile": "rustBogGear0",
     "animate": ["rustBogGear0", "rustBogGear0", "rustBogGear1", "rustBogGear1"]},
    {"id": "bogFord", "kind": "open", "tile": "bogFord"},
]
CLONE_OF = {"valeGrass": "grass", "valeWeeds": "grassFlowers", "valeScrub": "forest", "valeForest": "forest",
        "deadTree": "tree", "valeRidge": "ridge", "rustBog": "water0"}


# ================================================================ export (export.tile_json with the vale's palette)
def tile_json(tid, d):
    variants = [v.rows() for v in d["variants"]]
    edges = []
    for e in d.get("edges", []):
        out = {"side": e["side"]}
        for k in ("when", "whenNot", "andS"):
            if k in e:
                out[k] = e[k]
        out["rows"] = e["rows"]
        edges.append(out)
    used = {c for rows in variants + [e["rows"] for e in edges] for r in rows for c in r if c != "."}
    for rows in variants:
        assert len(rows) == N and all(len(r) == N for r in rows), tid
        assert "." not in "".join(rows), (tid, "variants are opaque")
        assert len({c for r in rows for c in r}) <= 15, (tid, "15 colours per tile at most")
    for e in edges:
        assert len(e["rows"]) == N and all(len(r) == N for r in e["rows"]), (tid, e["side"])
    return {"id": tid, "size": N, "source": "tools/art-tiles/redvale.py (draft, not in the kit)", "note": d.get("note", ""),
        "palette": {k: "#%06X" % VPAL[k] for k in sorted(used)}, "variants": variants, "edges": edges}


def write_drafts(S):
    os.makedirs(DRAFTS, exist_ok=True)
    for f in os.listdir(DRAFTS):  # a tile this draft no longer makes
        if f.endswith(".json") and f not in ("redvale.json", "red-vale-map.json") and f[:-5] not in S:
            os.remove(os.path.join(DRAFTS, f))
    for tid, d in S.items():
        with open(os.path.join(DRAFTS, tid + ".json"), "w") as f:
            json.dump(tile_json(tid, d), f, indent=1)
            f.write("\n")
    extra = {
        "status": "draft: not loaded by the game; tools/art-tiles/redvale.py writes it",
        "palette": {k: "#%06X" % v for k, v in NEW.items()},
        "terrain": TERRAIN,
        "cloneOf": CLONE_OF,
        "edgesFor": {"path": PATH_EDGES},
        "edgesNote": "appended after the path's own edges: the vale version of its grass lip, keyed on the vale's ground",
    }
    with open(os.path.join(DRAFTS, "redvale.json"), "w") as f:
        json.dump(extra, f, indent=1)
        f.write("\n")


# ================================================================ checks
def stats(t):
    from collections import Counter
    c = Counter(ch for r in t.rows() for ch in r)
    return len(c), c.most_common(1)[0][1] * 100 // (N * N)


def checks(S):
    out = []
    for tid, d in S.items():
        tile_json(tid, d)  # asserts
        cols = [stats(v) for v in d["variants"]]
        out.append("  %-13s %s" % (tid, " | ".join("%2d colours, base %2d%%" % c for c in cols)))
    for tid in ("rustBog", "rustBogGear"):  # frame k of variant v must differ only a little (subtle, in place)
        a, b = S[tid + "0"]["variants"], S[tid + "1"]["variants"]
        diff = [sum(1 for ra, rb in zip(x.rows(), y.rows()) for p, q in zip(ra, rb) if p != q) for x, y in zip(a, b)]
        out.append("  %s frame 0 -> 1: %s px change per variant" % (tid, "/".join(map(str, diff))))
    return out


# ================================================================ the review sheet
BG = (24, 20, 32)


def kit_with_drafts(S):
    """The exported kit as the game gets it, plus the draft tiles and the vale edges on path and ridge."""
    import mock
    kit = mock.load_exported()
    kit.update({k: {"variants": d["variants"], "edges": d.get("edges", [])} for k, d in S.items()})
    kit["path"] = dict(kit["path"], edges=list(kit["path"]["edges"]) + PATH_EDGES)
    return kit


ANIM = {"rustBog0": "rustBog1", "rustBogGear0": "rustBogGear1", "water0": "water1"}


def compose(kit, grid, x, y, frame=0):
    """mock.compose_cell, with frames for the bog: neighbours compared by their frame-0 id, as the game does."""
    import mock
    H, W = len(grid), len(grid[0])
    own = grid[y][x]
    tid = ANIM.get(own, own) if frame else own
    d = kit[tid]
    t = d["variants"][mock.variant_index(x, y, len(d["variants"]))].copy()

    def at(xx, yy):
        return grid[yy][xx] if 0 <= xx < W and 0 <= yy < H else own
    nbs = {"n": at(x, y - 1), "s": at(x, y + 1), "w": at(x - 1, y), "e": at(x + 1, y)}
    for e in d.get("edges", []):
        if mock.edge_applies(e, nbs[e["side"]], nbs["s"]):
            t.over(T.of(e["rows"]))
    return t


def render(kit, grid, frame=0):
    from PIL import Image
    im = Image.new("RGBA", (len(grid[0]) * N, len(grid) * N), BG + (255,))
    for y in range(len(grid)):
        for x in range(len(grid[0])):
            im.paste(to_image(compose(kit, grid, x, y, frame).rows(), VPAL), (x * N, y * N))
    return im


# The assembly patch: only to check that the pieces fit together with their edges, not a map layout.
PATCH_LEGEND = {".": "valeGrass", ",": "valeWeeds", "s": "valeScrub", "f": "valeForest", "D": "deadTree",
                "~": "rustBog0", "g": "rustBogGear0", "x": "bogFord", "G": "valeRidge", "P": "pines", "=": "path"}
PATCH = [
    "GG=GGGGPPP",
    "G.=.D.,fPP",
    "G.=....sfP",
    "G.=..~~x~~",
    "G.==g~~...",
    "G..=~~g~.,",
    "Gs.=.x.~..",
    "GD.=.~.~~~",
    "G..=,~s.~g",
]


def sheet(S):
    from PIL import Image, ImageDraw
    kit = kit_with_drafts(S)
    pad, k = 12, 3
    canvas = Image.new("RGBA", (1600, 1400), BG + (255,))
    d = ImageDraw.Draw(canvas)
    d.text((pad, 4), "The Red Vale, pass 2 (DRAFT, not wired): new and recoloured overland pieces at 3x with 1x beside "
                     "each; drawn in tools/art-tiles/redvale.py", fill=(230, 230, 230, 255))
    x, y = pad, 22
    rows = [
        [("grass", "grass (Ch1, for comparison)", [0]), ("valeGrass", "valeGrass", None), ("valeWeeds", "valeWeeds", None),
         ("deadTree", "deadTree", None)],
        [("valeRidge", "valeRidge", None), ("valeScrub", "valeScrub", None), ("valeForest", "valeForest", None),
         ("bogFord", "bogFord", None)],
        [("rustBog0", "rustBog f0", None), ("rustBog1", "rustBog f1", None)],
        [("rustBogGear0", "rustBogGear f0", None), ("rustBogGear1", "rustBogGear f1", None)],
    ]
    for line in rows:
        x = pad
        for (tid, name, only) in line:
            vs = kit[tid]["variants"]
            for i, v in enumerate(vs):
                if only is not None and i not in only:
                    continue
                im = to_image(v.rows(), VPAL)
                canvas.paste(im.resize((N * k, N * k), Image.NEAREST), (x, y))
                canvas.paste(im, (x + N * k + 4, y))
                d.text((x, y + N * k + 2), "%s v%d" % (name, i + 1) if only is None else name, fill=(230, 230, 230, 255))
                x += N * k + N + 4 + pad
            x += pad
        y += N * k + 28
    y += 8
    grid = [[PATCH_LEGEND[c] for c in row] for row in PATCH]
    d.text((pad, y), "assembly at 3x, frame 0 and frame 1 (only to check the pieces fit with their edges; not a map): "
                     "valeRidge G, pines, valeForest at the woods' edge, the path with its olive lip, the bog with its mud "
                     "lip and its stain on the ground, gear, two fords, dead trees, bushes, weeds", fill=(230, 230, 230, 255))
    y += 16
    x = pad
    for frame in (0, 1):
        im = render(kit, grid, frame)
        big = im.resize((im.width * k, im.height * k), Image.NEAREST)
        canvas.paste(big, (x, y))
        x += big.width + pad
    y += len(grid) * N * k + pad
    one = render(kit, grid, 0)
    canvas.paste(one, (pad, y))
    d.text((pad + one.width + 8, y), "the assembly at 1x", fill=(200, 200, 200, 255))
    y += one.height + pad
    canvas = canvas.crop((0, 0, canvas.width, y))
    os.makedirs(SNAPS, exist_ok=True)
    out = os.path.join(SNAPS, "red-vale-tiles-pass2.png")
    canvas.save(out)
    return out


# ================================================================ the overworld layout mock (DRAFT)
# The map's rows live in drafts/redvale/red-vale-map.json (terrain only: no entities, locations or spots), with a
# legend from its characters to terrain ids, since the vale's ids have no character in terrain.json yet.
MAP_FILE = os.path.join(DRAFTS, "red-vale-map.json")
CONCEPT = os.path.normpath(os.path.join(ROOT, "..", "art-reference", "red-vale", "concept.webp"))
TILE_OF = dict({t["id"]: t["tile"] for t in TERRAIN}, pines="pines", path="path")
KIND_OF = dict({t["id"]: t["kind"] for t in TERRAIN}, pines="blocked", path="open")
ENTRY = (5, 23)  # the path at the south edge: the party comes in from Chapter 1's Red Vale Pass


def load_vale_map():
    m = json.load(open(MAP_FILE))
    rows, legend = m["rows"], m["legend"]
    assert len(rows) == 24 and all(len(r) == 24 for r in rows), "24x24 rows"
    return rows, legend


def walkable(tid, bog_blocks):
    k = KIND_OF[tid]
    return k in ("open", "rough") or (k == "water" and not bog_blocks)


def reach(rows, legend, start, bog_blocks):
    H, W = len(rows), len(rows[0])
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for (nx, ny) in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen and walkable(legend[rows[ny][nx]], bog_blocks):
                seen.add((nx, ny))
                todo.append((nx, ny))
    return seen


def walk_check(rows, legend):
    out = []
    for bog_blocks in (True, False):
        seen = reach(rows, legend, ENTRY, bog_blocks)
        cut = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r)
               if walkable(legend[c], bog_blocks) and (x, y) not in seen]
        out.append("  bog %s: %d walkable cells reached from the entry %s; not reached: %s" % (
            "blocks" if bog_blocks else "walkable", len(seen), ENTRY, " ".join("%d,%d" % p for p in cut) or "none"))
    fords = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if legend[c] == "bogFord"]
    out.append("  fords: " + " ".join("%d,%d" % p for p in fords))
    return out


def map_image(S, rows, legend, k=3):
    from PIL import Image
    grid = [[TILE_OF[legend[c]] for c in r] for r in rows]
    im = render(kit_with_drafts(S), grid, 0)
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def map_mock(S):
    """red-vale-map-mock.png, as Chapter 1's world-map mock (mock.coast_map): the map at 3x with its edges, beside the
    user's concept art (reference only) at the same height."""
    from PIL import Image, ImageDraw
    rows, legend = load_vale_map()
    big = map_image(S, rows, legend)
    ref = Image.open(CONCEPT).convert("RGBA")
    ref = ref.resize((ref.width * big.height // ref.height, big.height), Image.LANCZOS)
    pad = 16
    c = Image.new("RGBA", (pad + big.width + pad + ref.width + pad, pad + 16 + big.height + pad), BG + (255,))
    d = ImageDraw.Draw(c)
    d.text((pad, 6), "The Red Vale overworld, terrain only (DRAFT, not wired): 24x24 in the pass 2 tiles, 3x, bog frame 0; "
                     "no places yet", fill=(230, 230, 230, 255))
    d.text((pad * 2 + big.width, 6), "the user's concept art (art-reference/red-vale/concept.webp, reference only), "
                                      "at the same height", fill=(230, 230, 230, 255))
    c.paste(big, (pad, pad + 16))
    c.paste(ref, (pad * 2 + big.width, pad + 16))
    out = os.path.join(SNAPS, "red-vale-map-mock.png")
    c.save(out)
    return out


def map_grid(S):
    """red-vale-map-grid.png: the same map at 3x with a faint grid and its column and row numbers on all four edges
    (counted from 0, as the map file and the game count them), so a spot can be named as "column 12, row 20"."""
    from PIL import Image, ImageDraw, ImageFont
    rows, legend = load_vale_map()
    k = 3
    big = map_image(S, rows, legend, k)
    cell = N * k
    over = Image.new("RGBA", big.size, (0, 0, 0, 0))
    o = ImageDraw.Draw(over)
    for i in range(1, 24):
        o.line((i * cell, 0, i * cell, big.height), fill=(255, 255, 255, 56), width=1)
        o.line((0, i * cell, big.width, i * cell), fill=(255, 255, 255, 56), width=1)
    big.alpha_composite(over)
    font = ImageFont.load_default(size=22)
    small = ImageFont.load_default(size=16)
    m, top = 40, 30
    c = Image.new("RGBA", (m + big.width + m, top + m + big.height + m), BG + (255,))
    d = ImageDraw.Draw(c)
    d.text((m, 6), "The Red Vale overworld (DRAFT): columns and rows count from 0, as the map file does. The party comes in "
                   "at column %d, row %d (the path at the south edge)." % ENTRY, fill=(230, 230, 230, 255), font=small)
    x0, y0 = m, top + m
    c.paste(big, (x0, y0))
    for i in range(24):
        cx, cy = x0 + i * cell + cell // 2, y0 + i * cell + cell // 2
        for (xy, anchor) in (((cx, y0 - 8), "ms"), ((cx, y0 + big.height + 8), "mt"),
                             ((x0 - 8, cy), "rm"), ((x0 + big.width + 8, cy), "lm")):
            hot = (i == ENTRY[0] and anchor in ("ms", "mt")) or (i == ENTRY[1] and anchor in ("rm", "lm"))
            d.text(xy, str(i), fill=(250, 230, 120, 255) if hot else (220, 220, 220, 255), font=font, anchor=anchor)
    out = os.path.join(SNAPS, "red-vale-map-grid.png")
    c.save(out)
    return out


if __name__ == "__main__" and "map" in sys.argv[1:]:
    S = build()
    rows, legend = load_vale_map()
    print("walking check (from the entry; pines, ridge and dead trees block; scrub and the woods' edge are rough):")
    print("\n".join(walk_check(rows, legend)))
    print("wrote", map_mock(S))
    print("wrote", map_grid(S))
elif __name__ == "__main__":
    S = build()
    print("tile checks (all from kit.PAL plus the seven new keys):")
    print("\n".join(checks(S)))
    if "--check" not in sys.argv:
        write_drafts(S)
        print("wrote", sheet(S))
        print("wrote", DRAFTS, "(%d tiles + redvale.json)" % len(S))
