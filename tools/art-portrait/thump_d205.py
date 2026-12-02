"""Thump's portrait by D-205 (not wired): the user's own painting (Archive/Ishetar Web Game/Art Assets/Character Portraits/
Thump Portrait.png), cut at x 240..743, y 90..761 (3:4, centred on the head, 504 painting pixels across, scaled to 288x384),
then pixelate.py: each 6x6 block to its dominant colour (a thin dark line, such as a mouth, kept), cut to 15 distinct Genesis-grid
colours. Note: the wider cut (504 painting pixels across), the user's pick; his face is the softest of the five, a candidate for hand cleanup. The hand step: the talking frame opens the mouth; the closed frame shuts the eyes.

    python3 -I thump_d205.py         # prints the three frames' sizes
"""
PALETTE = {
    "#": "#242400",
    "a": "#482400",
    "b": "#6C2400",
    "c": "#484800",
    "d": "#6C4800",
    "e": "#6C4824",
    "f": "#904800",
    "g": "#6C6C24",
    "h": "#B44800",
    "i": "#906C24",
    "j": "#B46C24",
    "k": "#909048",
    "l": "#D89048",
    "m": "#B4B448",
    "n": "#D8B490"
}

NEUTRAL = [
    "ggkkkkkkkkkkkmmmmmmmmnnnnnnnnnnnnnnnnnnnnnmmkkkk",
    "ggkkkkggkkkkkmmmmmmnnnnnnnnnnnnnnnnnnnnnnnmkkmkk",
    "ggkkkkgkkkkkkkmkknnnlnnnnljnnnnfnnnnnnnnnmmmmmmm",
    "ggkkkkkkkmkkmmmknnnjjfffffjjffffnnnnnnnnmmmmmmmm",
    "gkkgkkkkkkkmmmmknfffffffffffffffjjnnnnnnmmmmmmmm",
    "gkkgkgggkkkkkmmkkffffffffffffffffjjnnnnmmmmmmmmm",
    "kkkkkgggkkkkkkkkffbbbbffffffffbbbfflnjkmkmmmmmmm",
    "kkkkkkgkkkkkidkffbbfbbffhhffffbbbbffffjkkmmmmmmi",
    "kkkkkkkkkkkkffbbbbbbbffhhhfffbbbbbffffiikmmmmmmd",
    "kkkkkkkkkkkfffbfbbbfffhhfffbfbbbfbfffffkkmmmmmkd",
    "kkkkkkkkkkkkfbbbbbbbffhhhfbbbffffffffffjkmmmmmid",
    "kggkkkkkkkkkaaabbfbbfffhfbfbbffffffjffbfmmmkkkid",
    "gggkkkkkkkkbbabbfbbbffhfffjffjffffjfffbdmmmkkkkd",
    "gggkkkkkkikfbbabbbbafffffjllljjffhffbbafkkdfkkkd",
    "gggkkkkkkijfbbabbbbafbfbfllnllhhhffffbbbdkffkkkd",
    "gggkkkkkkkifbabbbbdabbbffjjlnlhffffffbaadkfffkkj",
    "gggkkkkkkkkfaaabbbffbfffffllllllfffffbabffffjjff",
    "ggkkkkkkkkkbaaadfjfffffjlllllllljffbbaaabfffjjjj",
    "kkkkkmkkkjjdaaadfjjjbjlllljffffjjfbaaajffffjjjjf",
    "kmkkkkkkkfffaaaddbfjlljllbadllljjfaaajbffffjlajj",
    "kmmkkkkkkkfffaadfiaaflljbbfjjjjljjbbffbffjjj##jj",
    "kkmkkkkkkkfffaaddddaadlljidiaajjljfffbjdjjjjljjj",
    "kkkkkkkkkkkfjbaddai##dlljjdiaallljfffbbfjjjjjjjj",
    "kkkkkkmkkkkjjdafjfjiddlllljjljllljffjffjelljjjjj",
    "kkkkkkmmkkkkfdafjjjjjfllllllllljjjffjffjaeiiiiij",
    "kkkgkkkkkkkkkfdfjjjjfjjlljllllljjjffffj#adediiij",
    "gkkkkkkkkkkkkddffjjjfjjljjjjjjjjjjffjf###ddiiiij",
    "kkkkkkkkkkkkkkdffffffjjjjjjlfjjjjjfdjf###ddiiiij",
    "kkkkkkkmkkkkkdfdffffdafjflllljfjjjfa#####adiiiij",
    "kkkggkmmkkkkkkddddidfffjlllljjjjjjf######aediidf",
    "kkgggkkkkkkkkkkkdddddfjjllialljjjfe###c##aeddddf",
    "kkgkkkkkkkkkkkkkaddffdiiiijlljjjfdd#ccc##ada#edf",
    "kgggkkkkkkkkkkkk##ddjfjjjjllljjfdddcccc##dd###df",
    "kgkkkkgkkkkmkkcc###dfdfffjjjjjfdddccgcc#af####ff",
    "gkkkgggkkkkkk#######ddjjjjljjfdddcccgc##fd#c#fff",
    "kkkkgggkkkkkk#c######djjlljjfdddccggc##edcccfjd#",
    "kkgggggggkkgc##c#####efffffaedeccgg#ccccgggedjcc",
    "gggggigggggccc##c######aaaaedacgg##ccccggggedcgg",
    "ggkgkigggkgc#c##cc#####aaeddcccc##ccgggggggggggg",
    "ggggggggggccc#c##cc####aee#cccc##cccccgcgggggggg",
    "lggggggggcccc####ccc###aeccccccgggg####ccgkggggg",
    "lgggggggg##########cc##aaccccc########cggggccggg",
    "jfggggggcgc#########c##c#c###########cccgggcccgg",
    "fdgggggggg###cc###########c######c#cccgccccccccg",
    "edgggggggc#cc###c##da##c##cc###c#cccccggggcccgcc",
    "dfggggggcccc###cccd######d#gg#cc#ggggcgggggccggc",
    "jfggggggcc###cccc####dd#e###cccccggggggcgggg#ggg",
    "jfgggggc#####ccc###cd###a#ccccccg#cg#ggggggg###c",
    "ffggggggc####cc##cc#a##d##ccggccc#####gg#gggcccc",
    "fdgggggg#cc##c#cccc#adda#gccggcgcg#ccc###c#ggccc",
    "de#gggg###c####ccc####dc#ccccggggcccgg##ccccccdc",
    "dd#cggg##c#####c###ec##c###cc#gggcccgg#ccccccdid",
    "dd###gg#eeeee##c###de#####gc##gggcccc##cc##ciiii",
    "dd#cc##eddeee#######e#d#cc#c###g##gcc###cccciiii",
    "dcccc####dddee######cadccc#c###c###c#####ccciiii",
    "dccccc#caadde#######ddccggcc#c###########cciiiii",
    "ccccccccadeddc#####cddccggccccccccc######cciiiii",
    "##ecccccaddedcc####cdcccg#ccccccccc######ciiddii",
    "##ecccccdddddd#####cd#c####cgcccccc######cdccdii",
    "##ccc#ccdddead####cc####ccccccccccccc####giciiii",
    "##cc#cccdddeae####cc###cdcccccggc#ccc####gcgiiid",
    "#####cccddddae####cc#cccdcggcccccccc#####cgccedd",
    "#####c#dddedee#####c#ccigc#ccccccccc######ccddii",
    "###c##eddeaea######cc#ccdc#cccc###c#########diii",
]

# The hand edits, (x, y, key).
TALKING = [(22, 32, 'a'), (23, 32, 'a'), (24, 32, 'a'), (25, 32, 'a')]
CLOSED = [(19, 21, 'j'), (20, 21, 'j'), (28, 21, 'j'), (29, 21, 'j')]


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
