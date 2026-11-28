import { describe, expect, it } from 'vitest';
import { TerrainPlan, checkKit, edgeApplies, variantIndex, type TerrainCell, type TileKit } from './tileKit';

const N = 4;
const solid = (c: string) => Array.from({ length: N }, () => c.repeat(N));
const clear = () => Array.from({ length: N }, () => '.'.repeat(N));
/** A made-up campaign's tiles: nothing here is an Ishetar tile name (the swap test). */
const kit: TileKit = {
  size: N,
  tiles: {
    moss: { palette: { a: '#00FF00', b: '#006600' }, variants: [solid('a'), solid('b')], edges: [] },
    lava: {
      palette: { r: '#FF0000', k: '#000000' },
      variants: [solid('r')],
      edges: [
        { side: 'n', whenNot: ['lava', 'lava2'], rows: ['kkkk', '....', '....', '....'] },
        { side: 'e', whenNot: ['lava', 'lava2'], rows: ['...k', '...k', '...k', '...k'] },
        { side: 's', when: ['moss'], andS: ['moss'], rows: ['....', '....', '....', 'kkkk'] },
      ],
    },
    lava2: { palette: { r: '#FF0000', y: '#FFFF00' }, variants: [solid('y')], edges: [] },
  },
};
const cell = (id: string, frames = [id]): TerrainCell => ({ id, frames });
const grid = (rows: string[][]): TerrainCell[][] => rows.map((r) => r.map((id) => cell(id)));

describe('variantIndex', () => {
  it('is deterministic, in range, and uses every variant on a big enough map', () => {
    const seen = new Set<number>();
    for (let y = 0; y < 20; y++)
      for (let x = 0; x < 20; x++) {
        const v = variantIndex(x, y, 3);
        expect(v).toBe(variantIndex(x, y, 3));
        expect(v).toBeGreaterThanOrEqual(0);
        expect(v).toBeLessThan(3);
        seen.add(v);
      }
    expect(seen.size).toBe(3);
  });
  it('matches the reference values the artist exported (tools/art-tiles/mock.py)', () => {
    expect([variantIndex(0, 0, 3), variantIndex(5, 7, 3), variantIndex(19, 11, 2)]).toEqual([0, 0, 1]);
  });
});

describe('edge rules', () => {
  it('when / whenNot / andS', () => {
    const e = { side: 'n' as const, rows: [] };
    expect(edgeApplies({ ...e, when: ['a'] }, 'a', 'x')).toBe(true);
    expect(edgeApplies({ ...e, when: ['a'] }, 'b', 'x')).toBe(false);
    expect(edgeApplies({ ...e, whenNot: ['a'] }, 'b', 'x')).toBe(true);
    expect(edgeApplies({ ...e, whenNot: ['a'] }, 'a', 'x')).toBe(false);
    expect(edgeApplies({ ...e, when: ['a'], andS: ['s'] }, 'a', 's')).toBe(true);
    expect(edgeApplies({ ...e, when: ['a'], andS: ['s'] }, 'a', 't')).toBe(false);
  });
});

describe('TerrainPlan', () => {
  it('draws an edge from the neighbour on its side, and none at the map border', () => {
    const plan = new TerrainPlan(kit, grid([['moss', 'lava', 'lava']]));
    const px = (x: number) => plan.image(plan.indexAt(x, 0)).img.px.join('');
    expect(px(1)).toBe('r'.repeat(16)); // lava with lava to the east and the map border everywhere else: no edges
    // a moss cell to the south (and moss again under it) draws the south rule; the border sides stay bare
    const plan2 = new TerrainPlan(kit, grid([['lava'], ['moss'], ['moss']]));
    expect(plan2.image(plan2.indexAt(0, 0)).img.px.join('')).toBe('rrrr'.repeat(3) + 'kkkk');
    // moss to the west of lava draws nothing (the lava rules look north, east and south only)
    const plan3 = new TerrainPlan(kit, grid([['moss', 'lava']]));
    expect(plan3.image(plan3.indexAt(1, 0)).img.px.join('')).toBe('r'.repeat(16));
  });

  it('compares neighbours by tile id, not by what the neighbour looks like', () => {
    const plan = new TerrainPlan(kit, grid([['lava', 'lava2']]));
    // lava2 is excluded by the rule's whenNot, so the lava's east edge is not drawn
    expect(plan.image(plan.indexAt(0, 0)).img.px.join('')).toBe('r'.repeat(16));
  });

  it('shares one composition between cells that look identical', () => {
    const plan = new TerrainPlan(kit, grid([['lava', 'lava', 'lava', 'lava']]));
    expect(plan.count).toBe(1);
  });

  it('animates: a cell with two frames has two compositions, neighbours compare by the first frame', () => {
    const cells: TerrainCell[][] = [[cell('moss'), cell('lava', ['lava', 'lava2'])]];
    const plan = new TerrainPlan(kit, cells);
    expect(plan.framesAt(1, 0)).toHaveLength(2);
    expect(plan.indexAt(1, 0, 0)).not.toBe(plan.indexAt(1, 0, 1));
    expect(plan.indexAt(1, 0, 2)).toBe(plan.indexAt(1, 0, 0));
    expect(plan.image(plan.indexAt(1, 0, 1)).img.px[0]).toBe('y');
  });

  it('rejects a tile the kit lacks, and a malformed kit', () => {
    expect(() => new TerrainPlan(kit, grid([['nope']]))).toThrow(/no tile "nope"/);
    expect(() => checkKit({ size: N, tiles: { x: { palette: {}, variants: [solid('a')], edges: [] } } })).toThrow(/no colour/);
    expect(() => checkKit({ size: N, tiles: { x: { palette: { a: '#000000' }, variants: [clear()], edges: [] } } })).toThrow(/opaque/);
    expect(() => checkKit({ size: N, tiles: { x: { palette: { a: '#000000' }, variants: [['aaa']], edges: [] } } })).toThrow(/not 4x4/);
  });
});
