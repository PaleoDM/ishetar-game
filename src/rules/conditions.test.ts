import { afterEach, describe, expect, it } from 'vitest';
import { campaign, getCondition } from '../campaign';
import { useSliceCampaign } from '../campaign/testing';
import { applyCondition, applyPlanned, effectiveStat, isImmune, moveUnit, planCondition, reachableTiles, resolveAction, riderMagnitude, rollAttack, scriptedRng, startNextTurn, statShift, unitMoveType } from './index';
import { addCondition, arena, boss, gloom, hero, removeTestConditions } from './testkit';
import type { Unit } from './types';

afterEach(() => {
  removeTestConditions();
  useSliceCampaign();
});

const cast = (s: ReturnType<typeof arena>, actor: string, abilityId: string, aim: Unit | { x: number; y: number }, rolls: number[]) =>
  resolveAction(s, actor, { type: 'ability', abilityId, target: { x: aim.x, y: aim.y } }, scriptedRng(rolls));

describe('stat shifts (5.3.1)', () => {
  it('sums shifts times magnitude over held conditions', () => {
    const w = hero('wren', 1, 1);
    applyCondition(w, 'blessed', 2, false); // +2 Attack, +2 Resilience
    applyCondition(w, 'exposed', 2, false); // -2 Defense
    expect(statShift(w, 'attack')).toBe(2);
    expect(statShift(w, 'resilience')).toBe(2);
    expect(statShift(w, 'defense')).toBe(-2);
    expect(statShift(w, 'magic')).toBe(0);
    expect(effectiveStat(w, 'attack')).toBe(w.attack + 2);
  });

  it('caps the total shift to one stat at the tuning cap (+/-3)', () => {
    const w = hero('wren', 1, 1);
    applyCondition(w, 'guarded', 2, false); // +2 Defense
    applyCondition(w, 'hidden', 2, false); // +2 Defense
    expect(statShift(w, 'defense')).toBe(3);
    const down = hero('wren', 1, 1);
    applyCondition(down, 'exposed', 2, false, 5);
    expect(statShift(down, 'defense')).toBe(-3);
  });

  it('adds the attacker shift to the roll and the target shift to the defence it must beat', () => {
    const w = hero('wren', 1, 1);
    const g = gloom('g', 2, 1);
    applyCondition(w, 'blessed', 2, false);
    applyCondition(g, 'exposed', 2, false);
    const r = rollAttack(scriptedRng([10]), w, g, { defense: 0, resilience: 0 });
    expect(r.modifier).toBe(w.attack + 2);
    expect(r.targetNumber).toBe(g.defense - 2);
    expect(r.breakdown.conditions).toBe(-2);
    expect(r.text).toContain('cond');
  });

  it('shifts Resilience on saves and Magic on the caster side', () => {
    const w = hero('wren', 1, 1);
    const g = gloom('g', 2, 1);
    applyCondition(g, 'blessed', 2, false); // +2 Resilience on the gloom
    const base = resolveAction(arena([hero('wren', 1, 1), gloom('g', 2, 1)]), 'wren', { type: 'ability', abilityId: 'frost-lance', target: { x: 2, y: 1 } }, scriptedRng([10, 2]));
    const s = arena([w, g]);
    const buffed = resolveAction(s, 'wren', { type: 'ability', abilityId: 'frost-lance', target: { x: 2, y: 1 } }, scriptedRng([10, 2]));
    expect(buffed.targets[0].roll?.modifier).toBe((base.targets[0].roll?.modifier ?? 0) + 2);
    expect(buffed.targets[0].roll?.breakdown.conditions).toBe(2);
  });

  it('shifts initiative by Speed', () => {
    addCondition({ id: 'test-swift', shifts: { speed: 1 }, magnitude: 2 });
    const w = hero('wren', 1, 1);
    applyCondition(w, 'test-swift', 2, false);
    const s = arena([w, gloom('g', 5, 5)]);
    const t = startNextTurn(s, scriptedRng([10, 10]));
    expect(t.initiative?.find((e) => e.unitId === 'wren')?.speed).toBe(w.speed + 2);
  });
});

describe('applying and refreshing with magnitude (5.3.1)', () => {
  it('takes the condition default, an explicit magnitude, or a level-scaled one', () => {
    const w = hero('wren', 1, 1);
    applyCondition(w, 'guarded', 2, false);
    expect(w.conditions[0].magnitude).toBe(2);
    const p = campaign().abilities['test-poison'].condition!;
    expect(riderMagnitude(p, 1)).toBe(2);
    expect(riderMagnitude(p, 4)).toBe(2);
    expect(riderMagnitude(p, 5)).toBe(3);
    expect(riderMagnitude(p, 9)).toBe(4);
    expect(riderMagnitude({ id: 'blessed', turns: 1, magnitude: 1 }, 9)).toBe(1);
  });

  it('refresh keeps the longer turns and the bigger magnitude', () => {
    const w = hero('wren', 1, 1);
    applyCondition(w, 'blessed', 3, false, 1);
    expect(applyCondition(w, 'blessed', 2, false, 2)).toBe(true); // stronger only
    expect(w.conditions[0]).toMatchObject({ turns: 3, magnitude: 2 });
    expect(applyCondition(w, 'blessed', 5, false, 1)).toBe(true); // longer only
    expect(w.conditions[0]).toMatchObject({ turns: 5, magnitude: 2 });
    expect(applyCondition(w, 'blessed', 1, false, 1)).toBe(false);
  });
});

describe('damage over time (5.3.1)', () => {
  it('hits for its magnitude at turn start, with a generic dot event', () => {
    const w = hero('wren', 5, 5);
    const g = gloom('g', 6, 5);
    applyCondition(w, 'poisoned', 2, false, 3);
    const s = arena([w, g]);
    const hp = w.hp;
    let t = startNextTurn(s, scriptedRng([20, 1]));
    expect(t.unitId).toBe('wren');
    expect(t.events.find((e) => e.type === 'dot')).toMatchObject({ unitId: 'wren', conditionId: 'poisoned', damage: 3, hpBefore: hp, hpAfter: hp - 3, knockedOut: false });
    t = startNextTurn(s, scriptedRng([1]));
    expect(t.unitId).toBe('g');
  });

  it('a level-5 caster lands Poison at magnitude 3', () => {
    const w = hero('wren', 3, 4, { level: 5, abilities: ['test-poison'] });
    const g = gloom('g', 5, 4);
    const s = arena([w, g]);
    const r = cast(s, 'wren', 'test-poison', g, [1]); // save fails
    expect(r.targets[0].outcome).toBe('fail');
    expect(g.conditions).toEqual([{ id: 'poisoned', turns: 3, magnitude: 3 }]);
  });

  it('two damage-over-time conditions each report their own event', () => {
    const w = hero('wren', 5, 5);
    applyCondition(w, 'poisoned', 2, false, 2);
    applyCondition(w, 'burning', 2, false);
    const s = arena([w, gloom('g', 8, 8)]);
    const t = startNextTurn(s, scriptedRng([20, 1]));
    const dots = t.events.filter((e) => e.type === 'dot');
    expect(dots.map((d) => (d.type === 'dot' ? d.conditionId : ''))).toEqual(['poisoned', 'burning']);
  });
});

describe('immunity (5.3.1)', () => {
  it('a held condition can grant immunity to others', () => {
    addCondition({ id: 'test-aura', grantsImmunity: ['poisoned'] });
    const w = hero('wren', 1, 1);
    expect(isImmune(w, 'poisoned')).toBe(false);
    applyCondition(w, 'test-aura', 2, false);
    expect(isImmune(w, 'poisoned')).toBe(true);
    expect(planCondition(w, 'poisoned', 3, 2)).toMatchObject({ landed: null, cancelled: 'poisoned', reason: 'immune' });
  });

  it('an immune gear trait blocks the condition (Amulet of Purity), and says so', () => {
    const w = hero('wren', 3, 4);
    w.traits.push({ kind: 'immune', conditions: ['poisoned'] });
    const g = gloom('g', 5, 4, { abilities: ['test-poison'], mana: 5, maxMana: 5 });
    const s = arena([w, g]);
    const r = resolveAction(s, 'g', { type: 'ability', abilityId: 'test-poison', target: { x: 3, y: 4 } }, scriptedRng([1]));
    expect(r.targets[0].conditionsCancelled).toEqual(['poisoned']);
    expect(r.targets[0].lines.join(' ')).toContain('resisted (immune)');
    expect(w.conditions).toHaveLength(0);
  });
});

describe('movement type override and the move-cost trait (5.3.1)', () => {
  it('Wings of Dawn style override lets a walker cross water', () => {
    addCondition({ id: 'test-wings', moveTypeOverride: 'flying' });
    const w = hero('wren', 2, 2);
    const s = arena([w, gloom('g', 10, 8)], 8, 5, { '3,2': 'water0' });
    const cross = (x: number, y: number) => reachableTiles(s, w).some((t) => t.x === x && t.y === y);
    expect(cross(3, 2)).toBe(false);
    applyCondition(w, 'test-wings', 2, false);
    expect(unitMoveType(w)).toBe('flying');
    expect(cross(3, 2)).toBe(true);
    expect(moveUnit(s, 'wren', { x: 3, y: 2 }).ok).toBe(true);
  });

  it("Pathfinder's Boots make rough ground cost 1", () => {
    const tiles = { '3,2': 'forest', '4,2': 'forest', '5,2': 'forest', '6,2': 'forest' };
    const plain = hero('wren', 2, 2);
    const s = arena([plain, gloom('g', 10, 8)], 12, 5, tiles);
    const w = hero('wren', 2, 2);
    w.traits.push({ kind: 'move-cost', terrainKind: 'rough', cost: 1 });
    const s2 = arena([w, gloom('g', 10, 8)], 12, 5, tiles);
    const far = (st: ReturnType<typeof arena>, u: Unit) => Math.max(...reachableTiles(st, u).filter((t) => t.y === 2).map((t) => t.x));
    expect(far(s, plain)).toBe(5); // 3 forest tiles at cost 2 = 6
    expect(far(s2, w)).toBe(8); // all at cost 1
  });
});

describe('crit-range trait', () => {
  it('crits on a natural roll at or above the trait minimum', () => {
    const w = hero('wren', 1, 1);
    const g = gloom('g', 2, 1);
    expect(rollAttack(scriptedRng([19]), w, g, { defense: 0, resilience: 0 }).crit).toBe(false);
    w.traits.push({ kind: 'crit-range', min: 19 });
    const r = rollAttack(scriptedRng([19]), w, g, { defense: 0, resilience: 0 });
    expect(r).toMatchObject({ crit: true, success: true });
    expect(r.text).toContain('CRIT');
    expect(rollAttack(scriptedRng([1]), w, g, { defense: 0, resilience: 0 }).autoMiss).toBe(true);
  });
});

describe('Rooted (5.3.2)', () => {
  it('a failed save roots the unit: it cannot move, but may stay', () => {
    const w = hero('wren', 3, 4, { abilities: ['test-entangle'] });
    const g = gloom('g', 5, 4);
    const s = arena([w, g]);
    const r = cast(s, 'wren', 'test-entangle', g, [1]);
    expect(r.targets[0].conditionsApplied).toEqual([{ id: 'rooted', turns: 1 }]);
    expect(reachableTiles(s, g)).toEqual([{ x: 5, y: 4, cost: 0 }]);
    expect(moveUnit(s, 'g', { x: 6, y: 4 })).toMatchObject({ ok: false, error: expect.stringMatching(/rooted/) });
    expect(moveUnit(s, 'g', { x: 5, y: 4 }).ok).toBe(true);
  });

  it('a passed save cancels the strong condition', () => {
    const w = hero('wren', 3, 4, { abilities: ['test-entangle'] });
    const g = gloom('g', 5, 4);
    const s = arena([w, g]);
    const r = cast(s, 'wren', 'test-entangle', g, [20]);
    expect(r.targets[0].conditionsCancelled).toEqual(['rooted']);
    expect(g.conditions).toHaveLength(0);
  });
});

describe('Asleep (5.3.2)', () => {
  it('skips the turn like Held, and the event names the condition', () => {
    const w = hero('wren', 1, 1);
    const g = gloom('g', 8, 8);
    applyCondition(g, 'asleep', 2, false);
    const s = arena([w, g]);
    const t = startNextTurn(s, scriptedRng([1, 20]));
    expect(t.events).toContainEqual({ type: 'held', unitId: 'g', conditionId: 'asleep' });
    expect(t.events).toContainEqual({ type: 'skipped', unitId: 'g', reason: 'condition', conditionId: 'asleep' });
    expect(t.unitId).toBe('wren');
  });

  it('ends the moment its holder takes damage, and reports it', () => {
    const w = hero('wren', 3, 4);
    const g = gloom('g', 4, 4);
    applyCondition(g, 'asleep', 3, false);
    const s = arena([w, g]);
    const r = cast(s, 'wren', 'blade', g, [15, 3]);
    expect(r.targets[0].damage).toBe(3);
    expect(r.targets[0].conditionsEnded).toEqual(['asleep']);
    expect(g.conditions).toHaveLength(0);
    expect(r.summary).toContain('Asleep ends');
  });

  it('a missed attack does not wake it', () => {
    const w = hero('wren', 3, 4);
    const g = gloom('g', 4, 4);
    applyCondition(g, 'asleep', 3, false);
    const s = arena([w, g]);
    const r = cast(s, 'wren', 'blade', g, [2]);
    expect(r.targets[0].outcome).toBe('miss');
    expect(g.conditions).toHaveLength(1);
  });

  it('damage over time wakes a sleeper too', () => {
    const w = hero('wren', 8, 8);
    const g = gloom('g', 1, 1, { hp: 14 });
    applyCondition(g, 'asleep', 3, false);
    applyCondition(g, 'poisoned', 3, false, 2);
    const s = arena([w, g]);
    const t = startNextTurn(s, scriptedRng([1, 20])); // g goes first
    const dot = t.events.find((e) => e.type === 'dot');
    expect(dot).toMatchObject({ unitId: 'g', conditionsEnded: ['asleep'] });
    // it woke, so its turn is not skipped
    expect(t.unitId).toBe('g');
  });
});

describe('boss rules (5.3.2, power-curve 7.3)', () => {
  it('weakens a strong condition: Held becomes Rooted, and the boss gains resolve', () => {
    const b = boss('b', 5, 5);
    const plan = planCondition(b, 'held', 1, 0);
    expect(plan.landed).toEqual({ id: 'rooted', turns: 1, magnitude: 0, weakenedFrom: 'held' });
    expect(applyPlanned(b, plan.landed!, false)).toBe(true);
    expect(b.conditions.map((c) => c.id)).toEqual(['rooted']);
    expect(b.resolve).toEqual({ held: 2 });
    expect(planCondition(b, 'held', 1, 0)).toMatchObject({ landed: null, cancelled: 'held', reason: 'resolve' });
  });

  it('resolve wears off over the boss own turns', () => {
    const b = boss('b', 5, 5);
    const w = hero('wren', 1, 1);
    applyPlanned(b, planCondition(b, 'held', 1, 0).landed!, false);
    const s = arena([w, b]);
    s.turn = { unitId: 'b', moved: false, acted: false, actions: 0 };
    s.round = 1;
    startNextTurn(s, scriptedRng([1, 20])); // ends b's open turn: resolve 2 -> 1
    expect(b.resolve).toEqual({ held: 1 });
    s.turn = { unitId: 'b', moved: false, acted: false, actions: 0 };
    startNextTurn(s, scriptedRng([1, 20]));
    expect(b.resolve).toEqual({});
    expect(planCondition(b, 'held', 1, 0).landed?.id).toBe('rooted');
  });

  it('Sleep lands as Slowed 2 on a boss, end to end', () => {
    const w = hero('wren', 3, 4, { abilities: ['test-sleep'] });
    const b = boss('b', 5, 4);
    const s = arena([w, b]);
    const r = cast(s, 'wren', 'test-sleep', b, [1]);
    expect(r.targets[0].conditionsApplied).toEqual([{ id: 'slowed', turns: 2 }]);
    expect(b.conditions.map((c) => c.id)).toEqual(['slowed']);
    expect(r.targets[0].lines.join(' ')).toContain('resists Asleep');
    expect(getCondition('asleep').bossWeakensTo?.id).toBe('slowed');
  });

  it('caps a weak debuff at the boss weak-turn cap', () => {
    const b = boss('b', 5, 5);
    expect(planCondition(b, 'poisoned', 3, 2).landed).toMatchObject({ id: 'poisoned', turns: 2 });
    expect(planCondition(b, 'poisoned', 1, 2).landed?.turns).toBe(1);
    const g = gloom('g', 5, 5);
    expect(planCondition(g, 'poisoned', 3, 2).landed?.turns).toBe(3);
    // buffs are not capped
    expect(planCondition(b, 'blessed', 3, 2).landed?.turns).toBe(3);
  });

  it('a standard monster takes the strong condition as is', () => {
    const g = gloom('g', 5, 5);
    expect(planCondition(g, 'held', 1, 0).landed).toEqual({ id: 'held', turns: 1, magnitude: 0 });
  });
});
