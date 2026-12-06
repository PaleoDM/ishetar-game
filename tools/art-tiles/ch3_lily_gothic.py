"""Chapter 3's Restful Lily: two Gothic tries, from the Gothic note's fixes 1 and 2 (DRAFTS, alternates only).

    python3 -I ch3_lily_gothic.py      # drafts/ch3/gothic-try/*.json, .snaps/art/ch3/lily-gothic-try-pass1.png

The user is "quite happy with this version", so the approved art stays exactly as it is. These are alternates beside
it, under new ids, in their own folder:

1. The Lily on the coast road (crLilyG NW N NE SW S SE, 3 x 2), fix 1: steep gables with finials, a slim spire on the
   middle gable, tall pointed windows with a glint, a pointed arch over the door. The cream, teal and slate stay, and
   so do the pale temple on the left and the dark tower on the right (their drawing is ch3_coast.py's, copied as is).
2. Inside Manor's front face, fix 2: a front window with a pointed (lancet) window and a glint, the window box kept
   (mnWindowOutG), and the front doorway under a pointed arch (mnDoorWG, mnDoorEG: the front door only; the back door
   keeps mnDoorW/E). The plain face between the windows (mnFaceOut) is kept as it is.

Reads, never edits: ch3_kit.py, ch3_coast.py, ch3_manor.py, ch3_lily.py, ch3_lily_objects.py and the approved drafts.
Writes only drafts/ch3/gothic-try/ and the sheet; it asserts it overwrites nothing.
"""
import contextlib
import io
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ch3_kit as K  # noqa: E402
from ch3_kit import N, T  # noqa: E402


def _quiet():
    return contextlib.redirect_stdout(io.StringIO())


with _quiet():
    import ch3_coast as CO  # noqa: E402
    import ch3_lily as L  # noqa: E402
    import ch3_manor as M  # noqa: E402
    import ch3_lily_objects as LO  # noqa: E402

SOURCE = "tools/art-tiles/ch3_lily_gothic.py (Chapter 3, a Gothic try, pass 1: an alternate, not approved)"
OUT = os.path.join(K.DRAFTS, "gothic-try")
QS = (("NW", 0, 0), ("N", 1, 0), ("NE", 2, 0), ("SW", 0, 1), ("S", 1, 1), ("SE", 2, 1))
ICON_AT = (8, 40)                                               # the Lily's squares on the coast road: 8-10, 40-41
FRONT_ROW = 16                                                  # Inside Manor's front face
FRONT_DOOR = ((11, 16), (12, 16))


# ================================================================ 1. the Lily as the road sees it, Gothic
GABLES = [(20, 7, 5, "side"), (49, 7, 5, "side"), (35, 6, 7, "middle")]    # (apex column, apex y, half-width at the eaves, kind): each gable 2 px wide at its apex, columns top and top+1
EAVES = 17
WINDOWS_X = (15, 22, 43, 51)
LANCET = ["..Й..", ".ЙИЙ.", "ЙИИИЙ", "ЙSИИЙ", "ЙИИИЙ", "ЙИИИЙ", "ЙИИИЙ", "ЙИИИЙ", "ЙЙЙЙЙ", "ЗЗЗЗЗ"]   # y 21-30
DOOR = ["....ЗЗ....", "...ЗЙЙЗ...", "..ЗЙИИЙЗ..", ".ЗЙИИИИЙЗ.", "ЗЙИИИЙИИЙЗ", "ЗЙИИИЙИИЙЗ", "ЗЙИИИЙИИЙЗ",
        "ЗЙИИИЙИЙЙЗ", "ЗЙИИИЙИИЙЗ", "ЗЙИИИЙИИЙЗ", "ЗЙЙЙЙЙЙЙЙЗ"]                                   # y 21-31


def lily_gothic():
    """ch3_coast.lily() with its manor swapped for the Gothic one; the lawn, the temple, the tower, the path, the
    hedges, the wall and the iron arch are its own drawing, copied line for line."""
    cv = CO.Canvas(72, 48, "d")
    for y in range(48):
        for x in range(72):
            cv.set(x, y, "e" if (x // 4) % 2 else "d")

    def layer(pts):
        cv.outline(pts)

    # the temple, back left (as approved)
    temple = set()
    for y in range(3, 11):
        half = (y - 2) * 10 // 8
        for x in range(11 - half, 12 + half):
            if not (x >= 14 and y < 8) and not (x >= 17 and y < 10):
                cv.set(x, y, "Ψ" if x < 11 else "Φ" if y > 7 else "Σ")
                temple.add((x, y))
    for x in range(1, 22):
        cv.set(x, 10, "Σ")
        temple.add((x, 10))
    for (x0, top) in ((2, 11), (9, 11), (16, 15)):
        for y in range(top, 21):
            for k, c in enumerate("ΨΦΣ"):
                cv.set(x0 + k, y, c)
                temple.add((x0 + k, y))
    for (x0, x1) in ((5, 9), (12, 16)):
        for y in range(11, 21):
            for x in range(x0, x1):
                cv.set(x, y, "Ξ")
                temple.add((x, y))
    cv.stamp(["Ξ.", ".Ξ", "Ξ."], 13, 4)
    cv.stamp(["ΣΦ", "ΞΣ"], 19, 19)
    temple |= {(19, 19), (20, 19), (19, 20), (20, 20)}
    layer(temple)

    # the tower, back right (as approved)
    tower = set()
    cx = 62
    for y in range(1, 26):
        half = 1 + (y - 1) * 4 // 24
        for x in range(cx - half, cx + half + 1):
            c = "ζ" if x == cx - half else "ε" if x < cx else "δ" if x < cx + half else "γ"
            cv.set(x, y, c)
            tower.add((x, y))
    cv.set(cx, 0, "ζ")
    tower.add((cx, 0))
    for y in range(22, 29):
        for x in range(53, 72):
            dx, dy = (x - cx) / 8.5, (y - 25) / 3.2
            if dx * dx + dy * dy <= 1:
                cv.set(x, y, "ε" if dx < -0.3 else "δ" if dx < 0.4 else "γ")
                tower.add((x, y))
    for (x, y) in ((61, 8), (62, 9), (61, 10), (61, 11)):
        cv.set(x, y, "β")
    layer(tower)

    # the manor, Gothic: a steep slate roof behind three steep gables, finials, a slim spire on the middle gable
    manor = set()
    for y in range(9, EAVES + 1):                               # the main roof, steep, its slate in courses
        inset = (EAVES - y) * 2 // 8
        for x in range(12 + inset, 59 - inset):
            c = "η" if y == 9 or x == 12 + inset else "ε" if x >= 57 - inset else "ζ" if (y - 9) % 3 == 1 else "ε"
            cv.set(x, y, c)
            manor.add((x, y))
    for (top, apex, hw, kind) in GABLES:                        # the gables, the middle one last (in front)
        for y in range(apex, EAVES + 1):
            hwid = 1 + (y - apex) * (hw - 1) / (EAVES - apex)
            for x in range(top - hw - 1, top + hw + 3):
                off = abs(x + 0.5 - (top + 1))
                if off >= hwid:
                    continue
                edge = off > hwid - 1.0
                c = ("η" if x <= top else "ε") if edge else "Б" if y < EAVES else "З"
                cv.set(x, y, c)
                manor.add((x, y))
        if kind == "side":                                      # a finial: a slim slate spike off the apex
            for y in range(apex - 3, apex):
                cv.set(top + (0 if y < apex - 1 else 0), y, "η")
                manor.add((top, y))
            cv.stamp([".ЙЙ.", "ЙИИЙ", "ЙИИЙ", "ЙЙЙЙ"], top - 1, apex + 5)        # a slit window in the gable
        else:                                                   # the spire, slim, from the apex to the top
            for y in range(0, apex):
                w = 0 if y < 3 else 1
                for x in range(top - w, top + 2 + w):
                    cv.set(x, y, "η" if x <= top - w else "ζ" if x <= top else "ε" if x == top + 1 else "δ")
                    manor.add((x, y))
            cv.stamp([".ЙЙ.", "ЙИИЙ", "ЙSИЙ", "ЙИИЙ", "ЙЙЙЙ"], top - 1, apex + 5)   # a pointed window, glinting
    # the walls, cream with teal trim, as approved, then the tall pointed windows and the pointed door
    for x in range(11, 60):
        cv.set(x, 18, "Ц" if x < 30 else "Й")
        cv.set(x, 19, "И")
        manor |= {(x, 18), (x, 19)}
    for y in range(20, 32):
        for x in range(12, 59):
            cv.set(x, y, "З" if y == 20 or x >= 50 else "Б")
            manor.add((x, y))
    for x in range(12, 59):
        cv.set(x, 31, "Й")
    for wx in WINDOWS_X:
        cv.stamp(LANCET, wx, 21)
    cv.stamp(DOOR, 31, 21)
    for y in (32, 33):
        for x in range(30, 42):
            cv.set(x, y, "Б" if y == 32 else "З")
            manor.add((x, y))
    layer(manor)

    # the path, the hedges, the flowers, the wall, the iron arch (as approved)
    for y in range(35, 48):
        for x in range(32, 40):
            cv.set(x, y, "Ж" if (y * 3 + x) % 7 else "З")
    hedge = set()
    for (x0, x1) in ((19, 29), (43, 53)):
        for y in range(35, 39):
            for x in range(x0, x1):
                cv.set(x, y, "e" if y == 35 else "c")
                hedge.add((x, y))
    layer(hedge)
    for (x, y, c) in ((14, 35, "W"), (16, 36, "S"), (9, 35, "P"), (56, 35, "W"), (59, 36, "W"), (63, 35, "W"),
                      (6, 27, "W"), (8, 28, "S"), (66, 33, "W"), (4, 31, "P")):
        cv.set(x, y, c)
        cv.set(x, y + 1, "c")
    wall = set()
    for x in list(range(0, 30)) + list(range(42, 72)):
        for y in range(42, 47):
            c = "Ъ" if y == 42 else "Ч" if y == 44 or (y in (43, 45) and (x + (0 if y == 43 else 3)) % 6 == 0) \
                else "Щ"
            cv.set(x, y, c)
            wall.add((x, y))
    for (x0, x1) in ((0, 3), (69, 72)):
        for y in range(25, 42):
            for x in range(x0, x1):
                cv.set(x, y, "Ъ" if x == x0 + 1 else "Щ" if y % 4 else "Ч")
                wall.add((x, y))
    layer(wall)
    for x in list(range(0, 30)) + list(range(42, 72)):
        cv.set(x, 47, "c")
    for (x0, y0) in ((29, 34), (41, 34)):
        for y in range(y0, 47):
            cv.set(x0, y, "δ")
            cv.set(x0 + 1, y, "β")
        cv.stamp(["####", "#δβ#"], x0 - 1, y0 - 1)
    for x in range(30, 42):
        dx = (x - 35.5) / 6.0
        top = int(round(30 + 4 * dx * dx))
        cv.set(x, top, "δ")
        cv.set(x, top + 1, "β")
    cv.stamp(["β.β", ".β."], 31, 34)
    cv.stamp(["β.β", ".β."], 38, 34)
    cv.stamp([".β.", "βδβ"], 34, 27)
    return cv


def icon_tiles():
    cv = lily_gothic()
    S_ = {}
    for (q, cx, cy) in QS:
        S_["crLilyG" + q] = {"variants": [cv.cell(cx, cy)],
                             "note": "a Gothic try of the Restful Lily as the road sees it (3 x 2), its %s square: "
                                     "steep gables with finials, a slim spire, tall pointed windows with a glint, a "
                                     "pointed door; an alternate to crLily%s, not approved (blocked: walking into it "
                                     "enters)" % (q, q)}
    return S_


# ================================================================ 2. Inside Manor's front, Gothic
def window_out_g():
    """The front window as a lancet: a tall pointed window, two lights under the point, the glass catching the sky
    with a glint, a slim buttress either side where the shutters were; the window box of roses kept as approved."""
    t = M.window_out()
    face = M.face_out(0)
    for y in range(5, 17):                                      # clear the square window and its shutters
        for x in range(3, 21):
            t.set(x, y, face.get(x, y))
    shape = {5: (11, 12), 6: (10, 13), 7: (9, 14)}
    for y in range(5, 17):
        x0, x1 = shape.get(y, (8, 15))
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 5 or y == 16:
                c = "И"
            elif x in (11, 12) and y >= 9:
                c = "Й"                                         # the mullion
            else:
                c = "H" if (x - 8) + (y - 5) < 7 else "G" if (x + y) % 4 else "F"
            t.set(x, y, c)
    for (x, y) in ((9, 9), (13, 9)):                            # the glint, one in each light
        t.set(x, y, "S")
    for (x0, lit) in ((3, True), (18, True)):                   # slim buttresses: lit west edge, shaded east
        for y in range(6, 23):
            w = 3 if y >= 13 else 2
            for k in range(w):
                c = "Б" if k == 0 else "З" if k == w - 1 else "Ж"
                t.set(x0 + k + (0 if y >= 13 else 1), y, c)
        t.set(x0 + 1, 5, "Б")
        t.set(x0 + 2, 5, "З")
        t.set(x0, 12, "Б")
        t.set(x0 + 1, 12, "З")
        t.set(x0 + 2, 12, "З")
    for x in range(5, 19):                                      # the window box and its roses, as approved
        t.set(x, 18, "M" if x > 5 else "L")
        t.set(x, 19, "L")
    for x in range(5, 19):
        t.set(x, 17, "W" if x % 3 == 0 else "c" if x % 3 == 1 else "A")
        if x % 4 == 1:
            t.set(x, 16, "W")
    return t


SPRING, APEX, BEND = 15, 4, math.radians(62)


def door_g():
    """The front doorway (two squares) under a pointed arch: the approved doorway (the marble threshold, the teal
    frame, the leaves swung back), its frame carried up the jambs and round a pointed arch, the face's cornice and
    stucco over it. Returns the west and east halves."""
    halves = [M.door_open("w", L.marble(0)), M.door_open("e", L.marble(1))]
    face = M.face_out(0)
    out = [h.copy() for h in halves]
    for x in range(2 * N):
        t = (N - abs(x + 0.5 - N)) / N                          # 0 at the outer jamb, 1 at the middle
        ya = SPRING - (SPRING - APEX) * math.sin(BEND * t) / math.sin(BEND)
        h = out[x // N]
        xx = x % N
        west = x < N
        for y in range(N):
            if y < ya - 0.5:
                c = face.get(xx, y)                             # the face over the arch: cornice and stucco
            elif y < ya + 0.5:
                c = "И"
            elif y < ya + 1.5:
                c = "Ц" if west else "Й"
            elif y < ya + 2.5:
                c = "Й" if west else "И"
            else:
                continue
            h.set(xx, y, c)
    return out


def front_tiles():
    w, e = door_g()
    return {"mnWindowOutG": {"variants": [window_out_g()],
                             "note": "a Gothic try of the manor's front window: a lancet (a tall pointed window, two "
                                     "lights, the glass glinting), slim buttresses either side, the window box of "
                                     "roses kept; an alternate to mnWindowOut, not approved (blocked)"},
            "mnDoorWG": {"variants": [w], "note": "a Gothic try of the manor's front doorway under a pointed arch, its "
                                                  "west half; an alternate to mnDoorW at the front door only, not "
                                                  "approved (open)"},
            "mnDoorEG": {"variants": [e], "note": "a Gothic try of the front doorway, its east half; an alternate to "
                                                  "mnDoorE at the front door only, not approved (open)"}}


# ================================================================ writing (new files only)
def write(S_):
    os.makedirs(OUT, exist_ok=True)
    out = []
    for tid, d in S_.items():
        path_ = os.path.join(OUT, tid + ".json")
        assert os.path.dirname(path_) == OUT and tid.endswith(("G", "GNW", "GN", "GNE", "GSW", "GS", "GSE"))
        with open(path_, "w") as f:
            json.dump(K.tile_json(tid, d, SOURCE), f, indent=1, ensure_ascii=False)
            f.write("\n")
        out.append(path_)
    return out


def colours(t):
    return len({c for r in t.rows() for c in r})


# ================================================================ the sheet
def swap_render(base, kit, g_new, squares):
    """The approved render with the try's tiles laid on their squares. The try's tiles have no edges of their own,
    and their neighbours keep drawing as they do now: the wall top's lip rule names the front faces (L.MN_FACES has
    mnWindowOut), so a plain K.render of the swapped grid would draw a lip over each new window. Wired, the new ids
    would join the lists the old ones are in; this draws the squares as they'd look then."""
    im = base.copy()
    for (x, y) in squares:
        d = kit[g_new[y][x]]
        assert not d.get("edges"), g_new[y][x]
        v = d["variants"][K.variant_index(x, y, len(d["variants"]))]
        im.paste(K.to_image(v.rows(), K.CPAL), (x * N, y * N))
    return im


def sheet(S_icon, S_front):
    from PIL import Image, ImageDraw
    # the coast road, approved and with the try
    with _quiet():
        kit_c, _ = CO.kit_all()
        road = CO.road_grid()
    d = json.load(open(os.path.join(K.DRAFTS, "coast", "coast-road.json")))
    assert [[d["legend"][ch] for ch in r] for r in d["rows"]] == [[CO.map_terrain_of(t) for t in row] for row in road]
    assert not set(S_icon) & set(kit_c)
    K.add(kit_c, S_icon)
    road_g = [row[:] for row in road]
    for (q, cx, cy) in QS:
        x, y = ICON_AT[0] + cx, ICON_AT[1] + cy
        assert road[y][x] == "crLily" + q
        road_g[y][x] = "crLilyG" + q
    r0 = K.render(kit_c, road)
    r1 = swap_render(r0, kit_c, road_g, [(ICON_AT[0] + cx, ICON_AT[1] + cy) for (q, cx, cy) in QS])
    ib = (ICON_AT[0] * N, ICON_AT[1] * N, (ICON_AT[0] + 3) * N, (ICON_AT[1] + 2) * N)
    cb = (4 * N, 36 * N, 16 * N, 45 * N)
    # Inside Manor as placed, approved and with the try on its front
    bits = LO.kit_all()
    kit = bits[0]
    g, solid, S_o, p, dec = LO.placed_grids(bits)["manor"]
    K.add(kit, {k: v for k, v in S_o.items() if "variants" in v})
    for tid in [k for k, v in S_o.items() if "variants" not in v]:
        j = json.load(open(os.path.join(LO.OBJ_OUT, tid + ".json")))
        K.add(kit, {tid: {"variants": [T.of(j["variants"][0])]}})
    assert not set(S_front) & set(kit)
    K.add(kit, S_front)
    g1 = [row[:] for row in g]
    swapped = []
    for x in range(24):
        if g[FRONT_ROW][x] == "mnWindowOut":
            g1[FRONT_ROW][x] = "mnWindowOutG"
            swapped.append((x, FRONT_ROW))
    (wx, wy), (ex, ey) = FRONT_DOOR
    assert g[wy][wx] == "mnDoorW" and g[ey][ex] == "mnDoorE"
    g1[wy][wx], g1[ey][ex] = "mnDoorWG", "mnDoorEG"
    swapped += [(wx, wy), (ex, ey)]
    m0 = M.render(kit, g)
    m1 = swap_render(m0, kit, g1, swapped)
    fb = (0, 14 * N, 24 * N, 20 * N)
    zb = (6 * N, 15 * N, 16 * N, 18 * N)
    # the tiles alone
    win0 = K.to_image(K.compose(kit, g, 5, FRONT_ROW).rows(), K.CPAL)
    win1 = m1.crop((5 * N, FRONT_ROW * N, 6 * N, (FRONT_ROW + 1) * N))
    door0 = Image.new("RGBA", (2 * N, N))
    door1 = Image.new("RGBA", (2 * N, N))
    for i, (x, y) in enumerate(FRONT_DOOR):
        door0.paste(K.to_image(K.compose(kit, g, x, y).rows(), K.CPAL), (i * N, 0))
        door1.paste(m1.crop((x * N, y * N, (x + 1) * N, (y + 1) * N)), (i * N, 0))

    W = 2400
    pad = 20
    c = Image.new("RGBA", (W, 9000), K.BG + (255,))
    dr = ImageDraw.Draw(c)
    dr.text((pad, 10), "Chapter 3, the Restful Lily: a Gothic try, pass 1 (DRAFT: alternates only; the approved art "
                       "stays as it is)", fill=K.WHITE, font=K.font(18))
    y = K.text_block(dr, pad, 40, [
        "Fixes 1 and 2 from the Gothic note (lily-gothic-note-pass1.png), drawn as alternates under new ids in "
        "drafts/ch3/gothic-try/. Left: the approved art. Right: the Gothic try. The arrival line (D-472): \"%s\"" %
        LO.ARRIVAL], W - 2 * pad, fill=K.WHITE) + 14
    half = W // 2

    def pair(y, title, left, right, k_big, labels=("approved", "Gothic try")):
        dr.text((pad, y), title, fill=K.GOLD, font=K.font(16))
        y += 26
        hmax = 0
        for i, im in enumerate((left, right)):
            x = pad + i * half
            dr.text((x, y), labels[i], fill=K.WHITE, font=K.font(13))
            big = K.up(im, k_big)
            c.paste(big, (x, y + 20))
            c.paste(im, (x + big.width + 16, y + 20))
            dr.text((x + big.width + 16, y + 24 + im.height), "1x", fill=K.GREY, font=K.font(12))
            dr.text((x, y + 24 + big.height), "%dx" % k_big, fill=K.GREY, font=K.font(12))
            hmax = max(hmax, big.height)
        return y + 20 + hmax + 30

    y = pair(y, "1. The Lily on the coast road: crLily NW N NE / SW S SE (3 x 2), against crLilyG*", r0.crop(ib),
             r1.crop(ib), 8)
    y = pair(y, "In place on the coast road (4-15, 36-44)", r0.crop(cb), r1.crop(cb), 2)
    y = pair(y, "2. Inside Manor's front: the front window (mnWindowOut / mnWindowOutG), at 5,16", win0, win1, 8)
    y = pair(y, "The front doorway (mnDoorW + mnDoorE / mnDoorWG + mnDoorEG), at 11-12,16", door0, door1, 8)
    dr.text((pad, y), "In place on the manor's front, 2x and 1x (rows 14-19; approved above, Gothic try below)",
            fill=K.GOLD, font=K.font(16))
    y += 26
    for lab, im in (("approved", m0.crop(fb)), ("Gothic try", m1.crop(fb))):
        dr.text((pad, y), lab, fill=K.WHITE, font=K.font(13))
        big = K.up(im, 2)
        c.paste(big, (pad, y + 20))
        c.paste(im, (pad + big.width + 20, y + 20))
        y += 20 + big.height + 16
    dr.text((pad, y), "Closer, 4x (6-15, 15-17): approved left, Gothic try right", fill=K.GOLD, font=K.font(16))
    y += 26
    a, b = K.up(m0.crop(zb), 4), K.up(m1.crop(zb), 4)
    c.paste(a, (pad, y))
    c.paste(b, (pad + a.width + 20, y))
    y += a.height + 30
    cols = ["%s: %d colours" % (tid, colours(d["variants"][0])) for tid, d in list(S_icon.items()) +
            list(S_front.items())]
    notes = [
        "The icon: the approved drawing with only the manor changed. A steep slate roof behind three steep gables, "
        "the side two with a slate finial and a slit window, the middle one with a slim spire and a pointed window "
        "that glints; tall pointed windows (lancets) along the front, each with a white glint; the door under a "
        "pointed arch. Cream walls, teal trim and slate as approved; the temple, the tower, the lawn, the path, the "
        "hedges, the wall and the iron arch are the approved drawing, copied line for line.",
        "The front: the window is a lancet (pointed, two lights, a mullion) with the sky in the glass as approved and "
        "a white glint in each light; slim buttresses take the shutters' place; the window box of roses is the "
        "approved one. The front doorway's frame runs up the jambs and round a pointed arch, with the face's cornice "
        "and stucco over it; the threshold and the leaves swung back are the approved ones. The plain face between "
        "the windows (mnFaceOut) is unchanged, and so is the back door (mnDoorW/E at 11-12,1).",
        "Nothing approved is touched: the try's tiles are new ids in drafts/ch3/gothic-try/ (%s), and the maps here "
        "are the approved ones with those squares swapped on the sheet only (coast road 8-10,40-41; Inside Manor %s)."
        % (", ".join(list(S_icon) + list(S_front)), " ".join("%d,%d" % s for s in swapped)),
        "Colours a tile (15 at most): " + "; ".join(cols) + ".",
        "Wiring, if the user picks the try: the new ids join the lists the old ones are named in (the wall top's lip "
        "rule names the front faces, L.MN_FACES, which has mnWindowOut; otherwise the wall top draws a lip over each "
        "new window). The sheet draws them as they'd look with that done: each tried square laid on the approved "
        "render, its neighbours as they are.",
    ]
    guesses = [
        "Three gables, the middle one tallest, its spire over the door; the side two over the pairs of windows.",
        "The spire is slate like the roof, not the tower's dark stone, so it reads as the manor's.",
        "The glint is a single white pixel (two on the map's window), not an animation.",
        "Buttresses in place of the shutters; the shutters don't fit a pointed window.",
        "The arch over the front door is low (the face is one square tall): a pointed arch about 11 pixels high "
        "over the 48-pixel doorway.",
    ]
    y = K.text_block(dr, pad, y, notes, W - 2 * pad, head="Notes") + 10
    y = K.text_block(dr, pad, y, guesses, W - 2 * pad, head="Art guesses for the user to confirm", fill=K.GOLD)
    c = c.crop((0, 0, W, y + pad))
    path_ = os.path.join(K.SNAPS, "lily-gothic-try-pass1.png")
    c.save(path_)
    return path_


if __name__ == "__main__":
    S_icon = icon_tiles()
    S_front = front_tiles()
    for tid, d in list(S_icon.items()) + list(S_front.items()):
        K.tile_json(tid, d, SOURCE)                             # the 15-colour, opacity and palette asserts
    for p_ in write(S_icon) + write(S_front):
        print("wrote", os.path.relpath(p_, K.ROOT))
    print("wrote", os.path.relpath(sheet(S_icon, S_front), K.ROOT))
