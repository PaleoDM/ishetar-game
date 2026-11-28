"""Rebuild lyra.klad from the grids, the source of truth, then the pass sheet.

  python3 -I build.py

1. a fresh 24x24 pixel drawing with Lyra's 14-colour palette and ramps (palette.jsonl)
2. eight frames in the order of SEGA's map sheets: up, right, left, down, two walk poses each
   (the left frames are the right ones flipped in klad about the canvas centre, then relit so the
   light stays at the upper left: derive.LEFT_*)
3. the walk clips (clips.jsonl), and the GIFs and sheet klad exports
4. present.py: the comparison sheet in .snaps/art/map

The front frame's stages (silhouette, flats, shading, outline, face, detail) are kept as
grids/down-a-*.txt and their snapshots in .snaps/art/map/work.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import derive  # noqa: E402
import kl  # noqa: E402
from edit import apply, load, save  # noqa: E402

G = os.path.join(HERE, "grids")
SNAPS = os.path.join(HERE, "..", "..", ".snaps", "art", "map")
FRAMES = {
    0: "up-a-7-final.txt",
    1: "up-b-7-final.txt",
    2: "right-a-7-final.txt",
    3: "right-b-7-final.txt",
    6: "down-a-7-final.txt",
    7: "down-b-7-final.txt",
}


def main():
    derive.down_b()
    derive.up_b()
    derive.right_b()
    bundle = os.path.join(HERE, "lyra.klad")
    work = os.path.join(tempfile.mkdtemp(), "lyra.klad")
    kl.klad("new", work, "--pixel", "24x24")
    kl.klad("apply", work, "--file", os.path.join(HERE, "palette.jsonl"))
    kl.klad("timeline", work, "--frames", "8", "--fps", "6")
    for f in range(1, 8):
        kl.klad("cel", work, "new", "l1", "--frame", str(f))
    for f, name in FRAMES.items():
        kl.put(f, os.path.join(G, name), bundle=work)
    # the left frames: the right ones mirrored by klad about the canvas centre, then relit
    for f, src, spec, out in (
        (4, "right-a-7-final.txt", derive.LEFT_BODY + " " + derive.LEFT_LEGS_A, "left-a-7-final.txt"),
        (5, "right-b-7-final.txt", derive.shifted(derive.LEFT_BODY, -1) + " " + derive.LEFT_LEGS_B, "left-b-7-final.txt"),
    ):
        kl.put(f, os.path.join(G, src), bundle=work)
        kl.klad("lasso", work, "l1", "--frame", str(f), "--box", "0,0,24,24", "--flip", "h", "--pivot", "12,12")
        flipped = os.path.join(G, out.replace("-7-final", "-6-flipped"))
        open(flipped, "w").write(kl.dump(f, bundle=work))
        legend, rows = load(flipped)
        save(os.path.join(G, out), legend, apply(rows, spec))
        kl.put(f, os.path.join(G, out), bundle=work)
    kl.klad("apply", work, "--file", os.path.join(HERE, "clips.jsonl"))
    if os.path.exists(bundle):
        shutil.rmtree(bundle)
    shutil.move(work, bundle)

    os.makedirs(SNAPS, exist_ok=True)
    kl.klad("export", bundle, "--gif", "--scale", "4", "-o", os.path.join(SNAPS, "klad-gifs"))
    kl.klad("export", bundle, "--sheet", "all", "-o", os.path.join(SNAPS, "lyra-map-klad-sheet.png"))
    print(kl.klad("check", bundle, "--all", check=False))
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "present.py")], check=True)


if __name__ == "__main__":
    main()
