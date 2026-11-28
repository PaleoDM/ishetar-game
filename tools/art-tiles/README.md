# art-tiles: the 24×24 terrain tileset

This folder holds the terrain tiles, drawn as palette-keyed grids by code. It uses plain Python and PIL. Run every script with `python3 -I` from this folder. The rules the tiles follow are in `planning/design/tile-grammar.md`.

| File | What it does |
|---|---|
| `kit.py` | The shared 48-key palette, the 24×24 keyed grid, stamps, a scatter that measures distance on the torus, and rendering. |
| `tiles.py` | Every tile id the maps use, with its variants and edge overlays. `python3 -I tiles.py` prints the colour counts; `python3 -I tiles.py grass 0` prints one variant as rows. |
| `export.py` | Writes `content/ishetar/art/tiles/<tile>.json` (palette, variants, edges) and `index.json` (the variant hash and the edge rules). |
| `mock.py` | Writes the review images to `.snaps/art/tiles/`, reading the exported JSON: `tiles-pass1.png`, `town-mock.png` and `road-mock.png`. `python3 -I mock.py map:<id>` writes a 2x scratch render of any map or encounter. |
| `study.py` | Measures the reference tiles in `art-reference/sf2/tiles/`, or ours with `--ours`. It reads the references at run time and stores no SEGA pixels. |

**Order:** `tiles.py` → `export.py` → `mock.py`.

## Provenance (D-097, D-103)

- **No SF2 tile is a base.** Every tile is original drawing. The references were studied for numbers only: palette size, base share, cluster size, course sizes, and how edges are hidden. `study.py` prints those numbers.
- **Nothing was traced, sampled or resampled from the reference sheets.**
- **The palette is our own,** picked for Ishetar and for contrast with the approved sprites. The only thing it shares with SF2 is pure black for object outlines, which follows our own sprite grammar.

## Not wired in

The game still draws the placeholder strip in `content/ishetar/art/tiles.ts`. A coder wires in the JSON. They need to:
1. Pick each cell's variant with `index.json` → `variantHash` (the JS line is given there).
2. Draw the tile's edges whose rules hold, in file order, against the four neighbours' tile ids.
3. Keep water0 variant k ↔ water1 variant k when animating. Both have 2 variants, so the hash gives the same k.

Edges depend on neighbours, so a cell can no longer be a single index into one strip. The engine needs to bake each cell, or cache each (tile, variant, edge set) combination.
