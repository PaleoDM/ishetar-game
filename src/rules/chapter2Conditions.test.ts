/**
 * CHAPTER 2'S CONDITIONS (piece 4): Spored (D-358), healing over time (D-358), Snared (D-296, D-297), Fear (D-294),
 * Uncanny Dodge (D-298) and Shield Ally's buff (D-374). All of them are data in conditions.json; these tests pin the rules.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { campaign, getCondition } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import { conditionEffect } from '../engine/ui/abilityText';
import { cleansable } from './combat';
import { reachableTiles } from './grid';
import {
  applyCondition, createBattleFromUnits, createHeroUnit, createMonsterUnit, moveUnit, newHeroProgress, resolveAction, riderTurnsOnSave, rollRiderMagnitude, rollRiderTurns,
  scriptedRng, startNextTurn, statShift,
} from './index';
import type { BattleState, Unit } from './types';

beforeAll(() => void useTestCampaign('ishetar'));

const hero = (id: string, x: number, y: number, level = 1): Unit => createHeroUnit(newHeroProgress(id, level), { x, y }, { id, name: id });
const lemure = (id: string, x: number, y: number): Unit => createMonsterUnit('lemure', { x, y }, { id, name: id });
const arena = (units: Unit[]): BattleState => createBattleFromUnits({ width: 10, height: 6, units });
// Initiative is a d20 per unit in order: the first unit listed gets the high roll and acts first.
const first = [20, 1];

describe('the new conditions are data', () => {
  it('has all six with the kinds the log gives them', () => {
    const kinds = Object.fromEntries(['spored', 'mending', 'snared', 'fear', 'shielded', 'uncanny-dodge'].map((id) => [id, getCondition(id).kind]));
    expect(kinds).toEqual({ spored: 'debuff', mending: 'buff', snared: 'debuff', fear: 'debuff', shielded: 'buff', 'uncanny-dodge': 'buff' });
  });

  it('Shielded is Barkskin\'s mechanics under its own name (D-374)', () => {
    const s = getCondition('shielded');
    const b = getCondition('barkskin');
    // the same rules; its own name, words and icon (the art agent drew Shielded its own, two shields)
    expect({ ...s, id: '', name: '', description: '', aiValue: 0, icon: '' }).toEqual({ ...b, id: '', name: '', description: '', aiValue: 0, icon: '' });
    expect(s.name).toBe('Shielded');
    expect(b.name).toBe('Barkskin');
  });

  it('shows what each one does on its card', () => {
    const c = campaign();
    expect(conditionEffect(getCondition('mending'), c)).toBe('heals 2 HP a turn');
    expect(conditionEffect(getCondition('snared'), c)).toBe('2 damage a turn, cannot move');
    expect(conditionEffect(getCondition('fear'), c)).toBe('-2 Attack, -2 Defense');
    expect(conditionEffect(getCondition('uncanny-dodge'), c)).toBe('takes half damage');
  });
});

describe('Spored (D-358)', () => {
  it('is its own condition: a unit can be Poisoned and Spored, and each ticks', () => {
    const w = hero('vicas', 5, 3);
    applyCondition(w, 'poisoned', 2, false, 2);
    applyCondition(w, 'spored', 1, false, 3);
    expect(w.conditions.map((c) => c.id)).toEqual(['poisoned', 'spored']);
    const s = arena([w, lemure('g', 8, 3)]);
    const hp = w.hp;
    const t = startNextTurn(s, scriptedRng(first));
    const dots = t.events.filter((e) => e.type === 'dot');
    expect(dots.map((d) => d.type === 'dot' && [d.conditionId, d.damage])).toEqual([['poisoned', 2], ['spored', 3]]);
    expect(w.hp).toBe(hp - 5);
  });

  it('lasts one turn: it hits at the start of the next turn and is gone after it', () => {
    const w = hero('vicas', 5, 3);
    applyCondition(w, 'spored', 1, false, 2);
    const s = arena([w, lemure('g', 8, 3)]);
    startNextTurn(s, scriptedRng(first));
    expect(w.hp).toBe(w.maxHp - 2);
    const t = startNextTurn(s, scriptedRng([1]));
    expect(t.events.find((e) => e.type === 'expired')).toMatchObject({ unitId: 'vicas', conditionId: 'spored' });
    expect(w.conditions).toEqual([]);
  });
});

describe('healing over time (D-358)', () => {
  it('heals its magnitude at the start of the holder\'s turn, never past full', () => {
    const w = hero('lyra', 5, 3);
    w.hp = w.maxHp - 2;
    applyCondition(w, 'mending', 3, false, 5);
    const s = arena([w, lemure('g', 8, 3)]);
    const t = startNextTurn(s, scriptedRng(first));
    expect(t.events.find((e) => e.type === 'hot')).toMatchObject({ unitId: 'lyra', conditionId: 'mending', healed: 2, hpAfter: w.maxHp });
    expect(w.hp).toBe(w.maxHp);
  });

  it('says nothing when the holder is already at full HP', () => {
    const w = hero('lyra', 5, 3);
    applyCondition(w, 'mending', 3, false, 5);
    const t = startNextTurn(arena([w, lemure('g', 8, 3)]), scriptedRng(first));
    expect(t.events.some((e) => e.type === 'hot')).toBe(false);
  });

  it('re-applying keeps the longer duration and the bigger magnitude, never stacking', () => {
    const w = hero('lyra', 5, 3);
    applyCondition(w, 'mending', 2, false, 5);
    applyCondition(w, 'mending', 4, false, 3);
    expect(w.conditions).toEqual([{ id: 'mending', turns: 4, magnitude: 5 }]);
  });

  it('is a buff: a debuff cleanse leaves it alone (D-261)', () => {
    const w = hero('lyra', 5, 3);
    applyCondition(w, 'mending', 3, false, 4);
    applyCondition(w, 'shielded', 3, false);
    expect(cleansable(w, { kinds: ['debuff'] })).toEqual([]);
  });
});

describe('Snared (D-296, D-297)', () => {
  it('cannot move, and takes its damage at the start of each of its turns', () => {
    const w = hero('rooker', 3, 3);
    applyCondition(w, 'snared', 2, false, 6);
    const s = arena([w, lemure('g', 8, 3)]);
    const hp = w.hp;
    startNextTurn(s, scriptedRng(first));
    expect(w.hp).toBe(hp - 6);
    expect(reachableTiles(s, w).map((t) => `${t.x},${t.y}`)).toEqual(['3,3']);
    const m = moveUnit(s, 'rooker', { x: 4, y: 3 });
    expect(m.ok).toBe(false);
    expect(w.x).toBe(3);
  });

  it('can still act, and moves again once it ends', () => {
    const w = hero('rooker', 3, 3);
    applyCondition(w, 'snared', 1, false, 1);
    const s = arena([w, lemure('g', 4, 3)]);
    startNextTurn(s, scriptedRng(first));
    const r = resolveAction(s, 'rooker', { type: 'ability', abilityId: 'eldritch-blast', target: { x: 4, y: 3 } }, scriptedRng([1, 5]));
    expect(r.error).toBeNull();
    startNextTurn(s, scriptedRng([1]));
    startNextTurn(s, scriptedRng([20, 1]));
    expect(w.conditions).toEqual([]);
    expect(reachableTiles(s, w).length).toBeGreaterThan(1);
  });

  it('is a debuff a cleanse removes (D-261)', () => {
    const w = hero('rooker', 3, 3);
    applyCondition(w, 'snared', 2, false, 3);
    expect(cleansable(w, { kinds: ['debuff'] })).toEqual(['snared']);
  });
});

describe('Fear (D-294)', () => {
  const fear = { id: 'fear', turns: 3, turnsDice: { fixed: 0, count: 1, sides: 4 }, magnitude: 2, savedMagnitude: 1 };

  it('a failed save is -2 Attack and -2 Defense', () => {
    const u = lemure('g', 1, 1);
    const m = rollRiderMagnitude(scriptedRng([]), fear, 1, false);
    applyCondition(u, 'fear', 3, false, m.magnitude);
    expect(statShift(u, 'attack')).toBe(-2);
    expect(statShift(u, 'defense')).toBe(-2);
  });

  it('a passed save is -1 and -1, for the same 1d4 turns (not halved)', () => {
    const turns = rollRiderTurns(scriptedRng([4]), fear, true);
    expect(turns.turns).toBe(4);
    const failedTurns = rollRiderTurns(scriptedRng([4]), fear, false);
    expect(failedTurns.turns).toBe(4);
    const u = lemure('g', 1, 1);
    applyCondition(u, 'fear', turns.turns, false, rollRiderMagnitude(scriptedRng([]), fear, 1, true).magnitude);
    expect(statShift(u, 'attack')).toBe(-1);
    expect(statShift(u, 'defense')).toBe(-1);
  });

  it('the AI counts a passed save as still landing it', () => {
    expect(riderTurnsOnSave(fear)).toBeGreaterThan(0);
  });

  it('touches only Attack and Defense', () => {
    const u = lemure('g', 1, 1);
    applyCondition(u, 'fear', 2, false);
    for (const stat of ['magic', 'resilience', 'speed'] as const) expect(statShift(u, stat)).toBe(0);
  });
});

describe('Uncanny Dodge (D-298)', () => {
  const blast = (s: BattleState, at: Unit, rolls: number[]) =>
    resolveAction(s, 'rooker', { type: 'ability', abilityId: 'eldritch-blast', target: { x: at.x, y: at.y } }, scriptedRng(rolls));
  // The save rolls low (it fails), then the damage die. Anyone can hold it; a lemure stands in so Rooker may blast it.
  const duel = () => {
    const g = lemure('g', 4, 3);
    return { g, s: arena([hero('rooker', 3, 3), g]) };
  };

  it('halves incoming damage, rounded down', () => {
    const plain = duel();
    expect(blast(plain.s, plain.g, [1, 9]).targets[0].damage).toBe(9);
    const dodged = duel();
    applyCondition(dodged.g, 'uncanny-dodge', 1, true);
    const r = blast(dodged.s, dodged.g, [1, 9]).targets[0];
    expect(r.damage).toBe(4);
    expect(r.hpBefore - r.hpAfter).toBe(4);
  });

  it('never takes a hit below 1', () => {
    const { g, s } = duel();
    applyCondition(g, 'uncanny-dodge', 1, true);
    expect(blast(s, g, [1, 1]).targets[0].damage).toBe(1);
  });

  it('lasts until the holder\'s next turn begins, and not a moment more', () => {
    const az = hero('azrael', 3, 3);
    const s = arena([az, lemure('g', 8, 3)]);
    startNextTurn(s, scriptedRng(first)); // azrael's turn: he uses it (fresh, like an ability cast on his own turn)
    applyCondition(az, 'uncanny-dodge', 1, true);
    let t = startNextTurn(s, scriptedRng([1])); // the lemure's turn: still up
    expect(t.unitId).toBe('g');
    expect(az.conditions.map((c) => c.id)).toEqual(['uncanny-dodge']);
    t = startNextTurn(s, scriptedRng([20, 1])); // a new round, azrael first: gone before he acts
    expect(t.unitId).toBe('azrael');
    expect(t.events.find((e) => e.type === 'expired')).toMatchObject({ unitId: 'azrael', conditionId: 'uncanny-dodge' });
    expect(az.conditions).toEqual([]);
  });
});

describe('Shield Ally\'s buff (D-374)', () => {
  it('is +2 Defense, and sits beside Barkskin as its own condition', () => {
    const w = hero('thump', 1, 1);
    applyCondition(w, 'shielded', 3, false);
    expect(statShift(w, 'defense')).toBe(2);
    applyCondition(w, 'barkskin', 3, false);
    expect(statShift(w, 'defense')).toBe(4);
    applyCondition(w, 'shielded', 5, false);
    expect(w.conditions.find((c) => c.id === 'shielded')).toMatchObject({ turns: 5, magnitude: 2 });
  });
});
