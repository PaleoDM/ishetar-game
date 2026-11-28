"""Review sheets for Q-27, Chapter 1's characters redrawn to the user's own sprites from the original game
(`Archive/Ishetar Web Game/Art Assets/Monster Sprites/`, four views each). One character per sheet: the SF2 base
(pose, proportions and walk only, D-103), our 8 frames at 4x, 2x and 1x, the character beside an approved hero on
the game's grass and cobble at 1x and 3x, the user's four views, the measure table and the base overlap.

    python3 -I present_ch1.py pelor     ->  ishetar/.snaps/art/map/ch1-pelor.png
    python3 -I present_ch1.py --all

Bases are read at run time from the local reference sheets (art-reference/sf2/, outside git) and only shown for
comparison. A base on an SF2 enemy sheet is its map-size frames (present_mon.enemy_frames), put in SF2 order by
the entry's `order`: indices into those frames, with "m" for a mirrored one; an entry with no SF2 base (the chest)
has `base` None. An entry's `pal` names another
palette in its module (a variant on the same pixels), and its `build` the arguments for the module's build() (a
pass: Quetzi's A and B). `--ab quetzi quetzi-B` writes one sheet with both side by side (ch1-quetzi-AB.png). Everything else comes from present_townsfolk.py (read only).
"""
import contextlib
import importlib
import io
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import grid as G  # noqa: E402
import present_mon as PM  # noqa: E402
import present_townsfolk as PT  # noqa: E402

ORDER, LABELS, BG, INK, DIM = PT.ORDER, PT.LABELS, PT.BG, PT.INK, PT.DIM
SHEETS = PT.SHEETS

CHARS = {
    "pelor": {
        "name": "Pelor's statue", "module": "ch1_pelor", "orig": "Pelor", "hero": "lyra",
        "base": ("enemy", "golem", [2, 3, "4m", "5m", 4, 5, 0, 1]), "base_name": "the golem (enemies), map-size frames",
        "note": "The statue at Pelor's shrine in town: a sandstone figure with no head, a stone brazier on its shoulders "
                "full of Pelor's fire; gold suns on the pauldrons and the breast, a four-point star on the back, a "
                "tabard, fists at its sides, a square plinth. A statue doesn't walk: frame B is the fire's second "
                "flicker and the stone holds still.",
    },
    "lemure": {
        "name": "Lemure", "module": "ch1_lemure", "orig": "Lemure", "hero": "rooker",
        "base": ("enemy", "mud-man", [2, 3, "4m", "5m", 4, 5, 0, 1]), "base_name": "the mud man (enemies), map-size frames",
        "note": "A shambling mound of brown devil-flesh: a hump of a head with a melting face (two hollow eyes drooping "
                "at their outer corners, a moaning open mouth), sloped shoulders, long arms hanging away from the body "
                "with clawed hands, a lumpy mass spreading to the ground like a skirt. The walk: the mound bobs and its "
                "base ripples.",
    },
    "imp": {
        "name": "Imp", "module": "ch1_imp", "orig": "Imp", "hero": "thump",
        "base": ("npcs", 195, 224, 350, 430), "base_name": "the fairy (the NPC sheet, band 4)",
        "note": "A small hovering devil with pale teal skin: a big bald head, long pointed ears swept out from its "
                "sides, yellow eyes with black pupils under a wicked brow, a wide toothy grin, a skinny body, clawed "
                "hands, dangling legs, two pairs of insect wings in white with lavender veins. It flies: its shadow "
                "lies apart on the ground. The walk: it bobs 1 px and its wings beat.",
    },
    "spined-devil": {
        "name": "Spined devil", "module": "ch1_spined_devil", "orig": "Spined Devil", "hero": "azrael",
        "base": ("enemy", "lesser-demon", [2, 3, "4m", "5m", 4, 5, 0, 1]), "base_name": "the lesser demon (enemies), map-size frames",
        "note": "A crouching red devil: big curved horns of bone, glowing yellow eyes, pointed ears, a fanged mouth, "
                "dark maroon bat wings spread behind it, spines of bone at its shoulders and down its back, clawed hands "
                "and feet, a long tail ending in a barb.",
    },
    "ogre-club": {
        "name": "Ogre (club)", "module": "ch1_ogre_club", "orig": "Ogre Club", "hero": "rooker",
        "base": ("enemy", "cyclops", [2, 3, "4m", "5m", 4, 5, 0, 1]), "base_name": "the cyclops (enemies), map-size frames",
        "note": "A hulking olive-green ogre: a big bald head with small pointed ears, a heavy brow, small eyes, a broad "
                "nose, an underbite with two tusks; leather pads on both shoulders and a strap across the bare chest; "
                "a belt with an iron buckle, a leather kilt, bracers, bare feet; a great wooden club over its shoulder.",
    },
    "ogre-crossbow": {
        "name": "Ogre (crossbow)", "module": "ch1_ogre_crossbow", "orig": "Ogre Crossbow", "hero": "rooker",
        "base": ("enemy", "cyclops", [2, 3, "4m", "5m", 4, 5, 0, 1]),
        "base_name": "the cyclops (enemies), via the club ogre's body",
        "note": "The club ogre's hulk, olive-green and bald with its tusks: a leather pad on its right shoulder and a "
                "steel pauldron on its left, the strap across its chest, bolt pouches on its belt, the leather kilt; "
                "a heavy crossbow across its belly in both hands, the prod bowed at the front end.",
    },
    "ogre-mage": {
        "name": "Ogre mage", "module": "ch1_ogre_mage", "orig": "Ogre Mage", "hero": "rooker",
        "base": ("enemy", "cyclops", [2, 3, "4m", "5m", 4, 5, 0, 1]),
        "base_name": "the cyclops (enemies), via the club ogre's body",
        "note": "The club ogre's hulk with blue-grey skin, longer pointed ears and tusks: layered rust leather over its "
                "shoulders and chest, a scarf with a necklace of fangs, a belt with pouches and a gold buckle, a long "
                "dark grey skirt in tatters with a leather flap, bare feet; a tall wooden staff with a gold claw "
                "holding a glowing pale blue orb.",
    },
    "divine-wisp": {
        "name": "Divine wisp", "module": "ch1_divine_wisp", "orig": "Divine Wisp", "hero": "lyra",
        "base": ("enemy", "gizmo", [1, 2, "3m", "4m", 3, 4, 5, 6]), "base_name": "the gizmo (enemies), map-size frames",
        "note": "A floating spirit of light: a glowing round core with two small eyes, flames curling up from its crown "
                "and out at its sides, long tendrils trailing below, white and gold fading to a pale blue-grey; its "
                "shadow lies apart on the ground. The drift: it bobs 1 px, its flames flicker and its tendrils sway.",
    },
    "divine-wisp-dark": {
        "name": "Divine wisp, dark", "module": "ch1_divine_wisp", "pal": "DARK_PAL", "orig": "Divine Wisp Dark",
        "hero": "lyra", "base": ("enemy", "gizmo", [1, 2, "3m", "4m", 3, 4, 5, 6]),
        "base_name": "the gizmo (enemies), map-size frames",
        "note": "The divine wisp's dark twin: the same pixels in cold blue and slate, its eyes lit.",
    },
    "death-dog": {
        "name": "Death dog", "module": "ch1_death_dog", "orig": "Death Dog", "hero": "thump",
        "base": ("enemy", "cerberus", [2, 3, "4m", "5m", 4, 5, 0, 1]), "base_name": "the cerberus (enemies), map-size frames",
        "note": "A hulking two-headed wolf of charcoal hide cracked with smouldering orange, filling the frame: heavy "
                "shoulders over a deep chest, thick necks, the heads held low and forward with long jaws open on their "
                "fangs and dripping bright venom, yellow-green eyes, a gold ornament on its chest, a body tapering to "
                "the hips, sturdy legs, a long thin tail. In profile the far head rides behind the near one, a tone "
                "darker.",
    },
    "hell-hound": {
        "name": "Hell hound", "module": "ch1_hell_hound", "orig": "Hell Hound", "hero": "thump",
        "base": ("enemy", "hell-hound", [2, 3, "4m", "5m", 4, 5, 0, 1]),
        "base_name": "the hell hound (enemies), via the death dog's body",
        "note": "A black hound, the death dog's hulking body with one head: lava glowing through the cracks in its hide, "
                "ember eyes, a collar of gold spikes with a glowing pendant at its throat, its tail burning at the tip, "
                "fire spilling from its jaws in profile.",
    },
    "vessan": {
        "name": "Vessan", "module": "ch1_vessan", "orig": "Vessan", "hero": "azrael",
        "base": ("map", "chaz", 0), "base_name": "Chaz (the robed wizard), row 0",
        "note": "The celestial champion who rotted alone at the Oracle's Shrine: a ring of icy thorns floating over his "
                "head, long silver-white hair swept back, long pointed ears, dead blue-grey skin, eyes of white light; "
                "a ragged charcoal robe with a deep cowl, a rope belt, bare blue hands and feet. The halo floats and "
                "holds still through the walk. Pass 1 (npc_vessan.py) was the PM's guess and is kept as a record.",
    },
    "meris": {
        "name": "Meris", "module": "ch1_meris", "orig": "Meris", "hero": "lyra",
        "base": ("map", "town-folk", 3), "base_name": "town folk (the young woman), row 3",
        "note": "A young Caldrow mother carrying her infant Ellie: brown hair pinned up in a bun with a loose strand at "
                "each cheek, a cream blouse with puffed sleeves, a brown dress and bodice, a white apron tied at the "
                "back, brown shoes; the baby in white swaddling cradled in her arms. Pass 1 (npc_meris.py) was the "
                "PM's guess and is kept as a record.",
    },
    "quetzi": {
        "name": "Quetzi, pass A", "module": "ch1_quetzi", "orig": "Quetzi", "hero": "lyra", "build": {"version": "A"},
        "base": ("enemy", "hydra", [2, 3, "4m", "5m", 4, 5, 0, 1]), "base_name": "the hydra (enemies), map-size frames",
        "note": "Pass A, the first: a feathered serpent, its teal scales coiled wide on the ground in three loops with "
                "the tail curling up, a cream belly up the front of its slim rising neck, a dragon's head with a crest "
                "of small gold horns and yellow eyes, golden wings of feathers spread behind it, yellow fading to "
                "orange and red at the tips. The sway: the neck, head and wings rise 1 px while the coils stay.",
    },
    "quetzi-B": {
        "name": "Quetzi, pass B", "module": "ch1_quetzi", "orig": "Quetzi", "hero": "lyra", "build": {"version": "B"},
        "base": ("enemy", "hydra", [2, 3, "4m", "5m", 4, 5, 0, 1]), "base_name": "the hydra (enemies), map-size frames",
        "note": "Pass B, upright (the PM's note on A): the body rises tall and thick from a compact base of teal coils, "
                "a broad cream belly up its front, small hands at its chest, the head high with its gold crest and "
                "yellow eyes, bigger golden wings spread behind the upper body. The same sway.",
    },
    "treasure-chest": {
        "name": "Treasure chest", "module": "ch1_treasure_chest", "orig": "Treasure Chest", "hero": "vicas",
        "base": None, "base_name": "no SF2 chest is among the references; drawn at the frame's scale",
        "note": "A wooden chest with a domed lid, its planks grained, bound in iron: straps over its corners and lid, a "
                "band along the lid's seam and one round its foot, an iron lock plate with a keyhole on the front, "
                "hinge plates at the back. It doesn't walk: frame B is the same chest with a glint on its iron.",
    },
}


def base_images(spec):
    if spec is None:
        return []
    if spec[0] != "enemy":
        return PT.base_images(spec)
    fs = PM.enemy_frames(spec[1])
    out = []
    for i in spec[2]:
        if isinstance(i, str):
            out.append(fs[int(i[:-1])].transpose(Image.FLIP_LEFT_RIGHT))
        else:
            out.append(fs[i])
    return out


def build_sheet(cid):
    c = CHARS[cid]
    mod = importlib.import_module(c["module"])
    fr = mod.build(**c.get("build", {}))
    pal = getattr(mod, c.get("pal", "PAL"))
    me = {k: G.to_image(fr[k], pal) for k in ORDER}
    base = base_images(c["base"])
    hr = PT.hero(c["hero"])
    mfont = PT.mono()
    W = 1640
    im = Image.new("RGBA", (W, 1700), BG)
    d = ImageDraw.Draw(im)
    y = 14
    based = ("Base: Shining Force II %s (pose, proportions and walk only)" % c["base_name"]) if c["base"] else \
        ("No base: %s" % c["base_name"])
    d.text((16, y), "%s map sprite, Q-27 (24x24, the heroes' frame order), drawn to the user's own sprite. %s"
           % (c["name"], based), font=PT.F, fill=INK)
    y += 26
    line = ""
    for w in c["note"].split():
        if len(line) + len(w) > 190:
            d.text((16, y), line, font=PT.FS, fill=DIM)
            y += 17
            line = ""
        line += w + " "
    d.text((16, y), line, font=PT.FS, fill=DIM)
    y += 26

    def labelled(img, x, yy, k, gap=12):
        im.alpha_composite(img, (x, yy))
        for i, l in enumerate(LABELS):
            d.text((x + i * (24 * k + gap), yy + 24 * k + 3), l, font=PT.FS, fill=DIM)

    k = 4
    x1 = 16 + 8 * (24 * k + 12) + 20
    d.text((16, y), "%s, ours: 4x" % c["name"], font=PT.FS, fill=INK)
    d.text((x1, y), "1x", font=PT.FS, fill=INK)
    y += 18
    labelled(PT.on(BG, PT.strip([me[o] for o in ORDER], k, 12)), 16, y, k)
    im.alpha_composite(PT.strip([me[o] for o in ORDER], 1, 6), (x1, y + 10))
    im.alpha_composite(PT.strip([me[o] for o in ORDER], 2, 8), (x1, y + 44))
    d.text((x1, y + 98), "(and 2x)", font=PT.FS, fill=DIM)
    y += 24 * k + 30

    if base:
        d.text((16, y), "Base: %s (SEGA, reference only, never shipped): 4x" % c["base_name"], font=PT.FS, fill=INK)
        y += 18
        labelled(PT.on(BG, PT.strip(base, k, 12)), 16, y, k)
        y += 24 * k + 30
    else:
        d.text((16, y), "Base: none (%s)" % c["base_name"], font=PT.FS, fill=INK)
        y += 30

    sc = PT.scene(me, hr)
    d.text((16, y), "Beside %s (approved), on the game's grass and cobble: 1x, and 3x (about the phone's 2.6x)"
           % PT.hr_name(c["hero"]), font=PT.FS, fill=INK)
    y += 18
    im.alpha_composite(sc, (16, y))
    im.alpha_composite(sc.resize((sc.width * 3, sc.height * 3), Image.NEAREST), (16 + sc.width + 24, y))
    d.text((16, y + sc.height + 4), "hero, then: down A, right A,", font=PT.FS, fill=DIM)
    d.text((16, y + sc.height + 20), "up A, left A, hero, down B, hero", font=PT.FS, fill=DIM)
    y += sc.height * 3 + 20

    d.text((16, y), "The user's own sprite (Art Assets/Monster Sprites/%s *.png): South, East, North, West" % c["orig"],
           font=PT.FS, fill=INK)
    y += 18
    x = 16
    for p in PT.orig(c["orig"]):
        t = PT.thumb(p, 220)
        im.alpha_composite(PT.on((200, 200, 200, 255), t), (x, y))
        x += t.width + 10
    y += 236

    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "%s-map.png" % c["module"].replace("_", "-"))
        G.strip([fr[o] for o in ORDER], pal).save(path)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            PT.M.report([path])
    lines = [l for l in buf.getvalue().split("\n")[2:] if l.strip()]
    lines = ["measure.py (a check, not a score)"] + lines
    if base:
        lines += [""] + PT.overlap_lines([me[o] for o in ORDER], base)
    for line in lines:
        d.text((16, y), line, font=mfont, fill=INK)
        y += 15
    im = im.crop((0, 0, W, y + 16))
    os.makedirs(SHEETS, exist_ok=True)
    out = os.path.join(SHEETS, "ch1-%s.png" % cid)
    im.save(out)
    return out, lines


def ab_sheet(ida, idb):
    """Two passes of one character side by side: each one's 8 frames at 4x, 2x and 1x, and both beside the hero on
    the game's grass and cobble at 1x and 3x; the user's four views once, under them."""
    rows = []
    for cid in (ida, idb):
        c = CHARS[cid]
        mod = importlib.import_module(c["module"])
        fr = mod.build(**c.get("build", {}))
        pal = getattr(mod, c.get("pal", "PAL"))
        rows.append((c, {k: G.to_image(fr[k], pal) for k in ORDER}))
    hr = PT.hero(rows[0][0]["hero"])
    W = 1640
    im = Image.new("RGBA", (W, 1800), BG)
    d = ImageDraw.Draw(im)
    y = 14
    d.text((16, y), "%s and %s, side by side (24x24, the heroes' frame order)" % (rows[0][0]["name"], rows[1][0]["name"]),
           font=PT.F, fill=INK)
    y += 30
    k = 4
    for c, me in rows:
        line = ""
        for w in c["note"].split():
            if len(line) + len(w) > 190:
                d.text((16, y), line, font=PT.FS, fill=DIM)
                y += 17
                line = ""
            line += w + " "
        d.text((16, y), line, font=PT.FS, fill=DIM)
        y += 20
        x1 = 16 + 8 * (24 * k + 12) + 20
        d.text((16, y), "%s: 4x" % c["name"], font=PT.FS, fill=INK)
        d.text((x1, y), "1x, and 2x", font=PT.FS, fill=INK)
        y += 18
        im.alpha_composite(PT.on(BG, PT.strip([me[o] for o in ORDER], k, 12)), (16, y))
        for i, l in enumerate(LABELS):
            d.text((16 + i * (24 * k + 12), y + 24 * k + 3), l, font=PT.FS, fill=DIM)
        im.alpha_composite(PT.strip([me[o] for o in ORDER], 1, 6), (x1, y + 10))
        im.alpha_composite(PT.strip([me[o] for o in ORDER], 2, 8), (x1, y + 44))
        y += 24 * k + 30
    d.text((16, y), "Beside %s (approved), on the game's grass and cobble, 1x and 3x: pass A on top, pass B under it"
           % PT.hr_name(rows[0][0]["hero"]), font=PT.FS, fill=INK)
    y += 18
    for c, me in rows:
        sc = PT.scene(me, hr)
        im.alpha_composite(sc, (16, y))
        im.alpha_composite(sc.resize((sc.width * 3, sc.height * 3), Image.NEAREST), (16 + sc.width + 24, y))
        d.text((16, y + sc.height + 4), c["name"], font=PT.FS, fill=DIM)
        y += sc.height * 3 + 12
    d.text((16, y), "The user's own sprite (Art Assets/Monster Sprites/%s *.png): South, East, North, West"
           % rows[0][0]["orig"], font=PT.FS, fill=INK)
    y += 18
    x = 16
    for p in PT.orig(rows[0][0]["orig"]):
        t = PT.thumb(p, 220)
        im.alpha_composite(PT.on((200, 200, 200, 255), t), (x, y))
        x += t.width + 10
    y += 236
    im = im.crop((0, 0, W, y))
    os.makedirs(SHEETS, exist_ok=True)
    out = os.path.join(SHEETS, "ch1-%s-AB.png" % ida)
    im.save(out)
    return out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if "--ab" in sys.argv:
        print("wrote", ab_sheet(*args[:2]))
        sys.exit()
    for cid in (list(CHARS) if "--all" in sys.argv else args):
        out, lines = build_sheet(cid)
        print("wrote", out)
        if "-q" not in sys.argv:
            print("\n".join(lines))
