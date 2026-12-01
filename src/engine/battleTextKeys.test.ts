/**
 * Every `battle.*` text key the battle scene and its helpers read by a literal id must exist in each campaign's text.json, or a gap
 * shows as the raw key on screen (the slice lacked "battle.cmd.look" once). Keys built at run time are not found here.
 */
import { describe, expect, it } from 'vitest';
import { testCampaignFiles } from '../campaign/testing';

const sources = import.meta.glob<string>(['./scenes/BattleScene.ts', './battle/*.ts', '!./battle/*.test.ts'], { eager: true, query: '?raw', import: 'default' });
const keys = new Set(Object.values(sources).flatMap((src) => [...src.matchAll(/textOf\('(battle\.[a-z0-9.-]+)'/g)].map((m) => m[1])));

describe('the battle text keys', () => {
  it('finds the keys the scene reads', () => {
    expect(Object.keys(sources).length).toBeGreaterThan(1);
    expect(keys.has('battle.cmd.look')).toBe(true);
    expect(keys.has('battle.info-hero-nomp')).toBe(true);
  });

  for (const campaign of ['ishetar', 'slice']) {
    it(`${campaign}'s text.json has every one of them`, () => {
      const text = testCampaignFiles(campaign)['text.json'] as Record<string, unknown>;
      expect([...keys].filter((k) => !(k in text))).toEqual([]);
    });
  }
});
