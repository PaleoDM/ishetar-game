"""The twenty-six portraits (the five heroes, D-205; eight NPCs, D-242; 2026-12-01; Kareth, Sprigg and Pinto, D-245, 2026-12-04; Chapter 3's ten, D-423): straight shrinks of the user's own paintings, every colour kept.

    python3 -I shrink.py        # writes content/ishetar/art/sprites/<id>-portrait.json for each in CUTS, and drafts/<id>-portrait.json for CH3

Each painting (Archive/Ishetar Web Game/Art Assets/Character Portraits or Monster Portraits, or paintings/ beside this tool) is cropped to the user's chosen cut
(x0, y0, x1, y1, all 3:4) and resized to 48x64 with Lanczos. No palette, no pixelating, no hand edits. One frame only: no talking
and no blink (the user: "main ones only"). Needs Pillow.

File format (a "full-colour" portrait, read by content/ishetar/art/portraits.ts): {"id", "width", "height", "format": "rgb",
"source", "frames": {"neutral": [64 rows, each 48 pixels of 6 hex digits rrggbb]}}. The other characters' portraits keep the keyed
15-colour format ("palette" + keyed rows); the loader takes either.
"""
import json
import os
import subprocess

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
DEST = os.path.join(REPO, "content", "ishetar", "art", "sprites")
W, H = 48, 64
SUB = "Archive/Ishetar Web Game/Art Assets/Character Portraits"
LOCAL = os.path.join(HERE, "paintings")  # paintings the user generated, committed beside this tool
MON = "Archive/Ishetar Web Game/Art Assets/Monster Portraits"

# id -> (painting file, cut on the painting: x0, y0, x1, y1[, folder]), the user's choices
CUTS = {
    "vicas": ("Vicas Portrait.png", (260, 8, 548, 392)),
    "azrael": ("Azrael Portrait.png", (296, 186, 584, 570)),
    "rooker": ("Rooker Portrait.png", (107, 145, 611, 817)),
    "lyra": ("Lyra Portrait.png", (273, 27, 777, 699)),
    "thump": ("Thump Portrait.png", (240, 90, 744, 762)),
    # the NPCs (D-242, 2026-12-01, "approve all 10"): paintings in Monster Portraits/
    "miss-tibbets": ("Miss Tibbets.png", (30, 47, 390, 527), MON),
    "rowena": ("Rowena Portrait.png", (44, 0, 299, 340), MON),
    "sombra": ("Sombra Portrait.png", (230, 34, 790, 781), MON),
    "meris": ("Meris Portrait.png", (109, 0, 877, 1024), MON),
    "vessan": ("Vessan Portrait.png", (355, 0, 915, 747), MON),
    # the three new paintings (D-242, 2026-12-01, "approve all three"): Hrothgar and Quetzi replace their stand-ins; Vespa had no portrait
    "hrothgar": ("hrothgar.jpeg", (226, 104, 786, 851), LOCAL),
    "quetzi": ("quetzi.jpeg", (178, 132, 738, 879), LOCAL),
    "vespa": ("vespa.jpeg", (259, 99, 859, 899), LOCAL),
    # Chapter 2's three (D-245's cuts, 2026-12-01; the paintings back in Downloads 2026-12-04). Kareth's picture is twice the size D-245
    # measured (1000x673, not 512x344), so his cut (258, 25, 438, 265) is scaled by 1000/512.
    "kareth": ("kareth.webp", (504, 49, 855, 518), LOCAL),
    "sprigg": ("sprigg.jpeg", (180, 0, 900, 960), LOCAL),
    "pinto": ("pinto.png", (156, 116, 716, 863), LOCAL),
}

# Chapter 3's ten (D-399's paintings; D-423, 2026-12-04, "All Cs please": the widest cut of three, inside the painted ring).
# Nothing of Chapter 3 goes live yet (D-422), so these are written to drafts/ beside this tool, outside content/, where the game and
# its tests never see them. Wiring them at Chapter 3's build: move the entries into CUTS, add the ids to approved-portraits.json
# and import them in portraits.ts.
DRAFTS = os.path.join(HERE, "drafts")
CH3 = {
    "greensong": ("greensong.png", (72, 50, 204, 226), LOCAL),
    "azirssa": ("azirssa.png", (73, 49, 205, 225), LOCAL),
    "morgana": ("morgana.png", (75, 49, 207, 225), LOCAL),
    "morty": ("morty.png", (74, 51, 206, 227), LOCAL),
    "cyrena": ("cyrena.png", (75, 49, 207, 225), LOCAL),
    "th0l": ("th0l.png", (74, 48, 206, 224), LOCAL),
    "sylvarie": ("sylvarie.png", (75, 49, 207, 225), LOCAL),
    "solara": ("solara.png", (139, 77, 334, 337), LOCAL),
    "gorba": ("gorba.png", (151, 90, 391, 410), LOCAL),
    "ambrosia": ("ambrosia.jpeg", (274, 227, 754, 867), LOCAL),
}


def archive_root():
    """The folder holding Archive/: ISHETAR_ARCHIVE_ROOT, else beside the main checkout (a worktree is elsewhere, so ask git)."""
    env = os.environ.get("ISHETAR_ARCHIVE_ROOT")
    if env:
        return env
    common = subprocess.check_output(["git", "-C", REPO, "rev-parse", "--path-format=absolute", "--git-common-dir"], text=True).strip()
    return os.path.normpath(os.path.join(common, "..", ".."))  # <checkout>/.git -> <checkout> -> its parent (the games folder)


def main():
    root = archive_root()
    os.makedirs(DEST, exist_ok=True)
    jobs = [(art_id, cut, DEST) for art_id, cut in CUTS.items()] + [(art_id, cut, DRAFTS) for art_id, cut in CH3.items()]
    os.makedirs(DRAFTS, exist_ok=True)
    for art_id, (name, box, *folder), dest in jobs:
        assert abs((box[2] - box[0]) * 4 - (box[3] - box[1]) * 3) <= 4, (art_id, "the cut is not 3:4")  # a pixel of rounding is the user's cut
        path = os.path.join(folder[0], name) if folder and folder[0] == LOCAL else os.path.join(root, folder[0] if folder else SUB, name)
        im = Image.open(path).convert("RGBA")
        # paint over black where the painting is transparent, so no pixel is left half-seen
        flat = Image.new("RGBA", im.size, (0, 0, 0, 255))
        flat.alpha_composite(im)
        small = flat.convert("RGB").crop(box).resize((W, H), Image.LANCZOS)
        px = small.load()
        rows = ["".join("%02x%02x%02x" % px[x, y] for x in range(W)) for y in range(H)]
        data = {
            "id": art_id,
            "width": W,
            "height": H,
            "format": "rgb",
            "source": "tools/art-portrait/shrink.py: %s cut %s" % (name, list(box)),
            "frames": {"neutral": rows},
        }
        out = os.path.join(dest, "%s-portrait.json" % art_id)
        with open(out, "w") as f:
            json.dump(data, f, indent=1)
            f.write("\n")
        print("wrote", os.path.relpath(out, REPO), len({r[i:i + 6] for r in rows for i in range(0, W * 6, 6)}), "colours")


if __name__ == "__main__":
    main()
