"""Review sheet for a monster's attack-scene sprite (an original design, facing right): the frames at 4x, 2x and 1x
beside an SF2 enemy's battle sprite for size, the approved map sprite (and an old portrait where there is one), and
measure.py's table with the overlap against that reference.

    python3 -I present_mon.py imp     ->  ishetar/.snaps/art/battle/mon-imp-battle-pass1.png

The reference frames and the design sources are read at run time and only shown for comparison; the sheet lives in
.snaps/ (outside git).
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import bgrid as B  # noqa: E402
import measure as M  # noqa: E402
import mkit as K  # noqa: E402
from present import font, framed, BG, INK, DIM, GAME, ROOT  # noqa: E402

MAP = os.path.join(GAME, "tools", "art-map", "out")
PORTRAITS = os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets", "Monster Portraits")

# module: (id, map sprite file, old portrait or None, title, note)
MONSTERS = {
    "lemure": ("lemure", "mon-lemure-map.png", None, "Lemure",
               "A slumped bell of molten flesh, head and body in one, melting into a puddle; eye pits with hot glints and a drooping mouth; "
               "rolls and pocks, drips, hot cracks of glow. Attack (lemure-fist): the mass lurches toward the heroes, the near stub thrown as a fist."),
    "imp": ("imp", "mon-imp-map.png", None, "Imp",
            "A small flying devil hovering over a detached shadow: crimson bat wings, a round red head with swept-back bone horns, yellow eyes, a fanged grin, "
            "a pot belly, dangling clawed legs, the tail and stinger. Attack (imp-sting): a dive, the tail whipped over its back to drive the stinger down. "
            "Cast (fire spit): reared on raised wings, jaws wide, a ball of fire."),
    "spined_devil": ("spined-devil", "mon-spined-devil-map.png", None, "Spined devil",
                     "Grounded, hunched and long-armed on digitigrade legs, a fan of banded bone quills rising behind it into a spiked crown, horns hooked forward, "
                     "a jowl frill, forearm spines, a spiked tail (the imp flies on bat wings; this one stands and bristles). "
                     "Attack (volley): lunging, the near arm flung forward, the mantle flared, three quills in flight."),
    "death_dog": ("death-dog", "mon-death-dog-map.png", None, "Death dog",
                  "A lean, mangy two-headed hound in dun fur on the hounds' shared body: the second head higher and further back on one thick neck, torn ears laid back, "
                  "red eyes, pink gums, fangs and green drool, the ribs showing, sores, ragged tufts along the back and tail. Attack (death-dog-bite): the pounce, both jaws wide."),
    "hellhound": ("hellhound", "mon-hellhound-map.png", None, "Hellhound",
                  "A heavy black hound on the hounds' shared body (heavier than the death dog): one big blunt head with a furnace in its throat, a red eye with a hot pupil, "
                  "a crest of flames standing off its spine, a burning tail tip, embers. Attack (hellhound-bite and -breath in one key frame): braced low, jaws wide, the furnace let out."),
    "divine_wisp": ("divine-wisp", "mon-divine-wisp-map.png", None, "Divine wisp",
                    "A spark of Vessan's rotten divinity floating over a detached shadow: light banded inward from Vessan's blue at the rim through tarnished and pale gold "
                    "to a flickering white core with two dark eyes, tongues of flame off its rim, the rot clinging to its lower edge in crust and drips, motes. "
                    "Attack (divine-wisp-touch): a comet darting at the heroes, eyes narrowed. Cast (divine-wisp-mend): it flares in spokes of light, eyes closed, motes rising."),
    "ogre": ("ogre", "mon-ogre-map.png", None, "Branded ogre",
             "A hunched brute in olive-tan hide: the small head thrust forward low on huge shoulders, a heavy lit brow over small hard eyes, tusks, a topknot; "
             "the gold celestial brand (a sunburst) on its near shoulder and the red infernal sigil on its far one; a hide loincloth with a ragged hem and a rope belt; "
             "a knotted club. Attack (ogre-club): the two-handed swing brought down at the heroes, the body twisted into it."),
    "vessan": ("vessan", "npc-vessan-map.png", "Vessan Portrait.png", "Vessan (B3 boss)",
               "A gaunt celestial left alone so long he rotted: dead pale-blue skin, long dark hair, a pointed ear, eyes of light, the broken tarnished halo, "
               "a tattered charcoal robe hanging open at the front over a darker robe, its hood down, gold trim, rot stains; one hand raised and glowing. "
               "Attack (vessan-strike): a lunge, claws of light. Cast (vessan-judgment, vessan-nova): both arms raised, the halo blazing."),
}


def main(mod):
    mid, mapfile, portrait, title, note = MONSTERS[mod]
    m = importlib.import_module(mod)
    fr = m.frames()
    names = list(fr)
    ims = [B.to_image(fr[k], m.PAL) for k in names]
    refs = [K.ref_frame(*m.REF_FRAMES[k]) for k in names]
    rnames = ["%s %s %d" % (k, m.REF_FRAMES[k][0].replace(K.ENEMIES, ""), m.REF_FRAMES[k][1]) for k in names]
    lines = M.report(mod)
    B.strip(ims).save(os.path.join(HERE, "out", "%s-battle.png" % mod))

    F, FS, FM = font(20), font(14), font(12, mono=True)
    W, H = 1900, 1800
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    x0, y = 24, 12
    d.text((x0, y), "%s attack-scene sprite, pass 1: an original design (D-103), 96x96, facing right toward the heroes, front three-quarters" % title, fill=INK, font=F)
    y += 28
    d.text((x0, y), note, fill=DIM, font=FS)
    y += 26
    d.text((x0, y), "%s, 4x: %s (the feet, or the shadow, stand on row 92)" % (title, ", ".join(names)), fill=INK, font=FS)
    y += 20
    sheet.alpha_composite(framed(ims, 4), (x0, y))
    y += 384 + 14
    d.text((x0, y), "SF2 enemy for size, 4x (SEGA, reference only, not a base, not shipped): " + "; ".join(rnames), fill=INK, font=FS)
    y += 20
    sheet.alpha_composite(framed(refs, 4), (x0, y))
    y += 384 + 14
    d.text((x0, y), "2x: %s (left), the SF2 enemy (right)" % title, fill=INK, font=FS)
    y += 20
    h2 = framed(ims, 2)
    sheet.alpha_composite(h2, (x0, y))
    sheet.alpha_composite(framed(refs, 2), (x0 + h2.width + 40, y))
    y += 192 + 14
    d.text((x0, y), "1x: %s, the SF2 enemy; %s on dark and light grounds" % (title, title), fill=INK, font=FS)
    y += 20
    h1 = framed(ims, 1)
    sheet.alpha_composite(h1, (x0, y))
    sheet.alpha_composite(framed(refs, 1), (x0 + h1.width + 30, y))
    sheet.alpha_composite(framed(ims, 1, bg=(24, 28, 48, 255)), (x0 + 2 * (h1.width + 30), y))
    sheet.alpha_composite(framed(ims, 1, bg=(176, 184, 150, 255)), (x0 + 3 * (h1.width + 30), y))
    y += 96 + 18
    d.text((x0, y), "measure.py (a check, not a score)", fill=INK, font=FS)
    y += 20
    for i, line in enumerate(lines[1:]):
        d.text((x0, y + i * 15), line, fill=INK, font=FM)
    bottom = y + len(lines) * 15 + 16

    dx, dy = x0 + 1152 + 60, 90
    d.text((dx, dy), "Design sources", fill=INK, font=FS)
    dy += 22
    mp = os.path.join(MAP, mapfile)
    if os.path.exists(mp):
        strip = Image.open(mp).convert("RGBA")
        cells = [strip.crop((f * 24, 0, f * 24 + 24, 24)) for f in (2, 6, 4)]
        row = Image.new("RGBA", (len(cells) * 104, 96), (0, 0, 0, 0))
        for i, c in enumerate(cells):
            row.alpha_composite(B.preview(c, 4, bg=(72, 78, 86, 255)), (i * 104, 0))
        d.text((dx, dy), "approved map sprite (right, down, left), 4x", fill=DIM, font=FS)
        sheet.alpha_composite(row, (dx, dy + 18))
        dy += 96 + 30
    if portrait and os.path.exists(os.path.join(PORTRAITS, portrait)):
        d.text((dx, dy), "the old portrait", fill=DIM, font=FS)
        sheet.alpha_composite(Image.open(os.path.join(PORTRAITS, portrait)).convert("RGBA").resize((300, 300), Image.LANCZOS), (dx, dy + 18))
        dy += 300 + 30
    sheet = sheet.crop((0, 0, W, max(bottom, dy)))
    out = os.path.join(GAME, ".snaps", "art", "battle", "mon-%s-battle-pass1.png" % mid)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    print("wrote", out, sheet.size)
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "imp")
