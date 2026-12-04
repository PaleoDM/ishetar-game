"""The ghast's 24x24 map sprite, pass 2 (D-372): the Braided Spear's tank, 2 per fight, a ghoul that kept more of
its mind; brute, foot, HP 30, and Bite its only attack. Pass 1 (in git) drew it upright in its rusted mail coif and
Kareth's tattered crimson cloak, one claw raised, with green stench curls. Pass 2 keeps the upright figure, the coif,
the cloak, the violet skin and the ember eyes, and turns it toward the locked design: the jaws are the weapon now (an
open maw of fangs in the coif), both clawed arms hang heavy at its sides like a tank's (the raised claw read as an
attack it no longer has), and the curls are gone (they read as stray green specks at 1x, with no ability behind
them). Provenance: README.md.

    python3 -I mon_ghast.py            # writes out/mon-ghast-map.png (SF2 order)
    python3 -I mon_ghast.py down_a     # ASCII of one frame
    python3 -I mon_ghast.py --sheet    # the review sheet, .snaps/art/map/mon-ghast-pass2.png
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 10 colours, ink included: bruised skin in three tones, rusted mail in two, the banner's crimson in two, ember eyes,
# bone claws and teeth (the highlight). (Pass 1's stench greens are dropped with the curls.)
PAL = {
    "#": 0x000000,
    "S": 0xE8B8DC,  # skin, lit
    "s": 0xA8709C,  # skin
    "k": 0x542C5C,  # skin shade, the hollows
    "M": 0x9CA0AC,  # mail
    "m": 0x4C505C,  # mail shade
    "R": 0xB82C3C,  # the banner's crimson
    "r": 0x5C1820,  # crimson shade
    "O": 0xF88030,  # eyes
    "W": 0xF4F0E4,  # claws, teeth (the highlight)
}
ORDER = K.ORDER
SHADOW = {21: (6, 18), 22: (5, 19), 23: (7, 17)}
MATS = [("s", "S", "k"), ("M", "M", "m"), ("R", "R", "r")]


def mail(g):
    """Rusted mail: every interior mail pixel on a checker takes the shade, so the coif reads as rings."""
    src = G.norm(g)
    out = [list(r) for r in src]
    for y in range(1, 23):
        for x in range(1, 23):
            if src[y][x] == "M" and (x + y) % 2 and all(src[y + b][x + a] not in ".#" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = "m"
    return ["".join(r) for r in out]


# front: the coif framing a gaunt face with ember eyes and teeth, mail over the shoulders, ribs, the rag, the cloak
# behind the arms, thin legs
FRONT = sym(2,
    "..........mmm",
    "........mmMMM",
    ".......mMMMMM",
    ".......mM#sss",
    ".......mMsO#s",
    ".......mMWWWW",
    "........m#rrr",
    "....RRsmMWkWk",
    "...RRss#MmMmM",
    "...RRss#s#s#s",
    "...RRss#ss#ss",
    "...Rrss#s#s#s",
    "...Rrss#RRRRR",
    "...Rr.s.RrRrR",
    "..Rr.W.W.ss..",
    "..rR.....ss..",
    "..Rr.....ss..",
    "...rR....ss..",
    "....r....ss..",
    "........WWs..")
# both arms hang heavy at its sides, claws at the knee (pass 1 raised the right one)
DOWN_A = K.light(stack(FRONT), MATS)
DOWN_B = K.light(stack(K.bob(K.paste_rows(FRONT, 18, sym(18,
    "..Rr.....ss..",
    "...rR....ss..",
    "....r...WWs..",
    ".............")), 2, 18, -1)), MATS)

# behind: the mail coif, the cloak over the back with its folds and ragged hem, the raised arm on the right
BACK = sym(2,
    "..........mmm",
    "........mmMMM",
    ".......mMMmMM",
    ".......mMMMMm",
    ".......mMmMMM",
    ".......mMMMMm",
    "........mMMMM",
    "....RRsmMMMMM",
    "...RRss#RR#RR",
    "...RRss#Rr#RR",
    "...RRss#RR#Rr",
    "...Rrss#Rr#RR",
    "...Rrss#RR#Rr",
    "...Rr.s.Rr#RR",
    "..Rr.W.WRR#Rr",
    "..rR....rR#RR",
    "..Rr.....r.r.",
    "...rR....ss..",
    "....r....ss..",
    ".........ss..")
UP_A = K.light(stack(BACK), MATS)
UP_B = K.light(stack(K.bob(K.paste_rows(BACK, 19, sym(19,
    "...rR....ss..",
    "....r....ss..",
    ".........ss..",
    ".............")), 2, 19, -1)), MATS)

# profile: upright, the face forward out of the coif, the near arm reaching forward with its claw at head height,
# the cloak trailing behind, a stride
SIDE = rows(2,
    ".........mmmm...........",
    "........mMMMMm..........",
    ".......mMMMMMMm.........",
    ".......mMMMM#ss.........",
    ".......mMMMMsOs.........",
    ".......mMMMkWWWW........",
    "........mMMM#rr#........",
    ".......RmMMMWkW.........",
    "......RRMmMm#s..........",
    "......RRs#s#ss..........",
    "......RRss#ss...........",
    "......Rrs#s#s...........",
    "......RrRRRRR...........",
    ".....RrRrRrRr...........")
LEGS_STRIDE = rows(16,
    ".....Rr..ss.ss..........",
    "....Rr..ss...ss.........",
    "....rR..ss...ss.........",
    "...Rr...ss....ss........",
    "...r...ss.....ss........",
    ".......WWs....sWW.......")
LEGS_PASS = rows(15,
    ".....Rr...sss...........",
    "....Rr....ss............",
    "....rR....ss............",
    "...Rr.....ss............",
    "...r......ss............",
    "..........ss............",
    ".........WWsW...........")
ARM_SIDE = rows(10, "...........sss", "............ss", ".............ss", "..............sWs", "...............W.W")
RIGHT_A = K.light(stack(G.paste(SIDE, LEGS_STRIDE), ARM_SIDE), MATS)
RIGHT_B = K.light(stack(G.paste(G.shift(SIDE, 0, -1), LEGS_PASS), G.shift(ARM_SIDE, 0, -1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish({k: mail(v) for k, v in FRAMES.items()}, SHADOW)


NAME = "Ghast"
NOTE = [
    "The Braided Spear's tank (D-372), 2 per fight: a ghoul that kept more of its mind; brute, foot, HP 30, Bite its only attack. Pass 2 of the draft: the",
    "upright figure, rusted mail coif, Kareth's crimson cloak, violet skin and ember eyes kept; the jaws made the weapon (an open maw of fangs), both clawed",
    "arms hanging heavy like a tank's (pass 1's raised claw dropped), the green stench curls dropped (stray specks at 1x, no ability behind them).",
]
SOURCES = [
    "D-372: the Braided Spear's tank, 2 of them; a ghoul that kept more of its mind; brute,",
    "  cunning, foot; HP 30; Bite (the Hellhound's) its only attack, Scratch dropped.",
    "The coordinator: start from pass 1; the upright figure, coif, crimson cloak and violet skin fit;",
    "  keep the stench curls only if they read cleanly at 1x (they didn't: dropped).",
]


def pass1_strip():
    """Pass 1 as committed, rebuilt from git for the comparison strip (nothing written)."""
    import subprocess
    from present import strip_of
    here = os.path.dirname(os.path.abspath(__file__))
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=here, capture_output=True, text=True).stdout.strip()
    rel = os.path.relpath(os.path.join(here, "mon_ghast.py"), root)
    src = subprocess.run(["git", "show", "HEAD:" + rel], cwd=root, capture_output=True, text=True).stdout
    ns = {"__name__": "mon_ghast_pass1", "__file__": os.path.join(here, "mon_ghast.py")}
    exec(compile(src, "mon_ghast pass 1 (git HEAD)", "exec"), ns)
    fr = ns["build"]()
    return strip_of([G.to_image(fr[k], ns["PAL"]) for k in ORDER])


def sheet():
    import mon_skeleton_soldier as SS
    import mon_skeleton_archer as SA
    import mon_ghoul as GH
    s, a, gh, g = SS.build(), SA.build(), GH.build(), build()
    cast = [(g, PAL, "down_a", 3, 6), (g, PAL, "left_b", 7, 8), (gh, GH.PAL, "down_a", 5, 6), (gh, GH.PAL, "right_a", 1, 8),
            (s, SS.PAL, "down_a", 8, 6), (a, SA.PAL, "down_a", 4, 9), (s, SS.PAL, "left_a", 6, 10), (gh, GH.PAL, "down_b", 2, 10)]
    return SS.review_sheet("ghast", NAME, NOTE, build(), PAL, "zombie", SOURCES, [
        ("A Braided Spear crowd (its approved tiles): two ghasts with ghouls, soldiers and an archer, 3x and 1x",
         SS.crowd("spear", (0, 5, 9, 10), cast))],
        pass_n=2, extra=[("Pass 1 (git HEAD), for comparison: 4x and 1x", pass1_strip())])


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("ghast", build, PAL)
