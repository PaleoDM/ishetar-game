"""The death dog, 24x24, Q-27: the user's own sprite of it from the original game (Art Assets/Monster Sprites/Death
Dog *.png) redrawn to the map-sprite grammar. A two-headed hound of charcoal hide cracked with smouldering orange,
yellow-green eyes, both mouths open on their fangs and dripping green venom, a gold ornament on its chest, a long
thin tail, tan claws. Base for pose, proportions and walk: Shining Force II's cerberus (enemies/cerberus.png, the
map-size frames; D-103).

    python3 -I ch1_death_dog.py            # writes out/ch1-death-dog-map.png (SF2 order)
    python3 -I ch1_death_dog.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402

# 11 colours, ink included. Shared tones: the cracks' red is the mouths' inside; the gold is the ornament and the
# claws.
PAL = {
    "#": 0x000000,
    "A": 0x7E776C,  # hide, lit (charcoal, kept a step off the ink)
    "a": 0x504A43,  # hide
    "d": 0x302B26,  # hide, shade
    "O": 0xF07824,  # the cracks, smouldering
    "R": 0xA02C14,  # the cracks' red; the mouths
    "g": 0xD8F040,  # the eyes
    "V": 0x8CD828,  # venom
    "v": 0x447A14,  # venom, shade
    "T": 0xF0E8D0,  # fangs
    "Y": 0xD8A830,  # gold: the ornament, the claws
}
ORDER = K.ORDER
SHADOW = {21: (3, 20), 22: (3, 20), 23: (4, 19)}
E = K.E


def flip12(rows):
    return ["." + r[1:][::-1] for r in G.norm(rows)]


def darker(rows):
    """The far one of a pair, in shade: the same pixels a tone down."""
    return ["".join({"A": "a", "a": "d", "g": "g"}.get(c, c) for c in r) for r in G.norm(rows)]


# ---------------------------------------------------------------- right A (base: the cerberus's side, mirrored)
# In profile, the stride: the near head low and in front, its ear up, its eye lit, the jaws open on the fangs with
# venom dripping; the far head behind it, up and ahead, in shade; the long back and the deep chest cracked with
# orange; the tail out behind and curling up; the near legs and the far legs apart.
HEAD_SIDE = K.rows(5,
    "...............Aa.......",
    "..............AAaa......",
    ".............AAAAaa.....",
    ".............AAgAAaaa...",
    ".............AAAAAAAAa..",
    ".............aAAA#TT#T..",
    "..............aaR#RRR#..",
    "...............aaaaaaV..",
    "...................V..V.",
)
BODY_SIDE = K.rows(8,
    "...........aaa..........",
    "....AAAAAAAAAAa.........",
    "...AAAAaAAAAAAAa........",
    "...AaaOaaAAaOaAAa.......",
    "...aaOROaaaaaROaaa......",
    "...aaaOaaaaaaOaaaa......",
    "....daaaadddaaaad.......",
)
TAIL_SIDE = K.rows(3,
    "Aa......................",
    ".Aa.....................",
    "..Aa....................",
    "..aAa...................",
    "...aAa..................",
    "....aa..................",
)
LEGS_SIDE = K.rows(15,
    "....aa.aa....aa.aa......",
    "...aa...aa..aa...aa.....",
    "...aa...aa..aa...aa.....",
    "..aa.....aa.aa....aa....",
    "..aa.....aa.aa....aa....",
    ".Yad.....aYdYad...adY...",
)
# the pass: the legs gathered under it, the body 1 px higher
LEGS_SIDE_B = K.rows(14,
    "....aa.aa....aa.aa......",
    ".....aa.aa..aa.aa.......",
    ".....aa.aa..aa.aa.......",
    ".....aa.aa..aa.aa.......",
    ".....aa.aa..aa.aa.......",
    ".....aa.aa..aa.aa.......",
    "....Yad.YadYad.Yad......",
)


def sym(*half):
    """A front view from its left half and centre column (13 keys a row), mirrored about column 12."""
    return [h + h[:12][::-1][:11] for h in half]


# down A: both heads side by side, ears up, eyes lit, the jaws open on the fangs, venom at the corners; the deep
# chest between them with the gold ornament and a crack; the front legs; the hind legs behind in shade; the tail
# out to its right side (the viewer's left).
HEAD_DOWN = K.rows(2,
    "...a....a...............",
    "...Aa..aA...............",
    "...AAAAAAa..............",
    "...AgAAgAa..............",
    "...aAAAAaa..............",
    "...aA#A#Aa..............",
    "...#TRRRT#..............",
    "...VRRRRRV..............",
    "...V.TTT.V..............",
    "....V...V...............",
)
CHEST_DOWN = K.rows(8, *sym(
    ".......aaAAAA",
    ".......aAAAAA",
    ".......aAaOYY",
    "........aAaYY",
    "........aaOaa",
    "........aAaad",
    "........aAa..",
    ".....d..aAa..",
    ".....dd.aAa..",
    ".....dd.aAa..",
    ".....dd.aAa..",
    ".....dd.aAa..",
    "....Ydd.YaaY.",
))
TAIL_DOWN = K.rows(9,
    ".Aa.....................",
    "..Aa....................",
    "..aA....................",
    "...aA...................",
    "...aa...................",
)
# the high frame: its right forefoot lifts
LEGS_DOWN_B = K.rows(18,
    "........aAa.....aAa.....",
    "........YaaY....aAa.....",
    "................YaaY....",
)

# up A: from behind. The rump and its cracks, the tail raised over it, the hind legs; the backs of both heads with
# their ears above the shoulders, in shade.
HEAD_UP = darker(K.cut(G.paste(HEAD_DOWN, K.rows(5, "...AAAAAAa..............", "...AAAAAAa..............",
                                                    "...AAAAAAa..............", "...aAAAAaa..............",
                                                    "....aaaaa...............")), 10))
RUMP_UP = K.rows(8, *sym(
    ".......aaAAAA",
    "......aAAAAAA",
    "......aAaOAAA",
    "......aAOROAA",
    "......aAaOaAa",
    "......aaAAAaa",
    ".......aaaaad",
    ".......aAa..d",
    ".......aAa...",
    ".......aAa...",
    ".......aAa...",
    ".......aAa...",
    "......YaaY...",
))
TAIL_UP = K.rows(3,
    "............Aa..........",
    "...........Aa...........",
    "...........aA...........",
    "............aA..........",
    "............aA..........",
    "...........aA...........",
)


def up1(rows):
    return G.shift(G.norm(rows), 0, -1)


def build():
    far = darker(G.shift(HEAD_SIDE, 2, -2))
    heads = G.paste(HEAD_DOWN, flip12(HEAD_DOWN))
    heads_up = G.paste(HEAD_UP, flip12(HEAD_UP))
    chest_b = G.paste(K.cut(up1(CHEST_DOWN), 18), LEGS_DOWN_B)
    rump_b = G.paste(K.cut(up1(RUMP_UP), 18), flip12(LEGS_DOWN_B))
    fr = {
        "down_a": K.stack(TAIL_DOWN, CHEST_DOWN, heads),
        "down_b": K.stack(up1(TAIL_DOWN), chest_b, up1(heads)),
        "up_a": K.stack(heads_up, RUMP_UP, TAIL_UP),
        "up_b": K.stack(up1(heads_up), rump_b, up1(TAIL_UP)),
        "right_a": K.stack(TAIL_SIDE, far, G.paste(BODY_SIDE, LEGS_SIDE), HEAD_SIDE),
        "right_b": K.stack(up1(TAIL_SIDE), up1(far), G.paste(up1(BODY_SIDE), LEGS_SIDE_B), up1(HEAD_SIDE)),
    }
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-death-dog-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-death-dog-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
