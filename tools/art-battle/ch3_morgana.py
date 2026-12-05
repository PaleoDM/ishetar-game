"""Morgana's attack-scene sprite (96x96), pass 2 (DRAFT, not wired; D-427, D-438, D-447): the witch of Morgana's fight
(ice and control), with Arcane Bolt (her free attack), Hold, and Entangle reskinned to ice. She fights in her one form,
her elf guise (D-447). Drawn from the user's painting of her (tools/art-portrait/paintings/morgana.png; it leads,
D-172): pale blue skin; long straight black hair with a blue sheen, swept back and parted in the middle, one side
falling in front of her near shoulder and down her chest, the other behind her far shoulder; a long elf ear out
through it; a thin silver circlet across her brow; dark arched brows, dark-lined eyes with blue irises, red lips; a
high blue collar worked in silver; bare shoulders; a blue gown with silver at the shoulders and silver filigree across
its bodice. The body the painting doesn't show comes from her approved map sprite (tools/art-map/npc_morgana.py,
D-415): the gown fitted to the hips and falling to the floor, blue sleeves, her hands at her sides, her hair straight
to her waist behind. Shining Force II's wizard (enemies/wizard.png, battle frames 0 and 3) gives only the scale and
the stance: standing tall and straight in long robes at idle, one arm flung out toward the foe in the attack, magic
bursting from the hand. Facing right, as SF2's enemies stand; the export mirrors it. Method: ch3_bkit.py (Chapter
2's), the face placed pixel by pixel.

Pass 2 (the coordinator's notes on pass 1; all else kept): her lips small and shaped, a thin upper lip, a fuller lower
one lit in one pixel, the dark line between them running a little past toward the near corner, the mouth narrower; the
cast at her palm redrawn as the bolt effect's own look ("an icy star burst with flying shards", src/art/fx.ts): a
white-hot star in a pale-blue halo, short sharp rays, small ice shards flying toward the heroes, no forks.

    python3 -I ch3_morgana.py idle 30 10 70 50   # ruled ASCII of a box of one frame
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch3_bkit as K  # noqa: E402
from ch3_bkit import over, part, stroke, patch, mv, drape  # noqa: E402,F401

# 15 colours, ink included, on the Mega Drive's 8 levels, from the painting and her map sprite: pale blue skin in
# four (its deepest shade also the blue sheen on her hair); her black hair in two; red lips in three; silver in two (its
# light also the white of her eyes and the heart of the burst), its shade the skin's deepest; the blue gown in three (its blue also her eyes).
PAL = {
    "#": 0x000000,
    "L": 0xCCEEEE,  # skin, lit
    "S": 0xAACCEE,  # pale blue skin
    "T": 0x88AACC,  # skin, shade
    "s": 0x6688AA,  # skin, deep shade; the blue sheen on her hair
    "H": 0x444466,  # her black hair, lit
    "h": 0x222244,  # her black hair; the gown's deepest
    "R": 0xCC2222,  # her red lips
    "E": 0x882222,  # her lips, the line between
    "P": 0xEE6666,  # her lower lip, lit
    "W": 0xEEEEEE,  # silver, lit; the white of her eyes; the burst's heart
    "w": 0xAAAACC,  # silver
    "G": 0x6688EE,  # the gown, lit; the burst's rays
    "B": 0x4466CC,  # the blue gown; her eyes
    "b": 0x224488,  # the gown, shade
}
BASE_FRAMES = {"idle": (K.ENEMIES + "wizard", 0), "attack": (K.ENEMIES + "wizard", 3)}
NAME = "Morgana"
NOTE = [
    "D-427, D-438: the witch of Morgana's fight (ice and control): Arcane Bolt (her free attack), Hold, and Entangle reskinned to ice. D-447: one form, her",
    "elf guise. From the user's painting: pale blue skin; long straight black hair with a blue sheen, swept back and parted in the middle, one side in front",
    "of her near shoulder and down her chest, the other behind her far shoulder; a long elf ear out through it; a thin silver circlet; dark arched brows,",
    "dark-lined eyes with blue irises, red lips; a high blue collar worked in silver; bare shoulders; a blue gown, silver at its shoulders and filigree on",
    "its bodice. From her map sprite: the gown fitted to the hips and to the floor, blue sleeves, hands at her sides. Idle: standing tall, a cool sidelong look.",
    "Attack (Arcane Bolt, \"a crackling bolt of raw magic\"): her far arm flung out toward the heroes, the palm open, the cast bursting at it.",
    "Pass 2, her lips and the cast: the lips small and shaped (a thin upper lip, a fuller lower one lit in one pixel, the dark line between running a little",
    "past toward the near corner); the cast an icy star burst at her palm, the look of the bolt effect Arcane Bolt uses: a white-hot star in a pale-blue halo,",
    "short sharp rays, small ice shards flying toward the heroes.",
]
GUESSES = [
    "The attack shows Arcane Bolt, her free attack, as the cast: an icy star burst at her open palm, the bolt effect's own look (fx \"bolt\"); the bolt to the target is the effect's.",
    "The burst in her own white and blues, on the Mega Drive's levels, near the effect's ice colours.",
    "Her shoulders bare above silver bands, then blue sleeves to her wrists (the painting shows the bare shoulder and the silver; the map sprite the sleeves).",
    "Her hair: one side in front of her near shoulder and down her chest, the other behind her far shoulder, straight to her waist behind (as her map sprite reads the painting).",
    "Her eyes blue under winged dark liner, looking sidelong toward the heroes; her look cool and composed, as the painting's.",
    "The circlet a thin silver line over her hair at the brow, from the ear across; the high collar blue with silver scrolls, as the painting's.",
    "SF2's wizard for the stance: standing tall in long robes at idle, the arm flung out with magic at the hand for the attack.",
]


def plain(g, p):
    """Lay a part with no ink ring (hair over skin at the hairline)."""
    for y in range(B.N):
        for x in range(B.N):
            if p[y][x] != ".":
                g[y][x] = p[y][x]
    return g


def hair_lock(pts, lit=(), dark=(), sheen=(), ink=()):
    """A lock of her straight black hair: lit along its upper left, its blue sheen in strands running down it, dark
    in its shade, parted by lines of ink."""
    return part(pts, "h", [("H", p) for p in lit],
                [("s", ln) for ln in sheen] + [("H", ln) for ln in dark] + [("#", ln) for ln in ink])


# ================================================================ the head
# her face, every pixel placed by hand (x 53 to 67, y 16 to 34), turned three-quarters toward the heroes, as the
# painting turns: dark brows, level from the bridge and dropping at their tails in a sharp arch; each eye lined dark
# above with a wing at its outer corner, the white, a blue iris and its dark pupil toward the front, a cool sidelong
# look; the lower lash line soft; a small straight nose, lit down its ridge; small red lips, closed, a thin upper lip
# and a fuller lower one lit in one pixel, the dark line between them running a little past toward the near corner; a long jaw to a small pointed chin, the side of her face toward her ear in shade
FACE_ART = """
........SSSS......
.....SSLLLLSS.....
....SSLLLLLLS.....
...TSShhhLLLhhS...
..TShhSLLhLLLLhS..
..T#######LL####..
..TSWbB##SL#bB#S..
..sTsWGBsSLLsGBT..
..sTSSSSSSLLLLLL..
..sTSSSSSSSLLsS...
..sTTSSSSSSLsS....
..sTTSSSSSLLLS....
..sTTSSSSSSRRS....
..sTTSSSSEEEES....
..sTTTSSSSRPRT....
...sTTSSSSSLTT....
....sTTSSSSLT.....
......sTTSLT......
........sss.......
"""
FACE_AT = (51, 16)
NECK = [(56, 31), (62, 33), (62, 42), (56, 42)]
NECK_SHADE = [[(56, 31), (62, 33), (62, 35), (58, 35), (57, 42), (56, 42)]]
# her hair: black with a blue sheen, swept back from her brow and parted in the middle, smooth over her crown with
# the sheen in long strands running back from the parting
HAIR_TOP = [(67, 17), (68, 13), (66, 11), (61, 9), (54, 9), (49, 11), (45, 14), (43, 19), (43, 24), (46, 26), (50, 25),
            (53, 19), (57, 17), (62, 16), (65, 16)]
TOP_LIT = [[(58, 10), (52, 10), (47, 13), (45, 16), (49, 15), (54, 12), (59, 12)]]
TOP_SHEEN = [[(60, 11), (53, 11), (47, 15)], [(59, 15), (52, 16), (47, 21)]]
PART = [(62, 10), (63, 16)]
TOP_INK = [[(57, 14), (51, 15)], [(55, 10), (50, 12)], [(48, 15), (45, 19)]]
# the side that falls in front of her near shoulder and down her chest, from behind her ear
NEAR = [(50, 25), (47, 28), (46, 36), (46, 46), (47, 56), (49, 62), (52, 61), (53, 54), (54, 46), (54, 38), (54, 30)]
NEAR_LIT = [[(48, 27), (47, 30), (47, 44), (48, 54), (49, 54), (49, 40), (50, 30)]]
NEAR_SHEEN = [[(49, 32), (49, 46), (50, 56)]]
NEAR_INK = [[(51, 40), (51, 52), (52, 58)], [(52, 30), (53, 40)], [(48, 47), (48, 57)]]
# the side behind her far shoulder, seen past her neck
FAR = [(66, 19), (69, 22), (70, 30), (71, 40), (70, 46), (66, 44), (65, 36), (64, 28)]
FAR_SHEEN = [[(68, 24), (69, 34)]]
# straight to her waist down her back, behind her near arm
BACK = [(45, 16), (42, 22), (41, 32), (40, 44), (39, 56), (40, 63), (44, 62), (46, 50), (47, 38), (48, 26)]
BACK_LIT = [[(42, 22), (41, 32), (40, 44), (42, 44), (43, 32), (44, 22)]]
BACK_SHEEN = [[(41, 46), (41, 58)]]
BACK_INK = [[(43, 36), (43, 48), (42, 58)], [(45, 22), (45, 32)]]
# her long ear, out through her hair, back and a little up
EAR = [(53, 25), (48, 24), (42, 21), (35, 17), (38, 22), (44, 27), (50, 30), (53, 31)]
EAR_SHADE = [[(52, 28), (46, 26), (40, 21), (45, 27), (51, 30)]]
EAR_DEEP = [[(52, 29), (48, 28), (45, 27), (50, 30)]]
EAR_LIT = [[(53, 25), (48, 24), (42, 21), (35, 17)]]
# the thin silver circlet over her hair at the brow, from above her ear across to her far temple
CIRCLET = [(48, 22), (51, 19), (55, 17), (60, 16), (64, 15), (67, 15)]


def head(o=(0, 0)):
    g = patch(B.new(), FACE_AT[0] + o[0], FACE_AT[1] + o[1], FACE_ART)
    plain(g, part(mv(HAIR_TOP, o), "h", [("H", mv(p, o)) for p in TOP_LIT],
                  [("s", mv(ln, o)) for ln in TOP_SHEEN] + [("#", mv(ln, o)) for ln in [PART] + TOP_INK]))
    over(g, part(mv(EAR, o), "S", [("T", mv(p, o)) for p in EAR_SHADE] + [("s", mv(p, o)) for p in EAR_DEEP],
                 [("L", mv(ln, o)) for ln in EAR_LIT]))
    over(g, hair_lock(mv(NEAR, o), [mv(p, o) for p in NEAR_LIT], sheen=[mv(ln, o) for ln in NEAR_SHEEN],
                      ink=[mv(ln, o) for ln in NEAR_INK]))
    c = B.new()
    K.polyline(c, mv(CIRCLET, o), "W")
    for x in range(B.N):                    # its far half turned from the light
        for y in range(B.N):
            if c[y][x] == "W" and x >= 62 + o[0]:
                c[y][x] = "w"
    plain(g, c)
    return g


# ================================================================ the body
# the high collar round her neck: blue, worked in silver scrolls
COLLAR = [(55, 34), (62, 35), (63, 41), (55, 41)]
COLLAR_SHADE = [[(60, 35), (63, 35), (63, 41), (60, 41)]]
COLLAR_RIMS = [[(55, 35), (59, 35), (62, 36)], [(55, 40), (59, 40), (62, 40)]]
COLLAR_SCROLLS = [[(57, 37), (58, 38), (59, 37)]]
# her bare shoulders and the skin above the bodice
SKIN = [(43, 46), (46, 43), (52, 41), (63, 41), (68, 43), (71, 46), (71, 50), (66, 50), (48, 50), (43, 50)]
SKIN_SHADE = [[(65, 42), (68, 43), (71, 46), (71, 50), (67, 50)], [(52, 41), (55, 41), (55, 44), (52, 44)]]
# the bodice, fitted to her hips, a soft heart-shaped neckline, silver filigree sweeping down to its point
BODICE = [(46, 48), (51, 46), (56, 48), (61, 46), (67, 48), (66, 54), (64, 58), (66, 62), (57, 66), (48, 62), (50, 58),
          (48, 54)]
BODICE_SHADE = [[(62, 47), (67, 48), (66, 54), (64, 58), (66, 62), (61, 64), (61, 56)]]
BODICE_LIT = [[(49, 49), (53, 49), (52, 55), (50, 55)]]
FILIGREE = [[(48, 50), (52, 53), (56, 56), (57, 64)], [(66, 50), (62, 53), (58, 56)], [(51, 48), (54, 51)],
            [(62, 49), (60, 51)], [(49, 61), (57, 65), (65, 61)]]
# the skirt, falling from her hips to the floor in three broad folds, flaring to the hem
SKIRT = [(48, 61), (66, 61), (67, 68), (69, 78), (72, 88), (40, 88), (43, 78), (46, 68)]
SKIRT_FOLDS = [[(50, 64), (46, 76), (43, 88)], [(56, 66), (54, 78), (53, 88)], [(62, 64), (64, 76), (65, 88)]]
SKIRT_INK = [64, 68, 64]
GOWN_RAMP = ("G", "B", "b", "h")
# the silver bands at the tops of her sleeves (the painting's silver at her shoulders)
BAND_NEAR = [(42, 49), (47, 48), (48, 51), (42, 52)]
BAND_FAR = [(66, 48), (71, 49), (72, 52), (66, 51)]
# her blue sleeves, her arms at her sides, her hands below them
ARM_NEAR = [(45, 51), (44, 57), (44, 63)]
ARM_FAR = [(69, 51), (70, 57), (70, 63)]
HAND = """
SSS
SSs
Sss
.s.
"""


def band(pts):
    """A silver band: lit along its top, silver, its foot in shade."""
    g = part(pts, "w")
    ys = sorted({y for _, y in B.poly_pts(pts)})
    for x, y in B.poly_pts(pts):
        if y == ys[0]:
            g[y][x] = "W"
        elif y == ys[-1]:
            g[y][x] = "s"
    return g


def body(far_arm=True):
    g = hair_lock(BACK, BACK_LIT, sheen=BACK_SHEEN, ink=BACK_INK)
    over(g, hair_lock(FAR, sheen=FAR_SHEEN))
    over(g, drape(SKIRT, SKIRT_FOLDS, 61, 88, GOWN_RAMP, SKIRT_INK, hem=88, deep_right=0.2, grad=0.5))
    over(g, part(SKIN, "S", [("s", p) for p in SKIN_SHADE]))
    bod = part(BODICE, "B", [("b", p) for p in BODICE_SHADE] + [("G", p) for p in BODICE_LIT])
    for ln in FILIGREE:
        K.polyline(bod, ln, "w", where={"B", "b", "G"})
    over(g, bod)
    arms = [(ARM_NEAR, (43, 62), BAND_NEAR)] + ([(ARM_FAR, (69, 62), BAND_FAR)] if far_arm else [])
    for arm, at, bnd in arms:
        over(g, stroke(arm, 5, "B", "G", "b"))
        over(g, patch(B.new(), at[0], at[1], HAND))
        over(g, band(bnd))
    over(g, part(NECK, "S", [("T", p) for p in NECK_SHADE]))
    col = part(COLLAR, "B", [("b", p) for p in COLLAR_SHADE])
    for ln in COLLAR_RIMS:
        K.polyline(col, ln, "w")
    for ln in COLLAR_SCROLLS:
        K.polyline(col, ln, "W")
    over(g, col)
    return g


# ================================================================ idle (stance: wizard 0; standing tall)
def idle():
    g = body()
    over(g, head())
    return K.finish(g, [(40, 80), (38, 82), (42, 78)])


# ================================================================ attack (stance: wizard 3; the arm flung out)
# her far arm flung out toward the heroes at the height of her chest, the sleeve hanging from it, the palm open, and
# the cast bursting at her palm
SLEEVE_A = [(66, 46), (71, 44), (76, 41), (79, 41), (80, 44), (77, 48), (73, 53), (69, 56), (66, 54)]
SLEEVE_A_FOLDS = [[(69, 48), (75, 45)], [(69, 52), (74, 49)]]
BAND_A = [(66, 46), (71, 45), (72, 49), (66, 50)]
HAND_A = """
..S.S.
.SS.SS
.SSSSs
SSSSs.
SSss..
"""
HAND_A_AT = (77, 36)
# the cast: a white-hot star burst at her open palm in a pale-blue halo, short sharp rays, and small ice shards flying
# off toward the heroes; the look of the bolt effect Arcane Bolt uses ("an icy star burst with flying shards",
# src/art/fx.ts), drawn the same way: its star and its shards
BURST_AT = (86.0, 37.5)
CORE = (1.6, 2.8, 3.8)                     # white heart, pale-blue halo, its blue rim
RAYS = [(0.0, 8.0), (math.pi / 2, 6.5), (math.pi, 5.0), (-math.pi / 2, 6.5),            # the four long ones
        (math.pi / 4, 5.0), (3 * math.pi / 4, 4.5), (-3 * math.pi / 4, 4.5), (-math.pi / 4, 5.0)]
SHARDS = [(93.0, 31.6, -0.7), (94.4, 40.6, 0.32), (90.6, 45.0, 1.0)]
SHARD_SIZE = 1.5


def burst():
    """The star: a white heart in a pale-blue halo rimmed in blue, eight short sharp rays narrowing from it (pale blue
    at the root, then the gown's light blue, the blue at the tip), the forward one longest; and the shards (as the
    effect's shards()): small diamonds pointing outward, white at the heart."""
    g = B.new()
    cx, cy = BURST_AT
    w0, w1, w2 = CORE
    for y in range(B.N):
        for x in range(B.N):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            r = math.hypot(dx, dy)
            if r < w2:
                g[y][x] = "W" if r < w0 else "L" if r < w1 else "G"
                continue
            a = math.atan2(dy, dx)
            for ang, length in RAYS:
                off = abs((a - ang + math.pi) % (2 * math.pi) - math.pi)
                if r <= length and off * r <= 0.9 * (1 - 0.7 * r / length) + 0.15:
                    g[y][x] = "L" if r < length * 0.55 else "G" if r < length * 0.85 else "B"
            for sx, sy, sa in SHARDS:
                ex, ey = x + 0.5 - sx, y + 0.5 - sy
                u = ex * math.cos(sa) + ey * math.sin(sa)
                v = -ex * math.sin(sa) + ey * math.cos(sa)
                m = abs(u) / (SHARD_SIZE * 1.6) + abs(v) / (SHARD_SIZE * 0.7)
                if m <= 1:
                    g[y][x] = "W" if m < 0.45 else "G" if u > 0 else "L"
    return g


def attack():
    g = body(far_arm=False)
    over(g, drape(SLEEVE_A, SLEEVE_A_FOLDS, 40, 56, ("G", "B", "b", "b"), deep_right=0.05, grain=False))
    over(g, band(BAND_A))
    over(g, head())
    over(g, patch(B.new(), HAND_A_AT[0], HAND_A_AT[1], HAND_A))
    plain(g, burst())
    return K.finish(g, [(40, 80), (38, 82), (42, 78)])


def frames():
    return {"idle": idle(), "attack": attack()}


if __name__ == "__main__":
    K.run("morgana", frames, PAL)
