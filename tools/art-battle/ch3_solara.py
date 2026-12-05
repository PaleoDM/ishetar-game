"""Solara's attack-scene sprite (96x96), pass 2 (DRAFT, not wired; D-426, D-432): the witch of fight 2 (Solara's
sanctum), the damage caster, with Sacred Flame and Celestial Storm. Drawn from the user's painting of her (tools/
art-portrait/paintings/solara.png; it leads, D-172): an old sun elf, her face long and lined, bronze skin, heavy lids
painted blue and blue lips, a stern mouth; a crown of light; white hair to her shoulders with a pale-blue streak on
her left; her long pointed ear; a pale-blue mantle with a tall, stiff collar standing behind her head; red stoles
edged in gold over a gold tunic with a sun medallion; her left hand in a black fingerless glove, blue nails, an orb
of light held up above it. The body the painting doesn't show comes from her approved map sprite (tools/art-map/
npc_solara.py, D-442): the purple robe to the floor below the medallion, the mantle falling to her calves, the orb
raised in her left hand. Shining Force II's high priest (enemies/high-priest.png, battle frames 0 and 2) gives only
the scale and the stance: standing square in his robes at idle, one arm raised high in the cast. Facing right, as
SF2's enemies stand; the export mirrors it. Method: ch3_bkit.py (Chapter 2's), the face placed pixel by pixel.

Pass 2 (the face and the hair; the costume, the crown, the poses and the size kept): the face drawn again by hand,
turned three-quarters toward the heroes, long and narrow to a pointed chin, the blue lids over dark, narrowed eyes,
a long nose, thin down-turned blue lips, a few soft lines, her long neck showing; the hair a warm cream-white apart
from the collar's cool blue, swept back under the crown, in waves past her ear and over the collar to her shoulders,
heaviest on her far side, the pale-teal streak one lock in it.

    python3 -I ch3_solara.py                    # writes out/ch3-solara-battle.png
    python3 -I ch3_solara.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch3_bkit as K  # noqa: E402
from ch3_bkit import over, part, stroke, patch, mv, drape  # noqa: E402

# 15 colours, ink included, on the Mega Drive's 8 levels, from the painting and her map sprite: the light (the crown's
# points, the orb's heart, the gold's shine; also her warm white hair), gold in two, the hair's warm shade, the pale
# blue of the mantle, collar and streak in two, bronze skin in three, the blue of her lids, lips and nails, the red stoles in two,
# the purple robe in two. Her black glove is ink, lit in the mantle's blue.
PAL = {
    "#": 0x000000,
    "W": 0xEEEECC,  # her warm white hair; light: the crown's points, the orb's heart, the medallion's shine
    "Y": 0xEEAA44,  # gold: the crown, the tunic, the stoles' edges, the orb's glow
    "y": 0xAA6622,  # gold, shade
    "H": 0xCCCCAA,  # her hair's warm shade
    "C": 0xAACCEE,  # pale blue: the mantle, the high collar, the streak in her hair
    "c": 0x6688CC,  # pale blue, shade; the glove's sheen
    "L": 0xCC8866,  # bronze skin, lit
    "S": 0xAA6644,  # bronze skin
    "s": 0x664422,  # bronze skin, shade; the lines of her face
    "B": 0x4466CC,  # blue: her lids, her lips, her nails
    "R": 0xCC2222,  # the red stoles
    "r": 0x882222,  # the stoles in shade
    "P": 0x6644AA,  # the purple robe
    "p": 0x442266,  # the robe in shade
}
BASE_FRAMES = {"idle": (K.ENEMIES + "high-priest", 0), "attack": (K.ENEMIES + "high-priest", 2)}
NAME = "Solara"
NOTE = [
    "D-426, D-432: the witch of fight 2 (Solara's sanctum), the damage caster: Sacred Flame and Celestial Storm; beating her restores her to her senses.",
    "From the user's painting: an old sun elf, a long lined face, bronze skin, blue lids and blue lips; a crown of light; white hair to her shoulders, a",
    "pale-blue streak on her left; a pale-blue mantle with a tall stiff collar; red stoles edged in gold over a gold tunic with a sun medallion; a black",
    "fingerless glove, blue nails, an orb of light above her hand. From her map sprite: the purple robe to the floor, the mantle to her calves.",
    "Idle: standing square, the orb held up in her left hand, as she walks on the map. Attack (Sacred Flame): the orb raised high, blazing.",
    "Pass 2, the face and the hair: the face turned three-quarters to the heroes, long and narrow to a pointed chin; heavy blue lids over dark, narrowed",
    "eyes, the far one narrower; a long nose; thin, down-turned blue lips with a dark line between; soft lines only; her long neck to the collar. The hair",
    "warm cream-white, swept back under the crown, in waves past her ear and over the collar to her shoulders, heaviest on her far side, the teal streak one lock.",
]
GUESSES = [
    "The attack shows Sacred Flame, her free attack, as the orb raised high and blazing with light (the flame on the target is the effect's to draw).",
    "Her right arm hangs inside the mantle at her side, unseen (the painting shows only her left hand).",
    "Her long gloved forearm: the painting shows the glove at her wrist; the forearm is drawn black to the elbow, where the pale-blue sleeve falls.",
    "Her eyes narrowed under the heavy blue lids, the near one with a glint of white so it reads open, looking toward the heroes.",
    "The lines of age kept to three soft ones in the skin's mid tone (brow, under the near eye, nose to mouth); the line between the lips is ink.",
    "Her far-side hair shows from the temple to the shoulder past her far cheek, behind her nose; the streak is drawn in the collar's pale blue (the palette is full).",
    "With the hair's warm shade taking the old white (H), the mantle's lit tone is gone; its deepest folds take the lid blue instead, so the folds still read.",
    "Her bronze a shade deeper than on her map sprite, to match the painting's face at this size.",
]


# ================================================================ the head (pass 2: drawn again from the painting)
# her face, every pixel placed by hand (x 49 to 61, y 17 to 35), turned three-quarters toward the heroes as in the
# painting: a long, narrow face tapering to a pointed chin, lit from the front and the orb, its side toward her ear in
# shade; a soft line across the brow; soft brows; on each eye the heavy lid painted blue over a dark, narrowed eye,
# the far one narrower; a soft line under the near eye; a lit cheekbone over a hollow in shade; a long nose, its
# ridge lit and shade down its near side, its tip just past her cheek; a line from nose to mouth; thin blue lips
# turned down, a darker line between them; the jaw shaded down to the chin
FACE_ART = """
...LLLLLLLLL...
..SLLLLLLLLLL..
.SSLLLLLLLLLL..
.SSLLSSSLLLLL..
.SSLLLLLLLLLL..
.SSLSSSSLLLSL..
.SSBBBBBLLBBL..
.SSSLW##LLs#L..
.SSLSSSLLSLLL..
.SSLLLLLLSLLL..
.SSSLLLLLSLLLL.
.sSSSSLLLSssLL.
..sSSSLLSLsss..
..sSSSSLSLBBB..
...sSSLSs####..
...sSSLSssBBB..
....sSSSLLLL...
.....sSSLLL....
.......sSSL....
"""
FACE_AT = (48, 17)
# her long neck, in shade under her jaw
NECK = [(51, 31), (57, 34), (57, 41), (51, 41)]
NECK_SHADE = [[(51, 31), (57, 34), (57, 36), (51, 38)]]
# her hair, a warm cream-white: swept back under the crown, then falling in loose waves past her ear and over her
# collar to her shoulders, heaviest on her far side, the pale-teal streak one lock in it
HAIR_TOP = [(62, 18), (63, 15), (61, 13), (55, 12), (50, 12), (46, 14), (44, 16), (46, 18), (48, 18), (51, 17), (55, 17),
            (59, 17)]
TOP_WAVES = [[(61, 16), (58, 16)], [(48, 16), (45, 17)]]
HAIR_BACK = [(46, 13), (44, 16), (43, 21), (43, 27), (44, 32), (42, 37), (43, 42), (41, 46), (44, 48), (47, 46), (50, 47),
             (51, 42), (50, 35), (49, 29), (48, 22), (49, 17)]
BACK_SHADE = [[(48, 22), (49, 29), (50, 35), (51, 42), (50, 47), (48, 46), (48, 40), (48, 33), (47, 27)]]
BACK_WAVES = [[(45, 18), (44, 23), (45, 28), (46, 33), (44, 38), (45, 43), (43, 47)]]
BACK_INK = [[(46, 37), (46, 43)]]
HAIR_FAR = [(60, 14), (63, 15), (66, 18), (67, 22), (69, 26), (68, 30), (70, 34), (69, 38), (71, 42), (70, 46), (67, 48),
            (64, 46), (61, 47), (58, 44), (57, 39), (59, 35), (60, 30), (61, 25), (61, 19)]
FAR_SHADE = [[(57, 39), (59, 35), (60, 30), (62, 31), (61, 37), (61, 42), (61, 47), (58, 44)]]
FAR_WAVES = [[(68, 27), (69, 32), (68, 36), (70, 41), (69, 46)], [(62, 20), (62, 25)]]
FAR_INK = [[(67, 36), (68, 41)]]
STREAK = [(62, 16), (64, 17), (65, 21), (67, 26), (66, 31), (68, 36), (67, 42), (66, 42), (66, 37), (64, 32), (65, 27),
          (63, 22)]
STREAK_SHADE = [(63, 19), (64, 23), (65, 27), (64, 31), (66, 37), (66, 41)]
# her long ear, from behind her cheek up and back through her hair
EAR = [(49, 23), (45, 20), (41, 16), (39, 14), (40, 17), (43, 22), (47, 27), (49, 28)]
EAR_SHADE = [[(48, 25), (44, 21), (41, 17), (44, 22), (48, 27)]]
EAR_LIT = [[(49, 23), (45, 20), (41, 16), (39, 14)]]
# the crown of light: a gold band, its points white at the tips, the tallest in the middle
CROWN_BAND = [(47, 13), (62, 13), (62, 15), (47, 15)]
CROWN_POINTS = [(49, 11), (52, 10), (55, 9), (58, 10), (61, 11)]


def plain(g, p):
    """Lay a part with no ink ring: hair over hair, or over skin at the hairline."""
    for y in range(B.N):
        for x in range(B.N):
            if p[y][x] != ".":
                g[y][x] = p[y][x]
    return g


def head():
    g = part(HAIR_BACK, "W", [("H", p) for p in BACK_SHADE], [("H", ln) for ln in BACK_WAVES] +
             [("#", ln) for ln in BACK_INK])
    over(g, part(HAIR_FAR, "W", [("H", p) for p in FAR_SHADE], [("H", ln) for ln in FAR_WAVES] +
                 [("#", ln) for ln in FAR_INK]))
    plain(g, part(STREAK, "C", [], [("c", STREAK_SHADE)]))
    over(g, part(NECK, "S", [("s", p) for p in NECK_SHADE]))
    over(g, part(EAR, "S", [("s", p) for p in EAR_SHADE], [("L", ln) for ln in EAR_LIT]))
    over(g, patch(B.new(), FACE_AT[0], FACE_AT[1], FACE_ART))
    # the hair over her crown is laid with no ink at its front edge, so the hairline reads as hair swept back off skin
    plain(g, part(HAIR_TOP, "W", [], [("H", ln) for ln in TOP_WAVES]))
    crown = part(CROWN_BAND, "Y", [], [("W", [(48, 13), (61, 13)])])
    for x, top_y in CROWN_POINTS:     # each point a sliver of light, gold at its foot
        B.fill(crown, B.poly_pts([(x - 1, 14), (x + 0.5, top_y), (x + 2, 14)]), "Y")
        B.fill(crown, set(B.line_pts(x, top_y, x, 13)), "W")
    over(g, crown)
    return g


# ================================================================ the body
# the tall stiff collar of her mantle, standing up behind her head on both sides, its inner face in shade
COLLAR_L = [(44, 40), (39, 34), (37, 26), (38, 21), (42, 25), (45, 32), (47, 37)]
COLLAR_R = [(59, 37), (62, 31), (65, 24), (68, 20), (68, 27), (66, 34), (62, 40)]


def collar():
    g = part(COLLAR_L, "C", [("c", [(42, 25), (45, 32), (47, 37), (44, 40), (43, 34), (41, 29)])])
    over(g, part(COLLAR_R, "C", [("c", [(59, 37), (62, 31), (65, 25), (64, 31), (62, 39)])]))
    return g


# the mantle over her shoulders, falling behind her to her calves in a few heavy folds
MANTLE = [(38, 44), (43, 39), (62, 39), (67, 43), (69, 52), (70, 66), (71, 78), (69, 85), (37, 85), (35, 78), (36, 66),
          (37, 52)]
MANTLE_FOLDS = [[(39, 50), (38, 66), (38, 84)], [(67, 52), (68, 68), (67, 84)]]
# the purple robe below the tunic, to the floor
ROBE = [(44, 58), (62, 58), (64, 72), (66, 88), (40, 88), (42, 72)]
ROBE_FOLDS = [[(48, 62), (46, 76), (45, 88)], [(53, 64), (53, 88)], [(58, 62), (60, 76), (61, 88)]]
ROBE_INK = [68, 70, 68]
# the gold tunic, the sun medallion on her breast and the rays of gold from it
TUNIC = [(47, 38), (51, 41), (56, 41), (59, 38), (60, 60), (46, 60)]     # cut low at the neck
MEDALLION = (53, 49)
RAYS = [[(53, 44), (53, 39)], [(49, 46), (48, 42)], [(57, 46), (58, 42)], [(53, 54), (53, 59)], [(49, 52), (48, 57)],
        [(57, 52), (58, 57)]]
# the red stoles over her shoulders and down her front, past the tunic, edged in gold on the outside
STOLE_L = [(42, 38), (47, 38), (47, 58), (46, 76), (42, 77), (43, 58)]
STOLE_R = [(59, 38), (64, 38), (63, 58), (63, 77), (60, 76), (59, 58)]


def body(mantle_pts=MANTLE, mantle_folds=MANTLE_FOLDS):
    g = drape(mantle_pts, mantle_folds, 39, 85, ("C", "C", "c", "B"), deep_right=0.1)
    over(g, collar())
    over(g, drape(ROBE, ROBE_FOLDS, 58, 88, ("P", "P", "p", "p"), ROBE_INK, hem=88))
    tunic = part(TUNIC, "Y", [("y", [(57, 38), (59, 38), (60, 60), (57, 60)]), ("W", [(48, 39), (51, 39), (48, 44)])],
                 [("y", ln) for ln in RAYS])
    B.fill(tunic, B.ellipse_pts(MEDALLION[0] + 0.5, MEDALLION[1] + 0.5, 4, 4), "#")
    B.fill(tunic, B.ellipse_pts(MEDALLION[0] + 0.5, MEDALLION[1] + 0.5, 3, 3), "Y")
    B.fill(tunic, B.ellipse_pts(MEDALLION[0] - 0.5, MEDALLION[1] - 0.5, 1.2, 1.2), "W")
    patch(tunic, MEDALLION[0] - 1, MEDALLION[1] - 1, """
.y.
yyy
.y.
""")
    over(g, tunic)
    for pts, edge, folds in ((STOLE_L, [(42, 38), (43, 58), (42, 77)], [[(45, 44), (45, 54), (44, 66), (44, 76)]]),
                             (STOLE_R, [(64, 38), (63, 58), (63, 77)], [[(61, 42), (61, 56), (61, 66), (61, 76)]])):
        st = drape(pts, folds, 38, 77, ("R", "R", "r", "r"), [62], deep_right=0.2)
        K.polyline(st, edge, "Y", where={"R", "r"})
        over(g, st)
    return g


# a hand held up, palm up, the fingers spread with her blue nails at their tips; the black fingerless glove at the
# palm and wrist, lit along its edge
HAND = """
.B.B.B.B.
.S.S.S.SB
.S.S.S.SS
.SSSSSSS.
#SSSSSSs.
.#######.
..#c###..
...###...
"""


def orb(g, at, r, blaze=False):
    """The orb of light: a gold sphere round a white heart, lit from within; blazing, with rays of light."""
    import math
    x, y = at
    if blaze:
        for a in range(0, 360, 30):
            dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
            n = r + (4 if a % 60 == 0 else 2)
            K.polyline(g, [(round(x + dx * (r + 1)), round(y + dy * (r + 1))), (round(x + dx * n), round(y + dy * n))],
                       "Y")
            g[round(y + dy * (r + 1))][round(x + dx * (r + 1))] = "W"
    B.fill(g, B.ellipse_pts(x, y, r, r), "y")
    B.fill(g, B.ellipse_pts(x - 0.5, y - 0.5, r - 1, r - 1), "Y")
    B.fill(g, B.ellipse_pts(x - 1, y - 1, r - 2.2, r - 2.2), "W")
    return g


# ================================================================ idle (stance: high priest 0; standing square)
# her left arm: the pale-blue sleeve hanging from the upper arm, the black glove up the forearm, the hand held up with
# the orb of light above it
SLEEVE = [(61, 40), (66, 42), (70, 47), (72, 54), (70, 60), (66, 58), (63, 50)]
HAND_AT = (69, 33)
ORB = (74, 27)


def idle():
    g = body()
    over(g, head())
    over(g, drape(SLEEVE, [[(66, 44), (68, 52), (68, 58)]], 40, 60, ("C", "C", "c", "c"), deep_right=0.05, grain=False))
    over(g, stroke([(69, 52), (73, 41)], 5, "#", "c"))
    over(g, patch(B.new(), HAND_AT[0], HAND_AT[1], HAND))
    light = B.new()
    orb(light, ORB, 5)
    over(g, light)
    return K.finish(g, [(39, 76), (37, 78), (41, 74)])


# ================================================================ attack (stance: high priest 2; the arm raised high)
SLEEVE_A = [(61, 39), (65, 38), (68, 34), (70, 38), (69, 46), (66, 50), (63, 46)]
HAND_A_AT = (65, 16)
ORB_A = (70, 10)
MANTLE_A = [(37, 44), (43, 39), (62, 39), (68, 43), (70, 52), (70, 68), (69, 80), (66, 85), (36, 85), (33, 80), (34, 68),
            (36, 52)]
MANTLE_A_FOLDS = [[(38, 50), (36, 66), (36, 84)], [(67, 52), (68, 68), (67, 84)]]


def attack():
    g = body(MANTLE_A, MANTLE_A_FOLDS)
    over(g, head())
    over(g, stroke([(66, 40), (67, 32), (69, 24)], 5, "#", "c"))
    over(g, drape(SLEEVE_A, [[(66, 40), (67, 46)]], 33, 50, ("C", "C", "c", "c"), deep_right=0.05, grain=False))
    over(g, patch(B.new(), HAND_A_AT[0], HAND_A_AT[1], HAND))
    light = B.new()
    orb(light, ORB_A, 5, blaze=True)
    over(g, light)
    return K.finish(g, [(35, 78), (33, 80), (37, 76)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("solara", frames, PAL)
