"""The Quickling's 24x24 map sprite, pass 1, kept as a record (the PM sent its front and back back; pass 2 is
mon_quickling.py) (Chapter 3; D-438, D-439): fast melee, the skirmisher move type, with Scratch,
Expose Weakness and Steady Hands (Azrael's); three in Morgana's fight. A fae, and there's no painting: drawn from its
name and role and the PM's one line ("a tiny, blur-fast fae with little blades"), so the whole look is a guess.

Base: SF2's goblin (a small humanoid in a low crouch, knees bent, a weapon ready; its walk is a bounce), for pose,
proportions and walk only. The Quickling is smaller than the goblin, about three quarters of the heroes' height, in a
deeper crouch, with a little blade in each hand. It bounces: each B frame drops 1 px onto knees spread wider. "Blur-
fast" is drawn as pale speed streaks trailing behind it in profile, and from the front and back as a dust puff
kicked up at its feet in B; both are laid on raw, with no ring, so the measured edge ink is under 100% there.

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
HEAD_D = sym(6,
    "..........H.H",   # 6: wild white hair in spikes
    ".........HHHH",
    "......s.HHhHH",   # 8: big pointed ears, up and out
    ".......sSHSSS",
    "........SSESS",   # 10: yellow eyes
    ".........S#H#",   # 11: a wide grin, two teeth
    "..........sss")
BODY_D = sym(14,
    "........sRRrR",   # 14: the ragged scarf
    ".......sS.SSS",   # 15: thin arms; a thin body
    ".......sS.rRR",   # 16: the ragged loincloth
    "......SS..rRr",   # 17: its hands
    "........sS.R.",   # 18: crouched, knees out
    ".......sS....",
    ".......sS....",
    "......sSS....")   # 21: its feet
BLADES_D = sym(17,  # a little blade in each hand, held point down and out
    "......i......",
    ".....iI......",
    "....iI.......",
    "...iI........",
    "...I.........")


LEGS_DB = sym(19,  # B: it drops 1 px onto knees spread wider
    "......sS.....",
    ".....sS......",
    "....sSS......")[19:22]
DUST_DB = rows(20,  # B: a puff of dust kicked up at each foot
    "..h..................h..",
    ".hh..................hh.")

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
HEAD_U = sym(6,
    "..........H.H",
    ".........HHHH",
    "......s.HHhHH",   # 8: the ears
    ".......sShHHH",
    "........hHHhH",
    ".........hHHh",
    "..........sss")   # 12: the nape
BODY_U = sym(14,
    "........sRRRR",   # 14: the scarf, knotted behind
    ".......sS.SSS",
    ".......sS.rRR",
    "......SS..rRr",
    "........sS.R.",
    ".......sS....",
    ".......sS....",
    "......sSS....")
BLADES_U = BLADES_D


def build_frames():
    dn = lambda l: G.shift(l, 0, 1)  # noqa: E731
    out = {}
    out["down_a"] = stack(BLADES_D, BODY_D, HEAD_D)
    out["down_b"] = G.paste(stack(dn(BLADES_D), K.legs(BODY_D, 18, LEGS_DB, 1), dn(HEAD_D)), DUST_DB)
    out["right_a"] = G.paste(stack(BODY_R, HEAD_R, BLADE_R, ARM_R), STREAKS_R)
    out["right_b"] = G.paste(stack(K.legs(BODY_R, 18, LEGS_RB, 1), dn(HEAD_R), dn(BLADE_R), dn(ARM_R)), STREAKS_R)
    out["up_a"] = stack(BLADES_U, BODY_U, HEAD_U)
    out["up_b"] = G.paste(stack(dn(BLADES_U), K.legs(BODY_U, 18, LEGS_DB, 1), dn(HEAD_U)), DUST_DB)
    return out


def build():
    return K.finish(build_frames(), SHADOW)


NAME = "Quickling"
NOTE = [
    "Fast melee, the skirmisher move type: Scratch, Expose Weakness and Steady Hands (Azrael's); three in Morgana's fight (D-438, D-439). A fae; no painting.",
    "A tiny imp, about three quarters of the heroes' height: dusky blue-grey skin, wild white hair in spikes, long pointed ears, yellow eyes, a toothy grin;",
    "a ragged red-orange scarf and loincloth; a little blade in each hand. Blur-fast: pale streaks trail it in profile, and in B it kicks up dust.",
]
SOURCES = [
    "D-438: Morgana's fight; 3 Quicklings (new creature, fast melee, the skirmisher move type): Scratch, as it is.",
    "D-439: plus Azrael's Expose Weakness and Steady Hands (acts twice if it doesn't move), as they are.",
    "The PM's brief: a tiny, blur-fast fae with little blades.",
]
GUESSES = [
    "- its size: about three quarters of the heroes' height, big-headed, thin-limbed, in a crouch;",
    "- dusky blue-grey skin; wild white hair in spikes; long pointed ears; yellow eyes; a toothy grin;",
    "- a ragged red-orange scarf (its ends fly out behind when it dashes) and loincloth;",
    "- a little blade in each hand, held point down and out (in profile, one thrust out in front);",
    "- 'blur-fast' as pale speed streaks trailing it in profile and dust puffs at its feet in B, both laid on with no ring;",
    "- nothing shows Expose Weakness or Steady Hands.",
]


if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(G.ascii(build()[k], k))
