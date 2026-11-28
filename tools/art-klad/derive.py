"""Frames made from other frames as text: python3 -I derive.py <step>."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edit import load, save  # noqa: E402

G = os.path.join(os.path.dirname(os.path.abspath(__file__)), "grids")


def paste(rows, x0, y0, block):
    for dy, s in enumerate(block):
        for dx, ch in enumerate(s):
            if ch != " ":
                rows[y0 + dy][x0 + dx] = ch


def down_b():
    """Walk pose B: the body one pixel higher, the left foot back and lifted, the right foot planted."""
    legend, a = load(os.path.join(G, "down-a-7-final.txt"))
    b = [r[:] for r in a[1:]] + [list("." * 24)]
    paste(b, 6, 19, [
        "KttcKKttcK",
        "KzYYKKttcK",
        "KyyyKKzYYK",
        ".KKK.KyyyK",
        "......KKK.",
    ])
    save(os.path.join(G, "down-b-7-final.txt"), legend, b)


def up_b():
    """Back walk pose B: the body one pixel higher, the left foot planted, the right foot lifted."""
    legend, a = load(os.path.join(G, "up-a-7-final.txt"))
    b = [r[:] for r in a[1:]] + [list("." * 24)]
    paste(b, 7, 19, [
        "KtccKKtccK",
        "KtccKKzYYK",
        "KzYYKKyyyK",
        "KyyyKKKKK.",
        ".KKK......",
    ])
    save(os.path.join(G, "up-b-7-final.txt"), legend, b)


def right_b():
    """Side walk pose B (passing): the body one pixel higher, the near leg planted under it, the far leg (darker) swinging past with its foot lifted."""
    legend, a = load(os.path.join(G, "right-a-7-final.txt"))
    b = [r[:] for r in a[1:]] + [list("." * 24)]
    for y in range(19, 24):
        for x in range(3, 18):
            b[y][x] = "."
    paste(b, 6, 19, [
        ".KccttcK.",
        "KyyKttcK.",
        "KyyyKzYYK",
        ".KKKKyyyyK",
        ".....KKKK.",
    ])
    save(os.path.join(G, "right-b-7-final.txt"), legend, b)


# Relighting the mirrored side view so the light stays at the upper left: (x, y, colour) with y counted
# for pose A; pose B's body is the same one pixel higher. The legs are relit per pose.
LEFT_BODY = (
    "4,1=Z 3,2=Z 4,2=z 5,2=z 2,3=Z 3-5,3=z 6,3=Y 3,4=z 4,4=Y 5,4=Y "
    "10,3=H 11,3=I 12,3=I 13,3=H 14,3=H 15,3=h "
    "9,4=H 10,4=I 11-14,4=H 15,4=h "
    "9-13,5=H 14,5=h "
    "9-11,6=H 12,6=h 13,6=H 14,6=h 15,6=h "
    "12,7=h 13,7=H 14,7=h 15,7=h "
    "12,8=h 13,8=H 14,8=h 15,8=h "
    "8,9=S 9,9=S 10,9=S 11,9=s 12,9=h 13,9=H 14,9=h 15,9=h "
    "9,10=S 10,10=S 11,10=s "
    "11,11=Z 12,11=Z 13,11=z 14,11=z 15,11=Y "
    "8,12=U 9,12=T 11,12=Z 12-15,12=z 16,12=Y "
    "8,13=U 9,13=T 11,13=z 12-15,13=Y 16,13=y "
    "7,14=z 8,14=Z 9,14=Z 10,14=z 11,14=Y 13,14=t 14,14=c 5,14=S 6,14=S "
    "7,15=z 8,15=z 9-11,15=Y 5,15=S 6,15=s "
    "8,16=Y 9,16=z 10-12,16=Y 13,16=y 14,16=y "
    "8,17=U 9,17=T 10,17=T 11,17=t "
    "8,18=U 9,18=T 10,18=T 11,18=t"
)
LEFT_LEGS_B = "9,18=U 10,18=T 11,18=t 11,19=t 12,19=t 13,19=c 11,20=t 12,20=t 13,20=c 10,21=z 11,21=Y 12,21=Y"
LEFT_LEGS_A = "9,19=U 10,19=T 11,19=t 9,20=t 10,20=t 11,20=c 15,20=t 16,20=c 17,20=c 8,21=z 9,21=Y 10,21=Y 16,21=z 17,21=Y 18,21=Y"


def shifted(spec, dy):
    out = []
    for item in spec.split():
        where, ch = item.split("=")
        xs, ys = where.split(",")
        if "-" in ys:
            a, b = (int(v) + dy for v in ys.split("-"))
            ys = f"{a}-{b}"
        else:
            ys = str(int(ys) + dy)
        if not ys.startswith("-"):
            out.append(f"{xs},{ys}={ch}")
    return " ".join(out)


if __name__ == "__main__":
    globals()[sys.argv[1].replace("-", "_")]()
