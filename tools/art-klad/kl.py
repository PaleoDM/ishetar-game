"""Helpers around the klad CLI for Lyra's map sprite.

  python3 -I kl.py put <frame> <grid.txt>     clear the frame's drawing and write the grid (one klad apply)
  python3 -I kl.py look <frame> <name>        export the frame at 1x and 8x to .snaps/art/map/work and run klad check
  python3 -I kl.py read <frame>               klad pixels --plain of the frame
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KLAD = os.path.join(HERE, "..", "vendor", "klad", "target", "release", "klad")
BUNDLE = os.path.join(HERE, "lyra.klad")
SNAPS = os.path.join(HERE, "..", "..", ".snaps", "art", "map", "work")
ENV = dict(os.environ, KLAD_UPDATE_FEED="/dev/null")


def klad(*args, stdin=None, check=True):
    r = subprocess.run([KLAD, *args], input=stdin, capture_output=True, text=True, env=ENV)
    if check and r.returncode != 0:
        sys.exit(f"klad {' '.join(args)} failed:\n{r.stdout}\n{r.stderr}")
    return r.stdout + r.stderr


def parse_grid(path):
    text = open(path).read()
    legend_txt, rows_txt = text.split("\n\n", 1)
    legend = {}
    for line in legend_txt.splitlines():
        line = line.strip()
        if not line or line.startswith("//"):
            continue
        ch, name = [p.strip() for p in line.split("=", 1)]
        legend[ch] = name
    rows = [r for r in rows_txt.splitlines() if r.strip() and not r.startswith("//")]
    return legend, rows


def put(frame, grid, bundle=BUNDLE, layer="l1"):
    legend, rows = parse_grid(grid)
    cel = json.loads(klad("strokes", bundle, layer, "--frame", str(frame), "--json"))
    ops = []
    ids = [m["address"] for m in cel["strokes"] + cel["fills"]]
    if ids:
        ops.append({"op": "rm", "ids": ids})
    legend = {k: v for k, v in legend.items() if v != "empty"}
    ops.append({"op": "pixel", "layer": layer, "frame": frame, "rows": rows, "legend": legend, "at": [0, 0]})
    print(klad("apply", bundle, stdin="\n".join(json.dumps(o) for o in ops) + "\n").strip())


LEGEND = {
    "K": "ink", "h": "hair1", "H": "hair2", "I": "hair3", "s": "skin1", "S": "skin2",
    "y": "gold1", "Y": "gold2", "z": "gold3", "Z": "gold4", "c": "mail", "t": "grey", "T": "cloth", "U": "white",
}


def dump(frame, bundle=BUNDLE):
    """The frame as a grid in this sprite's fixed legend (the form put reads)."""
    d = json.loads(klad("pixels", bundle, "l1", "--frame", str(frame), "--json"))
    by_name = {v: k for k, v in LEGEND.items()}
    remap = {ch: by_name[e["name"]] for ch, e in d["legend"].items()}
    remap[d["empty"]] = "."
    out = [f"{k} = {v}" for k, v in LEGEND.items()] + [""]
    out += ["".join(remap[c] for c in row) for row in d["rows"]]
    return "\n".join(out) + "\n"


def look(frame, name, bundle=BUNDLE):
    os.makedirs(SNAPS, exist_ok=True)
    for s in (1, 8):
        klad("export", bundle, "--frame", str(frame), "--scale", str(s), "-o", os.path.join(SNAPS, f"{name}@{s}x.png"))
    print(klad("check", bundle, "--frame", str(frame), check=False).strip())


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "put":
        put(int(sys.argv[2]), sys.argv[3])
    elif cmd == "look":
        look(int(sys.argv[2]), sys.argv[3])
    elif cmd == "dump":
        sys.stdout.write(dump(int(sys.argv[2])))
    elif cmd == "read":
        print(klad("pixels", BUNDLE, "l1", "--frame", sys.argv[2], "--plain"))
