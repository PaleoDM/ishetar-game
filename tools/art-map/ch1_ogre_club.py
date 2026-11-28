"""The ogre with the club, 24x24, Q-27: the user's own sprite of it from the original game (Art Assets/Monster
Sprites/Ogre Club *.png) redrawn to the map-sprite grammar. A hulking olive-green ogre: a big bald head with small
pointed ears, a heavy brow over small eyes, a broad nose, an underbite with two tusks; leather pads on both
shoulders and a strap across the bare chest; a belt with a buckle, a leather kilt, bracers, bare feet; a great
wooden club carried over its shoulder. Base for pose, proportions and walk: Shining Force II's cyclops
(enemies/cyclops.png, the map-size frames), the bald brute with the broad shoulders and short legs (D-103).
The ogre's body is shared with the crossbow ogre and the ogre mage (ch1_ogre_crossbow.py, ch1_ogre_mage.py).

    python3 -I ch1_ogre_club.py            # writes out/ch1-ogre-club-map.png (SF2 order)
    python3 -I ch1_ogre_club.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402

# 10 colours, ink included. Shared tones: the leather is the pads, the strap, the belt, the kilt and the bracers;
# the club is the leather's wood (its light) and the skin's shade is the club's grain.
PAL = {
    "#": 0x000000,
    "S": 0xC8D08C,  # skin, lit
    "s": 0x98A25C,  # skin
    "k": 0x5E6A32,  # skin, shade
    "L": 0xA46C3C,  # leather, lit; the club
    "l": 0x64401E,  # leather, dark; the club's grain
    "T": 0xEEE6C8,  # tusks, toenails
    "G": 0xB4B8BC,  # the buckle (iron)
    "W": 0xC48C50,  # the club, lit
}
ORDER = K.ORDER
SHADOW = {21: (3, 21), 22: (3, 21), 23: (4, 20)}
E = K.E

def sym(*half):
    """A front view from its left half and centre column (13 keys a row), mirrored about column 12."""
    return [h + h[:12][::-1][:11] for h in half]


def flip12(rows):
    """Mirrored about column 12, the axis the front views are drawn on (G.mirror flips about 11.5)."""
    return ["." + r[1:][::-1] for r in G.norm(rows)]


def close_top(rows):
    """What a high frame lifts into row 0 closes in ink there, as the outline would above it."""
    return ["".join("#" if c not in ".#" else c for c in rows[0])] + list(rows[1:])


# ---------------------------------------------------------------- down A (base: the cyclops's down)
# A hulk as broad as the frame: the head sunk low between huge shoulders, the leather pads out to the frame's
# edges, a big chest over a bigger gut, arms like trunks with big fists, short thick legs planted wide. The head:
# a bald dome, small ears, the brow an ink bar over each eye, the eyes under its inner end, the broad nose, the
# mouth's ink line with the tusks rising out of the underbite. The strap from its left shoulder to its right hip,
# the belt and its iron buckle, the kilt in panels, bare feet. Its right arm hangs with the fist at the kilt; its
# left is raised, the fist on its shoulder gripping the club, which lies over the shoulder and behind its head.
BODY_DOWN = K.rows(4, *sym(
    ".......kkSSSS",
    ".....LLkkSSSS",
    "....LLLLkSSSS",
    "...LLLLLksSSS",
    "..LLLLlLsSSSS",
    "..LLlllLSSsSS",
    "..lllll#sSSSs",
    ".......#sSsss",
    ".......sSSsss",
    ".......sSssss",
    ".......sSsssS",
    "......lllllll",
    ".......LLlLLl",
    ".......LLlLLl",
    ".......lLllLl",
))
STRAP_DOWN = K.rows(8,
    "...............Ll.......",
    "..............Ll........",
    ".............Ll.........",
    "............Ll..........",
    "...........Ll...........",
    "..........Ll............",
    ".........Ll.............",
    "...........GGG..........",
)
LEGS_DOWN = K.rows(19,
    ".......sSSk...sSSk......",
    ".......sSSk...sSSk......",
    "......TsSSkT.TsSSkT.....",
)
# the high frame: the left foot steps
LEGS_DOWN_B = K.rows(19,
    ".......sSSk...sSSk......",
    "......TsSSkT..sSSk......",
    ".............TsSSkT.....",
)
HEAD_DOWN = K.rows(4, *sym(
    ".........SSSS",
    "........SSSSS",
    "........S###k",
    ".......sSS#Sk",
    "........SSSkS",
    "........s#T##",
    ".........sksk",
    "..........kkk",
))
ARM_HANG = K.rows(11,
    "..sSSs..................",
    "..sSSk..................",
    ".sSSsk..................",
    ".llLll..................",
    ".lLlll..................",
    ".SSSsk..................",
    ".SSssk..................",
    "..sskk..................",
)
ARM_CLUB = K.rows(1,
    "...............SSs......",
    "..............SSSssk....",
    "..............sSsssk....",
    "...............ssskk....",
    ".................lLll...",
    ".................lLll...",
    "..................sSsk..",
    "..................sSsk..",
    "..................sSsk..",
    "..................ssSsk.",
    "..................kssk..",
)
# the club across the back of its neck, above the sunk head: the big end out past its right shoulder, the
# handle in the raised fist
CLUB_DOWN = K.rows(1,
    ".lWWWLlllllll...........",
    ".LWWWWWWWWWWWWWl........",
    ".lLLWWLLLLLLLLLll.......",
    "..llLLl.................",
)

# up A: from behind. The back of the head sunk between the shoulders, the nape's fold; the pads, the strap across
# the back, the spine, the belt and the kilt. The club arm is on the viewer's left now, the club over that shoulder
# and up past the head.
HEAD_UP = K.rows(4, *sym(
    ".........SSSS",
    "........SSSSS",
    "........SSSSS",
    ".......sSSSSS",
    "........sSSSs",
    "........sssSs",
    ".........kkkk",
    "..........kkk",
))
BODY_UP = G.paste(BODY_DOWN, K.rows(11,
    "............k...........",
    "............k...........",
    "...........sks..........",
    "............k...........",
))
STRAP_UP = flip12(K.cut(STRAP_DOWN, 15))

# right A: three-quarter, facing right, the stride. The hunched back and the near pad, the head thrust forward
# and low: the dome, the ear, the brow and one eye, the broad nose, the underbite with its tusk; the chest and the
# gut out in front, the belt, the kilt; the near arm raised, its fist on the shoulder gripping the club, which
# lies back over the hunch; the far arm hanging past the gut, its fist below it.
BODY_SIDE = K.rows(4,
    "........kSSS............",
    "....LLLLkSSSS...........",
    "...LLLLLLkSSSS..........",
    "..LLLLLLLksSSSS.........",
    "..LLLLlLLsSSSSSs........",
    "..LlllllLSSSSsssk.......",
    "..llllll#sSSSsssk.......",
    "...ksss##sSSsssssk......",
    "...kssssssSSssssssk.....",
    "...ksssssssSsssssssk....",
    "...ksssssssSssssssk.....",
    "...lllllllllllGllll.....",
    "....LLlLLlLLlLLlLL......",
    "....LLlLLlLLlLLlLL......",
    "....lLlLllLllLlLll......",
)
HEAD_SIDE = K.rows(3,
    "...........SSSS.........",
    "..........SSSSSSs.......",
    "..........SSSS##Ss......",
    "..........kSSSS#SSS.....",
    "..........SSSSSSkSSs....",
    "..........sSSSS#T##k....",
    "...........sssskssk.....",
    "............kkkkk.......",
)
LEGS_SIDE = K.rows(19,
    ".....sSSk.....sSSk......",
    "....sSSk.......sSSk.....",
    "...TsSSkT.....TsSSkT....",
)
# the pass: the feet together under it, the body 1 px higher
LEGS_SIDE_B = K.rows(18,
    "........sSSksSSk........",
    "........sSSksSSk........",
    "........sSSksSSk........",
    ".......TsSSTsSSkT.......",
)
ARM_SIDE = K.rows(2,
    "........SSSs............",
    ".......SSSssk...........",
    ".......sSsssk...........",
    "......lLll..............",
    "......lLll..............",
    ".....sSsk...............",
    ".....sSsk...............",
    "....ssSsk...............",
    "....kssk................",
)
FAR_ARM_SIDE = K.rows(11,
    "..................sSs...",
    "..................sSsk..",
    "...................sSsk.",
    "..................lLll..",
    "..................lLll..",
    ".................SSSsk..",
    ".................SSssk..",
    "..................sskk..",
)
CLUB_SIDE = K.rows(0,
    ".lWWWL..................",
    ".LWWWWLLl...............",
    ".lLLWWWLLll.............",
    "...llLLWWLl.............",
    ".......llL..............",
)


def lift(*layers):
    return [G.shift(G.norm(l), 0, -1) for l in layers]


def build():
    body_down = G.paste(G.paste(BODY_DOWN, STRAP_DOWN), LEGS_DOWN)
    body_up = G.paste(G.paste(BODY_UP, STRAP_UP), LEGS_DOWN)
    body_side = G.paste(BODY_SIDE, LEGS_SIDE)
    fr = {
        "down_a": K.stack(CLUB_DOWN, body_down, HEAD_DOWN, ARM_HANG, ARM_CLUB),
        "up_a": K.stack(flip12(CLUB_DOWN), body_up, HEAD_UP, flip12(ARM_HANG), flip12(ARM_CLUB)),
        "right_a": K.stack(CLUB_SIDE, FAR_ARM_SIDE, body_side, HEAD_SIDE, ARM_SIDE),
    }
    c, bd, h, ah, ac = lift(CLUB_DOWN, K.cut(body_down, 19), HEAD_DOWN, ARM_HANG, ARM_CLUB)
    fr["down_b"] = close_top(K.stack(c, G.paste(bd, LEGS_DOWN_B), h, G.shift(ah, 0, -1), ac))
    cu, bu, hu, ahu, acu = lift(flip12(CLUB_DOWN), K.cut(body_up, 19), HEAD_UP, flip12(ARM_HANG), flip12(ARM_CLUB))
    fr["up_b"] = close_top(K.stack(cu, G.paste(bu, flip12(LEGS_DOWN_B)), hu, G.shift(ahu, 0, -1), acu))
    cs, fs, bs, hs, as_ = lift(CLUB_SIDE, FAR_ARM_SIDE, K.cut(body_side, 18), HEAD_SIDE, ARM_SIDE)
    fr["right_b"] = close_top(K.stack(cs, fs, G.paste(bs, LEGS_SIDE_B), hs, as_))
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-ogre-club-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-ogre-club-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
