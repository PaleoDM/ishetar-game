"""Azirssa's attack-scene sprite (96x96), pass 2 (DRAFT, not wired; D-427, D-437, D-447): the witch of Azirssa's
fight (fire and healing), with Fire Spit (the Imp's, her free attack), Flame Sphere and Cure Light Wounds. She fights
in her one form, her elf guise (D-447). Drawn from the user's painting of her (tools/art-portrait/paintings/
azirssa.png; it leads, D-172): a mass of wavy copper-orange hair falling past her shoulders; a long elf ear out
through it, pointing sideways and a little up; warm tan skin; dark-lined eyes with a sidelong look; full lips; a
fluffy coral-red feather stole round her shoulders; gold below it, a gold shoulder piece on her left shoulder. The
body the painting doesn't show comes from her approved map sprite (tools/art-map/npc_azirssa.py, D-408): the gold
gown to the floor, her hands at her sides below the stole, her hair down her back. Shining Force II's evil bishop
(enemies/evil-bishop.png, battle frames 0 and 3) gives only the scale and the stance: standing square in his robes
at idle, leaning hard forward in the attack with the robe swept back. Facing right, as SF2's enemies stand; the
export mirrors it, so she looks the way the painting does. Method: ch3_bkit.py (Chapter 2's), the face placed pixel
by pixel. Pass 2 (the coordinator's notes on pass 1): her idle look made the painting's, sly and knowing (high smooth
arched brows, half-lidded eyes under the liner with the iris at the front corner and little white showing, full
closed lips with a lift at the near corner), the whites a quiet off-white; the attack keeps its harder brow; the gown
redrawn as silk falling from the waist in three broad folds of uneven width, flaring toward the hem.

    python3 -I ch3_azirssa.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch3_bkit as K  # noqa: E402
from ch3_bkit import over, part, stroke, patch, mv, drape  # noqa: E402,F401

# 15 colours, ink included, on the Mega Drive's 8 levels, from the painting and her map sprite: the copper hair in
# four; warm tan skin in three (its light also the feathers' light tips); her lips; the coral stole in two; gold in
# three (the hair's deepest also the gold's); a quiet warm off-white for the whites of her eyes and the fire's heart.
PAL = {
    "#": 0x000000,
    "O": 0xEE8844,  # hair, lit; the fire's orange
    "H": 0xCC6622,  # hair, copper
    "Q": 0xAA4422,  # hair, shade; her eyes
    "h": 0x662200,  # hair, dark; the gold's deepest shade
    "L": 0xEEAA88,  # skin, lit; the feathers' light tips
    "S": 0xCC8866,  # warm tan skin
    "s": 0x886644,  # skin, shade
    "E": 0xAA6666,  # her lips
    "R": 0xEE4444,  # the coral-red stole; the fire's rim
    "r": 0x882222,  # the stole, shade
    "Y": 0xEEEE88,  # gold, lit; the fire
    "y": 0xCCAA44,  # gold
    "d": 0xAA6622,  # gold, shade
    "W": 0xEECCCC,  # the whites of her eyes, a quiet off-white; the fire's heart
}
BASE_FRAMES = {"idle": (K.ENEMIES + "evil-bishop", 0), "attack": (K.ENEMIES + "evil-bishop", 3)}
NAME = "Azirssa"
NOTE = [
    "D-427, D-437: the witch of Azirssa's fight (fire and healing): Fire Spit (the Imp's, her free attack), Flame Sphere and Cure Light Wounds. D-447: one",
    "form, her elf guise. From the user's painting: a mass of wavy copper-orange hair past her shoulders; a long elf ear out through it, sideways and a little",
    "up; warm tan skin; dark-lined eyes with a sidelong look; full lips; a fluffy coral-red feather stole round her shoulders; gold below it, a gold shoulder",
    "piece. From her map sprite: the gold gown to the floor, her hands at her sides below the stole. Idle: standing, her look sidelong at the heroes.",
    "Attack (Fire Spit): leaning hard forward, her hair swept back, a gout of fire leaving her lips.",
    "Pass 2, her idle look and the gown: the look the painting's, sly and knowing: copper brows arched high and smooth, the eyes half-lidded under a flat dark",
    "liner, one pixel of quiet off-white and the iris at the front corner; full closed lips, wider, the line between lifting at the near corner. The attack",
    "keeps its harder brow. The gown silk falling from the waist in three broad folds of uneven width, flaring to the hem, lit near and shading far.",
]
GUESSES = [
    "The attack shows Fire Spit, her free attack (\"a gout of hellfire spat at range\") as a gout of fire leaving her lips; the bolt to the target is the effect's.",
    "Her arms bare below the stole, her hands at her sides (the painting stops at her chest; her map sprite shows the hands).",
    "Her eyes a golden hazel under the dark liner, looking sidelong toward the heroes, as the painting looks.",
    "The gold below the stole read as a gown to the floor with one gold shoulder piece, on her near shoulder as the painting has it.",
    "Her hair falls down her back behind the stole, and in front of it on her far side, as the painting's heaviest side.",
    "SF2's evil bishop for the stance: standing at idle, the hard forward lean of its attack for the spit.",
    "Pass 2: her brows copper (the painting's), not dark; the fire's heart shares the eyes' off-white, as the palette is full at 15.",
]


def plain(g, p):
    """Lay a part with no ink ring (hair over skin at the hairline)."""
    for y in range(B.N):
        for x in range(B.N):
            if p[y][x] != ".":
                g[y][x] = p[y][x]
    return g


def hair(pts, lit=(), shade=(), deep=(), waves=(), crests=(), ink=()):
    """A mass of her wavy hair: copper, lit on its crests, shaded in its troughs, with wave lines down it."""
    return part(pts, "H", [("O", p) for p in lit] + [("Q", p) for p in shade] + [("h", p) for p in deep],
                [("Q", ln) for ln in waves] + [("O", ln) for ln in crests] + [("#", ln) for ln in ink])


# ================================================================ the head
# her face, every pixel placed by hand (x 54 to 67, y 18 to 36), turned three-quarters toward the heroes, her look
# the painting's, sly and knowing: copper brows arched high and smooth; each eye half-lidded, a flat dark liner low
# over it, one pixel of white and the golden-hazel iris at its front corner, a sidelong look; a soft crease above;
# a straight nose, lit down its ridge; full closed lips, wide, the line between them lifting at the near corner in a
# faint smile; a firm jaw and a small chin, the side of her face toward her ear in shade
FACE_ART = """
........LLLL......
.....LLLLLLLL.....
....LLLLLLLLL.....
...SLQhhLLLLhQL...
..SSQLLLQLLQLLQ...
..SLLSSSLLLSSSL...
..SL#####LL####...
..SLsWQQ#LLLWQ#...
..sSLSSsSLLLSsLL..
..sSSLLLLLLLLLLL..
..sSSLLLLLLLLsL...
..sSSSLLLLLLsL....
..sSSSLhEEEEEL....
..sSSSLLshhhsE....
..sSSSSLEELEEs....
...sSSSSLLssSS....
....sSSSSLLLL.....
......sSSSSLs.....
........ssss......
"""
FACE_AT = (52, 18)
NECK = [(56, 33), (62, 35), (62, 42), (56, 42)]
NECK_SHADE = [[(56, 33), (62, 35), (62, 37), (58, 37), (57, 42), (56, 42)]]
# her hair: a heavy mass of copper waves. Over her crown from the part on her far side, swept across and back; then
# in locks, each hung on a wavy line placed by hand, lit along its upper left and dark in its troughs, parted from
# the next by a line of ink: three down behind her ear and her near shoulder, two in front of her far shoulder over
# the stole, the painting's heaviest fall
HAIR_TOP = [(68, 21), (69, 16), (67, 12), (62, 10), (55, 9), (48, 10), (43, 12), (40, 16), (40, 23), (46, 25), (51, 24),
            (54, 22), (57, 20), (60, 19), (63, 18), (65, 19)]
TOP_LIT = [[(58, 10), (51, 10), (45, 12), (42, 15), (45, 15), (49, 13), (55, 11)]]
TOP_SHADE = [[(64, 11), (68, 15), (67, 20), (64, 17), (62, 13)], [(40, 19), (44, 20), (50, 21), (46, 24), (40, 23)]]
TOP_WAVES = [[(64, 12), (60, 11), (57, 12)], [(54, 13), (50, 13), (47, 15)], [(62, 15), (58, 14), (55, 15)],
             [(52, 16), (48, 17)], [(59, 11), (55, 11)]]
TOP_CRESTS = [[(61, 13), (58, 12)], [(56, 14), (52, 14), (49, 15)], [(53, 11), (48, 12)]]
TOP_INK = [[(58, 18), (54, 20), (51, 22)], [(51, 12), (48, 13)], [(46, 18), (43, 20)]]
PART = [(65, 11), (67, 16)]
# each lock: (its wave's line, the width along it)
BACK_LOCKS = [
    ([(42, 14), (38, 19), (38, 25), (40, 31), (38, 37), (37, 43), (38, 49), (37, 55)], [5, 6, 6, 6, 6, 6, 5, 2]),
    ([(45, 14), (42, 20), (42, 26), (44, 32), (42, 38), (40, 44), (42, 50), (41, 57)], [5, 6, 6, 6, 6, 6, 5, 2]),
    ([(48, 16), (46, 22), (47, 28), (49, 34), (47, 40), (45, 46), (47, 52), (46, 58)], [5, 6, 6, 6, 6, 6, 5, 2]),
    ([(52, 21), (51, 27), (53, 33), (52, 39), (50, 45), (51, 51)], [4, 5, 5, 5, 5, 2]),
]
FAR_LOCKS = [
    ([(66, 18), (67, 24), (66, 30), (64, 36), (65, 42), (67, 48), (66, 55)], [4, 5, 5, 5, 5, 5, 2]),
    ([(69, 17), (71, 23), (70, 29), (68, 35), (69, 41), (71, 47), (70, 55)], [4, 5, 5, 5, 5, 5, 2]),
    ([(71, 19), (74, 25), (75, 31), (73, 37), (74, 43), (76, 49), (75, 55)], [4, 5, 6, 6, 6, 5, 2]),
]
# her long ear, out through her hair, sideways and a little up
EAR = [(53, 25), (48, 24), (42, 22), (35, 19), (38, 23), (44, 27), (50, 30), (53, 31)]
EAR_SHADE = [[(52, 28), (46, 26), (40, 22), (45, 27), (51, 30)]]
EAR_LIT = [[(53, 25), (48, 24), (42, 22), (35, 19)]]


def lock(line, widths, o=(0, 0), sweep=0.0):
    """One lock of her wavy hair on its hand-placed line. Each stretch of the wave that falls down and back (toward
    the light, up and to the left) is lit, each that falls down and forward is in shade, so the waves read along
    the lock; its back edge darkest. `sweep` pulls its lower part back (the lunge)."""
    pts = [(x + o[0] - sweep * max(0, y - 30) / 25, y + o[1]) for x, y in line]
    left = [(x - w / 2, y) for (x, y), w in zip(pts, widths)]
    right = [(x + w / 2, y) for (x, y), w in zip(pts, widths)]
    g = B.new()
    body = B.poly_pts(left + right[::-1])
    rows = {}
    for x, y in body:
        rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        seg = next(((a, b) for a, b in zip(pts, pts[1:]) if a[1] <= y <= b[1]), (pts[-2], pts[-1]))
        back = seg[1][0] < seg[0][0]          # falling down and back: facing the light
        lo, hi = min(xs), max(xs)
        for x in xs:
            u = (x - lo + 0.5) / (hi - lo + 1)
            if back:
                g[y][x] = "O" if u < 0.45 else "H" if u < 0.85 else "Q"
            else:
                g[y][x] = "H" if u < 0.3 else "Q" if u < 0.8 else "h" if u < 0.84 else "#"
    for (ax, ay), (bx, by), (cx, cy) in zip(pts, pts[1:], pts[2:]):
        if bx > ax and cx < bx:           # the wave's forward bulge: its curl parted by a line of ink
            y = round(by)
            xs = sorted(x for x, yy in body if yy == y)
            for x in xs[len(xs) // 2:]:
                g[y][x] = "#"
    return g


def locks(specs, o=(0, 0), sweep=0.0):
    g = B.new()
    for line, widths in specs:
        over(g, lock(line, widths, o, sweep))
    return g


def head(face=FACE_ART, o=(0, 0), sweep=0.0):
    g = locks(FAR_LOCKS, o, sweep)
    over(g, part(mv(NECK, o), "S", [("s", mv(p, o)) for p in NECK_SHADE]))
    over(g, patch(B.new(), FACE_AT[0] + o[0], FACE_AT[1] + o[1], face))
    plain(g, hair(mv(HAIR_TOP, o), lit=[mv(p, o) for p in TOP_LIT], shade=[mv(p, o) for p in TOP_SHADE],
                  waves=[mv(p, o) for p in TOP_WAVES], crests=[mv(p, o) for p in TOP_CRESTS],
                  ink=[mv(PART, o)] + [mv(p, o) for p in TOP_INK]))
    over(g, part(mv(EAR, o), "S", [("s", mv(p, o)) for p in EAR_SHADE], [("L", mv(ln, o)) for ln in EAR_LIT]))
    return g


# ================================================================ the body
# the coral-red feather stole round her shoulders: fluffy, its edges in tufts; its feathers short strokes, their
# tips light toward the top, in shade toward its foot
STOLE_TOP = [(38, 46), (41, 43), (45, 41), (50, 41), (55, 42), (60, 42), (65, 41), (70, 41), (74, 43), (76, 47)]
STOLE_FOOT = [(38, 49), (42, 52), (48, 53), (54, 53), (60, 54), (66, 53), (72, 52), (76, 49)]
# the gold gown to the floor: silk falling from the waist in three broad folds of uneven width, flaring toward the
# hem, lit on its near side and shading into its far side, ink only where the folds open at the hem
GOWN = [(46, 48), (64, 48), (65, 58), (66, 68), (69, 80), (72, 88), (38, 88), (41, 80), (44, 68), (45, 58)]
GOWN_FOLDS = [[(48, 60), (45, 74), (42, 88)], [(54, 62), (52, 76), (51, 88)], [(60, 60), (62, 74), (64, 88)]]
GOWN_INK = [70, 72, 68]
# the gold shoulder piece on her near shoulder, below the stole
PAULDRON = [(37, 50), (44, 50), (47, 53), (45, 58), (39, 58), (36, 55)]
PAULDRON_LINES = [[(38, 54), (45, 55)]]
# her bare arms below the stole, her hands at her sides
ARM_NEAR = [(44, 52), (43, 57), (42, 61)]
ARM_FAR = [(67, 52), (68, 57), (69, 61)]
HAND = """
SS
SSs
Sss
.s.
"""


# its edges in soft tufts, a hand-set rise (0 to 2 px) for each column along its top and its foot; light in soft
# patches along its top, coral, and in shade toward its foot, a few dark strands where the feathers part
STOLE_X = 37
TOP_TUFTS = "0120102101201021012010210120102101201021"
FOOT_TUFTS = "1021201021012012102101201210201201021012"
STRANDS = [[(42, 46), (41, 49)], [(48, 47), (47, 50)], [(53, 48), (52, 51)], [(64, 48), (65, 51)], [(70, 47), (71, 50)],
           [(45, 44), (44, 46)], [(60, 46), (61, 48)]]


def stole(o=(0, 0)):
    """The feather stole, fluffy: its outline tufted, soft light along its top, deep coral toward its foot."""
    g = B.new()
    top = dict(zip(range(STOLE_X, STOLE_X + 40), [int(c) for c in TOP_TUFTS]))
    foot = dict(zip(range(STOLE_X, STOLE_X + 40), [int(c) for c in FOOT_TUFTS]))
    a = B.poly_pts(STOLE_TOP + STOLE_FOOT[::-1])
    cols = {}
    for x, y in a:
        cols.setdefault(x, []).append(y)
    for x, ys in cols.items():
        t0, t1 = min(ys) - top.get(x, 0), max(ys) + foot.get(x, 0)
        for y in range(t0, t1 + 1):
            d0, d1 = y - t0, t1 - y
            if d0 == 0 or (d0 == 1 and (x + y) % 3):
                k = "L"
            elif d0 <= 3 and (x * 3 + y) % 4 == 0:
                k = "L"
            elif d1 == 0 and foot.get(x, 0) == 0:
                k = "#"              # the parting between the tufts of its foot
            elif d1 <= 1 or (d1 == 2 and (x + y) % 2):
                k = "r"
            else:
                k = "R"
            g[y + o[1]][x + o[0]] = k
    for ln in STRANDS:
        K.polyline(g, mv(ln, o), "r", where={"R", "L"})
    return g


GOWN_A_INK = [70, 72, 70]
GOWN_RAMP = ("Y", "y", "d", "h")


def body(gown=GOWN, folds=GOWN_FOLDS, o=(0, 0), sweep=0.0, ink=GOWN_INK):
    g = locks(BACK_LOCKS, o, sweep)
    over(g, drape(gown, folds, 48, 88, GOWN_RAMP, ink, hem=88, deep_right=0.2, grad=0.5))
    for arm, at in ((ARM_NEAR, (40, 60)), (ARM_FAR, (68, 60))):
        over(g, stroke(mv(arm, o), 4, "S", "L", "s"))
        over(g, patch(B.new(), at[0] + o[0], at[1] + o[1], HAND))
    over(g, part(mv(PAULDRON, o), "Y", [("y", mv([(38, 55), (46, 55), (45, 58), (39, 58)], o))],
                 [("d", mv(ln, o)) for ln in PAULDRON_LINES]))
    over(g, stole(o))
    return g


# ================================================================ idle (stance: evil bishop 0; standing square)
def idle():
    g = body()
    over(g, head())
    return K.finish(g, [(38, 80), (36, 82), (40, 78)])


# ================================================================ attack (stance: evil bishop 3; leaning forward)
# she leans hard forward to spit: head and shoulders thrust toward the heroes, her lips parted on a gout of fire, her
# hair and the gown's hem swept back behind her
LEAN = (5, 3)
# the attack keeps pass 1's harder look (brows down toward her nose, eyes wide), her lips parted on the fire
FACE_SPIT = """
........LLLL......
.....LLLLLLLL.....
....LLLLLLLLL.....
...SLLLLLLLLLL....
..SShhhLLLLhhL....
..SLLLLhLLhLLLL...
..SL######L###L...
..SL#WWQ#LL#WQ#...
..sSsssSLLLssLL...
..sSSLLLLLLLLLLL..
..sSSLLLLLLLLsL...
..sSSSLLLLLLsL....
..sSSSLLLLEEEL....
..sSSSSLLLEhhh....
..sSSSSLLLLEEE....
...sSSSSLLLLsS....
....sSSSSLLLL.....
......sSSSSLs.....
........ssss......
"""
GOWN_A = [(51, 50), (69, 50), (70, 60), (70, 70), (70, 80), (71, 88), (32, 88), (36, 80), (41, 70), (46, 60)]
GOWN_A_FOLDS = [[(52, 60), (44, 74), (38, 88)], [(58, 62), (53, 76), (49, 88)], [(64, 60), (63, 74), (62, 88)]]
# the gout of fire leaving her lips: white-hot at her mouth, widening toward the heroes through gold and orange to a
# red rim, its leading edge in tongues
FIRE_AT = (70, 31)
FIRE = """
...........R.R...
.......RRRORRORR.
....RRROOOYOOYOR.
WWYYYYWWWYYYYOOR.
.WWWWWWWYYYOOOR..
....RRROOYYOOR.R.
.......RRROORR...
...........R.....
"""


def attack():
    g = body(GOWN_A, GOWN_A_FOLDS, LEAN, sweep=4, ink=GOWN_A_INK)
    over(g, head(FACE_SPIT, LEAN, sweep=4))      # her hair swept back by the lunge
    over(g, patch(B.new(), FIRE_AT[0], FIRE_AT[1], FIRE))
    return K.finish(g, [(34, 80), (32, 82), (36, 78)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("azirssa", frames, PAL)
