# art-tiles: the 24×24 terrain tileset

This folder holds the terrain tiles, drawn as palette-keyed grids by code. It uses plain Python and PIL. Run every script with `python3 -I` from this folder. The rules the tiles follow are in `planning/design/tile-grammar.md`.

| File | What it does |
|---|---|
| `kit.py` | The shared 52-key palette (11 ramps; the slate ramp was added for the town), the 24×24 keyed grid, stamps, a scatter that measures distance on the torus, and rendering. |
| `tiles.py` | Every tile id the maps use, with its variants and edge overlays. `python3 -I tiles.py` prints the colour counts; `python3 -I tiles.py grass 0` prints one variant as rows. |
| `town.py` | The town of Ishetar's tiles (Q-23): sand, shallows, dock, soil, wheat, crops, fence, the round square, the town wall and its gate arch, four roofs, three walls and four doors. `tiles.build()` adds them. |
| `objects.py` | The town's objects (Q-23): the well, the rowboat, four hanging signs, Pelor's sun, Rowena's banner, the forge chimney, an anvil, barrels and nets. Outlined like the sprites, in the tileset's palette. |
| `export.py` | Writes `content/ishetar/art/tiles/<tile>.json` (palette, variants, edges), `index.json` (the variant hash and the edge rules) and `objects/<id>.json` (each object as a whole sheet: key, size, palette, rows). |
| `mock.py` | Writes the review images to `.snaps/art/tiles/`, reading the exported JSON: `tiles-pass1.png`, `town-mock.png` and `road-mock.png`. `python3 -I mock.py map:<id>` writes a 2x scratch render of any map or encounter. `python3 -I mock.py town-sheet town-original` writes `town-tiles-pass1.png` and `town-original-mock.png` (the latter from the scratch map `.snaps/art/tiles/town-original.json`, with objects and heroes). |
| `study.py` | Measures the reference tiles in `art-reference/sf2/tiles/`, or ours with `--ours`. It reads the references at run time and stores no SEGA pixels. |

**Order:** `tiles.py` → `export.py` → `mock.py`.

## Provenance (D-097, D-103)

- **No SF2 tile is a base.** Every tile is original drawing. The references were studied for numbers only: palette size, base share, cluster size, course sizes, and how edges are hidden. `study.py` prints those numbers.
- **Nothing was traced, sampled or resampled from the reference sheets.**
- **The palette is our own,** picked for Ishetar and for contrast with the approved sprites. The only thing it shares with SF2 is pure black for object outlines, which follows our own sprite grammar.
- **The town pass (Q-23) is original drawing too.** No reference sheet was opened for it: it follows the grammar's numbers (courses, bevels, base share, at most 15 colours a tile). Its layout reference is the user's own original map (`Archive/.../ishetar_new.jpg`), read for placements and proportions only. The objects follow our sprite grammar (1 px black outline, at most 16 colours).

## Wired in

`content/ishetar/art/tiles.ts` registers the JSON as the pack's tile kit (`src/art/tileKit.ts`): it picks each cell's variant with `index.json` → `variantHash`, draws the edges whose rules hold in file order, and keeps frame 0 variant k ↔ frame 1 variant k when animating (water0/water1, shallows0/shallows1). The town's objects are registered from `tiles/objects/*.json` by `content/ishetar/art/objects.ts`. A new tile id also needs its entry in `TILE_INDEX` (`content/ishetar/art/keys.ts`) and `catalog.json` → `tiles`, and a new object its entries in `ObjectKey` and `catalog.json` → `objects` (the art tests check both).

## The town (Q-23)

Laid out with the legend chars in `content/ishetar/terrain.json`. Pieces with a fixed shape:
- **The round square is exactly 5×5:** `1ooo2` / `ooooo` ×3 / `3ooo4`, with grass around it and cobble roads (`:`) entering at the middle of a side. The corner pieces carry the circle, and a plaza tile next to a corner draws the rest of the arc (an edge keyed on that neighbour), so the block reads as a true circle of radius 60 px.
- **North and south gates:** `LL=LL` over `g#A#g` in the wall row (slate tower roofs, guard-house doors on the outside tiles, arrow slits beside the arch). For the south gate the roofs sit on the town side.
- **East gate (a north–south wall):** down the wall column `L`, `L`, `g`, the road, `L`, `L`, `#`.
- **Docks** run east–west into the sea; their front beam, piles and end draw where water touches them. **Boats** are objects two cells wide.
- **Buildings** are roof rows over a wall row with a door; a wall row under a roof gets a window when another wall row is below it.
