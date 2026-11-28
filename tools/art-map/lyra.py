"""Lyra's 24x24 map sprite, pass 1, drawn as keyed grids (the SF2 grammar: planning/design/map-sprite-grammar.md).

    python3 -I lyra.py            # writes out/lyra-map.png (SF2 order strip) + previews, prints ASCII
    python3 -I lyra.py down_a     # ASCII of one frame

Frame order follows the SF2 sheets: up A, up B, right A, right B, left A, left B, down A, down B.
Left = the right frames mirrored, as SF2 does.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402

OUT = os.path.join(HERE, "out")

# 11 colours, ink included. Shared across materials the way SF2's map palette is:
# 'o' is the skin shade and the copper hair's light; 'd' is the surcoat's shade and the mail's light;
# 'L' is the gold's shadow, the belt, the boots and the haft; 'h' is the hair's dark and the boot sole.
PAL = {
    "#": 0x000000,  # ink: outline, inner lines, eyes, drop shadow
    "W": 0xF8F8F8,  # white surcoat, catchlights
    "d": 0xA0A0B0,  # surcoat shade, mail light
    "D": 0x585868,  # mail
    "s": 0xF8D0A8,  # skin light
    "o": 0xF08848,  # skin shade, copper light
    "H": 0xC04018,  # copper hair
    "h": 0x701808,  # copper dark, boot soles
    "Y": 0xF8E068,  # gold light
    "z": 0xC89028,  # gold
    "L": 0x804818,  # gold shadow, belt, boots, haft
}


def R(*segs):
    """One row from (x, "keys") segments."""
    row = ["."] * G.N
    for x, s in segs:
        for i, ch in enumerate(s):
            row[x + i] = ch
    return "".join(row)


SHADOW = {21: (4, 18), 22: (4, 18), 23: (5, 17)}  # centred on column 11


def finish(rows):
    return G.shadow(G.outline(rows), SHADOW)


# ---------------------------------------------------------------- down A (base: Karna r0 f6, moved to centre column 11)
DOWN_A = [
    R(),                                                        # 0
    R((9, "oooHH"), (20, "Y")),                                 # 1
    R((8, "ooHHoHh"), (19, "YYz")),                             # 2
    R((8, "oHHhoHh"), (18, "YYWzz")),                           # 3
    R((7, "oHoH#HoHh"), (19, "zzL")),                           # 4
    R((4, "s"), (7, "H#HH#HH#h"), (18, "s"), (20, "z")),        # 5
    R((4, "so"), (7, "oH##s##Hh"), (17, "os"), (20, "L")),      # 6
    R((6, "oH#o#s#o#Hh"), (20, "L")),                           # 7
    R((6, "Hh#s#s#s#hh"), (20, "L")),                           # 8
    R((6, "hoH#oso#Hoh"), (20, "L")),                           # 9
    R((5, "YY#h#####h#Yz"), (20, "L")),                         # 10
    R((4, "YYzL#zYYzL#zzLL"), (20, "L")),                       # 11
    R((5, "dD#WWWzWWd#dD"), (20, "L")),                         # 12
    R((5, "dD#WWzYzWd#dD"), (20, "L")),                         # 13
    R((5, "dD#WWWzWdd#dDD"), (20, "L")),                        # 14
    R((5, "so#LLLzLLh###"), (19, "ss")),                        # 15
    R((5, "o#WWdWWWdd#"), (19, "oL")),                          # 16
    R((7, "WWdWWdWd"), (20, "L")),                              # 17
    R((7, "Wd#d#Wdd"), (20, "L")),                              # 18
    R((8, "DdD#DdD"), (20, "L")),                               # 19
    R((7, "LzzL#LzL"), (20, "L")),                              # 20
    R((7, "LzzL#LLL"), (20, "L")),                              # 21
    R((6, "hLLLh")),                                            # 22
    R(),                                                        # 23
]

# ---------------------------------------------------------------- down B (base: Karna r0 f7): 1 px lower, legs swapped
DOWN_B = G.paste(G.shift(G.norm(DOWN_A[:19] + [R()] * 5), 0, 1), [
    R((8, "DdD#DdD")),
    R((8, "LzL#LzzL"), (20, "L")),
    R((8, "LLL#LzzL"), (20, "L")),
    R((12, "hLLLh")),
], 0, 19)

# ---------------------------------------------------------------- up B (base: Karna r0 f1): the back, high frame
UP_B = [
    R(),                                                        # 0
    R((3, "Y"), (10, "oooHH")),                                 # 1
    R((2, "YYz"), (9, "ooHoHHh")),                              # 2
    R((1, "YYWzz"), (8, "oHoHHoHHh")),                          # 3
    R((2, "zzL"), (8, "HoHH#HHoh")),                            # 4
    R((3, "z"), (5, "s"), (8, "oHH#HoH#h"), (19, "s")),         # 5
    R((3, "L"), (5, "so"), (8, "HoH#HHo#h"), (18, "os")),       # 6
    R((3, "L"), (7, "oHH#HHH#Hoh")),                            # 7
    R((3, "L"), (7, "HoH#HoH#Hhh")),                            # 8
    R((3, "L"), (7, "hHh#hHh#hHh")),                            # 9
    R((3, "L"), (5, "YY#hhH#Hh#hh#Yz")),                        # 10
    R((3, "L"), (5, "YzL#WWWWWdd#zLL")),                        # 11
    R((3, "L"), (6, "dD#WWWWWdd#dD")),                          # 12
    R((3, "L"), (6, "dD#WWWWddd#dD")),                          # 13
    R((3, "L"), (5, "dD##WWWWddd#dD")),                         # 14
    R((2, "sso#"), (8, "#LLLLLLh#so")),                         # 15
    R((3, "o"), (8, "WWdWWWddd#o")),                            # 16
    R((3, "L"), (8, "WWdWWdWdd")),                              # 17
    R((3, "L"), (8, "WdWW#Wdd")),                               # 18
    R((3, "L"), (9, "DdD#DdD")),                                # 19
    R((3, "L"), (9, "LzL#LzL")),                                # 20
    R((3, "L"), (9, "LLL#LLL")),                                # 21
    R(),                                                        # 22
    R(),                                                        # 23
]
# up A (base: Karna r0 f0): 1 px lower, the viewer's-left foot steps down
UP_A = G.paste(G.shift(G.norm(UP_B[:19] + [R()] * 5), 0, 1), [
    R((3, "L"), (8, "LzzL#LzL")),
    R((3, "L"), (8, "LzzL#LLL")),
    R((7, "hLLLh")),
], 0, 20)

# ---------------------------------------------------------------- right B (base: Karna r0 f3): the passing frame, high
RIGHT_B = G.parse("""
00 ........................
01 ..........oooHH....Y....
02 .........ooHHoHH..YYz...
03 ........oHHoHHHh.YYWzz..
04 .....s..HoHH#HoH..zzL...
05 ......ss#HH#HH#HH..z....
06 ........oHHh#s#ss..L....
07 ........HoH#os#ss..L....
08 ........hHH#ss#o#..L....
09 ........hoHh#oo#...L....
10 .........hh#YY##...L....
11 ........W#YYzzL#Wz.L....
12 ........W#zzLLL#zd.L....
13 ........WW#dD#WWd#Dsso..
14 ........WW#dD#WWd#..o...
15 ........LL#dD#LLh#..L...
16 ........dWW#so#Wd...L...
17 ........WdWW#o#dd...L...
18 ........WWdWWWddd...L...
19 ........#DdD##......L...
20 .........LzzL.......L...
21 .........LzzLL......L...
22 .........hLLLLh.....L...
23 ........................
""")
# right A (base: Karna r0 f2): the stride, 1 px lower, the near leg forward
RIGHT_A = G.paste(G.shift(G.norm(RIGHT_B[:19] + [R()] * 5), 0, 1), [
    R((7, "#DdD#"), (12, "DdD"), (20, "L")),
    R((6, "LzL#"), (13, "LzzL"), (20, "L")),
    R((5, "hLL"), (13, "LzzLL"), (20, "L")),
    R((13, "hLLLLh")),
], 0, 19)

FRAMES = {
    "up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B,
    "down_a": DOWN_A, "down_b": DOWN_B,
}
ORDER = ["up_a", "up_b", "right_a", "right_b", "left_a", "left_b", "down_a", "down_b"]


def build():
    out = {k: finish(G.norm(v)) for k, v in FRAMES.items()}
    out["left_a"] = G.mirror(out["right_a"])
    out["left_b"] = G.mirror(out["right_b"])
    return {k: out[k] for k in ORDER}


if __name__ == "__main__":
    fr = build()
    if len(sys.argv) > 1:
        for k in sys.argv[1:]:
            print(G.ascii(fr[k], k))
        sys.exit()
    os.makedirs(OUT, exist_ok=True)
    strip = G.strip([fr[k] for k in ORDER], PAL)
    strip.save(os.path.join(OUT, "lyra-map.png"))
    G.preview(strip, 8).save(os.path.join(OUT, "lyra-map@8x.png"))
    print("wrote", os.path.join(OUT, "lyra-map.png"), "(SF2 order: " + ", ".join(ORDER) + ")")
