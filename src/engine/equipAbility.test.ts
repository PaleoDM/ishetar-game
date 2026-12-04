/**
 * `equipAbility` (docs/architecture.md §10, story actions; P-24): a story beat slots a learned ability without the
 * relearner. First empty slot, else the last slot; never the free attack; nothing if it is not learned yet.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { testCampaignFiles } from '../campaign/testing';
import { equipLearned, heroSlots } from '../rules';
import { StoryRunner, type StoryHost } from './story/runner';
import { newGameSession, replaceSession, session } from './session';

let c: Campaign;
const host = (): StoryHost => ({ say: async () => undefined, ask: async () => 0, wait: async () => undefined, refresh: () => undefined, illustration: async () => undefined, field: {} as StoryHost['field'] });
const act = (hero: string, ability: string) => new StoryRunner(host()).runActions([{ do: 'equipAbility', hero, ability }], 0);

beforeAll(() => {
  const files = testCampaignFiles('ishetar');
  // A test-only learnset: Chapter 1's heroes stop at level 3 (D-208) and Chapter 2's first new ability comes at level 5 (D-279), so swap Azrael's real level-5
  // row for two later abilities from the library to exercise a full loadout. This is a fixture, not game content.
  // The game stops at level 4 (D-237), so the fixture also gives Azrael two test-only levels to learn them at.
  const az = files['heroes/azrael.json'] as { learnset: { level: number; ability: string }[]; growth: number[][] };
  az.growth = [...az.growth, az.growth[3], az.growth[3]];
  az.learnset = [...az.learnset.filter((l) => l.level < 5), { level: 5, ability: 'eldritch-blast' }, { level: 6, ability: 'shatter' }];
  const r = compileCampaign('ishetar', files, files['art/catalog.json']);
  expect(r.errors).toEqual([]);
  c = r.campaign ?? ({ ...r.building!, manifest: { ...r.building!.manifest, start: r.building!.manifest.start!, defeatSpot: r.building!.manifest.defeatSpot! } } as Campaign);
  setActiveCampaign(c);
});

describe('equipAbility', () => {
  it('replaces the last slot of a full default loadout, and keeps the free attack in slot 1', async () => {
    replaceSession(newGameSession(c));
    const az = session.party.find((h) => h.id === 'azrael')!;
    az.level = 6;
    expect(heroSlots(c.heroes.azrael, az)).toEqual(['psychic-dagger', 'hide', 'expose-weakness', 'eldritch-blast']);
    await act('azrael', 'shatter');
    expect(az.equipped).toEqual(['psychic-dagger', 'hide', 'expose-weakness', 'shatter']);
    await act('azrael', 'shatter'); // already there: unchanged
    expect(az.equipped).toEqual(['psychic-dagger', 'hide', 'expose-weakness', 'shatter']);
  });

  it('does nothing for an ability not learned yet, for the free attack, or for a hero off the roster', async () => {
    replaceSession(newGameSession(c));
    const az = session.party.find((h) => h.id === 'azrael')!;
    az.level = 5;
    await act('azrael', 'shatter');
    await act('azrael', 'psychic-dagger');
    await act('rowena-not-here', 'shatter');
    expect(az.equipped).toEqual([]);
  });

  it('fills an empty slot first (a hero with fewer abilities equipped than slots)', () => {
    const az = { ...newGameSessionHero(), equipped: ['psychic-dagger', 'hide'], level: 6 };
    expect(equipLearned(c.heroes.azrael, az, 'shatter')).toEqual(['psychic-dagger', 'hide', 'shatter']);
  });

  it('is checked at compile time: unknown hero or ability is an error', () => {
    const files = testCampaignFiles('ishetar');
    const bad = (act: unknown) =>
      compileCampaign('ishetar', { ...files, 'events/zz-test.json': [{ id: 'zz-test', trigger: { on: 'newGame' }, actions: [act] }] }, files['art/catalog.json']).errors.join('\n');
    expect(bad({ do: 'equipAbility', hero: 'nobody', ability: 'shatter' })).toContain('nobody');
    expect(bad({ do: 'equipAbility', hero: 'azrael', ability: 'no-such-ability' })).toContain('no-such-ability');
  });
});

function newGameSessionHero() {
  return newGameSession(c).party.find((h) => h.id === 'azrael')!;
}
