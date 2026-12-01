import { beforeAll, describe, expect, it } from 'vitest';
import { getEncounter } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import { chooseAction, createBattle, createRng, newHeroProgress, startNextTurn } from './index';

beforeAll(() => useTestCampaign('ishetar'));

const vessanTurn = (place?: { x: number; y: number }, round = 1) => {
  const party = ['vicas', 'azrael', 'lyra', 'thump', 'rooker'].map((h) => newHeroProgress(h, 2));
  const s = createBattle(getEncounter('oracles-shrine'), party, {});
  if (place) Object.assign(s.units.find((u) => u.id === 'vicas')!, place);
  const rng = createRng('hold-back');
  for (let i = 0; i < 40; i++) {
    const t = startNextTurn(s, rng);
    if (t.unitId === 'vessan-1' && s.round >= round) return { s, choice: chooseAction(s, 'vessan-1', rng) };
    s.turn = null;
  }
  throw new Error('no Vessan turn');
};

describe("Vessan holds back behind his wisps (D-231)", () => {
  it('keeps his square in rounds 1 and 2 while no hero is near', () => {
    expect(vessanTurn().choice.moveTo).toBeNull();
    expect(vessanTurn(undefined, 2).choice.moveTo).toBeNull();
  });

  it('comes forward from round 3', () => {
    const { choice, s } = vessanTurn(undefined, 3);
    expect(s.round).toBeGreaterThanOrEqual(3);
    expect(choice.moveTo).not.toBeNull();
  });

  it('stops holding as soon as a hero is within 4 squares, whatever the round', () => {
    const { choice } = vessanTurn({ x: 15, y: 6 }); // Vicas 5 squares off: still holding
    expect(choice.moveTo).toBeNull();
    const near = vessanTurn({ x: 16, y: 6 }); // 4 squares: free to act as the aggression rule says
    expect(near.choice.idle && near.choice.moveTo === null && near.choice.ability === null).toBe(false);
  });
});
