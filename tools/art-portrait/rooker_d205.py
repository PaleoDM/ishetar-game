"""Rooker's portrait by D-205 (not wired): the user's own painting (Archive/Ishetar Web Game/Art Assets/Character Portraits/
Rooker Portrait.png), cut at x 107..610, y 145..816 (3:4, centred on the head, 504 painting pixels across, scaled to 288x384),
then pixelate.py: each 6x6 block to its dominant colour (a thin dark line, such as a mouth, kept), cut to 15 distinct Genesis-grid
colours. Note: the wider cut (504 painting pixels across), the user's pick, so his hat shows. The hand step: the talking frame opens the mouth; the closed frame shuts the eyes.

    python3 -I rooker_d205.py         # prints the three frames' sizes
"""
PALETTE = {
    "#": "#000000",
    "a": "#002424",
    "b": "#242424",
    "c": "#242448",
    "d": "#244848",
    "e": "#24246C",
    "f": "#48486C",
    "g": "#244890",
    "h": "#6C6C48",
    "i": "#486C6C",
    "j": "#486C90",
    "k": "#6C90B4",
    "l": "#B4D8D8",
    "m": "#D8D8FC"
}

NEUTRAL = [
    "#cc############eeffffeeeeff##ccchccccccccccccccc",
    "ccc###########eeeffffeleeff#cccchhhccccccccccccc",
    "ccc###########ee#ffff#eefff#ccchhhcccccccccccccc",
    "ccc###########ffffffffffff#ccggccccccccccccccccc",
    "ccc###########ffffffffffffccgggccccccccccccccccc",
    "ccc######################ccggggccccccccccccccccc",
    "ccc##############ffff#f#ccggggggcccccccccccchhcc",
    "ccc##############fff###ccggggggccccccccccccchhc#",
    "ccc#############fffffffccggggggcccccccccccchhhh#",
    "ccc#############ffffff#hcggggcccccccchcccccccc#b",
    "ccc#############fffjjfhccccccccccccchhhccccccc#b",
    "ccc############fjffjjfcccgcggccccccchhccccc#cc#b",
    "ccc############fjjjcccggggggggggccccc#cccccccc#c",
    "ccc############fjfccccggcccggccccccccccccccccc#b",
    "ccc############jjf#cccccccccccccccccccccc#cccc#c",
    "ccc############jjf#ccccccccccc#ccccccccccccc#c#b",
    "ccc############ccccccccccccccccccccccbccccccc##b",
    "cc##########chhcccccccccccccccchhccccccccccccc##",
    "cc#######cccchhhccccccccccccccchhhccccccccc#cc#c",
    "cc####cccccccccccccccccccccccccccccccccccccc#c#c",
    "cc##cccggggcggggggggggggccgcgggggccccccccccccc#c",
    "cccccggggggg####gf###fffffffff#gggccccccccccccc#",
    "cff#cccc#######cfff#fjjkjjjjjfff##ffgcccccccchhc",
    "fccccccc#b####cfffjfjjjjjkjjjjfkfcccfgggccccchhh",
    "ccccccccccc##ffffkfjjkkkkkkjkjfkkffcc#fggccccchc",
    "cccccccccccc#ffjjffjjkkkkjjjjjjfkjfffccb#ggccccc",
    "cccccccccccc#fffkfkkkjjk#jjkkkjjfkfffffccc#fggcc",
    "ccc##cccccccfjfk#kkkkkjkbkkkkkkkkjkjffffffbbcb#g",
    "cc####ccccccjjf#kmmmmbkkbkkmm#bmkkkffffffffbcc##",
    "ccc####cccccffb#b#####kk#bbb#######kfffffffffcc#",
    "cc##########jjbf##ll##jjjjj#mmm##d#kffffffffffc#",
    "cc##########jbbf##lbl#jjjj#bbblm#jffkjffffffffcf",
    "cc##########jjkb#ldal#jjjj#lddll#fjfkkffffffffff",
    "cc##########jjkbfbllb#jkjjf#lllbbjjfkkffffffffff",
    "cc##########jfjbfj##f#jjjjkb####kkkf#jjjffffffff",
    "cc##########jfjfbkjkbkkkjjkjkkkkkkkf#kkjffffffff",
    "cc##########ffjffkbbbkkjjjkkjkkkkkkf#kjfffffffff",
    "cc#########jf#jfbkkkbkkjjfjmkb#kkk#fjcjfffffffff",
    "cc#########j##jffbmbkkjjjjjjmkkmk#f#f#jjfjffffff",
    "cc########j##jjffbbjkkkkkbfjbmmk#ff#f##jffffffff",
    "cc########j##jjffb#bmkmbfffjjkkkfff#fj#jfffffffb",
    "cc#######jj##kjfff#jffjjffffjjkjffff#j#jfjj#ffff",
    "ccc######j###kkfffjfjjjkjkjfffjfbffffbcjjjkffjff",
    "ccc######j###kfffbjkk####kkfffjjfffffbcjjjjjjffj",
    "jj#######jjcckfffjjkbkkkk#kkfffffffffccjjjkjjjjj",
    "jjjj#####jjccjjcfjjkfffjfkbkfffffffffcbjkkjjjjjj",
    "jjjjjj####jccjjccjkbfffffffkkffffffffccjjjjjjjjj",
    "jjjjjjjb#kccjcjccjkbfffffffbkjfjjffffccjjjjjjkkk",
    "kjjjjjjjbfjjfjjcfjkfjffjfff#kkjjjjfffcc#jjjkkkkk",
    "kjjjjjjjjbjfjjccjjjfjkhjffffkkjjjjfffcbjjkkkkkkk",
    "kkjjjjjjjbjjjjjcjjkkkhhkjjjjkjjjjjjfjj##kkkkkkkk",
    "kkkjjjjjjjbbhhccjjkjh#bhjjjjjjjjdadjj#bkkkkmkmmb",
    "kkkkjkkbbjjjbbhjfjjjjj#jjjjkjjbdbhkkk#kkkmmmmmb#",
    "bkkkkkkhbajjjjjjkkkkcfjjcj##jjjjhhbkbbkmmmm####c",
    "kcfkkhbhhkkbbkkkcbkbbjjjjjjkkkkkbhbbmmmb#jj#jjfc",
    "ccc#hhdkjjkk#bbcckjjjkjjhkkkbb##mmmm##jccjjcjffc",
    "cccb#bmkk#jkkkkkbkjjk#bbhkbjjhbmbb#cccjccjjbjffc",
    "cccbbbbmmbbccbmbhhhbkbjjkiblm###jfjcccj#cjjcjffc",
    "cccbbbbbbmmccckbbjjjkbjbj###fjjjjfccccj#cjj#jffc",
    "cccbbbffjbmhhhbccjkjmjjjjfjjjjjfffccc#j#cjjcjffc",
    "cccbbbfjjjbbbjcccjjjmjjjjfjjjfffffccccjccjj#jfcc",
    "cccbbffjjjjcckccjjjjkfkjfffjjffffjccccjccjj#jfcc",
    "ccccbhfjjjjcjkccjjjjjfkjfjjjjfjffjcccccjcfj#ffcc",
    "cccbddfjjjjcjkccjjjbkfjjbjjjbf#ffjcccccfcfjjcffc",
]

# The hand edits, (x, y, key).
TALKING = [(21, 44, '#'), (22, 44, '#'), (23, 44, '#'), (24, 44, '#')]
CLOSED = [(17, 30, 'j'), (18, 30, 'j'), (19, 30, 'j'), (20, 30, 'j'), (27, 30, 'j'), (28, 30, 'j'), (29, 30, 'j'), (30, 30, 'j'), (31, 30, 'j'), (17, 31, 'j'), (18, 31, 'j'), (19, 31, 'j'), (20, 31, 'j'), (27, 31, 'j'), (28, 31, 'j'), (29, 31, 'j'), (30, 31, 'j'), (31, 31, 'j'), (17, 32, 'j'), (18, 32, 'j'), (19, 32, 'j'), (20, 32, 'j'), (27, 32, 'j'), (28, 32, 'j'), (29, 32, 'j'), (30, 32, 'j'), (31, 32, 'j'), (17, 33, '#'), (18, 33, '#'), (19, 33, '#'), (20, 33, '#'), (27, 33, '#'), (28, 33, '#'), (29, 33, '#'), (30, 33, '#'), (31, 33, '#')]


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
