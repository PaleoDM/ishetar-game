"""Lyra's portrait by D-205 (not wired): the user's own painting (Archive/Ishetar Web Game/Art Assets/Character Portraits/
Lyra Portrait.png), cut at x 273..776, y 27..698 (3:4, centred on the head, 504 painting pixels across, scaled to 288x384),
then pixelate.py: each 6x6 block to its dominant colour (a thin dark line, such as a mouth, kept), cut to 15 distinct Genesis-grid
colours. Note: the wider cut (504 painting pixels across), the user's pick; her eyes are closed in the painting, so the blink frame is the neutral one. The hand step: the talking frame opens the mouth; the closed frame shuts the eyes.

    python3 -I lyra_d205.py         # prints the three frames' sizes
"""
PALETTE = {
    "#": "#482424",
    "a": "#6C2424",
    "b": "#484824",
    "c": "#6C4824",
    "d": "#6C6C24",
    "e": "#904824",
    "f": "#B44824",
    "g": "#B46C24",
    "h": "#909048",
    "i": "#B46C48",
    "j": "#D89048",
    "k": "#B4906C",
    "l": "#B4B46C",
    "m": "#D8B46C",
    "n": "#D8B490"
}

NEUTRAL = [
    "llllllllllhhbbddddbbbbbbbbbddbdhhhlllllhhlllllll",
    "llllllllllhhhbddddbbbbbbbbbbddllhhhllllhhlllllll",
    "llllllllllhhhbdddbeebbbbbbbbdhhhlhhllllhhlllllll",
    "llllllllllhhhceeefffffffcbdddhhhllhhlllhhlllllll",
    "llllllllllhhceeeffffffffffdddhlhlllhlllhhlllllll",
    "hhhhllllllhceeeeffffffffffffdhlllllllllhhlllllll",
    "hhhhhhhhheeeeeeffffffffffffgffllhhhllllhhlllllll",
    "lllhhhhheeeaaaefffffffffffffgffhhhhhhllhhlllllll",
    "lllllllheaaaaaeefffffffgfffffgfhhhhhhhlhhlllllll",
    "llllllleaaaaaaaeffeffffffffffggfhlhlhhhhhllllllc",
    "lllllleaaaaaaaaeeaeffeeeffgffefffhhhlhhhhllllllc",
    "lllllceaaaaaaaeeaaaffffjfgjffeeffhhhlllhhlllllll",
    "lfjlleaaaaaaaaaaaaeffjmmnmmjjfaaffhhhllhhlllllll",
    "lffjieaaaaaeeaaaeeffjmmmnmmmmjfaefhhhllhhlllllll",
    "llifjjaaaaaaeeeaaeijjmmmmmmmmjgaefhlhllhhlllllll",
    "lllffijaaaeaaaaaeijjjmmmmmmmmmjaeehllllhhlhhllll",
    "lllieeeiaaaaaaaiijjjjmmmmmmmmmjafhhhhllhhhhhllll",
    "llleeefefaaaaaeiiifffjjjmmmmmmjaffhllllhhhhhllll",
    "llleeeieeeaaaeiiiijjifffjjmmmmjaefhllllhhhlhllll",
    "lleaaiieeeeaefiiiiiijiiejjjjfffaeihhlhhhhhhhhlll",
    "leeaaeieeeeeeiigiiijjjiijjjiiiiafghhhhhhhlhhllll",
    "eeeeaaifeeeeeigjjj#ijjiiimiijjiffhhhhhlhhllhllll",
    "heeaaaiiieeeeiggjmi##cmijmiijjiffhhhhlldhlllllll",
    "eeeaaa#iiieefffgjjmmmmjjjmm##ciefhhhhhldhhhlllll",
    "eeaaeaa#iieeeiffjjjjmjjjjjmmmmjefhhhhlldhhhhhhll",
    "eaaaeaaa##eeeiffgjjjmjjjgjjmmjjefhhhhhlddhhhhhll",
    "aaaaeaaa##aeiiigggjjjjjiijmjjjeeefhhhhhhhllhhhhl",
    "aaaaeafaa#eeiiiggjjjjmfiiiijjjefefhhhhhhhhlhhhhl",
    "aaaaeaaaeaeeiiiigjjjjmjeeemjjeefffhhhhhhhhhhhhhl",
    "aaaaeaaeaaeeiiiigjjjjmjiimmjjaffffhhhhhdddddddhl",
    "aaaaeaefaaeeeiiiiijijjjjmmjjeefffhhhhhhddddddddd",
    "aaaaeefeaeeeeeiiiiiiefffffjieefffhhhhhhdhddddddd",
    "aaaaaeea#eeeeeeiiiiijifffjjaeefffhhhhhhhhhdddddd",
    "aaaaeea#aeeeeeeeiiiiiieeejaeeefffehhhhhhhhhddddd",
    "aaaaeaf##eeeeeeeeiiigiiiiiaefffffehhhhhdhhhhdddd",
    "#a##aaa##ceeeeeeeeeigjmmjaeeefeffehhhhhdhhhhdddd",
    "#a###aef##eeeeeeeeeeiiiiaaeknnnnnihhhhhdhhhhhddd",
    "aaaa#aef####eeeeeeeee#kkkkknnnnnnkkhjihdhhhhhhbd",
    "cc#aa##f#b#b##ceeeeee#kkkknnnnnnnnknkmmmmmhhhhhd",
    "cc##aaee##bbbb##eceec#kkkknnnnnnnnkiijjjjmhhhhhd",
    "eee#aaea###bbbbbbbb#bbkkkknnnnnnnnceiieeijmddhhh",
    "eggg#aaaabb#bbbbbbbbbbbkkkknnnnnnnbeeijmejjmdddh",
    "cggg##aeec#bbbbbbbbbbbbkkkknnnnnnkeniijmmmmmdddd",
    "gjjj##aefcccbbbbbbbbbbbkkkkkkknkkkniiiijjmmmmddd",
    "jcgjj##efccccebbbbbbbbbbkkkkkkkkkeeiiijmiijmjddb",
    "jeggg##efcccccgggbbbbbgcckkkkkkkeeeeiiijmmmmjddd",
    "geggg##eeccccceigggggggcckkccknefeeeieeiijjmmdbd",
    "ecgeebbefceeccgggggggggiccccceeeffeeeimmmiijjddb",
    "cceeebcefekceggggjgjjjggeekcefeefffeeiijmmmjddhd",
    "ggige#eeffikkkgggggjjjjggkkkefeeeffeeeeijjmjdddh",
    "cigggcckkfknnnkkkkgjjjknnnnkkfeeeffeeeeeiiiidddh",
    "ggg##eekkfknnnnnnnnnnnnnnnnnkffeeefeeeeeiiiidddd",
    "eg##cggkkfnnnnnnnnnnnjnnnnnnnffeeefe#eeiigg#gddd",
    "g###ggikkfknnnnnnnnnjmnnnnnnnkffeffa#eiiiggcgddd",
    "e#b#ggkffknnnnjjnnnnjjmnnnmnnnkfffec#eeeigjjcbdd",
    "##b#ggkfknnnnnnjjjnnjjjmnjjnnnkkfeefcceeiejeiddd",
    "#bb#gjkfknnnnnnnjjjjjjjjjjjnnnnkfeeee#cceecgggdd",
    "#bbegjkkfnnnnnnnnjjjjmmmjjjnnnnnfkeeeb##cccgjgdd",
    "#b#egkkkkgnnnnnnnjjjjmmmmjjnnnnngkcee###gccgjgib",
    "##eegkkknknnnnnnjjjjjjmmjjjjjnnnkgkae###gccggggb",
    "##eekkkkkknnnjjjjjjjjjjjjjjjjjjnnkk#aa##eccggggc",
    "#ceckkkkkjnnnjjjgjjgjjjjjjjjjjnnnkk#aabb#eccgjgi",
    "cccckkkkkknnnnnnnggggjjjjjggnnnnkkk#aabb#eccigjg",
    "ccccckkkkknnnnnnnkgggggggggnnnnkkkk#a#bbbecceggg",
]

# The hand edits, (x, y, key).
TALKING = [(23, 29, 'a'), (24, 29, 'a')]
CLOSED = []


def _apply(edits):
    rows = [list(r) for r in NEUTRAL]
    for x, y, k in edits:
        rows[y][x] = k
    return ["".join(r) for r in rows]


def frames():
    return {"neutral": list(NEUTRAL), "talking": _apply(TALKING), "closed": _apply(CLOSED)}


if __name__ == "__main__":
    f = frames()
    assert all(len(v) == 64 and all(len(r) == 48 for r in v) for v in f.values())
    print({k: (len(v[0]), len(v)) for k, v in f.items()}, len(PALETTE), "colours")
