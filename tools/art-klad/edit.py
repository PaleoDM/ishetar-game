"""Edit a grid file pixel by pixel: python3 -I edit.py <in.txt> <out.txt> 'x,y=C x0-x1,y=C ...' (C: a legend char)."""
import sys


def load(path):
    legend, rows = open(path).read().split("\n\n", 1)
    return legend, [list(r) for r in rows.strip("\n").split("\n")]


def save(path, legend, rows):
    open(path, "w").write(legend + "\n\n" + "\n".join("".join(r) for r in rows) + "\n")


def apply(rows, spec):
    for item in spec.split():
        where, ch = item.split("=")
        xs, ys = where.split(",")
        x0, x1 = (int(v) for v in xs.split("-")) if "-" in xs else (int(xs),) * 2
        y0, y1 = (int(v) for v in ys.split("-")) if "-" in ys else (int(ys),) * 2
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                rows[y][x] = ch
    return rows


if __name__ == "__main__":
    legend, rows = load(sys.argv[1])
    save(sys.argv[2], legend, apply(rows, " ".join(sys.argv[3:])))
