import { afterEach, describe, expect, it } from 'vitest';
import { campaign } from '../campaign';
import { useSliceCampaign } from '../campaign/testing';
import { applyCondition, applyPlanned, effectiveStat, planCondition, resolveAction, riderMagnitude, rollAttack, scriptedRng, startNextTurn, statShift } from './index';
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

  it('adds shifts with no cap, as the original does (two +2 Defense conditions are +4)', () => {
    const w = hero('wren', 1, 1);
    applyCondition(w, 'guarded', 2, false); // +2 Defense
    applyCondition(w, 'hidden', 2, false); // +2 Defense
    expect(statShift(w, 'defense')).toBe(4);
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

describe('no boss weakening (D-259)', () => {
  it('a boss takes Held and a debuff exactly as anyone does', () => {
    const b = boss('b', 5, 5);
    expect(planCondition(b, 'held', 1, 0).landed).toEqual({ id: 'held', turns: 1, magnitude: 0 });
    expect(applyPlanned(b, planCondition(b, 'held', 1, 0).landed!, false)).toBe(true);
    expect(b.conditions.map((c) => c.id)).toEqual(['held']);
    expect(planCondition(b, 'poisoned', 3, 2).landed?.turns).toBe(3);
  });

  it('a standard monster takes the strong condition as is', () => {
    const g = gloom('g', 5, 5);
    expect(planCondition(g, 'held', 1, 0).landed).toEqual({ id: 'held', turns: 1, magnitude: 0 });
  });
});
