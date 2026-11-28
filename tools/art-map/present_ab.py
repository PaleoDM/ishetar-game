"""A/B sheet for Lyra's map sprite: set A (pass 1 as is) against set B (A plus the clean faces and the
separate skin shade), at 8x, 4x and 1x, both on the grass patch, with an exact count of what changed.

    python3 -I present_ab.py      ->  ishetar/.snaps/art/map/lyra-map-AB.png
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import grid as G  # noqa: E402
import lyra as L  # noqa: E402
from present import BG, DIM, F, FM, FS, INK, LABELS, patch, strip_of  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(GAME, ".snaps", "art", "map", "lyra-map-AB.png")


def diff():
    """Every pixel that differs between A and B, per frame, sorted into the two fixes."""
    A, B = L.build("A"), L.build("B")
    rows = []
    for k in L.ORDER:
        a, b = A[k], B[k]
        ink, face, shade = [], [], []
        for y in range(G.N):
            for x in range(G.N):
                if a[y][x] == b[y][x]:
                    continue
                if a[y][x] == "#":
                    ink.append((x, y))                      # fix 1: ink taken out of the face / parting
                elif a[y][x] == "o" and b[y][x] == "e":
                    shade.append((x, y))                    # fix 2: skin drawn in 'o' -> the skin shade
                else:
                    face.append((x, y))                     # fix 1: face pixels redrawn: the new eyes placed, the skin re-lit
        rows.append((k, ink, face, shade))
    return rows


def where(pts):
    if not pts:
        return "-"
    ys = sorted({y for _, y in pts})
    return "rows %d-%d" % (ys[0], ys[-1]) if len(ys) > 1 else "row %d" % ys[0]


def ab_sheet(title, sa, sb, ga, gb, heading, lines, out):
    """The shared A/B layout: A and B rows at 8x, 4x and 1x, both on grass at 1x and 4x, and a note."""
    W, H = 1660, 1500
    sheet = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    x0 = 32
    d.text((x0, 14), title, fill=INK, font=F)
    y = 48
    for scale, grid_on in ((8, True), (4, False), (1, False)):
        for name, st in (("A", sa), ("B", sb)):
            d.text((x0, y), "%s  %dx" % (name, scale), fill=INK, font=FS)
            sheet.alpha_composite(G.preview(st, scale, grid=grid_on), (x0 + 60, y))
            if scale == 8 and name == "B":
                for i, lab in enumerate(LABELS):
                    d.text((x0 + 60 + i * 192 + 4, y + 194), lab, fill=DIM, font=FM)
            y += 24 * scale + (10 if scale > 1 else 14)
        y += 14 if scale > 1 else 10
    y += 6
    d.text((x0, y), "On 3x3 grass, 1x and 4x:   A (left)   B (right)", fill=INK, font=FS)
    y += 20
    pa, pb = patch(ga), patch(gb)
    sheet.alpha_composite(pa, (x0, y))
    sheet.alpha_composite(pb, (x0 + 84, y))
    sheet.alpha_composite(pa.resize((288, 288), Image.NEAREST), (x0 + 180, y))
    sheet.alpha_composite(pb.resize((288, 288), Image.NEAREST), (x0 + 180 + 300, y))
    d.text((x0 + 180, y + 292), "A", fill=INK, font=FS)
    d.text((x0 + 480, y + 292), "B", fill=INK, font=FS)
    nx, ny = x0 + 820, y
    d.text((nx, ny), heading, fill=INK, font=FS)
    ny += 22
    from present import mono
    mf = mono()
    for j, line in enumerate(lines):
        d.text((nx, ny + j * 15), line, fill=INK, font=mf)
    bottom = max(y + 320, ny + len(lines) * 15 + 20)
    sheet = sheet.crop((0, 0, W, min(H, bottom)))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    print("wrote", out, sheet.size)


def main():
    A, B = L.build("A"), L.build("B")
    sa = strip_of([G.to_image(A[k], L.palette("A")) for k in L.ORDER])
    sb = strip_of([G.to_image(B[k], L.palette("B")) for k in L.ORDER])
    rows = diff()
    total = sum(len(i) + len(f) + len(s) for _, i, f, s in rows)
    lines = ["frame     ink out   face redrawn  o->e skin shade   where"]
    for k, i, f, s in rows:
        lines.append("%-8s  %5d   %9d   %13d     face %s; shade %s" % (k, len(i), len(f), len(s), where(i + f), where(s)))
    lines += [
        "",
        "Fix 1, clean faces. Down frames: the ink pillars and brow bars in rows 6-9",
        "(and the parting ink in rows 4-5, now dark copper) are gone; the face is skin",
        "with 1x2 eyes at x=9 and x=13, lit from the upper left. Side frames: one",
        "pillar ran from the eye into the cheek; it is cut back to a 1x2 eye (1 px).",
        "Up frames show no face.",
        "Fix 2, skin shade: new colour e = #E0A070 (12 colours in B). Every skin pixel",
        "that used o (cheeks, chin, ear roots, hands) is e; o is now the copper only.",
        "Left frames are the right frames mirrored, so they carry the side fix too.",
    ]
    ab_sheet("Lyra map sprite: A/B.  A = pass 1 exactly as is.  B = pass 1 + clean faces + a separate skin shade (every other pixel identical)",
             sa, sb, G.to_image(A["down_a"], L.palette("A")), G.to_image(B["down_a"], L.palette("B")),
             "What changed in B: %d pixels in all, over 8 frames" % total, lines, OUT)
    for line in lines[: 1 + len(rows)]:
        print(line)
    print("total", total)


def rooker():
    import measure as M
    import rooker as R
    A, B = R.build("A"), R.build("B")
    sa = strip_of([G.to_image(A[k], R.PAL) for k in R.ORDER])
    sb = strip_of([G.to_image(B[k], R.PAL) for k in R.ORDER])
    ma = [M.metrics(f) for f in M.load_frames_from(sa)]
    mb = [M.metrics(f) for f in M.load_frames_from(sb)]
    lines = ["frame      A opaque  A width   B opaque  B width"]
    for k, a, b in zip(R.ORDER, ma, mb):
        lines.append("%-8s   %8d  %7d   %8d  %7d" % (k, a["opaque px"], a["width"], b["opaque px"], b["width"]))
    mean = lambda ms, key: sum(m[key] for m in ms) / len(ms)  # noqa: E731
    lines.append("mean       %8.0f  %7.1f   %8.0f  %7.1f" % (mean(ma, "opaque px"), mean(ma, "width"), mean(mb, "opaque px"), mean(mb, "width")))
    lines += [
        "",
        "SF2 references (488 frames): opaque px median 293, p10-p90 239-353;",
        "width median 19, p10-p90 16-23. Opaque px counts the outline and the",
        "drop shadow. B keeps A's hat style, face, beard, colours, casting hand",
        "and walk; only the width changes. Down and up frames lose 4 px of robe",
        "(2 a side) and 2 px of brim; side frames lose 2 px off the robe's back",
        "and 1 px off the brim's back edge. Left frames mirror the right ones.",
    ]
    out = os.path.join(GAME, ".snaps", "art", "map", "rooker-map-AB.png")
    ab_sheet("Rooker map sprite: A/B.  A = pass 1 exactly as is.  B = a skinnier Rooker: the robe and the brim narrowed, nothing else changed",
             sa, sb, G.to_image(A["down_a"], R.PAL), G.to_image(B["down_a"], R.PAL),
             "Opaque area and width per frame (pixels)", lines, out)
    for line in lines[:10]:
        print(line)


if __name__ == "__main__":
    if sys.argv[1:] == ["rooker"]:
        rooker()
    else:
        main()
