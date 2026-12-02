"""Master review sheets (D-169): every character's current art, one sheet per kind, labelled by status.

    python3 -I sheets.py            # writes .snaps/art/ALL-map-sprites.png, ALL-battle-sprites.png, ALL-portraits.png

What each entry shows and its status live in status.json beside this file. Edit it when the user approves something,
or when a new piece is drawn. An entry is either "json" (a sprite file the game loads, in content/ishetar/art/sprites)
or "png" (a rendered strip from a tool's out/ folder, or any image under ishetar/). An entry may set "scale" (default: the
kind's). Statuses: approved, in-game-draft, review, set-aside.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ISH = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ISH, ".snaps", "art")
BG = (40, 42, 52)
TEXT = (230, 230, 230)
COLOURS = {
    "approved": (90, 190, 110),
    "in-game-draft": (230, 170, 60),
    "review": (90, 150, 240),
    "set-aside": (140, 140, 140),
}
LABELS = {
    "approved": "approved",
    "in-game-draft": "in game (draft, not approved)",
    "review": "awaiting your review",
    "set-aside": "set aside",
}
MAP_ORDER = ["up0", "up1", "right0", "right1", "left0", "left1", "down0", "down1"]
SCALE = {"map": 3, "battle": 1, "portrait": 2}


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def render_json(path, kind):
    d = json.load(open(path))
    rgb = d.get("format") == "rgb"  # a full-colour portrait: rows of rrggbb pixels, no palette
    pal = {} if rgb else {k: hexrgb(v) for k, v in d["palette"].items()}
    frames = d["frames"]
    keys = [k for k in MAP_ORDER if k in frames] if kind == "map" else list(frames.keys())
    if kind == "battle":
        keys = [k for k in keys if k in ("idle0", "attack1", "cast0")] or keys[:3]
    rows0 = frames[keys[0]]
    h, w = len(rows0), d["width"] if rgb else len(rows0[0])
    strip = Image.new("RGBA", (w * len(keys), h), (0, 0, 0, 0))
    for i, k in enumerate(keys):
        for y, row in enumerate(frames[k]):
            if rgb:
                for x in range(w):
                    strip.putpixel((i * w + x, y), hexrgb(row[x * 6:x * 6 + 6]) + (255,))
                continue
            for x, ch in enumerate(row):
                if ch in pal:
                    strip.putpixel((i * w + x, y), pal[ch] + (255,))
    return strip


def load(entry, kind):
    if "json" in entry:
        p = os.path.join(ISH, "content", "ishetar", "art", "sprites", entry["json"])
        return render_json(p, kind) if os.path.exists(p) else None
    p = os.path.join(ISH, entry["png"])
    return Image.open(p).convert("RGBA") if os.path.exists(p) else None


def expand(sections):
    """A section may list items, or a glob ("json:*-map.json" or "png:tools/x/out/*.png") for everything not listed
    elsewhere in this kind, minus names containing any "skip" word. Globbed items take the section's status."""
    import glob as G
    listed = {e.get("json") or e.get("png") for sec in sections for e in sec.get("items", [])}
    out = []
    for sec in sections:
        if "glob" not in sec:
            out.append(sec)
            continue
        how, pat = sec["glob"].split(":", 1)
        base = os.path.join(ISH, "content", "ishetar", "art", "sprites") if how == "json" else ISH
        items = []
        for p in sorted(G.glob(os.path.join(base, pat))):
            rel = os.path.relpath(p, base)
            if rel in listed or any(w in rel for w in sec.get("skip", [])):
                continue
            name = os.path.basename(rel).rsplit(".", 1)[0]
            items.append({how: rel, "name": name, "status": sec["status"]})
        out.append({"name": sec["name"], "items": items})
    return out


def build(kind, sections, title):
    s = SCALE[kind]
    rendered = []
    for sec in expand(sections):
        items = []
        for e in sec["items"]:
            im = load(e, kind)
            if im is None:
                items.append((e, None))
                continue
            k = e.get("scale", s)  # an entry may set its own scale (Q-36's battle maps are shown at 1x)
            items.append((e, im.resize((im.width * k, im.height * k), Image.NEAREST)))
        rendered.append((sec["name"], items))
    pad, label_w = 10, 230
    width = max([label_w + pad * 3 + (im.width if im else 200) for _, its in rendered for _, im in its] + [900])
    height = 60 + sum(34 + sum((im.height if im else 20) + pad for _, im in its) for _, its in rendered)
    sheet = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(sheet)
    d.text((pad, pad), title, fill=TEXT)
    d.text((pad, pad + 18), "  ".join(f"[{LABELS[k]}]" for k in COLOURS), fill=(170, 170, 170))
    y = 60
    for name, its in rendered:
        d.text((pad, y + 8), name, fill=(240, 210, 120))
        y += 34
        for e, im in its:
            col = COLOURS.get(e.get("status", "review"), TEXT)
            d.rectangle((pad, y, pad + 6, y + max(12, (im.height if im else 20) - 2)), fill=col)
            d.text((pad + 12, y + 2), e["name"], fill=TEXT)
            d.text((pad + 12, y + 16), LABELS.get(e.get("status", "review"), ""), fill=col)
            if e.get("note"):
                d.text((pad + 12, y + 30), e["note"][:34], fill=(160, 160, 160))
            if im:
                sheet.paste(im, (label_w, y), im)
            else:
                d.text((label_w, y + 2), "(missing file)", fill=(200, 90, 90))
            y += (im.height if im else 20) + pad
    out = os.path.join(OUT, f"ALL-{kind}-sprites.png" if kind != "portrait" else "ALL-portraits.png")
    sheet.save(out)
    return out


def main():
    status = json.load(open(os.path.join(HERE, "status.json")))
    titles = {
        "map": "ALL MAP SPRITES (24x24, 8 frames: up, right, left, down), 3x",
        "battle": "ALL ATTACK-SCENE SPRITES (96x96: idle, attack, cast), 1x",
        "portrait": "ALL PORTRAITS (48x64: neutral, then talking and eyes closed where they exist), 2x",
    }
    for kind in ("map", "battle", "portrait"):
        print(build(kind, status[kind], titles[kind]))


if __name__ == "__main__":
    sys.exit(main())
