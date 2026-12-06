"""The Redcap's 24x24 map sprite, pass 2 (Chapter 3; D-431, D-436, D-437, D-438): melee, heavy, with Sword Slash,
four in every one of Chapter 3's five fights. A fae, and there's no painting: drawn from its name and role and the
PM's notes, so the whole look is a guess for the user.

Pass 1 (mon_redcap_pass1.py, kept as a record) was sent back: the haft at his side and the blade over his head
framed him like a doorway, and he read as a garden gnome, not a heavy. Pass 2 keeps the tall blood-red cap, the
ashen skin, the red eyes and the iron boots, and changes, to the PM's notes:
  1. the scythe: slanted across his body in his left fist, which is at his chest; the snath runs from between his
     boots, across his belly and up over his left shoulder, and the blade stands up behind that shoulder, out to
     one side; in profile it lies on his far shoulder and the blade hangs behind his back;
  2. heavier: broad hunched shoulders rising beside his head, thick arms with big fists, a barrel chest, short
     thick legs in big heavy iron boots; still squat;
  3. meaner: a wide black maw with four white fangs, glowing red eyes under grey brows slanting down to his nose.

Base: SF2's dark dwarf (squat and broad, a big blade raised at one side, a heavy plod), for pose, proportions and
walk only. He plods: each B frame sinks 1 px onto spread boots (front, back) or a stride (profile).

    python3 -I mon_redcap.py            # writes out/mon-redcap-map.png (SF2 order)
    python3 -I mon_redcap.py down_a     # ASCII of one frame
    python3 -I mon_redcap.py --sheet    # the review sheet in .snaps/art/map/ (present_fae.py; never overwrites)

Every pixel is drawn by hand as raw layers (the inner ink by hand); stack() outlines each layer and lays it over
the ones before. The snath and the fists that cross his body are laid on last with their own hand-drawn ink, so
they don't get a second ring. No generated shading.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack  # noqa: E402

# 13 colours, ink included.
PAL = {
    "#": 0x000000,
    "R": 0xC42A2A,  # the cap, blood red
    "r": 0x7A1418,  # the cap in shade
    "E": 0xFF5A3C,  # his eyes, glowing red
    "S": 0x9CA884,  # skin, ashen grey-green
    "s": 0x667256,  # skin in shade
    "H": 0xD4D4CC,  # grey hair and brows; his fangs; the blade's edge
    "h": 0x8C8C88,  # grey hair in shade
    "T": 0x8A6A40,  # the jerkin's leather
    "t": 0x54402A,  # leather in shade, the belt
    "w": 0xB88C50,  # the scythe's haft
    "I": 0x9CA4B0,  # iron: the boots, the blade, the buckle
    "i": 0x545C68,  # iron in shade, the soles
}
SHADOW = {22: (4, 20), 23: (6, 18)}

CAP = [
    "............R...........",
    "...........RRr..........",
    "..........RRRRr.........",
    "..........RRRRRr........",
    ".........RRRRRRr........",
    "........RRRRRRRRr.......",
    ".......rrrrrrrrrrr......",
]
LEGS_A = [
    "........sss...sss.......",
    ".....IHIIIi...IHIIIi....",
    "....IIIIIIi...IIIIIIi...",
    "....iiiiiii...iiiiiii...",
]
BOOTS_B = [  # the plod's low point: the boots spread
    "....IHIIIi.....IHIIIi...",
    "...IIIIIIi.....IIIIIIi..",
    "...iiiiiii.....iiiiiii..",
]

# ================================================================ front
BODY_D = rows(1, *CAP,
    "......hHHHSSSSSHHHh.....",   # 8: grey hair at the sides; brows high at their outer ends
    ".....shSEE#SSS#EEShs....",   # 9: red eyes; the brows slant down to the nose in ink; pointed ears
    "..TTTsSSSSS#S#SSSSSsTTT.",   # 10: nostrils; the shoulders hunched up beside his head
    "..TTTTsS#H#####H#SsTTTT.",   # 11: the maw and its upper fangs
    "..TTTTtsS#H###H#SstTTTT.",   # 12: the lower fangs
    "..TTTt#TTsSSSSSsTT#tTTT.",   # 13: his chin sunk on a barrel chest; both upper arms thick
    "..TTTt#TT#tTTTtTTT#tTTT.",   # 14: a fold of the jerkin over his belly
    "..TTTt#TT#tTTTtTTT#tTTT.",   # 15: his left elbow (the forearm comes forward to the fist)
    "..sSSs#tttttIttttt......",   # 16: the belt and buckle; his right fist, hanging
    "..sSs..T#T#T#T#T#T......",   # 17: the ragged hem
    *LEGS_A)
BLADE_D = rows(2,  # behind his left shoulder: the blade standing up out to that side, the snath's top end
    "..................II....",
    "...................HII..",
    "....................HII.",
    ".....................HI.",
    ".....................HI.",
    ".....................HI.",
    ".....................Ii.",
    "......................w.")
PROP_D = rows(9,   # drawn by hand with its own ink, laid over the body: the snath slanted across him, his left fist
    "......................w.",   # 9
    "...................#ww#.",   # 10: in front of his left shoulder
    "..................#ww#..",
    ".................#ww#...",
    "................#ww#....",   # 13
    "..............#SSSSt....",   # 14: his left fist at his chest, the forearm back to the elbow
    "..............#sSSst....",
    ".............#ww####....",   # 16: below the fist, across his belly
    "............#ww#........",
    "...........#ww#.........",
    "..........#ww#..........",   # 19: the butt end between his boots
    "...........##...........")

# ================================================================ profile, facing right
BODY_R = rows(1,
    "........................",
    "........RR..............",
    "........rRRR............",
    ".........rRRRR..........",
    ".........rRRRRRR........",
    "........rRRRRRRRR.......",
    "........rrrrrrrrrr......",
    ".......hhHSSSSHHHS......",   # 8: hair at the back, the brow
    ".......hhsSSSS#ESSS.....",   # 9: the ear; the brow slants down over the red eye; the nose
    ".......hhSSSSSSSSSSs....",   # 10: the long nose
    "....TTTTsSSSS#H#H#s.....",   # 11: the hump of his shoulders; the maw, two upper fangs
    "...TTTTTtsSS#H###s......",   # 12: a lower fang
    "...TTTTTtTTsSSSs........",   # 13: the chin; the barrel chest
    "...TTTTTtTTTTtTTT.......",
    "...tTTTTtTTTTtTTT.......",
    "....ttttttttIItt........",   # 16: the belt, the buckle at his belly
    "....T#T#T#T#T#T#........",
    "......sss..sss..........",
    ".....IHIIi.IHIIIi.......",   # 19: the boots, the near one forward
    ".....IIIIIi.IIIIIIi.....",
    "....iiiiiii.iiiiiiii....")
BOOTS_RB = [  # the stride: the far boot back, the near one forward
    "....IHIIi....IHIIIi.....",
    "....IIIIIi....IIIIIIi...",
    "...iiiiiii....iiiiiiii..",
]
BLADE_R = rows(7,  # behind him, on his far shoulder: the snath's end out behind his head, the blade hanging behind his back
    ".IIww...................",
    ".IH.ww..................",
    ".IH...ww................",
    ".IH.....................",
    ".IH.....................",
    "..IH....................",
    "...I....................")
FIST_R = rows(14,  # his far fist at his chest, holding the snath; its butt end out in front of his belly
    "...............SSSs.....",
    "...............sSSs.....",
    ".................ww.....")
ARM_R = rows(14,   # drawn by hand with its own ink: the near arm hanging, a big fist at his hip
    "........#...............",
    ".....#sSSs#.............",
    ".....#sSSs#.............",
    "......####..............")

# ================================================================ behind
BODY_U = rows(1, *CAP,
    "......hHHhhhhhhhhhh.....",   # 8: grey hair under the cap
    ".....s#Hhhhhhhhhhh#s....",   # 9: the ears
    "...TTTThh#hhhhh#hhTTTT..",   # 10: the shoulders hunched up beside his head
    "..TTTTTTT#SSSSS#TTTTTTT.",   # 11: the nape of his neck
    "..TTTt#TTTTTtTTTTT#tTTT.",   # 12: the broad back, the upper arms either side
    "..TTTt#TTTTT#TTTTT#tTTT.",   # 13: the jerkin's back seam
    "..TTTt#TTTTT#TTTTT#tTTT.",
    "..TTTt#TTTTT#TTTTT#tTTT.",   # 15: his left elbow (that forearm is in front, at the snath)
    ".......ttttttttttt#sSSs.",   # 16: the belt; his right fist, hanging
    ".......T#T#T#T#T#T..sSs.",
    *LEGS_A)
BLADE_U = G.mirror(BLADE_D)


def low(layer):
    return G.shift(layer, 0, 1)


def build_frames():
    out = {}
    out["down_a"] = G.paste(stack(BLADE_D, BODY_D), PROP_D)
    out["down_b"] = G.paste(stack(low(BLADE_D), K.legs(BODY_D, 18, BOOTS_B, 1)), low(PROP_D))
    out["right_a"] = G.paste(stack(BLADE_R, BODY_R, FIST_R), ARM_R)
    out["right_b"] = G.paste(stack(low(BLADE_R), K.legs(BODY_R, 18, BOOTS_RB, 1), low(FIST_R)), low(ARM_R))
    out["up_a"] = stack(BLADE_U, BODY_U)
    out["up_b"] = stack(low(BLADE_U), K.legs(BODY_U, 18, BOOTS_B, 1))
    return out


def build():
    return K.finish(build_frames(), SHADOW)


NAME = "Redcap"
NOTE = [
    "Melee, heavy, Sword Slash; four in each of Chapter 3's five fights (D-431, D-432, D-436, D-437, D-438). A fae; no painting, so the look is a guess.",
    "Pass 2: a squat brute with broad hunched shoulders, thick arms, big fists, a barrel chest and big iron boots; a tall blood-red cap, glowing red eyes",
    "under slanting grey brows, a black maw with four fangs; the scythe slanted across him in his left fist, the blade up behind that shoulder (in profile, behind his back).",
]
SOURCES = [
    "D-431: Redcaps, melee, heavy; new creature; Sword Slash, as it is (3d4 at level 5+).",
    "D-436, D-437, D-438: four Redcaps in each witch's fight. Fae (the PM's brief).",
    "The PM's brief: a squat, wiry old fae in a blood-red cap and iron boots, with a scythe.",
    "The PM on pass 1: carry the scythe over a shoulder or slanted across him, never framing him;",
    "  heavier (broad hunched shoulders, thick arms, a barrel chest, big boots); meaner at 1x.",
]
GUESSES = [
    "- his skin, an ashen grey-green (fae, and apart from Lyra's and the townsfolk's);",
    "- the cap's shape: tall and pointed, its tip flopping back in profile;",
    "- 'old' shown only as grey hair and bushy grey brows now (pass 1's wisp of beard is gone, so the fangs read);",
    "- pointed ears; glowing red eyes; brows slanting down to his nose; a wide maw with four fangs;",
    "- a brown leather jerkin and belt with an iron buckle; bare fists;",
    "- the scythe in his left fist at his chest, slanted across him, the blade up behind his shoulder (Sword Slash is the scythe);",
    "- his size: the heroes' height with the cap, broader than any of them.",
]


def sheet():
    import present_fae as P
    return P.sheet("redcap", NAME, NOTE, build(), PAL, "dark-dwarf", SOURCES, GUESSES, pass_n=2)


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("redcap", build, PAL)
