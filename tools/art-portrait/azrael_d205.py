"""Azrael's portrait by D-205 (not wired): the user's own painting (Archive/Ishetar Web Game/Art Assets/Character Portraits/
Azrael Portrait.png), cut at x 296..583, y 186..569 (3:4, centred on the head, full size: 6 painting pixels per portrait pixel),
then pixelate.py: each 6x6 block to its dominant colour (a thin dark line, such as a mouth, kept), cut to 15 distinct Genesis-grid
colours. Note: his painting is a full-figure shot, so his face is the smallest. The hand step: the talking frame opens the mouth; the closed frame shuts the eyes.

    python3 -I azrael_d205.py         # prints the three frames' sizes
"""
PALETTE = {
    "#": "#242424",
    "a": "#482424",
    "b": "#244848",
    "c": "#24486C",
    "d": "#906C24",
    "e": "#D82424",
    "f": "#906C48",
    "g": "#006CD8",
    "h": "#2490D8",
    "i": "#4890B4",
    "j": "#D8B424",
    "k": "#48D8D8",
    "l": "#D89090",
    "m": "#FCB490",
    "n": "#6CFCFC"
}

NEUTRAL = [
    "iccccccccccccccccccccccccccccccccccccccccckinnnn",
    "ncccckcccccccccccccccccccccccccccccccccccccinnnn",
    "ncccccccccccccccccccchhccccccccccccccccccccinnnn",
    "nccckncccccccccccchcccckkhcggccccccccccccccinnnn",
    "nhccccccccccccccccchgchhhhhghhgccccccccccccinnnk",
    "nnhckccccccccccccccckkggggggkinccccccccccccinnni",
    "nnhccccccccccccccckkghhhgghhhhkkhccccccccccinnkk",
    "nnhhcccccccccccccccgkkkggghnhkkhhhcccccccchnnnii",
    "nnhhccccccccccccccckkhggchgkkhhhhccccccncchnniii",
    "nnnhhcccccccccccchikgkgkmmmhghghggccccccccnnniik",
    "knnnhccckccnkccccchckkhhhmmgcchchhccccckchnnkiin",
    "kknnncccccckccccchcckcc##h###mhcchcccccchknkikkk",
    "ikknnnnhcccccccccccchcce#mbelifmccccccchnnkiikkk",
    "niiiknnnnihhiiccccccccammmmmmmfmggccchknnniikknn",
    "niiiiknnnnkiiiiicccccc#mmmmmmmmcgcccchnnniiikknn",
    "kkkkiiinnnnnnnniicc####mmmmmmmgggcchhnnnkiinknnn",
    "kknkiiiikkknnnn###c#####maammfg####hnnnkiikkknnn",
    "nnnikkiiiikkn#####b#ci###mmffff##b##nnkkiikkkknn",
    "nnkkkkiiiikknikiciii##b###aff#####ii#kkkikknnnkk",
    "nnknnnkkii#iiicciiiii##b######i###bb#kiiknknnnik",
    "nnnnnkkknk####cciiiii##bb####i###b####kkknnknnkk",
    "n###kkikk######bbcccbb##b####c###b#cc##kknnnkkkn",
    "##ni######b#####bbbbbcb######c##b##ccik#kknnnnkn",
    "iiiii#bbb#bb#b##i##c##b############ccii#bkkkkknn",
    "cccbb###b##b#####bcc##b#bbc########cccii#knkknnn",
    "cca#b####b#######b#####ciiiicc#ciii##cbik#knnnnn",
    "ccc#b##################cciiiiccciiib##bb#nnnnnnn",
    "cc###################bbbcciiiccciiib#bi#nnnnnnnn",
    "#i#c#################b#bbcciic#ccccb#c##nnnnknnn",
    "#######nnbbb#n#########bbbcccc##bccb####nnnnnkii",
    "nnnnknnnnnnnkn########bcbbbbbc##bb#####b#nknnnki",
    "nnnknnnnknnkkn####k###ccc#####cc#b####bb##nknnki",
    "kkknnnnkknnkkk####k#b##ccccciicii#######b#nnknkn",
    "kkknkkkkkkkkkn#####k#ccccciiii##iib#####b#nnnikn",
    "nknnknnknnnknn#######b##ccci##cc#cb####b###nnikn",
    "nnnknnkknnkkn###########cb##ccccc##########nnikk",
    "nnnknnkknkkkn#k###########bcbccccc########b#ckck",
    "nnkknnknnkhn##############cc###cc##b######bc##kc",
    "nkiknkckkkck#kb######b######cbcc###bb##########c",
    "kkcnkcckkcck#b#######bb####cccccc###b#######ik#c",
    "ccikcccccccckb######ff#####cccccc###b#k####bibkc",
    "cccccccccccib#######aaaa#facc#######b#c###bbbbb#",
    "ccccccccc#i##########aaa#faa#ajj##a###cc#cb#abbb",
    "cccccccc#k###############a#aaaaaj#a###ccc####ccb",
    "ccccccc#######bb############aaaa#######cccc#bccb",
    "ccccccc#####bbb#########aa###ddd#######cccccc#bc",
    "ccccccc###bbbb###########aaa#####aa#####cccccicb",
    "cccckk##bbbb########bb####aaaaaja#######cccccnk#",
    "ccc#bbbbb######b###bb###########a########ccccick",
    "cckbbb#######bb###b######################ccccicc",
    "kbbbb######bb##bbbb################bb####ccccccc",
    "bbbbb#####bbbbbbc###b###############b###b#cccccc",
    "bbbbb####ccbbb###ccc#c##############bb####cccccc",
    "bbbb#cbbcccbb####ic##c###############cb####ccccc",
    "bbbccccbccc#####cc#cc############ccc###bb##icccc",
    "bbbbbcbbc#########cc##############ccc##bb####ccc",
    "bbbbbbb########iicb################ccc##b######c",
    "#bbbbb#########iicb##bb###########b#cci##b###bbk",
    "bbbb###########iic##bb#b##########bb#ci#######bb",
    "bbb################bbb#############b#cb########b",
    "bb###################bb############bc###########",
    "b###################################cci########b",
    "###################ii###############ccc########b",
    "##################iii################cc#########",
]

# The hand edits, (x, y, key).
TALKING = [(25, 17, '#'), (26, 17, '#')]
CLOSED = [(23, 12, '#'), (27, 12, '#'), (28, 12, 'm')]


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
