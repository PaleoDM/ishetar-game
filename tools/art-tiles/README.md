# art-tiles: the 24×24 terrain tileset

This folder holds the terrain tiles, drawn as palette-keyed grids by code. It uses plain Python and PIL. Run every script with `python3 -I` from this folder. The rules the tiles follow are in `planning/design/tile-grammar.md`.

**Approved and wired:** `export.py` writes every tile and object the Chapter 1 maps use to `content/ishetar/art/tiles/` and `sprites/` (from `tiles.py` and `objects.py`). `battlemaps.py` builds the five Chapter 1 battle maps, and `sidebyside.py` writes their review images beside the original paintings.

| File | What it does |
|---|---|
| `kit.py` | The shared palette (the 11 ramps of pass 1, the slate ramp for the town, the teal for the maple's pond, Phase 6's maple leaves `4`-`9`, the under-crown shade `T` and the sea `! $ % & *`, and note 52's cliff-top: the dry olive ground `( ) [ ] { }`, its scrub `: ; < >` and its grey rock `+ - = @ ^ ~`), the 24×24 keyed grid, stamps, a scatter that measures distance on the torus, and rendering. |
| `tiles.py` | Every tile id the maps use, with its variants and edge overlays. `python3 -I tiles.py` prints the colour counts; `python3 -I tiles.py grass 0` prints one variant as rows. |
| `town.py` | The town of Ishetar's tiles (Q-23): sand, shallows, dock, soil, wheat, crops, fence, the round square, the town wall and its gate arch, four roofs, three walls and four doors. `tiles.build()` adds them. |
| `objects.py` | The town's objects (Q-23): the well, the rowboat, four hanging signs, Pelor's sun, Rowena's banner, the forge chimney, an anvil, barrels and nets (redrawn by hand in Q-36 as a net sagging between two poles, note 5). Outlined like the sprites, in the tileset's palette. `--png` writes `out/obj-<id>.png` for the review sheet. |
| `coast.py` | The world map's pieces (D-188): the grey rocky shore and its rocks, the ridge, the dry highland and its hills, and three 2x2 pieces (the town of Ishetar, the Hunting Paths' palisade fort, the Old Maple); the signpost object, Quetzi's shrine as one cell of small ruins (`quetzi-ruins`, Q-36, note 22), and the den's cave mouth (`denMouth`, note 47: the user's pick of three drafts, an arch cut into one of the tan hills, one open square drawn under the hero). Drawn by hand: literal rows, run-length rows (`"j8 k l3"`) and hand-placed stamps, no rng. `tiles.build()` and `objects.build()` add them. |
| `battle.py` | Chapter 1's battle-map pieces (Q-36, Phase 6), drawn by hand like `coast.py`: the South Gate's wall walk and tower tops, its streaked field grass and its big trees (`fieldTree`: one tile whose edges round a cluster of squares off into one crown); the Hunting Paths' pines, undergrowth, two-cell logs and boulder piles (`boulders`, rounded off the same way); Quetzi's Shrine's dais, steps, broken walls, its muted sea (`sea0`/`sea1`) and its rocky cliff-top (note 52: `cliffGround` for its grass, `cliffScrub` for its flowers, `cliffBrush`, thick scrub placed by hand, and `cliffRock`, grey outcrops rounded off as the boulders are, for its ridge); the Hellhound Den's dusty floor, single big boulders, dark rock, fire niche and cave mouth (`denArch*`: the arch over the passage, its columns and shade as edges). `build()` adds the Old Maple's pieces from `maple.py`. |
| `maple.py` | The Old Maple (Phase 6, note 42): the crown as maple leaves massed in lit clusters, hashed in two bands (`canopy`, `canopyShade`), and its lower edge, the three cells that hang lower, the trunk and its roots as one picture cut into cells (`mapleHem*`, `mapleHang*`, `mapleBole*`, `roots`, `mapleRoots*`, `spring`); the pond, the moss meadow, the banks' big stones, the rocks, the lantern and the stepping stones. |
| `arena.py` | **Draft, not wired in.** The training arena (the user's design: a 12×12 practice paddock behind the tavern). Writes `drafts/training-arena.map.json` (rows, legend, the proposed terrain entries, the hero starts, the three dummy squares and the spawn) and `drafts/<tile>.json` for its new tiles: `hayBale` (a straw bale drawn by hand on the path's dirt; terrain a copy of the fallen log, rough +1 Defense, "Hay bale") and `fenceRingA`/`fenceRingB` (the fence's own art and terrain, alternating round a ring at the map's edge so the rails never run off the map). Renders to `.snaps/art/arena/` and prints its checks, including `export.py`'s tile asserts. The drafts sit outside `content/` so the game never loads them. |
| `battlemaps.py` | Writes the five Chapter 1 battle maps' rows and legend (and only those: the units, drops and flags are the content's) from the original's grids in `tools/original-ref/grids/`, laid out by hand after its paintings, with the user's changes (notes 11, 12, 20, 23, 33, 37). Its header records which window of the original each map keeps. Prints a check per map: everyone on ground they can enter, every hero able to reach every enemy, how far the closest enemy still is from a hero after its first move, and that every piece drawn for a square (`CLONE_OF`) has its terrain's kind, land effect and label exactly (the shrine's cliff-top names what is drawn instead, `OWN_LABEL`: Stony, Scrub, Brush, Rocks). |
| `sidebyside.py` | `python3 -I sidebyside.py <the original game's folder>` writes `.snaps/art/battlemaps/<id>-vs-original.png` (ours at 2x with the units in place, beside the painting cropped to the kept window) and a 1x copy for the master review sheet. |
| `export.py` | Writes `content/ishetar/art/tiles/<tile>.json` (palette, variants, edges), `index.json` (the variant hash and the edge rules) and `objects/<id>.json` (each object as a whole sheet: key, size, palette, rows). It also exports Chapter 2's approved Red Vale art from `drafts/redvale/` (below). |
| `mock.py` | Writes the review images to `.snaps/art/tiles/`, reading the exported JSON: `tiles-pass1.png`, `town-mock.png` and `road-mock.png`. `python3 -I mock.py map:<id>` writes a 2x scratch render of any map or encounter. `python3 -I mock.py town-sheet town-original` writes `town-tiles-pass1.png` and `town-original-mock.png` (the latter from the scratch map `.snaps/art/tiles/town-original.json`, with objects and heroes). `python3 -I mock.py coast-sheet coast-map` writes `world-map-tiles.png` and `.snaps/q26c/world-map-dressed.png` (the world map with its objects beside the original `travel.jpg`). |
| `study.py` | Measures the reference tiles in `art-reference/sf2/tiles/`, or ours with `--ours`. It reads the references at run time and stores no SEGA pixels. |

**Order:** `tiles.py` → `export.py` → `mock.py`. For the battle maps: `export.py` → `battlemaps.py` → `sidebyside.py`.

**Pieces drawn for one square (Phase 6):** a battle map's set piece (the maple's lower crown, the den's arch) is one picture cut into cells, each its own tile id and its own terrain entry in `terrain.json`, a copy of the terrain the square had (kind, land effect, label), named in `battlemaps.py`'s `CLONE_OF`. The art changes; the ground doesn't, and the terrain port, reachability and starting-gap checks see the same map.

**Encounter legends (Q-36):** a battle map may name its own characters for terrain ids in its `legend` (the compiler reads it first, then `terrain.json`'s chars). `mock.py map:<id>` and `content/ishetar/art/maps.test.ts` honour it.

## Chapter 2: the Red Vale (exported, not yet wired)

The `redvale*.py` scripts draw the Red Vale and write their drafts to `drafts/redvale/`; each script's header says what it draws. `export.py` copies the approved drafts into the game's folders, unchanged but for `source`:
- **36 tiles** into `content/ishetar/art/tiles/`: the overland set and the village's 2×2 overworld piece (D-292), the Pool's still pool and the Spear's pieces (D-322), the Hollow's (D-331) and Kareth's map's (D-339). Until they are wired, `index.json` lists them under `chapter2`, not `tiles`, so the kit and its tests don't change. **Wiring** is `python3 -I export.py --wire-ch2`: they join `tiles` and `animate`, and `path.json` gets the vale's olive lip (`redvale.PATH_EDGES` and the Hollow's, one edge a side). Then the ids go into `keys.ts` and `catalog.json`, and the terrain into `terrain.json` (proposed in `drafts/redvale/redvale.json` → `terrain` and each map's `newTerrain`).
- **21 objects** into `tiles/objects/<id>.json` (registered by `objects.ts` under `obj-<id>`): the four overworld places (Kareth's tall 24×32 version), Pinto's wagon (D-344, on a 72 px sheet with its first cell clear, as the boat), Melora's shrine `melora-shrine-cradle` (version A, D-333) and the village's fifteen pieces (D-357). The ids are the ones the layout drafts name.
- **Kareth on his pike** (D-339) into `sprites/kareth-varn-pike-object.json`: 72×72, three frames (the crows), anchored bottom-centre on the pike's square.
- **The layouts** stay in `drafts/redvale/`: the overworld (`red-vale-map.json`), the five battle maps (`battle/*.json`: fight 1's ambush, the Pool, the Spear, the Hollow, Kareth's map with fight 5's starts) and the village (`village/vegepygmy-village.json`), each with its legend, starts and proposed terrain. Their review images are in `.snaps/art/` (outside git).
- **Not exported:** the alternatives the user didn't pick (`places/kareth-pike-short.json`, Melora's statues and the other two shrines).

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

## The world map (D-188)

`maps/world-map.json` (The Ishetar Coast) is dressed with `coast.py`'s pieces. The layout reference is the user's painted original (`Archive/Ishetar Web Game/ishetar-game/public/assets/maps/travel.jpg`), read for placement, colour and mood only. Every piece keeps the kind of the stand-in it replaced, so the walkable routes, the funnel and the gates are unchanged.
- **Shore** `q` (open) replaces sand; **shore rocks** `Q` replace the rocks on the shore strip.
- **Ridge** `G` (blocked): a raised rock spine with a lit lip north and west, a dark lip east and a cliff face where its south neighbour isn't ridge, so a run of ridge cells draws its own escarpment.
- **Highland** `e` (open) is the dry skirt at the hills' foot; **hills** `E` (blocked) sit on the same ground, so they meet it without a seam.
- **The 2x2 pieces** are laid out `56`/`78` (the town), `[]`/`{}` (the fort) and `()`/`<>` (the Old Maple).
- **The signpost** object stands for the Old Maple's and the Red Vale Pass's signs.
