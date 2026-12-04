"""The ghoul's 24x24 map sprite, pass 2 (D-370): one of Kareth's banner dead at the Braided Spear, 4 per fight. The
locked design is a fast melee glass cannon (skirmisher, SPD 4, the fastest enemy so far) whose signature is
Paralyzing Tongue, a melee lash that holds its target. Pass 1 (in git) drew the old "brute, Numbing Claw": a low,
wide crouch with its arms arched to the ground, 18-19 rows high. Pass 2 keeps the gaunt grave-green corpse, the
yellow eyes and Kareth's crimson rag, and makes it a predator: up on its haunches, claws raised either side of its
head, ready to spring, and a long red tongue lolling from its bared teeth. 21-23 rows high. Its walk is a quick
scuttle: each B frame rises 1 px with the legs gathered or switched and the claws flexed.

    python3 -I mon_ghoul.py            # writes out/mon-ghoul-map.png (SF2 order)
    python3 -I mon_ghoul.py down_a     # ASCII of one frame
    python3 -I mon_ghoul.py --sheet    # the review sheet, .snaps/art/map/mon-ghoul-pass2.png
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
from mon_kit import E, ORDER, rows, stack, sym, touch  # noqa: E402

# 9 colours, ink included: pass 1's grave-green skin, Kareth's crimson, the eyes' glow and bone, and the tongue.
PAL = {
    "#": 0x000000,
    "S": 0xD0E0B0,  # skin, lit
    "s": 0x90A47C,  # skin
    "k": 0x4C5C44,  # skin shade
    "R": 0xB82C3C,  # the banner's crimson
    "r": 0x5C1820,  # crimson shade, the open mouth
    "Y": 0xF8E858,  # eyes
    "W": 0xF4F0E4,  # claws, teeth (the highlight)
    "T": 0xE8687C,  # the tongue
}
SHADOW = {21: (5, 18), 22: (4, 19), 23: (6, 17)}
MATS = [("s", "S", "k"), ("R", "R", "r")]


def frame(*layers):
    return K.light(stack(*layers), MATS)


# ================================================================ front
# up on its haunches: hunched shoulders, ribs, the rag, legs bent wide to spring
BODY_D = sym(7,
    "....sss......",
    "...sssss.....",
    "...ssssss....",
    "....sssssssss",
    ".....ssss#sss",
    "......sss#s#s",
    "......ss#s#s#",
    "......sss#s#s",
    "......RRRRRRR",
    ".....RrRRrRRr",
    ".....sss.r.r.",
    "....sss......",
    "...sss.......",
    "...ss........",
    "..WsW........")
# the claws raised either side of the head
ARMS_D = sym(2,
    "..W.W........",
    "..W.W.W......",
    "..WssW.......",
    "..sss........",
    ".ss..........",
    ".ss..........",
    ".sss.........",
    "..sss........")
# the head sunk between the shoulders: a heavy brow, yellow eyes, the teeth bared on an open mouth and the tongue
# lolling out over the lip and down the chest
HEAD_D = rows(3,
    ".........sssssss........",
    "........sssssssss.......",
    "........k##sss##k.......",
    "........kYYsssYYk.......",
    "........sssskssss.......",
    "........#WWWWWWW#.......",
    "........#rrTTTrr#.......",
    ".........sWTTrWs........",
    "..........TT............",
    "..........T.............")

# profile, facing right: the lunge: head low and forward with the tongue hanging, back hunched, the near claw
# reaching ahead, the far one drawn back, the rear leg driving and the front one bent under
BODY_R = rows(6,
    "........sss.............",
    ".......sssss............",
    "......sssssss...........",
    "......sssssssss.........",
    ".....ssss#ss#sss........",
    ".....sss#ss#ss..........",
    "......sss#ss#s..........",
    ".......ssssss...........",
    ".......RRRRRR...........",
    "......RrRRrRRr..........",
    "......sss..sss..........",
    ".....sss....sss.........",
    "....sss......ss.........",
    "...sss.......ss.........",
    "..WWs.......WWsW........")
HEAD_R = rows(5,
    "............ssss........",
    "...........ssssss.......",
    "...........sssk##s......",
    "...........sssskYYs.....",
    "............sssssss.....",
    ".............s#WWWWW....",
    "..............#rTTr.....",
    "...............sWTW.....",
    ".................TT.....",
    "..................T.....")
NEAR_ARM_R = rows(10, "............sss.......", ".............sss......", "..............ssss....",
                  "................sssW.", "..................sWW", "...................W.")
FAR_ARM_R = rows(9, "......kk", ".....kkk", "....kk..", "...kk...", "..WkW...", "..W.W...")

# behind: the bald crown sunk between the shoulders, the spine knuckled down the back, the claws raised
BODY_U = sym(7,
    "....sss......",
    "...sssss.....",
    "...ssssss....",
    "....sssssssss",
    ".....sssss#s#",
    "......sssss#s",
    "......sss#s#s",
    "......sssss#s",
    "......RRRRRRR",
    ".....RrRRrRRr",
    ".....sss.r.r.",
    "....sss......",
    "...sss.......",
    "...ss........",
    "..WsW........")
HEAD_U = rows(3,
    ".........sssssss........",
    "........sssssssss.......",
    "........sssssssss.......",
    "........sssksksss.......",
    "........ssksssksss......",
    ".........sssssss........",
    "..........sssss.........")
ARMS_U = ARMS_D

# the B frames: 1 px higher, the legs gathered (front, back) or switched (profile), the claws flexed
LEGS_D_B = sym(17, ".....sss.r.r.", ".....sss.....", "....sss......", "....ss.......", "...WsW.......")
LEGS_R_B = rows(16, "......sss..sss..........", ".......sss.sss..........", "........ssss............",
                ".......ss..sss..........", "......ss.....ss.........", ".....WWs......WWsW......")
CLAWS_FLEX_D = sym(1,
    "...W.W.......",
    "..W.W.W......",
    "..WssW.......",
    "..sss........",
    ".ss..........",
    ".ss..........",
    ".ss..........",
    ".sss.........",
    "..sss........")


def build_frames():
    out = {}
    out["down_a"] = frame(BODY_D, ARMS_D, HEAD_D)
    out["down_b"] = frame(G.paste(K.cut(G.shift(BODY_D, 0, -1), 16), LEGS_D_B), CLAWS_FLEX_D, G.shift(HEAD_D, 0, -1))
    out["right_a"] = frame(FAR_ARM_R, BODY_R, HEAD_R, NEAR_ARM_R)
    out["right_b"] = frame(G.shift(FAR_ARM_R, 1, -1), G.paste(K.cut(G.shift(BODY_R, 0, -1), 16), LEGS_R_B),
                           G.shift(HEAD_R, 0, -1), G.shift(NEAR_ARM_R, -1, -1))
    out["up_a"] = frame(BODY_U, HEAD_U, ARMS_U)
    out["up_b"] = frame(G.paste(K.cut(G.shift(BODY_U, 0, -1), 16), LEGS_D_B), G.shift(HEAD_U, 0, -1), CLAWS_FLEX_D)
    return out


FRAMES = build_frames()


def build():
    return K.finish(FRAMES, SHADOW)


NAME = "Ghoul"
NOTE = [
    "One of Kareth's banner dead at the Braided Spear (D-370): a fast melee glass cannon, skirmisher, SPD 4, Paralyzing Tongue. Pass 2 of the draft: the",
    "gaunt grave-green corpse, yellow eyes and crimson rag kept; the old brute's low arch (18-19 rows) raised into a predator up on its haunches, claws high",
    "either side of its head, a long red tongue lolling from its bared teeth (21-23 rows). A quick scuttle: each B frame 1 px higher, legs gathered or switched.",
]
SOURCES = [
    "D-370: the Braided Spear's fast melee glass cannon, 4 of them; skirmisher, cunning, SPD 4;",
    "  Scratch and Paralyzing Tongue (a melee lash that holds its target for a turn).",
    "The coordinator: start from pass 1 (its notes said brute, Numbing Claw); a quick, predatory",
    "  skirmisher; a hint of the tongue in the face if it reads at 24x24; pass 1's height (18-19,",
    "  under the SF2 refs) and opaque px as a lead.",
    "Kept from pass 1: the grave-green skin, the yellow eyes, Kareth's crimson rag.",
]


def pass1_strip():
    """Pass 1 as committed, rebuilt from git for the comparison strip (nothing written)."""
    from present import strip_of
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    rel = os.path.relpath(os.path.join(HERE, "mon_ghoul.py"), root)
    src = subprocess.run(["git", "show", "HEAD:" + rel], cwd=root, capture_output=True, text=True).stdout
    ns = {"__name__": "mon_ghoul_pass1", "__file__": os.path.join(HERE, "mon_ghoul.py")}
    exec(compile(src, "mon_ghoul pass 1 (git HEAD)", "exec"), ns)
    fr = ns["build"]()
    return strip_of([G.to_image(fr[k], ns["PAL"]) for k in ORDER])


def sheet():
    import mon_skeleton_soldier as SS
    import mon_skeleton_archer as SA
    s, a, g = SS.build(), SA.build(), build()
    cast = [(g, PAL, "down_a", 2, 6), (g, PAL, "left_b", 5, 6), (s, SS.PAL, "down_a", 7, 6), (g, PAL, "right_a", 1, 8),
            (a, SA.PAL, "down_a", 4, 8), (g, PAL, "down_b", 6, 9), (s, SS.PAL, "left_a", 8, 9), (a, SA.PAL, "up_a", 3, 10)]
    return SS.review_sheet("ghoul", NAME, NOTE, build(), PAL, "zombie", SOURCES, [
        ("Four ghouls among soldiers and archers on the Braided Spear (its approved tiles), 3x and 1x",
         SS.crowd("spear", (0, 5, 9, 10), cast))],
        pass_n=2, extra=[("Pass 1 (git HEAD), for comparison: 4x and 1x", pass1_strip())])


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("ghoul", build, PAL)
