import { beforeAll, describe, expect, it } from 'vitest';
import type { Campaign } from '../campaign';
import { useTestCampaign } from '../campaign/testing';

/** Terrain cover (D-241): difficult stone gives +1 Defense, difficult plants +1 Resilience, nothing else gives a bonus, and no tile carries a name. */
let c: Campaign;
beforeAll(() => {
  c = useTestCampaign('ishetar');
});

describe('terrain cover (D-241)', () => {
  it('has two kinds: stone gives +1 Defense, plants +1 Resilience', () => {
    expect(c.tuning.cover).toEqual({ stone: { defense: 1, resilience: 0 }, plants: { defense: 0, resilience: 1 } });
  });

  it('is only ever difficult ground, and is the only ground with a bonus', () => {
    for (const t of Object.values(c.terrain)) {
      if (t.cover) expect(t.kind, `${t.id} is cover, so it costs extra to enter`).toBe('rough');
      else expect([t.defense, t.resilience], `${t.id} has no cover, so no bonus`).toEqual([0, 0]);
    }
  });

  it("names no tile: the terrain says only how it's crossed and what cover it is", () => {
    for (const t of Object.values(c.terrain)) expect(Object.keys(t).sort().filter((k) => !['animate', 'cover', 'defense', 'id', 'kind', 'resilience', 'tile'].includes(k)), t.id).toEqual([]);
  });

  it("splits Chapter 1's difficult ground into stone and plants, nearly evenly, leaving the pond plain", () => {
    const ch1 = ['south-gate', 'ogre-toll', 'hellhound-den', 'oracles-shrine', 'maple-tree', 'training-arena'];
    const count: Record<string, number> = {};
    for (const id of ch1) for (const row of c.encounters[id].tiles) for (const tid of row) {
      const t = c.terrain[tid];
      if (t.kind === 'rough') count[t.cover ?? 'plain'] = (count[t.cover ?? 'plain'] ?? 0) + 1;
    }
    expect(count).toEqual({ stone: 175, plants: 188, plain: 58 });
  });
});
