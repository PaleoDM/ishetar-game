"""The skeleton soldier's 24x24 map sprite, pass 1 (D-364): one of Kareth Varn's oath-bound soldiers, risen dead and
still holding the line, the melee core of all four Red Vale fights. An original design drawn to the Chapter 2-5
monsters' way (README.md): no SF2 base, mon_kit.py, texture before the B frames, then the light pass.

Built in layers so the skeleton archer (mon_skeleton_archer.py) is a variant on the same body:
    BODY_*   the bones: skull, ribs, pelvis, legs (no arms: they belong to the pose)
    GEAR_*   the soldier's dented half-helm and rusted mail, laid over the bones as one layer
    the arms and what they carry, each outlined on its own (sword, shield)
A heavy, plodding walk (the "armored" move type): each B frame sinks 1 px onto a bent or striding leg.

    python3 -I mon_skeleton_soldier.py            # writes out/mon-skeleton-soldier-map.png (SF2 order)
    python3 -I mon_skeleton_soldier.py down_a     # ASCII of one frame
    python3 -I mon_skeleton_soldier.py --sheet    # the review sheet in .snaps/art/map/
"""
import contextlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import mon_kit as K  # noqa: E402
from mon_kit import E, ORDER, rows, stack, touch  # noqa: E402

# 11 colours, ink included. Bone in three tones; the iron and rust of the Braided Spear's field swords and shields
# (redvale_spear.py), so the dead match the battlefield they rose from; one ember for the eyes.
PAL = {
    "#": 0x000000,
    "W": 0xF0EAD8,  # bone, lit (the highlight)
    "B": 0xC8BC9C,  # bone
    "c": 0xC8BC9C,  # bone, shaded by hand (the skull, which the light pass leaves alone)
    "b": 0x8A7C60,  # bone shade
    "M": 0xB8C0C4,  # iron, lit
    "m": 0x7C848C,  # iron
    "n": 0x464C58,  # iron, dark
    "O": 0xD07848,  # rust, lit (the shield's wood)
    "R": 0xA84E2C,  # rust
    "r": 0x5E2616,  # rust, dark
    "E": 0xF87830,  # ember eyes
}
SHADOW = {21: (6, 18), 22: (5, 19), 23: (7, 17)}
MATS = [("B", "W", "b"), ("m", "M", "n"), ("R", "O", "r")]


def mail(g, y0=10):
    """Rusted mail from row y0 down: the iron's interior pixels on a checker take the dark, so it reads as rings,
    then rust breaks through in dabs."""
    src = G.norm(g)
    out = [list(r) for r in src]
    for y in range(max(1, y0), 23):
        for x in range(1, 23):
            if src[y][x] == "m" and (x + y) % 2 and all(src[y + b][x + a] not in ".#" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = "n"
    g = ["".join(r) for r in out]
    g = K.mottle(g, "m", "R", 0.30, seed=3, where=lambda x, y: y >= y0)
    return K.mottle(g, "n", "r", 0.20, seed=5, where=lambda x, y: y >= y0)


def over(*layers):
    """Layers merged with no ink between them (the gear lies on the bones), to be outlined as one."""
    out = [E] * 24
    for l in layers:
        out = G.paste(out, G.norm(l))
    return out


def frame(*layers, edits=None):
    g = K.light(stack(*layers), MATS)
    return touch(g, edits) if edits else g


# ================================================================ the bones
# down: the skull's sockets with ember pupils, a nose hole, a grin of teeth; ribs either side of the spine; legs of
# bare bone with knees and feet
BODY_D = rows(2,
    "..........ccccc.........",
    ".........ccccccc........",
    "........Wcccccccb.......",
    "........Wcccccccb.......",
    "........c##cWc##b.......",
    "........c#EcccE#b.......",
    "........ccbc#cbcb.......",
    ".........bW#W#Wb........",
    "..........Wcccb.........",
    "............B...........",
    ".......BBBBBBBBBBB......",
    ".........BBBBBBB........",
    ".........###B###........",
    ".........BBBBBBB........",
    "..........##B##.........",
    ".........BBBBBBB........",
    ".........BB...BB........",
    ".........BB...BB........",
    ".........BB...BB........",
    "........BBB...BBB.......")
BODY_D_LEGS_B = [  # the plod's low point: knees bent out under the weight, rows 19-21
    "........BB.....BB.......",
    ".........BB...BB........",
    "........BBB...BBB.......",
]

# profile, facing right: one socket at the front, the nose notch, the jaw jutting
BODY_R = rows(2,
    ".........ccccc..........",
    "........ccccccc.........",
    "........Wccccccb........",
    "........Wccccccc........",
    "........Wcccc##c........",
    "........ccccb#Ec........",
    ".........cccccc#........",
    "..........ccbW#W........",
    "...........Wccb.........",
    "..........B.............",
    ".........BBBBB..........",
    ".........BBBBBB.........",
    ".........B#####.........",
    ".........BBBBB..........",
    ".........B###...........",
    ".........BBBBB..........",
    "..........BBB...........",
    "..........BBB...........",
    "..........BB............",
    "..........BBBB..........")
BODY_R_LEGS_B = [  # the stride, rows 19-21: far leg back, near leg forward
    ".........BB.BB..........",
    "........BB...BB.........",
    ".......BBB...BBB........",
]

# behind: the back of the skull, the spine down the ribs
BODY_U = rows(2,
    "..........ccccc.........",
    ".........ccccccc........",
    "........Wcccccccb.......",
    "........Wcccccccb.......",
    "........Wccccccbb.......",
    "........cccccccbb.......",
    ".........ccbcbcb........",
    "..........Wbbbb.........",
    "..........B...B.........",
    "............B...........",
    ".......BBBBBBBBBBB......",
    ".........BBBBBBB........",
    ".........###B###........",
    ".........BBBBBBB........",
    "..........##B##.........",
    ".........BBBBBBB........",
    ".........BB...BB........",
    ".........BB...BB........",
    ".........BB...BB........",
    "........BBB...BBB.......")

# ================================================================ the soldier's gear
# a dented half-helm (the dent on its crown, left of centre) and a mail shirt to the thigh, belted, its hem in tatters
GEAR_D = over(
    rows(1,
        "..........mmmmm.........",
        "........mmnmmmmmm.......",
        ".......mmmmmmmmmmm......",
        "......nnnnnnnnnnnnn....."),
    rows(11,
        "........mmmmmmmmm.......",
        ".......mmmmmmmmmmm......",
        ".......mmmmmmmmmmm......",
        "........mmmmmmmmm.......",
        "........rrrrMrrrr.......",
        "........mmmmmmmmm.......",
        "........m.m.mmm.m......."))
GEAR_D = touch(GEAR_D, {(9, 1): ".", (9, 2): "n"})

GEAR_R = over(
    rows(1,
        ".........mmmm...........",
        "........mmmmmmm.........",
        ".......mmmmmmmmm........",
        "......nnnnnnnnnnn......."),
    rows(11,
        ".........mmmm...........",
        "........mmmmmmm.........",
        "........mmmmmmm.........",
        "........mmmmmmm.........",
        "........rrrrrrr.........",
        "........mmmmmmm.........",
        "........m.mmm.m........."))
GEAR_R = touch(GEAR_R, {(10, 1): ".", (10, 2): "n"})

GEAR_U = over(
    rows(1,
        "..........mmmmm.........",
        "........mmmmmmmnm.......",
        ".......mmmmmmmmmmm......",
        "......nnnnnnnnnnnnn....."),
    rows(11,
        "........mmmmmmmmm.......",
        ".......mmmmmmmmmmm......",
        ".......mmmmmmmmmmm......",
        "........mmmmmmmmm.......",
        "........rrrrrrrrr.......",
        "........mmmmmmmmm.......",
        "........m.mmm.m.m......."))
GEAR_U = touch(GEAR_U, {(15, 1): ".", (15, 2): "n"})

# ================================================================ sword and shield
# down: the sword upright in the right hand (screen left), the battered round shield on the left arm
SWORD_D = rows(1,
    "....M...................",
    "....Mm..................",
    "....Mm..................",
    "....Mm..................",
    "....Mm..................",
    "....Mm..................",
    "....Mm..................",
    "....Mm..................",
    "....Mm..................",
    "....Mm..................",
    "....Mm..................",
    "..nnnnnn................",
    "...BBBB.................",
    "...BBBBB................",
    "....rr..................")
SHIELD_D = rows(11,
    "................mmmmm...",
    "...............mRRRRRm..",
    "...............mRRrRRm..",
    "...............mRRnRRm..",
    "...............mRnMnRm..",
    "...............mRRnRRm..",
    "...............mRRrRRm..",
    "................mmmmm...")
SHIELD_D = touch(SHIELD_D, {(21, 13): ".", (20, 11): ".", (16, 17): "r", (17, 16): "r"})

# profile: the shield on the near arm across the chest, the sword upright in the far hand beyond it
SWORD_R = rows(1,
    "...................M....",
    "...................Mm...",
    "...................Mm...",
    "...................Mm...",
    "...................Mm...",
    "...................Mm...",
    "...................Mm...",
    "...................Mm...",
    "...................Mm...",
    "...................Mm...",
    ".................nnnnnn.",
    "..................BBBB..",
    "..................BBBB..",
    "...................rr...")
SHIELD_R = rows(11,
    ".............mmmm.......",
    "............mRRRRm......",
    "............mRRrRmn.....",
    "............mRnMRmn.....",
    "............mRRnRmn.....",
    "............mRRrRmn.....",
    "............mRRRRm......",
    ".............mmmm.......")
SHIELD_R = touch(SHIELD_R, {(12, 14): ".", (13, 16): "r"})

# behind: the sword upright in the right hand (screen right), the shield's back on the left arm (screen left): its
# planks, the iron rim and the strap, the bone forearm through it
SWORD_U = G.mirror(SWORD_D)
SHIELD_U = rows(11,
    "...mmmmm................",
    "..mRrRrRm...............",
    "..mRrRrRm...............",
    "..mBBBBBBB..............",
    "..mRrRrRm...............",
    "..mRrRrRm...............",
    "..mRrRrRm...............",
    "...mmmmm................")
SHIELD_U = touch(SHIELD_U, {(2, 12): ".", (8, 16): "."})


# ================================================================ frames
def soldier_layers(body_d=BODY_D, body_r=BODY_R, body_u=BODY_U):
    return {
        "down": over(body_d, GEAR_D),
        "right": over(body_r, GEAR_R),
        "up": over(body_u, GEAR_U),
    }


def textured(layers):
    return {k: mail(v) for k, v in layers.items()}


L = textured(soldier_layers())

DOWN_A = frame(L["down"], SWORD_D, SHIELD_D)
DOWN_B = frame(K.legs(L["down"], 18, BODY_D_LEGS_B, 1), G.shift(SWORD_D, 0, 1), G.shift(SHIELD_D, 0, 1))
RIGHT_A = frame(SWORD_R, L["right"], SHIELD_R)
RIGHT_B = frame(G.shift(SWORD_R, 0, 1), K.legs(L["right"], 18, BODY_R_LEGS_B, 1), G.shift(SHIELD_R, 0, 1))
UP_A = frame(SHIELD_U, L["up"], SWORD_U)
UP_B = frame(G.shift(SHIELD_U, 0, 1), K.legs(L["up"], 18, [BODY_D_LEGS_B[0], BODY_D_LEGS_B[1], "........BBB...BBB......."], 1),
             G.shift(SWORD_U, 0, 1))

FRAMES = {"up_a": UP_A, "up_b": UP_B, "right_a": RIGHT_A, "right_b": RIGHT_B, "down_a": DOWN_A, "down_b": DOWN_B}


def build():
    return K.finish(FRAMES, SHADOW)


# ================================================================ the review sheet (shared by the Red Vale undead)
GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
TILES = os.path.join(os.path.dirname(HERE), "art-tiles")
SNAPS = os.path.join(GAME, ".snaps", "art", "map")
_MAPS = {}


def battle_map(which):
    """A Red Vale battle map's draft render at 1x, read from its own script in art-tiles (imported only):
    "spear" is the approved Braided Spear, "pool" the Helm-Faced Pool, "kareth" Kareth's map with his pike."""
    if which not in _MAPS:
        sys.path.insert(0, TILES)
        if which == "spear":
            import redvale_spear as m
        elif which == "kareth":
            import redvale_kareth as m
            _MAPS[which] = m.render_map(m.kit_all()[0], m.sprite_image(m.pike_sprite(0)))
            return _MAPS[which]
        else:
            import redvale_pools as m
        _MAPS[which] = m.render_map(m.kit_all()[0])
    return _MAPS[which]


def crowd(which, box, cast):
    """A crop of a battle map (box in squares: x0, y0, x1, y1, inclusive) with sprites standing on squares.
    cast: [(frames, pal, frame key, x, y)] with x, y in the map's squares."""
    x0, y0, x1, y1 = box
    im = battle_map(which).crop((x0 * 24, y0 * 24, (x1 + 1) * 24, (y1 + 1) * 24)).convert("RGBA")
    for fr, pal, k, x, y in sorted(cast, key=lambda c: c[4]):
        im.alpha_composite(G.to_image(fr[k], pal), ((x - x0) * 24, (y - y0) * 24))
    return im


def review_sheet(mon, name, note, fr, pal, study, sources, crowds, pass_n=1, extra=None):
    """The review sheet: 8x, 4x and 1x, an SF2 enemy's map frames for size only, crowd shots on the battle maps
    (each at 3x and 1x), the design lines and the measure.py table. crowds: [(caption, image)]."""
    from PIL import Image, ImageDraw
    import measure as M
    from present import BG, DIM, F, FM, FS, INK, LABELS, mono, strip_of
    from present_mon import enemy_frames
    frames = [G.to_image(fr[k], pal) for k in ORDER]
    hs = strip_of(frames)
    tmp = os.path.join(K.OUT, "mon-%s-map.png" % mon)
    os.makedirs(K.OUT, exist_ok=True)
    hs.save(tmp)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        M.report([tmp])
    table = buf.getvalue().rstrip().split("\n")[2:]
    study_im = strip_of(enemy_frames(study)[:6])  # the sprites, not the sheet's labels

    W = 1660
    sheet = Image.new("RGBA", (W, 6000), BG)
    d = ImageDraw.Draw(sheet)
    x0 = 32
    d.text((x0, 14), "%s map sprite, pass %d (24x24, SF2 order). An original design: no SF2 base" % (name, pass_n), fill=INK, font=F)
    for i, line in enumerate(note):
        d.text((x0, 40 + i * 16), line, fill=DIM, font=FS)
    y = 44 + len(note) * 16
    d.text((x0, y), "8x", fill=INK, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(hs, 8), (x0, y))
    for i, lab in enumerate(LABELS):
        d.text((x0 + i * 192 + 4, y + 194), lab, fill=DIM, font=FM)
    y += 192 + 22
    d.text((x0, y), "4x and 1x", fill=INK, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(hs, 4, grid=False), (x0, y))
    sheet.alpha_composite(G.preview(hs, 1, grid=False), (x0 + 768 + 24, y + 36))
    y += 96 + 16
    d.text((x0, y), "Size only (SEGA, not a base, not shipped): SF2's %s, its map-size frames at 4x and 1x" % study, fill=DIM, font=FS)
    y += 18
    sheet.alpha_composite(G.preview(study_im, 4, grid=False), (x0, y))
    sheet.alpha_composite(G.preview(study_im, 1, grid=False), (x0 + study_im.width * 4 + 24, y + 36))
    y += 96 + 20
    for caption, im in (extra or []):  # other strips at 4x and 1x (a pass before, or the fight's other sprites)
        d.text((x0, y), caption, fill=INK, font=FS)
        y += 18
        sheet.alpha_composite(G.preview(im, 4, grid=False), (x0, y))
        sheet.alpha_composite(G.preview(im, 1, grid=False), (x0 + im.width * 4 + 24, y + 36))
        y += im.height * 4 + 20
    for caption, im in crowds:
        d.text((x0, y), caption, fill=INK, font=FS)
        y += 18
        sheet.alpha_composite(im.resize((im.width * 3, im.height * 3), Image.NEAREST), (x0, y))
        sheet.alpha_composite(im, (x0 + im.width * 3 + 24, y))
        d.text((x0 + im.width * 3 + 24, y + im.height + 6), "1x", fill=DIM, font=FM)
        y += im.height * 3 + 20
    mf = mono()
    d.text((x0, y), "Design sources", fill=INK, font=FS)
    for i, line in enumerate(sources):
        d.text((x0, y + 22 + i * 15), line, fill=INK, font=mf)
    y += 22 + len(sources) * 15 + 20
    d.text((x0, y), "measure.py (a check, not a score; the ranges are SF2's heroes)", fill=INK, font=FS)
    for i, line in enumerate(table):
        d.text((x0, y + 20 + i * 15), line, fill=INK, font=mf)
    y += 20 + len(table) * 15 + 20
    sheet = sheet.crop((0, 0, W, y))
    os.makedirs(SNAPS, exist_ok=True)
    out = os.path.join(SNAPS, "mon-%s-pass%d.png" % (mon, pass_n))
    sheet.save(out)
    print("wrote", out, sheet.size)
    return out


NAME = "Skeleton soldier"
NOTE = [
    "One of Kareth Varn's oath-bound soldiers, risen dead and still holding the line (D-326, D-364): a skeleton in rusted mail and a dented",
    "half-helm, a sword upright in its right hand and a battered round shield on its left arm. Heavy and slow (armored): each B frame sinks",
    "1 px onto bent knees (front, back) or a stride (profile). Built in layers (bones, gear, arms) so the archer is a variant on the same body.",
]
SOURCES = [
    "D-364: one of Kareth Varn's oath-bound soldiers, risen dead still holding the line; the melee",
    "  core of all four Red Vale fights, 3 to 6 at a time; rusted mail, a dented half-helm, a sword,",
    "  a battered shield optional; armored, a heavy plodding walk.",
    "The palette: the iron and rust of the Braided Spear's field swords and shields (redvale_spear.py).",
    "Mine, not in the brief: the ember pupils in the sockets (the lieutenant draft has burning eyes too).",
]


def soldier_crowd():
    fr = build()
    cast = [(fr, PAL, k, x, y) for k, x, y in (
        ("down_a", 2, 6), ("down_b", 4, 6), ("down_a", 3, 8), ("right_a", 1, 9), ("left_b", 7, 7), ("down_b", 6, 9),
        ("up_a", 8, 9))]
    return crowd("spear", (0, 5, 9, 10), cast)


def sheet():
    return review_sheet("skeleton-soldier", NAME, NOTE, build(), PAL, "skeleton", SOURCES, [
        ("A file of soldiers on the Braided Spear (its approved tiles: vale grass, a rust streak, field swords and shields), 3x and 1x",
         soldier_crowd())])


if __name__ == "__main__":
    if sys.argv[1:] == ["--sheet"]:
        sheet()
    else:
        K.cli("skeleton-soldier", build, PAL)
