import { afterEach, beforeAll, describe, expect, it } from 'vitest';
import { campaign, chapterLevelCap, levelCapNow, setChapterSource, xpNeeded, xpToNext } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { testCampaignFiles, useTestCampaign } from '../campaign/testing';
import { addXp, atLevelCap, createHeroUnit, levelUp, newHeroProgress, settleAwards } from './index';
import { createBattleFromUnits } from './battle';

beforeAll(() => useTestCampaign('ishetar'));
afterEach(() => setChapterSource(() => 1));

const inChapter = (n: number) => setChapterSource(() => n);

describe('one source for the level cap: the current chapter (D-275)', () => {
  it('Chapter 1 caps at 4 and Chapter 2 at 5; the manifest value is derived, never a second number', () => {
    const c = campaign();
    expect(c.manifest.chapters!.map((ch) => ch.levelCap)).toEqual([4, 5, 6]);
    expect(chapterLevelCap(c, 1)).toBe(4);
    expect(chapterLevelCap(c, 2)).toBe(5);
    expect(chapterLevelCap(c, 3)).toBe(6);
    expect(chapterLevelCap(c, 9)).toBe(6); // clamped to the chapters there are
    expect(c.manifest.levelCap).toBe(6); // the highest chapter's
    expect(levelCapNow()).toBe(4); // Chapter 1 until the card plays
    inChapter(2);
    expect(levelCapNow()).toBe(5);
  });

  it('the content may not state a cap twice, and a chapter cannot cap lower than the one before', () => {
    const files = testCampaignFiles('ishetar');
    const errs = (campaign: unknown) => compileCampaign('ishetar', { ...files, 'campaign.json': campaign }, files['art/catalog.json']).errors.join('\n');
    const m = files['campaign.json'] as { chapters: unknown[] };
    expect(errs({ ...m, levelCap: 4 })).toContain('remove "levelCap"');
    expect(errs({ ...m, chapters: [{ label: 'a', title: 'A', levelCap: 5 }, { label: 'b', title: 'B', levelCap: 4 }] })).toContain('cannot be lower');
    const { chapters: _c, ...noChapters } = m as Record<string, unknown>;
    expect(errs(noChapters)).toContain('needs "levelCap"');
  });
});

describe('level 4 is the top in Chapter 1, and past it XP does nothing (D-237)', () => {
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
    addXp(u, 600);
    expect(levelUp(u).map((x) => x.to)).toEqual([4]);
    expect(u.level).toBe(4);
  });
});

describe('Chapter 2 raises the top to 5, and level 5 costs 250 XP (D-275, D-278)', () => {
  it('XP costs: level 2 is 50, levels 3 and 4 are 100 each, level 5 is 250', () => {
    const x = campaign().tuning.xp;
    expect([1, 2, 3, 4].map((l) => xpNeeded(x, l))).toEqual([50, 100, 100, 250]);
    expect(xpToNext(4)).toBe(250);
  });

  it('a level-4 hero in Chapter 2 banks XP and reaches 5 at 250, once; level 5 is the top', () => {
    inChapter(2);
    const u = createHeroUnit(newHeroProgress('vicas', 4), { x: 1, y: 1 });
    expect(atLevelCap(u)).toBe(false);
    addXp(u, 249);
    expect(levelUp(u)).toEqual([]);
    addXp(u, 1);
    expect(levelUp(u).map((x) => [x.from, x.to])).toEqual([[4, 5]]);
    expect(u.level).toBe(5);
    expect(u.maxHp).toBe(42);
    expect(u.maxMana).toBe(9);
    expect(atLevelCap(u)).toBe(true);
    addXp(u, 500);
    expect(u.xp).toBe(0);
    expect(levelUp(u)).toEqual([]);
  });

  it('a hero who carries XP past the old top in Chapter 1 gets nothing banked; the same hero in Chapter 2 does', () => {
    const a = createHeroUnit(newHeroProgress('thump', 4), { x: 1, y: 1 });
    addXp(a, 100);
    expect(a.xp).toBe(0);
    inChapter(2);
    addXp(a, 100);
    expect(a.xp).toBe(100);
  });
});
