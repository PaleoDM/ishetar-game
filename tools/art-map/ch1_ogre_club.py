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
SHADOW = {21: (4, 20), 22: (4, 20), 23: (5, 19)}
E = K.E

# ---------------------------------------------------------------- down A (base: the cyclops's down)
# The head: a bald dome, the ears small and pointed, the brow an ink bar over each eye, the eyes single ink pixels
# under its inner end, the broad nose, the mouth's ink line with the tusks rising out of the underbite. The leather
# pads, the strap from its left shoulder to its right hip, the belt and buckle, the kilt in panels, thick legs,
# bare feet. Its right arm hangs with the fist at the kilt; its left is raised, the hand at the shoulder holding
# the club, which rests behind its head.
def sym(*half):
    """A front view from its left half and centre column (13 keys a row), mirrored about column 12."""
    return [h + h[:12][::-1][:11] for h in half]


HEAD_DOWN = K.rows(1, *sym(
    "..........SSS",
    ".........SSSS",
    "........SSSSS",
    ".......SS###k",
    ".......sSS#SS",
    "........SSSkS",
    "........s#T##",
    ".........sksk",
))
BODY_DOWN = K.rows(9,
    ".....LLLLsSsssskLLLL....",
    "....LLLLlSSsssslLLLlL...",
    "....LlllSSsssslksLlll...",
    "....lll#SsSssslsk#lll...",
    "....Ss#sSsSsslssk#......",
    "....Ss#ssSsslsssk#......",
    "....ll#llllllGlllll#....",
)
KILT_DOWN = K.rows(16,
    ".......LLlLLlLLlLLl.....",
    ".......LLlLLlLLlLLl.....",
    ".......lLlLllLlllLl.....",
)
ARM_HANG = K.rows(13,
    "....Ss..................",
    "....Ss..................",
    "...lllL.................",
    "...SSss.................",
    "...sssk.................",
)
# its left forearm angles up from the elbow, out at its side, to the fist at the shoulder
ARM_CLUB = K.rows(8,
    "................SSs.....",
    "...............SSssk....",
    "................lllS....",
    "..................lSs...",
    "..................sSsk..",
    "...................ssk..",
)
CLUB_DOWN = K.rows(0,
    "...LWWW.................",
    "..LWWWWL................",
    "..lWWWLLL...............",
    "..llWWLLLl..............",
    "....llLWWLl.............",
    "......llLWWL............",
    "........llLWL...........",
    "..........llLW..........",
    "............llLW........",
    "..............lL........",
)


def flip12(rows):
    """Mirrored about column 12, the axis the front views are drawn on (G.mirror flips about 11.5)."""
    return ["." + r[1:][::-1] for r in G.norm(rows)]


def close_top(rows):
    """What a high frame lifts into row 0 closes in ink there, as the outline would above it."""
    return ["".join("#" if c not in ".#" else c for c in rows[0])] + list(rows[1:])


# up A: from behind. The bald dome and the ears, the nape's folds; the pads, the strap across the back, the belt and
# the kilt from behind. The club arm is now on the viewer's left, the club across the back of its neck to the upper
# right, in front of the head.
HEAD_UP = K.rows(1, *sym(
    "..........SSS",
    ".........SSSS",
    "........SSSSS",
    ".......SSSSSS",
    ".......sSSSSs",
    "........sSSSs",
    "........ssSss",
    ".........kkkk",
))
BODY_UP = G.paste(flip12(BODY_DOWN), K.rows(13,
    "........sSsSssssk.......",
    "........sssSssssk.......",
    "........llllllllll......",
))
LEGS_DOWN = K.rows(19,
    "........sSk...sSk.......",
    "........sSk...sSk.......",
    ".......TsSkT.TsSkT......",
)
# the high frame: the left foot steps
LEGS_DOWN_B = K.rows(19,
    "........sSk...sSk.......",
    ".......TsSkT..sSk.......",
    "..............sSk.......",
)

# right A: three-quarter, facing right, the stride. The dome, the ear behind the cheek, the brow and one eye, the
# broad nose at the front, the underbite with its tusk; the near pad, the chest, the strap, the belt, the kilt; the
# near arm bent, its fist at the front of the shoulder holding the club, which rests on the shoulder and runs back
# and up behind the head.
HEAD_SIDE = K.rows(1,
    "..........SSSS..........",
    ".........SSSSSss........",
    "........SSSSSSSsk.......",
    "........SSSS###Ss.......",
    ".......kSSkSSS#SSs......",
    "........SSSSSSkSSS......",
    "........sSSSS#T##.......",
    ".........sssskssk.......",
)
BODY_SIDE = K.rows(9,
    ".....LLLLLsSSSSsk.......",
    "....LLLLLlSSSSsssk......",
    "....LlllllsSSssssk......",
    ".....lllllsSsslsssk.....",
    "......kssSSssslsssk.....",
    "......ksssssssslssk.....",
    "......lllllllGllll......",
    "......LLlLLlLLlLL.......",
    "......LLlLLlLLlLL.......",
    "......lLlLllLllLl.......",
)
LEGS_SIDE = K.rows(19,
    ".....sSSk....sSSk.......",
    "....sSSk......sSSk......",
    "...TsSSkT....TsSSkT.....",
)
# the pass: the feet together under it, the body 1 px higher
LEGS_SIDE_B = K.rows(18,
    ".......sSSksSSk.........",
    ".......sSSksSSk.........",
    ".......sSSksSSk.........",
    "......TsSSTsSSkT........",
)
ARM_SIDE = K.rows(9,
    "............SSSs........",
    "...........SSsssk.......",
    "..........lllSs.........",
    ".........llls...........",
    "........sSsk............",
    "........sssk............",
    ".........kk.............",
)
CLUB_SIDE = K.rows(0,
    "...LWWW.................",
    "..LWWWWL................",
    "..lWWWLLL...............",
    "..llWWLLLl..............",
    "....llLWWLl.............",
    "......llLWWL............",
    "........llLWL...........",
    "..........llL...........",
)


def lift(*layers):
    return [G.shift(G.norm(l), 0, -1) for l in layers]


def build():
    body_down = G.paste(G.paste(BODY_DOWN, KILT_DOWN), LEGS_DOWN)
    body_up = G.paste(G.paste(BODY_UP, flip12(KILT_DOWN)), flip12(LEGS_DOWN))
    fr = {
        "down_a": K.stack(CLUB_DOWN, body_down, HEAD_DOWN, ARM_HANG, ARM_CLUB),
        "up_a": K.stack(body_up, HEAD_UP, flip12(ARM_HANG), flip12(CLUB_DOWN), flip12(ARM_CLUB)),
        "right_a": K.stack(CLUB_SIDE, G.paste(BODY_SIDE, LEGS_SIDE), HEAD_SIDE, ARM_SIDE),
    }
    c, bd, h, ah, ac = lift(CLUB_DOWN, K.cut(body_down, 19), HEAD_DOWN, ARM_HANG, ARM_CLUB)
    fr["down_b"] = close_top(K.stack(c, G.paste(bd, LEGS_DOWN_B), h, G.shift(ah, 0, -1), ac))
    bu, hu, ahu, cu, acu = lift(K.cut(body_up, 19), HEAD_UP, flip12(ARM_HANG), flip12(CLUB_DOWN), flip12(ARM_CLUB))
    fr["up_b"] = close_top(K.stack(G.paste(bu, flip12(LEGS_DOWN_B)), hu, G.shift(ahu, 0, -1), cu, acu))
    cs, bs, hs, as_ = lift(CLUB_SIDE, K.cut(BODY_SIDE, 19), HEAD_SIDE, ARM_SIDE)
    fr["right_b"] = close_top(K.stack(cs, G.paste(bs, LEGS_SIDE_B), hs, as_))
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-ogre-club-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-ogre-club-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
