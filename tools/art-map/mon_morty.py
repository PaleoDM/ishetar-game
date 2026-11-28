"""Morty's 24x24 map sprite, pass 1 (Chapter 4, the portrait sitting at the Lily): Greensong's hellhound, drawn on
the Chapter 1 hellhound's body (mon_hellhound.py), which still builds unchanged. What makes him Morty: a pink frilled
collar in Greensong's apron pink with a gold tag, his tongue lolling pink out of the furnace, a tail held up and
wagging with an ember at its tip, and fur a step lighter (the Chapter 1 fix for dark heads lost in the outline).
`monsters.json` gives Morty the art id `hellhound`; this sprite would need `morty`. Provenance: README.md.

    python3 -I mon_morty.py            # writes out/mon-morty-map.png (SF2 order)
    python3 -I mon_morty.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_hellhound as HH  # noqa: E402
import mon_kit as K  # noqa: E402
G = K.G

# 10 colours, ink included: the hellhound's seven with the fur lifted a step, plus the collar's pink, the tag's gold
# and the tongue.
PAL = dict(HH.PAL)
PAL.update({
    "K": 0x847A98,  # fur, lit (a step lighter than the hellhound's)
    "k": 0x4A4258,  # fur
    "P": 0xF890B8,  # the collar, Greensong's apron pink
    "Y": 0xF8D030,  # the tag
    "M": 0xF06888,  # the tongue
})
ORDER = K.ORDER
SHADOW = HH.SHADOW
E = "." * 24

RIGHT_A = K.touch(HH.RIGHT_A, {
    (1, 14): ".", (1, 15): ".",                                                    # the dangling tail goes up
    (2, 10): "k", (1, 9): "K", (1, 8): "K", (2, 7): "k", (2, 6): "K", (3, 5): "f",  # tail up, an ember at the tip
    (15, 8): "P", (15, 9): "P", (15, 10): "P", (15, 11): "P", (16, 12): "Y",       # collar and tag
    (20, 11): "M", (21, 11): "M", (22, 11): "M", (19, 12): "M", (20, 12): "M", (21, 13): "M"})  # tongue
DOWN_A = K.touch(HH.DOWN_A, {
    (7, 11): "P", (8, 11): "P", (16, 11): "P", (17, 11): "P",                       # collar either side of the head
    (12, 13): "M", (12, 14): "M", (12, 15): "M",                                    # tongue
    (20, 4): "k", (21, 3): "K", (21, 2): "K", (22, 1): "f"})                        # the tail up behind him
UP_A = K.touch(HH.UP_A, {
    (10, 7): "P", (11, 7): "P", (12, 7): "Y", (13, 7): "P", (14, 7): "P",           # collar and tag
    **{(x, y): "." for x in (11, 12, 13) for y in range(13, 18)}})                  # the hanging tail goes up
# from behind the raised tail rises over his rump and back, its own outlined layer (A, then wagged for B)
TAIL_UP = {"up_a": K.rows(6, "..............f", "..............K", "..............K", ".............K",
                          ".............k", "............K", "............K"),
           "up_b": K.rows(5, "..........f", "..........K", "..........K", "...........K", "...........k",
                          "............K", "............K")}


def b_frame(a, legs):
    """The hellhound's B: the body 1 px higher, new legs from row 15 (as mon_hellhound.py builds it)."""
    return G.paste([E] + G.shift(G.norm(a[:15] + [E] * 9), 0, -1)[1:], legs, 0, 15)


def wag(a, edits):
    return K.touch(a, edits)


RIGHT_B = wag(b_frame(RIGHT_A, ["...kKk.kKk...kKk.kKk....", "....kK.kK.....kK.kK.....", "....kK.kK.....kK.kK.....",
                                "...TTk.TTk...TTk.TTk...."]), {(3, 4): ".", (2, 4): "f", (2, 5): "K", (3, 5): "."})
DOWN_B = wag(b_frame(DOWN_A, ["...kKk............kKk...", "...kKk...kKk.kKk..kKk...", "...kKk...kKk.kKk..kKk...",
                              "...kKk...kKk.kKk..kkTT..", "..TTkk...TTk.kTT........"]),
             {(22, 0): ".", (21, 0): "f", (21, 1): "K", (22, 1): "K", (21, 2): "."})
UP_B = b_frame(UP_A, ["....kKk...kKk....kKk....", "....kKk...kKk....kKk....", "....kKk..........kKk....",
                      "....kkk..........kkk...."])

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    out = {}
    for k, v in FRAMES.items():
        dy = 2 if k.startswith("down") else 3
        layers = [v] + ([TAIL_UP[k]] if k in TAIL_UP else [])
        out[k] = G.shadow(K.stack(*[G.shift(G.norm(l), 0, dy) for l in layers]), SHADOW)
    out["left_a"] = G.mirror(out["right_a"])
    out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


if __name__ == "__main__":
    K.cli("morty", build, PAL)
