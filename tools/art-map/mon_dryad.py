"""The Dryad's 24x24 map sprite, pass 1 (Chapter 3; D-436): Shillelagh (Thump's free attack, melee) and Poison Spit (the
Death Dog's); three in Greensong's fight. A fae tree spirit, and there's no painting: drawn from its name and role and
the PM's one line ("a tree spirit, bark skin and leafy hair, with a wooden cudgel"), so the whole look is a guess.

Base: SF2's witch (a slim woman in a long robe flaring at the hem, a staff in one hand), for pose, proportions and
walk only. The robe becomes a gown of bark that flares into roots at the hem; the staff becomes a short knobbed
cudgel. Her walk is the witch's 1 px bob (here B sinks, so her leaves never touch the frame's top) and the hem's roots shift.

    python3 -I mon_dryad.py            # writes out/mon-dryad-map.png (SF2 order)
    python3 -I mon_dryad.py down_a     # ASCII of one frame
    python3 -I mon_dryad.py --sheet    # the review sheet in .snaps/art/map/ (present_fae.py; never overwrites)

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
from mon_kit import rows, stack, sym  # noqa: E402

# 11 colours, ink included.
PAL = {
    "#": 0x000000,
    "L": 0x8CCC48,  # leaves, lit
    "l": 0x3E7C2C,  # leaves in shade
    "F": 0xF0A0C0,  # a few blossoms in the leaves
    "H": 0xC8A474,  # bark, lit: her face, her arms
    "B": 0x9A7448,  # bark
    "b": 0x5E4228,  # bark's furrows
    "G": 0xE0FF90,  # her eyes, glowing sap-green
    "T": 0x7A4E34,  # the cudgel, blackthorn
    "t": 0x3E2818,  # the cudgel in shade
    "M": 0x6E8A3C,  # moss on the roots
}
SHADOW = {22: (5, 19), 23: (7, 17)}

# ================================================================ front
HAIR_D = sym(1,   # leaves round her face and down past her shoulders, in clumps; leaf tips at the edge; a few blossoms
    "..........L.L",
    ".......LLLlLF",
    "......LL#LLLL",
    ".....L.LLLLlL",
    "......L#LLLLL",
    ".....LLLlLLLL",
    "......l#LFLLL",
    ".....LlLlLLLL",
    "......L#lLLLL",
    ".....lLlLLLLL",
    "......l#LlLLL",
    ".....l.lLlLLL",
    "......l.lL...",
    ".......l.....")
FACE_D = sym(4,
    "..........HHH",
    ".........HHbH",   # 5: the bark's grain down her brow
    ".........HGHb",   # 6: glowing eyes
    ".........bHHb",
    ".........bHbH",   # 8: furrowed cheeks
    "..........HH#",   # 9: a small dark mouth
    "...........HH")
BODY_D = sym(11,
    "...........HH",   # 11: her neck
    "........HBbBB",   # 12: bark shoulders; her arms, the bark lit
    "........HBbBB",
    "........HBbBB",
    "........H.bBB",   # 15: her waist
    "........H.BbB",   # 16: her hands
    ".........BbBB",   # 17: the gown of bark, its grain running down
    "........BBbBB",
    ".......BBbBBB",
    "......BbBBbBB",
    ".....bMb.bBbB")   # 21: the hem splits into roots, moss on them
HEM_DB = sym(20,   # B: she sinks 1 px, the gown gathers and the roots draw in
    "......BBbBBbB",
    ".....bbMbbBbB")[20:22]
CUDGEL_D = rows(8,  # in her right hand, raised out at her side: a knobbed blackthorn club
    "...TT...................",
    "..TTTt..................",
    "..tTTt..................",
    "...tTt..................",
    "....Tt..................",
    ".....Tt.................",
    ".....Tt.................",
    "......HH................",   # 15: her fist
    ".......t................")

# ================================================================ profile, facing right
HAIR_R = rows(1,
    ".........L.L............",
    ".......LL#LLLF..........",
    "......L#LLlL#LL.........",
    ".....L.LlL#LLLL.........",
    "......L#LFlLL...........",
    ".....LlLL#LL............",
    "......L#lLLL............",
    ".....lLLL#L.............",
    "......L#LLL.............",
    ".....lLLl#L.............",
    "......l#lL..............",
    ".....l.lLl..............",
    "......l.l...............",
    ".......l................")
FACE_R = rows(4,
    "...........HHH..........",
    "..........HHbHH.........",   # 5: the grain down her brow
    "..........HbHGH.........",   # 6: the glowing eye
    "..........bHHHHH........",   # 7: the nose
    "..........HbHHH.........",
    "...........HH#H.........",   # 9: the mouth
    "............HH..........")
BODY_R = rows(11,
    "...........HH...........",
    "..........BBbB..........",
    ".........BBbBB..........",
    ".........BbBBB..........",
    "..........bBB...........",   # 15: her waist
    "..........BbBB..........",
    ".........BBbBBB.........",
    "........BBbBBBB.........",
    ".......BbBBbBBBB........",
    "......BbBBbBBBbBB.......",
    ".....bMb.bBbB.bMb.......")   # 21: the roots
HEM_RB = rows(20,
    "......BbBBbBBBbB........",
    ".....bMbbBbBbbMb........")[20:22]
ARM_R = rows(12,   # the near arm, forward to the cudgel
    "...........H............",
    "...........HH...........",
    "............HHH.........")
CUDGEL_R = rows(7,  # raised in front of her, the knob up and forward
    "..................TT....",
    ".................TTTt...",
    ".................tTTt...",
    ".................tTt....",
    "................Tt......",
    "...............Tt.......",
    "..............Tt........",
    "............tT..........")

# ================================================================ behind
HAIR_U = sym(1,   # the leaves fall down her back, in clumps, and a long lock between her arms
    "..........L.L",
    ".......LL#lLF",
    "......L#lLL#L",
    ".....L.LL#LlL",
    "......L#LLL#L",
    ".....LL#lLlL#",
    "......l#LFL#L",
    ".....L#LlL#lL",
    "......LL#LLL#",
    ".......l#LlL#",
    "..........LlL",   # 11: a long lock down her back, between her arms
    "..........l#l",
    "..........LlL",
    "..........l.l")
BODY_U = sym(11,
    "...........BB",
    "........HBBBB",
    "........HBBBB",
    "........HBBBB",
    "........H.BbB",
    "........H.BbB",
    ".........BbBB",
    "........BBbBB",
    ".......BBbBBB",
    "......BbBBbBB",
    ".....bMb.bBbB")
HEM_UB = HEM_DB
CUDGEL_U = G.mirror(CUDGEL_D)


def build_frames():
    dn = lambda l: G.shift(l, 0, 1)  # noqa: E731
    out = {}
    out["down_a"] = stack(HAIR_D, BODY_D, FACE_D, CUDGEL_D)
    out["down_b"] = stack(dn(HAIR_D), K.legs(BODY_D, 19, HEM_DB, 1), dn(FACE_D), dn(CUDGEL_D))
    out["right_a"] = stack(HAIR_R, BODY_R, FACE_R, CUDGEL_R, ARM_R)
    out["right_b"] = stack(dn(HAIR_R), K.legs(BODY_R, 19, HEM_RB, 1), dn(FACE_R), dn(CUDGEL_R), dn(ARM_R))
    out["up_a"] = stack(CUDGEL_U, BODY_U, HAIR_U)
    out["up_b"] = stack(dn(CUDGEL_U), K.legs(BODY_U, 19, HEM_UB, 1), dn(HAIR_U))
    return out


def build():
    return K.finish(build_frames(), SHADOW)


NAME = "Dryad"
NOTE = [
    "Shillelagh (Thump's free attack, melee) and Poison Spit (the Death Dog's); three in Greensong's fight (D-436). A fae tree spirit; no painting, so the look is a guess.",
    "A slim woman of bark: a lit-bark face with glowing sap-green eyes and furrowed cheeks; leafy hair in clumps, with a few pink blossoms, to below her shoulders;",
    "a gown of bark, its grain running down, flaring into mossy roots at the hem; a knobbed blackthorn cudgel raised in her right hand. From behind she is a small tree.",
]
SOURCES = [
    "D-436: Greensong's fight; 3 Dryads (new creature): Shillelagh (Thump's free attack, melee) and Poison Spit",
    "  (the Death Dog's), as they are; not Spore Shot, \"so it's not double poison\". Fae (the PM's brief).",
    "The PM's brief: a tree spirit, bark skin and leafy hair, with a wooden cudgel.",
]
GUESSES = [
    "- a woman, slim, the heroes' height; her face is bark too, a lighter grain than her body;",
    "- glowing sap-green eyes; a small dark mouth; no nose from the front;",
    "- the hair: clumps of bright leaves to below her shoulders, a long lock down her back, a few pink blossoms;",
    "- her body: a gown of bark (no legs), flaring into roots with moss on them; she glides, as the witch's robe does;",
    "- the cudgel: a short blackthorn club with a knob, raised out at her side in her right hand;",
    "- nothing shows the Poison Spit.",
]


def sheet():
    import present_fae as P
    return P.sheet("dryad", NAME, NOTE, build(), PAL, "witch", SOURCES, GUESSES)


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("dryad", build, PAL)
