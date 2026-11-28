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
    "A": 0x645C53,  # hide, lit (charcoal, kept a step off the ink)
    "a": 0x443E38,  # hide
    "d": 0x2A2622,  # hide, shade
    "O": 0xF07824,  # the cracks, smouldering
    "R": 0xA02C14,  # the cracks' red; the mouths
    "g": 0xD8F040,  # the eyes
    "V": 0x9CF030,  # venom, bright
    "v": 0x447A14,  # venom, shade
    "T": 0xF0E8D0,  # fangs
    "Y": 0xD8A830,  # gold: the ornament, the claws
}
ORDER = K.ORDER
SHADOW = {21: (2, 21), 22: (2, 21), 23: (3, 20)}
E = K.E


def flip12(rows):
    return ["." + r[1:][::-1] for r in G.norm(rows)]


def darker(rows):
    """The far one of a pair, in shade: the same pixels a tone down."""
    return ["".join({"A": "a", "a": "d", "g": "g"}.get(c, c) for c in r) for r in G.norm(rows)]


def sym(*half):
    """A front view from its left half and centre column (13 keys a row), mirrored about column 12."""
    return [h + h[:12][::-1][:11] for h in half]


def up1(rows):
    return G.shift(G.norm(rows), 0, -1)


def at(stamp, x, y):
    """A small hand-drawn stamp (a head) placed with its top-left at x, y."""
    return G.paste(["." * 24] * 24, stamp, x, y)


# ---------------------------------------------------------------- right A (base: the cerberus's side, mirrored)
# A hulking wolf in profile, filling the frame, the stride. The shoulders hump high over a deep chest; the thick
# necks thrust forward and down to the two heads, held low: the near head in front, the far head behind it 2 px up
# and ahead, a tone darker. Each head is long in the jaw, its ear laid back, its eye lit, the jaws wide on the
# fangs with bright venom dripping. The back slopes to the hips, the belly tucks up behind the chest, the tail
# hangs behind; the legs are sturdy, the near pair and the far pair apart.
WOLF_SIDE = [
    ".Aa.......",
    "AAAa......",
    "AAgAAAa...",
    "AAAAAAAAd.",
    "aaA#TTT#..",
    ".aR#RRRR#.",
    ".aaTTTTa..",
    "..VaaaaV..",
    "...V..V...",
]
BODY_SIDE = K.rows(3,
    "..........aAAa..........",
    "........aAAAAAAa........",
    "......aAAAAAAAAAa.......",
    "....aAAAAAAOAAAAAa......",
    "...aAAAAAOROAAAAAAa.....",
    "..aAAOAAAAOAAAAAAAAa....",
    "..aAOROAAAAAAAAAAAAa....",
    "..aaAOAAAaaaaAAAAAAa....",
    "..aAAAAaa...aAAAOAAa....",
    "..aAAAAa....aAAOROAa....",
    "..aaAAAa....aaAAOAaa....",
    "...aAAaa....aaAAAAa.....",
)
LEGS_SIDE = K.rows(15,
    "...aAa.aa...aAa.aAa.....",
    "..aAa...aa..aAa..aAa....",
    "..aAa...aAa.aAa..aAa....",
    ".aAa.....aAaaAa...aAa...",
    ".aAa.....aAaaAa...aAa...",
    "YaaY.....YaaYaY...YaaY..",
)
# the pass: the legs gathered under it, the body 1 px higher
LEGS_SIDE_B = K.rows(14,
    "...aAa.aa...aAa.aAa.....",
    "...aAa.aAa..aAa.aAa.....",
    "...aAa.aAa..aAaaAa......",
    "...aAa.aAa..aAaaAa......",
    "...aAa.aAa..aAaaAa......",
    "...aAa.aAa..aAaaAa......",
    "..YaaY.YaaYYaaYaaY......",
)
TAIL_SIDE = K.rows(8,
    ".a......................",
    "Aa......................",
    "Aa......................",
    "aA......................",
    ".aA.....................",
)

# down A: both heads side by side in front of the shoulders' hump, jaws wide on their fangs, venom running; the deep
# chest between and below them with the gold ornament and its cracks; the sturdy front legs; the hind legs behind
# in shade.
WOLF_DOWN = [
    "a.......a.",
    "Aa.....aA.",
    ".AAAAAAAa.",
    ".AgAAAgAa.",
    "..aAAAAa..",
    "...AdAa...",
    "..#TTT#...",
    "..#RRR#...",
    "..#RRR#...",
    "...TTT....",
    "..VaaaV...",
    "..V...V...",
]
CHEST_DOWN = K.rows(3, *sym(
    "........aAAAA",
    "......aAAAAAA",
    ".....aAAAAAAA",
    ".....aAAAAAAA",
    ".....aAAAAAAA",
    ".....aAAAAAAA",
    "......aAAaOYY",
    "......aAAAaYO",
    "......aAAAAOa",
    "......aAAOAAa",
    "......aAAAAaa",
    "......aAAAa..",
    "...d..aAAAa..",
    "...dd.aAAAa..",
    "...dd.aAAAa..",
    "...dd.aAAAa..",
    "...dd.aAAAa..",
    "..Ydd.YaaaY..",
))
# the high frame: its right forefoot lifts
LEGS_DOWN_B = K.rows(18,
    "......aAAAa...aAAAa.....",
    "......YaaaY...aAAAa.....",
    "..............YaaaY.....",
)

# up A: from behind. The rump and haunches with their cracks, the tail hanging between them, the sturdy hind legs;
# the hump of the shoulders, and the backs of both heads with their ears either side of it, in shade.
HEAD_UP = [
    ".a....a...",
    ".Aa..aA...",
    ".AAAAAAa..",
    ".AAAAAAa..",
    ".aAAAAAa..",
    "..aaaaa...",
]
RUMP_UP = K.rows(3, *sym(
    "........aAAAA",
    "......aAAAAAA",
    ".....aAAAAAAA",
    ".....aAAAAAAA",
    ".....aAAAOAAA",
    ".....aAAOROAA",
    ".....aAAAOAaA",
    "....aAAAAAAaA",
    "....aAOAAAAaa",
    "....aOROAAAa.",
    "....aAOAAAAa.",
    "....aAAAAAa..",
    ".....aAAAa...",
    ".....aAAAa...",
    ".....aAAAa...",
    ".....aAAAa...",
    ".....aAAAa...",
    ".....YaaaY...",
))
TAIL_UP = K.rows(10,
    "............a...........",
    "...........aA...........",
    "...........aA...........",
    "...........aA...........",
    "............a...........",
)


def build():
    near = at(WOLF_SIDE, 14, 8)
    far = darker(at(WOLF_SIDE, 15, 4))
    heads = G.paste(at(WOLF_DOWN, 1, 1), flip12(at(WOLF_DOWN, 1, 1)))
    heads_up = darker(G.paste(at(HEAD_UP, 1, 2), flip12(at(HEAD_UP, 1, 2))))
    chest_b = G.paste(K.cut(up1(CHEST_DOWN), 18), LEGS_DOWN_B)
    rump_b = G.paste(K.cut(up1(RUMP_UP), 18), flip12(LEGS_DOWN_B))
    fr = {
        "down_a": K.stack(CHEST_DOWN, heads),
        "down_b": K.stack(chest_b, up1(heads)),
        "up_a": K.stack(heads_up, RUMP_UP, TAIL_UP),
        "up_b": K.stack(up1(heads_up), rump_b, up1(TAIL_UP)),
        "right_a": K.stack(TAIL_SIDE, far, G.paste(BODY_SIDE, LEGS_SIDE), near),
        "right_b": K.stack(up1(TAIL_SIDE), up1(far), G.paste(up1(BODY_SIDE), LEGS_SIDE_B), up1(near)),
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
