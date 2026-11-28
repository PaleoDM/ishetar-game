/**
 * THE TERRAIN LAYER shared by the field and battle scenes: one Phaser tilemap layer for a grid of terrain ids,
 * with the water-style animation the terrain declares (`animate`).
 *
 * Two modes, picked by what the active art pack registered (src/art/tileKit.ts):
 *   - a TILE KIT: variants per cell and the neighbour-edge pass (`TerrainPlan`); every distinct composition is
 *     drawn once into a per-scene strip texture, and the tilemap points at those;
 *   - no kit: the pack's plain strip tileset (catalog `tiles`), one fixed tile per terrain, as before.
 */
import Phaser from 'phaser';
import { terrainOf } from '../campaign';
import { Canvas, addSheet } from '../art/pixel';
import { TerrainPlan, tileKit, type TerrainCell } from '../art/tileKit';
import { terrainFrames, terrainTileIndex, tilesetKey } from './art';

const COLUMNS = 16;

interface Animated {
  x: number;
  y: number;
  frames: readonly number[];
}

export class TerrainLayer {
  readonly layer: Phaser.Tilemaps.TilemapLayer;
  private readonly tilemap: Phaser.Tilemaps.Tilemap;
  private readonly animated: Animated[] = [];
  private frame = 0;

  /** `textureKey` names this scene's composed strip (kit mode); `originY` is where the grid starts on screen. */
  constructor(scene: Phaser.Scene, grid: readonly (readonly string[])[], tile: number, originY: number, textureKey: string) {
    const kit = tileKit();
    let data: number[][];
    let tilesetTexture: string;
    if (kit) {
      const cells: TerrainCell[][] = grid.map((row) =>
        row.map((t) => {
          const terr = terrainOf(t);
          return { id: terr.tile, frames: terr.animate ?? [terr.tile] };
        }),
      );
      const plan = new TerrainPlan(kit, cells);
      const rows = Math.ceil(plan.count / COLUMNS);
      const canvas = new Canvas(Math.min(plan.count, COLUMNS) * tile, rows * tile);
      for (let i = 0; i < plan.count; i++) {
        const { img, palette } = plan.image(i);
        canvas.put(img, palette, (i % COLUMNS) * tile, Math.floor(i / COLUMNS) * tile, `terrain:${textureKey}#${i}`);
      }
      addSheet(scene, textureKey, canvas, tile, tile, plan.count);
      tilesetTexture = textureKey;
      data = grid.map((row, y) => row.map((_, x) => plan.indexAt(x, y, 0)));
      grid.forEach((row, y) =>
        row.forEach((_, x) => {
          const frames = plan.framesAt(x, y);
          if (frames.length > 1) this.animated.push({ x, y, frames });
        }),
      );
    } else {
      tilesetTexture = tilesetKey();
      data = grid.map((row) => row.map(terrainTileIndex));
      grid.forEach((row, y) =>
        row.forEach((t, x) => {
          const frames = terrainFrames(t);
          if (frames) this.animated.push({ x, y, frames });
        }),
      );
    }
    this.tilemap = scene.make.tilemap({ data, tileWidth: tile, tileHeight: tile });
    const tileset = this.tilemap.addTilesetImage('tileset', tilesetTexture, tile, tile, 0, 0);
    const layer = tileset ? this.tilemap.createLayer(0, tileset, 0, originY) : null;
    if (!layer) throw new Error('terrain: could not create the tilemap layer');
    this.layer = (layer as Phaser.Tilemaps.TilemapLayer).setDepth(0);
  }

  /** Advance every animated cell one frame. */
  step(): void {
    this.frame++;
    for (const a of this.animated) this.layer.putTileAt(a.frames[this.frame % a.frames.length], a.x, a.y);
  }

  /** QA only: back to the first frame of every animated cell. */
  rest(): void {
    this.frame = 0;
    for (const a of this.animated) this.layer.putTileAt(a.frames[0], a.x, a.y);
  }

  destroy(): void {
    this.layer.destroy();
    this.tilemap.destroy();
  }
}
