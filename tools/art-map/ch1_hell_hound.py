"""The hell hound, 24x24, Q-27: the user's own sprite of it from the original game (Art Assets/Monster Sprites/Hell
Hound *.png) redrawn to the map-sprite grammar. A black hound with lava glowing through the cracks in its hide,
ember eyes, a collar of gold spikes with a glowing pendant at its throat, its tail burning at the tip, fire on its
breath. Base for pose, proportions and walk: Shining Force II's hell hound (enemies/hell-hound.png, the map-size
frames; D-103); its body and legs are the death dog's (ch1_death_dog.py), with one head.

    python3 -I ch1_hell_hound.py            # writes out/ch1-hell-hound-map.png (SF2 order)
    python3 -I ch1_hell_hound.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
import ch1_death_dog as D  # noqa: E402

# 9 colours, ink included. The death dog's keys: its venom and eye keys become the fire; the gold is the collar's
# spikes, the claws and the flame's yellow. Shared tones: the lava's orange and red are the fire's and the mouth's.
PAL = {
    "#": 0x000000,
    "A": 0x6E625A,  # hide, lit
    "a": 0x463B35,  # hide
    "d": 0x2C2420,  # hide, shade
    "O": 0xF88C24,  # lava, fire
    "R": 0xB8340E,  # lava's red; the mouth; the fire's edge
    "Y": 0xF8D040,  # gold: spikes, claws; the fire's yellow
    "F": 0xFFF2A8,  # the fire's heart; the eyes
    "T": 0xF0E8D0,  # fangs
}
ORDER = K.ORDER
SHADOW = D.SHADOW
E = K.E


def keys(rows, swap):
    return ["".join(swap.get(c, c) for c in r) for r in G.norm(rows)]


# the death dog's venom and eyes do not exist on it
NO_VENOM = {"V": ".", "v": ".", "g": "F"}

# ---------------------------------------------------------------- right A (the death dog's body, one head)
# The hulking body in profile; one head, low and forward, its ear laid back, its eye an ember, the jaws open with
# fire spilling past the fangs; the spiked collar round the thick neck with the pendant glowing at its throat; the
# cracks glowing down its flank; the tail raised behind with fire at its tip.
HEAD_SIDE = [
    ".Aa.......",
    "AAAa......",
    "AAFAAAa...",
    "AAAAAAAAd.",
    "aaA#TTT#OY",
    ".aR#RFOOYF",
    ".aaTTTTaOY",
    "..aaaaa.R.",
]
COLLAR_SIDE = K.rows(7,
    "............Y...........",
    "...........dd...........",
    "...........ddY..........",
    "...........dd...........",
    "............OF..........",
)
FLANK_SIDE = K.rows(5,
    "..........O.............",
    ".........R.O............",
    "........................",
    "....O..............O....",
    "...R.O.....O......R.....",
    "......O..ROOR...........",
    "....OROO..O....O........",
    "...O...ROR....R.........",
    "...............O........",
    ".............R..........",
)
TAIL_SIDE = K.rows(0,
    "..Y.....................",
    ".YOY....................",
    ".ROFO...................",
    "..RFOR..................",
    "...AaR..................",
    "...aAa..................",
    "...aAa..................",
    "...aa...................",
)

# down A: the head with its ears up and its ember eyes, the jaws open on the fangs; the spiked collar round its neck
# and the glowing pendant on its chest; the chest and front legs; the tail up behind it, burning.
HEAD_DOWN = [
    "a.......a.",
    "Aa.....aA.",
    ".AAAAAAAa.",
    ".AFAAAFAa.",
    "..aAAAAa..",
    "...AdAa...",
    "..#TTT#...",
    "..#ROR#...",
    "...TTT....",
]
COLLAR_DOWN = K.rows(10, *D.sym(
    "......Y...Y..",
    ".....dddddddd",
    "...........OF",
    "............O",
))
# more lava down its chest and forelegs than the death dog shows, as the user drew it
CRACKS_DOWN = K.rows(14, *D.sym(
    "......O.R....",
    ".......O.....",
    "......R......",
    ".......O.....",
    "........R....",
))
TAIL_DOWN = K.rows(0,
    "..Y.....................",
    ".YOY....................",
    ".ROFO...................",
    "..RFOR..................",
    "...Aa...................",
    "...aA...................",
    "...aA...................",
    "....aA..................",
    "....aA..................",
)

# up A: the rump with its cracks; the back of the head and its ears above the shoulders, the collar's spikes round
# its neck; the tail raised over it all, burning.
COLLAR_UP = K.rows(6, *D.sym(
    "......Y...Y..",
    ".....dddddddd",
))
TAIL_UP = K.rows(0,
    "............Y...........",
    "...........YOY..........",
    "...........OFOR.........",
    "...........RFOR.........",
    "............Aa..........",
    "............aA..........",
    "............aA..........",
    "...........aA...........",
    "...........aA...........",
)


def up1(rows):
    return G.shift(G.norm(rows), 0, -1)


def build():
    near = D.at(HEAD_SIDE, 14, 8)
    head = D.at(HEAD_DOWN, 8, 1)
    head_up = D.at(D.HEAD_UP, 8, 0)
    body_side = G.paste(G.paste(D.BODY_SIDE, FLANK_SIDE), D.LEGS_SIDE)
    body_side_b = G.paste(G.paste(up1(D.BODY_SIDE), up1(FLANK_SIDE)), D.LEGS_SIDE_B)
    chest = G.paste(keys(D.CHEST_DOWN, {"Y": "a"}), CRACKS_DOWN)
    chest_b = G.paste(K.cut(up1(chest), 18), D.LEGS_DOWN_B)
    rump_b = G.paste(K.cut(up1(D.RUMP_UP), 18), D.flip12(D.LEGS_DOWN_B))
    fr = {
        "down_a": K.stack(TAIL_DOWN, chest, head, COLLAR_DOWN),
        "down_b": K.stack(up1(TAIL_DOWN), chest_b, up1(head), up1(COLLAR_DOWN)),
        "up_a": K.stack(D.RUMP_UP, head_up, COLLAR_UP, TAIL_UP),
        "up_b": K.stack(rump_b, up1(head_up), up1(COLLAR_UP), up1(TAIL_UP)),
        "right_a": K.stack(TAIL_SIDE, body_side, near, COLLAR_SIDE),
        "right_b": K.stack(up1(TAIL_SIDE), body_side_b, up1(near), up1(COLLAR_SIDE)),
    }
    fr = {k: keys(v, NO_VENOM) for k, v in fr.items()}
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-hell-hound-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-hell-hound-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
