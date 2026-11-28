"""Lay out the large masses of Lyra's portrait (hair, face, ears, neck, armour) as a first keyed grid.

This is a starting block, not the portrait. Its output was printed once and pasted into lyra.py as
BASE, where it was then edited by hand pixel by pixel; the face features are stamps there. It is
kept so the provenance is complete.

    python3 -I draft.py            # prints the 64 rows

The shapes follow the base (Sarah's neutral portrait, mirrored) for proportions only: the face's
outline, the eye line and the chin row. Everything else is new: the centre part and open forehead,
the jaw-length bob that curls under, long ears pointing up and out, the gorget, mail collar and
pauldrons. Lock lines are hand-placed polylines; the crown's sheen is a U-shaped band.
"""
W, H = 48, 64

FACE = {16: (24, 26), 17: (23, 27), 18: (22, 28), 19: (21, 29), 20: (20, 30), 21: (19, 31), 22: (18, 32),
        23: (17, 33), 24: (16, 34), 25: (15, 35), 26: (14, 36), 27: (12, 37), 28: (10, 38), 29: (9, 39)}
for _r in range(30, 45):
    FACE[_r] = (8, 39)
FACE.update({45: (9, 39), 46: (9, 38), 47: (10, 38), 48: (10, 37), 49: (11, 37), 50: (12, 36), 51: (13, 35),
             52: (14, 34), 53: (16, 33), 54: (18, 31), 55: (20, 29), 56: (22, 27)})

TOP_L = [7, 5, 4, 3]
TOP_R = [40, 42, 43, 44]
# the bob bulges a little where it curls under, then turns in toward the jaw
CURL_L = {44: 2, 45: 2, 46: 2, 47: 2, 48: 2, 49: 2, 50: 3, 51: 3, 52: 4, 53: 5, 54: 7}
CURL_R = {44: 45, 45: 45, 46: 45, 47: 45, 48: 45, 49: 45, 50: 44, 51: 44, 52: 43, 53: 42, 54: 40}

EAR_L = {20: (1, 1), 21: (0, 2), 22: (0, 3), 23: (0, 3), 24: (0, 4), 25: (1, 5), 26: (1, 5), 27: (2, 6),
         28: (2, 7), 29: (3, 7), 30: (3, 8), 31: (4, 8), 32: (4, 8), 33: (5, 8), 34: (5, 8), 35: (6, 8),
         36: (6, 8), 37: (7, 8)}
EAR_R = {22: (46, 46), 23: (45, 47), 24: (45, 47), 25: (44, 47), 26: (43, 47), 27: (43, 46), 28: (42, 46),
         29: (41, 45), 30: (40, 45), 31: (40, 44), 32: (40, 44), 33: (40, 43), 34: (40, 43), 35: (40, 42),
         36: (40, 41)}

# lock lines (hair dark), hand-placed: (x, y) points joined by straight runs
LOCKS = [
    [(21, 0), (18, 3), (16, 6), (14, 9), (12, 13), (11, 17), (10, 22)],      # left crown
    [(15, 0), (11, 3), (8, 7), (6, 11), (5, 16), (5, 22)],
    [(9, 0), (7, 3), (5, 7), (5, 12)],
    [(23, 7), (20, 12), (18, 16), (16, 20), (14, 24)],                         # left curtain, beside the forehead
    [(19, 8), (16, 12), (14, 16), (13, 20), (12, 24), (11, 27)],
    [(30, 0), (33, 4), (35, 8), (37, 12), (38, 18), (39, 25)],                 # right crown
    [(36, 0), (39, 3), (41, 7), (42, 12), (42, 20)],
    [(27, 7), (30, 12), (32, 16), (34, 20), (36, 24)],                         # right curtain
    [(31, 8), (34, 12), (36, 16), (37, 21), (38, 26)],
    [(5, 38), (4, 45), (5, 49), (7, 52)],                                      # left side, lower
    [(7, 41), (7, 47), (9, 51), (11, 53)],
    [(42, 36), (43, 45), (42, 49), (40, 52)],                                  # right side, lower
    [(40, 41), (40, 46), (38, 51)],
]


def line(p, q):
    (x0, y0), (x1, y1) = p, q
    n = max(abs(x1 - x0), abs(y1 - y0))
    return [(round(x0 + (x1 - x0) * t / n), round(y0 + (y1 - y0) * t / n)) for t in range(n + 1)] if n else [p]


def hair_span(r):
    if r < 4:
        return TOP_L[r], TOP_R[r]
    if r < 44:
        return 3, 44
    if r <= 54:
        return CURL_L[r], CURL_R[r]
    return None


def build():
    g = [["." for _ in range(W)] for _ in range(H)]

    def put(x, y, k):
        if 0 <= x < W and 0 <= y < H:
            g[y][x] = k

    # armour first; hair and face go over it
    for r in range(52, 64):
        for x in range(0, {52: 1, 53: 3, 54: 5, 55: 7, 56: 8}.get(r, 9) + 1):
            put(x, r, "z")
        for x in range({52: 46, 53: 44, 54: 42, 55: 40, 56: 39}.get(r, 38), W):
            put(x, r, "z")
    for r in range(60, 64):
        for x in range(9, 40):
            put(x, r, "z")
        for x in range(15, 34):
            put(x, r, "M" if (x + r) % 2 else "m")
    for r in range(52, 61):
        for x in range(17, 32):
            put(x, r, "e")
    # hair mass
    for r in range(H):
        sp = hair_span(r)
        if sp:
            for x in range(sp[0], sp[1] + 1):
                put(x, r, "H")
    # the crown's sheen: a U-shaped band, low at the part, high at the sides; strong on the lit left
    for x in range(W):
        if x <= 24:
            c = 0.5 + (x - 8) * 0.42
            for r in range(0, 14):
                if g[r][x] == "H" and abs(r - c) <= 1.2:
                    g[r][x] = "s" if abs(r - c) <= 0.5 else "I"
        elif x >= 26:
            c = 7.2 - (x - 26) * 0.38
            for r in range(0, 14):
                if g[r][x] == "H" and abs(r - c) <= 0.8:
                    g[r][x] = "I"
    # the right side turns from the light
    for r in range(8, 56):
        for x in range(43, W):
            if g[r][x] == "H":
                g[r][x] = "h"
    # lock lines
    for pl in LOCKS:
        for a, b in zip(pl, pl[1:]):
            for x, y in line(a, b):
                if 0 <= x < W and 0 <= y < H and g[y][x] in "HIs":
                    g[y][x] = "h"
    for y in range(0, 13):
        g[y][25] = "#" if y < 5 else "h"
    # face and ears over the hair
    for r, (a, b) in FACE.items():
        for x in range(a, b + 1):
            put(x, r, "S")
    for ear in (EAR_L, EAR_R):
        for r, (a, b) in ear.items():
            for x in range(a, b + 1):
                put(x, r, "S")
    # outline the hair against the background and the armour
    out = [row[:] for row in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] not in "HIsh":
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x + dx, y + dy
                if b < 0:
                    continue
                if not (0 <= a < W and b < H) or g[b][a] in ".z":
                    out[y][x] = "#"
                    break
    return out


def paint(g):
    """The tone pass over build(): hair shadow beside the face, the face's light and shade, ears,
    curls, neck and armour. Rule-driven, so it was followed by a hand pass in lyra.py."""
    g = [row[:] for row in g]
    face = {(x, y) for y, (a, b) in FACE.items() for x in range(a, b + 1)}
    ears = {(x, y) for ear in (EAR_L, EAR_R) for y, (a, b) in ear.items() for x in range(a, b + 1)}

    def nb(x, y):
        return [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]

    # hair: the lock edge beside the face is in shadow
    for y in range(H):
        for x in range(W):
            if g[y][x] in "HIs" and any(p in face for p in nb(x, y)):
                g[y][x] = "h"
    # forehead: shade under the fringe (mid on the lit left, shadow on the right)
    for (x, y) in face:
        if y <= 29 and any(0 <= p[0] < W and 0 <= p[1] < H and g[p[1]][p[0]] in "Hh" for p in nb(x, y)):
            g[y][x] = "s" if x < 25 else "e"
    for y in range(17, 30):
        a, b = FACE[y]
        if b - 2 > 25:
            g[y][b - 1] = "s" if g[y][b - 1] == "S" else g[y][b - 1]
    # the right side of the face turns from the light; the jaw and chin are outlined
    for y in range(28, 57):
        a, b = FACE[y]
        for k, t in ((1, "e"), (2, "e" if y >= 40 else "s"), (3, "s"), (4, "s" if y >= 44 else None)):
            if t and g[y][b - k] == "S":
                g[y][b - k] = t
        g[y][b] = "#"
        if y >= 38:
            g[y][a] = "#"
        if 46 <= y <= 54 and g[y][a + 1] == "S":
            g[y][a + 1] = "s"
    for x, y in ((32, 53), (17, 54), (19, 55), (30, 55), (21, 56), (28, 56)):
        g[y][x] = "#"
    for x in range(22, 28):
        g[56][x] = "#"
    for x, y in ((8, 28), (9, 28), (8, 29)):
        g[y][x] = "#"
    # the left cheekbone's highlight, SF2's white stroke
    for x, y in ((11, 37), (10, 38), (10, 39), (11, 39), (10, 40), (11, 41)):
        g[y][x] = "W"
    # ears: ink edge, lit rim, a fold down the middle, shade toward the head
    for y, (a, b) in EAR_L.items():
        n = b - a + 1
        row = {1: "#", 2: "##", 3: "#S#", 4: "#Se#", 5: "#SIe#", 6: "#SsIe#", 7: "#SshIe#"}[min(n, 7)]
        for i, t in enumerate(row):
            g[y][a + i] = t
        if 30 <= y <= 37:
            g[y][b] = "e" if y < 36 else "#"
        if b + 1 < W and g[y][b + 1] in "HIs":
            g[y][b + 1] = "h"
    for y, (a, b) in EAR_R.items():
        n = b - a + 1
        row = {1: "#", 2: "##", 3: "#s#", 4: "#se#", 5: "#sIe#", 6: "#SeIe#"}[min(n, 6)]
        for i, t in enumerate(row):
            g[y][a + i] = t
        if 30 <= y <= 35:
            g[y][a] = "e"
            g[y][39] = "e"
        if a - 1 >= 0 and g[y][a - 1] in "HIs":
            g[y][a - 1] = "h"
    # left hair: the lit outer edge and the curl's sheen; right curl, a dim one
    for y in range(8, 44):
        if g[y][4] in "Hh":
            g[y][4] = "I"
    for x, y, t in ((3, 44, "I"), (3, 45, "s"), (4, 45, "s"), (3, 46, "s"), (4, 46, "I"), (3, 47, "I"), (4, 47, "s"),
                    (4, 48, "I"), (42, 44, "I"), (43, 45, "I"), (43, 46, "I"), (42, 46, "I"), (42, 47, "I")):
        g[y][x] = t
    # curls: the underside is dark
    for x in range(W):
        col = [y for y in range(47, 55) if g[y][x] in "HIsh" and (x, y) not in face]
        if col:
            for y in col[-2:]:
                g[y][x] = "h"
    # neck: shadow right under the jaw and on the right
    for y in range(56, 61):
        for x in range(16, 33):
            if g[y][x] == "e":
                up = g[y - 1][x]
                g[y][x] = "I" if up == "#" or x >= 29 else "e"
    # bottom rows (54-63) are drawn by hand in lyra.py
    return g


if __name__ == "__main__":
    for i, row in enumerate(paint(build())):
        print('%2d %s' % (i, "".join(row)))
