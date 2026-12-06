import { describe, expect, it } from 'vitest';
import { TILE_SIZE } from '../../../src/art/keys';
import { TerrainPlan, checkKit } from '../../../src/art/tileKit';
import catalog from './catalog.json';
import terrain from '../terrain.json';
import townMap from '../maps/ishetar-town.json';
import { TILE_INDEX } from './keys';
import { TILE_KIT } from './tiles';

describe('the Ishetar tile kit (the artist\'s data in art/tiles/*.json)', () => {
  it('is well formed, 24x24, and covers every tile the catalog and the terrain name', () => {
    expect(TILE_KIT.size).toBe(TILE_SIZE);
    expect(() => checkKit(TILE_KIT)).not.toThrow();
    expect(Object.keys(TILE_KIT.tiles).sort()).toEqual(Object.keys(TILE_INDEX).sort());
    expect(Object.keys(catalog.tiles).sort()).toEqual(Object.keys(TILE_KIT.tiles).sort());
    for (const t of terrain as { tile: string; animate?: string[] }[]) for (const id of [t.tile, ...(t.animate ?? [])]) expect(TILE_KIT.tiles[id], id).toBeDefined();
  });

  it('only names tiles it has in its edge rules', () => {
    for (const [id, t] of Object.entries(TILE_KIT.tiles))
      for (const e of t.edges) for (const n of [...(e.when ?? []), ...(e.whenNot ?? []), ...(e.andS ?? [])]) expect(TILE_KIT.tiles[n], `${id} edge names ${n}`).toBeDefined();
  });

  it('gives the town more than one look per tile (variants and edges), and the water two frames', () => {
    const char = new Map((terrain as { char?: string; tile: string; animate?: string[] }[]).filter((t) => t.char).map((t) => [t.char as string, t]));
    const cells = townMap.rows.map((r) => [...r].map((c) => ({ id: char.get(c)!.tile, frames: char.get(c)!.animate ?? [char.get(c)!.tile] })));
    const plan = new TerrainPlan(TILE_KIT, cells);
    expect(plan.count).toBeGreaterThan(176); // the kit's size before Chapter 3 (the town draws only from those)
    const water = cells.flatMap((r, y) => r.map((c, x) => ({ c, x, y }))).find((v) => v.c.frames.length === 2);
    if (water) expect(plan.indexAt(water.x, water.y, 0)).not.toBe(plan.indexAt(water.x, water.y, 1));
  });
});
