"""Shared helpers for Chapter 2's enemies as 96x96 attack-scene sprites (D-364 to D-378; the first draft of each is
approved by default, D-379). Each enemy is ch2_<id>.py; `python3 -I ch2_kit.py <id>` writes its review sheet.

The design source: no concept art of the user's exists for these twelve (Archive/.../Monster Sprites/ has Chapter 1's
only), so each is drawn from its own approved map sprite (tools/art-map/mon_<id>.py: the same build, colours, gear
and silhouette), and the SF2 enemy named in its BASE_FRAMES gives only the scale and the stance, as Chapter 1's
(battle-sprite-grammar.md, Method; D-172).

The method is ch1_kit.py's: every mass a hand-placed polygon or ellipse filled flat in one tone, every lump, crease,
highlight and claw placed by hand as a shape, a line or a keyed patch, each part laid with its own ink ring where it
covers another (ch1_imp.over), SF2's 1 px outline and the drop shadow. Bones are hand-drawn strokes between joints
chosen by hand (a body tone with a lit edge on the side toward the light and a shaded edge away), and each joint a
hand-placed knob (ch1_kit.lump). No shading by formula, no texture fills. Facing right, as SF2's enemies stand; the
export mirrors every frame to face left.
"""
import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import bgrid as B  # noqa: E402
import ch1_kit as C  # noqa: E402
from ch1_imp import over, polyline, moved  # noqa: E402,F401

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
MAPS = os.path.join(GAME, "tools", "art-map")
SHEETS = os.path.join(GAME, ".snaps", "art", "battle")
ENEMIES = C.ENEMIES
patch = C.patch
lump = C.lump


def part(pts, tone, shapes=(), lines=(), where=None):
    """One part on its own grid: its outline's points chosen by hand, filled flat; then hand-placed shapes, each
    (key, points), filled inside it; then hand-drawn lines, each (key, points), kept to the part (or `where`)."""
    g = B.new()
    body = B.poly_pts(pts)
    B.fill(g, body, tone)
    for k, p in shapes:
        B.fill(g, B.poly_pts(p) & body, k)
    keys = set(where) if where else None
    for k, ln in lines:
        if keys is None:
            for a, b in zip(ln, ln[1:]):
                B.fill(g, set(B.line_pts(a[0], a[1], b[0], b[1])) & body, k)
        else:
            polyline(g, ln, k, where=keys)
    return g


def stroke(pts, w, tone, lit=None, shade=None, g=None):
    """A limb or a shaft as a hand-drawn stroke through the points chosen by hand, w px thick: the body tone, a 1 px
    lit edge on the side toward the light (up, then left) and a 1 px shaded edge on the far side."""
    g = g or B.new()
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        n = math.hypot(dx, dy) or 1
        px, py = -dy / n, dx / n          # a normal; make it point toward the light (up, then left)
        if py > 0 or (py == 0 and px > 0):
            px, py = -px, -py
        h = (w - 1) / 2
        quad = [(ax + px * (h + .5), ay + py * (h + .5)), (bx + px * (h + .5), by + py * (h + .5)),
                (bx - px * (h + .5), by - py * (h + .5)), (ax - px * (h + .5), ay - py * (h + .5))]
        body = B.poly_pts([(x + .5, y + .5) for x, y in quad]) | set(B.line_pts(ax, ay, bx, by))
        B.fill(g, body, tone)
        if lit and w >= 3:
            o = int(round(h))
            B.fill(g, set(B.line_pts(round(ax + px * o), round(ay + py * o), round(bx + px * o), round(by + py * o))), lit)
        if shade and w >= 3:
            o = int(round(h))
            B.fill(g, set(B.line_pts(round(ax - px * o), round(ay - py * o), round(bx - px * o), round(by - py * o))), shade)
    return g


def dotted(g, pts, k, step=2, phase=0, where=None):
    """Dabs placed by hand along a hand-drawn line, every `step` px (the mail's ring glints, a hem's stitching)."""
    i = 0
    for a, b in zip(pts, pts[1:]):
        for x, y in B.line_pts(a[0], a[1], b[0], b[1]):
            if (i + phase) % step == 0 and B.inside(x, y) and (where is None or g[y][x] in where):
                g[y][x] = k
            i += 1
    return g


def finish(g, shadow, y0=89):
    """SF2's single silhouette ring, then the drop shadow under the feet."""
    B.outline(g, colour_only=True)
    B.shadow(g, y0, shadow)
    return g


def run(name, frames, pal):
    """The command line: no arguments writes out/ch2-<name>-battle.png (the poses side by side); a pose name and a
    box (x0 y0 x1 y1) prints that box as ruled ASCII."""
    fr = frames()
    if len(sys.argv) > 1:
        g = fr[sys.argv[1]]
        box = [int(a) for a in sys.argv[2:6]] or [0, 0, B.N - 1, B.N - 1]
        print(B.ascii(g, *box))
        return
    os.makedirs(C.OUT, exist_ok=True)
    p = os.path.join(C.OUT, "ch2-%s-battle.png" % name)
    B.strip([B.to_image(g, pal) for g in fr.values()]).save(p)
    print("wrote", p, "(poses: %s)" % ", ".join(fr))


# ================================================================ the review sheet
# art id -> (battle module, map module, the SF2 base's name)
CHARS = {
    "skeleton-soldier": ("ch2_skeleton_soldier", "mon_skeleton_soldier", "the skeleton (enemies/skeleton.png)"),
    "skeleton-archer": ("ch2_skeleton_archer", "mon_skeleton_archer", "the death archer (enemies/death-archer.png)"),
    "zombie": ("ch2_zombie", "mon_zombie", "the zombie (enemies/zombie.png)"),
    "restless-spirit": ("ch2_restless_spirit", "mon_restless_spirit", "the dark smoke (enemies/dark-smoke.png)"),
    "mocking-reflection": ("ch2_mocking_reflection", "mon_mocking_reflection", "the mist demon (enemies/mist-demon.png)"),
    "wraith": ("ch2_wraith", "mon_wraith", "the reaper (enemies/reaper.png)"),
    "ghoul": ("ch2_ghoul", "mon_ghoul", "the zombie (enemies/zombie.png)"),
    "ghast": ("ch2_ghast", "mon_ghast", "the zombie (enemies/zombie.png)"),
    "lieutenant": ("ch2_lieutenant", "mon_lieutenant", "the skeleton (enemies/skeleton.png)"),
    "shieldbearer": ("ch2_shieldbearer", "mon_shieldbearer", "the skeleton (enemies/skeleton.png)"),
    "torchbearer": ("ch2_torchbearer", "mon_torchbearer", "the skeleton (enemies/skeleton.png)"),
    "erinyes": ("ch2_erinyes", "mon_erinyes", "the harpy queen (enemies/harpy-queen.png)"),
}


def map_views(modname):
    """The approved map sprite's down, right and up views (the design source), read from tools/art-map."""
    sys.path.insert(0, MAPS)
    import grid as G
    m = importlib.import_module(modname)
    fr = m.build()
    return [G.to_image(fr[k], m.PAL).convert("RGBA") for k in ("down_a", "right_a", "up_a")]


def sheet(cid):
    from PIL import Image, ImageDraw
    import ch1_present as P
    import measure as Mz
    import sheets as S
    modname, mapname, base_name = CHARS[cid]
    mod = importlib.import_module(modname)
    fr = mod.frames()
    ours = {k: B.to_image(g, mod.PAL) for k, g in fr.items()}
    F, FS, MF = P.font(18), P.font(13), P.mono()
    W = 1700
    im = Image.new("RGBA", (W, 2200), P.BG)
    d = ImageDraw.Draw(im)
    y = 14
    d.text((16, y), "%s attack-scene sprite, first draft (96x96, facing right as SF2's enemies; the export mirrors it). "
                    "Design: its approved map sprite. Base: SF2 %s (scale and stance only)" % (mod.NAME, base_name),
           font=F, fill=P.INK)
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
    d.text((16, y), "The design source: the approved map sprite (tools/art-map/%s.py, D-379): down, right, up at 6x" % mapname,
           font=FS, fill=P.INK)
    y += 18
    x = 16
    for v in map_views(mapname):
        im.alpha_composite(P.on(v, 6), (x, y))
        x += 24 * 6 + 16
    y += 24 * 6 + 20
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
    lines = Mz.report(modname)
    for line in lines:
        d.text((16, y), line, font=MF, fill=P.INK)
        y += 15
    im = im.crop((0, 0, W, y + 16))
    os.makedirs(SHEETS, exist_ok=True)
    out = os.path.join(SHEETS, "ch2-%s-battle.png" % cid)
    im.save(out)
    return out, lines


if __name__ == "__main__":
    for cid in sys.argv[1:]:
        out, lines = sheet(cid)
        print("wrote", out)
        print("\n".join(lines))
