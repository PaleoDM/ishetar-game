"""The restless spirit's 24x24 map sprite, pass 1 (D-367): fight 1's caster, the ghost of one of Kareth Varn's fallen,
casting Arcane Bolt and Hold. A pale soldier's ghost in spectral mint: the skeleton soldier's half-helm in
silhouette, a gaunt wailing face with white pinpoint eyes, one hand raised with a spell's spark, and below the
waist no legs, only wisps. It flies: it hovers high over a small detached shadow, and each B frame rides 1 px
higher while the wisps sway to a new shape (as mon_divine_wisp.py and mon_star_seer.py float).

Translucency is faked, since a sprite has no alpha: the body darkens from a bright core to deep teal as it trails
away, the tail's ink outline is softened to that teal, and the wisps' tips break into a checker of see-through
pixels, so the ground shows through where it fades.

    python3 -I mon_restless_spirit.py            # writes out/mon-restless-spirit-map.png (SF2 order)
    python3 -I mon_restless_spirit.py down_a     # ASCII of one frame
    python3 -I mon_restless_spirit.py --sheet    # the review sheet in .snaps/art/map/
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
import mon_skeleton_soldier as SS  # noqa: E402
from mon_kit import E, ORDER, rows, stack, touch  # noqa: E402

# 7 colours, ink included: a spectral mint from a white core down to deep teal. The brightest thing on fight 1's
# field, and a hue none of the bodies (iron, crimson, mauve flesh) or the vale's olive use.
PAL = {
    "#": 0x000000,
    "W": 0xFFFFFF,  # the core, the eyes, the spark
    "G": 0xD4FAE4,  # mint, lit
    "g": 0x8ED8B8,  # mint
    "t": 0x4E9A8C,  # teal, the fade
    "T": 0x285458,  # deep teal: the brim, the softened outline of the tail
    "S": 0xB4F0FF,  # the spell's glow round the spark
}
SHADOW = {21: (9, 15), 22: (8, 16), 23: (10, 14)}  # small and detached: it floats
MATS = [("g", "G", "t")]
FADE_FROM = 15  # rows from here down are the tail


def fade(g, y0=FADE_FROM, seed=0):
    """The fake translucency, after the outline: in the tail the ink softens to deep teal, the body darkens a step
    each two rows, and the lowest wisps break into a checker of see-through pixels."""
    src = G.norm(g)
    out = [list(r) for r in src]
    for y in range(y0, 24):
        for x in range(24):
            k = src[y][x]
            if k == "#":
                out[y][x] = "T"
            elif k in "Gg" and y >= y0 + 2:
                out[y][x] = "g" if (k == "G" and y < y0 + 4) else "t"
            elif k == "t" and y >= y0 + 4:
                out[y][x] = "T"
            if y >= y0 + 4 and out[y][x] != "." and (x + y + seed) % 2 == 0:
                out[y][x] = "."
    return ["".join(r) for r in out]


def frame(*layers, seed=0):
    return fade(K.light(stack(*layers), MATS), seed=seed)


def folds(g, cols):
    """The ghost's surcoat: fold lines of its mid tone down the bright body, before the light pass."""
    return K.streaks(K.streaks(g, "G", cols, 12, 18, to="g"), "g", cols, 12, 18, to="t")


# ================================================================ front
GHOST_D = rows(1,
    "..........ggggg.........",
    ".........ggggggg........",
    "........ggggggggg.......",
    ".......TTTTTTTTTTT......",
    "........gGGGGGGGg.......",
    "........g##GGG##g.......",
    "........g#WGGGW#g.......",
    ".........gtGGGtg........",
    ".........gGG#GGg........",
    "..........gG#Gg.........",
    ".......ggggggggggg......",
    "......gggGGGGGGgggg.....",
    ".......ggGGGGGGggg......",
    ".......gggGGGGGggg......",
    "........gggGGGggg.......",
    "........ggggggggg.......",
    ".........gggggggg.......",
    ".........ggg.ggg........",
    "........ggg...ggg.......",
    ".......gg......gg.......")
# the left hand (screen right) raised, palm out, the spark of a spell over it; the right arm hanging, its fingers
# trailing into wisps
GHOST_D = folds(GHOST_D, (9, 12, 15))
HAND_UP_D = rows(4, "...................S.", "..................SWS", "...................S.", "..................gG",
                 ".................gGg", ".................gg", "................gg")
ARM_DOWN_D = rows(12, ".....gg", "....gg", "....gg", "....gg", "...g.g")

# profile, facing right: the face forward under the brim, the near hand thrust forward with the spark, the body
# leaning into its drift and the tail streaming back
GHOST_R = rows(1,
    ".........gggg...........",
    "........gggggg..........",
    ".......gggggggg.........",
    "......TTTTTTTTTTT.......",
    "........gGGGGGGG........",
    "........gGGGG##G........",
    "........ggGGG#WG........",
    "........gggGtGG.........",
    ".........ggGG#G.........",
    "..........gGG...........",
    ".......gggggggg.........",
    "......ggggGGGGGg........",
    "......gggGGGGGgg........",
    "......ggggGGGGg.........",
    ".....ggggggGGg..........",
    "....gggggggggg..........",
    "...gggggggggg...........",
    "..ggg.gggggg............",
    ".gg..ggg..g.............",
    "gg..gg..................")
GHOST_R = folds(GHOST_R, (8, 11))
HAND_UP_R = rows(9, "....................S", "...................SWS", ".............ggggGgGS.", "............gggggG..")

# behind: the helm's back, the back of the hood of light, no face; the raised hand on the left now (screen left)
GHOST_U = rows(1,
    "..........ggggg.........",
    ".........ggggggg........",
    "........ggggggggg.......",
    ".......TTTTTTTTTTT......",
    "........gGGGGGGGg.......",
    "........gGGGGGGGg.......",
    "........ggGGGGGgg.......",
    ".........ggGGGgg........",
    ".........gggggg.........",
    "..........gggg..........",
    ".......ggggggggggg......",
    "......gggggggggggg......",
    ".......ggggGGGgggg......",
    ".......gggGGGGGggg......",
    "........ggGGGGGgg.......",
    "........ggggggggg.......",
    ".........gggggggg.......",
    ".........ggg.ggg........",
    "........ggg...ggg.......",
    ".......gg......gg.......")
GHOST_U = folds(GHOST_U, (9, 12, 15))
HAND_UP_U = G.mirror(HAND_UP_D)
ARM_DOWN_U = G.mirror(ARM_DOWN_D)

# the B frames: 1 px higher, the wisps swung to a new shape (rows 18-20 of the raw layer)
WISPS_D_B = ["..........ggg.ggg.......", ".........ggg..gg........", "........gg.....gg......."]
WISPS_R_B = ["...gggg.gggggg..........", "..gg..ggg..g............", ".gg...g................."]


def hover(layer, wisps):
    up = G.shift(layer, 0, -1)
    return G.paste(K.cut(up, 17), wisps, 0, 17)


def build_frames():
    out = {}
    out["down_a"] = frame(ARM_DOWN_D, GHOST_D, HAND_UP_D)
    out["down_b"] = frame(G.shift(ARM_DOWN_D, 0, -1), hover(GHOST_D, WISPS_D_B), G.shift(HAND_UP_D, 0, -1), seed=1)
    out["right_a"] = frame(GHOST_R, HAND_UP_R)
    out["right_b"] = frame(hover(GHOST_R, WISPS_R_B), G.shift(HAND_UP_R, 0, -1), seed=1)
    out["up_a"] = frame(ARM_DOWN_U, GHOST_U, HAND_UP_U)
    out["up_b"] = frame(G.shift(ARM_DOWN_U, 0, -1), hover(GHOST_U, WISPS_D_B), G.shift(HAND_UP_U, 0, -1), seed=1)
    return out


FRAMES = build_frames()


def build():
    return K.finish(FRAMES, SHADOW)


NAME = "Restless spirit"
NOTE = [
    "Fight 1's caster (D-367): the ghost of one of Kareth Varn's fallen, casting Arcane Bolt and Hold. A pale soldier's ghost in spectral mint, the",
    "soldier's half-helm in silhouette, a wailing face with white pinpoint eyes, a hand raised with a spell's spark, wisps for legs. It flies: high",
    "over a small detached shadow, each B frame 1 px higher with the wisps swung. Translucency faked: the tail darkens, its ink softens to teal, its tips dither.",
]
SOURCES = [
    "D-367: fight 1's caster, 2 of them: the ghost of one of Kareth's fallen, Arcane Bolt and Hold;",
    "  it flies, drifting and hovering (mon_divine_wisp.py's floating bob); a pale, translucent-",
    "  feeling soldier's ghost, a helm silhouette, trailing wisps instead of legs; translucency faked",
    "  in the palette; apart from the bodies at a glance, the priority target; keep it apart from the",
    "  Pool's Mocking Reflections (not drawn yet).",
    "Mine: the spectral mint (the Reflections take the Pool's water blues), the wailing mouth, the spark.",
]


def fight1_cast():
    import mon_skeleton_archer as SA
    import mon_zombie as Z
    s, a, z, r = SS.build(), SA.build(), Z.build(), build()
    return [(s, SS.PAL, "down_a", 2, 6), (z, Z.PAL, "down_a", 4, 6), (r, PAL, "down_a", 6, 5), (a, SA.PAL, "down_a", 8, 6),
            (s, SS.PAL, "right_b", 1, 8), (r, PAL, "left_b", 4, 8), (z, Z.PAL, "down_b", 7, 8),
            (a, SA.PAL, "down_b", 3, 10), (s, SS.PAL, "down_a", 5, 10), (z, Z.PAL, "up_a", 8, 10), (a, SA.PAL, "right_a", 0, 10)]


def sheet():
    return SS.review_sheet("restless-spirit", NAME, NOTE, build(), PAL, "reaper", SOURCES, [
        ("A fight-1 crowd on the Red Vale's battle tiles (the Braided Spear's): soldiers, archers, zombies and two spirits, 3x and 1x",
         SS.crowd("spear", (0, 5, 9, 10), fight1_cast()))])


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("restless-spirit", build, PAL)
