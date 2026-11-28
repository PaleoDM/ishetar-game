"""Meris's 48x64 dialogue portrait, drawn by hand on SF2's Sheela (portrait-grammar.md section 10).

    python3 -I meris.py                 # writes out/meris-portrait.png (neutral, talking, eyes closed)
    python3 -I meris.py neutral         # ruled ASCII of one expression
    python3 -I meris.py sheet           # the review sheet: .snaps/art/portrait/meris-portrait-hand.png

A reskin (D-103) on the construction of Shining Force II's Sheela, not mirrored: a strong three-quarter head
turned toward the text box and tilted, so the eye line rises toward the far side (the far eye five rows above
the near one) and the chin sits low at the lower right; the nose runs down toward the far contour; the jaw is one
long diagonal from under the near ear to the chin, with the neck below it on the near side; hair out to the near
edge, the backdrop down the far side.

Repainted into Meris from the user's art of her (Archive/.../Monster Portraits/Meris Portrait.png): long dark
brown wavy hair parted near the middle and falling past the shoulders, loose wisps over the brow; a careworn,
weathered face with worried brows drawn up at their inner ends, the lines between them, tired lids and a mouth
turned down; hazel-brown eyes; a blue-teal shawl over both shoulders with a leather strap across the near one;
Ellie, swaddled in cream, in the crook of her arm at the lower right; a pale cloudy sky behind. Everything that
made Sheela (the short fringe, her orange-brown hair, her bare shoulder, the blue backdrop) is gone. Lit from
the top-left, the game's rule, so the near cheek is lit and the plane beyond the nose is in shadow.

BASE was laid out in a scratch draft, by hand: the hair, face, neck, shawl and bundle as spans per row following
Sheela's head, the hair's strand lines as hand-placed lines (the near locks waving down past the jaw), the lit
locks, the face's form shading, the neck's shadow, the shawl's folds and Ellie as hand-placed runs. It was pasted
here and is edited by hand. The features are stamps; the expressions differ only in the eyes and the mouth.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import harness as R  # noqa: E402
import pgrid as P  # noqa: E402

OUT = R.OUT
NAME = "Meris"
KEY = "meris"
BASE_SHEET, BASE_MIRROR = "sheela", False
ART = os.path.join(R.ARCHIVE, "Monster Portraits", "Meris Portrait.png")
REFS = [("the user's art of her (read-only)", ART, ("h", 256))]
LINES = ["Four of them left: Dalrick,", "Bran, Jora, Mickell. That was", "days ago. Nobody has come back."]
TITLE = "Meris: drawn by hand on SF2's Sheela (portrait-grammar section 10)"
SUBTITLE = ("Sheela's tilted three-quarter head, rising eye line, long jaw diagonal and low chin; repainted from the "
            "user's art: dark wavy hair, worried brows, teal shawl and strap, Ellie swaddled.")

# 14 colours on the Genesis grid. Shared tones: the hair's mid is the skin's line (lids, nostril, mouth) and the
# irises' rim; the hair's lit tone is the irises; the hair's warm sheen is the skin's deep shadow (the jaw's shadow
# on her neck); the cream is the eye whites, the catchlights and Ellie's swaddling; the shawl's lit folds are the
# sky's low band.
PAL = {
    "#": 0x240000,  # ink, a warm black: the jaw, the lashes, the pupils
    "h": 0x482400,  # hair dark: strand lines, brows
    "H": 0x6C4824,  # hair; the skin's line; the irises' rim; the swaddling's outline
    "I": 0x906C48,  # hair lit; the irises
    "u": 0x904824,  # skin deep shadow: the jaw's shadow on her neck
    "e": 0xB46C48,  # hair sheen; skin shadow, the lips, the flush
    "s": 0xD8906C,  # skin mid
    "S": 0xFCB490,  # skin light, weathered warm; Ellie's face
    "W": 0xFCFCD8,  # eye whites, catchlights, the swaddling
    "c": 0xD8D8B4,  # the swaddling's shade, the eye whites' shade
    "t": 0x24486C,  # shawl, dark folds
    "T": 0x486C90,  # shawl
    "L": 0x6C90B4,  # shawl, lit edge; the sky low
    "B": 0x90B4D8,  # the sky
}
BACKDROP = P.backdrop([(0, "B"), (40, "L")])
DITHER = {}

BASE = P.grid("""
 0 HHIHHhHH HhHHHhHI HhHHHhHH HHhHHHhH HhhHhhhH hHhhhHhh
 1 HHHHhHHH hHIHhHHH hHHIhHHH HHhHHIhH HHhhHhhh HhHhhHhh
 2 HHHhIeHh IeehIeHh IeIhIeHH hIhHHHII HHhhhHhh hHhhhHhh
 3 HHhIeHhI eIhIeehI eHhIeIHh IeHhHHIH IHHhhhHh hhHhhHhh
 4 HheIHhIe HhIeIhIe ehIeHHhI eIHhHHHI hHHHhhhH hhhhHhhh
 5 hIeHhIee hIeHhIeI hIeeHHhI eHHhHHHH HIHHHhhh HhhhHhhh
 6 eIHhIeHh IeIHIeHh IeIHHhIe HHhhHHHH IHhHHHHh hHhhhHhh
 7 IHhIeIhH IHHIeHhI eHHHhIHH HHhhHHHH HHhHHHHh hHhhhHhh
 8 HIHHHHhI HHhIHHIe HHHHIHHH HhHHhHHH HHHhHHHh hhHhhHhc
 9 HHIHHHhH HhHHHIHH HHHhHHHH hHHHhHhH HHHHhHHH hhHhIHhc
10 HHHHHhHH HhHHhhHH HHhHHhhH hHHHhHHh HHHHhHHH hhhHhHhc
11 HHHHHhHH hHHHhHhH HhHHhHHH hHHHhHHH hHHHHhHH hhhHhHh.
12 HHHHHhHH HHHhHHHH HhhHHHHh HHHHhHHH hHHHHHhH hhHHhHh.
13 HHHHhHIH HHhHHhhH hHHHHHhh HHHHHhHH HhHHHHhH hhHhhhc.
14 HHHHhIIH HHhHHHHh HHHHHhhH HHHHHhhH HHhHHHHI hhhHhhc.
15 HHHHhIeH HHhHhHHH HHHHhhhH HHHHHsss HHHhHHHH hhHhhhcL
16 HHHHhHIH HhHHHHHH HHHhhhHH HHHHssss ssHHhHHH hhHhhhh.
17 HhhhHHHH HhHHHHHH HHHhhHHH HHHssSSs sSssHhHH hhhHhhh.
18 HhhHHHHH hHHHHHHH HHhhhHHH HHsSSSSh SSssHhHH hhhHhhh.
19 HhhHHHHH hHhHHHHH HHhhhHHH HHsSSSSS hSSSsHhH hhhhHhhc
20 HHhIeHHH hIHHHHHH HhhhHHHH HsSSSSSs hSSSSshH hhhHhhcL
21 HHhIeIHH HIeHHHHH HhhHHHHH HsSSSSSS ShSSSsHh hhHHhhL.
22 HHhhIIHH HhIHHHHH hhhHHHHH sSSSSSSS SSsSSSsH hhhhHhh.
23 HhhHhIHH HHhHHHHH hhhHHHHH sSSSSSSS SSSSSSSS HhhhHhh.
24 HHhHhHHH HHhHHHHh hhhHHHHS SSSSSeSS SSSSSSSs HhhhHhh.
25 IhHHhHHH HHhHHHHh hhHHHHSS SSSSSeSS SSSSSSSs ehhHhhc.
26 IeHhHHHI HhHHHHhh hhHHHSSS SSSSSSeS SSSSSSSs ehhHhhc.
27 HIHhHHHH HhHHHhhh HHhssSSS SSSSSSSS SSSSSSSs ehhHHhLc
28 HhhIHHHH hHHHhhhH hsSSSSSS SSSSSSSS SSSSSSSs ehhHh...
29 HhhHHHHH hHHhhhhh sSSSSSSS SSSSSSSS SSSSSSSs ehhHh...
30 HHhIeHHH hIHhhhhs SSSSSSSS SSSSSSSS SSSSSSSs ehHhh...
31 HHhIeIHH HIhhhhsS SSSSSSSS SSSSSSSS SSSSSSSs ehHhhc..
32 HHhhIIHH HhhhhsSS SSSSSSSS SSSSSSSS SSSSSSSs sehHhc..
33 HHhHhIHH hHhhSSSS SSSSSSSS SSSSSSSS SSSSSSSs sehHHhL.
34 HHHHhHHH HHhhSSSS SSSSSSSS SSSSSSSS SSSSSSss sehhHh..
35 IHHHhHhH HHhhSSSS SSSSSSSS SSSSSSSS SSSSSSss sehHh...
36 hIHhHHHH HhHhssSS SSSsssss sSSSSSSS SSSSSSss sehHh...
37 hhHhHHHH HhHhssSs SSSSSssS SSSSSSSS SSSSSSss ehhhh...
38 HHhHHHHH hHHhsSSS eSeSSSSS SSSSSSSS SSSSSSss ehhh....
39 HHhHHHHH hHHhsSSe SeSSSsSS SSSSSSSS SSSSSSss ehH.....
40 HHhIeIHH hIHhSsSS SeSSSSSS SSSSSSSS SSSSSSss e#......
41 hHHIIHHH HeHhSsSS SsSSSSSS SSSSSSSS SSSSSsss e#......
42 HHHhIHHH HhHhSssS SSSSSSSs SSSSSSeS SSSSSsss e#......
43 HHHHhHHI HHhhSsss SSSSSSSS SSSSSeSS SSSSssss e#..c...
44 HHHHhHHH HHhhh#ss ssSSSSSS SSSSSeSS SsSSssss e#cc....
45 hhHHhHHH HHhhHH## ssssSSSS SSSSSSSS SSSSssss e#.B....
46 IHHhHHHH HhHHHIhI #esssssS SSSSSSSS SSSSSsss e#......
47 HHhhHHHH HhHHIHhI I#eessss sSSSSSSS SSSSSsss e.......
48 HHhHHHHH hHHIIHhI II##eess ssSSSSsS SSSSSsse #.B.....
49 hHhHHHHH hHHIeHhu IIII#ees ssSSSSSS SSSSssee #Bc.....
50 HHhIeHHH hHHHIHhu uIIII##e esssSSSS SSSSssee #..B....
51 HHHIHHHH HhhHIhHu uuIIIII# eesssSSs SSSsssee #.HHHHHH
52 HHHhHHIH HhhHHhHe euuIIIII ##eessSS SSSsseSe HHcccccH
53 hhHHhHHH HHhhIHhe eeuuIIII II#eesSS SSsseSeH HcsSSscW
54 LL#HhHHH HHhIeHhe eeeuuIII III##eeS SsseSSeH csSSSSsc
55 LLLL#HHH hHHIIhHe eeeeuuII IIIII#eS seesSSeH cSSSSSsc
56 LLLLHhT# HHhIHhHe eeeeeuuI IIIIII#s eeeeee#H cSHSSHsc
57 TLLLLHhT T#hHhHHe eeeeeuuu IIIIIII# ######HW ceSSSesc
58 tTTLLLHH hTT#hTHe eeeeeeuu uuuu#LLL TTTTTHHW csSeescc
59 TttTTLLu HhTTT#TT eeeeeeuu uuu#LLTT TTttTHWW csssscWc
60 TTTtttTL HHhTTTT# Teeeeeuu uu#LTTTT tLTTTHWW WccccWcc
61 TTTTTttT THhLTTtT TT#TTTTu u#TTTTtT TTTTTHWW WWWWcWcc
62 tTLTTTTt tTHHhLTT TTTTTTtT TTtTTtTT TTLTTHWW cWWWWcWc
63 TttTTTTT TttHhTTL TTLTTTTT tTTTTtTt TTTTTHWW WcWWWWcc
""")

# ---------------------------------------------------------------- features (stamps; '.' keeps the base)
# brows: drawn up at their inner ends (worry), the near one sloping down to its outer end
BROW_N = P.stamp("""
..........hh
......hhhhH.
..hhhhH.....
.hH.........
""")
BROW_F = P.stamp("""
hh.......
.Hhhh....
.....hhhH
""")
# the near eye: a lid crease, a heavy lash with a flick at the outer corner, the white shaded under the lid, the
# iris toward the inner corner (she looks out past the viewer), dark in its upper half with the catchlight on its
# upper left, lit below; the lower lid and a tired shadow under it
EYE_N = P.stamp("""
....eeeeee..
..#########.
.#cWWH###Hc#
..#WWIW##IW#
...cWIIIII#.
....eHHHHe..
""")
# the far eye, foreshortened by the turn, five rows higher with the tilt
EYE_F = P.stamp("""
..eeee..
.######.
.#WH##H#
.cWIW#I#
..cIIII#
...eHHe.
""")
# eyes closed: the lid in skin, the lash a line curving down in the middle
EYE_N_CLOSED = P.stamp("""
....eeeeee..
..sSSSSSSSs.
.#sSSSSSSSs.
..##sSSSs##.
...s####s...
....esssse..
""")
EYE_F_CLOSED = P.stamp("""
..eeee..
.sSSSSs.
.sSSSSs#
.##sS##.
...###..
...esse.
""")
# the nose: the bridge's far side in shadow down toward the tip, the tip's sheen, the wing and nostril, the
# shadow under it
NOSE = P.stamp("""
.es......
.es......
..es.....
..es.....
...es....
...es....
....es...
....es...
...sSWe..
..s.SSSe.
..eH#ees.
...eeee..
""")
# the mouth: worried, the line rising with the tilt, both corners turned down, the lower lip lit
MOUTH = P.stamp("""
...HH##H.
.HH#H..eH
H.eeee...
...ss....
""")
# talking opens it: the upper lip, the teeth, the dark inside, the lower lip
MOUTH_TALK = P.stamp("""
...HHHHHH
.HHWWWWW#
H.#####H.
..#eeee..
...ss....
""")
POS = {"brow_n": (16, 26), "brow_f": (31, 22), "eye_n": (16, 30), "eye_f": (32, 26), "nose": (30, 30),
       "mouth": (28, 45)}


def compose(expr="neutral"):
    g = list(BASE)
    g = P.paste(g, BROW_N, *POS["brow_n"])
    g = P.paste(g, BROW_F, *POS["brow_f"])
    if expr == "closed":
        g = P.paste(g, EYE_N_CLOSED, *POS["eye_n"])
        g = P.paste(g, EYE_F_CLOSED, *POS["eye_f"])
    else:
        g = P.paste(g, EYE_N, *POS["eye_n"])
        g = P.paste(g, EYE_F, *POS["eye_f"])
    g = P.paste(g, NOSE, *POS["nose"])
    g = P.paste(g, MOUTH_TALK if expr == "talking" else MOUTH, *POS["mouth"])
    return g


EXPRS = R.EXPRS
frames, images, main = R.bind(globals())

if __name__ == "__main__":
    if sys.argv[1:] == ["sheet"]:
        import handsheet
        handsheet.sheet(sys.modules[__name__])
    else:
        R.cli(globals())
