"""Sylvarie's attack-scene sprite (96x96), pass 3 (DRAFT, not wired; D-426, D-431): the witch of fight 1, with Arcane
Bolt, Hold and Celestial Storm (Vessan's three). Drawn from the user's painting of her (tools/art-portrait/paintings/
sylvarie.png; it leads, D-172): an elf woman with long silver hair swept back from her brow, lavender in its shade;
long pointed ears with pink at their tips; a warm face, dark eyes and dark brows, full pink lips; a pale robe with a
high wrapped collar; a small grey-blue head on her left shoulder. The body the painting doesn't show comes from her
approved map sprite (tools/art-map/npc_sylvarie.py, D-441): the robe to the floor with wide sleeves, her hair to her
waist down her back. Shining Force II's dark madam (enemies/dark-madam.png, battle frames 0 and 1) gives only the
scale and the stance: standing tall at idle, the arms flung out in the cast. Facing right, as SF2's enemies stand;
the export mirrors it. Method: ch3_bkit.py (Chapter 2's).

Pass 2 (sent back on pass 1: the painting should lead): the hair, the face and the robe drawn again. The hair is
silver-white with lavender in its shade, swept back off her brow so the hairline shows, and falls behind her shoulders
in locks with highlights. The face is placed pixel by pixel: dark brows, each eye a dark lid over its white and a dark
iris with a highlight, the nose, closed full pink lips, warm shade down the cheek and jaw; her chin lifted a little.
The robe is shaded by hand-placed folds (drape()), cream lit from above and teal-grey in the folds, grained where one
shade turns into the next; heavy folds in the wide sleeves; the painting's high collar wrapped round her throat.

Pass 3 (pass 2 passed but for the face, which read older and harder than the painting): the face only. The nose is
shorter, the jaw and chin smaller and rounder, the cheek fuller, the eyes a touch bigger under a lash line; the lips
and the upward look are kept. With the smaller chin a little of her throat shows above the collar.

    python3 -I ch3_sylvarie.py                    # writes out/ch3-sylvarie-battle.png
    python3 -I ch3_sylvarie.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch3_bkit as K  # noqa: E402
from ch3_bkit import over, part, stroke, patch, mv  # noqa: E402

# 15 colours, ink included, on the Mega Drive's 8 levels: the painting's silver hair in three steps over its white
# shine (the shine also the robe's light), her warm skin in three, the pink of her ears and lips, her dark eyes, the pale
# robe in cream with its teal shade in two, the grey-blue head on her shoulder, and the arcane bolt's violet.
PAL = {
    "#": 0x000000,
    "W": 0xEEEEEE,  # the hair's shine; the robe's light; the bolt's heart
    "H": 0xCCCCEE,  # silver hair
    "h": 0xAAAACC,  # silver hair, lavender shade
    "v": 0x6666AA,  # silver hair, deep shade
    "S": 0xEECCAA,  # skin
    "s": 0xCC8888,  # skin, shade
    "E": 0xEE8888,  # pink: the tips of her ears, her lips
    "e": 0x664444,  # her dark eyes and brows
    "d": 0xAA6666,  # skin, deep warm shade: under her jaw, the parting of her lips
    "R": 0xEEEECC,  # the pale robe, cream
    "r": 0xAACCCC,  # the robe, teal shade
    "t": 0x6688AA,  # the robe, deep shade; the grey-blue head's light
    "G": 0x446688,  # the grey-blue head on her shoulder
    "A": 0xAA88EE,  # the arcane bolt, violet
}
BASE_FRAMES = {"idle": (K.ENEMIES + "dark-madam", 0), "attack": (K.ENEMIES + "dark-madam", 1)}
NAME = "Sylvarie"
NOTE = [
    "D-426, D-431: the witch of fight 1 (Sylvarie's hall): Arcane Bolt, Hold and Celestial Storm (Vessan's three); beating her restores her to her senses.",
    "From the user's painting: an elf woman, long silver hair swept back (lavender in its shade), long ears pink at the tips, a warm face, dark eyes and brows,",
    "full pink lips, a pale robe with a high wrapped collar, the small grey-blue head on her left shoulder. From her map sprite: the robe to the floor, wide",
    "sleeves, her hair to her waist. Idle: standing tall, her hands folded in her sleeves. Attack (Arcane Bolt): her hand flung out, violet light at her palm.",
    "Pass 2: hair silver-white, swept back off the brow, in locks with highlights; the face drawn again (brows, eyes with highlights, nose, closed lips,",
    "warm shade on cheek and jaw, chin lifted); the robe in folds, cream lit from above, teal-grey in the folds; heavy sleeve folds; the high wrapped collar.",
    "Pass 3, the face only: a shorter nose, a smaller, rounder jaw and chin, a fuller cheek, the eyes a touch bigger under a lash line; lips and gaze kept.",
]
GUESSES = [
    "The attack shows Arcane Bolt, her first spell, as the cast: violet arcane light bursting at her open palm (the bolt itself is the effect's to draw).",
    "The grey-blue head on her left shoulder drawn as a small serpent's head with a dark eye, its body hidden behind her (the painting shows only the head).",
    "Her hands folded inside her wide sleeves at idle; the robe's cream with a teal shade, as on her map sprite.",
    "Pass 2: her eyes look a little up in both frames (the painting's gaze); the far eye and far brow drawn narrow, as the face is turned three-quarters.",
    "Pass 2: the raised arm crosses the lower collar in the cast; the head on her shoulder looks out past her forearm there.",
]


# ================================================================ the head (pass 2: drawn again from the painting)
# The hair behind her head and down her back to her waist, in locks lit from the upper left; the hair over her crown,
# swept back off her brow so the hairline shows; her face, turned three-quarters and lifted a little; her long ear.
# her hair down her back, in three locks laid back to front, each lit along its upper left, lavender in its shade
LOCKS = [
    # (outline, lit band, shade band, a strand of shine, a strand of deep shade)
    ([(44, 17), (48, 21), (46, 32), (44, 44), (42, 54), (38, 63), (38, 55), (40, 44), (41, 32), (41, 22)],
     [(44, 17), (46, 21), (44, 30), (42, 40), (41, 40), (42, 26)], [(43, 44), (41, 54), (38, 63), (39, 52), (41, 46)],
     [(44, 22), (43, 32), (42, 42)], [(44, 40), (42, 50), (40, 58)]),
    ([(48, 21), (53, 25), (51, 36), (49, 46), (46, 55), (43, 62), (42, 54), (44, 44), (46, 32)],
     [(48, 21), (51, 24), (48, 34), (46, 42), (45, 40), (47, 28)], [(48, 44), (46, 52), (43, 62), (44, 50)],
     [(49, 25), (47, 34), (46, 42)], [(49, 40), (47, 48), (45, 56)]),
    ([(53, 26), (56, 30), (56, 37), (53, 43), (50, 50), (47, 56), (47, 48), (49, 40), (51, 32)],
     [(53, 26), (55, 29), (52, 36), (50, 42), (49, 40), (51, 31)], [(52, 42), (50, 48), (47, 56), (48, 46)],
     [(53, 31), (51, 38)], [(52, 40), (49, 48)]),
]


def hair_back(lift=(0, 0)):
    """The locks down her back; `lift` sweeps their tips back (the cast)."""
    g = B.new()
    for outline, lit, shade, shine, deep in LOCKS:
        def bend(pts):      # the tops ride down with the head (HO); the tips sweep with `lift`
            return [(x + round(lift[0] * max(0, y - 40) / 22),
                     y + min(3, round(3 * max(0, 50 - y) / 30)) + round(lift[1] * max(0, y - 40) / 22))
                    for x, y in pts]
        over(g, part(bend(outline), "H", [("W", bend(lit)), ("h", bend(shade))],
                     [("W", bend(shine)), ("v", bend(deep)), ("#", bend(deep[1:]))]))
    return g


HAIR_TOP = [(65, 17), (64, 15), (61, 13), (56, 12), (50, 12), (45, 14), (42, 17), (41, 22), (46, 24), (51, 23),
            (55, 24), (56, 22), (57, 19), (60, 18), (63, 17)]
TOP_LIT = [[(59, 13), (52, 12), (47, 14), (43, 17), (45, 17), (49, 15), (55, 14)]]
TOP_STRANDS_W = [[(61, 14), (56, 13)], [(53, 15), (48, 16), (45, 19)]]
TOP_STRANDS_h = [[(63, 16), (59, 14), (55, 14)], [(61, 18), (56, 16), (50, 16), (46, 18)],
                 [(57, 19), (52, 19), (47, 20), (44, 23)]]
TOP_STRANDS_v = [[(52, 20), (48, 22), (45, 24)], [(50, 18), (46, 20), (43, 22)]]
TOP_STRANDS_INK = [[(49, 20), (46, 22), (44, 24)]]

# her face, every pixel placed by hand (x 54 to 71, y 17 to 35): the forehead high under the swept-back hair; dark
# brows; each eye under a lash line, the white of the eye, a dark iris with a highlight, the lower lid shaded; a short
# nose in profile, its nostril and the shade under it; closed full pink lips, their parting dark, set in from the
# profile; a soft, round jaw and small chin, the warm shade down the side of her face by the ear and along her jaw.
# Pass 3 (sent back on pass 2 as reading older and harder than the painting): the nose shortened, the jaw and chin
# made smaller and rounder, the cheek filled, the eyes a touch bigger under a lash line; the lips and the gaze kept.
FACE_ART = """
........SSSS......
.....SSSSSSSS.....
....SSSSSSSSS.....
...SSSSSSSSSSS....
..SSeeeeSSSeeS....
..SeSSSSSSSSSSS...
..######SS###SS...
..SWeWe#SS#WeSS...
..SseeesSSSeeSS...
..sSSSSSSSSSSSSS..
..sSSSSSSSSSdsS...
..sSSSSSSSSSsS....
..sSSSSSSdEES.....
..sSSSSSeeeeS.....
..sSSSSSSEEES.....
...sSSSSSssS......
....sSSSSSSSS.....
......sSSSSSs.....
........sddd......
"""
FACE_AT = (54, 17)
EAR = [(56, 26), (52, 24), (48, 22), (44, 20), (43, 20), (45, 23), (48, 26), (51, 29), (54, 32), (56, 33)]
EAR_SHADE = [[(55, 28), (51, 26), (47, 23), (49, 26), (52, 29), (55, 31)]]
EAR_TIP = [[(43, 20), (46, 21), (46, 23), (44, 22)]]


HO = (0, 3)     # the head sits 3 px lower than it is drawn above, on her shoulders, keeping pass 1's height


def head(o=HO):
    g = patch(B.new(), FACE_AT[0] + o[0], FACE_AT[1] + o[1], FACE_ART)
    # the hair over her crown is laid with no ink at its front edge, so the hairline reads as hair on skin
    top = part(mv(HAIR_TOP, o), "H", [("W", mv(p, o)) for p in TOP_LIT],
               [("W", mv(ln, o)) for ln in TOP_STRANDS_W] + [("h", mv(ln, o)) for ln in TOP_STRANDS_h] +
               [("v", mv(ln, o)) for ln in TOP_STRANDS_v] + [("#", mv(ln, o)) for ln in TOP_STRANDS_INK])
    for y in range(B.N):
        for x in range(B.N):
            if top[y][x] != ".":
                g[y][x] = top[y][x]
    over(g, part(mv(EAR, o), "S", [("s", mv(p, o)) for p in EAR_SHADE] + [("E", mv(p, o)) for p in EAR_TIP]))
    return g


# ================================================================ the body
def x_at(line, y):
    """Where a hand-drawn fold line crosses row y (None above or below it)."""
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        if min(ay, by) <= y <= max(ay, by):
            return ax if ay == by else ax + (y - ay) * (bx - ax) / (by - ay)
    return None


DARKER = {"W": "R", "R": "r", "r": "t", "t": "t"}


def drape(pts, folds, top, bottom, ink_from=(), deep_right=0.2, hem=None, grad=0.38, lift=0.12, shadow=()):
    """Cloth lit from the upper left, shaded by hand-placed folds. Each fold is a valley: right of it the cloth turns
    to the light (lit, then its ridge), then away from it (teal shade, deepest just before the next valley). The cloth
    darkens toward its foot and on its far (right) side. A fold's line is deep shade, or ink below `ink_from[i]`;
    `hem` notches the bottom row where each fold ends; `shadow` is where something laid over it casts its shade (one
    step darker)."""
    g = B.new()
    body = B.poly_pts(pts)
    rows = {}
    for x, y in body:
        rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        xl, xr = min(xs), max(xs)
        cuts = sorted(c for c in (x_at(f, y) for f in folds) if c is not None and xl < c < xr)
        bounds = [xl - 0.5] + cuts + [xr + 0.5]
        down = lift - grad * (y - top) / max(1, bottom - top)
        for x in xs:
            i = max(j for j in range(len(bounds) - 1) if bounds[j] <= x + 0.01)
            a, b = bounds[i], bounds[i + 1]
            u = (x - a) / max(1.0, b - a)
            v = (0.82 if u < 0.18 else 1.0 if u < 0.5 else 0.66 if u < 0.76 else 0.42) + down
            if i == 0:
                v += 0.06
            if i == len(bounds) - 2:
                v -= deep_right
            # a checker of the two tones where one shade turns into the next, as SF2 grains its cloth
            v += 0.05 if (x + y) % 2 else -0.05
            g[y][x] = "W" if v >= 0.95 else "R" if v >= 0.6 else "r" if v >= 0.36 else "t"
    for n, f in enumerate(folds):
        lim = ink_from[n] if n < len(ink_from) else 999
        for (ax, ay), (bx, by) in zip(f, f[1:]):
            for x, y in B.line_pts(ax, ay, bx, by):
                if (x, y) in body:
                    g[y][x] = "#" if y >= lim else "t"
    for sh in shadow:
        for x, y in B.poly_pts(sh) & body:
            g[y][x] = DARKER.get(g[y][x], g[y][x])
    if hem is not None:
        for f in folds:
            x = x_at(f, hem)
            if x is not None and (round(x), hem) in body:
                g[hem][round(x)] = "."
    return g


# the pale robe to the floor, slim, flaring a little to its hem; lit from above, the folds falling from her waist
ROBE = [(49, 45), (56, 42), (64, 42), (68, 46), (68, 56), (69, 66), (71, 76), (73, 85), (74, 88), (40, 88), (41, 80),
        (43, 68), (45, 56), (46, 49)]
ROBE_FOLDS = [[(47, 58), (45, 74), (43, 88)], [(53, 74), (51, 88)], [(58, 76), (58, 88)], [(63, 70), (64, 80), (65, 88)],
              [(67, 52), (68, 66), (70, 88)], [(48, 81), (47, 88)], [(55, 82), (55, 88)], [(62, 81), (62, 88)]]
ROBE_INK = [62, 76, 78, 72, 62, 0, 0, 0]
# the shade her near sleeve casts on the robe, below it and to the right
SLEEVE_SHADOW = [(51, 76), (56, 78), (60, 75), (63, 70), (65, 65), (67, 61), (70, 62), (70, 72), (66, 80), (58, 82),
                 (51, 79)]
# the attack: the hem swept back by the spell
ROBE_A = [(49, 45), (56, 42), (64, 42), (68, 46), (68, 56), (69, 66), (71, 76), (73, 85), (74, 88), (34, 88), (37, 81),
          (41, 70), (44, 58), (46, 49)]
ROBE_A_FOLDS = [[(46, 56), (41, 72), (37, 88)], [(51, 62), (47, 76), (44, 88)], [(56, 64), (53, 76), (51, 88)],
                [(61, 64), (60, 88)], [(66, 58), (68, 72), (69, 88)], [(42, 81), (40, 88)], [(57, 81), (56, 88)],
                [(65, 80), (65, 88)]]
ROBE_A_INK = [58, 64, 66, 68, 58, 0, 0, 0]
# the shade her fallen sleeve casts on the robe below it
SLEEVE_A_SHADOW = [(50, 58), (53, 63), (58, 65), (63, 60), (67, 53), (69, 54), (68, 62), (62, 68), (54, 68), (49, 63)]


def robe(attack=False):
    if attack:
        return drape(ROBE_A, ROBE_A_FOLDS, 42, 88, ROBE_A_INK, hem=88, deep_right=0.12, shadow=[SLEEVE_A_SHADOW])
    return drape(ROBE, ROBE_FOLDS, 42, 88, ROBE_INK, hem=88, deep_right=0.12, shadow=[SLEEVE_SHADOW])


# the painting's high collar, wrapped round her throat up under her jaw: two turns of the cloth, each lit along its
# top and shaded under its edge
COLLAR = [(54, 37), (58, 39), (63, 40), (67, 40), (69, 42), (69, 45), (66, 48), (60, 49), (54, 48), (51, 46), (52, 41)]
COLLAR_LIT = [[(54, 37), (58, 39), (63, 40), (60, 41), (55, 41), (52, 42)], [(52, 45), (58, 45), (64, 44), (59, 46)]]
COLLAR_SHADE = [[(66, 41), (69, 42), (69, 45), (66, 48), (64, 47), (66, 44)], [(56, 43), (62, 43), (67, 42), (62, 44)],
                [(54, 48), (60, 49), (64, 48), (58, 47)]]
COLLAR_INK = [[(53, 43), (58, 42), (63, 42), (68, 41)], [(53, 47), (59, 47), (66, 46)]]
NECK = [(57, 36), (64, 36), (65, 41), (57, 41)]


def collar(o=(0, 2)):
    # her throat, lit below the shade under her chin (pass 3: shown now the chin is smaller)
    g = part(mv(NECK, o), "S", [("s", mv([(57, 36), (64, 36), (64, 37), (59, 37), (59, 41), (57, 41)], o))])
    over(g, part(mv(COLLAR, o), "R", [("W", mv(p, o)) for p in COLLAR_LIT] + [("r", mv(p, o)) for p in COLLAR_SHADE],
                 [("#", mv(ln, o)) for ln in COLLAR_INK]))
    return g


# the small grey-blue head on her left shoulder, a serpent's, its snout toward the heroes
FAMILIAR = [(64, 49), (66, 46), (70, 44), (74, 44), (76, 45), (77, 47), (75, 49), (69, 50)]
FAMILIAR_LIT = [[(66, 46), (70, 44), (74, 44), (76, 45), (71, 46), (67, 48)]]


def familiar(o=(0, 0)):
    g = part(mv(FAMILIAR, o), "G", [("t", mv(p, o)) for p in FAMILIAR_LIT], [("#", mv([(73, 48), (76, 48)], o))])
    patch(g, 72 + o[0], 45 + o[1], "#W")
    return g


# her near arm in its wide sleeve: the upper arm down from the shoulder, the forearm across her to the hands folded
# before her, the sleeve's wide mouth hanging below it in heavy folds
SLEEVE = [(46, 47), (51, 44), (56, 46), (57, 51), (59, 55), (64, 55), (67, 57), (67, 61), (65, 64), (63, 69), (60, 74),
          (56, 77), (52, 76), (49, 71), (47, 64), (45, 56)]
SLEEVE_FOLDS = [[(49, 50), (48, 58), (50, 66), (53, 75)], [(53, 55), (53, 64), (55, 76)], [(57, 58), (58, 66), (58, 75)],
                [(61, 60), (61, 68), (60, 73)]]
SLEEVE_INK = [54, 58, 60, 62]
CREASE = [(48, 57), (53, 59), (58, 59)]     # the elbow's crease across the sleeve
CUFF = [(59, 61), (62, 58), (64, 59), (63, 62), (60, 63)]   # the sleeve's mouth, dark inside
HANDS = """
SSs
SSss
.ss
"""


# ================================================================ idle (stance: dark madam 0; standing tall)
def idle():
    g = B.new()
    over(g, hair_back())
    over(g, robe())
    sl = drape(SLEEVE, SLEEVE_FOLDS, 44, 77, SLEEVE_INK, deep_right=0.1, grad=0.6, lift=0.2)
    K.polyline(sl, CREASE, "#", where={"W", "R", "r"})
    B.fill(sl, B.poly_pts(CUFF), "t")
    over(g, sl)
    over(g, patch(B.new(), 64, 58, HANDS))      # her hands, folded, out of the cuff
    over(g, collar())
    over(g, familiar())
    over(g, head())
    return K.finish(g, [(38, 76), (36, 78), (40, 74)])


# ================================================================ attack (stance: dark madam 1; the cast)
# the raised arm (Vessan's cast, as Arcane Bolt is his): the wide sleeve fallen back to the elbow, its mouth hanging
# from her raised arm in heavy folds, the forearm bare, the hand open with the fingers spread, violet light at the palm
SLEEVE_A = [(46, 48), (52, 46), (60, 46), (66, 43), (71, 44), (70, 48), (67, 53), (63, 59), (58, 63), (53, 61), (50, 57),
            (47, 53)]
SLEEVE_A_FOLDS = [[(64, 47), (61, 53), (58, 61)], [(60, 47), (56, 54), (54, 60)], [(55, 48), (51, 54)],
                  [(68, 46), (65, 52), (62, 58)]]
SLEEVE_A_INK = [48, 49, 49, 47]
D = (6, 0)
HAND_A = K.mv([(70, 30), (74, 28), (77, 30), (77, 34), (74, 36), (71, 35)], D)
FINGERS_A = [K.mv(f, D) for f in [[(72, 29), (71, 25), (70, 23)], [(74, 28), (75, 24), (75, 22)],
                                  [(76, 29), (78, 26), (79, 24)], [(77, 32), (80, 31), (82, 30)]]]
LIGHT_AT = (86, 27)
RAYS = [K.mv(r, D) for r in [[(82, 27), (88, 26)], [(81, 24), (86, 19)], [(79, 22), (80, 16)], [(82, 30), (88, 33)],
                             [(77, 23), (74, 17)], [(80, 31), (84, 37)]]]


def arcane(g):
    """The arcane light at her palm: a violet disc round a white heart, and violet rays, white at their roots."""
    x, y = LIGHT_AT
    for ln in RAYS:
        K.polyline(g, ln, "A")
        K.polyline(g, ln[:1] + [((ln[0][0] + ln[1][0]) // 2, (ln[0][1] + ln[1][1]) // 2)], "W")
    B.fill(g, B.ellipse_pts(x, y, 4, 4), "A")
    B.fill(g, B.ellipse_pts(x, y, 2, 2), "W")
    return g


def attack():
    g = B.new()
    over(g, hair_back(lift=(-4, -1)))     # her hair lifted behind her by the spell
    over(g, robe(attack=True))
    over(g, collar())
    over(g, head())
    # the raised arm comes forward across her, in front of her collar; the head on her shoulder looks out past it
    over(g, drape(SLEEVE_A, SLEEVE_A_FOLDS, 40, 63, SLEEVE_A_INK, deep_right=0.1, grad=0.6, lift=0.2))
    over(g, familiar((3, -1)))
    arm = stroke([(68, 45), (78, 33)], 4, "S", "W", "s")
    over(arm, part(HAND_A, "S", [("s", [(74, 36), (77, 34), (77, 32), (73, 34)])]))
    for f in FINGERS_A:
        over(arm, stroke(f, 2, "S"))
    over(g, arm)
    light = B.new()
    arcane(light)
    over(g, light)
    return K.finish(g, [(34, 78), (32, 80), (36, 76)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("sylvarie", frames, PAL)
