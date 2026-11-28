"""Quick check sheet while drawing: base frames and Lyra frames at 1x, 3x and 8x (scratch output)."""
import os
import sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import grid as G  # noqa: E402
import base as B  # noqa: E402
import lyra as L  # noqa: E402

pairs = [a.split("=") for a in sys.argv[2:]]   # lyra_frame=karna:row:frame
out = sys.argv[1]
fr = L.build()
cells = []
for name, ref in pairs:
    n, r, f = ref.split(":")
    cells.append((B.base_image(n, int(r), int(f)), G.to_image(fr[name], L.PAL)))
W = len(cells) * (24 * 8 * 2 + 40)
sheet = Image.new("RGBA", (W, 24 * 8 + 24 * 3 + 60), (96, 104, 112, 255))
x = 10
for a, b in cells:
    for i, im in enumerate((a, b)):
        sheet.alpha_composite(G.preview(im, 8), (x + i * (24 * 8 + 6), 10))
        sheet.alpha_composite(G.preview(im, 3, grid=False), (x + i * 80, 24 * 8 + 20))
        sheet.alpha_composite(im, (x + 170 + i * 30, 24 * 8 + 40))
    x += 24 * 8 * 2 + 40
sheet.save(out)
