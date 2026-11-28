// Building blocks the heroes needed (Q-13): attack-then-save, temporary HP, passing through enemies, and a heal that revives at range.
import { afterEach, describe, expect, it } from 'vitest';
import { applyCondition, createBattleFromUnits, findPath, heroProgressFromUnit, moveUnit, previewAbility, reachableTiles, resolveAction, scriptedRng, tempHpOf, validateAction } from './index';
import { arena, gloom, hero } from './testkit';
import { useSliceCampaign } from '../campaign/testing';
import type { Action } from './types';

afterEach(() => useSliceCampaign());

const ability = (id: string, target: { x: number; y: number }): Action => ({ type: 'ability', abilityId: id, target });

describe('attack-then-save (two stages)', () => {
  // The actor always hits (Attack 30) and casts with Magic 12; the target has Defense 10 and Resilience 0.
  const duel = () => {
    const w = hero('wren', 3, 4, { abilities: ['test-stun-strike'], mana: 10, attack: 30, magic: 12 });
    const g = gloom('g', 4, 4, { defense: 10, resilience: 0, hp: 99, maxHp: 99 });
    return { s: arena([w, g]), w, g };
  };

  it('a hit and a failed save: the damage lands and so does the rider', () => {
    const { s, g } = duel();
    const r = resolveAction(s, 'wren', ability('test-stun-strike', { x: 4, y: 4 }), scriptedRng([10, 4, 5])); // d20 attack, 1d6, d20 save (5 < 12)
    const t = r.targets[0];
    expect(t.outcome).toBe('hit');
    expect(t.roll?.success).toBe(true);
    expect(t.saveRoll).toMatchObject({ kind: 'save', success: false, natural: 5 });
    expect(t.damage).toBe(7); // 3 + 4
    expect(g.conditions.map((c) => c.id)).toEqual(['held']);
    expect(t.lines.some((l) => l.startsWith('SAVE'))).toBe(true);
  });

  it('a hit and a passed save: full damage, no rider, and the line says the save cancelled it', () => {
    const { s, g } = duel();
    const r = resolveAction(s, 'wren', ability('test-stun-strike', { x: 4, y: 4 }), scriptedRng([10, 4, 19]));
    const t = r.targets[0];
    expect(t.saveRoll?.success).toBe(true);
    expect(t.damage).toBe(7); // not halved: the attack hit
    expect(t.conditionsApplied).toEqual([]);
    expect(t.conditionsCancelled).toEqual(['held']);
    expect(g.conditions).toEqual([]);
  });

  it('a miss never reaches the save and takes no second die', () => {
    const { s, w, g } = duel();
    w.attack = 0;
    const rng = scriptedRng([5, 12]); // d20 5 misses; the 12 is not consumed
    const r = resolveAction(s, 'wren', ability('test-stun-strike', { x: 4, y: 4 }), rng);
    expect(r.targets[0]).toMatchObject({ outcome: 'miss', damage: 0, saveRoll: null });
    expect(rng.remaining()).toBe(1);
    expect(g.conditions).toEqual([]);
  });

  it('a crit still has to beat the save for the rider', () => {
    const { s } = duel();
    const r = resolveAction(s, 'wren', ability('test-stun-strike', { x: 4, y: 4 }), scriptedRng([20, 3, 19])); // nat 20, re-rolled 1d6, save passed
    expect(r.targets[0].outcome).toBe('crit');
    expect(r.targets[0].conditionsApplied).toEqual([]);
  });
});

describe('temporary HP (a condition with tempHp)', () => {
  const setup = () => {
    const w = hero('wren', 3, 4, { hp: 20, maxHp: 20 });
    const g = gloom('g', 4, 4, { attack: 30 });
    const s = arena([w, g]);
    applyCondition(w, 'test-buffered', 3, false, 2);
    return { s, w, g };
  };
  const claw = (s: ReturnType<typeof arena>, roll: number) => resolveAction(s, 'g', ability('claw', { x: 3, y: 4 }), scriptedRng([10, roll]));

  it('applying the condition gives the buffer', () => {
    const { w } = setup();
    expect(tempHpOf(w)).toBe(6);
  });

  it('damage takes the buffer first, and a hit that fits inside it costs no HP', () => {
    const { s, w } = setup();
    const r = claw(s, 4);
    expect(r.targets[0]).toMatchObject({ absorbed: 4, damage: 4 });
    expect(w.hp).toBe(20);
    expect(tempHpOf(w)).toBe(2);
    expect(r.targets[0].lines.some((l) => l.includes('absorbed (no damage taken)'))).toBe(true);
  });

  it('what the buffer cannot cover goes on to HP', () => {
    const { s, w } = setup();
    claw(s, 4);
    claw(s, 6); // 2 left in the buffer, 4 through
    expect(w.hp).toBe(16);
    expect(tempHpOf(w)).toBe(0);
  });

  it('a fully absorbed hit does not wake a sleeper or end a damage-ended condition', () => {
    const { s, w } = setup();
    applyCondition(w, 'asleep', 2, false);
    claw(s, 3);
    expect(w.conditions.map((c) => c.id)).toContain('asleep');
  });

  it('expires with the condition: no buffer once it is gone, and a recast refills it without stacking', () => {
    const { w } = setup();
    w.tempHp = 3;
    applyCondition(w, 'test-buffered', 5, false, 2); // longer: refreshed
    expect(tempHpOf(w)).toBe(6);
    w.conditions = [];
    expect(tempHpOf(w)).toBe(0);
    applyCondition(w, 'test-buffered', 3, false, 2);
    expect(tempHpOf(w)).toBe(6);
  });

  it('is lost when the unit goes down, and does not outlast the battle', () => {
    const { s, w, g } = setup();
    expect(heroProgressFromUnit(w).conditions.map((c) => c.id)).not.toContain('test-buffered');
    w.hp = 1;
    w.tempHp = 0;
    claw(s, 5);
    expect(w.knockedOut).toBe(true);
    expect(w.tempHp).toBe(0);
    expect(g.knockedOut).toBe(false);
  });

  it('a cast of the ability puts the buffer on the caster', () => {
    const w = hero('wren', 3, 4, { abilities: ['test-bear-hide'], mana: 10 });
    const s = arena([w, gloom('g', 9, 8)]);
    resolveAction(s, 'wren', ability('test-bear-hide', w), scriptedRng([]));
    expect(tempHpOf(w)).toBe(6);
  });
});

describe('passing through enemies (a condition with passesEnemies)', () => {
  // A one-row corridor: Wren at 0, an enemy at 1, the goal at 2.
  const corridor = () => {
    const w = hero('wren', 0, 0);
    const g = gloom('g', 1, 0);
    const s = createBattleFromUnits({ width: 4, height: 1, units: [w, g] });
    return { s, w, g };
  };

  it('is blocked by an enemy without it', () => {
    const { s, w } = corridor();
    expect(findPath(s, w, { x: 2, y: 0 })).toBeNull();
  });

  it('passes through the enemy with it, but cannot end on its tile', () => {
    const { s, w } = corridor();
    applyCondition(w, 'test-phasing', 1, false);
    expect(findPath(s, w, { x: 2, y: 0 })?.map((p) => p.x)).toEqual([1, 2]);
    expect(findPath(s, w, { x: 1, y: 0 })).toBeNull();
    expect(reachableTiles(s, w).some((t) => t.x === 1)).toBe(false);
    const m = moveUnit(s, 'wren', { x: 2, y: 0 });
    expect(m.ok).toBe(true);
    expect(w.x).toBe(2);
  });

  it('is cast by an ability', () => {
    const { s, w } = corridor();
    w.abilities = ['test-phase-step'];
    resolveAction(s, 'wren', ability('test-phase-step', w), scriptedRng([]));
    expect(findPath(s, w, { x: 2, y: 0 })).not.toBeNull();
  });
});

describe('a heal revives a knocked-out ally at range', () => {
  const setup = (gap: number) => {
    const healer = hero('healer', 1, 4, { abilities: ['test-heal-word'], mana: 5 });
    const down = hero('down', 1 + gap, 4, { hp: 0, knockedOut: true });
    return { s: arena([healer, down, gloom('g', 11, 8)]), healer, down };
  };

  it('Healing Word brings an ally back from 0 HP at its full range 4', () => {
    const { s, down } = setup(4);
    expect(previewAbility(s, 'healer', 'test-heal-word', { x: 5, y: 4 }).valid).toBe(true);
    const r = resolveAction(s, 'healer', ability('test-heal-word', { x: 5, y: 4 }), scriptedRng([2]));
    expect(r.ok).toBe(true);
    expect(r.targets[0]).toMatchObject({ outcome: 'heal', revived: true });
    expect(down.knockedOut).toBe(false);
    expect(down.hp).toBe(r.targets[0].healed);
    expect(down.hp).toBeGreaterThan(0);
  });

  it('is out of range one tile farther', () => {
    const { s } = setup(5);
    expect(validateAction(s, 'healer', ability('test-heal-word', { x: 6, y: 4 }))).toBe('out of range');
  });
});
