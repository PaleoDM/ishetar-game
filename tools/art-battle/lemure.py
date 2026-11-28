"""The lemure's attack-scene sprite (96x96, facing right toward the heroes, front three-quarters): an original design
(D-103) after its approved map sprite (`tools/art-map/mon_lemure.py`): a slumped lump of molten flesh, head and body
in one, two eye pits and a drooping mouth, stubby arms, the base melting into a puddle, hot cracks of glow.
Grammar: planning/design/battle-sprite-grammar.md. Provenance: README.md.

    python3 -I lemure.py                    # writes out/lemure-battle.png (idle, attack) and out/peek-lemure.png
    python3 -I lemure.py idle 30 20 80 60   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import mkit as K  # noqa: E402
from mkit import ell, capsule  # noqa: E402

# 9 colours, ink included, on the Mega Drive's 8 levels, after the map sprite: flesh cooling from a lit orange crest
# to a dark red, a molten glow in its cracks with an orange edge, and the hottest flesh as the highlight. Shared
# tones: the glow's edge is the crest's warm side; the hottest white lights the eye pits and the cracks' cores.
PAL = {
    "#": 0x000000,  # ink
    "D": 0x442222,  # flesh, cooling deep
    "d": 0x662222,  # flesh, cooling dark
    "o": 0xAA4422,  # flesh
    "O": 0xEE6644,  # flesh, lit
    "Q": 0xEEAA66,  # flesh, the crest
    "y": 0xCC8844,  # the glow's edge
    "Y": 0xEECC66,  # molten glow
    "W": 0xEEEECC,  # the hottest flesh (the highlight)
}
FLESH = ["#", "D", "d", "o", "O", "Q"]
# The size reference shown beside it on the sheet (not a base: the lemure is drawn new): SF2's mud man, a heap.
REF_FRAMES = {"idle": (K.ENEMIES + "mud-man", 0), "attack": (K.ENEMIES + "mud-man", 3)}


def cracks(part, mass, paths):
    """Hot cracks: jagged lines of glow with an orange edge and white-hot cores, only inside the flesh."""
    for path in paths:
        pts = []
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            pts += B.line_pts(ax, ay, bx, by)
        for i, (x, y) in enumerate(pts):
            if (x, y) not in mass:
                continue
            part[y][x] = "W" if i % 5 == 2 else "Y"
            for dx, dy in ((1, 0), (0, 1)):
                q = (x + dx, y + dy)
                if q in mass and part[q[1]][q[0]] not in "YW":
                    part[q[1]][q[0]] = "y" if (i + dx) % 2 == 0 else "d"
    return part


def face(part, x, y):
    """The face, turned toward the heroes: a lit brow sagging over two eye pits (the far one narrower, at the head's
    front edge), each with a hot glint deep in it, and a drooping mouth."""
    B.paste(part, """
QQQQ.QQQ
o###o###
#dYd##Y#
#ddd##d#
.###.##.
......d.
..#####.
.#dDDDd#
#......#
""", x, y)
    return part


def lemure(lean, fist):
    """lean: how far the upper mass slumps toward the heroes (the base stays put); fist: (shoulder, fist centre) of
    the near arm thrown forward, or None for both arms hanging."""
    L = lean

    def at(x, y):
        return K.sk([(x, y)], L, 28, 86)[0]

    def E(x, y, rx, ry):
        cx, cy = at(x, y)
        return ell(cx, cy, rx, ry)

    back = B.new()
    # the far arm (its left, beyond the body): a stub poking out at the front, or trailing in the lurch
    if fist:
        K.shade(back, capsule((36, 62), (22, 70), 5, 4) | ell(21, 71, 4, 4), FLESH, bias=-0.15)
    else:
        K.shade(back, capsule((64, 56), (72, 66), 5, 4) | ell(72, 67, 4.5, 4), FLESH, bias=-0.1)
    # the puddle it melts into: wide and flat with a bumpy rim, trailing behind it, lit along its top edge
    pud = B.new()
    pud_pts = set()
    for cx, rx, ry in ((44, 30, 4.5), (20, 10, 3.5), (70, 10, 3.5), (32, 8, 4.5), (58, 9, 4.5)):
        pud_pts |= ell(cx - L // 2, 87, rx, ry)
    K.shade(pud, pud_pts, ["#", "D", "d", "o", "O"], R=3, lift=0.6, bias=-0.1)
    for x, y in ((17, 88), (25, 89), (36, 89), (55, 88), (63, 89), (73, 88)):   # pools of glow on the puddle
        x -= L // 2
        if (x, y) in pud_pts:
            K.dab(pud, [(x, y), (x + 1, y)], "y")
            pud[y][x + 2 if y == 88 else x - 1 and x] = "Y"
    body = B.new()
    # one bell of flesh, head and body in one, widening as it melts toward the ground
    bell = K.P(*K.sk([(50, 27), (59, 27), (66, 31), (69, 38), (69, 46), (72, 53), (76, 62), (78, 72), (81, 80),
                      (84, 86), (14, 86), (17, 80), (19, 71), (23, 62), (28, 54), (33, 47), (37, 38), (43, 30)], L, 28, 86))
    K.shade(body, bell, FLESH, R=9)
    mass = K.lumps(body, [
        (E(55, 38, 13, 11), {"bias": 0.05}),     # the head's dome, sagging toward the heroes
        (E(33, 56, 8, 9), {"bias": -0.1}),       # a fold of flesh slumping at the back
        (E(53, 69, 17, 11), {}),                 # the gut
        (E(29, 78, 10, 7), {"bias": -0.05}),     # rolls settling at the base
        (E(68, 79, 10, 6.5), {"bias": -0.05}),
    ], FLESH, span=0.8, mass=bell)
    # drips running down and hanging off the lower body
    for x, y0, n in ((26, 72, 9), (37, 83, 4), (61, 78, 7), (72, 70, 10), (46, 81, 5)):
        x = int(at(x, y0)[0])
        for j in range(n):
            if (x, y0 + j) in mass:
                body[y0 + j][x] = "o" if j < n - 2 else "d"
                if j < 2:
                    body[y0 + j][x - 1] = "Q"
    sh = lambda path: [tuple(int(v) for v in at(x, y)) for x, y in path]
    cracks(body, mass, [
        sh([(28, 66), (32, 71), (31, 76), (36, 82)]),
        sh([(50, 72), (47, 77), (51, 81), (49, 86)]),
        sh([(60, 55), (64, 60), (62, 65)]),
        sh([(40, 54), (44, 59)]),
        sh([(64, 74), (68, 79)]),
        sh([(45, 44), (48, 48)]),
    ])
    # pocks: small pits over the flesh, each a dark dab with the lit lip above it (the map sprite's dotted hide)
    for x, y in sorted(mass):
        if K.h(x, y, 3) % 13 == 0 and body[y][x] in "oOd" and body[y - 1][x] in "oOQd" and y > 40:
            body[y][x] = "#" if body[y][x] in "od" else "D"
            if body[y][x + 1] in "oOd":
                body[y][x + 1] = "D"
            body[y - 1][x] = "Q" if body[y - 1][x] in "OQ" else "O"
    fx0, fy0 = at(54, 33)
    face(body, int(fx0), int(fy0))
    # the near arm (its right, toward the viewer): a stub hanging over the gut, or thrown forward as a fist
    arm = B.new()
    if fist:
        (sx, sy), (fx, fy) = fist
        K.shade(arm, capsule((sx, sy), (fx - 4, fy), 7, 5.5), FLESH, bias=0.05)
        K.lumps(arm, [(ell(fx, fy, 7, 6.5), {"bias": 0.1}), (ell(fx + 3, fy - 3, 3.5, 3), {"bias": 0.2})], FLESH)
        K.ink(arm, [(fx + 1, fy + 2), (fx + 5, fy + 1)])          # the knuckles' creases
        K.ink(arm, [(fx - 1, fy - 1), (fx + 2, fy + 4)])
        for j in range(5):                                      # a drip hanging under the arm
            arm[sy + 6 + j][sx + 8] = "o" if j < 3 else "d"
        cracks(arm, B.opaque(arm), [[(sx + 4, sy - 1), (sx + 9, sy + 1), (sx + 14, fy - 1)]])
    else:
        K.shade(arm, capsule((42, 54), (36, 70), 6, 5), FLESH, bias=0.05)
        K.lumps(arm, [(ell(36, 72, 5.5, 5), {"bias": 0.05})], FLESH)
        K.ink(arm, [(33, 74), (36, 76), (39, 74)])
    g = K.compose(back, pud, body, arm)
    K.floor_shadow(g, 46 - L // 2, 70 + L // 2, rows=2)
    return g


def idle():
    return lemure(0, None)


def attack():
    # lemure-fist: the mass lurches toward the heroes and the near stub is thrown forward as a fist
    return lemure(12, ((58, 52), (82, 47)))


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("lemure", frames, PAL, refs=[REF_FRAMES["idle"], REF_FRAMES["attack"]])
