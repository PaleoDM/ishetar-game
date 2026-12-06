"""Shared helpers for Chapter 3's attack-scene sprites (96x96; DRAFTS, not exported or wired, D-422). Each creature is
ch3_<id>.py; `python3 -I ch3_bkit.py <id> ...` writes its review sheet to .snaps/art/ch3/ch3-<id>-battle-pass<N>.png.

The creatures (D-431, D-432, D-436 to D-439) are fae, with no painting of the user's: each is drawn from its approved
map sprite (D-446; tools/art-map/mon_<id>.py: the same build, colours, gear and silhouette), and the SF2 enemy its map
sprite was drawn on gives only the scale and the stance (battle-sprite-grammar.md, Method; D-172). The witches come
after, from the user's paintings (D-172, D-447).

The method is Chapter 2's (ch2_kit.py, read only and reused here): every mass a hand-placed polygon or ellipse filled
flat in one tone, every lump, crease, highlight and claw placed by hand, each part laid with its own ink ring where it
covers another, SF2's 1 px outline and the drop shadow. Facing right, as SF2's enemies stand; the export mirrors it.
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402,F401
import ch2_kit as K2  # noqa: E402
from ch2_kit import over, part, stroke, patch, lump, dotted, finish, polyline, map_views  # noqa: E402,F401

GAME = K2.GAME
SHEETS = os.path.join(GAME, ".snaps", "art", "ch3")
ENEMIES = K2.ENEMIES

# art id -> (battle module, map module, the SF2 base's name, pass[, the user's painting]); with a painting, it leads
# (D-172) and the map sprite shows the body the painting doesn't
PAINTINGS = os.path.join(HERE, "..", "art-portrait", "paintings")
CHARS = {
    "redcap": ("ch3_redcap", "mon_redcap", "the dark dwarf (enemies/dark-dwarf.png)", 1),
    "sprite": ("ch3_sprite", "mon_sprite", "the harpy (enemies/harpy.png)", 1),
    "dryad": ("ch3_dryad", "mon_dryad", "the witch (enemies/witch.png)", 2),
    "faerie-dragon": ("ch3_faerie_dragon", "mon_faerie_dragon", "the wyvern (enemies/wyvern.png)", 1),
    "quickling": ("ch3_quickling", "mon_quickling", "the goblin (enemies/goblin.png)", 1),
    "sylvarie": ("ch3_sylvarie", "npc_sylvarie", "the dark madam (enemies/dark-madam.png)", 3, "sylvarie.png"),
    "solara": ("ch3_solara", "npc_solara", "the high priest (enemies/high-priest.png)", 2, "solara.png"),
    "greensong": ("ch3_greensong", "npc_greensong", "the dark cleric (enemies/dark-cleric.png)", 2, "greensong.png"),
    "azirssa": ("ch3_azirssa", "npc_azirssa", "the evil bishop (enemies/evil-bishop.png)", 2, "azirssa.png"),
    "morgana": ("ch3_morgana", "npc_morgana", "the wizard (enemies/wizard.png)", 2, "morgana.png"),
}


def mv(pts, o):
    return [(x + o[0], y + o[1]) for x, y in pts]


def x_at(line, y):
    """Where a hand-drawn fold line crosses row y (None above or below it)."""
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        if min(ay, by) <= y <= max(ay, by):
            return ax if ay == by else ax + (y - ay) * (bx - ax) / (by - ay)
    return None


def drape(pts, folds, top, bottom, ramp=("W", "R", "r", "t"), ink_from=(), deep_right=0.12, hem=None, grad=0.38,
          lift=0.12, shadow=(), grain=True):
    """Cloth lit from the upper left, shaded by hand-placed folds (Sylvarie's pass 2 method, for any cloth). `ramp` is
    its four tones, light to deep. Each fold is a valley: right of it the cloth turns to the light (lit, then its
    ridge), then away from it (shade, deepest just before the next valley). The cloth darkens toward its foot and on
    its far (right) side; a checker grains it where one shade turns into the next. A fold's line is the deep tone, or
    ink below `ink_from[i]`; `hem` notches the bottom row where each fold ends; `shadow` is where something laid over
    it casts its shade (one step darker)."""
    hi, mid, lo, deep = ramp
    darker = {hi: mid, mid: lo, lo: deep, deep: deep}
    g = B.new()
    body = B.poly_pts(pts)
    rows = {}
    for x, y in body:
        rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        xl, xr = min(xs), max(xs)
        cuts = sorted(c for c in (x_at(f, y) for f in folds) if c is not None and xl < c < xr)
        bounds = [xl - 0.5] + cuts + [xr + 0.5]
        down = lift - grad * (y - top) / max(1, bottom - top)
        for x in xs:
            i = max(j for j in range(len(bounds) - 1) if bounds[j] <= x + 0.01)
            a, b = bounds[i], bounds[i + 1]
            u = (x - a) / max(1.0, b - a)
            v = (0.82 if u < 0.18 else 1.0 if u < 0.5 else 0.66 if u < 0.76 else 0.42) + down
            if i == 0:
                v += 0.06
            if i == len(bounds) - 2:
                v -= deep_right
            if grain:
                v += 0.05 if (x + y) % 2 else -0.05
            g[y][x] = hi if v >= 0.95 else mid if v >= 0.6 else lo if v >= 0.36 else deep
    for n, f in enumerate(folds):
        lim = ink_from[n] if n < len(ink_from) else 999
        for (ax, ay), (bx, by) in zip(f, f[1:]):
            for x, y in B.line_pts(ax, ay, bx, by):
                if (x, y) in body:
                    g[y][x] = "#" if y >= lim else deep
    for sh in shadow:
        for x, y in B.poly_pts(sh) & body:
            g[y][x] = darker.get(g[y][x], g[y][x])
    if hem is not None:
        for f in folds:
            x = x_at(f, hem)
            if x is not None and (round(x), hem) in body:
                g[hem][round(x)] = "."
    return g


def run(name, frames, pal):
    K2.run("ch3-" + name, frames, pal)


def sheet(cid):
    from PIL import Image, ImageDraw
    import ch1_present as P
    import measure as Mz
    import sheets as S
    modname, mapname, base_name, pss = CHARS[cid][:4]
    painting = CHARS[cid][4] if len(CHARS[cid]) > 4 else None
    mod = importlib.import_module(modname)
    fr = mod.frames()
    ours = {k: B.to_image(g, mod.PAL) for k, g in fr.items()}
    F, FS, MF = P.font(18), P.font(13), P.mono()
    W = 1700
    im = Image.new("RGBA", (W, 2600), P.BG)
    d = ImageDraw.Draw(im)
    y = 14
    d.text((16, y), "Chapter 3: %s%s's attack-scene sprite, pass %d (DRAFT, not wired; 96x96, facing right as SF2's "
                    "enemies, the export mirrors it)." % ("" if painting else "the ", mod.NAME, pss), font=F, fill=P.INK)
    y += 24
    d.text((16, y), "Design: %s. Base: SF2 %s (scale and stance only)" % (
        "the user's painting (D-172), the body from her approved map sprite" if painting else
        "its approved map sprite", base_name), font=F, fill=P.INK)
    y += 26
    for line in getattr(mod, "NOTE", []):
        d.text((16, y), line, font=FS, fill=P.DIM)
        y += 16
    y += 6
    d.text((16, y), "Ours, 3x: " + ", ".join(ours), font=FS, fill=P.INK)
    d.text((16 + len(ours) * 300 + 20, y), "1x, and mirrored as the game shows it", font=FS, fill=P.INK)
    y += 18
    x = 16
    for o in ours.values():
        im.alpha_composite(P.on(o, 3), (x, y))
        x += 300
    x += 20
    for o in ours.values():
        im.alpha_composite(P.on(o, 1), (x, y))
        im.alpha_composite(P.on(o.transpose(Image.FLIP_LEFT_RIGHT), 1), (x, y + 104))
        x += 104
    y += 300
    if painting:
        d.text((16, y), "The design source: the user's painting (tools/art-portrait/paintings/%s; it leads, D-172), and "
               "the approved map sprite (tools/art-map/%s.py) for the body the painting doesn't show: down, right, up "
               "at 6x" % (painting, mapname), font=FS, fill=P.INK)
    else:
        d.text((16, y), "The design source: the approved map sprite (tools/art-map/%s.py, D-446): down, right, up at 6x"
               % mapname, font=FS, fill=P.INK)
    y += 18
    x = 16
    ph = 0
    if painting:
        pim = Image.open(os.path.join(PAINTINGS, painting)).convert("RGBA")
        pim = pim.resize((round(pim.width * 240 / pim.height), 240), Image.LANCZOS)
        im.alpha_composite(pim, (x, y))
        x += pim.width + 24
        ph = 240
    for v in map_views(mapname):
        im.alpha_composite(P.on(v, 6), (x, y))
        x += 24 * 6 + 16
    y += max(24 * 6, ph) + 20
    d.text((16, y), "Base: SF2 %s, battle frames %s (SEGA, reference only, never shipped; scale and stance only): 2x" % (
        base_name, ", ".join("%s %d" % (k, v[1]) for k, v in mod.BASE_FRAMES.items())), font=FS, fill=P.INK)
    y += 18
    x = 16
    hmax = 0
    for k, (sh, i) in mod.BASE_FRAMES.items():
        b = S.sprite_image(sh, i)
        im.alpha_composite(P.on(b, 2), (x, y))
        x += b.width * 2 + 20
        hmax = max(hmax, b.height * 2)
    y += hmax + 20
    guesses = getattr(mod, "GUESSES", [])
    if guesses:
        d.text((16, y), "Guesses for the user to confirm", font=FS, fill=(250, 226, 130, 255))
        y += 18
        for line in guesses:
            d.text((16, y), "- " + line, font=FS, fill=(250, 226, 130, 255))
            y += 16
        y += 8
    lines = Mz.report(modname)
    for line in lines:
        d.text((16, y), line, font=MF, fill=P.INK)
        y += 15
    im = im.crop((0, 0, W, y + 16))
    os.makedirs(SHEETS, exist_ok=True)
    out = os.path.join(SHEETS, "ch3-%s-battle-pass%d.png" % (cid, pss))
    im.save(out)
    return out, lines


if __name__ == "__main__":
    for cid in sys.argv[1:]:
        out, lines = sheet(cid)
        print("wrote", out)
        print("\n".join(lines))
