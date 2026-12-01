"""Tile kit: the shared tileset palette, 24x24 keyed grids, stamps and rendering. Plain Python and PIL."""
import random
from PIL import Image

N = 24

# One shared palette for the whole tileset, dark to light, lit from the upper left: 12 ramps to Q-36 (the teal added
# for the Old Maple's pond), then Phase 6's maple leaves and under-crown shade, then Quetzi's Shrine's cliff-top (note 52).
PAL = {
    "#": 0x000000,                                                   # ink: object outlines only (as the sprites)
    # greens: grass, leaves
    "a": 0x1C3C14, "b": 0x2C5C1C, "c": 0x3C7C24, "d": 0x58A030, "e": 0x7CBC40, "f": 0xA8D860, "g": 0xD0F088,
    # earth: path, banks
    "h": 0x4C3018, "i": 0x74502C, "j": 0xA07C48, "k": 0xC4A068, "l": 0xE0C48C, "m": 0xF4E0B0,
    # cool stone: cobble, rock, shrine floor, cave
    "n": 0x24282C, "o": 0x444C54, "p": 0x687078, "q": 0x909AA0, "r": 0xB8C0C4, "s": 0xE0E4E4,
    # warm stone: walls, holy ground, rubble
    "t": 0x483830, "u": 0x786658, "v": 0xA89480, "w": 0xCCBCA4, "x": 0xECE0C8,
    # terracotta: roofs
    "y": 0x481410, "z": 0x842818, "A": 0xB8442C, "B": 0xE0703C, "C": 0xF8A868,
    # water
    "D": 0x0C2058, "E": 0x18408C, "F": 0x2464C0, "G": 0x4C90E0, "H": 0x94C8F4, "I": 0xF0F8F8,
    # wood
    "J": 0x3C2010, "L": 0x6C3C1C, "M": 0x9C6430, "N": 0xC89048, "O": 0xE8BC70,
    # gold
    "P": 0xF8E070, "Q": 0xD0A030, "R": 0x8C6418,
    # odds: holy light, cave dark, flower pink and violet
    "S": 0xFCF8E8, "U": 0x241C18, "W": 0xE8506C, "X": 0x9068D8,
    # slate (Q-23, the town): the gate and guard-house roofs, the library roof; muted blue like the original's gatehouses
    "K": 0x262C48, "V": 0x3C4C7C, "Y": 0x5A70A8, "Z": 0x8CA4D4,
    # teal (Q-36, the Old Maple's pond): clear shallow water over a sandy bottom, as the painted original has it
    "0": 0x1C5A5C, "1": 0x2C8080, "2": 0x5AAAA0, "3": 0xA8DCCC,
    # maple leaves (Phase 6, note 42), crimson shadow to amber, as the painting's autumn crown; gold glints are P
    "4": 0x380C10, "5": 0x781008, "6": 0xB82008, "7": 0xE04410, "8": 0xF87018, "9": 0xF8A828,
    # the shade under the crown (Phase 6): the painting's cool blue-grey dark behind the leaves and the trunk
    "T": 0x182028,
    # the open sea (Phase 6, Quetzi's Shrine): the painting's muted slate teal, deep to foam
    "!": 0x1C2C34, "$": 0x2C4450, "%": 0x3E5C64, "&": 0x688A8C, "*": 0xB8CAC4,
    # Quetzi's Shrine's cliff-top (note 52): the painting's dry olive ground, crack to lit blade tip
    "(": 0x303020, ")": 0x484028, "[": 0x605840, "]": 0x787050, "{": 0x908860, "}": 0xB0A878,
    # its scrub, dull olive greens, deep to lit
    ":": 0x283018, ";": 0x384828, "<": 0x506030, ">": 0x687840,
    # its rock outcrops: weathered warm grey, crevice to the sunlit top
    "+": 0x303028, "-": 0x484840, "=": 0x606058, "@": 0x808070, "^": 0xA0A090, "~": 0xC0C0B0,
}


class T:
    """A 24x24 keyed grid. '.' is transparent (overlays only)."""

    def __init__(self, fill="."):
        self.g = [[fill] * N for _ in range(N)]

    @classmethod
    def of(cls, rows):
        t = cls()
        assert len(rows) == N and all(len(r) == N for r in rows), [len(r) for r in rows]
        t.g = [list(r) for r in rows]
        return t

    def copy(self):
        return T.of(self.rows())

    def get(self, x, y, wrap=False):
        if wrap:
            return self.g[y % N][x % N]
        return self.g[y][x] if 0 <= x < N and 0 <= y < N else None

    def set(self, x, y, c, wrap=False):
        if wrap:
            self.g[y % N][x % N] = c
        elif 0 <= x < N and 0 <= y < N:
            self.g[y][x] = c

    def stamp(self, pat, x, y, wrap=False, only=None):
        """Paste a keyed pattern (list of strings); '.' skips. `only`: paint only over these keys."""
        for dy, row in enumerate(pat):
            for dx, c in enumerate(row):
                if c == ".":
                    continue
                if only is not None and self.get(x + dx, y + dy, wrap) not in only:
                    continue
                self.set(x + dx, y + dy, c, wrap)
        return self

    def over(self, other):
        """Composite another grid on top ('.' in other is transparent)."""
        for y in range(N):
            for x in range(N):
                if other.g[y][x] != ".":
                    self.g[y][x] = other.g[y][x]
        return self

    def rows(self):
        return ["".join(r) for r in self.g]

    def keys(self):
        return {c for r in self.g for c in r if c != "."}


def scatter(rng, n, w, h, mind, taken=None, margin=0, tries=400):
    """Up to n top-left points for w x h stamps, fully inside the tile, at least `mind` apart
    (distance measured on the torus so a tile also looks even when it repeats)."""
    pts = list(taken or [])
    out = []
    for _ in range(tries):
        if len(out) >= n:
            break
        x = rng.randint(margin, N - w - margin)
        y = rng.randint(margin, N - h - margin)
        cx, cy = x + w / 2, y + h / 2
        ok = True
        for (px, py) in pts:
            dx = min(abs(cx - px), N - abs(cx - px))
            dy = min(abs(cy - py), N - abs(cy - py))
            if dx * dx + dy * dy < mind * mind:
                ok = False
                break
        if ok:
            pts.append((cx, cy))
            out.append((x, y))
    return out


def rng(seed):
    return random.Random(seed)


def to_image(grid_rows, pal=PAL, bg=None):
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0) if bg is None else bg)
    px = im.load()
    for y, row in enumerate(grid_rows):
        for x, c in enumerate(row):
            if c != ".":
                v = pal[c]
                px[x, y] = ((v >> 16) & 255, (v >> 8) & 255, v & 255, 255)
    return im


def sprite_image(rows, pal_hex):
    """A 24x24 sprite frame from the exported sprite JSON (palette of '#rrggbb')."""
    pal = {k: int(v[1:], 16) for k, v in pal_hex.items()}
    return to_image(rows, pal)
