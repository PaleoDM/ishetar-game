"""The Erinyes's 24x24 map sprite, pass 1 (D-378): fight 5's boss, a winged devil warrior with a sword and a bow; level
5, boss, tactical, flying; she acts twice a round. She fights beside Chapter 1's Spined Devils, Hellhounds and Imps
(D-377), so she is drawn as a step above them: the full 24 rows, the widest span on the field, and the only one in
armour, with gold trim. The silhouette is the wings and the weapons: great feathered wings spread in a V behind her
(dark grey-violet, apart from the spined devil's maroon bat wings and the imp's white ones), a steel sword raised in
her right hand, a gilded bow held upright in her left. A devil's face (the devils' red skin and yellow eyes), black
hair to her shoulders under a gold circlet, swept-back horns, black iron armour trimmed in gold. She flies: she hovers over a small
detached shadow, and each B frame rides 1 px higher with the wings beating down.

    python3 -I mon_erinyes.py            # writes out/mon-erinyes-map.png (SF2 order)
    python3 -I mon_erinyes.py down_a     # ASCII of one frame
    python3 -I mon_erinyes.py --sheet    # the review sheet in .snaps/art/map/
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
import mon_skeleton_soldier as SS  # noqa: E402
from mon_kit import ORDER, rows, stack, sym  # noqa: E402

# 16 keys, ink included: a devil's red skin and the devils' yellow eyes (ch1_spined_devil.py, ch1_imp.py), black hair
# and horns, grey-violet feathers, black iron, gold, steel.
PAL = {
    "#": 0x000000,
    "S": 0xF08870,  # skin, lit
    "s": 0xC8483C,  # skin
    "k": 0x701C24,  # skin, shade; the lips
    "h": 0x281C2C,  # hair and horns; the armour's shade
    "H": 0x5C4860,  # hair and horns, lit
    "w": 0x6C6488,  # feathers
    "W": 0xACA4C8,  # feathers, lit: the wings' leading edges
    "v": 0x403858,  # feathers, shade; the feathers' splits
    "a": 0x3C3C48,  # black iron
    "A": 0x6C6C80,  # black iron, lit
    "G": 0xF0C850,  # gold, lit
    "g": 0xA87828,  # gold
    "X": 0xF0F4FC,  # steel, lit: the blade
    "x": 0x98A0B4,  # steel; the bowstring
    "Y": 0xF8E040,  # the eyes (the devils' yellow)
}
SHADOW = {21: (8, 16), 22: (7, 17), 23: (9, 15)}  # small and detached: she flies
MATS = [("s", "S", "k"), ("w", "W", "v"), ("a", "A", "h")]


def frame(*layers):
    return K.light(stack(*layers), MATS)


# ================================================================ front
# The wings are feathered bands, as SF2's harpy queen draws hers at this size: a lit leading edge over a shaded fringe
# of feathers, with open ground between them and her head. A: raised in a V from her shoulders; B: the downbeat,
# swept out lower and flatter.
WINGS_D = sym(0,
    ".WWw.........",
    ".WWww........",
    ".vWWww.......",
    ".vvWWww......",
    "..vvWWww.....",
    "..vvvWWww....",
    "...vvvWWww...",
    "....vvvWWw...",
    ".....vvvWw...",
    "......v.v....")
WINGS_D_B = sym(2,
    "WWw..........",
    ".WWWw........",
    ".vWWWww......",
    "..vvWWWww....",
    "...vvvvWWww..",
    ".....vvvvWw..",
    ".......v.v...")
# her: horns swept back over black hair, a devil's face, gold pauldrons, a black iron cuirass with a gold belt,
# armoured tassets, legs hanging with the toes pointed (she flies)
BODY_D = sym(0,
    "........H....",
    ".........H...",
    ".........hHHh",
    "........hgGGG",
    "........HhSSS",
    "........HhYsS",
    "........hhSsk",
    "........hH.ss",
    ".......hhgGaa",
    "......hhgGGaA",
    ".......h..aaa",
    "..........aaA",
    "..........aaa",
    ".........gGGG",
    ".........aaaa",
    "........aAaAa",
    "........a.a.a",
    ".........aa..",
    ".........aa..",
    "..........a..")
# the sword held upright in her right hand (screen left), below the wing: a gold guard, her arm down from the shoulder
SWORD_D = rows(3,
    "...X....................",
    "...Xx...................",
    "...Xx...................",
    "...Xx...................",
    "...Xx...................",
    "...Xx...................",
    "...Xx...................",
    "...Xx..ss...............",
    "...Xx..s................",
    "..gGGg.s................",
    "...SSss.................",
    "...ss...................")
# the bow held upright in her left hand (screen right), below the other wing: a gilded stave bowed outward, the
# string taut, her fist on the grip
BOW_D = rows(7,
    "...................g....",
    "...................xg...",
    "...................x.G..",
    "................ss.x.G..",
    ".................s.x.G..",
    ".................s.x.G..",
    ".................ssSSG..",
    "...................SSG..",
    "...................x.G..",
    "...................x.G..",
    "...................x.G..",
    "...................xg...",
    "...................g....")

# ================================================================ profile, facing right
# both wings raised behind her (the far one higher and further back), her hair streaming back, the sword upright in
# her near hand before her, the bow in her far hand at her back
FAR_WING_R = rows(2,
    ".Ww.....................",
    ".vWw....................",
    "..vWw...................",
    "...vWw..................",
    "....vWw.................",
    ".....vWw................",
    "......vWw...............")
NEAR_WING_R = rows(0,
    "....WWw.................",
    "....WWww................",
    "....vWWww...............",
    "....vvWWww..............",
    ".....vvWWww.............",
    "......vvWWww............",
    ".......vvWWww...........",
    "........vvWWw...........",
    ".........v.v............")
FAR_WING_R_B = rows(1,
    "Ww......................",
    ".WWw....................",
    ".vWWw...................",
    "..vvWWw.................",
    "....vvWw................")
NEAR_WING_R_B = rows(4,
    "WWw.....................",
    ".WWWww..................",
    ".vWWWWww................",
    "..vvvWWWww..............",
    "....vvvWWww.............",
    "......v.v.v.............")
BODY_R = rows(0,
    "...........H............",
    "............H...........",
    "...........hHHHh........",
    "..........hHhhgGG.......",
    ".........hHhhhSSS.......",
    ".........hhhhSsYS.......",
    "........hHhhhSsSk.......",
    "........hhhh.sss........",
    ".......hhhh.gGa.........",
    ".......hhh.gGGaA........",
    "...........aaaaA........",
    "...........aaaaa........",
    "...........aaaa.........",
    "..........gGGGg.........",
    "..........aaaaa.........",
    ".........aAaAaa.........",
    ".........a.a.aa.........",
    "...........aa...........",
    "...........aa...........",
    "............a...........")
SWORD_R = rows(2,
    ".................X......",
    ".................Xx.....",
    ".................Xx.....",
    ".................Xx.....",
    ".................Xx.....",
    ".................Xx.....",
    ".................Xx.....",
    ".................Xx.....",
    "..............ssXx......",
    "...............sgGGg....",
    "...............ssSS.....",
    ".................ss.....")
BOW_R = rows(9,
    ".........g..............",
    "........gx..............",
    ".......G.x..............",
    ".......G.x..............",
    ".......G.x..............",
    ".......G.x..............",
    ".......G.x..............",
    ".......G.x..............",
    "........gx..............",
    ".........g..............")

# ================================================================ behind
# her hair down her back, the horns, the wings' backs; the sword now on the screen's right, the bow on its left
BODY_U = sym(0,
    "........H....",
    ".........H...",
    ".........hHHh",
    "........hgggg",
    "........hhhhh",
    "........hhhHh",
    "........hhhhh",
    "........hhhhh",
    ".......hhgGhh",
    "......hhgGGhh",
    ".......h..ahh",
    "..........aah",
    "..........aaa",
    ".........gGGG",
    ".........aaaa",
    "........aAaAa",
    "........a.a.a",
    ".........aa..",
    ".........aa..",
    "..........a..")


def build_frames():
    up = lambda l: G.shift(l, 0, -1)  # noqa: E731  (the B frames ride 1 px higher)
    out = {}
    out["down_a"] = frame(WINGS_D, BODY_D, SWORD_D, BOW_D)
    out["down_b"] = frame(up(WINGS_D_B), up(BODY_D), up(SWORD_D), up(BOW_D))
    out["right_a"] = frame(FAR_WING_R, NEAR_WING_R, BOW_R, BODY_R, SWORD_R)
    out["right_b"] = frame(up(FAR_WING_R_B), up(NEAR_WING_R_B), up(BOW_R), up(BODY_R), up(SWORD_R))
    out["up_a"] = frame(BODY_U, WINGS_D, G.mirror(SWORD_D), G.mirror(BOW_D))
    out["up_b"] = frame(up(BODY_U), up(WINGS_D_B), up(G.mirror(SWORD_D)), up(G.mirror(BOW_D)))
    return out


FRAMES = build_frames()


def build():
    return K.finish(FRAMES, SHADOW)


NAME = "Erinyes"
NOTE = [
    "Fight 5's boss (D-378): a winged devil warrior with a sword and a bow; level 5, boss, tactical, flying, two turns a round. Beside Chapter 1's",
    "Spined Devils, Hellhounds and Imps (D-377) she is a step above: the full 24 rows, the widest span, the only one armoured, gold-trimmed. The silhouette",
    "is the wings and the weapons: grey-violet feathered wings in a V, a steel sword raised, a gilded bow upright. She hovers; B rides 1 px higher, wings down.",
]
SOURCES = [
    "D-378: the Erinyes, fight 5's boss, 1 of her: a winged devil warrior with a sword and a bow;",
    "  level 5, boss profile, tactical, flying, the boss flag; Sword Slash, Bow Shot and Hold;",
    "  acts twice a round. D-377: beside 6 Spined Devils, 3 Hellhounds and 3 Imps (Chapter 1's).",
    "The coordinator: no old draft; her silhouette is the wings and the weapons; beside the",
    "  existing devils' map sprites on her sheet, reading as a step above them as the boss.",
    "Mine: the feathered wings (the spined devil's are bat wings), the armour and gold, the horns,",
    "  the gold circlet (the boss's mark at 1x).",
    "Size study: SF2's harpy queen (how wings read at this size: bands with open ground between).",
]


def devils_strip(e):
    """Her beside the Chapter 1 devils she fights with (D-377), each down A and right A, for the step up."""
    import ch1_spined_devil as SD
    import ch1_hell_hound as HH
    import ch1_imp as IM
    from present import strip_of
    ims = []
    for fr, pal in ((SD.build(), SD.PAL), (HH.build(), HH.PAL), (IM.build(), IM.PAL), (e, PAL)):
        ims += [G.to_image(fr[k], pal) for k in ("down_a", "right_a")]
    return strip_of(ims)


def fight5_cast(e):
    """Fight 5 on Kareth's map at his release (D-339, D-377): the party round the pike (not drawn), and the devils
    coming in round the bottom third's edges, with the Erinyes among them."""
    import ch1_spined_devil as SD
    import ch1_hell_hound as HH
    import ch1_imp as IM
    sd, hh, im = SD.build(), HH.build(), IM.build()
    return [(e, PAL, "down_a", 9, 9), (sd, SD.PAL, "down_a", 6, 9), (sd, SD.PAL, "down_b", 12, 9), (hh, HH.PAL, "down_a", 8, 11),
            (hh, HH.PAL, "left_a", 13, 11), (im, IM.PAL, "down_a", 5, 11), (im, IM.PAL, "right_b", 11, 12),
            (sd, SD.PAL, "right_a", 7, 13), (e, PAL, "left_b", 14, 8)]


def sheet():
    e = build()
    return SS.review_sheet("erinyes", NAME, NOTE, e, PAL, "harpy-queen", SOURCES, [
        ("Fight 5 on Kareth's map (its approved draft tiles): the Erinyes (two frames) with Spined Devils, Hellhounds and Imps, 3x and 1x",
         SS.crowd("kareth", (4, 5, 15, 14), fight5_cast(e)))],
        extra=[("Beside the Chapter 1 devils she fights with: spined devil, hellhound, imp, Erinyes (down A, right A), 4x and 1x",
                devils_strip(e))])


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("erinyes", build, PAL)
