"""Greensong's attack-scene sprite (96x96), pass 2 (DRAFT, not wired; D-427, D-434, D-436, D-447): the witch of
Greensong's fight (earth and debuff), with Spore Shot (Sprigg's, her free attack), Shatter and Thorn Whip. She fights
in her one form, her elf guise (D-447). Drawn from the user's painting of her (tools/art-portrait/paintings/
greensong.png; it leads, D-172): long straight teal-green hair parted in the middle, falling past her face and over
both shoulders; a long elf ear out through it; a twisted gold circlet dipping at the brow; a sheer white veil over her
eyes to the nose; pale skin and soft pink lips; a high brown leather collar stitched in gold; an ochre-gold mantle
with white fur at its front edges; a sage dress with a gold cord; her right hand laid on her chest. The body the
painting doesn't show comes from her approved map sprite (tools/art-map/npc_greensong.py, D-401): the sage dress to
the floor, the mantle a short cape to her hips, her left hand at her side below it, her hair down her back. Shining
Force II's dark cleric (enemies/dark-cleric.png, battle frames 0 and 3) gives only the scale and the stance: standing
square in robes at idle, one arm thrust up and forward in the cast, the cloak swept back. Facing right, as SF2's
enemies stand; the export mirrors it. Method: ch3_bkit.py (Chapter 2's), the face placed pixel by pixel.

Pass 2 (pass 1 passed but for the face, which read blank): the face only, drawn again by hand and turned three-
quarters toward the heroes, the parting and the circlet's dip moved over the bridge of her nose. The veil is sheer
now, a pale tint over her skin with her closed eyes showing through it, the far one narrower; it hangs from the
circlet over her nose, its lower edge soft and uneven, a little of it lifting past her face on the far side. Below
it her nose's tip, soft pink lips under her nose, a small round chin shaded into her neck, warm shade on her cheek.

    python3 -I ch3_greensong.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch3_bkit as K  # noqa: E402
from ch3_bkit import over, part, stroke, patch, mv, drape  # noqa: E402,F401

# 15 colours, ink included, on the Mega Drive's 8 levels, from the painting and her map sprite: white (the veil, the
# fur) and its cool shade (the veil's shade, her eyes behind it); the teal hair in three; pale skin and its shade; her
# pink lips; gold in two (the circlet, the stitches, the mantle's light; the mantle); the leather's brown in two (also
# the mantle's deep shade and the spore pellet); the sage dress in two.
PAL = {
    "#": 0x000000,
    "W": 0xEEEEEE,  # the veil, the fur, the light
    "w": 0xEEEECC,  # the sheer veil over her skin
    "H": 0x88CCAA,  # hair, lit
    "G": 0x44AA88,  # hair
    "g": 0x226644,  # hair, dark; the dress's deepest fold
    "S": 0xEECCCC,  # pale skin
    "s": 0xCCAAAA,  # skin, shade; the fur's shade; her eyes through the veil
    "E": 0xCC8888,  # her lips
    "Y": 0xEECC44,  # gold, lit: the circlet, the stitches, the mantle's light
    "y": 0xAA8822,  # gold: the mantle, the cord
    "N": 0xAA6644,  # leather, lit; the pellet
    "n": 0x664422,  # leather; the mantle's deep shade; the pellet's shade
    "V": 0xAACC88,  # the sage dress
    "v": 0x668844,  # the dress, shade
}
BASE_FRAMES = {"idle": (K.ENEMIES + "dark-cleric", 0), "attack": (K.ENEMIES + "dark-cleric", 3)}
NAME = "Greensong"
NOTE = [
    "D-427, D-436: the witch of Greensong's fight (earth and debuff): Spore Shot (Sprigg's, her free attack), Shatter and Thorn Whip. D-447: one form, her",
    "elf guise. From the user's painting: long straight teal hair parted in the middle, over both shoulders; a long elf ear through it; a twisted gold circlet",
    "dipping at the brow; a sheer white veil over her eyes to the nose; pale skin, soft pink lips; a high leather collar stitched in gold; an ochre-gold mantle",
    "with white fur at its front edges; a sage dress with a gold cord; her right hand on her chest. From her map sprite: the dress to the floor, the mantle",
    "a short cape to her hips, her left hand at her side. Idle: standing still, her hand on her chest. Attack (Spore Shot): a pellet of spores flung from her hand.",
    "Pass 2, the face only: turned three-quarters to the heroes, the parting and the circlet's dip over the bridge of her nose; the veil sheer, a pale tint with",
    "her closed eyes showing through, its edge uneven; below it her nose's tip, soft pink lips under her nose, a small round chin, warm shade on her cheek.",
]
GUESSES = [
    "The attack shows Spore Shot, her free attack: her left arm thrust out and a brown pellet of spores leaving her fingers, green motes trailing",
    "(the pellet and motes are the Spore Shot effect's own, D-358; the burst on the target is the effect's to draw).",
    "Her right hand stays on her chest in the attack, as the painting holds it.",
    "Her eyes closed behind the veil, two soft lash lines in her lips' pink, the far one narrower (the painting's eyes are lost in the veil's haze).",
    "The veil's tint is a pale cream (EEEECC), so the white fur's shade now takes the skin's shade (CCAAAA); the palette is full.",
    "Her sleeves are the dress's sage; the painting shows only her hand coming out of the mantle's fur.",
    "SF2's dark cleric for the stance, not the witch: the witch is the Dryads' base, and the Dryads fight beside her.",
    "The gold cord knotted at her waist with its two ends hanging; her shoes hidden under the hem.",
    "In the attack her mantle swings back behind her with the throw, as the dark cleric's cloak does.",
]


# ================================================================ the head
# her face, every pixel placed by hand (x 53 to 66, y 18 to 36), turned three-quarters toward the heroes (pass 2): the
# sheer veil over her eyes and nose a pale tint (w) over her skin, hung from the circlet, her brows and closed eyes
# soft beneath it, the far eye narrower, its lower edge uneven, a little of it lifting past her face on the far side;
# below it the tip of her nose with its shade on the near side; soft pink lips under her nose, darker at their
# parting; a small round chin, the shade under her jaw going into her neck; warm shade on her cheek toward her ear
FACE_ART = """
........SSSS......
.....SSSSSSSS.....
....SSSSSSSSS.....
...sSSSSSSSSSS....
..swwwwwwwwwww....
..swwssssswwssw...
..swwwwwwwwwwwwW..
..swEEEEEwwwEEww..
..swwwEwwwwwwwsw..
..swwwwwwwwwwswww.
..sSwSwSSwSSsSS...
..sESSSSSSSSsS....
..sESSSSSsEES.....
..sSSSSSsNNNS.....
..sSSSSSSEEES.....
...sSSSSSSssS.....
....sSSSSSSSS.....
......sSSSSSs.....
........ssss......
"""
FACE_AT = (51, 18)
# her hair: straight, teal, parted in the middle; over her crown, then falling straight past her face on both sides
# and over her shoulders to her chest; behind, down her back to her waist
HAIR_TOP = [(60, 12), (55, 12), (51, 14), (48, 17), (48, 21), (53, 21), (56, 19), (60, 16), (62, 19), (65, 21), (67, 21),
            (66, 16), (63, 13)]
TOP_LIT = [[(58, 13), (54, 13), (50, 15), (49, 18), (52, 17), (55, 15)]]
TOP_SHADE = [[(62, 15), (64, 14), (66, 17), (66, 20), (64, 19)]]
PART = [(60, 13), (60, 16)]
NEAR = [(54, 14), (50, 15), (47, 19), (46, 25), (45, 33), (45, 41), (46, 49), (47, 55), (50, 56), (52, 51), (53, 44),
        (53, 38), (52, 32), (51, 26), (52, 20)]
NEAR_LIT = [[(50, 15), (47, 19), (46, 25), (45, 33), (47, 33), (48, 25), (50, 19)]]
NEAR_SHADE = [[(51, 27), (52, 32), (53, 38), (53, 44), (52, 51), (50, 56), (50, 46), (51, 38)]]
NEAR_STRANDS = [[(49, 34), (49, 44), (50, 52)], [(51, 22), (51, 30)]]
NEAR_INK = [[(50, 38), (51, 47)], [(47, 44), (48, 53)]]
NEAR_DARK = [[(48, 24), (48, 32)], [(50, 30), (50, 37)], [(46, 34), (46, 43)], [(49, 47), (50, 55)]]
FAR = [(62, 14), (65, 15), (67, 18), (68, 24), (68, 32), (69, 40), (69, 47), (67, 51), (64, 49), (63, 43), (64, 36),
       (65, 28), (65, 22), (63, 18)]
FAR_SHADE = [[(64, 36), (63, 43), (64, 49), (66, 46), (66, 38)]]
FAR_STRANDS = [[(67, 22), (67, 30), (67, 38)]]
FAR_INK = [[(66, 38), (66, 46)]]
BACK = [(48, 17), (44, 21), (42, 28), (40, 38), (37, 48), (36, 57), (38, 62), (42, 58), (46, 46), (46, 34), (47, 24)]
BACK_SHADE = [[(40, 38), (37, 48), (36, 57), (38, 62), (40, 52), (42, 42)]]
BACK_STRANDS = [[(44, 26), (43, 36), (43, 46)]]
BACK_INK = [[(39, 50), (38, 57)]]
# her long ear, out through her hair, up and back
EAR = [(49, 25), (45, 22), (41, 19), (38, 16), (39, 19), (42, 24), (46, 28), (49, 29)]
EAR_SHADE = [[(48, 27), (44, 24), (40, 19), (43, 24), (47, 28)]]
# the twisted gold circlet: across her brow, dipping to a point at its front
CIRCLET = [[(49, 20), (53, 21), (57, 21), (60, 23), (62, 21), (66, 20), (67, 19)]]


def plain(g, p):
    """Lay a part with no ink ring: hair over skin at the hairline, the veil over her face."""
    for y in range(B.N):
        for x in range(B.N):
            if p[y][x] != ".":
                g[y][x] = p[y][x]
    return g


def hair_lock(pts, lit=(), shade=(), strands=(), ink=(), dark=()):
    """A lock of her straight hair: teal, lit along its upper left, dark in its shade, with strands of light, of
    dark and of ink running down it."""
    return part(pts, "G", [("H", p) for p in lit] + [("g", p) for p in shade],
                [("H", ln) for ln in strands] + [("g", ln) for ln in dark] + [("#", ln) for ln in ink])


def circlet():
    g = B.new()
    for ln in CIRCLET:
        K.polyline(g, ln, "Y")
        K.polyline(g, mv(ln, (0, 1)), "y")
        # the twist: every third pixel the strands cross
        for x in range(B.N):
            for y in range(B.N - 1):
                if g[y][x] == "Y" and g[y + 1][x] == "y" and x % 3 == 0:
                    g[y][x], g[y + 1][x] = "y", "Y"
    return g


def head():
    g = hair_lock(FAR, shade=FAR_SHADE, strands=FAR_STRANDS, ink=FAR_INK)
    over(g, patch(B.new(), FACE_AT[0], FACE_AT[1], FACE_ART))
    plain(g, part(HAIR_TOP, "G", [("H", p) for p in TOP_LIT] + [("g", p) for p in TOP_SHADE], [("g", PART)]))
    over(g, part(EAR, "S", [("s", p) for p in EAR_SHADE]))
    over(g, hair_lock(NEAR, NEAR_LIT, NEAR_SHADE, NEAR_STRANDS, NEAR_INK, NEAR_DARK))
    over(g, circlet())
    return g


# ================================================================ the body
# the sage dress to the floor, flaring a little to its hem, its folds falling from her waist
DRESS = [(52, 41), (62, 41), (64, 52), (66, 64), (67, 76), (69, 88), (41, 88), (43, 76), (44, 64), (46, 52)]
DRESS_FOLDS = [[(48, 64), (46, 76), (45, 88)], [(53, 66), (52, 88)], [(58, 64), (58, 76), (59, 88)],
               [(63, 64), (64, 76), (65, 88)]]
DRESS_INK = [74, 76, 76, 74]
# the high leather collar round her throat up under her jaw, lit on her near side, stitched in gold down its front
COLLAR = [(53, 33), (62, 33), (63, 37), (63, 42), (52, 42), (52, 37)]
COLLAR_SHADE = [[(59, 33), (62, 33), (63, 37), (63, 42), (60, 42)]]
STITCHES = [(60, 34), (60, 36), (60, 38), (60, 40)]
# the ochre-gold mantle over her shoulders, a short cape to her hips, open at the front; white fur at its front edges
MANTLE_NEAR = [(53, 40), (47, 41), (41, 43), (38, 47), (38, 55), (39, 64), (47, 65), (54, 64), (54, 56), (54, 47)]
MANTLE_NEAR_FOLDS = [[(41, 47), (40, 56), (41, 64)], [(45, 45), (44, 55), (45, 64)], [(49, 46), (49, 56), (50, 64)]]
MANTLE_NEAR_INK = [55, 52, 54]
FUR_NEAR = [(52, 42), (54, 42), (55, 50), (55, 58), (55, 65), (52, 65), (52, 57), (52, 49)]
MANTLE_FAR = [(61, 40), (66, 41), (70, 44), (71, 50), (71, 57), (70, 63), (64, 64), (63, 56), (62, 48)]
MANTLE_FAR_FOLDS = [[(67, 46), (68, 56), (68, 63)]]
FUR_FAR = [(61, 41), (63, 41), (64, 48), (65, 56), (66, 64), (63, 64), (62, 56), (61, 48)]
# the dress's bodice, in the mantle's opening, plain, shaded on her far side and under her hand
BODICE = [(53, 41), (63, 41), (64, 50), (64, 58), (53, 58)]
BODICE_SHADE = [[(60, 41), (63, 41), (64, 50), (64, 58), (61, 58), (61, 49)], [(54, 49), (60, 49), (59, 51), (54, 51)]]
# the gold cord at her waist, knotted, its ends hanging
CORD = [[(56, 57), (62, 56)], [(59, 57), (58, 63), (58, 68)], [(60, 57), (61, 63), (61, 67)]]
# her right hand laid on her chest, out of the mantle's fur, the long fingers spread toward the heroes
HAND = """
.....SS..
..SSSSsSS
.SSSSSSSs
SSSSSsSs.
sSSsss...
"""
HAND_AT = (54, 44)
# her left hand at her side, below the mantle
SIDE_HAND = """
SS.
SSs
.ss
"""


def fur(pts, inner="right"):
    """White fur down a front edge: its outer edge tufted (a notch every third row), its shade along the inner edge,
    toward the opening."""
    g = part(pts, "W")
    body = B.poly_pts(pts)
    rows = {}
    for x, y in body:
        rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        lo, hi = min(xs), max(xs)
        g[y][hi if inner == "right" else lo] = "s"
        if y % 3 == 0:
            g[y][lo if inner == "right" else hi] = "."
    return g


def body(mantle_near=MANTLE_NEAR, near_folds=MANTLE_NEAR_FOLDS, fur_near=FUR_NEAR):
    g = hair_lock(BACK, shade=BACK_SHADE, strands=BACK_STRANDS, ink=BACK_INK)     # down her back, behind the mantle
    over(g, drape(DRESS, DRESS_FOLDS, 41, 88, ("V", "V", "v", "g"), DRESS_INK, hem=88, deep_right=0.12, grad=0.55,
                  lift=0.2))
    over(g, drape(mantle_near, near_folds, 40, 65, ("Y", "y", "y", "n"), MANTLE_NEAR_INK, deep_right=0.0, lift=0.16))
    over(g, drape(MANTLE_FAR, MANTLE_FAR_FOLDS, 40, 64, ("Y", "y", "y", "n"), deep_right=0.1, lift=0.1))
    over(g, part(BODICE, "V", [("v", p) for p in BODICE_SHADE]))
    over(g, fur(fur_near, "right"))
    over(g, fur(FUR_FAR, "left"))
    cord = B.new()
    for ln in CORD:
        K.polyline(cord, ln, "Y")
    cord[57][59] = "y"
    over(g, cord)
    col = part(COLLAR, "N", [("n", p) for p in COLLAR_SHADE])
    for x, y in STITCHES:       # the lacing down its front: gold stitches over a dark seam
        col[y][x] = "Y"
        col[y + 1][x] = "n"
    over(g, col)
    return g


# ================================================================ idle (stance: dark cleric 0; standing square)
def idle():
    g = body()
    over(g, patch(B.new(), 66, 63, SIDE_HAND))
    over(g, head())
    over(g, patch(B.new(), HAND_AT[0], HAND_AT[1], HAND))
    return K.finish(g, [(41, 80), (39, 82), (43, 78)])


# ================================================================ attack (stance: dark cleric 3; the cast)
# her left arm thrust up and forward in its sage sleeve, the hand open, a pellet of spores leaving her fingers with
# green motes trailing; the mantle swept back behind her
SLEEVE_A = [(61, 42), (66, 40), (71, 35), (74, 31), (78, 34), (75, 39), (69, 46), (64, 49)]
HAND_A = """
....S.S.
..S.S.Ss
..SsSsS.
.SSSSSs.
SSSSSSs.
SSSSss..
.sss....
"""
HAND_A_AT = (74, 25)
PELLET = """
..NN..
.NYNNn
NNNNnn
NNnnnn
.nnnn.
..nn..
"""
PELLET_AT = (82, 18)
MOTES = [((81, 26), "H"), ((83, 27), "G"), ((86, 25), "H"), ((89, 21), "G"), ((88, 17), "H"), ((84, 15), "G"),
         ((80, 21), "G"), ((90, 24), "G")]
MANTLE_NEAR_A = [(53, 40), (48, 41), (43, 44), (39, 50), (36, 57), (34, 64), (41, 66), (48, 66), (54, 64), (55, 56),
                 (55, 47)]
MANTLE_NEAR_A_FOLDS = [[(41, 47), (37, 57), (36, 65)], [(45, 45), (42, 56), (42, 66)], [(49, 46), (48, 56), (48, 66)]]


def attack():
    g = body(MANTLE_NEAR_A, MANTLE_NEAR_A_FOLDS)
    over(g, drape(SLEEVE_A, [[(66, 44), (72, 38)]], 32, 48, ("V", "V", "v", "g"), deep_right=0.05, grain=False))
    over(g, head())
    over(g, patch(B.new(), HAND_AT[0], HAND_AT[1], HAND))
    over(g, patch(B.new(), HAND_A_AT[0], HAND_A_AT[1], HAND_A))
    spores = patch(B.new(), PELLET_AT[0], PELLET_AT[1], PELLET)
    for (x, y), k in MOTES:
        spores[y][x] = k
    over(g, spores)
    return K.finish(g, [(37, 80), (35, 82), (39, 78)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("greensong", frames, PAL)
