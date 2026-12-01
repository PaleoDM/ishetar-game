import { beforeAll, describe, expect, it } from 'vitest';
import { campaign } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import { addXp, atLevelCap, createHeroUnit, levelUp, newHeroProgress, settleAwards } from './index';
import { createBattleFromUnits } from './battle';

beforeAll(() => useTestCampaign('ishetar'));

describe('level 4 is the top, and past it XP does nothing (D-237)', () => {
  it('every hero stops at level 4: no stats or abilities above it', () => {
    for (const h of Object.values(campaign().heroes)) {
      expect(h.growth.length, h.id).toBeLessThanOrEqual(4);
      expect(h.learnset.every((l) => l.level <= 4), h.id).toBe(true);
    }
    expect(campaign().manifest.levelCap).toBe(4);
  });

  it('a level-4 hero banks no XP, never levels, and has nothing reported for it', () => {
    const u = createHeroUnit(newHeroProgress('lyra', 4), { x: 1, y: 1 });
    expect(atLevelCap(u)).toBe(true);
    addXp(u, 500);
    expect(u.xp).toBe(0);
    expect(levelUp(u)).toEqual([]);
    expect(u.level).toBe(4);
    const s = createBattleFromUnits({ width: 4, height: 4, tiles: Array.from({ length: 4 }, () => Array(4).fill('grass')), units: [u], bag: {} });
    expect(settleAwards(s, [{ unitId: u.id, amount: 5, reason: 'action', label: 'hit', detail: 'hit' }])).toEqual([]);
  });

  it('a level-3 hero still levels to 4, and then stops', () => {
    const u = createHeroUnit(newHeroProgress('lyra', 3), { x: 1, y: 1 });
    addXp(u, 250);
    expect(levelUp(u).map((x) => x.to)).toEqual([4]);
    expect(u.level).toBe(4);
    expect(u.xp).toBe(0);
  });
});
