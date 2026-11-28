"""Review sheets for the starting town's people (the townsfolk run, D-149): one character per sheet, for the user to
review one at a time. Each sheet shows the SF2 base (pose, proportions and walk only, D-103), the 8 frames at 4x and
1x, the character beside an approved hero at 1x and at 3x (about the phone's 2.6x) on grass and on cobble, the design
sources (the user's own original game art, where it exists), the measure table and the base-overlap check.

    python3 -I present_townsfolk.py hrothgar     ->  ishetar/.snaps/art/map/townsfolk-hrothgar.png
    python3 -I present_townsfolk.py --all

Bases are read at run time from the local reference sheets (art-reference/sf2/, outside git) and only shown for
comparison. Townsfolk bases on the NPC sheet (`npcs/npcs.png`, a rip laid out as down, up and a left-facing side
pair per character) are cut out by their bounding boxes; the side pair is mirrored for the right frames. The game's
own grass and cobble tiles and the approved hero sprites are read from content/ (read only).
"""
import contextlib
import importlib
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import base as B  # noqa: E402
import grid as G  # noqa: E402
import measure as M  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(GAME, ".."))
ART = os.path.join(GAME, "content", "ishetar", "art")
SHEETS = os.path.join(GAME, ".snaps", "art", "map")
NPC_SHEET = os.path.join(ROOT, "art-reference", "sf2", "npcs", "npcs.png")
ORIG = os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets")
ORIG_SPRITES = os.path.join(ORIG, "Monster Sprites")
ORIG_PORTRAITS = os.path.join(ORIG, "Monster Portraits")
ORDER = ["up_a", "up_b", "right_a", "right_b", "left_a", "left_b", "down_a", "down_b"]
LABELS = ["up A", "up B", "right A", "right B", "left A", "left B", "down A", "down B"]
ENGINE = {"up_a": "up0", "up_b": "up1", "right_a": "right0", "right_b": "right1",
          "left_a": "left0", "left_b": "left1", "down_a": "down0", "down_b": "down1"}
BG, INK, DIM = (88, 94, 104, 255), (236, 236, 228, 255), (170, 176, 186, 255)


def font(n):
    try:
        return ImageFont.load_default(size=n)
    except TypeError:
        return ImageFont.load_default()


F, FS = font(18), font(13)


def mono():
    for p in ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, 12)
    return FS


def orig(name):
    """The original game's sprite of this NPC, four views (South, East, North, West)."""
    return [os.path.join(ORIG_SPRITES, "%s %s.png" % (name, d)) for d in ("South", "East", "North", "West")]


# Each entry: the module, its base, the hero it stands beside, the design sources (images and lines).
CHARS = {
    "hrothgar": {
        "name": "Hrothgar", "module": "npc_hrothgar", "base": ("map", "randolf", 0), "base_name": "Randolf (the dwarf), row 0",
        "hero": "vicas",
        "note": "Old Hrothgar, the dwarf veteran who founded Ishetar and keeps the smithy: bald under a lit crown, a huge white beard in two braids with brass rings, bushy brows, his old general's coat in faded red, a smith's leather apron, a hammer.",
        "images": [],
        "sources": [
            "No art of Hrothgar exists. The original game stood him in with its generic",
            "  villager sprite (IshetarScene1: hrothgar -> sprite_villager_male_front).",
            "The original's lines: \"I may be an old veteran, but I can still help you learn",
            "  combat tactics!\" and \"bring me any equipment you find\" (D-144: the smithy).",
            "Canon: Old Hrothgar, the dwarf who founded Ishetar, a retired general.",
            "So the coat says the veteran, the apron and the hammer say the smith.",
        ],
    },
    "sombra": {
        "name": "Sombra", "module": "npc_sombra", "base": ("map", "kazin", 0), "base_name": "Kazin (the hooded mage), row 0",
        "hero": "rooker",
        "note": "Sombra, the tabaxi librarian: a black cat with gold eyes, a charcoal robe with gold trim and its hood down as a cowl, the leather satchel with a red book at her hip, a wooden staff with a gold orb, a tail.",
        "images": orig("Sombra") + [os.path.join(ORIG_PORTRAITS, "Sombra Portrait.png")],
        "sources": [
            "The original game's sprite (Art Assets/Monster Sprites/Sombra *.png): a black cat,",
            "  gold eyes, a charcoal robe trimmed in gold with a deep cowl, a brown satchel on a",
            "  strap at her left hip with a red book in it, a wooden staff with a gold knob in",
            "  her right hand, a tail. Her portrait: the same, the robe umber in warm light,",
            "  the staff's knob a glowing orb, a scroll.",
        ],
    },
    "rowena": {
        "name": "Lady Rowena", "module": "npc_rowena", "base": ("map", "lemon", 0), "base_name": "Lemon (the plate knight), row 0",
        "hero": "lyra", "compare": ("eyes", [("catch", "pass 2, white"), ("amber", "pass 3, amber"), ("lilac", "pass 4, lilac")]),
        "note": "Lady Rowena, keeper of Ishetar: deep brown skin, long black locs, pointed ears, silver plate trimmed in gold with a gold sun on the breast, brown leather belts, a white cape, a wooden staff in leaf. Eyes (the user's fixes): lilac, three pixels round one dark pupil, under soft skin-toned brows. Locs: only the strand highlights changed, now broken at varied heights so the back reads as locs, not a striped dome; shape, colour and length as before.",
        "images": orig("Rowena") + [os.path.join(ORIG_PORTRAITS, "Rowena Portrait.png")],
        "sources": [
            "The original game's sprite (Art Assets/Monster Sprites/Rowena *.png): deep brown",
            "  skin, long black locs, pointed ears, silver plate with gold trim and a gold",
            "  emblem on the breast, brown leather belts and tassets, a long white cape, and in",
            "  the side views a wooden staff with green leaves. Her portrait: the locs tied up",
            "  high, steel plate over mail, a stern young face.",
        ],
    },
    "guard": {
        "name": "Town Guard", "module": "npc_guard", "base": ("npcs", 200, 243, 212, 285),
        "base_name": "the NPC sheet's spear soldier (band 3, second figure)", "hero": "azrael",
        "note": "The town guard at every gate: a steel kettle helm over brown hair, a pale blue gambeson quilted in cream, a brown belt and boots, a spear upright in his right hand and a round wooden shield with an iron boss on his left arm.",
        "images": orig("Guard"),
        "sources": [
            "The original game's sprite (Art Assets/Monster Sprites/Guard *.png), used for",
            "  every gate guard (IshetarScene1: guard_* -> sprite_guard_front): a steel kettle",
            "  helm, brown hair, a pale blue and cream padded tunic, a brown belt, a spear in",
            "  his right hand, a round wooden shield with an iron boss on his left arm.",
            "The lines: \"Sorry {hero}, the North road isn't safe...\"",
        ],
    },
    "baker": {
        "name": "Baker", "module": "npc_baker", "base": ("map", "town-folk", 3), "base_name": "town folk (the young woman), row 3",
        "hero": "lyra",
        "note": "The Baker, by the bakery among the fishermen's homes: a woman in a red kerchief knotted at the back, dark hair at her temples, a dusty blue dress with short sleeves rolled up, a white baker's apron dusted with flour, a loaf in her hand. Slim, so she reads apart from Gertrude (stout, brown, a bun).",
        "images": [],
        "sources": [
            "No reference art: the user asked for the Baker to be a woman (the original's",
            "  \"Baker\" is its male villager sprite, kept as townsfolk-baker-male.png).",
            "Kept from the male pass, which the user didn't object to: the floury apron and",
            "  the loaf. New: the kerchief, the rolled sleeves, the blue dress.",
            "Her line: \"Did you see Thump this morning? He paints the Fall colors...\"",
        ],
    },
    "baker-male": {
        "name": "Baker (male, a record)", "module": "npc_baker_male", "base": ("npcs", 504, 545, 68, 141),
        "base_name": "the NPC sheet's working man (band 2, first figure)", "hero": "rooker",
        "note": "The first Baker, kept as a record: the original's male villager with a white apron and a loaf.",
        "images": orig("Villager Male"),
        "sources": ["The original game's villager_male, named \"Baker\" in maps/ishetar_new.json."],
    },
    "gertrude": {
        "name": "Gertrude", "module": "npc_gertrude", "base": ("map", "town-folk", 0), "base_name": "town folk (the stout matron), row 0",
        "hero": "thump", "before_strip": os.path.join(SHEETS, "townsfolk-gertrude-pass1-frames.png"),
        "before_label": "pass 1 (the cone and one eye)", "after_label": "pass 2 (a round head, a bun, two eyes)",
        "note": "Gertrude, who keeps Dirty Gerty's: a stout matron, brown hair pulled back round her head with a round bun on top, a cream blouse with puffed sleeves, a brown dress with a laced bodice, a cream apron tied at the back, a pewter tankard.",
        "images": orig("Villager Female"),
        "sources": [
            "The original game named its villager_female NPC \"Gertrude\" (maps/ishetar_new.json),",
            "  standing by Dirty Gerty's (D-142), drawn as Art Assets/Monster Sprites/Villager",
            "  Female *.png: brown hair in a bun, a cream blouse with puffed sleeves, a brown",
            "  dress with a bodice, a cream apron tied in a bow at the back.",
            "Stout and the tankard are the brief's and mine: the source is a woman of middling",
            "  build with empty hands.",
        ],
    },
    "young-boy": {
        "name": "Young Boy", "module": "npc_young_boy", "base": ("npcs", 759, 792, 68, 141),
        "base_name": "the NPC sheet's small child (band 2, eighth figure)", "hero": "thump",
        "note": "The Young Boy: a mop of messy brown hair, a cream shirt, brown knee breeches, bare shins and brown boots; a head shorter than the adults.",
        "images": orig("Child Male"),
        "sources": [
            "The original game's child_male (\"Young Boy\", maps/ishetar_new.json), drawn as",
            "  Art Assets/Monster Sprites/Child Male *.png: messy brown hair, a cream shirt,",
            "  brown knee breeches, brown boots.",
            "His line: \"Wow, are you one of the heroes? I heard you can beat up demons!\"",
        ],
    },
    "young-girl": {
        "name": "Young Girl", "module": "npc_young_girl", "base": ("npcs", 797, 830, 68, 141),
        "base_name": "the NPC sheet's little girl with braids (band 2, ninth figure)", "hero": "thump",
        "note": "The Young Girl, a farmer's daughter by the fields: light brown hair in two bunches tied at the sides, a cream shirt, a brown skirt, brown boots; a head shorter than the adults.",
        "images": orig("Child Female"),
        "sources": [
            "The original game's child_female (\"Young Girl\", maps/ishetar_new.json), by the",
            "  farm fields (D-141), drawn as Art Assets/Monster Sprites/Child Female *.png:",
            "  light brown hair in two bunches at the sides, a cream shirt, a brown skirt,",
            "  brown boots.",
            "Her line: \"Mama says Gatekeeper's Remembrance Day is almost here...\"",
        ],
    },
}


# ------------------------------------------------------------------ bases
def _runs(vals):
    out, s = [], None
    for i, v in enumerate(vals):
        if v and s is None:
            s = i
        if not v and s is not None:
            out.append((s, i - 1))
            s = None
    if s is not None:
        out.append((s, len(vals) - 1))
    return out


def npc_sheet_frames(x0, x1, y0, y1):
    """A character's frames on the NPC sheet, cut by bounding box into 24x24 cells (feet on the cell's foot,
    centred on column 12). Rows: down pair, up pair, side pair (facing left). Returns SF2 order."""
    im = Image.open(NPC_SHEET).convert("RGB")
    px = im.load()
    bg = (0, 128, 128)
    rows = []
    for a, b in _runs([any(px[x, y] != bg for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)]):
        a, b = a + y0, b + y0
        cells = []
        for c, d in _runs([any(px[x, y] != bg for y in range(a, b + 1)) for x in range(x0, x1 + 1)]):
            c, d = c + x0, d + x0
            cell = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
            ox, oy = 12 - (d - c + 2) // 2, 24 - (b - a + 1)
            for y in range(a, b + 1):
                for x in range(c, d + 1):
                    if px[x, y] != bg:
                        cell.putpixel((x - c + ox, y - a + oy), px[x, y] + (255,))
            cells.append(cell)
        rows.append(cells)
    down, up, side = rows[0], rows[1], rows[2]
    flip = [s.transpose(Image.FLIP_LEFT_RIGHT) for s in side]
    return [up[0], up[1], flip[0], flip[1], side[0], side[1], down[0], down[1]]


def base_images(spec):
    if spec[0] == "map":
        # the town folk rip faces left in f2-f3 and right in f4-f5, the reverse of the hero sheets
        fs = [0, 1, 4, 5, 2, 3, 6, 7] if spec[1] == "town-folk" else range(8)
        return [B.base_image(spec[1], spec[2], f) for f in fs]
    return npc_sheet_frames(*spec[1:])


def _as_rows(im):
    px = im.load()
    return [[px[x, y][:3] if px[x, y][3] >= 128 else None for x in range(24)] for y in range(24)]


_PAIRS = None


def pair_ranges():
    global _PAIRS
    if _PAIRS is None:
        names = ["sarah", "karna", "frayja", "janet", "kazin", "chaz", "taya", "sheela", "tyrin", "bowie"]
        sheets = {n: M.load_frames(os.path.join(M.REF_DIR, n + ".png"))[:8] for n in names}
        sil, ink = [], []
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                for f in range(8):
                    (oa, ia), (ob, ib) = M._masks(sheets[a][f]), M._masks(sheets[b][f])
                    sil.append(M._jac(oa, ob))
                    ink.append(M._jac(ia, ib))
        _PAIRS = (sil, ink)
    return _PAIRS


def overlap_lines(ours, base):
    sil, ink = pair_ranges()
    out = ["Base overlap (1.00 = identical); two different SF2 characters, 45 pairs x 8 frames:",
           "  silhouette IoU p10-p90 %.2f-%.2f (min-max %.2f-%.2f), ink IoU p10-p90 %.2f-%.2f (min-max %.2f-%.2f)" % (
               M.pct(sil, 10), M.pct(sil, 90), min(sil), max(sil), M.pct(ink, 10), M.pct(ink, 90), min(ink), max(ink))]
    for i, (a, b) in enumerate(zip(ours, base)):
        (oa, ia), (ob, ib) = M._masks(_as_rows(a)), M._masks(_as_rows(b))
        out.append("  %-8s silhouette IoU %.2f   ink IoU %.2f" % (LABELS[i], M._jac(oa, ob), M._jac(ia, ib)))
    return out


# ------------------------------------------------------------------ the game's tiles and heroes (read only)
def tile(tid, v=0):
    d = json.load(open(os.path.join(ART, "tiles", tid + ".json")))
    pal = {k: int(c[1:], 16) for k, c in d["palette"].items()}
    rows = d["variants"][v]
    return G.to_image(rows, pal)


def hero(hid):
    d = json.load(open(os.path.join(ART, "sprites", hid + "-map.json")))
    pal = {k: int(c[1:], 16) for k, c in d["palette"].items()}
    return {k: G.to_image(d["frames"][ENGINE[k]], pal) for k in ORDER}


def scene(me, hr):
    """Grass on the left, cobble on the right, 8 x 3 tiles: the hero and the character side by side on each."""
    im = Image.new("RGBA", (24 * 8, 24 * 3))
    for j in range(3):
        for i in range(8):
            im.alpha_composite(tile("grass" if i < 4 else "cobble", (i + j) % 2), (i * 24, j * 24))
    places = [(hr["down_a"], 0, 1), (me["down_a"], 1, 1), (me["right_a"], 2, 1), (me["up_a"], 3, 1),
              (me["left_a"], 4, 1), (hr["left_a"], 5, 1), (me["down_b"], 6, 1), (hr["right_a"], 7, 1)]
    for spr, i, j in places:
        im.alpha_composite(spr, (i * 24, j * 24))
    return im


# ------------------------------------------------------------------ the sheet
def strip(frames, k, gap=0):
    im = Image.new("RGBA", ((24 * k + gap) * len(frames) - gap, 24 * k), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        im.alpha_composite(f.resize((24 * k, 24 * k), Image.NEAREST), (i * (24 * k + gap), 0))
    return im


def on(bg, im):
    base = Image.new("RGBA", im.size, bg)
    base.alpha_composite(im)
    return base


def thumb(path, h):
    im = Image.open(path).convert("RGBA")
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
    w = max(1, round(im.width * h / im.height))
    return im.resize((w, h), Image.LANCZOS)


def build_sheet(cid):
    c = CHARS[cid]
    mod = importlib.import_module(c["module"])
    fr = mod.build()
    me = {k: G.to_image(fr[k], mod.PAL) for k in ORDER}
    base = base_images(c["base"])
    hr = hero(c["hero"])
    mfont = mono()

    W = 1640
    im = Image.new("RGBA", (W, 1700), BG)
    d = ImageDraw.Draw(im)
    y = 14
    d.text((16, y), "%s map sprite, townsfolk pass (24x24, the heroes' frame order). Base body: Shining Force II %s "
                    "(pose, proportions and walk only)" % (c["name"], c["base_name"]), font=F, fill=INK)
    y += 26
    words, line = c["note"].split(), ""
    for w in words:
        if len(line) + len(w) > 190:
            d.text((16, y), line, font=FS, fill=DIM)
            y += 17
            line = ""
        line += w + " "
    d.text((16, y), line, font=FS, fill=DIM)
    y += 26

    def labelled(img, x, yy, k, labels=LABELS, gap=12):
        im.alpha_composite(img, (x, yy))
        for i, l in enumerate(labels):
            d.text((x + i * (24 * k + gap), yy + 24 * k + 3), l, font=FS, fill=DIM)

    if c.get("before_strip") and os.path.exists(c["before_strip"]):
        strip_im = Image.open(c["before_strip"]).convert("RGBA")
        before = {o: strip_im.crop((i * 24, 0, i * 24 + 24, 24)) for i, o in enumerate(ORDER)}
        d.text((16, y), "The head at 8x, before and after: %s; %s" % (c["before_label"], c["after_label"]), font=FS, fill=INK)
        y += 18
        x = 16
        for label, frs in (("before", before), ("after", me)):
            for key in ("down_a", "up_a", "right_a"):
                head = frs[key].crop((4, 0, 20, 12))
                im.alpha_composite(G.preview(head, 8), (x, y))
                d.text((x, y + 12 * 8 + 3), "%s, %s" % (label, LABELS[ORDER.index(key)]), font=FS, fill=DIM)
                x += 16 * 8 + 14
            x += 20
        y += 12 * 8 + 26
    if c.get("compare"):
        kw, passes = c["compare"]
        d.text((16, y), "The face at 8x, front and side, pass by pass: " + "; ".join(l for _, l in passes), font=FS, fill=INK)
        y += 18
        x = 16
        for val, label in passes:
            frs = mod.build(**{kw: val})
            for key in ("down_a", "right_a"):
                head = G.to_image(frs[key], mod.PAL).crop((4, 0, 20, 12))
                im.alpha_composite(G.preview(head, 8), (x, y))
                d.text((x, y + 12 * 8 + 3), "%s, %s" % (label, LABELS[ORDER.index(key)]), font=FS, fill=DIM)
                x += 16 * 8 + 14
            x += 20
        y += 12 * 8 + 26
    k = 4
    d.text((16, y), "%s: 4x" % c["name"], font=FS, fill=INK)
    d.text((16 + 8 * (24 * k + 12) + 20, y), "1x", font=FS, fill=INK)
    y += 18
    labelled(on(BG, strip([me[o] for o in ORDER], k, 12)), 16, y, k)
    x1 = 16 + 8 * (24 * k + 12) + 20
    im.alpha_composite(strip([me[o] for o in ORDER], 1, 6), (x1, y + 10))
    im.alpha_composite(strip([me[o] for o in ORDER], 2, 8), (x1, y + 44))
    d.text((x1, y + 98), "(and 2x)", font=FS, fill=DIM)
    y += 24 * k + 30

    d.text((16, y), "Base: %s (SEGA, reference only, never shipped): 4x" % c["base_name"], font=FS, fill=INK)
    y += 18
    labelled(on(BG, strip(base, k, 12)), 16, y, k)
    y += 24 * k + 30

    sc = scene(me, hr)
    d.text((16, y), "Beside %s (approved), on the game's grass and cobble: 1x, and 3x (about the phone's 2.6x)" % hr_name(c["hero"]),
           font=FS, fill=INK)
    y += 18
    im.alpha_composite(sc, (16, y))
    im.alpha_composite(sc.resize((sc.width * 3, sc.height * 3), Image.NEAREST), (16 + sc.width + 24, y))
    d.text((16, y + sc.height + 4), "hero, then: down A, right A,", font=FS, fill=DIM)
    d.text((16, y + sc.height + 20), "up A, left A, hero, down B, hero", font=FS, fill=DIM)
    y += sc.height * 3 + 20

    d.text((16, y), "Design sources", font=FS, fill=INK)
    y += 18
    x = 16
    for p in c["images"]:
        if os.path.exists(p):
            t = thumb(p, 150)
            im.alpha_composite(on((200, 200, 200, 255), t), (x, y))
            x += t.width + 10
    if not c["images"]:
        d.text((x, y + 4), "(no art of this character exists)", font=FS, fill=DIM)
    ty = y + (160 if c["images"] else 26)
    for line in c["sources"]:
        d.text((16, ty), line, font=mfont, fill=INK)
        ty += 15
    y = ty + 14

    # measure table and the base overlap
    with tempfile.TemporaryDirectory() as tmp:
        strip_path = os.path.join(tmp, "%s-map.png" % c["module"].replace("_", "-"))
        G.strip([fr[o] for o in ORDER], mod.PAL).save(strip_path)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            M.report([strip_path])
    lines = [l for l in buf.getvalue().split("\n")[2:] if l.strip()]
    lines = ["measure.py (a check, not a score)"] + lines + [""] + overlap_lines([me[o] for o in ORDER], base)
    for line in lines:
        d.text((16, y), line, font=mfont, fill=INK)
        y += 15
    im = im.crop((0, 0, W, y + 16))
    os.makedirs(SHEETS, exist_ok=True)
    out = os.path.join(SHEETS, "townsfolk-%s.png" % cid)
    im.save(out)
    return out, lines


def hr_name(h):
    return {"lyra": "Lyra", "rooker": "Rooker", "azrael": "Azrael", "thump": "Thump", "vicas": "Vicas"}[h]


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    ids = list(CHARS) if "--all" in sys.argv else args
    for cid in ids:
        out, lines = build_sheet(cid)
        print("wrote", out)
        if "-q" not in sys.argv:
            print("\n".join(lines))
