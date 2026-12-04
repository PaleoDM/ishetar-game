"""The Burning Lieutenant's 24x24 map sprite, pass 2 (D-373): the Braided Spear's elite, 1 per fight, a burning,
regenerating skeleton officer (boss profile, armored, HP 36): Sword Slash, Flame Sphere and Rekindle. Pass 1 (in git)
drew him as he still stands: a flaming skeleton in a legionnaire's bronze helm with a crimson transverse crest, a
burning sword held upright, fire licking up behind his helm. Pass 2 keeps all of it and changes two things for the
locked abilities: the fireball in his other hand is now a small flame sphere (Flame Sphere is smaller than a classic
fireball), and the fire burns inside him too, glowing between his ribs and flickering there between the A and B
frames (Rekindle: the fire that keeps mending him). The art id is `lieutenant`. Provenance: README.md.

    python3 -I mon_lieutenant.py            # writes out/mon-lieutenant-map.png (SF2 order)
    python3 -I mon_lieutenant.py down_a     # ASCII of one frame
    python3 -I mon_lieutenant.py --sheet    # the review sheet, .snaps/art/map/mon-lieutenant-pass2.png
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym  # noqa: E402
G = K.G

# 10 colours, ink included: bone in three tones (the light is the highlight), bronze in two, the banner's crimson
# (also the fire's red), and the fire's yellow and orange (also the eyes and the blade).
PAL = {
    "#": 0x000000,
    "B": 0xF8F4E0,  # bone, lit (the highlight)
    "b": 0xC8BC98,  # bone
    "d": 0x786C50,  # bone shade
    "H": 0xD8A048,  # bronze
    "h": 0x7C5020,  # bronze shade
    "R": 0xC83040,  # the crest, the sash, the fire's red
    "r": 0x641C24,  # crimson shade
    "F": 0xF8E870,  # fire, the eyes, the blade's core
    "f": 0xF08828,  # fire, orange
}
ORDER = K.ORDER
SHADOW = {21: (6, 18), 22: (5, 19), 23: (7, 17)}
MATS = [("b", "B", "d"), ("H", "H", "h"), ("R", "R", "r")]

FLAME_A = rows(0,
    "...........F............",
    "......F...fFf.....F.....",
    ".....fF...fRf....fFf....",
    ".....fRf.........fRf....",
    "......Rf..........R.....")
FLAME_B = rows(0,
    "..........F.......F.....",
    ".....F...fFf.....fF.....",
    ".....fF..fRff....fRf....",
    "....fRf..........Rf.....",
    ".....R...........f......")

# front: the crest across the helm, the skull with ember eyes, pauldrons, the ribcage, the sash and strips, greaves
FRONT = sym(1,
    ".............",
    ".......RRRRRR",
    "........RrRrR",
    "........HHHHH",
    ".......HhHHHH",
    ".......Hh#BBB",
    ".......Hh#F#b",
    ".......Hhbbb#",
    "........hB#B#",
    "..........d#d",
    "......HHH#bbb",
    ".....HhH#BBBB",
    ".......#b###b",
    "........#bbbb",
    ".........b##b",
    "........RRRRR",
    "........RrRrR",
    "........R#R#R",
    ".........bd..",
    ".........Hh..",
    "........bHh..")
SWORD = rows(0, "...F", "..fFf", "..fFf", "..fFf", "..fFf", "..fFf", "..fFf", ".hHHHh", "...h", "..bbb", "...bb",
             "....bb", ".....b")
FIREHAND = rows(12, "...................bb", "...................bd", "...................bd", "..................bbb",
                "...................F.", "..................fFf", "..................fFf", "...................f.")
LEGS_B = sym(19, ".........bd..", "........bHh..", ".........hh..")


def kindle(g, flicker=False):
    """Rekindle: the fire inside him, glowing through the gaps between his ribs (rows 12-16): every run of ink with
    bone at both ends turns to fire's orange, checkered with red in the flicker of the B frames."""
    out = [list(r) for r in G.norm(g)]
    for y in range(12, 17):
        x = 1
        while x < 23:
            if out[y][x] == "#" and out[y][x - 1] in "bBd":
                e = x
                while e < 23 and out[y][e] == "#":
                    e += 1
                if out[y][e] in "bBd" and e - x <= 3:
                    for i in range(x, e):
                        out[y][i] = "R" if flicker and (i + y) % 2 else "f"
                x = e
            x += 1
    return ["".join(r) for r in out]


def front(flame, body, sword, fire, flicker=False):
    return K.light(stack(flame, kindle(body, flicker), sword, fire), MATS)


DOWN_A = front(FLAME_A, FRONT, SWORD, FIREHAND)
DOWN_B = front(FLAME_B, K.paste_rows(K.bob(FRONT, 1, 19, 1), 20, K.touch(LEGS_B, {(15, 20): ".", (16, 21): ".",
              (15, 21): "b", (14, 21): "."})), G.shift(SWORD, 0, 1), G.shift(FIREHAND, 0, 1), flicker=True)

# behind: the helm's back under the crest, the spine down the ribs, the sword on the right and the fire on the left
BACK = sym(1,
    ".............",
    ".......RRRRRR",
    "........RrRrR",
    "........HHHHh",
    ".......HhHHHh",
    ".......HhHHHh",
    ".......H#####",
    ".......HhHHHH",
    "........hhhhh",
    "..........d#b",
    "......HHH#bb#",
    ".....HhH#bbbb",
    ".......#b###b",
    "........#bbb#",
    ".........b##b",
    "........RRRRR",
    "........RrRrR",
    "........R#R#R",
    ".........bd..",
    ".........Hh..",
    "........bHh..")
UP_A = K.light(stack(FLAME_A, kindle(BACK), G.mirror(SWORD), G.mirror(FIREHAND)), MATS)
UP_B = K.light(stack(FLAME_B, kindle(K.paste_rows(K.bob(BACK, 1, 19, 1), 20, K.touch(LEGS_B, {(9, 20): ".", (8, 21): ".",
              (9, 21): "b", (10, 21): "."})), True), G.shift(G.mirror(SWORD), 0, 1), G.shift(G.mirror(FIREHAND), 0, 1)), MATS)

# profile: the crest on top, the skull facing forward, the sword held upright in front, the fireball held back at
# the hip, a stride
SIDE = rows(2,
    ".........RRRRR..........",
    ".........RrRrR..........",
    "........HHHHHH..........",
    "........HhHHHHH.........",
    "........Hh#BBBBb........",
    "........Hhbb#F#b........",
    "........Hhbbbb##........",
    ".........hB#B#B.........",
    "..........d#d...........",
    ".........HHH#bb.........",
    ".........Hh#BBBb........",
    "..........##b###........",
    "...........#bbbb........",
    "............b###........",
    "...........RRRRR........",
    "..........RrRrRr........",
    "..........R#R#R#........")
STRIDE = rows(19, "..........bd..bd........", ".........Hh....Hh.......", "........bHh.....Hhb.....")
PASS = rows(18, "...........bd.bd........", "...........Hh.Hh........", "...........Hh.Hh........",
            "..........bHhbHh........")
SWORD_SIDE = rows(0, ".................F", "................fFf", "................fFf", "................fFf",
                  "................fFf", "................fFf", "................fFf", "...............hHHHh",
                  ".................h", "................bbb", "..............bbb", "............bb")
FIRE_SIDE = rows(13, "......F..", ".....fFf.", ".....fFf.", "......f..")
FLAME_SIDE_A = rows(0, "..........F.............", ".........fFf..F.........", "........fRf..fFf........",
                    ".......fR.....Rf........")
FLAME_SIDE_B = rows(0, ".........F....F.........", "........fFf..fFf........", ".......fRf....Rf........",
                    "........R.....f.........")
RIGHT_A = K.light(stack(FLAME_SIDE_A, FIRE_SIDE, kindle(G.paste(SIDE, STRIDE)), SWORD_SIDE), MATS)
RIGHT_B = K.light(stack(FLAME_SIDE_B, G.shift(FIRE_SIDE, 0, -1), kindle(G.paste(K.cut(G.shift(SIDE, 0, -1), 18), PASS), True),
                        G.shift(SWORD_SIDE, 0, -1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


NAME = "Burning Lieutenant"
NOTE = [
    "The Braided Spear's elite (D-373), 1 per fight: a burning, regenerating skeleton officer; boss profile, armored, HP 36; Sword Slash, Flame Sphere, Rekindle.",
    "Pass 2 of the draft: the bronze-helmed, crimson-crested skeleton with the burning sword and the fire behind his helm kept; the fireball in his other",
    "hand made a small flame sphere; the fire now glows between his ribs too, flickering orange to red between the A and B frames (Rekindle).",
]
SOURCES = [
    "D-373: the Braided Spear's elite, 1 of him; burning and regenerating, as in the user's recap;",
    "  boss profile, armored; Sword Slash; Flame Sphere (not \"Fireball\": smaller than a classic",
    "  fireball); Rekindle (he regenerates).",
    "The coordinator: start from pass 1; the burning skeleton legionnaire in Kareth's crimson fits;",
    "  the fireball in his left hand can stay as a small flame sphere.",
]


def pass1_strip():
    """Pass 1 as committed, rebuilt from git for the comparison strip (nothing written)."""
    import subprocess
    from present import strip_of
    here = os.path.dirname(os.path.abspath(__file__))
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=here, capture_output=True, text=True).stdout.strip()
    rel = os.path.relpath(os.path.join(here, "mon_lieutenant.py"), root)
    src = subprocess.run(["git", "show", "HEAD:" + rel], cwd=root, capture_output=True, text=True).stdout
    ns = {"__name__": "mon_lieutenant_pass1", "__file__": os.path.join(here, "mon_lieutenant.py")}
    exec(compile(src, "mon_lieutenant pass 1 (git HEAD)", "exec"), ns)
    fr = ns["build"]()
    return strip_of([G.to_image(fr[k], ns["PAL"]) for k in ORDER])


def sheet():
    import mon_skeleton_soldier as SS
    import mon_skeleton_archer as SA
    import mon_ghoul as GH
    import mon_ghast as GA
    s, a, gh, ga, l = SS.build(), SA.build(), GH.build(), GA.build(), build()
    cast = [(l, PAL, "down_a", 4, 7), (ga, GA.PAL, "down_a", 2, 6), (ga, GA.PAL, "left_a", 7, 6), (gh, GH.PAL, "down_a", 1, 8),
            (gh, GH.PAL, "right_b", 6, 9), (s, SS.PAL, "down_a", 3, 9), (s, SS.PAL, "down_b", 8, 8), (a, SA.PAL, "down_a", 5, 10)]
    return SS.review_sheet("lieutenant", NAME, NOTE, build(), PAL, "skeleton", SOURCES, [
        ("The Braided Spear's host (its approved tiles): the lieutenant among ghasts, ghouls, soldiers and an archer, 3x and 1x",
         SS.crowd("spear", (0, 5, 9, 10), cast))],
        pass_n=2, extra=[("Pass 1 (git HEAD), for comparison: 4x and 1x", pass1_strip())])


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("lieutenant", build, PAL)
