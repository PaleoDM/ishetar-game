"""The treasure chest, 24x24, Q-27: the user's own sprite of it from the original game (Art Assets/Monster
Sprites/Treasure Chest *.png) redrawn to the map-sprite grammar. A wooden chest with a domed lid, its planks grained,
bound in iron: straps over its corners and lid, a band along the lid's seam and one round its foot, an iron lock
plate with a keyhole on the front, hinge plates at the back. No SF2 chest is among the references (art-reference/
sf2/: the hero, enemy and NPC sheets and two tile sheets), so it has no base; it is drawn at the frame's scale, as
broad as a hero's shadow. A chest doesn't walk: frame B of each pair is the same chest with a glint on its iron.

    python3 -I ch1_treasure_chest.py            # writes out/ch1-treasure-chest-map.png (SF2 order)
    python3 -I ch1_treasure_chest.py down_a     # ASCII of one frame
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402

# 8 colours, ink included.
PAL = {
    "#": 0x000000,
    "W": 0xB8743E,  # wood, lit
    "w": 0x8C5428,  # wood
    "d": 0x5C3416,  # wood, shade; the grain
    "I": 0xD4D8DC,  # iron, lit
    "i": 0x8E929A,  # iron
    "k": 0x52565C,  # iron, shade
    "G": 0xFFFFFF,  # the glint (frame B)
}
ORDER = K.ORDER
SHADOW = {22: (3, 21), 23: (4, 20)}
E = K.E


def sym(*half):
    """A front view from its left half and centre column (13 keys a row), mirrored about column 12."""
    return [h + h[:12][::-1][:11] for h in half]


def glint(rows, x, y):
    g = [list(r) for r in G.norm(rows)]
    g[y][x] = "G"
    return ["".join(r) for r in g]


# ---------------------------------------------------------------- down A
# The domed lid, its planks grained and lit on top; the iron straps down its corners; the band along the seam; the
# lock plate on the seam with its keyhole; the body's planks; the band round its foot.
DOWN = K.rows(8, *sym(
    "........WWWWW",
    "......IWWWWWW",
    ".....IiWwWWwW",
    "....IiwWwwWww",
    "....Iiddddddd",
    "....IiwwwwwII",
    "....kkkkkkkIi",
    "....IiWWWWWI#",
    "....IiwWwWWI#",
    "....IiddddwIi",
    "....IiWwWWWWW",
    "....IiwwwWwww",
    "....kkkkkkkkk",
    ".....kk......",
))

# up A: from behind, the same chest, the hinges' plates on the seam, no lock.
UP = G.paste(DOWN, K.rows(13, *sym(
    "........IiI..",
    "....kkkkIikkk",
    "....IiWWWWWWW",
    "....IiwWwWWwW",
    "....IiddddddW",
)))

# right A: three-quarter, from its end. The lid's arch seen end-on, framed in iron; the end's planks; the front's
# edge with the lock plate at the viewer's right.
SIDE = K.rows(8,
    ".........WWWWWW.........",
    ".......IWWWWWWWWI.......",
    "......IiWwWWWwWWiI......",
    ".....IiwWwwWwwWwwiI.....",
    ".....IidddddddddddiI....",
    ".....IiwwwwwwwwwwwiIi...",
    ".....kkkkkkkkkkkkkkkI...",
    ".....IiWWWWWWWWWWWiI#...",
    ".....IiwWwWWwWWwWWiI#...",
    ".....IiddddddddddwiIi...",
    ".....IiWwWWWWwWWWWiI....",
    ".....IiwwwWwwwWwwwiI....",
    ".....kkkkkkkkkkkkkkk....",
    "......kk..........kk....",
)


def build():
    down, up, side = K.stack(DOWN), K.stack(UP), K.stack(SIDE)
    fr = {"down_a": down, "down_b": glint(down, 15, 10), "up_a": up, "up_b": glint(up, 15, 10),
          "right_a": side, "right_b": glint(side, 9, 9)}
    return K.finish(fr, SHADOW)


if __name__ == "__main__":
    fr = build()
    if sys.argv[1:]:
        print("\n".join(G.ascii(fr[k], k) for k in sys.argv[1:]))
    else:
        os.makedirs(K.OUT, exist_ok=True)
        G.strip([fr[k] for k in ORDER], PAL).save(os.path.join(K.OUT, "ch1-treasure-chest-map.png"))
        print("wrote", os.path.join(K.OUT, "ch1-treasure-chest-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
