"""The Redcap's 24x24 map sprite, pass 1, kept as a record (the PM sent it back; pass 2 is mon_redcap.py) (Chapter 3; D-431, D-436, D-437, D-438): melee, heavy, with Sword Slash, four
in every one of the five dungeon fights. A fae, and there's no painting: drawn from its name and role and the
PM's note ("a squat, wiry old fae in a blood-red cap and iron boots, with a scythe"), so the whole look is a guess
for the user.

A squat old fae, big-headed and thin-limbed: a tall blood-red cap, its tip flopping back in profile; grey hair and
bushy grey brows under it, pointed ears out at the sides, a long hooked nose, a wide grin with two fangs, a wisp of
grey beard; a ragged leather jerkin with a belt; thin legs in heavy iron boots. He carries a scythe upright, its
blade sweeping over his head. Heavy, so he plods: each B frame sinks 1 px onto spread boots (front, back) or a
stride (profile).

Base: SF2's goblin (squat, wiry, a big weapon held upright at its side), for pose, proportions and walk only.

    python3 -I mon_redcap_pass1.py down_a     # ASCII of one frame (its sheet is .snaps/art/map/mon-redcap-pass1.png)

Every pixel is drawn by hand as raw layers (the inner ink by hand); stack() outlines each layer and lays it over
the ones before. No generated shading.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack  # noqa: E402

# 12 colours, ink included.
PAL = {
    "#": 0x000000,
    "R": 0xC42A2A,  # the cap, blood red
    "r": 0x7A1418,  # the cap in shade
    "S": 0x9CA884,  # skin, ashen grey-green
    "s": 0x667256,  # skin in shade
    "H": 0xD4D4CC,  # grey hair, brows, beard; his fangs
    "h": 0x8C8C88,  # grey hair in shade
    "T": 0x8A6A40,  # the jerkin's leather, the scythe's haft
    "t": 0x54402A,  # leather in shade, the belt
    "I": 0x9CA4B0,  # iron: the boots, the blade, the buckle
    "i": 0x545C68,  # iron in shade, the soles
    "X": 0xE4ECF4,  # the blade's edge, iron's shine
}
SHADOW = {22: (6, 18), 23: (8, 16)}

CAP = [
    "............R...........",
    "...........RRr..........",
    "...........RRRr.........",
    "..........RRRRr.........",
    "..........RRRRRr........",
    ".........RRRRRRr........",
    "........RRRRRRRRr.......",
    ".......rrrrrrrrrrr......",
]
BOOTS_A = [
    "........IXIi.IXIi.......",
    ".......IIIIi.IIIIi......",
    "......iiiiii.iiiiii.....",
]
BOOTS_B = [  # the plod's low point: the boots spread
    ".......IXIi...IXIi......",
    "......IIIIi...IIIIi.....",
    ".....iiiiii...iiiiii....",
]

# ================================================================ front
BODY_D = rows(1, *CAP,
    ".....sSHSHHSSSHHSHSs....",   # 9: ears out at the sides, grey hair, bushy brows
    "......sHSSRSSSRSSHs.....",   # 10: red eyes
    ".......HSSSSS#SSSH......",   # 11: the long nose
    ".......HS#H###H#SH......",   # 12: the grin, two fangs
    "......TTsSHHHHHSsTT.....",   # 13: chin and beard; shoulders
    "........TtTHHHTtT.......",
    "........TTtTHtTTT.......",
    "........tttIIIttt.......",   # 16: belt and buckle
    "........TtTtTtTtT.......",   # 17: the ragged hem
    ".........ss...ss........",   # 18: thin legs
    *BOOTS_A)
ARMS_D = rows(14,
    ".....T.............T....",
    ".....T.............TS...",   # 15: his hand on the haft
    ".....s..................",
    ".....S..................")
SCYTHE_D = rows(1,   # behind him: the blade over his head, behind the cap's tip, its point curling down at the west
    ".......IIIIIIIIIIIIIT...",
    "......XXXXXXXXXXXXXIT...",
    ".....XI.............T...",
    ".....X..............T...",
    *["....................T..."] * 16)

# ================================================================ profile, facing right
BODY_R = rows(1,
    "........................",
    ".......RR...............",
    ".......rRRR.............",
    "........rRRRR...........",
    ".........rRRRRR.........",
    ".........rRRRRRR........",
    "........rRRRRRRRR.......",
    "........rrrrrrrrr.......",
    ".......HHSsSSHH.........",   # 9: hair at the back, the ear, the brow
    ".......HHsSSSRSS........",   # 10: the red eye; the nose begins
    ".......HHSSSSSSSSs......",   # 11: the long nose
    "........HSSsS#H#.s......",   # 12: the grin and a fang; the nose's tip hooked down
    "........TTsSHHHH........",   # 13: the beard
    "........TTTtTHHH........",
    "........TTTTtTH.........",
    "........tttIIt..........",
    "........TtTtTt..........",
    "..........ss............",
    ".........IXIIi..........",
    ".........IIIIIi.........",
    "........iiiiiiii........")
BOOTS_RB = [  # the stride: the far boot back, the near one forward
    ".......IIi....IXIi......",
    "......IIIIi...IIIIIi....",
    ".....iiiiii...iiiiiii...",
]
ARMS_R = rows(14,
    "............TT..........",
    ".............TTssssS....")   # 15: his thin arm out to the haft
SCYTHE_R = rows(1,   # held before him, the blade back over his head behind the cap
    "........IIIIIIIIIIIT....",
    ".......XXXXXXXXXXXXIT...",
    "......XI............T...",
    "......X.............T...",
    *["....................T..."] * 16)

# ================================================================ behind
BODY_U = rows(1, *CAP,
    ".....sSHHhhhhhhhhhSs....",   # 9: the ears, grey hair under the cap
    "......sHHhhhh#hhhhs.....",
    ".......Hhhh#hhh#hh......",
    "........ssSSSSSss.......",   # 12: his neck
    "......TTTTTTTTTTTTT.....",   # 13: shoulders
    "........TTTtTtTTT.......",
    "........TTTtTtTTT.......",
    "........ttttttttt.......",
    "........TtTtTtTtT.......",
    ".........ss...ss........",
    *BOOTS_A)
ARMS_U, SCYTHE_U = G.mirror(ARMS_D), G.mirror(SCYTHE_D)


def low(layer):
    return G.shift(layer, 0, 1)


def build_frames():
    out = {}
    out["down_a"] = stack(SCYTHE_D, ARMS_D, BODY_D)
    out["down_b"] = stack(low(SCYTHE_D), low(ARMS_D), K.legs(BODY_D, 18, BOOTS_B, 1))
    out["right_a"] = stack(SCYTHE_R, BODY_R, ARMS_R)
    out["right_b"] = stack(low(SCYTHE_R), K.legs(BODY_R, 18, BOOTS_RB, 1), low(ARMS_R))
    out["up_a"] = stack(SCYTHE_U, ARMS_U, BODY_U)
    out["up_b"] = stack(low(SCYTHE_U), low(ARMS_U), K.legs(BODY_U, 18, BOOTS_B, 1))
    return out


def build():
    return K.finish(build_frames(), SHADOW)


NAME = "Redcap"
NOTE = [
    "Melee, heavy, Sword Slash; four in each of the dungeon's five fights (D-431, D-436, D-437, D-438). A fae; no painting, so the look is a guess.",
    "A squat old fae, big-headed and thin-limbed: a tall blood-red cap, grey hair and brows, pointed ears, a long hooked nose, a fanged grin, a wisp of",
    "beard; a ragged leather jerkin and belt; thin legs in heavy iron boots; a scythe held upright, its blade over his head. He plods: B sinks 1 px.",
]
SOURCES = [
    "D-431: Redcaps, melee, heavy; new creature; Sword Slash, as it is (3d4 at level 5+).",
    "D-436, D-437, D-438: four Redcaps in each witch's fight. Fae (the PM's brief).",
    "The PM's brief: a squat, wiry old fae in a blood-red cap and iron boots, with a scythe.",
]
GUESSES = [
    "- his skin, an ashen grey-green (fae, and apart from Lyra's and the townsfolk's);",
    "- the cap's shape: tall and pointed, its tip flopping back in profile;",
    "- 'old' shown as grey hair, bushy grey brows and a wisp of grey beard, and a long hooked nose;",
    "- pointed ears out at the sides; a wide grin with two fangs; red eyes (the pass-1 sheet says ink dots: a slip);",
    "- a ragged brown leather jerkin and belt with an iron buckle;",
    "- the scythe held upright in his left hand, its blade sweeping over his head (Sword Slash is the scythe);",
    "- his size: the heroes' height with the cap, the body below it shorter (squat).",
]


if __name__ == "__main__":
    import grid as _G
    for k in sys.argv[1:]:
        print(_G.ascii(build()[k], k))
