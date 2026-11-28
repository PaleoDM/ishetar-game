/**
 * TILE KITS AND THE NEIGHBOUR-EDGE PASS (architecture §10.2; additive, the swap test stays green).
 *
 * A campaign's art pack may register a TILE KIT: per tile id, a palette, one or more opaque variants and a
 * list of EDGE OVERLAYS. Each overlay names a side (n, e, s, w), a rule on the neighbour's tile id and
 * transparent-keyed rows. Given a map, `TerrainPlan` decides per cell
 *   1. which variant (a hash of x and y, so the same cell always gets the same art and maps don't repeat),
 *   2. which overlays (those whose rule holds for the neighbour on their side, in the kit's file order),
 *   3. which animation frame (an animated cell shows `frames[f % frames.length]`),
 * and rasterises each distinct composition once. The scenes put the results in a Phaser tilemap
 * (src/engine/terrainLayer.ts). Nothing here knows any campaign's tile names: the rules are data.
 *
 * Rule semantics (the artist's index.json and tools/art-tiles/mock.py agree with this):
 *   - the neighbour is the TILE id (not the terrain id) of the cell on that side, compared by its first frame;
 *   - a neighbour off the map counts as this cell's own tile, so map borders get no edges;
 *   - `when`: draw if the neighbour is in the list; `whenNot`: draw if it is not; `andS`: also require the
 *     south neighbour to be in the list (the house window).
 */
import { Img, type Palette } from './pixel';

export type EdgeSide = 'n' | 'e' | 's' | 'w';

export interface TileEdgeRule {
  side: EdgeSide;
  when?: readonly string[];
  whenNot?: readonly string[];
  andS?: readonly string[];
  /** size rows of size characters; '.' is transparent. */
  rows: readonly string[];
}

export interface TileArt {
  /** key -> "#RRGGBB" for every key the variants and edges use. */
  palette: Readonly<Record<string, string>>;
  /** Interchangeable, opaque, size x size rows. */
  variants: readonly (readonly string[])[];
  edges: readonly TileEdgeRule[];
}

export interface TileKit {
  size: number;
  tiles: Readonly<Record<string, TileArt>>;
}

/** One map cell as the plan sees it: the tile id its neighbours compare by, and its animation frames (tile ids). */
export interface TerrainCell {
  id: string;
  frames: readonly string[];
}

/** Pick variant v of n for cell (x, y). Deterministic and independent of the animation frame. */
export function variantIndex(x: number, y: number, n: number): number {
  let h = (x * 374761393 + y * 668265263) >>> 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177) >>> 0;
  return ((h ^ (h >>> 16)) >>> 0) % n;
}

/** Does the edge rule hold for a neighbour `nb` (and the south neighbour `south`)? */
export function edgeApplies(e: TileEdgeRule, nb: string, south: string): boolean {
  if (e.when && !e.when.includes(nb)) return false;
  if (e.whenNot && e.whenNot.includes(nb)) return false;
  if (e.andS && !e.andS.includes(south)) return false;
  return true;
}

/** Throws a readable error if a kit is malformed (wrong sizes, a key with no colour). */
export function checkKit(kit: TileKit): void {
  for (const [id, t] of Object.entries(kit.tiles)) {
    if (!t.variants.length) throw new Error(`[tiles] ${id}: no variants`);
    const grids = [...t.variants.map((v, i) => ({ rows: v, what: `variant ${i}`, opaque: true })), ...t.edges.map((e, i) => ({ rows: e.rows, what: `edge ${i} (${e.side})`, opaque: false }))];
    for (const g of grids) {
      if (g.rows.length !== kit.size || g.rows.some((r) => r.length !== kit.size)) throw new Error(`[tiles] ${id} ${g.what}: not ${kit.size}x${kit.size}`);
      for (const ch of g.rows.join('')) {
        if (ch === '.') {
          if (g.opaque) throw new Error(`[tiles] ${id} ${g.what}: a variant must be opaque`);
        } else if (t.palette[ch] === undefined) throw new Error(`[tiles] ${id} ${g.what}: palette has no colour for '${ch}'`);
      }
    }
  }
}

/** The palette of a tile as 0xRRGGBB numbers (for Canvas.put). */
export function tilePalette(t: TileArt): Palette {
  return Object.fromEntries(Object.entries(t.palette).map(([k, v]) => [k, parseInt(v.slice(1), 16)]));
}

interface Composition {
  tile: string;
  variant: number;
  /** Indices into the tile's `edges`, in file order. */
  edges: number[];
}

/** The compositions a map needs, each once, and which one each cell shows in each animation frame. */
export class TerrainPlan {
  readonly compositions: Composition[] = [];
  readonly width: number;
  readonly height: number;
  private readonly byKey = new Map<string, number>();
  /** [y][x] -> composition index per frame. */
  private readonly cellFrames: number[][][] = [];

  constructor(
    readonly kit: TileKit,
    cells: readonly (readonly TerrainCell[])[],
  ) {
    this.height = cells.length;
    this.width = cells[0]?.length ?? 0;
    for (let y = 0; y < this.height; y++) {
      const row: number[][] = [];
      for (let x = 0; x < this.width; x++) row.push(this.planCell(cells, x, y));
      this.cellFrames.push(row);
    }
  }

  private planCell(cells: readonly (readonly TerrainCell[])[], x: number, y: number): number[] {
    const own = cells[y][x];
    const at = (xx: number, yy: number): string => (xx >= 0 && yy >= 0 && xx < this.width && yy < this.height ? cells[yy][xx].id : own.id);
    const nb = { n: at(x, y - 1), s: at(x, y + 1), w: at(x - 1, y), e: at(x + 1, y) };
    return own.frames.map((tile) => {
      const art = this.kit.tiles[tile];
      if (!art) throw new Error(`[tiles] the kit has no tile "${tile}"`);
      const variant = variantIndex(x, y, art.variants.length);
      const edges: number[] = [];
      art.edges.forEach((e, i) => {
        if (edgeApplies(e, nb[e.side], nb.s)) edges.push(i);
      });
      const key = `${tile}#${variant}#${edges.join(',')}`;
      let idx = this.byKey.get(key);
      if (idx === undefined) {
        idx = this.compositions.length;
        this.compositions.push({ tile, variant, edges });
        this.byKey.set(key, idx);
      }
      return idx;
    });
  }

  get count(): number {
    return this.compositions.length;
  }

  /** The composition index of cell (x, y) in animation frame f. */
  indexAt(x: number, y: number, f = 0): number {
    const fr = this.cellFrames[y][x];
    return fr[f % fr.length];
  }

  /** The cell's animation frames as composition indices (length 1 if it does not animate). */
  framesAt(x: number, y: number): readonly number[] {
    return this.cellFrames[y][x];
  }

  /** One composition as an index grid, and the palette it is drawn with. */
  image(i: number): { img: Img; palette: Palette } {
    const c = this.compositions[i];
    const art = this.kit.tiles[c.tile];
    const n = this.kit.size;
    const img = new Img(n, n, [...art.variants[c.variant].join('')]);
    for (const ei of c.edges) {
      const rows = art.edges[ei].rows;
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (rows[y][x] !== '.') img.px[y * n + x] = rows[y][x];
    }
    return { img, palette: tilePalette(art) };
  }
}

// ---------------------------------------------------------------------------------------------
// The registry: the active art pack's kit (null = the pack draws a plain strip tileset)
// ---------------------------------------------------------------------------------------------

let active: TileKit | null = null;

/** Called by an art pack's generator. Validates the kit first. */
export function registerTileKit(kit: TileKit | null): void {
  if (kit) checkKit(kit);
  active = kit;
}

export const tileKit = (): TileKit | null => active;
