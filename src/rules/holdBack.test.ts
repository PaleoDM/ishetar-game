import { beforeAll, describe, expect, it } from 'vitest';
import { getEncounter } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import { chooseAction, createBattle, createRng, newHeroProgress, runEnemyTurn, startNextTurn } from './index';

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

  it('comes forward from round 3, once a hero is within his leash (D-250)', () => {
    const { choice, s } = vessanTurn({ x: 15, y: 6 }, 3); // Vicas 5 squares off: past the hold-back's 4, inside the leash's 5 + 3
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

describe('the Old Maple Tree: the wisps charge (D-235)', () => {
  it('the divine wisps reach the party in round 1, the shadow wisps hold, then close in', () => {
    const s = createBattle(getEncounter('maple-tree'), ['vicas', 'azrael', 'lyra', 'thump', 'rooker'].map((h) => newHeroProgress(h, 3)), {});
    const rng = createRng('maple-charge');
    const nearest = (id: string) => {
      const heroes = s.units.filter((u) => u.side === 'hero');
      return s.units.filter((u) => u.defId === id && !u.knockedOut).map((e) => Math.min(...heroes.map((h) => Math.abs(h.x - e.x) + Math.abs(h.y - e.y))));
    };
    const start = { shadow: nearest('divine-wisp-dark') };
    const after: Record<number, { divine: number[]; shadow: number[] }> = {};
    let round = 0;
    for (let i = 0; i < 200 && round <= 3; i++) {
      const t = startNextTurn(s, rng);
      if (t.newRound && round > 0) after[round] = { divine: nearest('divine-wisp'), shadow: nearest('divine-wisp-dark') };
      round = s.round;
      if (!t.unitId) break;
      if (s.units.find((u) => u.id === t.unitId)?.side === 'enemy') runEnemyTurn(s, t.unitId, rng);
      else s.turn = null; // the heroes stand still, so the distances are the wisps' doing
    }
    expect(Math.max(...after[1].divine)).toBe(1); // every divine wisp is at arm's reach after round 1
    expect(after[1].shadow).toEqual(start.shadow); // the shadow wisps held their squares
    expect(Math.max(...after[2].shadow)).toBeLessThan(Math.min(...start.shadow)); // and close in from round 2
    expect(Math.max(...after[3].shadow)).toBeLessThanOrEqual(2);
  });
});
