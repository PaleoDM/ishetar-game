import { beforeAll, describe, expect, it } from 'vitest';
import { useTestCampaign } from '../../campaign/testing';
import { xpLines } from './messages';

beforeAll(() => useTestCampaign('ishetar'));

describe("the battle's XP line (D-239)", () => {
  it('is one total per character, with no reasons', () => {
    const lines = xpLines([
      { unitId: 'azrael', amount: 5 },
      { unitId: 'azrael', amount: 5 },
      { unitId: 'lyra', amount: 3 },
      { unitId: 'thump', amount: 0 },
    ], (id) => id[0].toUpperCase() + id.slice(1));
    expect(lines).toEqual(['Azrael: +10 XP', 'Lyra: +3 XP']);
  });
});
