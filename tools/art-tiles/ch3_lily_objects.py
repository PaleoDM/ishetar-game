"""Chapter 3's Restful Lily: the mystery sandbox's nine new objects (D-473 to D-477), drawn and placed on the Lily's
four maps, and the temple doors' opening (DRAFTS, not wired into the game).

    python3 -I ch3_lily_objects.py manor       # Inside Manor: the luggage pile
    python3 -I ch3_lily_objects.py courtyard   # the Courtyard: the plaque, the offering bowl, the sun-and-moon dial
    python3 -I ch3_lily_objects.py left        # Left Outside: the sisters' statue, the gardener's shed
    python3 -I ch3_lily_objects.py right       # Right Outside: the brazier, the crates, the treatment cabinet
    python3 -I ch3_lily_objects.py list        # drafts/ch3/lily/interactables.json (all twelve)
    python3 -I ch3_lily_objects.py doors       # the temple doors' opening (two in-between frames, a GIF), the stairs check
    python3 -I ch3_lily_objects.py gothic      # the Gothic note (D-472): a note only, nothing redrawn
    python3 -I ch3_lily_objects.py all         # every one of the above

Each map run writes the object tiles to drafts/ch3/lily/objects/ (a tile JSON each, as the Lily's own tiles are, their
proposed terrain in objects/_terrain.json), the placed layout to drafts/ch3/lily/pass2/<map>.json (the approved layout
in drafts/ch3/lily/<map>.json is never touched: pass 2 is the same rows with the objects' squares changed), and the
review sheet .snaps/art/ch3/lily-objects-<map>-pass<N>.png, and prints the checks.

How they're drawn: as the manor's furniture is (ch3_manor.py): on a canvas, by hand (hand-placed spans and stamps, no
rng), outlined in ink, lit from the upper left, the shadow down and to the right, then set on the floor of the square it
stands on (that square's own variant, so it meets its neighbours as the floor did). Every colour is already a kit key;
at most 15 a tile. Each piece takes the terrain of a Chapter 1 piece (its kind and cover): blocked, as furniture is.
What each shows follows its line in D-476 (the brazier brass, the sisters crowned, the vials glowing, a drawer ajar).

The one exception is the dedication plaque: a map object (32 x 38) set into the colonnade between two columns, over
the span's own tiles. As a tile it would make the columns either side draw their ends (the colonnade's edge rule names
its own four tiles), and changing those approved tiles isn't this file's to do. Its squares are the colonnade's,
blocked already.

Reads, never edits: ch3_kit.py, ch3_lily.py, ch3_manor.py, ch3_dungeon.py, ch3_coast.py's drafts, objects.py and the
approved layouts.
"""
import contextlib
import io
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ch3_kit as K  # noqa: E402
from ch3_kit import N, T  # noqa: E402
import objects as ob  # noqa: E402  (the keyed canvas C, read only)


def _quiet():
    return contextlib.redirect_stdout(io.StringIO())


with _quiet():
    import ch3_lily as L  # noqa: E402
    import ch3_manor as M  # noqa: E402
    import ch3_dungeon as dg  # noqa: E402

PASS = {"manor": 2, "courtyard": 1, "left": 1, "right": 1, "doors": 1}
SOURCE = "tools/art-tiles/ch3_lily_objects.py (Chapter 3 draft, pass 1; D-473 to D-477)"
LILY = os.path.join(K.DRAFTS, "lily")
OBJ_OUT = os.path.join(LILY, "objects")
PASS2 = os.path.join(LILY, "pass2")
MAPS = {"manor": ("inside-manor", "lily-inside-manor", "Inside Manor"),
        "courtyard": ("courtyard", "lily-courtyard", "the Courtyard"),
        "left": ("left-outside", "lily-left-outside", "Left Outside (the temple yard)"),
        "right": ("right-outside", "lily-right-outside", "Right Outside (the tower)")}


def C(w, h):
    return ob.C(w, h)


def ellipse_fill(c, cx, cy, rx, ry, fn):
    for y in range(c.h):
        for x in range(c.w):
            u, w = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if u * u + w * w <= 1:
                c.set(x, y, fn(x, y, u, w))


def over(c, d):
    """Canvas d drawn over canvas c (its own ink kept)."""
    for (x, y) in d.mask():
        c.set(x, y, d.get(x, y))


# ================================================================ Inside Manor: the luggage pile
def luggage():
    """Pass 1 (sent back for D-476's 'behind the settee'; kept for the record, unused). Trunks and bags tucked in at the settee's west end, still packed, still tagged: a red leather trunk (brass
    corners, dark straps, a lock), a cream valise on it with a teal band, a teal carpet bag leaning in front; a white
    tag on a string from the valise's handle and the bag's."""
    c = C(N, N)
    trunk = C(N, N)
    for y in range(11, 22):
        for x in range(6, 23):
            k = "A" if y <= 13 else "z"
            if y == 14:
                k = "J"                                         # the lid's seam
            if x in (10, 18):
                k = "J"                                         # the straps
            if x == 6 and y > 14:
                k = "A"                                         # the lit west edge
            trunk.set(x, y, k)
    for (x, y) in ((6, 11), (22, 11), (6, 21), (22, 21), (6, 15), (22, 15)):
        trunk.set(x, y, "P")                                    # brass corners
    trunk.stamp(["Q", "P"], 14, 16)                             # the lock
    trunk.outline()
    over(c, trunk)
    val = C(N, N)                                               # the valise on the trunk's lid
    for y in range(5, 12):
        for x in range(9, 20):
            k = "Б" if y <= 6 else "И" if y == 8 else "Ж"
            if x == 19 and y > 6:
                k = "Ж" if y != 8 else "И"
            val.set(x, y, k)
    val.stamp(["P"], 10, 7)
    val.stamp(["P"], 18, 7)
    val.stamp(["JJJ"], 13, 3)
    val.stamp(["J...J"], 12, 4)
    val.outline()
    over(c, val)
    bag = C(N, N)                                               # the carpet bag, leaning on the trunk's west end
    for y in range(12, 22):
        half = 2.6 if y < 14 else 3.6
        for x in range(0, 10):
            u = x + 0.5 - 5
            if abs(u) <= half:
                k = "Ц" if u < -1.5 else "И" if u > 2 else "Й"
                if (x + 2 * y) % 5 == 0 and y > 13:
                    k = "Ц" if k != "Ц" else "Й"                # the carpet's pattern
                bag.set(x, y, k)
    for x in range(2, 9):
        bag.set(x, 13, "J")                                     # the frame's clasp line
    bag.stamp(["PP"], 4, 13)
    bag.stamp([".JJ.", "J..J"], 3, 9)                           # its handles
    bag.outline()
    over(c, bag)
    # the tags: a white card on a dark string, off the valise's handle and the bag's
    c.stamp(["J", ".J", "SS", "SS"], 16, 2)
    c.stamp(["J", "SS", "SS"], 1, 10)
    c.set(17, 4, "#")
    L.shadow_on(c, None, "L", dx=2, dy=1)
    return c


def luggage3():
    """SENT BACK (the user's rule: every object exactly one square); kept for the record, unused. Pass 2 (D-476's
    'tucked behind the settee'): the pile three squares long behind the settee's back, between it
    and the sitting room's south wall. West to east: a steamer trunk on end (red leather, slats, brass corners and
    lock), a flat trunk with a cream valise on it, two suitcases stacked (teal under cream) with a striped hatbox on
    top, a teal carpet bag in front; white tags on strings off the handles."""
    c = C(3 * N, N)

    def item(fn):
        d = C(3 * N, N)
        fn(d)
        d.outline()
        over(c, d)

    def steamer(d):
        for y in range(3, 22):
            for x in range(2, 13):
                k = "A" if x == 2 or y <= 4 else "z"
                if y in (9, 16):
                    k = "J"                                     # the slats
                d.set(x, y, k)
        for (x, y) in ((2, 3), (12, 3), (2, 21), (12, 21)):
            d.set(x, y, "P")
        d.stamp(["P", "Q"], 7, 11)                              # the lock

    def flat(d):
        for y in range(11, 22):
            for x in range(13, 39):
                k = "A" if y <= 12 else "J" if y == 13 else "z"
                if x in (19, 32) and y > 13:
                    k = "J"                                     # the straps
                d.set(x, y, k)
        for (x, y) in ((13, 14), (38, 14), (13, 21), (38, 21)):
            d.set(x, y, "P")
        d.stamp(["P", "Q"], 25, 15)

    def valise(d):
        for y in range(5, 11):
            for x in range(18, 33):
                d.set(x, y, "Б" if y <= 6 else "И" if y == 8 else "Ж")
        d.stamp(["JJJJ", "J..J"], 23, 3)
        d.set(19, 7, "P")
        d.set(32, 7, "P")

    def cases(d):
        for y in range(13, 22):
            for x in range(41, 57):
                d.set(x, y, "Ц" if x == 41 or y == 13 else "И" if y in (17, 21) or x == 56 else "Й")
        for y in range(8, 13):
            for x in range(43, 56):
                d.set(x, y, "Б" if y == 8 or x == 43 else "Ж")
        d.stamp(["JJ"], 48, 7)

    def hatbox(d):
        for y in range(1, 8):
            for x in range(45, 53):
                k = "Б" if (x - 45) % 3 else "И"                # its stripes
                if y <= 2:
                    k = "И" if y == 2 else "Ц"                  # the lid
                d.set(x, y, k)

    def bag(d):
        for y in range(12, 22):
            half = 2.6 if y < 14 else 3.6
            for x in range(55, 68):
                u = x + 0.5 - 61
                if abs(u) <= half:
                    k = "Ц" if u < -1.5 else "И" if u > 2 else "Й"
                    if (x + 2 * y) % 5 == 0 and y > 13:
                        k = "Ц" if k != "Ц" else "Й"            # the carpet's pattern
                    d.set(x, y, k)
        for x in range(58, 65):
            d.set(x, 13, "J")
        d.stamp(["PP"], 60, 13)
        d.stamp([".JJ.", "J..J"], 59, 9)

    for fn in (steamer, flat, valise, cases, hatbox, bag):
        item(fn)
    # the tags: a white card on a dark string, off the steamer's lock, the valise's handle, the bag's
    c.stamp(["J", "SS", "SS"], 9, 12)
    c.stamp(["J.", ".J", "SS", "SS"], 27, 2)
    c.stamp(["J", "SS", "SS"], 64, 8)
    L.shadow_on(c, None, "L", dx=2, dy=1)
    return c


# The portrait wall (pass 2: D-476's 'dozens of small portraits of smiling guests ... one frame hangs slightly
# crooked'): the sitting room's north wall from 2,1 to 6,1 hung with small gilt frames in two even rows, four to a
# square, forty in all; each a dark varnished ground and a pale bust. One, in the middle square, hangs crooked:
# Morgana's Sandbox 2 hiding place (D-475's star), so it's the one thing out of line on an orderly wall.
GROUNDS = ["И", "y", "a", "z", "И", "a", "y", "z"]
CLOTHES = ["З", "Й", "Ж", "Й", "З", "Ж"]
CROOKED = (12, 7.5, 30)                                        # the crooked frame: its column (x0, top), its tilt


def gallery(seed, crooked=False):
    t = M.face_in(0)

    def frame_px(u, v, i):
        """The colour of a frame 5 x 5 at local (u, v): the gilt ring lit upper left, the picture inside."""
        if u == 0 or v == 0:
            return "P"
        if u == 4 or v == 4:
            return "R"
        g = GROUNDS[(seed * 3 + i) % len(GROUNDS)]
        cl = CLOTHES[(seed + i * 5) % len(CLOTHES)]
        if cl == g:
            cl = "З"
        pic = [[g, "Б", g], [cl, "Б", cl], [cl, cl, cl]]
        return pic[v - 1][u - 1]

    for row, y0 in enumerate((5, 11)):
        for col, x0 in enumerate((0, 6, 12, 18)):
            i = row * 4 + col
            if crooked and x0 == CROOKED[0]:
                continue                                        # its slot, and the one below it, which it hangs across
            for v in range(5):
                for u in range(5):
                    t.set(x0 + u, y0 + v, frame_px(u, v, i))
            for v in range(1, 6):
                if y0 + v < 16:
                    t.set(x0 + 5, y0 + v, "З")                  # its shadow on the paper
            if y0 + 5 < 16:
                for u in range(1, 6):
                    t.set(x0 + u, y0 + 5, "З")
    if crooked:
        x0, top, deg = CROOKED
        a = math.radians(deg)
        cx, cy = x0 + 2.5, top + 2.5                            # turned about its own middle: it hangs askew
        g = GROUNDS[(seed * 3 + 2) % len(GROUNDS)]
        pic = [[g, "Б", g], ["Й", "Б", "Й"], ["Й", "Й", "Й"]]
        shape = {}
        for y in range(int(top) - 3, int(top) + 9):
            for x in range(x0 - 3, x0 + 9):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                u = dx * math.cos(a) + dy * math.sin(a)
                v = -dx * math.sin(a) + dy * math.cos(a)
                m = max(abs(u), abs(v))
                if m <= 2.55:
                    if m > 1.5:
                        shape[(x, y)] = "P" if (v < -1.5 or u < -1.5) else "R"
                    else:
                        shape[(x, y)] = pic[min(2, int(v + 1.5))][min(2, int(u + 1.5))]
        paper = {"Ж", "Б"}
        for (x, y) in shape:
            if (x + 1, y + 1) not in shape and y + 1 < 16 and t.rows()[y + 1][x + 1] in paper:
                t.set(x + 1, y + 1, "З")                        # its shadow
        for (x, y), k in shape.items():
            t.set(x, y, k)
    return t


def gallery_tiles():
    """SENT BACK (one-square rule; the approved mnPortrait0-2 stand); kept for the record, unused. The redrawn
    mnPortrait0-2 (the same ids, so every edge that names them still holds): mnPortrait0 and 2 each
    hang on two squares (two variants, so no two squares show the same wall), mnPortrait1 alone in the middle, with
    the crooked frame."""
    fe = [{"side": s, "when": ["mnTop"], "rows": M.face_ends(s, "corner").rows()} for s in "we"] + \
         [{"side": s, "when": ["cyMarble"], "rows": M.face_ends(s, "jamb").rows()} for s in "we"]
    note = ("the portrait wall in the sitting room, pass 2 (D-476: dozens of small portraits of smiling guests): small "
            "gilt frames in two even rows, four to a square; %s (blocked; examined from the square below)")
    S_ = {"mnPortrait0": {"variants": [gallery(1), gallery(0)], "edges": fe,
                          "note": note % "its west end (2,1 and 3,1)"},
          "mnPortrait1": {"variants": [gallery(2, crooked=True)], "edges": fe,
                          "note": note % "the middle square (4,1), one frame hanging crooked (Morgana's hiding place, "
                                         "D-475)"},
          "mnPortrait2": {"variants": [gallery(4), gallery(3)], "edges": fe,
                          "note": note % "its east end (5,1 and 6,1)"}}
    for tid, d in S_.items():
        K.tile_json(tid, d, SOURCE)
    return S_


# ================================================================ the Courtyard: the plaque, the bowl, the dial
PLAQUE_W, PLAQUE_H = 32, 38


def plaque():
    """SENT BACK (one-square rule; plaque1 replaces it); kept for the record, unused. The dedication set into the colonnade between two columns, under the beam: a white marble tablet in a moulded
    frame, three carved lines of lettering, a lily carved under them; the second word of the first line ('Temple')
    daubed over in the Lily's cream paint, brush marks and a drip (painted, not chiselled: Morgana's work, D-476).
    32 x 38, anchored bottom-centre on the colonnade's lower square; it stands on the colonnade's step."""
    c = C(PLAQUE_W, PLAQUE_H)
    W, H = PLAQUE_W, PLAQUE_H
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if y >= H - 6:                                      # the plinth on the step
                k = "I" if y == H - 6 else "q" if y == H - 2 else "r" if x > W - 6 else "s"
            elif x in (1, 2) or y in (1, 2):
                k = "I"                                         # the frame, lit
            elif x in (W - 3, W - 2) or y in (H - 8, H - 7):
                k = "q"                                         # the frame, shaded
            elif x == 3 or y == 3:
                k = "r"                                         # the recess's shaded inner lip
            elif x == W - 4 or y == H - 9:
                k = "I"                                         # its lit inner lip
            else:
                k = "s"
            c.set(x, y, k)
    # the lettering: three carved lines, each cut dark with the light catching its lower lip
    LINES = [(9, [(6, 3), (11, 7), (20, 2), (24, 2)]), (15, [(6, 3), (11, 7), (20, 5)]), (21, [(9, 5), (16, 7)])]
    for (y, words) in LINES:
        for (x0, w) in words:
            for i in range(w):
                x = x0 + i
                tall = (i % 3 == 0)
                c.set(x, y, "p")
                c.set(x, y + 1, "p" if tall else "q")
                c.set(x, y + 2, "I")
    # a carved lily under the lines
    c.stamp([".q.q.", "q.p.q", ".qpq.", "..p.."], 13, 25)
    # the paint over 'Temple': the Lily's cream, brushed on past the word's ends, a drip
    for y in range(8, 13):
        for x in range(10, 19):
            if (y == 8 and x in (10, 18)) or (y == 12 and x not in range(12, 17)):
                continue
            c.set(x, y, "З" if (x + y) % 5 == 0 else "Ж")
    for (x, y) in ((14, 13), (14, 14), (15, 13)):
        c.set(x, y, "Ж")
    c.set(14, 15, "З")
    c.outline()
    return c


def offering_bowl():
    """An old stone offering bowl on a short pedestal beside the spring: grey stone, older than the white marble round
    it; in it a few copper coins and a scattering of nut shells, one more shell dropped on the marble."""
    c = C(N, N)
    for y in range(18, 21):                                     # the foot
        for x in range(7, 17):
            c.set(x, y, "q" if y == 18 and x < 15 else "o" if x > 14 or y == 20 else "p")
    for y in range(13, 18):                                     # the stem
        for x in range(9, 15):
            c.set(x, y, "q" if x == 9 else "o" if x >= 13 else "p")
    ellipse_fill(c, 12, 10, 9.5, 4.8, lambda x, y, u, w: "q" if u < -0.4 else "o" if u > 0.45 else "p")
    ellipse_fill(c, 12, 8.6, 9.5, 3.7, lambda x, y, u, w: "s" if u + w < -0.5 else "r" if u < 0.5 else "q")
    ellipse_fill(c, 12, 8.9, 7.4, 2.6, lambda x, y, u, w: "o" if w < -0.1 else "p")
    for (x, y, k) in [(8, 9, "B"), (9, 9, "A"), (13, 10, "B"), (14, 10, "A"), (16, 9, "B"),     # copper coins
                      (11, 8, "k"), (12, 9, "i"), (15, 8, "k"), (10, 10, "i"), (17, 9, "i")]:   # nut shells
        c.set(x, y, k)
    c.outline()
    c.stamp(["ki", ".i"], 19, 20)                               # a shell dropped on the marble
    L.shadow_on(c, None, "r", dx=2, dy=1)
    return c


def dial():
    """The sundial in the garden: an old pale stone pedestal, the round dial plate seen from above, carved with a
    gilded sun on its west side and a silver crescent moon on its east, hour marks round the rim; the bronze gnomon and
    its shadow (stopped: the line says it points the same way whatever the sun does)."""
    c = C(N, N)
    for y in range(18, 22):                                     # the base
        for x in range(6, 18):
            c.set(x, y, "Ы" if y == 18 and x < 16 else "Ф" if y == 21 or x > 15 else "Э")
    for y in range(11, 18):                                     # the pedestal, swelling at its middle
        half = 2.5 if y in (11, 17) else 3.5 if y in (13, 14, 15) else 3
        for x in range(N):
            u = x + 0.5 - 12
            if abs(u) <= half:
                c.set(x, y, "Ы" if u < -1.5 else "Ф" if u > 1.5 else "Э")
    ellipse_fill(c, 12, 9, 10.5, 4.4, lambda x, y, u, w: "Ф" if w > 0.5 else "Ш")      # the plate's edge
    ellipse_fill(c, 12, 8.2, 10.5, 3.8, lambda x, y, u, w: "Ы" if u + w < -0.6 else "Э")  # its face
    for (x, y) in ((4, 7), (7, 5), (12, 5), (17, 5), (20, 7), (3, 9), (21, 9), (6, 11), (18, 11)):
        c.set(x, y, "Ш")                                        # the hour marks
    c.stamp([".Q.", "QPQ", ".Q."], 5, 7)                        # the sun, gilded
    c.stamp(["щЭ", "щ.", "щЭ"], 16, 7)                          # the crescent moon, silver
    c.set(17, 8, "Э")
    c.stamp(["..и", ".зи", "зи."], 11, 5)                       # the gnomon, bronze
    for (x, y) in ((13, 8), (14, 8), (15, 9), (16, 9)):
        c.set(x, y, "Ш")                                        # its shadow
    c.outline()
    L.shadow_on(c, None, "d", dx=2, dy=1)
    return c


# ================================================================ Left Outside: the statue and the shed
def statue():
    """SENT BACK (one-square rule; statue1 replaces it); kept for the record, unused. The sisters' statue (D-475, D-476): old pale stone like the temple's, two robed women side by side on one
    plinth, their inner hands joined; the elder (west) crowned with the sun, a ring of rays with a trace of old gilt,
    the younger (east) with a crescent moon, a trace of silver. Their faces smashed away (raw dark hollows), the stone
    weathered: streaks down the robes and plinth, a crack, lichen. 48 x 48, two squares by two."""
    c = C(2 * N, 2 * N)
    plinth = C(2 * N, 2 * N)
    for y in range(34, 46):
        for x in range(5, 44):
            if y <= 36:
                k = "Ь" if y == 34 else "Ы"
            elif y >= 44:
                k = "Ф" if x > 40 else "Ш"
            else:
                k = "Ш" if x > 39 else "Ы" if x < 8 else "Э"
                if y == 40 and 10 <= x <= 37:
                    k = "Ф" if x % 3 else "Ш"                   # a worn band of carving
            plinth.set(x, y, k)
    for (x, y) in ((25, 37), (25, 38), (26, 39), (26, 40), (25, 41), (26, 42), (27, 43)):
        plinth.set(x, y, "П")                                   # a crack
    for (x, y) in ((12, 37), (12, 38), (12, 39), (33, 37), (33, 38), (19, 41), (19, 42), (19, 43)):
        plinth.set(x, y, "Ш")                                   # weathering streaks
    for (x, y) in ((7, 43), (8, 44), (9, 44), (38, 42), (39, 43), (36, 44)):
        plinth.set(x, y, "d")                                   # lichen
    plinth.outline()
    for (cx, side) in ((15.5, -1), (32.5, 1)):
        fig = C(2 * N, 2 * N)
        for y in range(15, 35):                                 # the robe, widening to the hem
            half = 4.6 + (y - 15) * 0.2
            for x in range(fig.w):
                u = x + 0.5 - cx
                if abs(u) <= half:
                    k = "Ь" if u < -half * 0.45 else "Э" if u > half * 0.4 else "Ы"
                    if y > 21 and (x - int(cx)) % 4 == 2:
                        k = "Ш" if k != "Э" else "Ф"            # the folds
                    fig.set(x, y, k)
        for y in range(12, 16):                                 # the shoulders under the veil
            half = 3.5 if y == 12 else 4.6
            for x in range(fig.w):
                u = x + 0.5 - cx
                if abs(u) <= half:
                    fig.set(x, y, "Ы" if u < -1.5 else "Э" if u < 2 else "Ш")
        ellipse_fill(fig, cx, 9.5, 3.4, 3.6, lambda x, y, u, w: "Ы" if u + w < -0.4 else "Э" if u < 0.5 else "Ш")
        for y in range(9, 15):                                  # the veil falling either side of the face
            fig.set(int(cx - 3.5), y, "Ы")
            fig.set(int(cx + 3.5), y, "Ш")
        # the face smashed away: a raw hollow, chipped edges
        fig.stamp(["ПЛП", "ЛЛФ", "ФЛ."], int(cx) - 1, 9)
        fig.set(int(cx) - 2, 10, "Ф")
        # the inner arm reaching to her sister's hand; the outer arm folded at the waist
        for i in range(6):
            fig.set(int(cx) + side * (2 + i), 22 + (1 if i > 3 else 0), "Ы" if side < 0 else "Э")
            fig.set(int(cx) + side * (2 + i), 23 + (1 if i > 3 else 0), "Ш")
        for i in range(4):
            fig.set(int(cx) - side * (1 + i), 20, "Ш")
        # weathering: a dark streak down the robe
        for y in range(17, 33, 2):
            fig.set(int(cx) + side * 2, y, "Ф")
        if side < 0:                                            # the sun crown: a ring of rays, a trace of gilt
            for a in range(-170, -9, 20):
                r0, r1 = 3.8, 6.4
                for r in (r0, (r0 + r1) / 2, r1):
                    x = int(round(cx + r * math.cos(math.radians(a)) - 0.5))
                    y = int(round(8.5 + r * math.sin(math.radians(a)) - 0.5))
                    if fig.get(x, y) == ".":
                        fig.set(x, y, "Q" if r == r1 else "Ы")
            for x in range(int(cx) - 3, int(cx) + 3):
                fig.set(x, 6, "Q" if x % 2 else "Ы")            # the circlet
        else:                                                   # the moon crown: a crescent, its horns up
            fig.stamp(["щ.......щ", "щщ.....щщ", ".щщ...щщ.", "..щщщщщ.."], int(cx) - 4, 1)
            for x in range(int(cx) - 2, int(cx) + 2):
                fig.set(x, 5, "Ы")
        fig.outline()
        over(c, fig)
    # the joined hands, over both inner arms
    c.stamp(["ЫЭ", "ШФ"], 23, 23)
    over(plinth, c)
    c = plinth
    L.shadow_on(c, None, "d", dx=2, dy=1)
    return c


def shed():
    """SENT BACK (one-square rule; shed1 replaces it); kept for the record, unused. The gardener's shed, tidy (D-476): a plank shed under a slate pent roof sloping to the front, its door painted
    the Lily's teal; clay pots stacked neatly by the door; a window, and under it a row of soil sacks tied at the neck,
    one open: the soil impossibly rich and dark, a faint glimmer in it. 48 x 48, two squares by two."""
    c = C(2 * N, 2 * N)
    roof = C(2 * N, 2 * N)
    for y in range(2, 24):
        for x in range(1, 47):
            row = (y - 2) // 4
            kx = (x + (row % 2) * 3) % 6
            if y == 2:
                k = "Z"                                         # the ridge, lit
            elif (y - 2) % 4 == 3:
                k = "K"                                         # each course's shadowed lower edge
            elif kx == 0:
                k = "K"
            elif kx == 1 or (y - 2) % 4 == 0:
                k = "Y"
            else:
                k = "V"
            roof.set(x, y, k)
    for x in range(1, 47):
        roof.set(x, 23, "J")                                    # the eave's shadow on the wall
    roof.outline()
    wall = C(2 * N, 2 * N)
    for y in range(24, 46):
        for x in range(3, 45):
            k = (x - 3) % 5
            wall.set(x, y, "J" if y == 24 else "L" if k == 4 else "N" if k == 0 else "M")
    for y in range(27, 46):                                     # the door, teal, its frame lit on the west
        for x in range(6, 17):
            wall.set(x, y, "Ц" if x == 6 or y == 27 else "И" if x == 16 or x == 11 else "Й")
    wall.set(14, 36, "P")                                       # the latch
    for y in range(28, 35):                                     # the window, its frame and cross-bar
        for x in range(28, 39):
            fr = x in (28, 38) or y in (28, 34) or x == 33 or y == 31
            wall.set(x, y, "J" if fr else "H")
    wall.outline()
    over(c, wall)
    over(c, roof)
    pots = C(2 * N, 2 * N)                                      # clay pots by the door, nested in a neat stack
    for (x0, n) in ((18, 3),):
        y = 45
        for i in range(n):
            pots.stamp([".BBA.", ".BBA.", "BBBAA"][::-1], x0, y - 2)
            y -= 3
        pots.stamp([".BA."], x0, y + 1)
    pots.outline()
    over(c, pots)
    sacks = C(2 * N, 2 * N)                                     # the soil sacks under the window, one open
    SACK = ["..jj...",
            "..kj...",
            ".lkkjj.",
            "lllkkjj",
            "llkkkjj",
            "llkkkjj",
            "lkkkjjj",
            ".kkjjj."]
    OPEN = [".UUUUU.",
            "UUUUPUU",
            "lllkkjj",
            "llkkkjj",
            "llkkkjj",
            "lkkkjjj",
            ".kkjjj."]
    for (x0, open_) in ((28, False), (34, True), (40, False)):
        if open_:
            sacks.stamp(OPEN, x0, 39)
        else:
            sacks.stamp(SACK, x0, 38)
    sacks.outline()
    over(c, sacks)
    L.shadow_on(c, None, "d", dx=2, dy=1)
    return c


# ================================================================ one square each (the user's rule)
def plaque1():
    """The dedication plaque in one square (24 x 24): a small white marble tablet standing on the colonnade's step
    between the columns at 12 and 14, a moulded frame, two carved lines, and over the first line's second word
    ('Temple') a daub of the Lily's cream paint with a drip. A map object on the span's own square (13,1), blocked
    already; it draws inside that square only."""
    c = C(N, N)
    for y in range(3, 23):
        for x in range(3, 21):
            if y >= 19:                                         # its foot on the step
                k = "I" if y == 19 else "q" if y == 22 else "r" if x > 17 else "s"
            elif x == 3 or y == 3:
                k = "I"
            elif x == 20 or y == 18:
                k = "q"
            elif x == 4 or y == 4:
                k = "r"                                         # the recess's shaded inner lip
            else:
                k = "s"
            c.set(x, y, k)
    for (y, words) in ((8, [(6, 3), (10, 6), (17, 2)]), (13, [(6, 4), (11, 7)])):
        for (x0, w) in words:
            for i in range(w):
                c.set(x0 + i, y, "p")
                c.set(x0 + i, y + 1, "p" if i % 3 == 0 else "q")
                c.set(x0 + i, y + 2, "I")
    for y in range(7, 11):                                      # the paint over 'Temple', past the word's ends
        for x in range(9, 17):
            if (y == 7 and x in (9, 16)) or (y == 10 and x not in range(11, 15)):
                continue
            c.set(x, y, "З" if (x + y) % 5 == 0 else "Ж")
    c.set(12, 11, "Ж")
    c.set(12, 12, "З")                                          # the drip
    c.stamp(["q.q", ".p."], 11, 16)                             # a carved lily, small
    c.outline()
    return c


def statue1():
    """The sisters' statue in one square: two small robed, veiled women side by side on one plinth, the elder
    (west) crowned with the sun (gilt rays), the younger (east) with a crescent moon (silver); their faces smashed to
    dark hollows; the old pale stone weathered, a crack in the plinth, lichen at its foot."""
    c = C(N, N)
    plinth = C(N, N)
    for y in range(18, 23):
        for x in range(2, 22):
            k = "Ь" if y == 18 else "Ш" if y == 22 or x > 19 else "Э"
            plinth.set(x, y, k)
    plinth.stamp(["П", "П", ".П"], 12, 19)                      # the crack
    plinth.stamp(["d.", "dd"], 3, 21)                           # lichen
    plinth.outline()
    for (cx, crown) in ((7.5, "sun"), (16.5, "moon")):
        fig = C(N, N)
        for y in range(9, 19):                                  # the robe
            half = 2.6 + (y - 9) * 0.18
            for x in range(N):
                u = x + 0.5 - cx
                if abs(u) <= half:
                    fig.set(x, y, "Ь" if u < -half * 0.4 else "Ш" if u > half * 0.45 else "Ы")
        ellipse_fill(fig, cx, 7.0, 2.2, 2.4, lambda x, y, u, w: "Ы" if u < 0 else "Э")   # the veiled head
        fig.set(int(cx) - 1, 7, "Л")                            # the face smashed away
        fig.set(int(cx), 7, "П")
        fig.set(int(cx) - 1, 8, "П")
        if crown == "sun":                                      # the sun's rays, gilt
            fig.stamp(["Q.Q.Q", ".QQQ."], int(cx) - 2, 2)
        else:                                                   # the crescent, its horns up
            fig.stamp(["щ...щ", ".щщщ."], int(cx) - 2, 2)
        fig.outline()
        over(c, fig)
    c.stamp(["Ы", "Ш"], 12, 12)                                 # their hands joined between them
    over(plinth, c)
    c = plinth
    L.shadow_on(c, None, "d", dx=2, dy=1)
    return c


def shed1():
    """The gardener's shed in one square: a small plank potting shed under a slate roof sloping to the front, the
    Lily's teal door; tidy; a soil sack by the door, open, the soil near black and a faint glimmer in it."""
    c = C(N, N)
    roof = C(N, N)
    for y in range(2, 11):
        for x in range(1, 23):
            k = "Y" if y == 2 or (x + (y // 3) * 2) % 5 == 0 else "V"
            if y % 3 == 1:
                k = "L" if y == 10 else "V"
            roof.set(x, y, k)
    for x in range(1, 23):
        roof.set(x, 10, "L")                                    # the eave's shadow
    roof.outline()
    wall = C(N, N)
    for y in range(11, 22):
        for x in range(2, 22):
            k = (x - 2) % 4
            wall.set(x, y, "L" if k == 3 else "N" if k == 0 else "M")
    for y in range(13, 22):                                     # the door, teal
        for x in range(4, 10):
            wall.set(x, y, "Й" if x not in (9,) else "И")
    wall.set(8, 17, "P")                                        # the latch
    wall.outline()
    over(c, wall)
    over(c, roof)
    sack = C(N, N)                                              # the soil sack by the door, its mouth open
    sack.stamp([".kkkkk.",
                "kUUPUUk",
                "kkUUUkL",
                "kkkkkLL",
                "kkkkkLL",
                ".kkkLL."], 13, 16)                             # its burlap rim round the dark soil
    sack.outline()
    over(c, sack)
    L.shadow_on(c, None, "d", dx=2, dy=1)
    return c


# ================================================================ Right Outside: the brazier, the crates, the cabinet
def brazier():
    """A brass brazier on three legs inside the tower, burning bright (D-476): a brass bowl, coals, a tall clear
    flame. No glow thrown on the floor round it: the line has it give no warmth."""
    c = C(N, N)
    for (x0, x1) in ((8, 5), (12, 12), (16, 19)):              # the legs, splayed
        for y in range(14, 22):
            x = round(x0 + (x1 - x0) * (y - 14) / 7)
            c.set(x, y, "Q" if x0 < 12 else "R")
    for (x, y) in ((4, 21), (5, 21), (12, 21), (19, 21), (20, 21)):
        c.set(x, y, "R")                                        # the feet
    ellipse_fill(c, 12, 12.5, 7.5, 3.6, lambda x, y, u, w: "Q" if u < -0.3 else "R" if u < 0.5 else "й")
    ellipse_fill(c, 12, 10.8, 7.5, 2.6, lambda x, y, u, w: "P" if u + w < -0.5 else "Q")    # the rim
    ellipse_fill(c, 12, 11.0, 6, 1.8, lambda x, y, u, w: "7" if (int(x) + int(y)) % 3 else "й")   # the coals
    FLAME = ["....8.....",
             "...89.....",
             "...898..8.",
             "..8998..8.",
             "..89P98.98",
             ".89PP9889.",
             ".89PSP998.",
             "889PSSP98.",
             "89PPSPP988",
             ".89PPP998."]
    c.stamp(FLAME, 7, 1)
    c.outline()
    L.shadow_on(c, None, dg.S[1], dx=2, dy=1)
    return c


def crates():
    """Crates stacked against the tower wall (D-476): two shut crates stacked, pots of paint on the top one (red,
    blue, gold with a drip down its side); beside them an open crate packed with rolled canvas standing on end."""
    c = C(N, N)

    def crate(x0, y0, x1, y1, top, cv):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if y < y0 + top:
                    k = "N" if y == y0 or x == x0 else "M"      # the lid seen from above
                else:
                    edge = x in (x0, x1) or y in (y0 + top, y1)
                    brace = (x - x0) == (y - y0 - top)
                    k = "L" if edge else "J" if brace else ("N" if x == x0 + 1 else "M")
                cv.set(x, y, k)
    low = C(N, N)
    crate(0, 12, 12, 21, 2, low)
    low.outline()
    up_ = C(N, N)
    crate(1, 4, 11, 12, 3, up_)
    up_.stamp(["WW", "zW"], 2, 2)                               # a pot of red paint
    up_.stamp(["GG", "GG"], 5, 2)                               # blue
    up_.stamp(["PP", "PP", ".P", ".P"], 8, 2)                   # gold, a drip down the crate's side
    up_.outline()
    box_ = C(N, N)                                              # the open crate, its canvases standing in it
    for (x, y0) in ((14, 5), (16, 3), (18, 6), (20, 4)):
        for y in range(y0, 14):
            box_.set(x, y, "Б")
            box_.set(x + 1, y, "Ж")
        box_.set(x + 1, y0, "Б")
    for y in range(12, 22):
        for x in range(13, 23):
            edge = x in (13, 22) or y in (12, 21)
            box_.set(x, y, "L" if edge else "N" if x == 14 else "M" if y != 16 else "L")
    box_.outline()
    over(c, box_)
    over(c, low)
    over(c, up_)
    L.shadow_on(c, None, dg.S[1], dx=2, dy=1)
    return c


VIAL_DARK = {(1, 0), (4, 1), (2, 2)}                            # which vials have gone dark: (shelf, slot)


def cabinet():
    """The treatment cabinet against the tower's north wall (D-476): a tall dark wooden cabinet, open shelves of small
    glass vials, each with a little cream label; most glow faintly (turquoise), a few have gone dark; below them a row
    of drawers, one sitting slightly ajar."""
    c = C(N, N)
    for y in range(0, 22):
        for x in range(3, 21):
            if y <= 1:
                k = "N" if y == 0 else "M"                      # the cornice
            elif x == 3:
                k = "N"                                         # the lit west side
            elif x == 20:
                k = "L"
            elif y >= 16:
                k = "M"                                         # the drawers' fronts
            elif y in (6, 11, 15):
                k = "N"                                         # the shelves' lit edges
            else:
                k = "J"                                         # the dark inside
            c.set(x, y, k)
    for shelf, y0 in enumerate((3, 8, 13)):
        for i in range(6):
            x = 5 + i * 3
            if (shelf, i) in VIAL_DARK:
                c.set(x, y0 - 1, "L")
                c.set(x, y0, "β")
                c.set(x, y0 + 1, "З")
            else:
                c.set(x, y0 - 1, "L")                           # the stopper
                c.set(x, y0, "к")                               # the glow
                c.set(x, y0 + 1, "Б")                           # the label
                c.set(x + 1, y0, "т")
                c.set(x + 1, y0 + 1, "т")
    # the drawers: two, a knob each; the east one ajar, its front a pixel proud, the dark gap above it
    for x in range(4, 20):
        c.set(x, 18, "L" if x != 11 else "L")
    for x in (11, 12):
        for y in range(16, 22):
            c.set(x, y, "L")
    c.set(7, 19, "N")
    for x in range(13, 20):
        c.set(x, 16, "J")                                       # the gap where the drawer has slid out
        c.set(x, 17, "N")
    c.set(16, 19, "N")
    for x in range(4, 20):
        c.set(x, 21, "L")
    c.outline()
    return c


# ================================================================ the temple doors' opening (two in-between frames)
OPENING = {"tmDoorAjar": 28, "tmDoorHalf": 62}                 # the leaves' swing, degrees from shut


def door_swing(deg):
    """The temple's doors partway open, between tmDoor (shut, barred) and tmDoorOpen (swung back flat against the
    jambs): the bar is gone (the key has turned), each leaf swings inward about its hinge on the outer jamb, so it
    narrows and its free edge rises a little as it recedes; the floor shows between. Same planks, bands and studs as
    the shut doors; the floor is the open doorway's own."""
    c = C(48, 48)
    a = math.radians(deg)
    w = max(5, round(23 * math.cos(a)))                         # the leaf's face, foreshortened
    rise = round(5 * math.sin(a))                               # its free edge receding (north) rises on the screen
    thick = 1 + round(2 * math.sin(a))                          # the leaf's thickness showing at its free edge
    for side in (-1, 1):
        for i in range(w + thick):
            x = i if side < 0 else 47 - i
            lift = round(rise * i / max(1, w))
            for y in range(1, 48 - lift):
                if i >= w:
                    k = "u" if side < 0 else "v"                # the free edge's end grain
                else:
                    plank = (i * 23 // max(1, w)) % 6
                    k = "v" if plank == 1 else "u" if plank in (2, 3) else "t"
                    if side > 0 and k == "t":
                        k = "u" if deg > 45 else "t"            # the east leaf turns toward the light
                    yy = y + lift
                    if yy in (8, 9, 36, 37):
                        k = "o" if yy in (8, 36) else "n"       # the iron bands, following the leaf
                    if i in (round(4 * w / 23), round(19 * w / 23)) and yy in (12, 31):
                        k = "p"                                 # studs
                c.set(x, y, k)
    c.outline()
    for x in range(48):
        c.set(x, 0, "#")
    bgs = {(cx, cy): L.tm(dg.floor(2 + cy * 2 + cx)) for cy in (0, 1) for cx in (0, 1)}
    cells = dg.cut(c, bg=lambda cx, cy: bgs[(cx, cy)])         # the open doorway's own floor, square by square
    return [cells[(0, 0)], cells[(1, 0)], cells[(0, 1)], cells[(1, 1)]]


# ================================================================ the set: tiles on their own floor, their terrain
def kit_all():
    with _quiet():
        kit, S_, cells, S_c, S_i = M.kit_all()
    return kit, S_, cells, S_c, S_i


def base_at(kit, tid, x, y):
    vs = kit[tid]["variants"]
    return vs[K.variant_index(x, y, len(vs))].copy()


# Where each piece stands: its map, its first square (x, y), its size in squares and the floor under it.
PLACES = {
    "manor": [("mnLuggage", luggage, (2, 6), (1, 1), "mnWood")],
    "courtyard": [("cyOfferingBowl", offering_bowl, (8, 8), (1, 1), "cyMarble"),
                  ("cyDial", dial, (11, 18), (1, 1), "lyLawn")],
    "left": [("lyStatue", statue1, (5, 14), (1, 1), "lyLawn"), ("lyShed", shed1, (22, 1), (1, 1), "lyLawn")],
    "right": [("twBrazier", brazier, (9, 6), (1, 1), "twFloor"), ("twCrates", crates, (14, 6), (1, 1), "twFloor"),
              ("twCabinet", cabinet, (12, 3), (1, 1), "twTower52")],
}
PLAQUE_AT = (13, 1)
CLONE = {"mnLuggage": "fence", "cyOfferingBowl": "fence", "cyDial": "fence", "lyStatue": "wall", "lyShed": "wall",
         "twBrazier": "fence", "twCrates": "fence", "twCabinet": "fence"}
NOTES = {
    "mnLuggage": "the luggage pile at the settee's west end: trunks and bags, still packed and tagged (blocked)",
    "cyOfferingBowl": "the stone offering bowl beside the spring: a few coppers, nut shells (blocked)",
    "cyDial": "the sun-and-moon dial in the garden: old stone, a gilded sun, a silver crescent (blocked)",
    "lyStatue": "the sisters' statue, one crowned with the sun, one with the moon, their faces smashed (blocked)",
    "lyShed": "the gardener's shed: slate roof, teal door, a soil sack with a faint glimmer (blocked)",
    "twBrazier": "a brass brazier in the tower, burning bright (blocked)",
    "twCrates": "crates of canvas and paint stacked against the tower wall (blocked)",
    "twCabinet": "the treatment cabinet against the tower's wall: shelves of small labelled vials (blocked)",
}


def build(kit, which):
    """The object tiles for one map: {tid: {"variants": [T], "note": str, "at": (x, y)}}; a piece bigger than a square
    is a tile a square, <tid>0, 1, ... row by row (a 2 x 2 is NW NE SW SE), each set on the floor of its own square."""
    S_ = {}
    for (tid, fn, (x, y), (w, h), floor) in PLACES[which]:
        cv = fn()
        if (w, h) == (1, 1):
            S_[tid] = {"variants": [L.onto(base_at(kit, floor, x, y), cv)], "note": NOTES[tid], "at": (x, y)}
            continue
        for i in range(w * h):
            dx, dy = i % w, i // w
            S_["%s%d" % (tid, i)] = {
                "variants": [L.onto(base_at(kit, floor, x + dx, y + dy), cv, dx * N, dy * N)],
                "note": NOTES[tid] + ", its square %d of %d (row by row)" % (i + 1, w * h), "at": (x + dx, y + dy)}
    for tid, d in S_.items():
        K.tile_json(tid, d, SOURCE)                             # the 15-colour, opacity and palette asserts
    return S_


def base_id(tid):
    return tid.rstrip("0123") if tid.rstrip("0123") in CLONE else tid


def terrain_entries(S_):
    terr, _ = K.terrain_defs()
    out = []
    for tid in S_:
        c = CLONE[base_id(tid)]
        e = {"id": tid, "tile": tid, "cloneOf": c, "kind": terr[c]["kind"]}
        if "cover" in terr[c]:
            e["cover"] = terr[c]["cover"]
        out.append(e)
    return out


def all_objects():
    kit, *_ = kit_all()
    S_all = {}
    for which in PLACES:
        S_all.update(build(kit, which))
    return S_all


def write_tiles(doors=False):
    """Every object tile as drafts/ch3/lily/objects/<id>.json, their terrain in objects/_terrain.json, and the plaque
    as objects/cyPlaque.object.json (a map object's rows and palette, one square)."""
    S_all = all_objects()
    os.makedirs(OBJ_OUT, exist_ok=True)
    for tid, d in S_all.items():
        with open(os.path.join(OBJ_OUT, tid + ".json"), "w") as f:
            json.dump(K.tile_json(tid, d, SOURCE), f, indent=1, ensure_ascii=False)
            f.write("\n")
    ents = terrain_entries(S_all)
    K.clone_check(ents)
    used = "".join(r for d in S_all.values() for v in d["variants"] for r in v.rows())
    with open(os.path.join(OBJ_OUT, "_terrain.json"), "w") as f:
        json.dump({"status": "DRAFT, proposed terrain for the Lily's sandbox objects (not in terrain.json): every "
                             "entry a copy of the Chapter 1 terrain in cloneOf (its kind and cover). "
                             "tools/art-tiles/ch3_lily_objects.py writes it",
                   "palette": {k: "#%06X" % v for k, v in K.NEW.items() if k in used}, "terrain": ents},
                  f, indent=1, ensure_ascii=False)
        f.write("\n")
    with open(os.path.join(OBJ_OUT, "cyPlaque.object.json"), "w") as f:
        json.dump(plaque_object(), f, indent=1, ensure_ascii=False)
        f.write("\n")
    door_tiles = {}
    for name, deg in (OPENING.items() if doors else ()):
        for i, t in enumerate(door_swing(deg)):
            door_tiles["%s%d" % (name, i)] = {"variants": [t], "note": "the temple doors opening, %d degrees (an "
                                                                       "in-between frame of the shut-to-open swap), "
                                                                       "square %d (NW NE SW SE)" % (deg, i)}
    for tid, d in door_tiles.items():
        with open(os.path.join(OBJ_OUT, tid + ".json"), "w") as f:
            json.dump(K.tile_json(tid, d, SOURCE), f, indent=1, ensure_ascii=False)
            f.write("\n")
    return S_all, door_tiles


def plaque_object():
    cv = plaque1()
    rows = cv.rows()
    used = sorted({ch for r in rows for ch in r if ch != "."})
    assert len(used) <= 15, used
    return {"id": "cyPlaque", "size": [cv.w, cv.h], "anchor": "bottom-centre on its square, as FieldScene draws "
                                                                  "objects", "source": SOURCE,
            "note": "the dedication plaque on the colonnade's step between two columns (D-476), one square (24 x "
                    "24), the word 'Temple' painted over in the Lily's cream",
            "palette": {k: "#%06X" % K.CPAL[k] for k in used}, "rows": rows}


def plaque_image():
    return K.obj_image(plaque1().rows())


# ================================================================ the maps with their objects
def approved(name):
    return json.load(open(os.path.join(LILY, name + ".json")))


def grid_for(which, kit_bits, door_open=False):
    kit, S_, cells, S_c, S_i = kit_bits
    solid = set()
    if which == "manor":
        g = M.grid()
    elif which == "courtyard":
        g, solid = L.cy_grid()
        solid = set(solid)
    else:
        g = L.yard_grid(L.LEFT if which == "left" else L.RIGHT, cells, door_open)
    S_o = build(kit, which)
    for tid, d in S_o.items():
        x, y = d["at"]
        g[y][x] = tid
    return g, solid, S_o


def entries(kit_bits, S_o):
    kit, S_, cells, S_c, S_i = kit_bits
    ents = M.all_entries(S_, cells, S_c, S_i)
    ents.update({e["id"]: e for e in terrain_entries(S_o)})
    return ents


def objects_on(which):
    """The interactables on one map: (id, squares, art)."""
    return [o for o in INTERACTABLES if o[1] == MAPS[which][1]]


FACING = {(0, 1): "up", (0, -1): "down", (1, 0): "left", (-1, 0): "right"}


def examine_from(squares, seen):
    """Every square next to the object a hero can stand on and reach, with the way they'd face to examine it."""
    out = []
    for (x, y) in squares:
        for (dx, dy), face in FACING.items():
            n = (x + dx, y + dy)
            if n in seen and n not in squares and (n, face) not in out:
                out.append((n, face))
    return out


def render_map(which, kit, g):
    if which == "manor":
        return M.render(kit, g)
    if which == "courtyard":
        im = L.cy_render(kit, g)
        K.place_object(im, plaque_image(), *PLAQUE_AT)
        return im
    return K.render(kit, g)


def hides_hero(name, at, im, solid_or_blocked):
    left = (at[0] * N + N // 2 - im.width // 2) // N
    right = -(-(at[0] * N + N // 2 + im.width // 2) // N) - 1
    top = ((at[1] + 1) * N - im.height) // N
    bad = [(x, y) for y in range(top, at[1] + 1) for x in range(left, right + 1) if not solid_or_blocked(x, y)]
    return "  %s's art (%dx%d) stands over squares %d-%d, %d-%d: %s" % (
        name, im.width, im.height, left, right, top, at[1],
        "every square it draws over is blocked (it can't hide the hero)" if not bad else
        "! it draws over squares a unit can stand on: " + " ".join("%d,%d" % c for c in bad))


def map_checks(which, label, g, solid, S_o, kit_bits, joins, interior=()):
    ents = entries(kit_bits, S_o)
    tg = [[("_object" if (x, y) in solid else L.cy_terrain_id(t)) for x, t in enumerate(row)]
          for y, row in enumerate(g)]
    used = []
    for row in tg:
        for t in row:
            if t not in used and t != "_object":
                used.append(t)
    extra = [ents[u] for u in used] + ([{"id": "_object", "kind": "blocked"}] if solid else [])
    terr, cost = K.terrain_defs(extra)
    a = joins[0]["arrive"]
    lines, seen = K.walk_check(tg, extra, label, start=(a["x"], a["y"]))
    stand = lambda x, y: cost["foot"][terr[tg[y][x]]["kind"]] is not None  # noqa: E731
    if interior:
        cut = [(x, y) for y in range(20) for x in range(24) if (x, y) not in seen and stand(x, y)]
        assert set(cut) <= set(interior), sorted(set(cut) - set(interior))
        lines[1] = ("  with its doors shut, the temple's inside (%d squares) is closed off until the story opens it; "
                    "every other square a unit can stand on reaches every other, on foot" % len(cut))
    for move in ("armored", "flying"):
        more, _ = K.walk_check(tg, extra, "", move=move, start=(a["x"], a["y"]))
        if interior and more[1].strip().startswith("!"):
            more[1] = "  outside the shut temple, every square reaches every other"
        lines.append("  " + more[1].strip().replace("on foot", "for %s units" % move))
    for j in joins[1:]:
        b = j["arrive"]
        n = K.steps_between(tg, extra, (a["x"], a["y"]), (b["x"], b["y"]))
        lines.append("  from %s's arrival (%d,%d) to %s's (%d,%d): %s" %
                     (joins[0]["to"], a["x"], a["y"], j["to"], b["x"], b["y"],
                      "%d squares on foot" % n if n is not None else "closed until the temple opens"))
    for j in joins:
        r = j["at"]
        cs = [(r["x"] + i, r["y"] + k) for i in range(r["w"]) for k in range(r["h"])]
        lines.append("  the join to %s (%s): %s" % (j["to"], " ".join("%d,%d" % c for c in cs),
                                                    "walkable, joined to the map" if all(c in seen for c in cs)
                                                    else "inside the temple: reached once it opens" if interior
                                                    else "! not joined"))
    for (oid, mp, squares, art, hide) in objects_on(which):
        ex = examine_from(squares, seen)
        lines.append("  %s (%s): %s; examined from %s" % (
            oid, " ".join("%d,%d" % s for s in squares),
            "blocked" if all(not stand(*s) for s in squares) else
            "open, the doorway walked through (as approved)" if oid == "lily-temple-doors" else "! standable",
            ", ".join("%d,%d facing %s" % (p[0], p[1], f) for (p, f) in ex) if ex else "! nowhere"))
        assert ex, oid
    if which == "courtyard":
        blocked = lambda x, y: not stand(x, y)  # noqa: E731
        lines.append(hides_hero("the plaque", PLAQUE_AT, plaque_image(), blocked))
    lines.append("  every object square is a copy of a Chapter 1 terrain (its kind and cover): %d new entries (%s)" %
                 (len(K.clone_check([e for e in extra if e["id"] in S_o])),
                  ", ".join("%s as %s" % (e["id"], e["cloneOf"]) for e in extra if e["id"] in S_o)))
    return lines, extra, tg, seen


# ================================================================ the pass 2 layouts
def encode(name, tg):
    """The approved layout's own characters for every terrain it had, a fresh one for each object's."""
    d = approved(name)
    inv = {v: k for k, v in d["legend"].items()}
    used = set(d["legend"]) | {ch for r in d["rows"] for ch in r}
    for row in tg:
        for t in row:
            if t not in inv:
                ch = next(c for c in L.CHARS if c not in used)
                inv[t] = ch
                used.add(ch)
    rows = ["".join(inv[t] for t in row) for row in tg]
    legend = {ch: t for t, ch in inv.items() if any(ch in r for r in rows)}
    return rows, legend


def write_pass2(which, g, extra, more):
    name, mid, _ = MAPS[which]
    d = approved(name)
    tg = [[L.cy_terrain_id(t) for t in row] for row in g]
    rows, legend = encode(name, tg)
    changed = [(x, y) for y in range(20) for x in range(24) if rows[y][x] != d["rows"][y][x]]
    obj_squares = {s for o in objects_on(which) for s in o[2]} | set(MOVED.get(which, ()))
    assert set(changed) <= obj_squares, sorted(set(changed) - obj_squares)
    out = dict(d)
    out["status"] = ("DRAFT, pass 2 proposal, not loaded by the game: the approved layout (drafts/ch3/lily/%s.json) "
                     "with the mystery sandbox's objects placed (D-475, D-476); only their squares change. "
                     "tools/art-tiles/ch3_lily_objects.py writes it" % name)
    out["legend"] = legend
    new_ids = [e for e in extra if e["id"] not in {t["id"] for t in d["newTerrain"]} and e["id"] != "_object"]
    out["newTerrain"] = d["newTerrain"] + new_ids
    nt = d["newTiles"] if isinstance(d["newTiles"], list) else [d["newTiles"]]
    out["newTiles"] = nt + ["drafts/ch3/lily/objects/"]
    out["rows"] = rows
    out.update(more)
    out["interactables"] = [{"id": o[0], "squares": [{"x": x, "y": y} for (x, y) in o[2]],
                             "examineFrom": [{"x": p[0], "y": p[1], "facing": f} for (p, f) in o[5]]}
                            for o in INTERACTABLES_FULL if o[1] == mid]
    os.makedirs(PASS2, exist_ok=True)
    path_ = os.path.join(PASS2, name + ".json")
    listy = ("rows", "newTerrain", "joins", "entities", "templeOpens", "portraitSquares", "interactables",
             "templeOpening")
    with open(path_, "w") as f:
        f.write("{\n")
        keys = list(out)
        for i, k in enumerate(keys):
            v = out[k]
            sep = "," if i < len(keys) - 1 else ""
            if k in listy and isinstance(v, list):
                f.write(' %s: [\n%s\n ]%s\n' % (json.dumps(k), ",\n".join("  " + json.dumps(x, ensure_ascii=False)
                                                                          for x in v), sep))
            else:
                f.write(' %s: %s%s\n' % (json.dumps(k), json.dumps(v, ensure_ascii=False), sep))
        f.write("}\n")
    back = json.load(open(path_))
    assert [[back["legend"][ch] for ch in r] for r in back["rows"]] == tg
    return path_, changed


# ================================================================ the twelve interactables (D-473, D-475, D-476, D-488, D-489)
# (id, map, squares, art, Sandbox 2 hiding place: whose, or None), as placed in drafts/ch3/lily/pass2/
INTERACTABLES = [
    ("lily-ledger", "lily-inside-manor", [(8, 12)], "mnDeskLedger (new): the front desk in one square, the guest "
                                                    "ledger open on it (D-489)", None),
    ("lily-luggage", "lily-inside-manor", [(2, 6)], "mnLuggage (new)", None),
    ("lily-easel", "lily-inside-manor", [(21, 2)], "mnEasel (new): a painting in progress on an easel, in the dining "
                                                   "room; replaces the portrait wall as the object (D-489)", "Morgana"),
    ("lily-plaque", "lily-courtyard", [PLAQUE_AT], "map object lily-plaque, art cyPlaque (new, 24 x 24, "
                                                   "objects/cyPlaque.object.json), on the colonnade's span square, "
                                                   "blocked already", None),
    ("lily-offering-bowl", "lily-courtyard", [(8, 8)], "cyOfferingBowl (new)", None),
    ("lily-dial", "lily-courtyard", [(11, 18)], "cyDial (new)", None),
    ("lily-statue", "lily-left-outside", [(5, 14)], "lyStatue (new)", None),
    ("lily-temple-doors", "lily-left-outside", [(7, 11), (8, 11), (7, 12), (8, 12)],
     "tmDoor0-3 shut, tmDoorOpen0-3 open (approved, wooden, D-488); tmDoorAjar0-3, tmDoorHalf0-3 in between (new)",
     None),
    ("lily-shed", "lily-left-outside", [(22, 1)], "lyShed (new)", "Greensong"),
    ("lily-brazier", "lily-right-outside", [(9, 6)], "twBrazier (new)", None),
    ("lily-crates", "lily-right-outside", [(14, 6)], "twCrates (new)", None),
    ("lily-cabinet", "lily-right-outside", [(12, 3)], "twCabinet (new)", "Azirssa"),
]
# what the placed layout has on each object's squares (checked against pass2/ before the file is written)
ON_MAP = {"lily-ledger": ["mnDeskLedger"], "lily-luggage": ["mnLuggage"], "lily-easel": ["mnEasel"],
          "lily-plaque": ["cySpanLo"], "lily-offering-bowl": ["cyOfferingBowl"], "lily-dial": ["cyDial"],
          "lily-statue": ["lyStatue"], "lily-temple-doors": ["tmDoor0", "tmDoor1", "tmDoor2", "tmDoor3"],
          "lily-shed": ["lyShed"], "lily-brazier": ["twBrazier"], "lily-crates": ["twCrates"],
          "lily-cabinet": ["twCabinet"]}
LINES = {"lily-easel": "to come: D-476's portrait-wall line describes the old art, so the easel's line is the "
                       "user's to rewrite (D-489)"}
INTERACTABLES_FULL = []       # the same, with examine-from squares (filled by examine_all)
MOVED = {}                    # no other squares change: every object is one square, nothing else moves


def placed_grids(bits):
    """Each map as drafts/ch3/lily/pass2/<map>.json has it (Inside Manor with the desk and the easel, the temple
    shut), as tile ids, with its solid squares and its object tiles; checked square for square against the file."""
    kit = bits[0]
    out = {}
    for which in MAPS:
        name = MAPS[which][0]
        g, solid, S_o = grid_for(which, bits)
        if which == "manor":
            g[DESK_AT[1]][DESK_AT[0]] = "mnDeskLedger"
            g[DESK_OLD_E[1]][DESK_OLD_E[0]] = "cyMarble"
            g[EASEL_AT[1]][EASEL_AT[0]] = "mnEasel"
            S_o = dict(S_o)
            S_o["mnDeskLedger"] = {"at": DESK_AT}
            S_o["mnEasel"] = {"at": EASEL_AT}
        p = json.load(open(os.path.join(PASS2, name + ".json")))
        dec = [[p["legend"][ch] for ch in r] for r in p["rows"]]
        assert dec == [[L.cy_terrain_id(t) for t in row] for row in g], (which, "the grid is the placed layout")
        out[which] = (g, solid, S_o, p, dec)
    return out


def examine_all():
    """Every object's examine-from squares, from the placed maps in pass2/ (the temple's doors from outside, shut)."""
    if INTERACTABLES_FULL:
        return INTERACTABLES_FULL
    bits = kit_all()
    for which, (g, solid, S_o, p, dec) in placed_grids(bits).items():
        name, mid, _ = MAPS[which]
        interior = [(x, y) for y in range(5, 11) for x in range(4, 12)] if which == "left" else ()
        with _quiet():
            lines, extra, tg, seen = map_checks(which, "", g, solid, S_o, bits, p["joins"], interior)
        for o in INTERACTABLES:
            if o[1] != mid:
                continue
            assert [dec[y][x] for (x, y) in o[2]] == ON_MAP[o[0]], (o[0], [dec[y][x] for (x, y) in o[2]])
            if o[0] == "lily-plaque":
                assert any(e["art"] == "cyPlaque" and (e["at"]["x"], e["at"]["y"]) == PLAQUE_AT
                           for e in p["entities"]), "the plaque entity"
            if o[0] == "lily-temple-doors":
                assert sorted((e["x"], e["y"]) for e in p["templeOpens"]) == sorted(o[2])
            INTERACTABLES_FULL.append(o + (examine_from(o[2], seen),))
    assert len(INTERACTABLES_FULL) == len(INTERACTABLES) == 12
    return INTERACTABLES_FULL


def write_interactables():
    full = examine_all()
    d = {"status": "DRAFT, not loaded by the game: the Lily's twelve interactable objects for the mystery sandbox "
                   "(D-473: three a map), as placed in drafts/ch3/lily/pass2/ (D-488, D-489), their squares and where "
                   "each is examined from (any open square next to it, facing it; the temple's doors from outside, "
                   "shut). Their lines are D-476's, by phase, except the easel's (still to come); the three Sandbox 2 "
                   "hiding places (D-475's stars) are marked. tools/art-tiles/ch3_lily_objects.py writes it",
         "objects": [{"id": o[0], "map": o[1], "squares": [{"x": x, "y": y} for (x, y) in o[2]], "art": o[3],
                      "examineFrom": [{"x": p[0], "y": p[1], "facing": f} for (p, f) in o[5]],
                      "hidingPlace": o[4] is not None, **({"hidingPlaceOf": o[4]} if o[4] else {}),
                      "lines": LINES.get(o[0], "D-476")} for o in full]}
    path_ = os.path.join(LILY, "interactables.json")
    with open(path_, "w") as f:
        f.write("{\n")
        f.write(' "status": %s,\n' % json.dumps(d["status"], ensure_ascii=False))
        f.write(' "objects": [\n%s\n ]\n' % ",\n".join("  " + json.dumps(o, ensure_ascii=False) for o in d["objects"]))
        f.write("}\n")
    back = json.load(open(path_))
    assert [o["id"] for o in back["objects"]] == [o[0] for o in INTERACTABLES]
    for o in back["objects"]:
        print("  %s (%s): %s; examined from %s%s" % (
            o["id"], " ".join("%d,%d" % (s["x"], s["y"]) for s in o["squares"]), o["map"],
            ", ".join("%d,%d facing %s" % (e["x"], e["y"], e["facing"]) for e in o["examineFrom"]),
            "; hiding place: " + o["hidingPlaceOf"] if o["hidingPlace"] else ""))
    return path_


# ================================================================ the review sheets
def tile_strip(kit, tids, k=4, label=None):
    """Each object at k x and 1x side by side (a 2 x 2 piece assembled), with its id under it."""
    from PIL import Image, ImageDraw
    groups = []
    sizes = {p[0]: p[3] for ps in PLACES.values() for p in ps}
    for tid in tids:
        w, h = sizes.get(tid, (1, 1))
        if (w, h) == (1, 1):
            groups.append((tid, [[tid]]))
        else:
            groups.append(("%s0-%d" % (tid, w * h - 1), [["%s%d" % (tid, r * w + q) for q in range(w)]
                                                          for r in range(h)]))
    pad = 14
    ims = []
    for name, cells in groups:
        h, w = len(cells), len(cells[0])
        im = Image.new("RGBA", (w * N, h * N))
        for cy, row in enumerate(cells):
            for cx, tid in enumerate(row):
                im.paste(K.to_image(kit[tid]["variants"][0].rows(), K.CPAL), (cx * N, cy * N))
        ims.append((name, im))
    W = sum(im.width * (k + 1) + 3 * pad for _, im in ims) + pad
    H = max(im.height for _, im in ims) * k + 40
    out = Image.new("RGBA", (W, H), K.BG + (255,))
    d = ImageDraw.Draw(out)
    x = pad
    for name, im in ims:
        out.paste(K.up(im, k), (x, 4))
        out.paste(im, (x + im.width * k + 6, 4))
        d.text((x, im.height * k + 10), name, fill=K.WHITE, font=K.font(13))
        x += im.width * (k + 1) + 3 * pad
    return out


def closeup(base, x0, y0, w, h, people, k=3, things=()):
    im = K.lineup_on(base, x0, y0, w, h, people)
    for (obj, ox, oy) in things:
        K.place_object(im, obj, ox - x0, oy - y0)
    return K.up(im, k)


def sheet_path(stem, which):
    return os.path.join(K.SNAPS, "lily-objects-%s-pass%d.png" % (stem, PASS[which]))


def map_sheet(which, kit, g, base, lines, S_o, people_crops, notes, guesses, extra_imgs=()):
    name, mid, title_name = MAPS[which]
    marks = []
    for j in approved(name)["joins"]:
        r = j["at"]
        marks.append((r["x"], r["y"], r["w"], r["h"], "", (120, 220, 255)))
    for o in examine_all():
        if o[1] != mid:
            continue
        xs, ys = [s[0] for s in o[2]], [s[1] for s in o[2]]
        new = "(new)" in o[3]
        col = (255, 120, 200) if new else (200, 200, 120)
        if o[0] == "lily-portraits":
            for (x, y) in o[2]:
                marks.append((x, y, 1, 1, "", col))
        else:
            marks.append((min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1, "", col))
        for (p, f) in o[5]:
            marks.append((p[0], p[1], 1, 1, "e", (250, 226, 130)))
        if o[4]:
            marks.append((min(xs), min(ys), 1, 1, "*", (255, 90, 90)))
    lyra = K.cast("lyra")
    first = people_crops[0]
    crop = closeup(base, *first[0], first[1], k=1, things=first[2] if len(first) > 2 else ())
    extras = [(tile_strip(kit, [p[0] for p in PLACES[which]] if which in PLACES else []),
               "The new objects, 4x and 1x (each on the floor of the square it stands on)")]
    if which == "courtyard":
        from PIL import Image
        pim = plaque_image()
        strip = Image.new("RGBA", (pim.width * 5 + 20, pim.height * 4 + 4), K.BG + (255,))
        strip.paste(K.up(pim, 4), (0, 0))
        strip.paste(pim, (pim.width * 4 + 12, 0))
        extras.append((strip, "The dedication plaque (a map object, 32 x 38), 4x and 1x"))
    for pc in people_crops[1:]:
        extras.append((closeup(base, *pc[0], pc[1], k=3, things=pc[2] if len(pc) > 2 else ()), pc[3]))
    extras += list(extra_imgs)
    key = ["Pink outline: a new object's squares. Olive outline: an object already drawn (the desk, the portraits, "
           "the temple doors). Red *: a Sandbox 2 hiding place (D-475's star). e (gold): a square it's examined from "
           "(any open square next to it, facing it). Blue outline: a join to the next map.",
           "Pass 2's legend (the approved layout's own characters; a fresh one for each object): " +
           ", ".join("%s %s" % (k, v) for k, v in encode(name, [[L.cy_terrain_id(t) for t in row]
                                                                 for row in g])[1].items())]
    path_ = sheet_path(name, which)
    title = ("Chapter 3, the Restful Lily, %s: the sandbox's objects, pass %d (DRAFT, not wired; D-475, D-476)" %
             (title_name, PASS[which]))
    sub = ["Left: the map at 2x with its objects placed (the approved layout otherwise unchanged). Right: the same "
           "with its columns and rows from 0, each object's squares and the squares it's examined from. Below: 1x; "
           "Lyra beside each object at 3x, for scale against the Lily's own art."]
    return K.map_sheet(path_, title, sub, base, 24, 20, marks, key, (crop, first[3]), notes, guesses, lines,
                       extra=extras)


# ================================================================ one map at a time
def do_map(which):
    bits = kit_all()
    kit = bits[0]
    name, mid, title_name = MAPS[which]
    d = approved(name)
    write_tiles()
    examine_all()
    g, solid, S_o = grid_for(which, bits)
    K.add(kit, S_o)
    interior = [(x, y) for y in range(5, 11) for x in range(4, 12)] if which == "left" else ()
    lab = {"left": "Left Outside, the temple shut"}.get(which, title_name)
    lines, extra, tg, seen = map_checks(which, lab, g, solid, S_o, bits, d["joins"], interior)
    more = {}
    if which == "left":
        o, _, _ = grid_for(which, bits, True)
        lines2, extra2, tg2, seen2 = map_checks(which, "Left Outside, the temple open", o, solid, S_o, bits,
                                                 d["joins"])
        lines += lines2
        assert [e["id"] for e in extra2 if e["id"] not in {x["id"] for x in extra}] == \
            [e["id"] for e in extra2 if e["id"].startswith("tmDoorOpen")]
        more["templeOpens"] = d["templeOpens"]
        more["templeOpening"] = [{"x": x, "y": y, "frames": ["tmDoorAjar%d" % i, "tmDoorHalf%d" % i],
                                  "then": "tmDoorOpen%d" % i}
                                 for i, (x, y) in enumerate(((7, 11), (8, 11), (7, 12), (8, 12)))]
    if which == "courtyard":
        ents = list(d["entities"])
        ents.append({"id": "lily-plaque", "kind": "object", "art": "lily-plaque", "at": {"x": PLAQUE_AT[0],
                                                                                         "y": PLAQUE_AT[1]},
                     "source": "tools/art-tiles/ch3_lily_objects.py: drafts/ch3/lily/objects/lily-plaque.object.json "
                               "(D-476); it stands over the colonnade's own blocked squares, no footprint of its own"})
        more["entities"] = ents
    path_, changed = write_pass2(which, g, extra, more)
    lines.append("  pass 2 changes the approved rows at %d squares, all of them the objects': %s" %
                 (len(changed), " ".join("%d,%d" % c for c in changed)))
    print("\n".join(lines))
    print("wrote", path_)
    base = render_map(which, kit, g)
    return bits, kit, g, base, lines, S_o


def do_manor():
    bits, kit, g, base, lines, S_o = do_map("manor")
    lyra, sol = K.cast("lyra"), K.cast("solara")
    crops = [((0, 0, 9, 8), [(lyra["right_a"], 2, 6), (sol["up_a"], 5, 3)], (),
              "The sitting room, 3x: the settee moved a row north, the luggage behind it (Lyra examining it from 2,6), "
              "the portrait wall, its crooked frame at 4,1 (Solara)"),
             ((6, 9, 6, 5), [(lyra["up_a"], 2, 4)], (),
              "The front desk (the ledger), already drawn: Lyra south of it, 3x")]
    from PIL import Image
    wall = Image.new("RGBA", (5 * N, N))
    for i, x in enumerate(range(2, 7)):
        wall.paste(K.to_image(K.compose(kit, g, x, 1).rows(), K.CPAL), (i * N, 0))
    old = Image.new("RGBA", (5 * N, N))
    with _quiet():
        S_i = M.build_indoor()
    for i, tid in enumerate(("mnPortrait0", "mnFace", "mnPortrait1", "mnFace", "mnPortrait2")):
        old.paste(K.to_image(S_i[tid]["variants"][0].rows(), K.CPAL), (i * N, 0))
    pair = Image.new("RGBA", (5 * N * 6 + 40, N * 6 + N + 30), K.BG + (255,))
    pair.paste(K.up(wall, 6), (0, 0))
    pair.paste(wall, (0, N * 6 + 8))
    pair.paste(old, (5 * N + 20, N * 6 + 8))
    notes = [
        "Pass 2 (sent back: the user's locked lines decide). The settee moves a row north to 3-5,5, onto the rug's "
        "south row (the rug now ends at row 4 with its own border; the settee faces the tea table across it, the "
        "armchairs either side), and the luggage pile is behind it at 3-5,6, between its back and the south wall: "
        "'tucked behind the settee'. The approved sofa tiles are reused unchanged.",
        "The luggage pile (mnLuggage0-2, 3 x 1): west to east, a red steamer trunk on end (slats, brass corners and "
        "lock), a flat trunk with a cream valise on it, two suitcases stacked (teal under cream) with a striped "
        "hatbox on top, and a teal carpet bag; white tags on strings off three handles. Blocked (copies of fence); "
        "examined from 2,6 or 6,6, either end (the settee and the wall close its long sides).",
        "The portrait wall: mnPortrait0-2 redrawn (the same ids, so the wall top's and the wood's edges that name "
        "them still hold) as small gilt frames in two even rows, four to a square, across 2-6,1: thirty-nine portraits, "
        "each a dark ground (Morgana's teal, red and green) and a pale bust. 3,1 and 5,1 change from plain wall to "
        "the gallery (mnPortrait0 and mnPortrait2 each hang twice; two variants each, so no two squares match). One "
        "frame in the middle square (4,1) hangs crooked, turned about 30 degrees on its nail, alone in a gap two frames tall where it has slipped: the only thing out of line "
        "on the wall. The strip above: the new wall at 6x and 1x, then the approved wall at 1x for comparison.",
        "The redrawn portraits are written as drafts/ch3/lily/objects/mnPortrait0-2.json (to replace indoor/'s when "
        "approved: ch3_manor.py's portrait() is not edited, so its own run still makes the pass 1 three).",
    ]
    guesses = [
        "Thirty-nine frames, all one size in even rows, so the crooked one reads at 1x; a salon-style wall of mixed sizes "
        "would look richer but would hide it.",
        "The crooked frame in the top row of the middle square, tilted clockwise; the busts too small to show smiles.",
        "The rug giving up its south row to the settee rather than the settee standing on the rug (on the rug it "
        "would need new sofa tiles, and the rug's border rule would draw a seam under the tea table).",
    ]
    print("wrote", map_sheet("manor", kit, g, base, lines, S_o, crops, notes, guesses,
                             extra_imgs=[(pair, "The portrait wall, 2-6,1: 6x, then 1x, beside the approved wall (1x)")]))


def do_courtyard():
    bits, kit, g, base, lines, S_o = do_map("courtyard")
    lyra, syl = K.cast("lyra"), K.cast("sylvarie")
    crops = [((5, 0, 13, 10), [(lyra["up_a"], 8, 2), (syl["left_a"], 5, 8)], (),
              "Lyra below the plaque (13,1), Sylvarie by the offering bowl (8,8), 3x"),
             ((6, 10, 12, 10), [(lyra["down_a"], 4, 7)], (),
              "Lyra beside the sun-and-moon dial (11,18), south of Ambrosia, 3x")]
    notes = [
        "The Courtyard's three objects (D-475, D-476), all new: the dedication plaque on the colonnade, the offering "
        "bowl beside the spring, the sun-and-moon dial in the garden.",
        "The plaque: a white marble tablet set into the colonnade between the columns at 12 and 14, under the beam, "
        "on the colonnade's step: a moulded frame, three lines of carved lettering (too small to read, as the line "
        "allows), a carved lily under them, and the second word of the first line ('Temple') daubed over in the "
        "Lily's own cream paint, brush marks past the word's ends and a drip: painted, not chiselled. A map object "
        "(32 x 38, drafts/ch3/lily/objects/lily-plaque.object.json), listed with the map's entities; it stands over "
        "the colonnade's own squares (blocked already), so the map's terrain doesn't change at 13,1.",
        "The offering bowl (8,8): grey stone, older and darker than the marble, on a short pedestal at the spring's "
        "edge beside the steps down; a few copper coins and nut shells in it, one more shell on the marble.",
        "The dial (11,18): an old pale stone pedestal (the temple's stone), the dial plate carved with a gilded sun "
        "(west) and a silver crescent (east), hour marks, a bronze gnomon and its shadow. On the lawn at the "
        "garden's south end, on the axis through Ambrosia, in full sun.",
        "Both tiles blocked (copies of fence); colours per tile: at most 14. The plaque is 13 colours.",
    ]
    guesses = [
        "The plaque as a tablet set between two columns rather than letters cut into the beam itself: at this size "
        "letters on the beam would be a few pixels high and the paint over one word would vanish.",
        "The dial at 11,18: the open lawn south of Ambrosia, in sun (the shade lawn round him would make a sundial "
        "odd). Other places if this crowds Cheeks or the lawn before Ambrosia: 7,17 or 15,17 on the lawn between the "
        "beds, or inside a hedged parterre (3,14 or 20,14).",
        "The bowl's stone grey and plain (it predates the white marble); the 'trinkets' of the line's past are gone, "
        "so only coppers and shells show.",
    ]
    print("wrote", map_sheet("courtyard", kit, g, base, lines, S_o, crops, notes, guesses))


def do_left():
    bits, kit, g, base, lines, S_o = do_map("left")
    lyra, syl = K.cast("lyra"), K.cast("sylvarie")
    crops = [((1, 9, 11, 8), [(lyra["up_a"], 3, 6), (syl["left_a"], 5, 4)], (),
              "Lyra below the statue (4-5,13-14), Sylvarie beside it; the temple doors (7-8,11-12) beyond, 3x"),
             ((16, 0, 8, 6), [(lyra["up_a"], 5, 3)], (),
              "Lyra at the gardener's shed (21-22,1-2), 3x")]
    notes = [
        "The temple yard's three objects (D-475, D-476): the sisters' statue (new), the sealed temple doors "
        "(tmDoor0-3, drawn; their opening is its own sheet) and the gardener's shed (new; Greensong's Sandbox 2 "
        "hiding place).",
        "The statue (4-5,13-14, 2 x 2): two robed, veiled women side by side on one plinth, their inner hands "
        "joined; the elder crowned with the sun (a ring of rays, a trace of old gilt), the younger with a crescent "
        "moon (a trace of silver). Their faces smashed away to raw dark hollows; weathered: streaks down the robes and "
        "plinth, a crack, lichen at its foot. The temple's own pale stone. On the lawn before the temple's west "
        "facade, facing the path.",
        "The shed (21-22,1-2, 2 x 2): planks under a slate pent roof sloping to the front, its door the Lily's teal, "
        "a window; tidy (the line's word): a neat stack of clay pots by the door, three soil sacks under the window, "
        "one open, its soil near black with a faint glimmer. In the yard's north-east corner between the topiary and "
        "the hedge.",
        "Both blocked (copies of wall, as the temple's walls are); colours per tile: at most 15.",
    ]
    guesses = [
        "The sisters standing, hands joined, their crowns as the line has them (sun and moon), no other emblems; "
        "which sister is which (sun west, moon east) is a guess, as is the gilt and silver left on the crowns.",
        "The statue faces south, toward the path and the Courtyard, rather than the temple doors.",
        "The shed's roof slate rather than the Lily's cream and teal: it reads as the gardener's, not the manor's.",
        "The temple doors' art (approved) shows wooden doors, iron bands and an iron bar; D-476's line has 'heavy "
        "stone doors, sealed with a lock shaped like a sun and moon', claw marks round the keyhole and an acorn on "
        "the step. Not redrawn here; see the doors sheet.",
    ]
    o_bits = grid_for("left", bits, True)
    K.add(kit, o_bits[2])
    opened = K.render(kit, o_bits[0])
    print("wrote", map_sheet("left", kit, g, base, lines, S_o, crops, notes, guesses,
                             extra_imgs=[(opened, "1x, the temple open (as approved; its swing is on the doors sheet)")]))


def do_right():
    bits, kit, g, base, lines, S_o = do_map("right")
    lyra, syl = K.cast("lyra"), K.cast("sylvarie")
    crops = [((7, 1, 10, 10), [(lyra["up_a"], 5, 3), (syl["right_a"], 3, 3)], (),
              "Inside the tower: the cabinet (12,3) with Lyra below it, the brazier (9,6) and the crates (14,6), "
              "Sylvarie between, 3x")]
    notes = [
        "The tower's three objects (D-475, D-476), all new, inside the open tower (D-418): the brazier, the supply "
        "crates and the treatment cabinet (Azirssa's Sandbox 2 hiding place).",
        "The cabinet (12,3): against the north wall's inner face, facing the door; a tall dark wooden cabinet, open "
        "shelves of small glass vials with cream labels, most glowing faintly turquoise, three gone dark; two drawers "
        "below, the east one sitting a pixel proud (ajar).",
        "The brazier (9,6): brass, three splayed legs, a bowl of coals and a tall bright flame. No glow on the floor "
        "round it (it gives no warmth). Against the west wall of the ring.",
        "The crates (14,6): two shut crates stacked, pots of red, blue and gold paint on the top one (the gold drips "
        "down its side), an open crate beside them with rolled canvas standing in it. Against the east wall.",
        "All three blocked (copies of fence); colours per tile: at most 15. The tower's ring still joins up round "
        "the stair (checks above).",
    ]
    guesses = [
        "The flame an ordinary warm fire: the line's strangeness is that it gives no warmth, so it should look "
        "normal (a cold silver flame like the dungeon's braziers would give it away; that's the other option).",
        "The cabinet open-fronted (no glass doors), so the vials and their glow read at 1x; which vials have gone "
        "dark is arbitrary.",
        "The crates on the ring's east side and the brazier on its west: the tower's inside is small, so each stands "
        "against the wall where it leaves the ring open.",
    ]
    print("wrote", map_sheet("right", kit, g, base, lines, S_o, crops, notes, guesses))



# ================================================================ the temple doors' opening, the stairs, the Gothic note
def route(tg, extra, a, b):
    """A shortest way on foot from a to b (4-way), as a list of squares."""
    from collections import deque
    terr, cost = K.terrain_defs(extra)
    H, W = len(tg), len(tg[0])
    prev = {a: None}
    q = deque([a])
    while q:
        x, y = q.popleft()
        if (x, y) == b:
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in prev and \
                    cost["foot"][terr[tg[n[1]][n[0]]]["kind"]] is not None:
                prev[n] = (x, y)
                q.append(n)
    if b not in prev:
        return None
    out, c = [], b
    while c:
        out.append(c)
        c = prev[c]
    return out[::-1]


DOOR_SQ = [(7, 11), (8, 11), (7, 12), (8, 12)]                 # the temple's doorway on Left Outside, NW NE SW SE
STAIRS = [(4, 5), (5, 5), (4, 6), (5, 6)]                      # tmStairs0-3, the stair down (the north pair the join)
WALL_BOX = (3, 9, 10, 5)                                       # the temple's front wall round the doors: x, y, w, h


def door_frames():
    """The two in-between frames as tiles: tmDoorAjar0-3, tmDoorHalf0-3 (each 2 x 2, NW NE SW SE)."""
    out = {}
    for name, deg in OPENING.items():
        for i, t in enumerate(door_swing(deg)):
            out["%s%d" % (name, i)] = {"variants": [t], "note": "the temple doors opening, %d degrees (an in-between "
                                                                "frame of the shut-to-open swap), square %d (NW NE SW "
                                                                "SE)" % (deg, i)}
    return out


def do_doors():
    """The temple doors' opening: the approved shut doors, the two in-between frames, the approved open doorway, in
    the temple's wall at 3x and 1x, the opening as a GIF, and the stairs check from the open doors. Writes only the
    in-between frames' tiles (and only if their drawing changed), the GIF and the sheet: no other tile, no layout."""
    from PIL import Image, ImageDraw
    bits = kit_all()
    kit = bits[0]
    shut, solid, S_o = grid_for("left", bits)
    opened, _, _ = grid_for("left", bits, True)
    K.add(kit, S_o)
    # the maps are the approved placement (pass2/left-outside.json), shut, and open as its templeOpens has it
    placed = json.load(open(os.path.join(PASS2, "left-outside.json")))
    dec = [[placed["legend"][ch] for ch in r] for r in placed["rows"]]
    assert dec == [[L.cy_terrain_id(t) for t in row] for row in shut], "the shut map is the placed layout"
    swaps = {(e["x"], e["y"]): e["terrain"] for e in placed["templeOpens"]}
    opens = {(x, y): L.cy_terrain_id(opened[y][x]) for y in range(20) for x in range(24) if opened[y][x] != shut[y][x]}
    assert opens == swaps, (opens, swaps)
    assert sorted(opens) == sorted(DOOR_SQ)
    # the in-between frames: written only if the drawing differs from the files already there
    frames = door_frames()
    rewritten = []
    for tid, d in frames.items():
        p = os.path.join(OBJ_OUT, tid + ".json")
        text = json.dumps(K.tile_json(tid, d, SOURCE), indent=1, ensure_ascii=False) + "\n"
        if not os.path.exists(p) or open(p).read() != text:
            with open(p, "w") as f:
                f.write(text)
            rewritten.append(tid)
    K.add(kit, frames)
    seq = [("shut", "tmDoor0-3 (approved)", shut)]
    for name, deg in OPENING.items():
        g = [row[:] for row in opened]
        for i, (x, y) in enumerate(DOOR_SQ):
            g[y][x] = "%s%d" % (name, i)
        seq.append(({"tmDoorAjar": "ajar", "tmDoorHalf": "half open"}[name], "%s0-3 (new), %d degrees" % (name, deg),
                    g))
    seq.append(("open", "tmDoorOpen0-3 (approved)", opened))
    renders = [K.render(kit, g) for (_, _, g) in seq]
    bx, by, bw, bh = WALL_BOX
    walls = [r.crop((bx * N, by * N, (bx + bw) * N, (by + bh) * N)) for r in renders]
    # the GIF: the wall and the path in front, Lyra on the path facing the doors, for scale
    lyra = K.cast("lyra")
    gif = []
    for r in renders:
        im = r.crop((bx * N, by * N, (bx + bw) * N, (by + bh + 1) * N))
        K.place_object(im, lyra["up_a"], 7 - bx, 13 - by)
        gif.append(K.up(im, 3).convert("RGB"))
    gpath = os.path.join(K.SNAPS, "lily-temple-doors-opening-pass%d.gif" % PASS["doors"])
    gif[0].save(gpath, save_all=True, append_images=gif[1:], duration=[900, 160, 160, 1400], loop=0)
    # the stairs check, from the open doors
    d = approved("left-outside")
    interior = [(x, y) for y in range(5, 11) for x in range(4, 12)]
    with _quiet():
        lines_o, extra, tg, seen = map_checks("left", "Left Outside, the temple open", opened, set(), S_o, bits,
                                              d["joins"])
        _, extra_s, tg_s, seen_s = map_checks("left", "", shut, set(), S_o, bits, d["joins"], interior)
    terr, cost = K.terrain_defs(extra)
    checks = [lines_o[0], lines_o[1],
              "The stair (tmStairs0-3 at 4-5,5-6) with the doors open:"]
    for (x, y) in STAIRS:
        t = tg[y][x]
        checks.append("  %d,%d %s: %s (as %s), %s" % (x, y, t, terr[t]["kind"], terr[t].get("cloneOf", t),
                                                     "reached on foot" if (x, y) in seen else "! not reached"))
    for (x, y) in DOOR_SQ:
        t = tg[y][x]
        checks.append("  the doorway's %d,%d %s: %s, %s" % (x, y, t, terr[t]["kind"],
                                                            "reached on foot" if (x, y) in seen else "! not reached"))
    for door in ((7, 12), (8, 12)):
        for st in ((4, 6), (4, 5), (5, 5)):
            n = K.steps_between(tg, extra, door, st)
            checks.append("  from the doorway %d,%d to the stair %d,%d: %s" % (
                door + st + ("%d squares on foot" % n if n is not None else "! no way",)))
    for move in ("armored", "flying"):
        n = K.steps_between(tg, extra, (7, 13), (4, 6), move=move)
        checks.append("  from the path (7,13) to the stair's arrival square (4,6), %s: %s" % (
            move, "%d squares" % n if n is not None else "! no way"))
    way = route(tg, extra, (7, 13), (4, 6))
    assert way, "no way from the doors to the stair"
    checks.append("  one shortest way, from the path in front of the doors (7,13) to the stair's arrival square "
                  "(4,6), %d squares: %s" % (len(way) - 1, " ".join("%d,%d" % c for c in way)))
    dj = next(j for j in d["joins"] if j["to"] == "dungeon-room1")
    r_ = dj["at"]
    cs = [(r_["x"] + i, r_["y"] + k) for i in range(r_["w"]) for k in range(r_["h"])]
    checks.append("  the join to dungeon-room1 (%s, arrival %d,%d facing %s): %s" % (
        " ".join("%d,%d" % c for c in cs), dj["arrive"]["x"], dj["arrive"]["y"], dj["arrive"]["facing"],
        "walkable, reached from the yard through the doors" if all(c in seen for c in cs) else "! not reached"))
    checks.append("  with the doors shut: the stair is %s" % (
        "closed off (none of its squares reached from outside), as approved" if all(s_ not in seen_s for s_ in STAIRS)
        else "! reachable"))
    checks.append("  the map: the open grid differs from the shut one at the doorway's four squares only, exactly "
                  "the placed layout's templeOpens (%s)" % ", ".join("%d,%d %s" % (x, y, swaps[(x, y)])
                                                                    for (x, y) in DOOR_SQ))
    checks.append("  the in-between frames: %s" % ("redrawn and rewritten: " + ", ".join(rewritten) if rewritten else
                                                    "the files already in drafts/ch3/lily/objects/ (unchanged)"))
    print("\n".join(checks))
    # the sheet
    W = 2040
    pad = 20
    c = Image.new("RGBA", (W, 8000), K.BG + (255,))
    dr = ImageDraw.Draw(c)
    dr.text((pad, 10), "Chapter 3, the Restful Lily: the temple doors opening (DRAFT, pass %d, not wired)" %
            PASS["doors"], fill=K.WHITE, font=K.font(18))
    y = K.text_block(dr, pad, 40, [
        "The approved wooden doors (two squares wide, 7-8,11-12 on Left Outside), shut, then two new in-between frames "
        "(tmDoorAjar0-3, tmDoorHalf0-3), then the approved open doorway; each in the temple's wall at 3x and 1x "
        "(Left Outside 3-12, 9-13: the wall's top, its face, the path in front). The opening as a GIF, with Lyra on "
        "the path for scale: " + os.path.relpath(gpath, K.ROOT)], W - 2 * pad) + 12
    x = pad
    col_w = 720 + 20 + 240 + 40
    for i, ((label, cap, _), wim) in enumerate(zip(seq, walls)):
        if i and i % 2 == 0:
            x = pad
            y += 3 * wim.height + 56
        dr.text((x, y), "%d. %s" % (i + 1, label), fill=K.GOLD, font=K.font(15))
        c.paste(K.up(wim, 3), (x, y + 22))
        c.paste(wim, (x + 3 * wim.width + 20, y + 22))
        dr.text((x + 3 * wim.width + 20, y + 22 + wim.height + 6), "1x", fill=K.GREY, font=K.font(12))
        K.text_block(dr, x, y + 22 + 3 * wim.height + 6, [cap], 3 * wim.width, size=12, fill=K.WHITE)
        x += col_w
    y += 3 * walls[0].height + 70
    # the doorway alone, closer: each frame's 2 x 2 at 5x, as they'd play
    dr.text((pad, y), "The doorway alone at 5x, frame by frame (its four squares as each frame composes them)",
            fill=K.GOLD, font=K.font(15))
    y += 24
    x = pad
    for (label, cap, g) in seq:
        im = Image.new("RGBA", (2 * N, 2 * N))
        for (sx, sy) in DOOR_SQ:
            im.paste(K.to_image(K.compose(kit, g, sx, sy).rows(), K.CPAL), ((sx - 7) * N, (sy - 11) * N))
        c.paste(K.up(im, 5), (x, y))
        dr.text((x, y + 5 * 2 * N + 4), label, fill=K.WHITE, font=K.font(12))
        x += 5 * 2 * N + 30
    y += 5 * 2 * N + 30
    # the stairs check
    base = renders[-1].copy()
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for (a_, b_) in zip(way, way[1:]):
        od.line((a_[0] * N + 12, a_[1] * N + 12, b_[0] * N + 12, b_[1] * N + 12), fill=(250, 226, 130, 255), width=3)
    for (sx, sy) in STAIRS:
        od.rectangle((sx * N + 1, sy * N + 1, sx * N + N - 2, sy * N + N - 2), outline=(120, 220, 255, 255))
    for (sx, sy) in DOOR_SQ:
        od.rectangle((sx * N, sy * N, sx * N + N - 1, sy * N + N - 1), outline=(255, 90, 200, 255))
    base.alpha_composite(ov)
    big = K.up(base.crop((2 * N, 2 * N, 14 * N, 15 * N)), 3)
    dr.text((pad, y), "The stairs check from the open doors, 3x (Left Outside 2-13, 2-14): pink the doorway, blue the "
                      "stair (tmStairs0-3), gold a shortest way on foot from the path to the stair's arrival square",
            fill=K.GOLD, font=K.font(15))
    y += 24
    c.paste(big, (pad, y))
    yy = K.text_block(dr, pad + big.width + 30, y, checks, W - big.width - 2 * pad - 30, size=13,
                      fill=(170, 220, 170, 255), head="Checks")
    y = max(y + big.height, yy) + 24
    notes = [
        "The doors are the approved ones, unchanged: shut (tmDoor0-3: two wooden leaves, iron bands and studs, the "
        "bar and its lock across) and open (tmDoorOpen0-3: the leaves back flat against the jambs, the temple's floor "
        "running through).",
        "The two new frames: the bar is gone (the lock has turned) and each leaf swings inward about its hinge on the "
        "outer jamb, so it narrows as it turns and its free edge rises a little as it recedes; the temple's floor shows "
        "through the widening gap (the open doorway's own floor, square for square). The same planks, iron bands and "
        "studs as the shut doors. 28 and 62 degrees, so the four frames step about evenly from shut to open.",
        "In play the in-between frames are pictures only: the four squares stay blocked while they play, then the "
        "placed layout's templeOpens swaps them to tmDoorOpen0-3 (as approved); nothing else on the map changes. The "
        "GIF plays them at 160 ms each and holds the ends longer, for looking; the game's timing is the engine's.",
    ]
    guesses = [
        "The leaves open inward, into the temple, since the approved open tiles show them back against the jambs' "
        "inner faces.",
        "Two in-between frames, not one: with one the swing jumps from a whole door to a narrow edge.",
        "The bar is already off in both in-between frames (it lifts with the lock before the leaves move).",
        "Each free edge shows a sliver of the leaf's thickness (end grain): lighter on the east leaf, whose edge faces "
        "the upper-left light, darker on the west leaf; past halfway the east leaf's face lightens too, as it turns "
        "toward the light.",
    ]
    y = K.text_block(dr, pad, y, notes, W - 2 * pad, head="Notes") + 10
    y = K.text_block(dr, pad, y, guesses, W - 2 * pad, head="Art guesses for the user to confirm", fill=K.GOLD)
    c = c.crop((0, 0, W, y + pad))
    path_ = os.path.join(K.SNAPS, "lily-temple-doors-opening-pass%d.png" % PASS["doors"])
    c.save(path_)
    print("wrote", gpath)
    print("wrote", path_)
    return path_, gpath, rewritten


# ================================================================ the Gothic note (D-472): a note only, nothing redrawn
ARRIVAL = "Pointed arches, tall spires and glittering windows. A Gothic manor stands proudly at the edge of the wood."


def do_gothic():
    """Does the Lily read Gothic, as D-472's arrival line has it? The road's icon (crLily*, ch3_coast.py) and the
    manor's walls as approved and placed, with what reads Gothic, what doesn't and the suggested fixes. Reads only:
    renders the approved pictures, writes the sheet and nothing else."""
    from PIL import Image, ImageDraw
    with _quiet():
        import ch3_coast as CO
        kit_c, _ = CO.kit_all()
        road = CO.road_grid()
    d = json.load(open(os.path.join(K.DRAFTS, "coast", "coast-road.json")))
    assert [[d["legend"][ch] for ch in r] for r in d["rows"]] == [[CO.map_terrain_of(t) for t in row] for row in road]
    road_im = K.render(kit_c, road)
    icon = road_im.crop((8 * N, 40 * N, 11 * N, 42 * N))
    road_ctx = road_im.crop((4 * N, 36 * N, 16 * N, 45 * N))
    bits = kit_all()
    kit = bits[0]
    pg = placed_grids(bits)
    ims = {}
    for which, (g, solid, S_o, p, dec) in pg.items():
        K.add(kit, {k: v for k, v in S_o.items() if "variants" in v})
        for tid in [k for k, v in S_o.items() if "variants" not in v]:
            j = json.load(open(os.path.join(OBJ_OUT, tid + ".json")))
            K.add(kit, {tid: {"variants": [T.of(j["variants"][0])]}})
        ims[which] = render_map(which, kit, g)
    front = ims["manor"].crop((0, 15 * N, 24 * N, 20 * N))
    north = ims["manor"].crop((0, 0, 24 * N, 3 * N))
    colonnade = ims["courtyard"].crop((0, 0, 24 * N, 3 * N))
    temple = ims["left"].crop((3 * N, 10 * N, 13 * N, 13 * N))
    pics = [
        ("1. The road's Lily (crLily NW N NE / SW S SE, coast road 8-10,40-41), at 6x and 1x: the picture the party "
         "walks onto from the road", [K.up(icon, 6), icon]),
        ("2. The same on the coast road, 2x (4-15, 36-44)", [K.up(road_ctx, 2)]),
        ("3. Inside Manor's front, 2x (rows 15-19: mnTop, mnFaceOut, mnWindowOut, mnDoorW/E, the garden, the iron gate "
         "lyArchTopW/E, lyArchW/E): where the road arrives (11,18, facing up)", [K.up(front, 2)]),
        ("4. Inside Manor's north wall, 2x (rows 0-2: mnFace, mnWindow, the wall paintings)", [K.up(north, 2)]),
        ("5. The Courtyard's colonnade, 2x (rows 0-2: cyColHi/Lo, cySpanHi/Lo)", [K.up(colonnade, 2)]),
        ("6. The temple's front on Left Outside, 2x (3-12, 10-12: tmWindowHi/Lo, the mirrors, the doors)",
         [K.up(temple, 2)]),
    ]
    reads = [
        "The temple's windows (tmWindowHi/Lo, picture 6): tall and pointed (lancets), shattered, with flecks of pale "
        "broken glass, the only glitter on the Lily. The only pointed arches on any of the Lily's maps, and they're "
        "the temple's, not the manor's.",
        "The temple's old ashlar and the tower's dark stone: heavy and a little ominous. On the road's icon the tower "
        "is the dark obelisk behind the manor (picture 1), the one tall pointed shape, the nearest thing to a spire.",
    ]
    reads_not = [
        "The road's icon (picture 1), which is what the line describes: the manor is a one-storey cream house under a "
        "low hipped slate roof, with a row of square teal-shuttered windows (no glass showing) and a flat-topped door. "
        "It reads as a Georgian or Regency villa. The manor has no pointed arch and no spire, and no window glints. The temple "
        "behind it is drawn classical (a pediment on columns), unlike the temple on Left Outside, whose windows are "
        "pointed.",
        "Inside Manor's front (picture 3, mnFaceOut, mnWindowOut, mnDoorW/E): cream stucco, small square sash windows "
        "with shutters and window boxes (the glass a soft sky reflection), a square doorway. The maps are roofless (D-419), so there's no roofline for a spire; on "
        "the maps the walls have to carry Gothic on their own.",
        "Inside Manor's inner walls (picture 4, mnFace, mnWindow): striped cream wallpaper over a teal dado, tall "
        "flat-topped windows with curtains (a view of sky and garden). Polished and genteel.",
        "The garden gate (picture 3, lyArchTopW/E): a round iron arch with scrolls and a finial.",
        "The Courtyard's colonnade (picture 5): classical columns.",
        "The manor's windows don't glitter: the icon's show no glass, and the maps' panes have a soft sky "
        "reflection, not a sparkle.",
    ]
    fixes = [
        "The road's icon first (crLily*, three squares by two), since it's the picture the line describes: a steep "
        "roof with two or three steep gables, each topped with a finial; a slim spire on the middle gable or a corner "
        "turret with a pointed roof; tall lancet windows with one or two pale glint pixels each; the door under a "
        "pointed arch. Keep the cream walls, teal trim and slate, so it's still the pale, polished Lily. Optionally, "
        "draw the temple behind it as a ruined Gothic chapel (a broken pointed gable, a lancet) to match the temple on "
        "Left Outside.",
        "Inside Manor's front face (mnWindowOut, mnFaceOut, mnDoorW/E): lancet windows instead of the square ones (a "
        "tall pointed window fits a one-square face), a glint on the glass, slim buttresses between them, and a "
        "pointed arch over the front door. The window boxes can stay.",
        "The inner windows (mnWindow on the north walls): pointed tops to match, the same view and curtains, and a "
        "glint.",
        "The garden gate (lyArchTopW/E): a pointed iron arch instead of the round one, with the same scrolls.",
        "Glitter: a one- or two-pixel bright glint on the manor's panes, over the sky reflection they already have; on "
        "the road's icon, glass showing in the windows with a glint, and optionally a two-frame twinkle (the coast "
        "road already animates its tiles).",
        "The colonnade: it carries the temple's dedication plaque, so it can stay classical as the temple's; or it "
        "gets pointed arches between the columns. The user's call.",
    ]
    guesses = [
        "I read 'a Gothic manor' as Gothic in its shapes (pointed arches, spires, tall glittering windows) while "
        "keeping the Lily's pale cream and teal: a pale Gothic, not a dark one, so the place still looks welcoming.",
        "The two pictures around the line: the road's icon (the line plays as the party walks onto the Lily from the "
        "coast road, D-472) and Inside Manor's front, where that join arrives (11,18, facing up at the front).",
        "Spires go on the icon only: the maps stay roofless (D-419), so on the maps Gothic reads through windows, "
        "doors and buttresses.",
    ]
    W = 1640
    pad = 20
    c = Image.new("RGBA", (W, 9000), K.BG + (255,))
    dr = ImageDraw.Draw(c)
    dr.text((pad, 10), "Chapter 3, the Restful Lily: the Gothic note (a note only: nothing redrawn, nothing changed)",
            fill=K.WHITE, font=K.font(18))
    y = K.text_block(dr, pad, 40, ["The arrival line (D-472): \"%s\"" % ARRIVAL,
                                   "The pictures are the approved art as it stands: the coast road as "
                                   "drafts/ch3/coast/coast-road.json has it, and the Lily's maps as placed in "
                                   "drafts/ch3/lily/pass2/ (both checked square for square)."], W - 2 * pad,
                     fill=K.WHITE) + 14
    for (cap, row) in pics:
        y = K.text_block(dr, pad, y, [cap], W - 2 * pad, size=13, fill=K.GOLD) + 4
        x = pad
        for im in row:
            c.paste(im, (x, y))
            x += im.width + 16
        y += max(im.height for im in row) + 18
    y = K.text_block(dr, pad, y, reads, W - 2 * pad, head="What reads Gothic", fill=(170, 220, 170, 255)) + 10
    y = K.text_block(dr, pad, y, reads_not, W - 2 * pad, head="What doesn't", fill=(240, 170, 170, 255)) + 10
    y = K.text_block(dr, pad, y, ["%d. %s" % (i + 1, f) for i, f in enumerate(fixes)], W - 2 * pad,
                     head="Suggested fixes, most payoff first (none drawn)", fill=K.WHITE) + 10
    y = K.text_block(dr, pad, y, guesses, W - 2 * pad, head="Art guesses for the user to confirm", fill=K.GOLD)
    c = c.crop((0, 0, W, y + pad))
    path_ = os.path.join(K.SNAPS, "lily-gothic-note-pass1.png")
    c.save(path_)
    print("wrote", path_)
    return path_


# ================================================================ the nine sprites, one square each, for approval
SPRITES = [("luggage pile", "mnLuggage"), ("dedication plaque", "plaque"), ("offering bowl", "cyOfferingBowl"),
           ("sun-and-moon dial", "cyDial"), ("sisters' statue", "lyStatue"), ("gardener's shed", "lyShed"),
           ("brazier", "twBrazier"), ("supply crates", "twCrates"), ("treatment cabinet", "twCabinet")]


def sprite_tiles():
    """Each of the nine as the one 24 x 24 square it is, on the floor of the square it would stand on (nothing is
    written: no tile files, no layouts)."""
    kit, *_ = kit_all()
    out = {}
    for which in PLACES:
        out.update({tid: d["variants"][0] for tid, d in build(kit, which).items()})
    span = base_at(kit, "cySpanLo", *PLAQUE_AT)
    out["plaque"] = L.onto(span, plaque1())
    K.tile_json("plaque", {"variants": [out["plaque"]]}, SOURCE)    # the 15-colour check, as the tiles have
    for tid, t in out.items():
        assert len(t.rows()) == N and all(len(r) == N for r in t.rows()), tid
    return out


def do_sprites():
    from PIL import Image, ImageDraw
    tiles = sprite_tiles()
    k, gap = 4, 28
    cell = N * k + 8 + N
    W = len(SPRITES) * (cell + gap) + gap
    H = N * k + 70
    c = Image.new("RGBA", (W, H), K.BG + (255,))
    d = ImageDraw.Draw(c)
    d.text((gap, 8), "The Lily's nine object sprites, one square each (24 x 24), 4x and 1x", fill=K.WHITE,
           font=K.font(15))
    x = gap
    for name, tid in SPRITES:
        im = K.to_image(tiles[tid].rows(), K.CPAL)
        c.paste(K.up(im, k), (x, 32))
        c.paste(im, (x + N * k + 8, 32))
        d.text((x, 32 + N * k + 8), name, fill=K.WHITE, font=K.font(13))
        x += cell + gap
    path_ = os.path.join(K.SNAPS, "lily-object-sprites-pass1.png")
    c.save(path_)
    print("wrote", path_)
    return path_



# ================================================================ the nine placed on the approved layouts
PLACED_STATUS = ("DRAFT, placed for review, not loaded by the game: the approved layout (drafts/ch3/lily/%s.json) with "
                 "the mystery sandbox's objects on it, each exactly one square (D-475, D-476); nothing else changed. "
                 "tools/art-tiles/ch3_lily_objects.py writes it")
PLAQUE_ENTITY = {"id": "lily-plaque", "kind": "object", "art": "cyPlaque", "at": {"x": PLAQUE_AT[0], "y": PLAQUE_AT[1]},
                 "source": "tools/art-tiles/ch3_lily_objects.py: drafts/ch3/lily/objects/cyPlaque.object.json, 24 x 24, "
                           "drawn inside its one square over the colonnade's span (blocked already, so the rows keep "
                           "the span; as a tile it would make the columns either side draw their ends)"}


def write_placed(which, S_o, extra):
    """The approved layout, its rows changed only where an object stands; returns the path and the diff lines."""
    name, mid, _ = MAPS[which]
    d = approved(name)
    rows = list(d["rows"])
    legend = dict(d["legend"])
    used = set(legend) | {ch for r in rows for ch in r}
    squares = {}
    for tid, o in S_o.items():
        x, y = o["at"]
        ch = next(c for c in L.CHARS if c not in used)
        used.add(ch)
        legend[ch] = tid
        rows[y] = rows[y][:x] + ch + rows[y][x + 1:]
        squares[(x, y)] = tid
    out = {}
    for k, v in d.items():
        out[k] = v
    out["status"] = PLACED_STATUS % name
    out["legend"] = legend
    out["newTerrain"] = d["newTerrain"] + [e for e in extra if e["id"] in S_o]
    nt = d["newTiles"] if isinstance(d["newTiles"], list) else [d["newTiles"]]
    out["newTiles"] = nt + ["drafts/ch3/lily/objects/"]
    out["rows"] = rows
    if which == "courtyard":
        out["entities"] = d["entities"] + [PLAQUE_ENTITY]
    os.makedirs(PASS2, exist_ok=True)
    path_ = os.path.join(PASS2, name + ".json")
    listy = ("rows", "newTerrain", "joins", "entities", "templeOpens", "portraitSquares")
    with open(path_, "w") as f:
        f.write("{\n")
        keys = list(out)
        for i, k in enumerate(keys):
            v = out[k]
            sep = "," if i < len(keys) - 1 else ""
            if k in listy and isinstance(v, list):
                f.write(' %s: [\n%s\n ]%s\n' % (json.dumps(k), ",\n".join("  " + json.dumps(x, ensure_ascii=False)
                                                                          for x in v), sep))
            else:
                f.write(' %s: %s%s\n' % (json.dumps(k), json.dumps(v, ensure_ascii=False), sep))
        f.write("}\n")
    # the check: read both back and compare
    a, b = approved(name), json.load(open(path_))
    lines = ["%s: %s" % (MAPS[which][2], os.path.relpath(path_, K.ROOT))]
    dec = lambda dd: [[dd["legend"][ch] for ch in r] for r in dd["rows"]]  # noqa: E731
    ga, gb = dec(a), dec(b)
    diff = [(x, y) for y in range(len(ga)) for x in range(len(ga[0])) if ga[y][x] != gb[y][x]]
    want = sorted(squares)
    ok = sorted(diff) == want
    lines.append("  rows differ from the approved layout at %d square%s: %s; the object squares: %s: %s" %
                 (len(diff), "" if len(diff) == 1 else "s", " ".join("%d,%d" % c for c in sorted(diff)) or "none",
                  " ".join("%d,%d" % c for c in want) or "none", "the same, nothing else changed" if ok else "! MISMATCH"))
    for (x, y) in sorted(diff):
        lines.append("    %d,%d: %s -> %s" % (x, y, ga[y][x], gb[y][x]))
    assert ok, (diff, want)
    other = [k for k in sorted(set(a) | set(b)) if k not in ("status", "legend", "newTerrain", "newTiles", "rows",
                                                               "entities") and a.get(k) != b.get(k)]
    assert not other, other
    assert all(a["legend"][ch] == b["legend"][ch] for ch in a["legend"])
    assert b["newTerrain"][:len(a["newTerrain"])] == a["newTerrain"]
    added = [e["id"] for e in b["newTerrain"][len(a["newTerrain"]):]]
    lines.append("  every other key as approved (joins%s too); added only: the legend's and newTerrain's %s, the "
                 "objects folder in newTiles%s" % (", templeOpens" if "templeOpens" in a else "",
                                                   ", ".join(added) or "nothing",
                                                   ", and the plaque in entities" if which == "courtyard" else ""))
    if which == "courtyard":
        assert b["entities"][:len(a["entities"])] == a["entities"] and len(b["entities"]) == len(a["entities"]) + 1
        x, y = PLAQUE_AT
        assert ga[y][x] == gb[y][x] == "cySpanLo"
        lines.append("  the plaque at %d,%d is the one entity added (cyPlaque, 24 x 24, inside that square); the row there "
                     "keeps the colonnade's span (cySpanLo, blocked), so the columns either side are untouched" % (x, y))
    return path_, lines


def do_placed():
    from PIL import Image, ImageDraw
    bits = kit_all()
    kit = bits[0]
    write_tiles()
    sections = []
    for which in MAPS:
        name, mid, title_name = MAPS[which]
        d = approved(name)
        g, solid, S_o = grid_for(which, bits)
        K.add(kit, S_o)
        interior = [(x, y) for y in range(5, 11) for x in range(4, 12)] if which == "left" else ()
        with _quiet():
            lines, extra, tg, seen = map_checks(which, title_name + (", the temple shut" if which == "left" else ""),
                                                g, solid, S_o, bits, d["joins"], interior)
        walk = [ln for ln in lines if "examined" not in ln and "copy of a Chapter 1" not in ln]
        if which == "left":
            o, _, _ = grid_for(which, bits, True)
            with _quiet():
                lines2, *_ = map_checks(which, "Left Outside, the temple open", o, solid, S_o, bits, d["joins"])
            walk += [ln for ln in lines2 if "examined" not in ln and "copy of a Chapter 1" not in ln]
        path_, diff = write_placed(which, S_o, extra)
        # the script's grid with the objects is the placed layout, square for square
        placed = json.load(open(path_))
        dec = [[placed["legend"][ch] for ch in r] for r in placed["rows"]]
        assert dec == [[("_object" if False else L.cy_terrain_id(t)) for t in row] for row in g], which
        base = render_map(which, kit, g)
        objs = [(o["at"], tid) for tid, o in S_o.items()] + ([(PLAQUE_AT, "cyPlaque")] if which == "courtyard"
                                                              else [])
        print("\n".join(diff + walk))
        sections.append((title_name, base, objs, diff, walk))
    # the sheet: each map at 2x with its object squares outlined, and at 1x
    W = 2 * 24 * N + 24 * N + 3 * 20 + 40
    c = Image.new("RGBA", (W, 12000), K.BG + (255,))
    dr = ImageDraw.Draw(c)
    pad = 20
    dr.text((pad, 8), "Chapter 3, the Restful Lily: the nine objects placed, one square each, on the approved layouts "
                      "(DRAFT, pass 1)", fill=K.WHITE, font=K.font(18))
    y = 40
    for (title_name, base, objs, diff, walk) in sections:
        dr.text((pad, y), title_name, fill=K.GOLD, font=K.font(16))
        y += 26
        big = K.up(base, 2)
        ov = Image.new("RGBA", big.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        small = base.copy()
        sv = Image.new("RGBA", small.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sv)
        for ((x, yy), tid) in objs:
            od.rectangle((x * 2 * N, yy * 2 * N, (x + 1) * 2 * N - 1, (yy + 1) * 2 * N - 1), outline=(255, 90, 200, 255),
                         width=3)
            od.text((x * 2 * N + 2, (yy + 1) * 2 * N + 1), "%s %d,%d" % (tid, x, yy), fill=(255, 150, 220, 255),
                    font=K.font(12), stroke_width=2, stroke_fill=(0, 0, 0, 255))
            sd.rectangle((x * N, yy * N, (x + 1) * N - 1, (yy + 1) * N - 1), outline=(255, 90, 200, 255), width=1)
        big.alpha_composite(ov)
        small.alpha_composite(sv)
        c.paste(big, (pad, y))
        c.paste(small, (pad + big.width + 20, y))
        dr.text((pad + big.width + 20, y + small.height + 6), "1x", fill=K.GREY, font=K.font(12))
        ty = K.text_block(dr, pad + big.width + 20, y + small.height + 30, diff, W - big.width - 3 * pad - 20, size=12,
                          fill=(170, 220, 170, 255), head="The check against the approved layout")
        K.text_block(dr, pad + big.width + 20, ty + 8, walk, W - big.width - 3 * pad - 20, size=12,
                     fill=(170, 220, 170, 255), head="Walk checks")
        y += big.height + 30
    c = c.crop((0, 0, W, y))
    path_ = os.path.join(K.SNAPS, "lily-objects-placed-pass1.png")
    c.save(path_)
    print("wrote", path_)
    return path_



# ================================================================ Inside Manor: the desk and the easel, one square each
def desk1():
    """The front desk in one square, its front to the hall: polished wood, a teal inlay along its front, the guest
    ledger lying open on its top (a dark red binding round two white pages, a line of writing on each, the spine
    down the middle), a brass bell at its east end. The manor's wood, teal and marble (on the marble floor)."""
    c = C(N, N)
    x0, x1 = 1, 22
    for y in range(6, 22):
        for x in range(x0, x1 + 1):
            if y == 6:
                k = "O"                                         # the top's lit back edge
            elif y <= 12:
                k = "N"                                         # the top, seen from above
            elif y == 13:
                k = "L"                                         # its front edge's shadow
            elif y in (15, 19):
                k = "Й"                                         # the teal inlay
            elif (x - x0) % 7 == 0:
                k = "L"                                         # the panels' seams
            else:
                k = "L" if y == 21 else "M"
            c.set(x, y, k)
    c.set(x0, 6, ".")
    c.set(x1, 6, ".")
    c.stamp(["zzzzzzzzzzzzzzz",                                  # the ledger, open, its binding showing round it
             "zSqqqqSzSqqqqSz",
             "zSSSSSSzSSSSSSz",
             "zSqqqSSzSqqqSSz",
             "zSSSSSSzSSSSSSz",
             "zzzzzzzzzzzzzzz"], 2, 7)
    c.stamp([".P.", "PPO", "OOO"], 19, 7)                       # the bell
    c.outline()
    L.shadow_on(c, None, "r", dx=2, dy=1)
    return c


def easel():
    """A painting in progress on a wooden easel, standing in the sitting room: an A-frame (two legs meeting at its
    peak, a third behind), a ledge, the canvas on it half painted: on the left a guest's portrait coming up out of a
    teal ground (dark hair, a pale face, a touch of rose at the lips, a teal coat), the right still bare white canvas
    with the drawing's lines on it; a brush resting on the ledge."""
    c = C(N, N)
    back = C(N, N)
    for y in range(1, 23):                                      # the back leg, behind
        back.set(12, y, "J")
    back.outline()
    over(c, back)
    legs = C(N, N)
    for (xa, xb) in ((11, 3), (12, 20)):                        # the front legs, from the peak, splayed
        for y in range(0, 24):
            x = round(xa + (xb - xa) * y / 23)
            legs.set(x, y, "O" if xa < 12 else "N")
    legs.outline()
    over(c, legs)
    cv = C(N, N)
    for y in range(4, 16):                                      # the canvas
        for x in range(6, 18):
            cv.set(x, y, "S")
    for y in range(4, 16):                                      # the painted part, its brushed edge uneven
        edge = 12 + (1 if y % 3 == 0 else 0) - (1 if y % 4 == 1 else 0)
        for x in range(6, edge + 1):
            cv.set(x, y, "И" if x == 6 or y == 4 else "Й")
    ellipse_fill(cv, 11.0, 9.0, 2.4, 2.8, lambda x, y, u, w: "Б" if u < 0.3 else "З")   # the face
    for (x, y) in ((9, 6), (10, 6), (11, 6), (12, 6), (8, 7), (9, 7), (8, 8), (8, 9), (8, 10)):
        cv.set(x, y, "J")                                       # the hair
    for y in range(12, 16):                                     # the shoulders, a teal coat
        half = 2.5 + (y - 12) * 1.2
        for x in range(6, 18):
            u = x + 0.5 - 11
            if abs(u) <= half:
                cv.set(x, y, "Ц" if x <= 12 else "S")
    for (x, y) in ((13, 8), (13, 9), (13, 10), (14, 12), (15, 13), (16, 14), (13, 11)):
        cv.set(x, y, "З")                                       # the drawing's lines, not yet painted over
    cv.set(10, 9, "J")                                          # an eye
    cv.set(11, 11, "W")                                         # the lips, a touch of rose
    cv.outline()
    over(c, cv)
    for x in range(3, 21):                                      # the ledge the canvas stands on
        c.set(x, 16, "O")
        c.set(x, 17, "J")
    for (x, y, k) in ((15, 15, "J"), (16, 15, "N"), (17, 15, "N"), (18, 15, "Ц")):
        c.set(x, y, k)                                          # the brush on the ledge, teal on its tip
    c.outline()
    L.shadow_on(c, None, "L", dx=2, dy=1)
    return c


def do_desk_easel():
    from PIL import Image, ImageDraw
    kit, *_ = kit_all()
    tiles = [("front desk with the guest ledger", L.onto(base_at(kit, "cyMarble", 8, 12), desk1())),
             ("painting in progress on an easel", L.onto(base_at(kit, "mnWood", 4, 4), easel()))]
    for name, t in tiles:
        K.tile_json(name, {"variants": [t]}, SOURCE)            # one square, opaque, 15 colours at most
    k, gap = 4, 30
    cell = N * k + 8 + N
    W = len(tiles) * (cell + gap) + gap + 120
    c = Image.new("RGBA", (W, N * k + 70), K.BG + (255,))
    d = ImageDraw.Draw(c)
    d.text((gap, 8), "Inside Manor: two one-square sprites (24 x 24), 4x and 1x", fill=K.WHITE, font=K.font(15))
    x = gap
    for name, t in tiles:
        im = K.to_image(t.rows(), K.CPAL)
        c.paste(K.up(im, k), (x, 32))
        c.paste(im, (x + N * k + 8, 32))
        d.text((x, 32 + N * k + 8), name, fill=K.WHITE, font=K.font(13))
        x += cell + gap + 60
    path_ = os.path.join(K.SNAPS, "lily-manor-desk-easel-pass1.png")
    c.save(path_)
    print("wrote", path_)
    return path_



# ================================================================ Inside Manor: the desk and the easel placed
DESK_AT, DESK_OLD_E, EASEL_AT = (8, 12), (9, 12), (21, 2)
CLONE.update({"mnDeskLedger": "fence", "mnEasel": "fence"})


def manor_grid(kit, S_o):
    """Inside Manor as pass2/inside-manor.json has it (the approved layout with the luggage at 2,6), as tile ids."""
    g = M.grid()
    for tid, o in S_o.items():
        x, y = o["at"]
        g[y][x] = tid
    return g


def do_desk_easel_placed():
    from PIL import Image, ImageDraw
    bits = kit_all()
    kit, S_, cells, S_c, S_i = bits
    S_lug = build(kit, "manor")
    K.add(kit, S_lug)
    path_ = os.path.join(PASS2, "inside-manor.json")
    before = json.load(open(path_))
    g0 = manor_grid(kit, S_lug)
    dec = lambda dd: [[dd["legend"][ch] for ch in r] for r in dd["rows"]]  # noqa: E731
    assert dec(before) == [[L.cy_terrain_id(t) for t in row] for row in g0], "the script's grid is the placed layout"
    # the two tiles, each on its own square's floor as it composes there (the wall's shadow under the window baked in)
    g_floor = [row[:] for row in g0]
    g_floor[DESK_AT[1]][DESK_AT[0]] = "cyMarble"
    g_floor[DESK_OLD_E[1]][DESK_OLD_E[0]] = "cyMarble"
    S_n = {"mnDeskLedger": {"variants": [L.onto(K.compose(kit, g_floor, *DESK_AT), desk1())], "at": DESK_AT,
                            "note": "the front desk in one square, the guest ledger open on it, a brass bell; on the "
                                    "hall's marble (blocked)"},
           "mnEasel": {"variants": [L.onto(K.compose(kit, g_floor, *EASEL_AT), easel())], "at": EASEL_AT,
                       "note": "a painting in progress on an easel, a guest's portrait half painted; on the wood under "
                               "the dining room's window, the wall's shadow baked in (blocked)"}}
    for tid, d in S_n.items():
        with open(os.path.join(OBJ_OUT, tid + ".json"), "w") as f:
            json.dump(K.tile_json(tid, d, SOURCE), f, indent=1, ensure_ascii=False)
            f.write("\n")
    terr, _ = K.terrain_defs()
    new_ents = []
    for tid in S_n:
        c = CLONE[tid]
        e = {"id": tid, "tile": tid, "cloneOf": c, "kind": terr[c]["kind"]}
        if "cover" in terr[c]:
            e["cover"] = terr[c]["cover"]
        new_ents.append(e)
    K.clone_check(new_ents)
    tp = os.path.join(OBJ_OUT, "_terrain.json")
    td = json.load(open(tp))
    td["terrain"] = [e for e in td["terrain"] if e["id"] not in S_n] + new_ents
    with open(tp, "w") as f:
        json.dump(td, f, indent=1, ensure_ascii=False)
        f.write("\n")
    K.add(kit, S_n)
    # the layout
    g = [row[:] for row in g0]
    g[DESK_AT[1]][DESK_AT[0]] = "mnDeskLedger"
    g[DESK_OLD_E[1]][DESK_OLD_E[0]] = "cyMarble"
    g[EASEL_AT[1]][EASEL_AT[0]] = "mnEasel"
    out = dict(before)
    legend = dict(before["legend"])
    inv = {v: k for k, v in legend.items()}
    used = set(legend) | {ch for r in before["rows"] for ch in r}
    for tid in S_n:
        ch = next(c for c in L.CHARS if c not in used)
        used.add(ch)
        legend[ch] = tid
        inv[tid] = ch
    rows = ["".join(inv[L.cy_terrain_id(t)] for t in row) for row in g]
    gone = [ch for ch in legend if not any(ch in r for r in rows)]
    for ch in gone:
        del legend[ch]
    gone_ids = [before["legend"][ch] for ch in gone]
    ents = M.all_entries(S_, cells, S_c, S_i)
    out["status"] = (before["status"] + " The front desk is one square (mnDeskLedger at 8,12, the hall's marble at "
                     "9,12) and a painting on an easel stands at 21,2 (mnEasel).")
    out["legend"] = legend
    out["newTerrain"] = [e for e in before["newTerrain"] if e["id"] not in gone_ids] + new_ents
    out["rows"] = rows
    with open(path_, "w") as f:
        f.write("{\n")
        keys = list(out)
        for i, k in enumerate(keys):
            v = out[k]
            sep = "," if i < len(keys) - 1 else ""
            if k in ("rows", "newTerrain", "joins", "portraitSquares") and isinstance(v, list):
                f.write(' %s: [\n%s\n ]%s\n' % (json.dumps(k), ",\n".join("  " + json.dumps(x, ensure_ascii=False)
                                                                          for x in v), sep))
            else:
                f.write(' %s: %s%s\n' % (json.dumps(k), json.dumps(v, ensure_ascii=False), sep))
        f.write("}\n")
    after = json.load(open(path_))
    ga, gb = dec(before), dec(after)
    diff = sorted((x, y) for y in range(20) for x in range(24) if ga[y][x] != gb[y][x])
    want = sorted([DESK_AT, DESK_OLD_E, EASEL_AT])
    assert diff == want, diff
    other = [k for k in sorted(set(before) | set(after)) if k not in ("status", "legend", "newTerrain", "rows")
             and before.get(k) != after.get(k)]
    assert not other, other
    assert all(after["legend"][ch] == before["legend"][ch] for ch in after["legend"] if ch in before["legend"])
    assert gb == [[L.cy_terrain_id(t) for t in row] for row in g]
    lines = ["Inside Manor: tools/art-tiles/drafts/ch3/lily/pass2/inside-manor.json, against the approved placement "
             "(the same file before this run, the luggage at 2,6)",
             "  rows differ at %d squares: %s; wanted 8,12 9,12 and the easel's 21,2: the same, nothing else changed" %
             (len(diff), " ".join("%d,%d" % c for c in diff))]
    for (x, y) in diff:
        lines.append("    %d,%d: %s -> %s" % (x, y, ga[y][x], gb[y][x]))
    lines.append("  every other key as before (joins, portraitSquares, animate too); the legend and newTerrain gain "
                 "mnDeskLedger and mnEasel and lose %s (no longer on the map)" % " and ".join(gone_ids))
    # the walk checks
    allents = dict(ents)
    allents.update({e["id"]: e for e in terrain_entries(S_lug)})
    allents.update({e["id"]: e for e in new_ents})
    tg = [[L.cy_terrain_id(t) for t in row] for row in g]
    ids = []
    for row in tg:
        for t in row:
            if t not in ids:
                ids.append(t)
    extra = [allents[i] for i in ids]
    joins = before["joins"]
    a = joins[0]["arrive"]
    walk, seen = K.walk_check(tg, extra, "Inside Manor", start=(a["x"], a["y"]))
    for move in ("armored", "flying"):
        more, _ = K.walk_check(tg, extra, "", move=move, start=(a["x"], a["y"]))
        walk.append("  " + more[1].strip().replace("on foot", "for %s units" % move))
    for j in joins[1:]:
        b = j["arrive"]
        walk.append("  from %s's arrival (%d,%d) to %s's (%d,%d): %d squares on foot" %
                    (joins[0]["to"], a["x"], a["y"], j["to"], b["x"], b["y"],
                     K.steps_between(tg, extra, (a["x"], a["y"]), (b["x"], b["y"]))))
    for j in joins:
        r = j["at"]
        cs = [(r["x"] + i, r["y"] + k) for i in range(r["w"]) for k in range(r["h"])]
        walk.append("  the join to %s: %s" % (j["to"], "walkable, joined" if all(c in seen for c in cs) else "! cut"))
    for nm, sq in (("the desk", DESK_AT), ("the easel", EASEL_AT), ("the luggage", (2, 6))):
        ex = examine_from([sq], seen)
        walk.append("  %s at %d,%d: blocked; next to it, reachable: %s" % (nm, sq[0], sq[1], ", ".join(
            "%d,%d facing %s" % (p[0], p[1], f) for (p, f) in ex)))
        assert ex
    walk.append("  9,12 (the old desk's east half) is marble now, open and reached: %s" %
                ("yes" if DESK_OLD_E in seen else "! no"))
    assert DESK_OLD_E in seen
    print("\n".join(lines + walk))
    # the sheet
    base = M.render(kit, g)
    big = K.up(base, 2)
    ov = Image.new("RGBA", big.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    sm = base.copy()
    sv = Image.new("RGBA", sm.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sv)
    for (x, y), lab in ((DESK_AT, "desk 8,12"), (DESK_OLD_E, "marble 9,12"), (EASEL_AT, "easel 21,2")):
        od.rectangle((x * 2 * N, y * 2 * N, (x + 1) * 2 * N - 1, (y + 1) * 2 * N - 1), outline=(255, 90, 200, 255),
                     width=3)
        od.text((x * 2 * N + 2, (y + 1) * 2 * N + 1), lab, fill=(255, 150, 220, 255), font=K.font(12), stroke_width=2,
                stroke_fill=(0, 0, 0, 255))
        sd.rectangle((x * N, y * N, (x + 1) * N - 1, (y + 1) * N - 1), outline=(255, 90, 200, 255), width=1)
    big.alpha_composite(ov)
    sm.alpha_composite(sv)
    pad = 20
    W = pad + big.width + pad + sm.width + 560
    c = Image.new("RGBA", (W, big.height + 80), K.BG + (255,))
    dr = ImageDraw.Draw(c)
    dr.text((pad, 8), "Inside Manor: the one-square desk (with the ledger) and the easel placed (DRAFT, pass 1)",
            fill=K.WHITE, font=K.font(18))
    c.paste(big, (pad, 40))
    x2 = pad + big.width + pad
    c.paste(sm, (x2, 40))
    dr.text((x2, 40 + sm.height + 4), "1x", fill=K.GREY, font=K.font(12))
    ty = K.text_block(dr, x2, 40 + sm.height + 28, lines, W - x2 - pad, size=12, fill=(170, 220, 170, 255),
                      head="The check against the approved placement")
    K.text_block(dr, x2, ty + 8, walk, W - x2 - pad, size=12, fill=(170, 220, 170, 255), head="Walk checks")
    sp = os.path.join(K.SNAPS, "lily-manor-desk-easel-placed-pass1.png")
    c.save(sp)
    print("wrote", sp)
    return sp


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    jobs = {"manor": do_manor, "courtyard": do_courtyard, "left": do_left, "right": do_right,
            "list": lambda: print("wrote", write_interactables())}
    if what == "sprites":
        do_sprites()
    elif what == "desk-easel":
        do_desk_easel()
    elif what == "desk-easel-placed":
        do_desk_easel_placed()
    elif what == "placed":
        do_placed()
    elif what == "doors":
        do_doors()
    elif what == "gothic":
        do_gothic()
    elif what == "all":
        for f in jobs.values():
            f()
        do_doors()
    else:
        jobs[what]()
