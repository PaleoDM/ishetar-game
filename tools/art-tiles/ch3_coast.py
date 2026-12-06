"""Chapter 3's coast road (D-416, D-417): its new tiles, then the map (DRAFT, not wired into the game).

    python3 -I ch3_coast.py tiles   # drafts/ch3/coast/tiles/*.json, .snaps/art/ch3/coast-tiles-pass2.png
    python3 -I ch3_coast.py map     # drafts/ch3/coast/coast-road.json, .snaps/art/ch3/coast-map-pass2.png

Pass 2 (sent back from pass 1): the faces are rock in strata, the bridge darker and more weathered, the giants
gnarled and spookier. Pass 1's drafts are kept in drafts/ch3/coast/pass1/ for the user to compare.

The road south from Ishetar: one tall map that scrolls (24 wide, 48 tall), three stretches of 16 rows. The cliffs: the
sea down the west edge, the road along the cliff top. The bridge: a large old stone bridge, dark and weathered, with
cracked railings, over a "generously wide" river that falls in waterfalls all along it to the coast. The forest: huge,
dark, crowded trees close in on the east and south, with the Lily's grounds just before them. The east is blocked by
the scenery all the way down: high ground, the river's gorge, then the forest.

New here: the sea cliff (its rock band and its tall face), the gorge's face and the falls down it, the river and its
falls, the bridge, the giant trees and their canopy, and the Lily as the road sees it (a 3 x 2 icon, like the world
map's Ishetar). Everything else is the world map's own (coast.py, tiles.py), read from the exported kit; the rock band
is coast.ridge's drawing under its own id, so it can carry the tall face below it.

Drawn as the dungeon was (ch3_dungeon.py): hand-written rows, stamps at hand-chosen coordinates. Two things follow a
rule instead: the crowns' clumps (hand-placed circles, each lit from the upper left by one rule) and the moving water's
streaks (a pattern that slides between the two frames).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ch3_kit as K  # noqa: E402
from kit import N, T  # noqa: E402
import coast as co  # noqa: E402  (read only: the ridge's drawing and lips)
import tiles as tl  # noqa: E402  (read only: the grass fringe, side_rows, GRASSY)

PASS = 2
SOURCE = "tools/art-tiles/ch3_coast.py (Chapter 3 draft, pass %d; D-416, D-417)" % PASS
OUT = os.path.join(K.DRAFTS, "coast")


class Canvas:
    """A keyed canvas of any size, cut into 24 x 24 cells."""

    def __init__(self, w, h, fill="."):
        self.w, self.h = w, h
        self.g = [[fill] * w for _ in range(h)]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = c

    def get(self, x, y):
        return self.g[y][x] if 0 <= x < self.w and 0 <= y < self.h else None

    def stamp(self, rows, x, y, only=None):
        for dy, r in enumerate(rows):
            for dx, c in enumerate(r):
                if c != "." and (only is None or self.get(x + dx, y + dy) in only):
                    self.set(x + dx, y + dy, c)
        return self

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.set(x, y, c)

    def outline(self, mask, ink="#"):
        for (x, y) in [(x, y) for y in range(self.h) for x in range(self.w)
                       if (x, y) not in mask and any((x + dx, y + dy) in mask
                                                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]:
            self.set(x, y, ink)

    def cell(self, cx, cy):
        return T.of(["".join(self.g[cy * N + y][cx * N:(cx + 1) * N]) for y in range(N)])

    def rows(self):
        return ["".join(r) for r in self.g]


def sub(rows, x, y, c):
    rows[y] = rows[y][:x] + c + rows[y][x + 1:]


# ================================================================ the sea cliff: the rock band and its tall face
# The rock band along the cliff's edge is the world map's ridge (coast.ridge: broken brown rock, lit bosses) under its
# own id. Where the coast steps east going south, the band's south side drops to the sea as a tall face, two squares
# high. Pass 2 (pass 1 read as a timber palisade): rock in horizontal strata like the world map's ridge face. Each
# stratum is a ledge lit along its top (bright where it stands proud, dull where it sits back) and undercut in shadow
# along its foot; its boundaries wander and slope; a few fractures run down through it, slanting, each lit on its
# west side; cracks cross the strata; bedding grain in the rock; a cool grey-brown that darkens toward the foot, wet and
# weedy where the surf breaks, an ink line at the bottom.
ROCK = "ξπφψωϑ"                                   # crevice, shade, body, lit, ledge, sunlit lip
STRATA = [0, 4, 10, 14, 19, 24, 31, 35, 41]       # each stratum's top row (0 is the crest); the last runs to row 46
# Each boundary wanders up (- a row, a two) or down (+ a row, b two) along its length, but every variant meets the
# tile's sides at the same rows, so faces join side by side; the boundary at row 24 is shared by every variant, so
# any upper square sits on any lower one.
SHARED_24 = "000000++++000000--a-0000"
WOB = [["", "0000+++00000000---000000", "000--aa--00000++++000000", "00000++++++0000000---000",
        "00--0000000+bbb+00000000", SHARED_24, "0000---00000++++000-0000", "00+++00000--0000000++000",
        "000000--000+++bb+0000000"],
       ["", "00000000---0000+++++0000", "0+++++000000000--a-00000", "000000---00000000++++000",
        "000++++0000--0000000++00", SHARED_24, "00+++++0000000---0000000", "0000000-----0000+++00000",
        "00--00000000+++0000--000"]]
# The fractures through each stratum (x at its top, how): | straight down, / slanting west, \ slanting east, ' from
# the top only (it doesn't go through).
JOINTS = [[[(9, "'")], [(7, "\\"), (18, "/")], [(13, "|")], [(4, "/"), (16, "'")], [(10, "\\")],
           [(6, "/"), (19, "\\")], [(14, "'")], [(3, "\\"), (12, "/")], [(18, "|")]],
          [[(16, "'")], [(4, "/"), (13, "'")], [(20, "\\")], [(9, "|")], [(2, "'"), (15, "/")], [(11, "\\")],
           [(5, "|"), (19, "/")], [(15, "'")], [(7, "\\"), (21, "'")]]]
# Ledges that stand proud (stratum, x0, x1): their top catches the sun, and the stratum above is in deep shadow over
# them; and ledges that sit back, their tops dull.
PROUD = [[(1, 1, 8), (3, 10, 17), (5, 2, 9), (5, 14, 20), (7, 7, 15)],
         [(2, 5, 12), (4, 16, 23), (5, 0, 4), (6, 9, 16), (8, 12, 18)]]
RECESS = [[(2, 15, 21), (4, 0, 6), (6, 18, 24), (8, 2, 7)],
          [(1, 17, 24), (3, 2, 8), (5, 13, 19), (7, 4, 10)]]
# Cracks running down across the strata (x, y, length, drift: -1 west, 1 east as they go down).
CRACKS = [[(17, 5, 7, 1), (5, 20, 8, -1), (13, 36, 6, 1)], [(20, 9, 6, -1), (9, 26, 9, 1), (16, 37, 5, -1)]]
DARK = [0, 0, 0, 0, 0, 1, 1, 2, 2]                # each stratum's shading, darker toward the foot
WET_GLINT = [[(3, 44), (10, 43), (17, 45), (22, 44)], [(6, 45), (13, 44), (19, 43), (1, 43)]]
WEED = [[(1, 44, "b"), (2, 45, "c"), (11, 45, "b"), (16, 44, "b"), (21, 45, "c"), (22, 44, "b"), (7, 46, "b")],
        [(3, 45, "b"), (7, 44, "c"), (13, 45, "b"), (14, 44, "b"), (19, 45, "c"), (20, 45, "b"), (9, 46, "c")]]
LIP = "kklkkkklkkkkklkkkkkklkkk"                      # the crest's sunlit lip, the rock band's own warm stone
CODES = {"a": -2, "-": -1, "0": 0, "+": 1, "b": 2}


def strata_tops(v):
    """Each stratum's top row in every column (the crest's is row 0); the last entry is the ink line."""
    tops = [[0] * N]
    for i in range(1, len(STRATA)):
        w = WOB[v][i]
        assert len(w) == N and w[0] == w[-1] == "0", (v, i, w)
        tops.append([STRATA[i] + CODES[c] for c in w])
    tops.append([47] * N)
    for i in range(len(STRATA)):
        assert min(b - a for a, b in zip(tops[i], tops[i + 1])) >= 3, (v, i)
    return tops


def face_rows(v, gorge=False):
    """The tall face, 48 rows (upper square over lower). Every pixel is a step on the rock ramp, chosen by its place
    in its stratum (ledge top, lit band, body, undercut), its fractures, and how deep down the face it is."""
    tops = strata_tops(v)
    dark = [d + (1 if gorge and i >= 2 else 0) for i, d in enumerate(DARK)]
    proud = {(i, x) for (i, x0, x1) in PROUD[v] for x in range(x0, x1)}
    recess = {(i, x) for (i, x0, x1) in RECESS[v] for x in range(x0, x1)}
    lvl = [[2] * N for _ in range(48)]
    body = set()
    for i in range(len(STRATA)):
        for x in range(N):
            y0, y1 = tops[i][x], tops[i + 1][x]
            for y in range(y0, y1):
                k = y - y0
                if y == y1 - 1:                                  # the undercut; deep over a proud ledge below
                    s = 0 if (i + 1, x) in proud or dark[i] else 1
                elif k == 0:                                     # the ledge's top
                    s = max(2, (5 if (i, x) in proud else 3 if (i, x) in recess else 4) - dark[i])
                elif k == 1:                                     # the crest's lip turning down, or the lit band
                    s = 4 if i == 0 else max(2, 3 - dark[i])
                else:
                    s = max(1, 2 - dark[i])
                    body.add((x, y))
                lvl[y][x] = s
        # bedding grain: short darker dashes and a few lit specks in the body
        for (x, y) in sorted(p for p in body if tops[i][p[0]] <= p[1] < tops[i + 1][p[0]]):
            h = K.hsh(v, x, y, 7)
            if h % 13 == 0 and (x + 1, y) in body:
                lvl[y][x] = lvl[y][x + 1] = max(0, lvl[y][x] - 1)
            elif h % 17 == 0:
                lvl[y][x] = min(5, lvl[y][x] + 1)
        for (jx, how) in JOINTS[v][i]:
            y0, y1 = tops[i][jx], tops[i + 1][jx]
            mid = (y0 + y1) // 2
            drift = {"/": -1, "\\": 1}.get(how, 0)
            for y in range(y0, y1 if how != "'" else mid + 1):
                x = jx + drift * ((y - y0) // 2)
                if not 0 <= x < N:
                    continue
                lvl[y][x] = 1 if y == y0 else 0                  # a notch in the ledge, then the fracture
                if y0 < y < y1 - 1:
                    if x + 1 < N and lvl[y][x + 1] >= 1:
                        lvl[y][x + 1] = min(5, lvl[y][x + 1] + 1)  # the next block's lit west side
                    if x - 1 >= 0 and lvl[y][x - 1] >= 2:
                        lvl[y][x - 1] -= 1                         # this block's shaded east side
    for (x, y, n, drift) in CRACKS[v]:
        for k in range(n):
            cx = x + drift * (k // 3)
            if 0 <= cx < N:
                lvl[y + k][cx] = 0
                if cx + 1 < N and lvl[y + k][cx + 1] == 2:
                    lvl[y + k][cx + 1] = 3
    rows = ["".join(ROCK[s] for s in r) for r in lvl]
    rows[0] = LIP
    for (x, y) in WET_GLINT[v]:                                   # the wet foot: dark, a glint where the spray hits
        sub(rows, x, y, "ψ")
        sub(rows, x + 1 if x + 1 < N else x - 1, y, "φ")
    for (x, y, c) in WEED[v]:
        sub(rows, x, y, c)
    rows[47] = "#" * N
    return rows


# The gorge's north wall: the same rock a step darker below its rim, moss on its ledges and water seeping down.
MOSS = [[(1, 3, 9), (2, 14, 20), (3, 0, 5), (4, 16, 23), (5, 8, 13), (7, 2, 8), (7, 18, 23)],
        [(1, 12, 19), (2, 2, 7), (3, 15, 22), (5, 1, 6), (5, 14, 19), (6, 6, 11), (8, 10, 16)]]
SEEPS = [[(5, 6, 9), (15, 27, 8), (9, 33, 6)], [(9, 8, 7), (5, 25, 9), (18, 12, 6)]]


def gorge_rows(v):
    rows = [list(r) for r in face_rows(v, gorge=True)]
    tops = strata_tops(v)
    for (i, x0, x1) in MOSS[v]:
        for x in range(x0, x1):
            y = tops[i][x]
            rows[y][x] = "c" if (x + y) % 3 else "b"
            if (x * 7 + i) % 5 == 0 and y + 1 < 46:
                rows[y + 1][x] = "b"                                 # moss hanging over the ledge's lip
    for (x, y, n) in SEEPS[v]:
        rows[y][x] = "G"
        for k in range(1, n):
            rows[y + k][x] = "E" if k % 3 else "D"
    return ["".join(r) for r in rows]


def gorge_fall(v, f):
    """A waterfall down the gorge's face: water springs from a cleft under the rim and falls into the river."""
    rows = [list(r.replace("D", "E")) for r in gorge_rows(v)]    # (its seeps one blue: the falls need H and I)
    rows[3][8:17] = list("ξ#######ξ")
    rows[4][8:17] = list("#ξGGHGGξ#")
    for y in range(5, 47):
        rows[y][8] = "ξ"
        rows[y][16] = "ξ"
        for x in range(9, 16):
            if x in (9, 15):
                c = "E" if (y + 2 * f + x) % 6 == 0 else "G"
            else:
                p = (y * 2 - f * 5 + x * 3) % 8
                c = "I" if p == 0 else "H" if p in (1, 4, 6) else "G"
            rows[y][x] = c
    splash = {43: "......I.H.I......", 44: "....HIGIIHIGH....", 45: "..HIIHIIIIIHIIH..", 46: ".IHIIGIIHIIGIIHI."}
    if f:
        splash = {43: ".....H.I..I.H....", 44: "...IHIIGHIIHIG...", 45: "..IHIIIHIIHIIIH..", 46: ".HIIHIIGIIHIIIHI."}
    for y, s in splash.items():
        for dx, c in enumerate(s):
            if c != ".":
                rows[y][4 + dx] = c
    for x in range(5, 20):
        rows[47][x] = "H" if x % 3 else "I"
    return ["".join(r) for r in rows]


# ================================================================ the river and its falls
# The world's water (water0's blues), flowing west: longer waves, current streaks; frame 1 slides them two pixels west.
RIVER_MARKS = [[(3, 2, 6), (14, 4, 5), (8, 8, 7), (18, 10, 4), (2, 13, 5), (11, 15, 6), (18, 18, 4), (4, 20, 6),
                (13, 21, 5)],
               [(6, 1, 5), (16, 3, 6), (2, 7, 6), (12, 9, 7), (19, 13, 4), (7, 14, 5), (15, 17, 6), (3, 19, 5),
                (11, 22, 5)]]
RIVER_STREAKS = [[(10, 1, 4), (20, 6, 3), (5, 11, 4), (17, 14, 4), (9, 18, 3), (20, 22, 3)],
                 [(2, 4, 3), (21, 6, 3), (8, 11, 4), (18, 20, 4), (12, 5, 3), (3, 16, 4)]]


def river(v, f):
    t = T("F")
    for (x, y, n) in RIVER_MARKS[v]:
        x -= 2 * f
        put_run(t, x, y, "H" + "G" * (n - 1))
        put_run(t, x + 1, y + 1, "E" * (n - 1))
    for (x, y, n) in RIVER_STREAKS[v]:
        put_run(t, x - 2 * f, y, "G" * n)
    return t


def put_run(t, x, y, s):
    assert 0 <= x and x + len(s) <= N and 0 <= y < N, (x, y, s)
    for i, c in enumerate(s):
        t.set(x + i, y, c)


# The falls across the river: one square wide, repeated down the river's width. East to west: the current gathering
# (x 17-23), the lip rolling over (15-16), the white sheet falling down the step (6-14), the boil at its foot (0-5).
CASCADE = ["IIHHGIIHG", "HGIIIHHGE", "IHHGEIIIH", "GIIIHHGIH", "IHGEIIHHI", "HIIHHGIIG", "IIHGIIIHE", "GHIIHHGII",
           "IIHGEIIHH", "HHIIIHGIG", "IGEHIIHHI", "HIIHGIIIH", "IIHHGEIHG", "GHIIIHHIE", "IIHGIIHGI", "HGEIIHHII",
           "IIHHIGIHG", "HIIGEHIIH", "IHHIIIHGE", "GIIHGIIHI", "IHGEIIHHG", "HIIHHGIIH", "IIGIIHHGE", "HHIIGEIII"]
BOIL = [["GHIHGF", "FGHHGG", "GFGGHI", "HGFGIH", "IHGFGG", "GGFGHG", "FGHIHG", "GHIIGF", "FGHGFG", "GFGGHI",
         "HGGFHH", "IHGFGG", "GHGFGH", "FGIHGG", "GHIHGF", "GGHGFG", "FGGFGH", "HGFGIH", "IHGGHG", "GGFGHI",
         "FGHIGG", "GHIHGF", "FGGHGG", "GHGFGH"],
        ["FGHGGG", "GHIHGF", "GGFGHH", "GFGHIG", "HGGFGH", "IHGFGG", "GGHIHF", "FGHHGG", "GFGGHI", "HGFGIH",
         "GHGFGG", "GGHIHF", "FGIHGG", "GHGFGH", "GGFGHI", "HGFGHH", "GHGGIG", "FGHIHG", "GFGHGG", "HGFGGH",
         "IHGFGG", "GGHIHF", "GHGFGH", "FGGHIG"]]
UPSTREAM = [[(18, 2, 4), (17, 7, 5), (19, 12, 4), (17, 17, 5), (18, 21, 4)],
            [(17, 4, 5), (19, 9, 4), (17, 14, 5), (19, 19, 4), (18, 23, 4)]]


def falls(v, f):
    t = T("F")
    for (x, y, n) in UPSTREAM[v]:
        put_run(t, x - f, y, "G" * n)
    for y in range(N):
        t.set(17, y, "G")
        t.set(16, y, "H" if (y + v) % 3 else "I")
        t.set(15, y, "I" if (y + v) % 4 == 1 else "H")
        row = CASCADE[(y + 7 * v) % N]
        row = row[3 * f:] + row[:3 * f]
        for i, c in enumerate(row):
            t.set(6 + i, y, c)
        for i, c in enumerate(BOIL[f][y]):
            t.set(i, y, c)
    return t


# ================================================================ the bridge (three squares wide, dark weathered stone)
# Pass 2 (pass 1 read as a tidy grey castle bridge): the stone two steps darker. The deck: big worn slabs of uneven
# size laid without courses, each with a dark joint on its top and west, a worn lit edge inside it, pits, water stains
# and moss in the joints. The parapets: thick dark blocks seen from above, outlined, of uneven length, cracked, grey
# lichen and moss on them, two gaps where blocks have fallen. End posts at both ends, chipped, mossy, stained.
STONE = "αβγδεζηθ"
# Each deck partition: slabs (x, y, w, h, tone) covering the square; tone is the slab's base (γ damp, δ, ε worn pale).
SLABS = {
    "A": [(0, 0, 10, 8, "δ"), (10, 0, 7, 10, "γ"), (17, 0, 7, 7, "δ"), (17, 7, 7, 9, "ε"), (0, 8, 6, 9, "γ"),
          (6, 8, 4, 7, "δ"), (10, 10, 7, 8, "δ"), (6, 15, 4, 9, "ε"), (0, 17, 6, 7, "δ"), (17, 16, 7, 8, "γ"),
          (10, 18, 7, 6, "δ")],
    "B": [(0, 0, 7, 6, "ε"), (7, 0, 9, 9, "δ"), (16, 0, 8, 11, "δ"), (0, 6, 7, 10, "δ"), (7, 9, 5, 8, "γ"),
          (12, 9, 4, 9, "δ"), (16, 11, 8, 6, "γ"), (0, 16, 7, 8, "γ"), (7, 17, 5, 7, "δ"), (12, 18, 4, 6, "ε"),
          (16, 17, 8, 7, "δ")],
    "C": [(0, 0, 8, 9, "δ"), (8, 0, 6, 6, "γ"), (14, 0, 10, 8, "δ"), (8, 6, 6, 9, "δ"), (0, 9, 8, 7, "ε"),
          (14, 8, 5, 9, "γ"), (19, 8, 5, 6, "δ"), (19, 14, 5, 10, "ε"), (0, 16, 8, 8, "δ"), (8, 15, 6, 9, "γ"),
          (14, 17, 5, 7, "δ")],
}
# Water stains (cx, cy, rx, ry): a darker blot, ragged at its rim.
STAINS = {"A": [(13, 4, 4, 3), (4, 20, 3, 2.5)], "B": [(19, 5, 3.5, 3), (9, 13, 3, 2), (3, 19, 3, 2.5)],
          "C": [(11, 10, 3, 3.5), (21, 19, 3, 2.5)]}
DECK_CRACKS = {"A": [(14, 3, ["β.", ".β", ".β"]), (19, 18, ["ββ.", "..β"]), (3, 11, ["β", ".β"])],
               "B": [(4, 8, ["β..", ".ββ", "...β"]), (17, 13, [".β", "β."]), (11, 2, ["β", "β"])],
               "C": [(5, 2, ["β.", ".β", "β."]), (16, 11, ["ββ"]), (10, 18, [".β", "β.", "β."])]}
DECK_MOSS = {"A": [(17, 6, "и"), (22, 12, "и"), (12, 18, "и"), (5, 9, "и"), (9, 20, "и")],
             "B": [(8, 1, "и"), (3, 12, "и"), (20, 18, "и"), (13, 6, "и"), (17, 9, "и")],
             "C": [(10, 6, "и"), (3, 18, "и"), (8, 12, "и"), (20, 4, "и"), (15, 21, "и")]}


def deck(t, x0, x1, which):
    """The deck's slabs from partition `which`, drawn into columns x0..x1."""
    lv = [[3] * N for _ in range(N)]
    joint = set()
    for (sx, sy, sw, sh, tone) in SLABS[which]:
        b = STONE.index(tone)
        for y in range(sy, sy + sh):
            for x in range(sx, sx + sw):
                if y == sy or x == sx:
                    s = 1                                             # the joint
                    joint.add((x, y))
                elif (y == sy + 1 or x == sx + 1) and K.hsh(x, y, sx, 3) % 4:
                    s = b + 1                                         # the worn lit edge, chipped here and there
                else:
                    h = K.hsh(x, y, sy, 11)
                    s = b - 1 if h % 19 == 0 else b + 1 if h % 37 == 0 else b   # pits and a few pale grains
                lv[y][x] = s
    for (cx, cy, rx, ry) in STAINS[which]:
        for y in range(N):
            for x in range(N):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if (x, y) not in joint and (d <= 0.7 or (d <= 1.1 and (x + y) % 2 == 0)):
                    lv[y][x] = max(1, lv[y][x] - (2 if d <= 0.3 else 1))
    for y in range(N):
        for x in range(x0, x1):
            c = STONE[lv[y][x]]
            if (x, y) in joint and K.hsh(x, y, 13) % 5 == 0:
                c = "з"                                               # moss in the joints
            t.set(x, y, c)
    for (x, y, pat) in DECK_CRACKS[which]:
        for dy, row in enumerate(pat):
            for dx, c in enumerate(row):
                if c != "." and x0 <= x + dx < x1:
                    t.set(x + dx, y + dy, c)
    for (x, y, c) in DECK_MOSS[which]:                               # moss clumps, three pixels each
        for (dx, dy, m) in ((0, 0, c), (1, 0, "з"), (0, 1, "з")):
            if x0 <= x + dx < x1 and y + dy < N and t.get(x + dx, y + dy) != "#":
                t.set(x + dx, y + dy, m)
    return t


# A parapet's blocks: where each joint falls (rows), its cracks, its lichen (Ю) and moss (з и), its stains.
PARAPET_JOINTS = [[5, 14, 20], [3, 11, 19], [8, 16, 22]]
PARAPET_CRACKS = [[(3, 2, ["β", "β", ".β"]), (2, 17, ["ββ", "..β"])],
                  [(4, 6, ["β", ".β", ".β", "β."]), (2, 21, ["βββ"])],
                  [(2, 12, ["β.", ".β"]), (4, 1, ["β", "β"])]]
PARAPET_GROWTH = [[(2, 8, "Ю"), (3, 9, "Ю"), (5, 18, "з"), (4, 18, "и"), (1, 22, "з"), (5, 3, "Ю")],
                  [(5, 1, "з"), (4, 1, "и"), (2, 14, "Ю"), (3, 15, "Ю"), (1, 7, "з"), (5, 23, "Ю")],
                  [(1, 4, "з"), (2, 4, "и"), (4, 13, "Ю"), (5, 19, "з"), (3, 19, "Ю"), (2, 10, "Ю")]]


def parapet(t, x0, v):
    """A parapet's top, six pixels wide between ink lines at x0 and x0 + 7: dark blocks of uneven length."""
    joints = PARAPET_JOINTS[v % 3]
    for y in range(N):
        t.set(x0, y, "#")
        t.set(x0 + 7, y, "#")
        for x in range(x0 + 1, x0 + 7):
            k = x - x0
            if y in joints:
                c = "β"
            elif y - 1 in joints or y == 0 and 23 in joints:
                c = "ζ" if k < 5 else "ε"                             # the block's lit top edge
            else:
                c = "ζ" if k == 1 else "δ" if k == 6 else "γ" if (k == 5 and K.hsh(x, y, v) % 3 == 0) else "ε"
            t.set(x, y, c)
    for (x, y, pat) in PARAPET_CRACKS[v % 3]:
        for dy, row in enumerate(pat):
            for dx, c in enumerate(row):
                if c != ".":
                    t.set(x0 + x + dx, y + dy, c)
    for (x, y, c) in PARAPET_GROWTH[v % 3]:
        t.set(x0 + x, y, c)
    return t


def parapet_gap(t, x0, west):
    """Blocks fallen from the parapet: its broken ends, the deck showing where it stood, a block lying on the deck."""
    deck(t, x0 + (1 if west else 0), x0 + 8, "B")
    t.set(x0 if west else x0 + 7, 0, "#")
    for y in range(N):
        if west:
            t.set(x0, y, "#")
        else:
            t.set(x0 + 7, y, "#")
    # the north part ends in a broken face (rows 7-9), the south part starts with a lit broken top (row 16)
    for x in range(x0 + 1, x0 + 7):
        t.set(x, 7, "γ")
        t.set(x, 8, "β" if x % 2 else "γ")
        t.set(x, 9, "#")
        t.set(x, 16, "#")
        t.set(x, 17, "ζ" if x % 3 else "ε")
    t.set(x0 + 5, 9, "γ")
    t.set(x0 + 6, 10, "#")
    t.set(x0 + 2, 15, "#")
    t.set(x0 + 3, 18, "з")
    for y in (7, 8):
        t.set(x0 + 7 if west else x0, y, "#")
    for y in (16, 17):
        t.set(x0 + 7 if west else x0, y, "#")
    return t


BLOCK = [".####.", "#ζζεε#", "#ζεεδ#", "#δδγγ#", "#γзγβ#", ".####."]


def bridge(col, part, v=0):
    """col: w, m or e; part: n (north end), s (south end), span, gap (span with a fallen block). The middle column's
    span comes in two partitions (v 0, 1), so the deck doesn't repeat square by square."""
    t = T("δ")
    deck(t, 0, N, {"w": "C", "e": "B", "m": "AB"[v % 2] if part == "span" else "A"}[col])
    if col == "w":
        if part == "gap":
            parapet_gap(t, 0, True)
            t.stamp(BLOCK, 11, 10)
            for y in range(11, 16):
                t.set(17, y, "β")
        else:
            parapet(t, 0, v)
        for y in range(N):                                            # the parapet's shadow on the deck
            if t.get(8, y) not in ("#",) and part != "gap":
                t.set(8, y, "β")
                if t.get(9, y) not in ("#", "β", "з"):
                    t.set(9, y, "γ")
    elif col == "e":
        if part == "gap":
            parapet_gap(t, 14, False)
            t.stamp(BLOCK, 5, 17)
        else:
            parapet(t, 14, v + 1)
        for y in range(N):
            t.set(22, y, "β")
            t.set(23, y, "α")
    if part in ("n", "s"):
        post_x = {"w": 0, "e": 11, "m": None}[col]
        if post_x is not None:
            y0 = 3 if part == "n" else 4
            stamp_post(t, post_x, y0)
    return t


DARKEN = K.tr({"θ": "η", "η": "ζ", "ζ": "ε", "ε": "δ", "δ": "γ", "γ": "β"})
POST = [r.translate(DARKEN) for r in [
        "############",
        "#θθηηηηηηζ##",
        "#θηηηηηηζζζ#",
        "#θηηζηηηηζζ#",
        "#ηηηηηηγηζζ#",
        "#ηηηηηηηγζζ#",
        "#ηζηηηηηηζζ#",
        "#ηηηηηηηηζζ#",
        "#ζζζζζζζζζζ#",
        "#εεεεεεεεδδ#",
        "#εζεεεεεεδδ#",
        "#εεεεγεεεδδ#",
        "#εεεεεγεεδδ#",
        "#δεεεεεεδδγ#",
        "#εεεεεεεεδγ#",
        "#δδεεεεδδγγ#",
        "############"]]
POST_GROWTH = [(2, 2, "з"), (3, 2, "и"), (2, 3, "з"), (7, 6, "Ю"), (8, 5, "Ю"), (3, 9, "з"), (4, 10, "γ"), (4, 11, "γ"),
               (4, 12, "β"), (7, 10, "γ"), (7, 11, "β"), (2, 14, "з"), (3, 15, "з")]


def stamp_post(t, x, y):
    """An end post, lit from the upper left, chipped, moss on its cap and stains down its face, with its shadow on the
    deck to the east and south."""
    for dy in range(2, len(POST) + 1):
        for dx in (12, 13):
            if 0 <= x + dx < N and t.get(x + dx, y + dy) not in ("#", None):
                t.set(x + dx, y + dy, "β" if dx == 12 else "γ" if dy % 2 else "β")
    for dx in range(2, 14):
        if 0 <= x + dx < N and y + len(POST) < N and t.get(x + dx, y + len(POST)) != "#":
            t.set(x + dx, y + len(POST), "β")
    t.stamp(POST, x, y)
    t.set(x + 10, y + 1, "#")   # the cap's chipped corners
    t.set(x + 9, y + 1, "#")
    t.set(x + 1, y + 7, "#")
    for (dx, dy, c) in POST_GROWTH:
        t.set(x + dx, y + dy, c)
    return t


# ================================================================ the giant trees and the canopy
def clump_key(x, y, cx, cy, r, dark=False):
    """A clump lit from the upper left: its light spot up and left of centre, darker toward its lower right rim. The
    giants' and the canopy's crowns are dark (dark=True): one step down the ramp, the lit leaf only at the spot."""
    hx, hy = cx - 0.35 * r, cy - 0.4 * r
    d = ((x - hx) ** 2 + (y - hy) ** 2) ** 0.5 / r
    if dark:
        return "ь" if d < 0.18 else "ъ" if d < 0.45 else "ч" if d < 0.85 else "ц" if d < 1.2 else "х"
    return "ь" if d < 0.32 else "ъ" if d < 0.68 else "ч" if d < 1.02 else "ц" if d < 1.3 else "х"


def crown(cv, clumps, mask, wrap=None, dark=True):
    """Paint hand-placed clumps (cx, cy, r) back to front (by cy), each lit from the upper left."""
    for (cx, cy, r) in sorted(clumps, key=lambda c: c[1]):
        offs = [(0, 0)] if not wrap else [(dx, dy) for dx in (-wrap, 0, wrap) for dy in (-wrap, 0, wrap)]
        for (ox, oy) in offs:
            for y in range(int(cy + oy - r) - 1, int(cy + oy + r) + 2):
                for x in range(int(cx + ox - r) - 1, int(cx + ox + r) + 2):
                    if 0 <= x < cv.w and 0 <= y < cv.h and (x - cx - ox) ** 2 + (y - cy - oy) ** 2 <= r * r:
                        cv.set(x, y, clump_key(x, y, cx + ox, cy + oy, r, dark))
                        mask.add((x, y))


# Two giants, each 2 squares wide and 3 tall. Pass 2 (pass 1 read as friendly oaks): darker, colder crowns with a
# ragged, drooping rim, dark gaps in them and dead bare branches poking out; a gnarled trunk that twists as it rises
# (a wandering centreline, bulging at its knots, bark grooves spiralling round it) into crooked limbs; gnarled roots
# snaking out over the ground; long grey moss hanging all round; a deep shadow on the grass round the foot.
GIANTS = {
    "A": {"clumps": [(14, 12, 9), (27, 9, 10), (37, 15, 8), (8, 23, 7), (20, 21, 10), (33, 24, 9), (41, 27, 5.5),
                     (11, 33, 7), (18, 37, 5), (37, 34, 7.5), (30, 38, 4.5), (4, 30, 3.5), (44, 20, 3), (23, 2.5, 3),
                     (6, 40, 3), (43, 39, 3.5)],
          # the trunk's centreline and half-width at rows down it (y, x, half-width), straight between
          "trunk": [(34, 24, 3.5), (38, 22, 4), (42, 21, 4.5), (45, 23, 5), (48, 26, 4.5), (51, 27, 5), (54, 25, 5.5),
                    (57, 23, 6.5), (59, 24, 8), (61, 24, 10)],
          "limbs": [[(22, 40), (19, 37), (19, 34), (15, 31), (13, 28)], [(26, 41), (29, 37), (28, 34), (32, 31),
                                                                       (35, 29)],
                    [(23, 37), (25, 33), (23, 30), (25, 27)]],
          "roots": [[(17, 60), (12, 61), (9, 63), (6, 62), (2, 64)], [(20, 61), (18, 64), (14, 66), (12, 66)],
                    [(30, 60), (35, 62), (39, 61), (42, 63), (46, 64)], [(27, 62), (30, 65), (33, 67)],
                    [(23, 62), (22, 66)]],
          "dead": [[(38, 10), (42, 5), (44, 4), (47, 1)], [(42, 5), (41, 1), (42, 0)], [(9, 9), (5, 5), (3, 5), (0, 2)],
                   [(5, 5), (6, 1)], [(26, 2), (27, -1)]],
          "holes": [(22, 14, 2.5, 1.5), (31, 19, 2, 1.5), (13, 26, 2, 1.5), (35, 30, 1.5, 1.5)],
          "moss": [(5, 8), (9, 11), (13, 6), (16, 12), (20, 7), (29, 10), (32, 12), (36, 6), (39, 11), (42, 7),
                   (26, 5), (11, 9)],
          "knot": (24, 47)},
    "B": {"clumps": [(24, 8, 7), (16, 14, 7), (32, 13, 7), (24, 19, 9), (11, 24, 7), (37, 24, 7), (17, 31, 7),
                     (32, 31, 7), (11, 38, 5), (37, 38, 5.5), (5, 20, 3), (43, 19, 3.5), (24, 1.5, 2), (19, 41, 3.5)],
          "trunk": [(36, 24, 3.5), (40, 26, 4), (44, 27, 4.5), (47, 25, 4), (50, 22, 4.5), (53, 21, 5), (56, 23, 6),
                    (59, 24, 8), (61, 24, 10)],
          "limbs": [[(23, 42), (20, 39), (17, 37), (15, 34), (11, 33)], [(27, 42), (30, 39), (31, 36), (35, 34)],
                    [(25, 40), (23, 36), (25, 32), (24, 28)]],
          "roots": [[(16, 60), (11, 62), (8, 61), (4, 63), (1, 63)], [(19, 61), (16, 64), (17, 67)],
                    [(31, 60), (36, 61), (38, 63), (43, 62), (46, 64)], [(28, 62), (32, 66), (36, 67)],
                    [(24, 62), (25, 66)]],
          "dead": [[(11, 13), (6, 9), (4, 4), (2, 1)], [(6, 9), (1, 11), (0, 10)], [(36, 10), (41, 5), (40, 0)],
                   [(40, 6), (46, 5)], [(22, 3), (20, 0)]],
          "holes": [(20, 10, 2, 1.5), (29, 22, 2.5, 1.5), (14, 28, 2, 1.5), (34, 18, 1.5, 1.5)],
          "moss": [(6, 6), (10, 12), (14, 8), (17, 10), (21, 6), (28, 11), (31, 7), (35, 12), (38, 8), (41, 10),
                   (25, 4), (8, 9)],
          "knot": (22, 51)},
}


def along(pts):
    """The pixels along a polyline, in order."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + (1 if (x1, y1) == pts[-1] else 0)):
            out.append((round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)))
    return out


def limb(cv, pts, mask, thick=3):
    """A crooked limb or root, lit on its upper side; thick tapers from `thick` at its start to one pixel."""
    path = along(pts)
    for i, (x, y) in enumerate(path):
        w = max(1, round(thick - (thick - 1) * i / max(1, len(path) - 1)))
        cells = [(0, 0, "я")] if w == 1 else [(0, -1, "ё"), (0, 0, "я"), (0, 1, "ю")] if w >= 3 else \
            [(0, 0, "ё"), (0, 1, "ю")]
        if w >= 3:
            cells += [(-1, 0, "я"), (1, 0, "я")]
        for (dx, dy, c) in cells:
            if (x + dx, y + dy) not in mask or c != "я":
                cv.set(x + dx, y + dy, c)
            mask.add((x + dx, y + dy))


def trunk_at(d, y):
    """The trunk's centre and half-width at row y (straight between the hand-placed rows)."""
    pts = d["trunk"]
    if y <= pts[0][0]:
        return pts[0][1], pts[0][2]
    for (y0, x0, w0), (y1, x1, w1) in zip(pts, pts[1:]):
        if y0 <= y <= y1:
            f = (y - y0) / (y1 - y0)
            return x0 + (x1 - x0) * f, w0 + (w1 - w0) * f
    return pts[-1][1], pts[-1][2]


def giant(kind):
    d = GIANTS[kind]
    cv = Canvas(48, 72, "d")
    # the grass round it: a few tufts lit at the tip, then its own deep shadow under the crown
    for (x, y) in [(3, 2), (42, 3), (44, 9), (2, 50), (45, 52), (5, 68), (42, 69), (3, 30), (44, 40)]:
        cv.stamp(["e.", "cd"], x, y)
    for y in range(55, 72):
        for x in range(48):
            dx, dy = (x - 24) / 24.0, (y - 63) / 7.0
            if dx * dx + dy * dy <= 1:
                cv.set(x, y, "a" if dx * dx + dy * dy <= 0.5 else "b")
    mask = set()
    # the trunk: lit on its west edge, shaded on its east, bark grooves spiralling round it
    top, foot = d["trunk"][0][0], d["trunk"][-1][0]
    for y in range(top, foot + 1):
        cx, hw = trunk_at(d, y)
        for x in range(round(cx - hw), round(cx + hw) + 1):
            u = x - cx
            if u < -hw + 1.2:
                c = "ё"
            elif u > hw - 1.5:
                c = "ю"
            elif round(u * 0.8 + y * 0.5) % 4 == 0:
                c = "э"
            elif u < -hw + 2.5 and y % 3:
                c = "ё"
            else:
                c = "я"
            cv.set(x, y, c)
            mask.add((x, y))
    kx, ky = d["knot"]
    cv.stamp([".юю.", "юээю", "ээээ", ".ёё."], kx - 2, ky - 1)
    for pts in d["roots"]:
        limb(cv, pts, mask, thick=3)
    for pts in d["limbs"]:
        limb(cv, pts, mask, thick=3)
    crown(cv, d["clumps"], mask)
    crown_px = {p for p in mask if cv.get(*p) in ("ф", "х", "ц", "ч", "ъ", "ь")}
    # a ragged rim: leaves straggling from the crown's foot and spiking from its sides
    for (x, y) in sorted(crown_px):
        h = K.hsh(x, y, ord(kind))
        if (x, y + 1) not in mask and h % 3 == 0:
            for k in range(1, 2 + h % 3):
                cv.set(x, y + k, "х")
                mask.add((x, y + k))
        elif (x - 1, y) not in mask and h % 5 == 0:
            cv.set(x - 1, y, "ц")
            mask.add((x - 1, y))
        elif (x + 1, y) not in mask and h % 5 == 0:
            cv.set(x + 1, y, "х")
            mask.add((x + 1, y))
    for (hx, hy, rx, ry) in d["holes"]:                              # dark gaps deep in the crown
        for y in range(int(hy - ry), int(hy + ry) + 1):
            for x in range(int(hx - rx), int(hx + rx) + 1):
                e = ((x - hx) / rx) ** 2 + ((y - hy) / ry) ** 2
                if e <= 1.3 and (x, y) in mask:
                    cv.set(x, y, "ф" if e <= 0.6 else "х")
    for pts in d["dead"]:                                            # dead bare branches poking out
        path = along(pts)
        for i, (x, y) in enumerate(path):
            if 0 <= y < 72 and (x, y) not in crown_px:
                cv.set(x, y, "ё" if (x + y) % 3 == 0 else "я")
                mask.add((x, y))
                if i < len(path) // 2 and (x + 1, y) not in crown_px:      # thicker where it leaves the crown
                    cv.set(x + 1, y, "ю")
                    mask.add((x + 1, y))
    cv.outline(mask)
    # grey moss hanging from the crown's underside, in long strands
    for (x, n) in d["moss"]:
        ys = [y for y in range(72) if (x, y) in crown_px or cv.get(x, y) == "х" and (x, y) in mask]
        if not ys:
            continue
        y0 = max(y for y in ys if y < 50) if any(y < 50 for y in ys) else ys[0]
        for k in range(n):
            c = "я" if k == n - 1 else "ё" if k % 4 == 3 else "Ю"
            cv.set(x, y0 + k, c)
            if k < 2 and (x + 1, y0) in mask:
                cv.set(x + 1, y0 + k, "Ю" if k == 0 else "ё")
    return cv


# The canopy behind the giants: crowns packed so close only dark gaps show. The clumps on its edges are shared by every
# variant and wrap (so any two canopy squares meet seamlessly); the clumps inside differ.
CANOPY_EDGE = [(0, 0, 7.5), (12, 0, 6.5), (0, 12, 6.5)]
CANOPY_IN = [[(12, 12, 7.5), (6, 18, 5.5), (18, 6, 5.5), (19, 18, 5)],
             [(11, 11, 8), (19, 17, 5.5), (5, 6, 4.5), (5, 19, 4.5)],
             [(8, 9, 6), (16, 14, 7), (8, 19, 5.5), (19, 6, 4.5)]]


def canopy(v):
    cv = Canvas(N, N, "ф")
    mask = set()
    crown(cv, CANOPY_EDGE, mask, wrap=N)
    crown(cv, CANOPY_IN[v], mask)
    return cv.cell(0, 0)


# The canopy's edges where it meets open ground: its crowns' rounded tops on the north (grass above them), their sides
# on the west and east, and on the south the dark under the canopy with trunks standing in it.
TOP = [4, 3, 2, 2, 2, 3, 4, 5, 6, 4, 3, 2, 2, 2, 3, 3, 4, 6, 5, 3, 2, 2, 3, 4]
SIDE = [5, 4, 3, 3, 3, 4, 5, 6, 5, 4, 3, 3, 4, 5, 6, 6, 5, 4, 3, 3, 3, 4, 5, 6]


def canopy_edge(side):
    t = T(".")
    if side in ("n", "w", "e"):
        prof = TOP if side == "n" else SIDE
        for i in range(N):
            p = prof[i]
            for k in range(p + 3):
                c = "d" if k < p else "#" if k == p else ("ь" if side != "e" else "ц") if k == p + 1 else \
                    ("ъ" if side != "e" else "х")
                if side == "n":
                    t.set(i, k, c)
                elif side == "w":
                    t.set(k, i, c)
                else:
                    t.set(N - 1 - k, i, c)
            if side == "n" and i % 5 == 2:
                t.set(i, 0, "e")
        return t
    # south: the crowns' undersides hang to row 11-14, then the dark beneath, trunks standing in it, roots at the foot
    HANG = [13, 14, 14, 13, 12, 12, 13, 14, 15, 14, 13, 12, 12, 13, 14, 14, 13, 12, 13, 14, 15, 14, 13, 13]
    for i in range(N):
        h = HANG[i]
        t.set(i, h, "х")
        t.set(i, h + 1, "#")
        for y in range(h + 2, N):
            t.set(i, y, "ф" if y < 21 else "х")
    for (x, n) in ((1, 4), (8, 6), (11, 3), (20, 5), (22, 3)):          # grey moss hanging from the crowns
        for k in range(n):
            t.set(x, HANG[x] + 2 + k, "я" if k == n - 1 else "Ю")
    for (x0, w) in ((3, 4), (14, 5)):
        for y in range(12, N):
            if t.get(x0, y) in ("ф", "х", "#"):
                for k in range(w):
                    t.set(x0 + k, y, "ё" if k == 0 else "ю" if k == w - 1 else "я")
                t.set(x0 - 1, y, "#")
                t.set(x0 + w, y, "#")
        t.stamp(["#яяя" + "я" * (w - 2) + "#"], x0 - 2, 22)
        t.stamp(["#" + "ю" * (w + 2) + "#"], x0 - 2, 23)
    return t


# ================================================================ the Lily, as the road sees it (3 x 2, an icon)
# Like the world map's Ishetar: one picture on its square. The low brick wall round the grounds with the wrought iron
# arch in the front wall; the too-perfect lawn mown in stripes, trimmed hedges and flowers; the manor (cream walls, teal
# trim) with the path to its door; behind it, the ruined temple on the left and the dark obelisk of the tower on the
# right (D-418, D-419). The roof is the icon's, as Ishetar's has roofs: the maps themselves stay roofless.
def lily():
    cv = Canvas(72, 48, "d")
    for y in range(48):
        for x in range(72):
            cv.set(x, y, "e" if (x // 4) % 2 else "d")         # the lawn, mown in stripes

    def layer(pts):
        """Outline a finished layer now, so the layers in front of it cover its ink."""
        cv.outline(pts)

    # the temple, back left: pale old stone, its pediment's right side fallen, three columns, the east one snapped
    temple = set()
    for y in range(3, 11):
        half = (y - 2) * 10 // 8
        for x in range(11 - half, 12 + half):
            if not (x >= 14 and y < 8) and not (x >= 17 and y < 10):
                cv.set(x, y, "Ψ" if x < 11 else "Φ" if y > 7 else "Σ")
                temple.add((x, y))
    for x in range(1, 22):
        cv.set(x, 10, "Σ")
        temple.add((x, 10))
    for (x0, top) in ((2, 11), (9, 11), (16, 15)):
        for y in range(top, 21):
            for k, c in enumerate("ΨΦΣ"):
                cv.set(x0 + k, y, c)
                temple.add((x0 + k, y))
    for (x0, x1) in ((5, 9), (12, 16)):
        for y in range(11, 21):
            for x in range(x0, x1):
                cv.set(x, y, "Ξ")
                temple.add((x, y))
    cv.stamp(["Ξ.", ".Ξ", "Ξ."], 13, 4)                        # a crack across the pediment
    cv.stamp(["ΣΦ", "ΞΣ"], 19, 19)                             # a fallen drum
    temple |= {(19, 19), (20, 19), (19, 20), (20, 20)}
    layer(temple)

    # the tower, back right: a tall, tapering obelisk of dark stone, round at its base
    tower = set()
    cx = 62
    for y in range(1, 26):
        half = 1 + (y - 1) * 4 // 24
        for x in range(cx - half, cx + half + 1):
            c = "ζ" if x == cx - half else "ε" if x < cx else "δ" if x < cx + half else "γ"
            cv.set(x, y, c)
            tower.add((x, y))
    cv.set(cx, 0, "ζ")
    tower.add((cx, 0))
    for y in range(22, 29):
        for x in range(53, 72):
            dx, dy = (x - cx) / 8.5, (y - 25) / 3.2
            if dx * dx + dy * dy <= 1:
                cv.set(x, y, "ε" if dx < -0.3 else "δ" if dx < 0.4 else "γ")
                tower.add((x, y))
    for (x, y) in ((61, 8), (62, 9), (61, 10), (61, 11)):    # a crack down the shaft
        cv.set(x, y, "β")
    layer(tower)

    # the manor: its roof (the icon's), cream walls with teal trim, windows, the door and its steps
    manor = set()
    for y in range(6, 18):
        inset = (17 - y) * 7 // 11
        for x in range(12 + inset, 59 - inset):
            c = "η" if y == 6 or x == 12 + inset else "δ" if x >= 57 - inset else "ζ" if (y - 6) % 3 == 1 else "ε"
            cv.set(x, y, c)
            manor.add((x, y))
    for x in range(11, 60):
        cv.set(x, 18, "Ц" if x < 30 else "Й")
        cv.set(x, 19, "И")
        manor |= {(x, 18), (x, 19)}
    for y in range(20, 32):
        for x in range(12, 59):
            cv.set(x, y, "З" if y == 20 or x >= 50 else "Б")
            manor.add((x, y))
    for x in range(12, 59):
        cv.set(x, 31, "Й")
    for wx in (15, 22, 43, 51):
        cv.stamp(["ЙЙЙЙЙ", "ЙИЙИЙ", "ЙИЙИЙ", "ЙЙЙЙЙ", "ЙИЙИЙ", "ЙЙЙЙЙ", "ЗЗЗЗЗ"], wx, 22)
    cv.stamp(["..ЗЗЗЗЗЗ..", ".ЗЙЙЙЙЙЙЗ.", "ЗЙИИЙЙИИЙЗ", "ЗЙИИЙЙИИЙЗ", "ЗЙИИЙЙИЦЙЗ", "ЗЙИИЙЙИИЙЗ",
              "ЗЙИИЙЙИИЙЗ", "ЗЙЙЙЙЙЙЙЙЗ"], 31, 23)              # the door, arched, teal
    for y in (32, 33):
        for x in range(30, 42):
            cv.set(x, y, "Б" if y == 32 else "З")
            manor.add((x, y))
    layer(manor)

    # the path from the steps to the arch, trimmed hedges along it, flowers
    for y in range(35, 48):
        for x in range(32, 40):
            cv.set(x, y, "Ж" if (y * 3 + x) % 7 else "З")
    hedge = set()
    for (x0, x1) in ((19, 29), (43, 53)):
        for y in range(35, 39):
            for x in range(x0, x1):
                cv.set(x, y, "e" if y == 35 else "c")
                hedge.add((x, y))
    layer(hedge)
    for (x, y, c) in ((14, 35, "W"), (16, 36, "S"), (9, 35, "P"), (56, 35, "W"), (59, 36, "W"), (63, 35, "W"),
                      (6, 27, "W"), (8, 28, "S"), (66, 33, "W"), (4, 31, "P")):
        cv.set(x, y, c)
        cv.set(x, y + 1, "c")

    # the low brick wall round the grounds' front and sides
    wall = set()
    for x in list(range(0, 30)) + list(range(42, 72)):
        for y in range(42, 47):
            c = "Ъ" if y == 42 else "Ч" if y == 44 or (y in (43, 45) and (x + (0 if y == 43 else 3)) % 6 == 0) \
                else "Щ"
            cv.set(x, y, c)
            wall.add((x, y))
    for (x0, x1) in ((0, 3), (69, 72)):
        for y in range(25, 42):
            for x in range(x0, x1):
                cv.set(x, y, "Ъ" if x == x0 + 1 else "Щ" if y % 4 else "Ч")
                wall.add((x, y))
    layer(wall)
    for x in list(range(0, 30)) + list(range(42, 72)):          # the wall's shadow on the lawn below it
        cv.set(x, 47, "c")

    # the wrought iron arch in the front wall's gap: two posts, the arch, scrolls under it, a finial
    for (x0, y0) in ((29, 34), (41, 34)):
        for y in range(y0, 47):
            cv.set(x0, y, "δ")
            cv.set(x0 + 1, y, "β")
        cv.stamp(["####", "#δβ#"], x0 - 1, y0 - 1)
    for x in range(30, 42):
        dx = (x - 35.5) / 6.0
        top = int(round(30 + 4 * dx * dx))
        cv.set(x, top, "δ")
        cv.set(x, top + 1, "β")
    cv.stamp(["β.β", ".β."], 31, 34)
    cv.stamp(["β.β", ".β."], 38, 34)
    cv.stamp([".β.", "βδβ"], 34, 27)
    return cv


# ================================================================ the set
FACE_HI = ["crFaceHi", "crGorgeHi", "crGorgeFallHi0"]
FACE_LO = ["crFaceLo", "crGorgeLo", "crGorgeFallLo0"]
ROCKS = ["crCliffTop", "ridge"]
BRIDGE_W = ["crBridgeNW", "crBridgeW", "crBridgeGapW", "crBridgeSW"]
BRIDGE_M = ["crBridgeN", "crBridgeM", "crBridgeS"]
BRIDGE_E = ["crBridgeNE", "crBridgeE", "crBridgeGapE", "crBridgeSE"]
BRIDGE = BRIDGE_W + BRIDGE_M + BRIDGE_E
GIANT_IDS = ["crGiant%s%s" % (k, q) for k in "AB" for q in ("NW", "NE", "W", "E", "SW", "SE")]
LILY = ["crLilyNW", "crLilyN", "crLilyNE", "crLilySW", "crLilyS", "crLilySE"]
GRASSY = list(tl.GRASSY)
CANOPY_OPEN = GRASSY + ["path", "highland"] + GIANT_IDS   # the canopy rounds its rim on open ground (the giants' grass)


def shade(side, depth, keys):
    return tl.side_rows(side, lambda i: [keys[(i + k) % len(keys)] if k < depth else "." for k in range(depth)])


def foam_n():
    return tl.side_rows("n", lambda i: ["I" if i % 3 != 1 else "H", "H" if i % 4 == 0 else "G" if i % 2 else ".",
                                        "E" if i % 5 == 2 else "."])


def bridge_shadow(side):
    """The bridge's shadow on the water or the face east of it (the light comes from the upper left)."""
    return tl.side_rows(side, lambda i: ["D", "D", "E", "E" if i % 2 else "D", "E", "E" if i % 3 else "."])


def build():
    S = {}
    fringe = [{"side": s, "when": GRASSY, "rows": tl.grass_fringe(s).rows()} for s in "nesw"]
    lips = []
    for s in "nwe":
        lips.append({"side": s, "when": GRASSY, "rows": co.ridge_lip(s, True).rows()})
        lips.append({"side": s, "whenNot": GRASSY + ROCKS + FACE_HI + FACE_LO, "rows": co.ridge_lip(s, False).rows()})
    S["crCliffTop"] = {"variants": [co.ridge(0), co.ridge(1)],
                       "edges": lips + [{"side": "s", "whenNot": ROCKS + FACE_HI, "rows": co.ridge_face().rows()}],
                       "note": "the sea cliff's rock band: the world map's ridge (coast.ridge) under its own id, so the "
                               "tall face can stand below it (blocked)"}
    f0, f1 = face_rows(0), face_rows(1)
    rock_shadow = {"side": "e", "when": ROCKS, "rows": shade("e", 2, ["ξ", "π", "ξ"]).rows()}
    S["crFaceHi"] = {"variants": [T.of(f0[:24]), T.of(f1[:24])], "edges": [fringe[0], rock_shadow],
                     "note": "the sea cliff's tall face, upper square: its lit rim, rock bands and ledges (blocked)"}
    S["crFaceLo"] = {"variants": [T.of(f0[24:]), T.of(f1[24:])], "edges": [rock_shadow],
                     "note": "the sea cliff's tall face, lower square: darker and wet toward the surf (blocked)"}
    g0, g1 = gorge_rows(0), gorge_rows(1)
    under_bridge = {"side": "w", "when": BRIDGE_E, "rows": shade("w", 5, ["ξ", "ξ", "π"]).rows()}
    S["crGorgeHi"] = {"variants": [T.of(g0[:24]), T.of(g1[:24])], "edges": [fringe[0], rock_shadow, under_bridge],
                      "note": "the gorge's north wall, upper square: the face, deeper and darker, moss on its ledges"}
    S["crGorgeLo"] = {"variants": [T.of(g0[24:]), T.of(g1[24:])], "edges": [rock_shadow, under_bridge],
                      "note": "the gorge's north wall, lower square: water seeping down its crevices to the river"}
    for f in (0, 1):
        fr = gorge_fall(0, f)
        S["crGorgeFallHi%d" % f] = {"variants": [T.of(fr[:24])], "edges": [fringe[0]],
                                    "note": "a waterfall down the gorge's wall, upper square, frame %d of 2" % f}
        S["crGorgeFallLo%d" % f] = {"variants": [T.of(fr[24:])],
                                    "note": "a waterfall down the gorge's wall, lower square, frame %d of 2" % f}
    foot = {"side": "n", "when": FACE_LO + ["crFaceLo"], "rows": foam_n().rows()}
    shadow = {"side": "w", "when": BRIDGE_E, "rows": bridge_shadow("w").rows()}
    for f in (0, 1):
        S["crRiver%d" % f] = {"variants": [river(0, f), river(1, f)], "edges": [foot, shadow],
                              "note": "the wide river, flowing west, frame %d of 2 (water)" % f}
        S["crFalls%d" % f] = {"variants": [falls(0, f), falls(1, f)], "edges": [foot, shadow],
                              "note": "falls across the river, one square wide, repeated down its width; frame %d of 2"
                                      " (water)" % f}
    gr_n = {"side": "n", "when": GRASSY, "rows": tl.grass_fringe("n").rows()}
    gr_s = {"side": "s", "when": GRASSY, "rows": tl.grass_fringe("s").rows()}
    S["crBridgeNW"] = {"variants": [bridge("w", "n")], "edges": [gr_n], "note": "the bridge's north end, west: a post"}
    S["crBridgeN"] = {"variants": [bridge("m", "n")], "edges": [gr_n], "note": "the bridge's north end, its deck"}
    S["crBridgeNE"] = {"variants": [bridge("e", "n")], "edges": [gr_n], "note": "the bridge's north end, east: a post"}
    S["crBridgeW"] = {"variants": [bridge("w", "span", 0), bridge("w", "span", 1), bridge("w", "span", 2)],
                      "note": "the bridge's west parapet over the deck's edge: cracked blocks (blocked)"}
    S["crBridgeM"] = {"variants": [bridge("m", "span", 0), bridge("m", "span", 1)],
                      "note": "the bridge's deck: big worn slabs, cracks, stains, moss (open)"}
    S["crBridgeE"] = {"variants": [bridge("e", "span", 0), bridge("e", "span", 1), bridge("e", "span", 2)],
                      "note": "the bridge's east parapet (blocked)"}
    S["crBridgeGapW"] = {"variants": [bridge("w", "gap")], "note": "the west parapet broken: blocks fallen, one on "
                                                                   "the deck (blocked)"}
    S["crBridgeGapE"] = {"variants": [bridge("e", "gap")], "note": "the east parapet broken (blocked)"}
    S["crBridgeSW"] = {"variants": [bridge("w", "s")], "edges": [gr_s], "note": "the bridge's south end, west: a post"}
    S["crBridgeS"] = {"variants": [bridge("m", "s")], "edges": [gr_s], "note": "the bridge's south end, its deck"}
    S["crBridgeSE"] = {"variants": [bridge("e", "s")], "edges": [gr_s], "note": "the bridge's south end, east: a post"}
    for k in "AB":
        cv = giant(k)
        for (q, cx, cy) in (("NW", 0, 0), ("NE", 1, 0), ("W", 0, 1), ("E", 1, 1), ("SW", 0, 2), ("SE", 1, 2)):
            S["crGiant%s%s" % (k, q)] = {"variants": [cv.cell(cx, cy)],
                                         "note": "a giant tree %s (2 wide, 3 tall), its %s square (blocked)" % (k, q)}
    S["crCanopy"] = {"variants": [canopy(0), canopy(1), canopy(2)],
                     "edges": [{"side": s, "when": CANOPY_OPEN, "rows": canopy_edge(s).rows()} for s in "nwes"],
                     "note": "the deep forest's canopy: dark crowns packed close; rounded tops and sides where it meets "
                             "open ground, the dark under it and trunks on its south side (blocked)"}
    cv = lily()
    for (q, cx, cy) in (("NW", 0, 0), ("N", 1, 0), ("NE", 2, 0), ("SW", 0, 1), ("S", 1, 1), ("SE", 2, 1)):
        S["crLily" + q] = {"variants": [cv.cell(cx, cy)], "note": "the Restful Lily as the road sees it (3 x 2), "
                                                                  "its %s square (blocked: walking into it enters)" % q}
    return S


ANIM = {"crRiver0": "crRiver1", "crFalls0": "crFalls1", "crGorgeFallHi0": "crGorgeFallHi1",
        "crGorgeFallLo0": "crGorgeFallLo1"}
CLONE = {"crCliffTop": "ridge", "crFaceHi": "ridge", "crFaceLo": "ridge", "crGorgeHi": "ridge", "crGorgeLo": "ridge",
         "crGorgeFallHi0": "ridge", "crGorgeFallLo0": "ridge", "crRiver0": "water0", "crFalls0": "water0",
         "crBridgeN": "bridge", "crBridgeM": "bridge", "crBridgeS": "bridge", "crCanopy": "tree"}


def terrain_entries(S):
    terr, _ = K.terrain_defs()
    out = []
    for tid in S:
        if tid in ANIM.values():
            continue
        clone = CLONE.get(tid) or ("fence" if tid in BRIDGE else "tree" if tid in GIANT_IDS else
                                   "townNW" if tid in LILY else None)
        assert clone, tid
        e = {"id": tid[:-1] if tid in ANIM else tid, "tile": tid, "cloneOf": clone, "kind": terr[clone]["kind"]}
        if "cover" in terr[clone]:
            e["cover"] = terr[clone]["cover"]
        if tid in ANIM:
            e["animate"] = [tid, ANIM[tid]]
        out.append(e)
    return out


def terrain_of(tid):
    return tid[:-1] if tid in ANIM else tid


def write_terrain(S):
    ents = terrain_entries(S)
    used = "".join(r for d in S.values() for v in d["variants"] for r in v.rows())
    out = {"status": "DRAFT, proposed terrain for the coast road's new tiles (not in terrain.json): every entry a copy "
                     "of the Chapter 1 terrain in cloneOf (its kind and cover). tools/art-tiles/ch3_coast.py writes it",
           "palette": {k: "#%06X" % v for k, v in K.NEW.items() if k in used}, "terrain": ents}
    path = os.path.join(OUT, "tiles", "_terrain.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    K.clone_check(ents)
    return path


def kit_all():
    S = build()
    return K.add(K.base_kit(), S), S


# ================================================================ the tiles sheet
def tiles_sheet(kit, S):
    lyra = K.cast("lyra")
    syl = K.cast("sylvarie")
    sol = K.cast("solara")
    groups = [
        ("The sea cliff: the rock band (the world map's ridge, its own id) and the tall face below it, upper over lower",
         [("crCliffTop", "crCliffTop"), ("crFaceHi", "crFaceHi"), ("crFaceLo", "crFaceLo")]),
        ("The gorge's north wall (deeper, mossy, seeping) and a waterfall down it (two frames)",
         [("crGorgeHi", "crGorgeHi"), ("crGorgeLo", "crGorgeLo"), ("crGorgeFallHi0", "crGorgeFallHi0"),
          ("crGorgeFallLo0", "crGorgeFallLo0"), ("crGorgeFallHi1", "crGorgeFallHi1"),
          ("crGorgeFallLo1", "crGorgeFallLo1")]),
        ("The wide river (flowing west) and its falls, two frames each",
         [("crRiver0", "crRiver0"), ("crRiver1", "crRiver1"), ("crFalls0", "crFalls0"), ("crFalls1", "crFalls1")]),
        ("The bridge, three squares wide: its north end, its span (parapet, deck, parapet), a broken parapet, its "
         "south end",
         [(t, t) for t in ("crBridgeNW", "crBridgeN", "crBridgeNE", "crBridgeW", "crBridgeM", "crBridgeE",
                           "crBridgeGapW", "crBridgeGapE", "crBridgeSW", "crBridgeS", "crBridgeSE")]),
        ("The forest: two giant trees (2 wide, 3 tall each) and the canopy",
         [(t, t) for t in GIANT_IDS + ["crCanopy"]]),
        ("The Restful Lily as the road sees it (3 x 2)", [(t, t) for t in LILY]),
    ]
    G = "grass"
    cliff = [
        "water0 water0 shallows0 crCliffTop crCliffTop grass grass path grass grass".split(),
        "water0 water0 shallows0 crCliffTop crCliffTop grass grass path grass grassFlowers".split(),
        "water0 water0 shallows0 crFaceHi crFaceHi crCliffTop crCliffTop path grass grass".split(),
        "water0 water0 shallows0 crFaceLo crFaceLo crCliffTop crCliffTop path grass grass".split(),
        "water0 water0 water0 shallows0 shallows0 crCliffTop crCliffTop grass path grass".split(),
        "water0 water0 water0 shallows0 shallows0 crCliffTop crCliffTop grass path grass".split(),
        "water0 water0 water0 shallows0 shallows0 crFaceHi crFaceHi crCliffTop path grass".split(),
        "water0 water0 water0 shallows0 shallows0 crFaceLo crFaceLo crCliffTop path grass".split(),
    ]
    anim_all = dict(ANIM, water0="water1", shallows0="shallows1")
    gorge = [
        "crCliffTop grass grass grass crBridgeNW crBridgeN crBridgeNE grass grass grass grass".split(),
        "crFaceHi crGorgeHi crGorgeHi crGorgeHi crBridgeW crBridgeM crBridgeE crGorgeHi crGorgeFallHi0 crGorgeHi crGorgeHi".split(),
        "crFaceLo crGorgeLo crGorgeLo crGorgeLo crBridgeW crBridgeM crBridgeE crGorgeLo crGorgeFallLo0 crGorgeLo crGorgeLo".split(),
        "shallows0 crFalls0 crRiver0 crRiver0 crBridgeW crBridgeM crBridgeE crRiver0 crRiver0 crFalls0 crRiver0".split(),
        "shallows0 crFalls0 crRiver0 crRiver0 crBridgeGapW crBridgeM crBridgeE crRiver0 crRiver0 crFalls0 crRiver0".split(),
        "shallows0 crFalls0 crRiver0 crRiver0 crBridgeW crBridgeM crBridgeGapE crRiver0 crRiver0 crFalls0 crRiver0".split(),
        "shallows0 crFalls0 crRiver0 crRiver0 crBridgeW crBridgeM crBridgeE crRiver0 crRiver0 crFalls0 crRiver0".split(),
        "shallows0 crCliffTop crCliffTop crCliffTop crBridgeSW crBridgeS crBridgeSE crCliffTop crCliffTop crCliffTop crCliffTop".split(),
        "shallows0 crCliffTop grass grass grass path grass grass grass grass grass".split(),
    ]
    forest = [
        "grass grass path grass grass grass grass crCanopy crCanopy crCanopy crCanopy".split(),
        "grass grass path grass crGiantANW crGiantANE grass crCanopy crCanopy crCanopy crCanopy".split(),
        "grass grass path grass crGiantAW crGiantAE grass grass crCanopy crCanopy crCanopy".split(),
        "grass grass path grass crGiantASW crGiantASE crGiantBNW crGiantBNE crCanopy crCanopy crCanopy".split(),
        "grass grass path grass grass grass crGiantBW crGiantBE crCanopy crCanopy crCanopy".split(),
        "grass grassFlowers path grass grass grass crGiantBSW crGiantBSE crCanopy crCanopy crCanopy".split(),
        "grass grass path grass grass grass grass grass grass crCanopy crCanopy".split(),
    ]
    lilyg = [
        "grass grass grass grass grass".split(),
        "grass crLilyNW crLilyN crLilyNE grass".split(),
        "grass crLilySW crLilyS crLilySE grass".split(),
        "grass grass path grass grass".split(),
        "path path path grass grass".split(),
    ]
    assemblies = [
        ("The sea cliff as it steps east going south: the rock band along the edge, the tall face where the coast "
         "steps, the world map's sea, shallows and surf (its own edges), the road on the cliff top. With Lyra.", cliff,
         [(lyra["down_a"], 7, 1), (syl["down_a"], 8, 4)], anim_all),
        ("The gorge and the bridge: the gorge's north wall with a waterfall down it, the river five squares wide "
         "with falls across it, its last falls pouring into the sea; the bridge over it all, its west parapet broken in "
         "one place, its east in another. Lyra on the deck.", gorge,
         [(lyra["down_a"], 5, 4), (sol["down_a"], 5, 8)], anim_all),
        ("The forest's edge: two giants standing out in front of the canopy (its rounded rim on open ground, the dark "
         "under it and trunks where its south side shows).", forest,
         [(lyra["down_a"], 2, 3)], None),
        ("The Lily as the road sees it, with the road reaching its arch.", lilyg, [(lyra["up_a"], 2, 3)], None),
    ]
    cols = {}
    for tid, d in S.items():
        for v in d["variants"]:
            cols[tid] = max(cols.get(tid, 0), K.stats(v)[0])
    notes = [
        "Pass 2, as sent back: (1) the cliff's and the gorge's faces are rock now, horizontal strata with wandering "
        "ledges, a few slanting fractures and cracks, in a cooler grey-brown, darker and wet toward the foot (the "
        "gorge's a step darker still, its moss and seeps kept); (2) the bridge is two steps darker: big worn slabs of "
        "uneven size, moss, water stains, darker parapets and posts, the cracks and gaps kept (its deck has two "
        "variants now, so it doesn't repeat square by square); (3) the giants are darker and colder, their trunks and "
        "roots gnarled and twisting, more moss hanging, ragged crowns with dead branches. Unchanged: the river, the "
        "falls, the shore, the rock band and the Lily's icon. Pass 1's drafts are kept in drafts/ch3/coast/pass1/.",
        "Drafts in tools/art-tiles/drafts/ch3/coast/tiles/ (%d tiles); the terrain each would take is proposed in its "
        "_terrain.json, every one a copy of a Chapter 1 terrain (its kind and cover): faces and rock as the ridge, the "
        "river and falls as water, the bridge's deck as the bridge, its parapets as a fence, the trees as a tree, the "
        "Lily's icon as Ishetar's." % len(S),
        "Colours per tile: at most %d (the limit is 15)." % max(cols.values()),
        "Reused from the world map, as D-417 asks: the sea (water0), the shallows and their surf, the grey shore, the "
        "ridge, highland and hills, grass, flowers, path, bushes and trees, and Ishetar's icon. The rock band is the "
        "ridge's own drawing; it has its own id only so the tall face can stand under it.",
        "The faces are explicit pieces (upper over lower), as the dungeon's are: only south-facing faces show (3/4 "
        "view), so the cliff shows its face wherever the coast steps east going south, and the gorge shows its north "
        "wall; the coast's west-facing edges and the gorge's south bank show the rock band's lit rim.",
    ]
    guesses = [
        "The cliffs' faces (two squares tall where they drop to the sea): rock in horizontal strata, a cooler "
        "grey-brown than the rock band on top, which stays the world map's own warm ridge; the lip where they meet "
        "keeps the band's warm stone.",
        "\"Waterfalls all along\" the river: falls across the river every few squares as it steps down to the sea, "
        "the last pouring into the surf, and falls down the gorge's wall from clefts under its rim.",
        "The gorge: the river runs between a tall north wall and a low rocky south bank (its north-facing wall is "
        "hidden in the 3/4 view).",
        "The bridge: dark weathered stone, three squares wide (the road walks its middle): big worn slabs of uneven "
        "size, moss in the joints and in clumps, water stains, cracks; dark parapet blocks of uneven length with grey "
        "lichen and moss, two gaps where blocks have fallen (one lying on the deck); chipped, mossy end posts. Nothing "
        "else on it: no statues, no carvings.",
        "The giant trees: dark, cold crowns twice the world map's trees, their rims ragged and drooping, dark gaps in "
        "them and dead bare branches poking out; gnarled grey trunks twisting as they rise, gnarled roots snaking over "
        "the ground, long grey moss hanging all round (and from the canopy's edge); a deep shadow under each. The "
        "canopy is crowns packed so close only dark gaps show.",
        "The Lily on the road: an icon like Ishetar's (3 x 2): the low brick wall with the wrought iron arch in its "
        "front, a striped lawn, hedges and flowers, the manor (cream walls, teal trim) with a slate roof (the icon's "
        "roof only: the Lily's maps stay roofless, D-419), the ruined temple behind on the left and the tower's dark "
        "obelisk behind on the right, as the square of maps lies (D-405).",
    ]
    path = os.path.join(K.SNAPS, "coast-tiles-pass%d.png" % PASS)
    return K.tiles_sheet(path, "Chapter 3, the coast road: its new tiles, pass %d (DRAFT, not wired)" % PASS,
                         ["D-416, D-417: cliffs along the sea like those north of Ishetar; a generously wide river "
                          "with waterfalls all along it to the coast, crossed by a large, dark, weathered stone bridge "
                          "with cracked railings, a little ominous; huge dark trees closing in, the Lily's grounds just "
                          "before them. Every tile at 3x with its 1x beside it; then the pieces together, with the "
                          "cast."], kit, groups, assemblies, notes, guesses, width=1900)


# ================================================================ the map (24 wide, 48 tall: three stretches of 16 rows)
# Written by hand as rows. '@' marks a square covered by a piece, stamped by its top-left corner in STAMPS.
MAP_LEGEND = {"~": "water0", "-": "shallows0", "q": "shore", ".": "grass", ",": "grassFlowers", "=": "path",
              "f": "forest", "T": "tree", "S": "pines", "e": "highland", "E": "hills", "R": "crCliffTop",
              "H": "crFaceHi", "L": "crFaceLo", "h": "crGorgeHi", "l": "crGorgeLo", "y": "crGorgeFallHi0",
              "z": "crGorgeFallLo0", "w": "crRiver0", "F": "crFalls0", "[": "crBridgeNW", "^": "crBridgeN",
              "]": "crBridgeNE", "(": "crBridgeW", ":": "crBridgeM", ")": "crBridgeE", "<": "crBridgeGapW",
              ">": "crBridgeGapE", "{": "crBridgeSW", "_": "crBridgeS", "}": "crBridgeSE", "K": "crCanopy"}
MAP_PIECES = {"town": [["townNW", "townNE"], ["townSW", "townSE"]],
              "giantA": [["crGiantANW", "crGiantANE"], ["crGiantAW", "crGiantAE"], ["crGiantASW", "crGiantASE"]],
              "giantB": [["crGiantBNW", "crGiantBNE"], ["crGiantBW", "crGiantBE"], ["crGiantBSW", "crGiantBSE"]],
              "lily": [["crLilyNW", "crLilyN", "crLilyNE"], ["crLilySW", "crLilyS", "crLilySE"]]}
ROAD = {
    "rows": [
        # 012345678901234567890123     the cliffs: Ishetar's icon, the road south along the cliff top
        "~~-@@.....,....RRReEEeEE",  # 0
        "~~-@@=.f.......RRReeEEEe",  # 1
        "~~-qq=..........RRReEEEe",  # 2
        "~~-RR==....,....RReeEEEe",  # 3
        "~~-RR.=....f....RRReeEEE",  # 4
        "~~-RR.==..T......RReEEEe",  # 5
        "~~-HHRR=......T..RRReeEE",  # 6   the coast steps east: the tall face
        "~~-LLRR==.........RReeEE",  # 7
        "~~~--RR.=....,....RRReEE",  # 8
        "~~~~-RR.=..T......RRReEE",  # 9
        "~~~~-RR.==...f.....RReEE",  # 10
        "~~~~-RR..=.....,..fRRReE",  # 11
        "~~~~-RRR.=..T......RReeE",  # 12
        "~~~~-HHRR=.........RRReE",  # 13  and again
        "~~~~-LLRR==....f....RReE",  # 14
        "~~~~~--RR.=....,...RRReE",  # 15
        # the bridge: a headland north of the river's mouth, the gorge, the river and its falls
        "~~~--RRR..==......RRRReE",  # 16
        "~~-RRRR....=.....RRRRRRR",  # 17
        "~~-RR.....[^]RRRRRRRRRRR",  # 18  the bridge's north end
        "~~-hhhyhhh(:)hhhhhyhhhhh",  # 19  the gorge's north wall, falls down it
        "~~-lllzlll(:)lllllzlllll",  # 20
        "~~-FwwwFww(:)wwwwFwwwwFw",  # 21  the river, five wide, falls across it, the last into the sea
        "~~-FwwwFww<:)wwwwFwwwwFw",  # 22
        "~~-FwwwFww(:)wwwwFwwwwFw",  # 23
        "~~-FwwwFww(:>wwwwFwwwwFw",  # 24
        "~~-FwwwFww(:)wwwwFwwwwFw",  # 25
        "~~-RRRRRRR{_}RRRRRRRRRRR",  # 26  the south bank, the bridge's south end
        "~~-RR......=.....TKKKKKK",  # 27
        "~~-RR.,....=.....@@KKKKK",  # 28
        "~~-RR......=.....@@KKKKK",  # 29
        "~~-HHRR....=..,..@@KKKKK",  # 30  the coast steps east
        "~~-LLRR....=......KKKKKK",  # 31
        # the forest: giants close in on the east and the south, the Lily's grounds just before them
        "~~---RR....=....@@KKKKKK",  # 32
        "~~~~-RR....=....@@KKKKKK",  # 33
        "~~~~-RR..f.=....@@KKKKKK",  # 34
        "~~~~-RR....=...@@KKKKKKK",  # 35
        "~~~~-RR..,.=...@@KKKKKKK",  # 36
        "~~~~-RR....=...@@KKKKKKK",  # 37
        "~~~~-RR....=..@@KKKKKKKK",  # 38
        "~~~~-RR....=..@@KKKKKKKK",  # 39
        "~~~~-RR.@@@=..@@KKKKKKKK",  # 40  the Lily
        "~~~~-RR.@@@=...KKKKKKKKK",  # 41
        "~~~~-RR..===...KKKKKKKKK",  # 42
        "~~~~-RR.@@..@@KKKKKKKKKK",  # 43
        "~~~~-RR.@@..@@KKKKKKKKKK",  # 44
        "~~~~-RR.@@KK@@KKKKKKKKKK",  # 45
        "~~~~-RRKKKKKKKKKKKKKKKKK",  # 46
        "~~~~-RRKKKKKKKKKKKKKKKKK",  # 47
    ],
    "stamps": [("town", 3, 0), ("giantA", 17, 28), ("giantB", 16, 32), ("giantA", 15, 35), ("giantB", 14, 38),
               ("lily", 8, 40), ("giantA", 8, 43), ("giantB", 12, 43)],
    "joins": [
        {"to": "ishetar-town (the south gate)", "kind": "overland exit", "at": {"x": 3, "y": 0, "w": 2, "h": 2},
         "arrive": {"x": 5, "y": 2, "facing": "down"}},
        {"to": "lily-inside-manor (the front door, D-406)", "kind": "overland exit",
         "at": {"x": 8, "y": 40, "w": 3, "h": 2}, "arrive": {"x": 9, "y": 42, "facing": "down"}},
    ],
}
TILE_TERRAIN = {"shallows0": "shallows"}   # the exported tiles whose terrain id differs from the tile's


def road_grid():
    rows = ROAD["rows"]
    assert len(rows) == 48 and all(len(r) == 24 for r in rows), [len(r) for r in rows]
    g = [[MAP_LEGEND.get(c) for c in r] for r in rows]
    for (name, x, y) in ROAD["stamps"]:
        for dy, prow in enumerate(MAP_PIECES[name]):
            for dx, tid in enumerate(prow):
                assert rows[y + dy][x + dx] == "@", (name, x + dx, y + dy)
                g[y + dy][x + dx] = tid
    missing = [(x, y) for y in range(48) for x in range(24) if g[y][x] is None]
    assert not missing, missing
    return g


def map_terrain_of(tid):
    return TILE_TERRAIN.get(tid, terrain_of(tid))


def road_checks(g, S):
    extra = terrain_entries(S)
    tg = [[map_terrain_of(t) for t in row] for row in g]
    a = ROAD["joins"][0]["arrive"]
    lines, seen = K.walk_check(tg, extra, "the coast road", start=(a["x"], a["y"]))
    terr0, cost0 = K.terrain_defs(extra)
    cut = [(x, y) for y in range(48) for x in range(24) if (x, y) not in seen and
           cost0["foot"][terr0[tg[y][x]]["kind"]] is not None]
    if cut and all(x >= 17 and y <= 17 and tg[y][x] in ("highland", "grass") for (x, y) in cut):
        lines[1] = ("  every square the party can reach is joined to every other, on foot; the %d squares of highland "
                    "beyond the rocky spine are scenery, closed off (no one can reach them)" % len(cut))
    b = ROAD["joins"][1]["arrive"]
    n = K.steps_between(tg, extra, (a["x"], a["y"]), (b["x"], b["y"]))
    lines.append("  from Ishetar's arrival (%d,%d) to the Lily's (%d,%d): %s squares on foot" %
                 (a["x"], a["y"], b["x"], b["y"], n))
    terr, cost = K.terrain_defs(extra)
    for (y0, y1, lab) in ((0, 16, "the cliffs"), (16, 32, "the bridge"), (32, 48, "the forest")):
        xs = [x for (x, y) in seen if y0 <= y < y1]
        lines.append("  %s: the party reaches column %d at most (the east edge is column 23)" % (lab, max(xs)))
    for j in ROAD["joins"]:
        r = j["at"]
        cells = [(r["x"] + i, r["y"] + k) for i in range(r["w"]) for k in range(r["h"])]
        nbs = [(x + dx, y + dy) for (x, y) in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
               if (x + dx, y + dy) not in cells]
        touch = [c for c in nbs if c in seen]
        lines.append("  the join to %s: its icon %s, walked into from %s" %
                     (j["to"], " ".join("%d,%d" % c for c in cells), " ".join("%d,%d" % c for c in sorted(touch))))
    lines.append("  every new piece is a copy of a Chapter 1 terrain (its kind and cover): %d entries" %
                 len(K.clone_check(extra)))
    return lines


def encode_road(g):
    """The draft's rows in its own characters (the hand-written rows, stamps resolved into single characters)."""
    legend = {}
    chars = iter("~-q.,=fTSeERHLhlyzwF[^](:)<>{_}K" + "0123456789" + "abcdgijkmnoprstuvx" + "ABCDGIJMNOPQUVWXYZ")
    rev = {}
    out = []
    for row in g:
        r = ""
        for t in row:
            if t not in rev:
                c = next(chars)
                rev[t] = c
                legend[c] = map_terrain_of(t)
            r += rev[t]
        out.append(r)
    return out, legend


def write_road(g, S):
    rows, legend = encode_road(g)
    used = []
    for row in g:
        for t in row:
            if map_terrain_of(t) not in used:
                used.append(map_terrain_of(t))
    ents = {e["id"]: e for e in terrain_entries(S)}
    d = {"id": "coast-road", "status": "DRAFT, not loaded by the game: the map, its joins and arrival squares only. "
                                      "tools/art-tiles/ch3_coast.py writes it",
         "kind": "overland (as the world map: no fights on it, D-397)", "size": [24, 48], "legend": legend,
         "newTerrain": [ents[u] for u in used if u in ents], "newTiles": "drafts/ch3/coast/tiles/",
         "animate": {terrain_of(k): [k, v] for k, v in ANIM.items()}, "rows": rows, "joins": ROAD["joins"]}
    path = os.path.join(OUT, "coast-road.json")
    with open(path, "w") as f:
        f.write("{\n")
        keys = list(d)
        for i, k in enumerate(keys):
            v = d[k]
            sep = "," if i < len(keys) - 1 else ""
            if k in ("rows", "newTerrain", "joins"):
                f.write(' %s: [\n%s\n ]%s\n' % (json.dumps(k), ",\n".join("  " + json.dumps(x, ensure_ascii=False)
                                                                          for x in v), sep))
            else:
                f.write(' %s: %s%s\n' % (json.dumps(k), json.dumps(v, ensure_ascii=False), sep))
        f.write("}\n")
    json.load(open(path))
    return path


def road_sheet(kit, g, S, lines):
    anim_all = dict(ANIM, water0="water1", shallows0="shallows1")
    base = K.render(kit, g)
    frame1 = K.render(kit, g, anim_all, 1)
    marks = []
    for j in ROAD["joins"]:
        r = j["at"]
        marks.append((r["x"], r["y"], r["w"], r["h"], "", (120, 220, 255)))
        a = j["arrive"]
        marks.append((a["x"], a["y"], 1, 1, "A", (250, 226, 130)))
    for (y, lab) in ((0, "the cliffs"), (16, "the bridge"), (32, "the forest")):
        marks.append((0, y, 24, 16, lab, (200, 200, 200)))
    lyra, syl, sol = K.cast("lyra"), K.cast("sylvarie"), K.cast("solara")
    crop = K.lineup_on(base, 5, 15, 12, 14, [(lyra["down_a"], 6, 6), (syl["down_a"], 6, 3), (sol["down_a"], 6, 11)])
    key = ["Blue outline: a join (walking into the icon takes the party on). A (gold): the arrival square when the "
           "party comes in by that join. Grey: the three stretches of 16 rows.",
           "Legend (the draft's own characters; terrain ids): " +
           ", ".join("%s %s" % (k, v) for k, v in encode_road(g)[1].items())]
    notes = [
        "Pass 2: the layout is pass 1's, unchanged (it passed); only the tiles are redrawn (the tiles' pass 2: rock "
        "faces, the darker bridge, the spooky giants).",
        "One tall map that scrolls (D-417), 24 x 48, in three stretches of 16 rows. The road leaves Ishetar's icon "
        "(the world map's own, its south side) and runs south along the cliff top, crosses the gorge on the bridge, "
        "and goes on south between the cliffs and the forest to the Lily's arch.",
        "The cliffs: the sea and its surf down the west edge, the rock band along the cliff's edge, the coast stepping "
        "east twice (the tall face shows at each step), then jogging back west into a headland over the river's "
        "mouth. The east is a rocky spine (the rock band's drawing) with dry highland and hills beyond it, closed off "
        "from the road.",
        "The bridge: the gorge runs the map's whole width, its north wall two squares tall with two falls down it; "
        "the river five squares wide with falls across it at four places, the last pouring into the sea; the bridge "
        "three squares wide (the road walks its middle), one gap in each parapet. Its south bank is the rock band, "
        "so the gorge closes off the east.",
        "The forest: giants (2 x 3) stand out in front of the canopy, closing in from the east and then the south; "
        "the Lily's icon sits on the cliff top just before them, the road reaching its arch from the north and "
        "turning to its gate.",
    ]
    guesses = [
        "Ishetar's icon at the top, as the road's start (the world map has it at its bottom): walking into it takes "
        "the party back to the south gate. The join's target is the PM's wiring.",
        "The Lily's icon at the bottom, its front facing south like Ishetar's (the arch in its front wall): walking "
        "into it takes the party to Inside Manor's front door (D-406).",
        "The east blocked by a rocky spine along the first stretch (the ridge's rock under the cliff's id), the gorge "
        "and its rocky south bank in the second, the forest in the third.",
        "The road's line: down the cliff top close to the sea, so the cliffs and the sea stay in view the whole way.",
        "No signposts, no people, no wrecks or birds: nothing that is story (none is in the log).",
    ]
    path = os.path.join(K.SNAPS, "coast-map-pass%d.png" % PASS)
    title = "Chapter 3, the coast road, pass %d (DRAFT, not wired): 24 x 48, three stretches" % PASS
    sub = ["Left: the map at 2x. Right: the same with its columns and rows from 0, its joins and arrival squares. "
           "Below: 1x; the cast on the bridge for scale (3x); the water's second frame at 1x."]
    return K.map_sheet(path, title, sub, base, 24, 48, marks, key,
                       (crop, "The cast at the bridge, 3x, for scale only: Lyra, Sylvarie, Solara"), notes, guesses,
                       lines, extra=[(frame1, "1x, the water's frame 1")])




if __name__ == "__main__":
    what = sys.argv[1] if sys.argv[1:] else "tiles"
    kit, S = kit_all()
    if what == "tiles":
        for tid, d in S.items():
            print("%-16s %s" % (tid, [K.stats(v) for v in d["variants"]]))
        print("wrote", K.write_tiles(S, "coast/tiles", SOURCE))
        print("wrote", write_terrain(S))
        print("wrote", tiles_sheet(kit, S))
    elif what == "map":
        g = road_grid()
        lines = road_checks(g, S)
        print("\n".join(lines))
        print("wrote", write_road(g, S))
        print("wrote", road_sheet(kit, g, S, lines))
