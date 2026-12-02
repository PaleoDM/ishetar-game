"""Vicas's portrait by D-205 (not wired): the user's own painting (Archive/Ishetar Web Game/Art Assets/Character Portraits/
Vicas Portrait.png), cut at x 260..547, y 8..391 (3:4, centred on the head, full size: 6 painting pixels per portrait pixel),
then pixelate.py: each 6x6 block to its dominant colour (a thin dark line, such as a mouth, kept), cut to 15 distinct Genesis-grid
colours. Note: his painting shows the most torso, so his face is among the smaller ones. The hand step: the talking frame opens the mouth; the closed frame shuts the eyes.

    python3 -I vicas_d205.py         # prints the three frames' sizes
"""
PALETTE = {
    "#": "#242424",
    "a": "#482424",
    "b": "#484824",
    "c": "#24486C",
    "d": "#484848",
    "e": "#486C48",
    "f": "#6C4848",
    "g": "#6C6C48",
    "h": "#906C48",
    "i": "#6C9048",
    "j": "#B46C48",
    "k": "#D89048",
    "l": "#90B46C"
}

NEUTRAL = [
    "cccccccccccccccccccccccccccccccccccccccccccccccc",
    "cccccccccccccccccccccccccccccccccccccccccccccccc",
    "cccccccccccc#ccccccccc##cccccccccc#ccccccccccccc",
    "ccccccccccc###ccccccc#ll#cccccccc###cccccccccccc",
    "ccccccccccc#ll#cccccc#iiecccccccc#l#cccccccccccc",
    "ccccccccccc#gli#cccc#eiie#cccccc#li#cccccccccccc",
    "ccccccccccc#gliecccc#e#ee#ccccc#ile#cccccccccccc",
    "ccccccccccc#gdbe#c##de#ieg###cc#bbe#cccccccccccc",
    "ccccccccccc#bllib#ggi#li#bggg##elbe#cccccccccccc",
    "ccccccccccc#glliielli##iiillleelli#ccccccccccccc",
    "ccccccc##cc#giedegllii#eeilllebbbe#ccc###ccccccc",
    "ccccccc#l#c#bblbdelll#liblllidbl#e#ccc#l#ccccccc",
    "ccccccc#ll##gdlliilll#li#llligll#ee###l##ccccccc",
    "cccccccc#ll#bgilllllgileelllilllee#blll#cccccccc",
    "cccccccc#eii#gillllllilglllllllle##lii##cccccccc",
    "cccccccccbbi#ggillllllillllllllig#eei###cccccccc",
    "ccccccccc#ee#giiilllllllllllliiigdee##d#cccccccc",
    "ccccccccc##b#gllgglllllllllgiill#bg##bb#cccccccc",
    "ccccccccccbblllllliilllllliillllii##bbb#cccccccc",
    "ccccccccccbbllblllbbeilillbllll#bi##bbi#cccccccc",
    "ccccccccc#b##b#belle#iiglbllii##db#bbee#cccccccc",
    "ccccccccc#gb#####be##bggg#bbb######bbee#cccccccc",
    "ccccccc##lg#eb#k####illlie####k##b#biiii#ccccccc",
    "cccccccc#gg#ib#ff##llllllie#abjdeeg#eeegcccccccc",
    "ccccccccc##elii###blllllllgb##iielg#bb#ccccccccc",
    "cccccccccc#gllli#iglllllllgi#beidlb#bdcccccccccc",
    "ccccccccccc#iii#iiggllllgggiiiiliib##ccccccccccc",
    "ccccccccccc##eeiiiglllllllgiigiged#d#ccccccccccc",
    "cccccccccccc##bgglllllllllliggig#d#b##cccccccccc",
    "cccccccccccc#b#glll#iiiil#llggib#d#b##cccccccccc",
    "cccccccccccc#bde#ll##iii##llg#ibgb#b#i#ccccccccc",
    "cccccccccccc#ede#iilliiiiiiii#iggb#b#ee#cccccccc",
    "cccccccccccc#geb#iilliiiiiiii#bggb#b#b#ccccccccc",
    "cccccccccccc#geb#iilliilliigg#bgib#b##cccccccccc",
    "ccccccccccccc#bb###gbbggbb#g##bbb##b##cccccccccc",
    "ccccccccccccc#bbe############gb##ieb###ccccccccc",
    "ccccccccccccc#b#bbiggiiggiiigd##giebbee#cccccccc",
    "cccccccccc####eb#bbgiiiiiggbb##diigbgeeg####cccc",
    "cccccccc##d##beeb#gliiiiiigb###diib#eeege#####cc",
    "ccccccc##b##ebieb#giggggggg####iie#eeiiig#####cc",
    "cccccc###b#libdee###gggggg####eiie#egiil########",
    "cccc#aa#b#ilie#iid##########dbiii###bbi##dbdd###",
    "ccc#fff#b##li##giedddddddddddiiib#gedbg#bbbddd##",
    "cc##fff#b##eg#i#legbddddddddgiig#beegdgbbbbb###b",
    "##b#fff#b##ebii#llggbdddddddgiie#bbbgd#bgbbb#dbb",
    "ggb#fffhb#bbblidlibbbbdddddiiiib#bbbbgggggbdbgbb",
    "gggdfff#b###llggllibgeeggddiiiib##bbbgggbbbgggbb",
    "gggd#ff##b##e##ggeibgeeggdebb##dd###bgggg#dgggbg",
    "gggd#fhh#g#lllligbd#bieedd###lllll#gggggb#gggggg",
    "gggd#fhh#b#illlllli##eedbllllllll#dggggbdggggggg",
    "gggg#fhh#b##elliillidd#blllliiiii#ggggbdgggggggg",
    "bgggdffh##g#ggggillig#eillliiigg#ggggbbbgggggggg",
    "bgggd#ffh#g#gliiiiiigeeeiilllig#gggggdbggggbgggg",
    "bgggb#ffh#bg#lllllligeelllllli#gggggbdggggggbbgg",
    "bgggb#ffh#dg#illlllib#illllii#gggggbbggggggbdbgg",
    "bgggg##fhh#b#giiiiigbgliiiii#gggggbbgggggggbdbbb",
    "gggggd#ffh#bd#iiiiggbbiiiii#gggggbdggggggggb#bdb",
    "gggggd#ffh#dgb#lligbdbilll#ggggggbgggggggggb#ddb",
    "gggggbd#fhh#bg#lllig#illl#ggggggbgggggggggb##dbb",
    "ggggggd#ffh#bgg#iiig#iii#ggggggbggggggggggb##dbb",
    "ggggggbdffh#dgg##iig#gi#ggggggbbggggggggggb###db",
    "ggggggb#ffhh#bbg#iig#i##gggbbbbggggggggggggd##db",
    "gggggggb#ffh#ddg#bggd##gggggbbggggggggggggggd##d",
    "gggggggb#fffh#bgb#bb##gggggbbgbgbggggggggggbd###",
]

# The hand edits, (x, y, key).
TALKING = [(20, 36, 'a'), (21, 36, 'a'), (22, 36, 'a'), (23, 36, 'a'), (24, 36, 'a'), (19, 36, '#'), (25, 36, '#')]
CLOSED = [(15, 22, 'e'), (15, 23, '#'), (16, 23, '#'), (30, 22, 'e'), (28, 23, '#'), (30, 23, '#')]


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
