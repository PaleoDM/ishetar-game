import { beforeAll, describe, expect, it } from 'vitest';
import { setActiveCampaign } from '../../campaign';
import { compileTestCampaign } from '../../campaign/testing';
import { createBattle, newHeroProgress } from '../../rules';
import { heroInfoLine } from './infoLine';

beforeAll(() => setActiveCampaign(compileTestCampaign('ishetar')));

const hero = (id: string) => createBattle('south-gate', newHeroProgress(id, 1)).units.find((u) => u.id === id)!;

describe('the battle info line (note 53)', () => {
  it('a hero with no mana pool shows no MP at all', () => {
    const azrael = hero('azrael');
    expect(azrael.maxMana).toBe(0);
    expect(heroInfoLine(azrael, '9/9')).toBe('Azrael L1 9/9HP');
  });

  it('a hero with a pool shows it', () => {
    const lyra = hero('lyra');
    expect(lyra.maxMana).toBeGreaterThan(0);
    expect(heroInfoLine(lyra, '10/10')).toBe(`Lyra L1 10/10HP ${lyra.mana}/${lyra.maxMana}MP`);
  });
});
