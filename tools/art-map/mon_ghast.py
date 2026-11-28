"""The ghast's 24x24 map sprite, pass 1 (Chapter 2, the Braided Stream): an original design, drawn as keyed grids to
the map-sprite grammar. A ghoul that kept more of its mind: it stands upright, still in its rusted mail coif and a
tattered crimson cloak of Kareth's banner, one claw raised, and its stench rises off it in green curls. Bruised
violet skin and ember eyes set it apart from the crouching, grave-green ghoul. Provenance: README.md.

    python3 -I mon_ghast.py            # writes out/mon-ghast-map.png (SF2 order)
    python3 -I mon_ghast.py down_a     # ASCII of one frame
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mon_kit as K  # noqa: E402
from mon_kit import rows, stack, sym, touch  # noqa: E402
G = K.G

# 12 colours, ink included: bruised skin in three tones, rusted mail in two, the banner's crimson in two, ember eyes,
# bone claws and teeth (the highlight), and the stench's two greens.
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
    "G": 0xA8DC50,  # the stench
    "g": 0x4C7C28,  # the stench, dark
}
ORDER = K.ORDER
SHADOW = {21: (6, 18), 22: (5, 19), 23: (7, 17)}
MATS = [("s", "S", "k"), ("M", "M", "m"), ("R", "R", "r"), ("G", "G", "g")]


def mail(g):
    """Rusted mail: every interior mail pixel on a checker takes the shade, so the coif reads as rings."""
    src = G.norm(g)
    out = [list(r) for r in src]
    for y in range(1, 23):
        for x in range(1, 23):
            if src[y][x] == "M" and (x + y) % 2 and all(src[y + b][x + a] not in ".#" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = "m"
    return ["".join(r) for r in out]


def wisp(x, y, flip=False):
    c = [".G", "G.", ".g", "g."] if not flip else ["G.", ".G", "g.", ".g"]
    return G.paste([K.E] * 24, c, x, y)


# front: the coif framing a gaunt face with ember eyes and teeth, mail over the shoulders, ribs, the rag, the cloak
# behind the arms, thin legs
FRONT = sym(2,
    "..........mmm",
    "........mmMMM",
    ".......mMMMMM",
    ".......mM#sss",
    ".......mMsO#s",
    ".......mMk#W#",
    "........mMk#k",
    "....RRsmMMMMM",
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
# its right arm (the viewer's left) raised, claw up beside the coif; the hanging arm under it erased to the cloak
FRONT = touch(FRONT, {**{(x, y): "R" for x in (5, 6) for y in range(11, 15)}, (6, 15): ".", (5, 16): ".", (7, 16): "."})
ARM_UP = rows(3, "...W.W", "...WsW", "....ss", "....ss", "....ss", ".....ss", ".....ss")


def front(dy=0, legs=None):
    body = FRONT if not legs else K.paste_rows(FRONT, 18, legs)
    return K.light(stack(wisp(0, 9 + dy), wisp(20, 3 + dy, True), G.shift(body, 0, 0), ARM_UP), MATS)


DOWN_A = front()
DOWN_B = K.light(stack(wisp(0, 8), wisp(20, 2, True), K.bob(K.paste_rows(FRONT, 18, sym(18,
    "..Rr.....ss..",
    "...rR....ss..",
    "....r...WWs..",
    ".............")), 2, 18, -1), G.shift(ARM_UP, 0, -1)), MATS)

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
BACK = touch(BACK, {**{(x, y): "R" for x in (18, 17) for y in range(11, 15)}, (17, 15): ".", (19, 16): ".", (17, 16): "."})
ARM_UP_BACK = G.mirror(ARM_UP)
UP_A = K.light(stack(wisp(1, 4), wisp(20, 10, True), BACK, ARM_UP_BACK), MATS)
UP_B = K.light(stack(wisp(1, 3), wisp(20, 9, True), K.bob(K.paste_rows(BACK, 19, sym(19,
    "...rR....ss..",
    "....r....ss..",
    ".........ss..",
    ".............")), 2, 19, -1), G.shift(ARM_UP_BACK, 0, -1)), MATS)

# profile: upright, the face forward out of the coif, the near arm reaching forward with its claw at head height,
# the cloak trailing behind, a stride
SIDE = rows(2,
    ".........mmmm...........",
    "........mMMMMm..........",
    ".......mMMMMMMm.........",
    ".......mMMMM#ss.........",
    ".......mMMMMsOs.........",
    ".......mMMMk#Ws.........",
    "........mMMMkk..........",
    ".......RmMMMMs..........",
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
ARM_SIDE = rows(6, "................W.W", "...............sWs", "..............ss", ".............ss", "...........sss")
RIGHT_A = K.light(stack(wisp(3, 3), wisp(1, 10, True), G.paste(SIDE, LEGS_STRIDE), ARM_SIDE), MATS)
RIGHT_B = K.light(stack(wisp(3, 2), wisp(1, 9, True), G.paste(G.shift(SIDE, 0, -1), LEGS_PASS), G.shift(ARM_SIDE, 0, -1)), MATS)

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish({k: mail(v) for k, v in FRAMES.items()}, SHADOW)


if __name__ == "__main__":
    K.cli("ghast", build, PAL)
