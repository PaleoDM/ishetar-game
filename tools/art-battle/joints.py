"""The joint overlay check: for each frame, the base sprite and ours with shoulder, elbow, wrist/fist and
hip, knee, ankle marked as dots joined by lines, so every hand can be traced back to a shoulder on the
torso. The joints are placed by eye (on 4x ruled renders) and kept as data; the check then samples each
segment and calls it connected when nearly all of it runs through the figure.

    python3 -I joints.py vicas        # writes .snaps/art/battle/vicas-joints.png and prints the lines
    python3 -I joints.py --audit      # every hero

A hero module may define JOINTS; for the heroes whose modules are approved and left untouched, the
audit joints live in AUDIT below.
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402

import bgrid as B  # noqa: E402
import sheets as S  # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
COL = {0: (255, 70, 70, 255), 1: (255, 220, 60, 255), 2: (60, 230, 255, 255)}  # root, middle, end
LINE = {"near": (255, 80, 255, 255), "far": (255, 160, 60, 255), "near leg": (140, 255, 140, 255),
        "far leg": (120, 180, 255, 255)}
NAMES = {"near": ("shoulder", "elbow", "fist"), "far": ("shoulder", "elbow", "fist"),
         "near leg": ("hip", "knee", "ankle"), "far leg": ("hip", "knee", "ankle")}

# Joints for the audit of heroes whose modules stay untouched (frame coordinates for ours; the base
# sprite's own coordinates for base). Placed by eye on 4x ruled renders.
AZ = {
    "idle": {
        "base": {"near": [(14, 18), (8, 30), (3, 28)], "far": [(20, 18), (14, 30), (8, 28)],
                 "near leg": [(18, 36), (11, 44), (9, 54)], "far leg": [(18, 36), (25, 44), (28, 54)]},
        "ours": {"near": [(57, 47), (55, 55), (43, 56)], "far": [(58, 50), (56, 61), (50, 64)],
                 "near leg": [(60, 66), (52, 74), (51, 84)], "far leg": [(60, 66), (67, 76), (69, 84)]},
    },
    "attack": {
        "base": {"near": [(14, 28), (10, 38), (5, 41)], "far": [(20, 30), (15, 40), (9, 42)],
                 "near leg": [(22, 46), (12, 52), (8, 60)], "far leg": [(22, 46), (32, 52), (40, 58)]},
        "ours": {"near": [(57, 58), (54, 61), (40, 61)], "far": [(60, 56), (64, 52), (65, 44)],
                 "near leg": [(60, 70), (51, 78), (47, 86)], "far leg": [(62, 70), (72, 72), (86, 84)]},
    },
}
AUDIT = {
    "rooker": {
        "idle": {
            "base": {"near": [(8, 14), (4, 28), (2, 36)], "far": [(24, 15), (29, 26), (28, 17)],
                     "near leg": [(17, 40), (15, 54), (14, 66)], "far leg": [(17, 40), (22, 54), (24, 66)]},
            "ours": {"near": [(53, 41), (50, 51), (46, 58)], "far": [(70, 40), (72, 48), (72, 41)],
                     "near leg": [(60, 64), (58, 76), (57, 88)], "far leg": [(60, 64), (64, 76), (66, 88)]},
        },
        "attack": {
            "base": {"near": [(22, 14), (14, 16), (4, 15)], "far": [(26, 13), (20, 12), (13, 9)],
                     "near leg": [(28, 34), (24, 46), (20, 58)], "far leg": [(28, 34), (34, 46), (38, 58)]},
            "ours": {"near": [(56, 47), (49, 47), (42, 45)], "far": [(60, 45), (54, 44), (48, 40)],
                     "near leg": [(62, 66), (58, 78), (56, 88)], "far leg": [(62, 66), (65, 78), (67, 88)]},
        },
        "cast": {
            "base": {"near": [(11, 18), (13, 12), (14, 2)], "far": [(27, 18), (27, 10), (27, 2)],
                     "near leg": [(18, 50), (16, 66), (15, 82)], "far leg": [(18, 50), (22, 66), (24, 82)]},
            "ours": {"near": [(53, 38), (47, 24), (42, 11)], "far": [(72, 36), (76, 24), (77, 9)],
                     "near leg": [(60, 60), (57, 74), (55, 88)], "far leg": [(60, 60), (62, 74), (63, 88)]},
        },
    },
    "thump": {
        "idle": {
            "base": {"near": [(10, 15), (4, 22), (5, 16)], "far": [(27, 15), (37, 21), (38, 16)],
                     "near leg": [(18, 37), (12, 42), (10, 50)], "far leg": [(18, 37), (26, 42), (28, 50)]},
            "ours": {"near": [(50, 54), (45, 58), (42, 54)], "far": [(67, 54), (76, 60), (79, 61)],
                     "near leg": [(55, 75), (52, 81), (51, 86)], "far leg": [(58, 76), (66, 81), (68, 88)]},
        },
        "attack": {
            "base": {"near": [(14, 16), (8, 26), (4, 32)], "far": [(24, 16), (26, 14), (22, 14)],
                     "near leg": [(26, 38), (20, 46), (16, 54)], "far leg": [(26, 38), (36, 46), (40, 54)]},
            "ours": {"near": [(50, 58), (48, 63), (48, 68)], "far": [(62, 54), (60, 56), (58, 56)],
                     "near leg": [(60, 76), (52, 82), (48, 89)], "far leg": [(64, 75), (74, 79), (83, 86)]},
        },
        "cast": {
            "base": {"near": [(10, 15), (4, 22), (5, 16)], "far": [(27, 15), (37, 21), (38, 16)],
                     "near leg": [(18, 37), (12, 42), (10, 50)], "far leg": [(18, 37), (26, 42), (28, 50)]},
            "ours": {"near": [(48, 58), (44, 49), (40, 39)], "far": [(67, 54), (76, 60), (79, 61)],
                     "near leg": [(55, 75), (52, 81), (51, 86)], "far leg": [(58, 76), (66, 81), (68, 88)]},
        },
    },
    "azrael": AZ,
    "azrael_winged": dict(AZ, _base="azrael"),
}


# What the audit found, checked by eye at 4x on top of the numbers (the heroes are approved; reported only).
FINDINGS = {
    "rooker": ["attack, near arm: the forward hands float in front of the hat brim; the sleeve ends about 5 px "
               "behind them (a gap at rows 43-48, x 42-47), so the hands read as coming out of the brim. A break.",
               "idle, far arm: the raised hand sits on the shoulder with no forearm showing (covered by the hair). Plausible.",
               "cast, both arms: connected through the sleeves under the brim."],
    "thump": ["idle and cast, far arm: under the leaf mantle; only a brown fist edge shows at the mantle's right. Covered, not readable.",
              "attack, far arm: entirely under the mantle; the staff's upper end enters the mantle where that hand would grip. Covered.",
              "attack, between the legs: a stray 1-2 px sliver at x 62-64, rows 81-90, and the back leg ends in a 2 px boot stub.",
              "cast, near arm: a straight wrapped rod from the mantle to the fist, no elbow. Connected, but stiff."],
    "azrael": ["attack, under the back thigh: a stray 1 px dark sliver at x 65-67, rows 72-79 (left from the base leg). "
               "Every arm and leg traces back to the body.",
               "idle and attack, both dagger arms: the forearms run straight from the torso to the fists with no upper arm or "
               "elbow showing. Connected, but stiff."],
    "azrael_winged": ["the same body as Azrael: the same sliver and stiff forearms; the wings root on the back."],
}


def joints_of(mod):
    return getattr(mod, "JOINTS", None) or AUDIT.get(mod.__name__, {})


def base_mod(mod):
    """The module whose base frames the joints refer to (the winged set's body is Azrael's, on Bowie)."""
    b = AUDIT.get(mod.__name__, {}).get("_base")
    return importlib.import_module(b) if b else mod


def base_frame(mod, k):
    m = base_mod(mod)
    sheet, i = m.BASE_FRAMES[k]
    f = Image.new("RGBA", (B.N, B.N), (0, 0, 0, 0))
    f.alpha_composite(S.sprite_image(sheet, i), m.BASE_AT[k])
    return f


def draw(im, chains, k=4):
    big = B.preview(im, k, bg=(72, 78, 86, 255))
    d = ImageDraw.Draw(big)
    for name, pts in chains.items():
        c = [(x * k + k // 2, y * k + k // 2) for x, y in pts]
        d.line(c, fill=LINE[name], width=2)
        for i, (x, y) in enumerate(c):
            r = 4
            d.ellipse([x - r, y - r, x + r, y + r], fill=COL[min(i, 2)], outline=(0, 0, 0, 255))
    return big


def lines_for(mod, k, frame):
    js = joints_of(mod).get(k)
    out = []
    if not js:
        return ["%s: no joints recorded" % k]
    for name, pts in js["ours"].items():
        ok, share = B.connected(frame, pts)
        parts = ", ".join("%s (%d,%d)" % (n, x, y) for n, (x, y) in zip(NAMES[name], pts))
        out.append("%s, %s %s: %s, %s (%.0f%% of the line on the figure)" % (
            k, name, "arm" if "leg" not in name else "", parts, "connected" if ok else "NOT connected", 100 * share))
    return [l.replace("  ", " ") for l in out]


def panel(mod, frames, k=4):
    """A panel: per frame, the base with its joints and ours with its joints, at 4x, and the lines."""
    from present import font
    FS, FM = font(14), font(12, mono=True)
    cells, text = [], []
    for name, fr in frames.items():
        js = joints_of(mod).get(name)
        if not js:
            continue
        ox, oy = base_mod(mod).BASE_AT[name]
        base = {n: [(x + ox, y + oy) for x, y in p] for n, p in js["base"].items()}
        cells.append((name, draw(base_frame(mod, name), base, k), draw(B.to_image(fr, mod.PAL), js["ours"], k)))
        text += lines_for(mod, name, fr)
    if not cells:
        return None, text
    W = len(cells) * (2 * B.N * k + 40)
    H = 24 + B.N * k + 20 + 16 * len(text) + 10
    out = Image.new("RGBA", (W, H), (88, 94, 102, 255))
    d = ImageDraw.Draw(out)
    for i, (name, a, b) in enumerate(cells):
        x = i * (2 * B.N * k + 40)
        d.text((x + 4, 4), "%s: base (left), ours (right). Dots: shoulder/hip red, elbow/knee yellow, fist/ankle cyan" % name,
               fill=(240, 240, 240, 255), font=FS)
        out.alpha_composite(a, (x, 24))
        out.alpha_composite(b, (x + B.N * k + 8, 24))
    for j, line in enumerate(text):
        d.text((4, 24 + B.N * k + 12 + j * 16), line, fill=(240, 240, 240, 255), font=FM)
    return out, text


def sheet(modname, frames_fn="frames"):
    mod = importlib.import_module(modname)
    fr = getattr(mod, frames_fn)()
    im, text = panel(mod, fr)
    out = os.path.join(GAME, ".snaps", "art", "battle", "%s-joints.png" % modname)
    if im:
        im.save(out)
    return out, text


if __name__ == "__main__":
    names = ["rooker", "azrael", "azrael_winged", "thump", "vicas"] if "--audit" in sys.argv else sys.argv[1:]
    for n in names:
        out, text = sheet(n)
        print(out)
        print("\n".join("  " + t for t in text))
        for f in FINDINGS.get(n, []):
            print("  by eye: " + f)
