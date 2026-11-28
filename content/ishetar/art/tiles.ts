import Phaser from 'phaser';
import { TILE_SIZE } from '../../../src/art/keys';
import { Canvas, Img, addSheet } from '../../../src/art/pixel';
import { registerTileKit, tilePalette, type TileArt, type TileEdgeRule, type TileKit } from '../../../src/art/tileKit';
import { TILESET_KEY, TILE_INDEX, type TileName } from './keys';

/**
 * THE ISHETAR TILESET (Shining Force II's 24x24, D-097): original drawing by tools/art-tiles (the artist's
 * Python), exported to tiles/<tile>.json and tiles/index.json. This file reads that data and
 *   - registers it as the pack's TILE KIT (src/art/tileKit.ts): per-cell variants, the 2 water frames and the
 *     neighbour-edge overlays, which the field and battle scenes compose per map (src/engine/terrainLayer.ts);
 *   - draws the plain strip tileset (variant 1, no edges) under the catalog's key, for the gallery, the boot
 *     check and the tile indices the catalog keeps.
 * The tile data is the artist's: this file never edits it. Replacing the art is replacing the JSON.
 */
interface TileJson {
  id: string;
  size: number;
  palette: Record<string, string>;
  variants: string[][];
  edges: TileEdgeRule[];
}
interface IndexJson {
  size: number;
  tiles: string[];
}

const files = import.meta.glob<unknown>('./tiles/*.json', { eager: true, import: 'default' });
const index = files['./tiles/index.json'] as IndexJson;

export const TILE_KIT: TileKit = {
  size: index.size,
  tiles: Object.fromEntries(
    index.tiles.map((id): [string, TileArt] => {
      const j = files[`./tiles/${id}.json`] as TileJson | undefined;
      if (!j) throw new Error(`[art] tiles/index.json lists "${id}" but tiles/${id}.json is missing`);
      return [id, { palette: j.palette, variants: j.variants, edges: j.edges }];
    }),
  ),
};

/** The first variant of a tile on its own, as an index grid (the tile's own palette: `tilePalette(TILE_KIT.tiles[name])`). */
export function tileImg(name: TileName): Img {
  const t = TILE_KIT.tiles[name];
  return new Img(TILE_SIZE, TILE_SIZE, [...t.variants[0].join('')]);
}

export function generateTiles(scene: Phaser.Scene): void {
  registerTileKit(TILE_KIT);
  const names = Object.keys(TILE_INDEX) as TileName[];
  const c = new Canvas(TILE_SIZE * names.length, TILE_SIZE);
  for (const n of names) c.put(tileImg(n), tilePalette(TILE_KIT.tiles[n]), TILE_INDEX[n] * TILE_SIZE, 0, `tile:${n}`);
  addSheet(scene, TILESET_KEY, c, TILE_SIZE, TILE_SIZE, names.length);
}
