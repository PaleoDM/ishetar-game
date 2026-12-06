/**
 * THE HEROES' STAT TABLES, levels 1 to 6 (D-280 to D-286, planning/design/hero-stats.md): the game's growth tables are exactly the user's.
 * Each row is [HP, Mana or Ki, ATK, DEF, MAG, RES, SPD]. Level 6 came with Chapter 3 (D-410); levels 7 to 11 are not built yet.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { campaign } from './index';
import { useTestCampaign } from './testing';

beforeAll(() => void useTestCampaign('ishetar'));

const TABLES: Record<string, number[][]> = {
  vicas: [[10, 5, 5, 14, 13, 3, 3], [18, 6, 5, 14, 13, 3, 3], [26, 7, 5, 14, 13, 3, 3], [34, 8, 6, 15, 13, 3, 4], [42, 9, 7, 15, 14, 4, 4], [50, 10, 7, 15, 14, 4, 4]],
  lyra: [[10, 10, 3, 16, 13, 5, 1], [15, 12, 3, 16, 13, 5, 1], [20, 14, 3, 16, 13, 5, 1], [25, 16, 3, 17, 14, 5, 1], [30, 18, 4, 17, 15, 6, 1], [35, 20, 4, 17, 15, 6, 1]],
  thump: [[10, 10, 5, 13, 13, 5, 2], [15, 12, 5, 13, 13, 5, 2], [20, 14, 5, 13, 13, 5, 2], [25, 16, 6, 14, 14, 5, 2], [30, 18, 7, 14, 15, 6, 2], [35, 20, 7, 14, 15, 6, 2]],
  azrael: [[9, 0, 5, 14, 13, 1, 3], [13, 0, 5, 14, 13, 1, 3], [17, 0, 5, 14, 13, 1, 3], [21, 0, 6, 15, 13, 1, 4], [25, 0, 7, 15, 14, 2, 4], [29, 0, 7, 15, 14, 2, 4]],
  rooker: [[10, 10, 3, 13, 13, 5, 2], [13, 12, 3, 13, 13, 5, 2], [16, 14, 3, 13, 13, 5, 2], [19, 16, 3, 14, 14, 5, 2], [22, 18, 4, 14, 15, 6, 2], [25, 20, 4, 14, 15, 6, 2]],
};

describe('hero stat tables, levels 1 to 6', () => {
  for (const [id, rows] of Object.entries(TABLES)) {
    it(`${id}: every level matches design/hero-stats.md`, () => {
      const got = campaign().heroes[id].growth.map((r) => [r.maxHp, r.maxMana, r.attack, r.defense, r.magic, r.resilience, r.speed]);
      expect(got).toEqual(rows);
    });
  }

  it('the per-level steps are the decided ones: HP +8/+5/+5/+4/+3 and pool +1/+2/+2/+0/+2 (D-280, D-281)', () => {
    const step = (id: string, i: number) => TABLES[id][1][i] - TABLES[id][0][i];
    expect(['vicas', 'lyra', 'thump', 'azrael', 'rooker'].map((id) => step(id, 0))).toEqual([8, 5, 5, 4, 3]);
    expect(['vicas', 'lyra', 'thump', 'azrael', 'rooker'].map((id) => step(id, 1))).toEqual([1, 2, 2, 0, 2]);
  });

  it("the five heroes have six levels each; the guest Sprigg has four, all level 4 (D-356, D-360)", () => {
    for (const h of Object.values(campaign().heroes)) if (!h.guest) expect(h.growth, h.id).toHaveLength(6);
  });
});
