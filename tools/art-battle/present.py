"""Review sheet for a hero's attack-scene sprite: the hero's frames and the SF2 base frames at 4x, 2x and
1x, the design sources (the approved map sprite, the first-pass reference, the player's portrait), and
measure.py's table with the base-overlap check.

    python3 -I present.py lyra     ->  ishetar/.snaps/art/battle/lyra-battle-pass1.png

The base frames and the design sources are read at run time and only shown for comparison; the sheet
lives in .snaps/ (outside git).
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import bgrid as B  # noqa: E402
import measure as M  # noqa: E402
import sheets as S  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(GAME, ".."))
OLD = os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets", "Character Portraits")
MAP = os.path.join(GAME, "tools", "art-map", "out")
NPC_PORTRAITS = os.path.join(ROOT, "Archive", "Ishetar Web Game", "Art Assets", "Monster Portraits")
# The guest heroes' map sprites are drawn as characters (art-map/npc_<id>.py), and their old portraits sit with
# the monsters'. The guest look is the one shown.
GUESTS = {
    "sprigg": ("npc-sprigg-map.png", None),
    "sombra": ("npc-sombra-guest-map.png", os.path.join(NPC_PORTRAITS, "Sombra Portrait.png")),
    "rowena": ("npc-rowena-guest-map.png", os.path.join(NPC_PORTRAITS, "Rowena Portrait.png")),
}
BG, INK, DIM = (88, 94, 102, 255), (240, 240, 240, 255), (190, 196, 204, 255)


def font(size, mono=False):
    names = ["/System/Library/Fonts/Menlo.ttc"] if mono else ["/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"]
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default()


def base_frame(sheet, i, at):
    f = Image.new("RGBA", (B.N, B.N), (0, 0, 0, 0))
    f.alpha_composite(S.sprite_image(sheet, i), at)
    return f


def framed(ims, k, bg=(72, 78, 86, 255)):
    """Frames side by side at k, each on a slightly darker cell so the 96x96 frame shows."""
    gap = 8
    out = Image.new("RGBA", (len(ims) * (B.N * k + gap) - gap, B.N * k), (0, 0, 0, 0))
    for i, im in enumerate(ims):
        out.alpha_composite(B.preview(im, k, bg=bg), (i * (B.N * k + gap), 0))
    return out


def main(hero, title, note, map_frames=(0, 6, 4)):
    m = importlib.import_module(hero)
    fr = m.frames()
    names = list(fr)
    ims = [B.to_image(fr[k], m.PAL) for k in names]
    bases = [base_frame(*m.BASE_FRAMES[k], m.BASE_AT[k]) for k in names]
    lines = M.report(hero)
    out_png = os.path.join(HERE, "out", "%s-battle.png" % hero)
    B.strip(ims).save(out_png)

    F, FS, FM = font(20), font(14), font(12, mono=True)
    W, H = 1900, 1700
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    x0, y = 24, 12
    d.text((x0, y), title, fill=INK, font=F)
    y += 28
    d.text((x0, y), note, fill=DIM, font=FS)
    y += 26
    d.text((x0, y), "%s, %s, 4x: %s (96x96 frames; the feet stand on row 92)" % (hero.capitalize(), PASS.get(hero, "pass 1").replace("pass", "pass "), ", ".join(names)), fill=INK, font=FS)
    y += 20
    sheet.alpha_composite(framed(ims, 4), (x0, y))
    y += 384 + 14
    d.text((x0, y), "Base, 4x (SEGA, reference only, not shipped): " + ", ".join(
        "%s %s %d" % (k, *m.BASE_FRAMES[k]) for k in names), fill=INK, font=FS)
    y += 20
    sheet.alpha_composite(framed(bases, 4), (x0, y))
    y += 384 + 14
    d.text((x0, y), "2x: %s (left), base (right)" % hero.capitalize(), fill=INK, font=FS)
    y += 20
    h2 = framed(ims, 2)
    sheet.alpha_composite(h2, (x0, y))
    sheet.alpha_composite(framed(bases, 2), (x0 + h2.width + 40, y))
    y += 192 + 14
    d.text((x0, y), "1x: %s, base; %s on dark and light grounds" % (hero.capitalize(), hero.capitalize()), fill=INK, font=FS)
    y += 20
    h1 = framed(ims, 1)
    sheet.alpha_composite(h1, (x0, y))
    sheet.alpha_composite(framed(bases, 1), (x0 + h1.width + 30, y))
    sheet.alpha_composite(framed(ims, 1, bg=(24, 28, 48, 255)), (x0 + 2 * (h1.width + 30), y))
    sheet.alpha_composite(framed(ims, 1, bg=(176, 184, 150, 255)), (x0 + 3 * (h1.width + 30), y))
    y += 96 + 18
    d.text((x0, y), "measure.py (a check, not a score)", fill=INK, font=FS)
    y += 20
    for i, line in enumerate(lines[1:]):
        d.text((x0, y + i * 15), line, fill=INK, font=FM)
    bottom = y + len(lines) * 15 + 16

    dx, dy = x0 + 1152 + 60, 66
    d.text((dx, dy), "Design sources", fill=INK, font=FS)
    dy += 22
    mp = os.path.join(MAP, GUESTS[hero][0] if hero in GUESTS else "%s-map.png" % hero.replace("_", "-"))
    if os.path.exists(mp):
        strip = Image.open(mp).convert("RGBA")
        cells = [strip.crop((f * 24, 0, f * 24 + 24, 24)) for f in map_frames]
        row = Image.new("RGBA", (len(cells) * 104, 96), (0, 0, 0, 0))
        for i, c in enumerate(cells):
            row.alpha_composite(B.preview(c, 4, bg=(72, 78, 86, 255)), (i * 104, 0))
        d.text((dx, dy), "approved map sprite (up, down, side), 4x", fill=DIM, font=FS)
        sheet.alpha_composite(row, (dx, dy + 18))
        dy += 96 + 30
    ref = os.path.join(GAME, ".snaps", "art", "ref-%s.png" % hero.split("-")[0])
    if os.path.exists(ref):
        r = Image.open(ref).convert("RGBA")
        d.text((dx, dy), "first-pass reference (ref-%s), 4x" % hero.split("-")[0], fill=DIM, font=FS)
        sheet.alpha_composite(B.preview(r, 4, bg=(200, 204, 210, 255)), (dx, dy + 18))
        dy += r.height * 4 + 30
    por = GUESTS[hero][1] if hero in GUESTS else os.path.join(OLD, "%s Portrait.png" % hero.split("-")[0].capitalize())
    if por and os.path.exists(por):
        d.text((dx, dy), "the player's portrait", fill=DIM, font=FS)
        sheet.alpha_composite(Image.open(por).convert("RGBA").resize((300, 300), Image.LANCZOS), (dx, dy + 18))
        dy += 300 + 30
    sheet = sheet.crop((0, 0, W, max(bottom, dy)))
    # the joint overlay panel (required on every sheet): base and ours with their joints, one line per arm
    import joints as J
    jp, _ = J.panel(m, fr)
    if jp:
        full = Image.new("RGBA", (max(W, jp.width), sheet.height + jp.height + 10), BG)
        full.alpha_composite(sheet, (0, 0))
        full.alpha_composite(jp, (0, sheet.height + 10))
        sheet = full
    # before and after, when the previous pass's frames were kept (out/<hero>-<frame>-pass1.png)
    before = [os.path.join(HERE, "out", "%s-%s-pass1.png" % (hero, k)) for k in names]
    if PASS.get(hero) == "pass2" and all(os.path.exists(b) for b in before):
        olds = [Image.open(b).convert("RGBA") for b in before]
        ba = Image.new("RGBA", (W, 20 + 2 * (384 + 34) + 96 + 60), BG)
        db = ImageDraw.Draw(ba)
        db.text((x0, 6), "Before (pass 1) and after (pass 2), 4x and 1x", fill=INK, font=F)
        yy = 36
        for label, row in (("Before, pass 1 (4x)", olds), ("After, pass 2 (4x)", ims)):
            db.text((x0, yy), label, fill=DIM, font=FS)
            ba.alpha_composite(framed(row, 4), (x0, yy + 18))
            yy += 384 + 34
        db.text((x0, yy), "1x: before, after", fill=DIM, font=FS)
        ba.alpha_composite(framed(olds, 1), (x0, yy + 18))
        ba.alpha_composite(framed(ims, 1), (x0 + 330, yy + 18))
        full = Image.new("RGBA", (max(W, sheet.width), ba.height + sheet.height), BG)
        full.alpha_composite(ba, (0, 0))
        full.alpha_composite(sheet, (0, ba.height))
        sheet = full
    out = os.path.join(GAME, ".snaps", "art", "battle", "%s-battle-%s.png" % (hero, PASS.get(hero, "pass1")))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    print("wrote", out, sheet.size)


PASS = {"vicas": "pass2", "lyra": "pass2"}  # which sheet name a hero's current pass writes

HEROES = {
    "lyra": ("Lyra attack-scene sprite, reskin pass 2 (96x96, facing left, three-quarters from behind). "
             "Base body: Shining Force II Sarah, monk row (pose and proportions only)",
             "Pass 2: her mace held like a sword (pommel, wrapped grip in a sword hand, gold collar, straight 2 px haft, round 9 px head; 33 px long, Bowie's sword is about 32). "
             "Idle: in guard, head up and forward. Attack: arm and mace in one line, the head leading. Cast: raised to the sky, a soft halo. Arms: mail upper arm, elbow cop, gold vambrace."),
    "rooker": ("Rooker attack-scene sprite, reskin pass 1 (96x96, facing left, three-quarters from behind). "
               "Base body: Shining Force II Kazin, mage row (pose and proportions only)",
               "Repainted: the floppy light-blue star hat with its tip flopping back, long grey hair in locks, the beard's edge under the brim, "
               "the navy star robe with new folds (Kazin's satchel, strap and brown hair are gone), bony hands with gold nails; spell sparks. "
               "Cast: the arms redrawn in a raised V clear of the hat."),
    "azrael": ("Azrael attack-scene sprite, reskin pass 1, no wings (96x96, facing left, three-quarters from behind). "
               "Base body: Shining Force II Bowie, swordsman row (pose and proportions only)",
               "Repainted: spiky bright-blue hair with an ear and a pale cheek sliver, dark segmented armour, dark gauntlets, a brown belt with a gold buckle, "
               "a new dark cloak hanging to the calves (Bowie's green cape is gone; in the attack it flies, torn at the edge), brown boots, the cyan psychic blade with its white-hot core."),
    "azrael_winged": ("Azrael attack-scene sprite, Wings of Dawn (from level 6), pass 1. Body: Azrael pass 1, untouched. "
                      "Wings: posed after Shining Force II's Luke (and Peter's spread)",
                      "Pale-cyan feathered wings from his shoulder blades in his shared tones (the blade's core lights the leading edge): flight feathers fanning short to long, "
                      "two rows of scalloped coverts, each feather parted by ink. Raised and spread at idle, swept out behind the lunge."),
    "thump": ("Thump attack-scene sprite, reskin pass 1 (96x96, facing left, three-quarters from behind). "
              "Base body: Shining Force II Jaha, warrior row (pose and the squat proportions only; Thump B)",
              "Repainted: a curly orange mop where Jaha's helmet was (no beard), a pointed ear, the red squirrel on his far shoulder, the layered leaf mantle, "
              "a green tunic, striped arm wraps, brown trousers and boots, the leafy branch staff. Cast: the idle body with the front arm redrawn, the staff raised, green sparks."),
    "vicas": ("Vicas attack-scene sprite, reskin pass 2 (96x96, facing left, three-quarters from behind). "
              "Base body: Shining Force II Gerhalt, wolfman row (pose, arm layout and proportions only)",
              "Pass 2: the upper body drawn new on joints that follow Gerhalt's arms: a raised two-fist guard at idle; a straight punch from the near shoulder under a shorter snout, "
              "the fist the furthest point forward, the rear fist cocked high behind the head. Broad wrap robe with its own shoulders and sleeves, rope belt, satchel; bandaged forearms, clawed fists."),
    "sprigg": ("Elder Sprigg attack-scene sprite, reskin pass 1 (96x96, facing left, three-quarters from behind). "
               "Base body: Shining Force II Jaha, gladiator row (pose and the squat proportions only)",
               "Repainted after his map sprite: a crest of four lichen-tipped fronds and a mossy sage head where the plumed helmet was, white lichen beard strands past the cheek, "
               "bark armour and pauldrons where the black plates were, a straw reed kilt, stubby fungal legs, the bark staff with its red toadstool cap. "
               "Attack: the staff raised over his head toward the enemy. Cast (healing word): the staff held high, motes of light."),
    "sombra": ("Sombra attack-scene sprite, guest look, reskin pass 1 (96x96, facing left, three-quarters from behind). "
               "Base body: Shining Force II Slade, thief row (pose and proportions only)",
               "Repainted after her guest map sprite: a slate cat's head with pointed ears (the far one pink inside), a cheek sliver with a gold eye and whiskers, her hood down and bunched at the neck, "
               "the umber robe to the knee with a gold hem, slate fur arms and bare paws, dark trousers, her tail; a slim sword with a gold guard (P-19). "
               "Attack: the thrust, with her own deeper lunge. Cast (magic missile): the idle body, three darts of gold light."),
    "rowena": ("Lady Rowena attack-scene sprite, guest look, reskin pass 1 (96x96, facing left, three-quarters from behind). "
               "Base body: Shining Force II Lemon (pose and proportions only)",
               "Repainted after her guest map sprite: navy locs pulled up into gold cuffs at the crown and falling back over her shoulder, the nape and a pointed ear in deep brown skin, "
               "silver plate in lames, the imperial purple cape with the Lawbearer's gold scales and a gold hem, a longsword (Lemon's shield and red armour are gone). "
               "Attack: the far gauntlet open to ward, the sword raised behind her for the cut. Cast (cure wounds): the far hand raised with gold light."),
}

if __name__ == "__main__":
    h = sys.argv[1] if len(sys.argv) > 1 else "lyra"
    main(h, *HEROES[h])
