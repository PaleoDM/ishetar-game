"""The Quickling's 24x24 map sprite, pass 2 (Chapter 3; D-438, D-439): fast melee, the skirmisher move type, with Scratch,
Expose Weakness and Steady Hands (Azrael's); three in Morgana's fight. A fae, and there's no painting: drawn from its
name and role and the PM's one line ("a tiny, blur-fast fae with little blades"), so the whole look is a guess.

Base: SF2's goblin (a small humanoid in a low crouch, knees bent, a weapon ready; its walk is a bounce), for pose,
proportions and walk only. The Quickling is smaller than the goblin, about three quarters of the heroes' height, in a
deeper crouch, with a little blade in each hand. It bounces: each B frame drops 1 px. "Blur-fast" is drawn as pale
speed streaks trailing behind it in profile, laid on raw, with no ring, so the measured edge ink is under 100% there.

Pass 2, to the PM's notes on pass 1 (mon_quickling_pass1.py, kept as a record): the side frames work, but from the
front and back the splayed legs and the two blades angled down and out made six thin legs under a round white dome,
a spider or a tick. Front and back now: the legs under its body in a runner's crouch, knees bent, the feet no wider
than its hips; the blades held close at its sides, points down, laid on with their own ink; the hair as three
spikes over a blue-grey head, so the face, the long ears out to the sides and the wide grin read first. Pass 1's
dust puffs in front and back B are gone (they added to the legs). The colours, the size, the side frames and the
unringed streaks stay.

    python3 -I mon_quickling.py            # writes out/mon-quickling-map.png (SF2 order)
    python3 -I mon_quickling.py down_a     # ASCII of one frame
    python3 -I mon_quickling.py --sheet    # the review sheet in .snaps/art/map/ (present_fae.py; never overwrites)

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

# 10 colours, ink included.
PAL = {
    "#": 0x000000,
    "S": 0x7684BC,  # skin, a dusky blue-grey
    "s": 0x464E80,  # skin in shade
    "H": 0xECF0F8,  # wild white hair; its teeth; the speed streaks
    "h": 0xA4AEC8,  # hair in shade; the dust
    "E": 0xF8E040,  # its eyes, yellow
    "R": 0xD8602C,  # a ragged red-orange scarf and loincloth
    "r": 0x8A3418,  # the rag in shade
    "I": 0xF4F8FF,  # the blades, bright
    "i": 0x7A8698,  # the blades in shade; the hilts
}
SHADOW = {22: (6, 18), 23: (8, 16)}

# ================================================================ front
HEAD_D = sym(5,
    ".........H..H",   # 5: wild white hair in three spikes, not a dome
    "........hH.hH",
    "........HH#HH",   # 7: the hairline, notched between the spikes
    "....sSS#SSSSS",   # 8: long pointed ears out to the sides
    ".....sS#SSESS",   # 9: yellow eyes
    "........S#HHH",   # 10: a wide grin, all teeth
    ".........s###",
    "..........sss")
BODY_D = sym(14,
    "........sRRrR",   # 14: the ragged scarf
    ".......sS.SSS",   # 15: thin arms close at its sides; a thin body
    ".......sS.rRR",   # 16: the ragged loincloth
    ".......SS.rRr",   # 17: its hands at its hips
    ".........sS.R",   # 18: a runner's crouch: the legs under it, knees bent
    ".........SS..",
    ".........sS..",
    ".........sSS.")   # 21: its feet, no wider than its hips
BLADES_D = sym(18,  # a little blade in each hand, held close at its side, point down; laid on with its own ink
    "......#I#....",
    "......#I#....",
    "......#I#....",
    ".......#.....")
LEGS_DB = sym(19,  # B: it drops 1 px, the knees bending deeper
    ".........sS..",
    ".........sS..",
    ".........SSs.")[19:22]

# ================================================================ profile, facing right: dashing
HEAD_R = rows(6,
    ".........H.H.H..........",   # 6: the hair streaming back
    "........HHHHHHH.........",
    ".......hHHHHHHSS........",
    "....sSSShHHSSESS........",   # 9: the long ear laid back; the eye
    ".......hHHSSSSSSS.......",   # 10: the nose
    "........hSS#H#HS........",   # 11: the grin
    ".........sSsss..........")
BODY_R = rows(13,
    "....Rr...RRRR...........",   # 13: the scarf, its ends flying out behind
    ".....rRRRRrRR...........",
    ".......sSSSS............",   # 15: its body, leaning into the dash
    "......rRRrR.............",   # 16: the loincloth
    ".....rRrRrS.............",
    "....sS....sS............",   # 18: mid-stride: the back leg out behind, the front leg forward
    "...sS......sS...........",
    "..sS.......sS...........",
    ".sS........sSS..........")
LEGS_RB = rows(19,  # B: the legs pass under it, 1 px lower
    "......sS.sS.............",
    ".....sS...sS............",
    "....sSS...sSS...........")[19:22]
ARM_R = rows(14,   # the near arm thrust forward, the blade out in front
    "...........sSS..........",
    ".............SS.........")
BLADE_R = rows(12,
    "...................I....",
    "..................iI....",
    "................iI......",
    "..............ii........")
STREAKS_R = rows(10,  # pale speed streaks trailing behind it, laid on raw (no ring)
    "hhhh....................",
    "........................",
    "........................",
    "........................",
    "........................",
    "hhh.....................",
    "........................",
    "........................",
    "hh......................")

# ================================================================ behind
HEAD_U = sym(5,   # from behind: the three spikes, the back of its head, the ears out to the sides
    ".........H..H",
    "........hH.hH",
    "........HH#HH",
    "....sSS#sSSSS",
    ".....sS#sSSSS",
    "........sSSSS",
    ".........sSSs",
    "..........sss")   # 12: the nape
BODY_U = sym(14,
    "........sRRRR",   # 14: the scarf, knotted behind
    ".......sS.SSS",
    ".......sS.rRR",
    ".......SS.rRr",
    ".........sS.R",
    ".........SS..",
    ".........sS..",
    ".........sSS.")
BLADES_U = BLADES_D


def build_frames():
    dn = lambda l: G.shift(l, 0, 1)  # noqa: E731
    out = {}
    out["down_a"] = G.paste(stack(BODY_D, HEAD_D), BLADES_D)
    out["down_b"] = G.paste(stack(K.legs(BODY_D, 19, LEGS_DB, 1), dn(HEAD_D)), dn(BLADES_D))
    out["right_a"] = G.paste(stack(BODY_R, HEAD_R, BLADE_R, ARM_R), STREAKS_R)
    out["right_b"] = G.paste(stack(K.legs(BODY_R, 18, LEGS_RB, 1), dn(HEAD_R), dn(BLADE_R), dn(ARM_R)), STREAKS_R)
    out["up_a"] = G.paste(stack(BODY_U, HEAD_U), BLADES_U)
    out["up_b"] = G.paste(stack(K.legs(BODY_U, 19, LEGS_DB, 1), dn(HEAD_U)), dn(BLADES_U))
    return out


def build():
    return K.finish(build_frames(), SHADOW)


NAME = "Quickling"
NOTE = [
    "Fast melee, the skirmisher move type: Scratch, Expose Weakness and Steady Hands (Azrael's); three in Morgana's fight (D-438, D-439). A fae; no painting.",
    "Pass 2 (front and back): a runner's crouch, legs under it, feet no wider than its hips; the blades close at its sides, points down; the hair as three",
    "spikes so the face, the long ears out to the sides and the wide grin read first. Kept: the colours, the size, the dashing profile and its streaks.",
]
SOURCES = [
    "D-438: Morgana's fight; 3 Quicklings (new creature, fast melee, the skirmisher move type): Scratch, as it is.",
    "D-439: plus Azrael's Expose Weakness and Steady Hands (acts twice if it doesn't move), as they are.",
    "The PM's brief: a tiny, blur-fast fae with little blades.",
    "The PM on pass 1: front and back read as a spider or a tick (six thin legs under a white dome); legs under it in a",
    "  runner's crouch, blades close at its sides, points down; the hair as spikes so the face, ears and grin read first.",
]
GUESSES = [
    "- its size: about three quarters of the heroes' height, big-headed, thin-limbed, in a crouch;",
    "- dusky blue-grey skin; wild white hair in spikes (three from the front); long pointed ears out to the sides; yellow eyes; a wide toothy grin;",
    "- a ragged red-orange scarf (its ends fly out behind when it dashes) and loincloth;",
    "- a little blade in each hand, held close at its side, point down (in profile, one thrust out in front);",
    "- 'blur-fast' as pale speed streaks trailing it in profile, laid on with no ring;",
    "- nothing shows Expose Weakness or Steady Hands.",
]


def sheet():
    import present_fae as P
    return P.sheet("quickling", NAME, NOTE, build(), PAL, "goblin", SOURCES, GUESSES, pass_n=2)


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("quickling", build, PAL)
