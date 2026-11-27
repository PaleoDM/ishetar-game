import { afterEach, describe, expect, it } from 'vitest';
import { campaign } from '../campaign';
import { useSliceCampaign, withTuning } from '../campaign/testing';
import { applyCondition, chooseAction, cleansable, createRng, endTurn, gateError, moveUnit, previewAbility, resolveAction, runEnemyTurn, scriptedRng, validTargets, validateAction } from './index';
import { arena, boss, gloom, hero, rogue } from './testkit';
import type { AbilityDef } from '../campaign';
import type { Action, Unit } from './types';

afterEach(() => {
  delete campaign().abilities['test-reveal'];
  delete campaign().monsters.gloomling.xpValue;
  useSliceCampaign();
});

const ability = (id: string, target: { x: number; y: number }): Action => ({ type: 'ability', abilityId: id, target });
const startTurn = (s: ReturnType<typeof arena>, u: Unit) => {
  s.turn = { unitId: u.id, moved: false, acted: false, actions: 0 };
};

describe('cleanse (5.3.3)', () => {
  it('removes the highest-value debuff first and reports it', () => {
    const w = hero('wren', 3, 4, { abilities: ['test-restoration'] });
    const ally = hero('ally', 4, 4);
    applyCondition(ally, 'poisoned', 3, false, 2); // aiValue 1.2
    applyCondition(ally, 'slowed', 3, false); // aiValue 2.5
    applyCondition(ally, 'blessed', 3, false); // a buff: never a default target
    const g = gloom('g', 9, 8);
    const s = arena([w, ally, g]);
    expect(cleansable(ally, { count: 1, kinds: ['debuff'] })).toEqual(['slowed', 'poisoned']);
    const r = resolveAction(s, 'wren', ability('test-restoration', ally), scriptedRng([]));
    expect(r.ok).toBe(true);
    expect(r.targets[0]).toMatchObject({ outcome: 'restore', conditionsRemoved: ['slowed'] });
    expect(ally.conditions.map((c) => c.id)).toEqual(['poisoned', 'blessed']);
    expect(r.summary).toContain('cleansed of Slowed');
  });

  it('earns cleanse XP per condition removed from an ally, scaled like heal XP', () => {
    const w = hero('wren', 3, 4, { abilities: ['test-restoration'] });
    const ally = hero('ally', 4, 4);
    applyCondition(ally, 'poisoned', 3, false, 2);
    const g = gloom('g', 9, 8); // level 2: gap 1 -> x0.5
    const s = arena([w, ally, g]);
    const r = resolveAction(s, 'wren', ability('test-restoration', ally), scriptedRng([]));
    expect(r.xp).toEqual([expect.objectContaining({ unitId: 'wren', amount: 3, reason: 'action' })]); // 6 * 0.5
  });

  it('an item cleanse (Antidote) removes only the listed condition, and is refused when there is none', () => {
    const w = hero('wren', 3, 4);
    const g = gloom('g', 9, 8);
    const s = arena([w, g]);
    s.bag.antidote = 2;
    expect(validateAction(s, 'wren', { type: 'item', itemId: 'antidote' })).toMatch(/nothing to cleanse/);
    applyCondition(w, 'poisoned', 3, false, 2);
    applyCondition(w, 'slowed', 3, false);
    const r = resolveAction(s, 'wren', { type: 'item', itemId: 'antidote' }, scriptedRng([]));
    expect(r.ok).toBe(true);
    expect(r.targets[0].conditionsRemoved).toEqual(['poisoned']);
    expect(w.conditions.map((c) => c.id)).toEqual(['slowed']);
    expect(s.bag.antidote).toBe(1);
  });

  it('strips an enemy buff before landing a rider, and counts as a contribution on that enemy', () => {
    campaign().abilities['test-reveal'] = {
      id: 'test-reveal',
      name: 'Revealing Light',
      verb: 'debuff',
      shape: 'single',
      range: 3,
      cost: 0,
      roll: 'none',
      target: 'enemy',
      cleanse: { count: 'all', kinds: ['buff'], ids: ['hidden'] },
      condition: { id: 'exposed', turns: 2 },
      gates: {},
      afterUse: { userGains: [], userLoses: [] },
      friendlyFire: 'enemies',
      fx: 'bolt',
      description: 'test',
    } as AbilityDef;
    const w = hero('wren', 3, 4, { abilities: ['test-reveal'] });
    const g = gloom('g', 5, 4);
    applyCondition(g, 'hidden', 3, false);
    applyCondition(g, 'guarded', 3, false);
    const s = arena([w, g]);
    const r = resolveAction(s, 'wren', ability('test-reveal', g), scriptedRng([]));
    expect(r.targets[0].conditionsRemoved).toEqual(['hidden']);
    expect(g.conditions.map((c) => c.id).sort()).toEqual(['exposed', 'guarded']);
    expect(s.contributors.g).toEqual(['wren']);
  });
});

describe('gated abilities (5.3.4)', () => {
  it('Deathblow needs Hidden and no movement, with readable errors', () => {
    const r = rogue('rogue', 3, 4);
    const g = gloom('g', 4, 4);
    const s = arena([r, g]);
    startTurn(s, r);
    const deathblow = campaign().abilities['test-deathblow'];
    expect(gateError(r, deathblow, false)).toBe('Needs Hidden');
    expect(validateAction(s, 'rogue', ability('test-deathblow', g))).toBe('Needs Hidden');
    expect(previewAbility(s, 'rogue', 'test-deathblow', g)).toMatchObject({ valid: false, error: 'Needs Hidden' });
    expect(validTargets(s, 'rogue', 'test-deathblow')).toEqual([]);

    applyCondition(r, 'hidden', 3, false);
    expect(validateAction(s, 'rogue', ability('test-deathblow', g))).toBeNull();
    expect(validTargets(s, 'rogue', 'test-deathblow')).toEqual([{ x: 4, y: 4 }]);
    expect(gateError(r, deathblow, true)).toBe('Must not have moved');
    s.turn!.moved = true;
    expect(validateAction(s, 'rogue', ability('test-deathblow', g))).toBe('Must not have moved');
  });

  it('afterUse: Deathblow leaves the user Exposed for a turn and spends Hidden', () => {
    const r = rogue('rogue', 3, 4);
    const g = gloom('g', 4, 4, { hp: 40, maxHp: 40 });
    applyCondition(r, 'hidden', 3, false);
    const s = arena([r, g]);
    startTurn(s, r);
    const res = resolveAction(s, 'rogue', ability('test-deathblow', g), scriptedRng([15, 3, 3, 4, 4]));
    expect(res.ok).toBe(true);
    expect(res.userLost).toEqual(['hidden']);
    expect(res.userGained).toEqual([{ id: 'exposed', turns: 1 }]);
    expect(r.conditions.map((c) => c.id)).toEqual(['exposed']);
    expect(res.summary).toContain('Rogue is Exposed for 1');
    // applied on its own turn, so it survives the end of this turn and lasts through the enemy turn
    endTurn(s);
    expect(r.conditions).toHaveLength(1);
    s.turn = { unitId: 'rogue', moved: false, acted: false, actions: 0 };
    endTurn(s);
    expect(r.conditions).toHaveLength(0);
  });

  it('Hidden adds its sneak die to a damaging ability, then ends on the attack', () => {
    const r = rogue('rogue', 3, 4);
    const g = gloom('g', 5, 4, { hp: 40, maxHp: 40 });
    applyCondition(r, 'hidden', 3, false);
    const s = arena([r, g]);
    // psychic blade 1d6 (range 2): d20, 1d6, then the sneak 1d6
    const res = resolveAction(s, 'rogue', ability('test-psychic-blade', g), scriptedRng([15, 3, 5]));
    expect(res.targets[0]).toMatchObject({ outcome: 'hit', damage: 8, diceRolls: [3] });
    expect(res.targets[0].lines.join(' ')).toContain('1d6 + 1d6 Hidden = 8');
    expect(res.userLost).toEqual(['hidden']);
    expect(r.conditions).toHaveLength(0);
    // a second attack has no sneak die
    const again = resolveAction(s, 'rogue', ability('test-psychic-blade', g), scriptedRng([15, 3]));
    expect(again.targets[0].damage).toBe(3);
  });

  it('a crit maxes the sneak die and rolls it again', () => {
    const r = rogue('rogue', 3, 4);
    const g = gloom('g', 5, 4, { hp: 80, maxHp: 80 });
    applyCondition(r, 'hidden', 3, false);
    const s = arena([r, g]);
    // d20 20 (crit), base 1d6: max 6 + reroll 2 = 8, sneak 1d6: max 6 + reroll 4 = 10
    const res = resolveAction(s, 'rogue', ability('test-psychic-blade', g), scriptedRng([20, 2, 4]));
    expect(res.targets[0]).toMatchObject({ outcome: 'crit', damage: 18 });
  });

  it('bonus dice do not apply to a non-damage verb, and a miss still spends Hidden', () => {
    const r = rogue('rogue', 3, 4);
    const g = gloom('g', 5, 4);
    applyCondition(r, 'hidden', 3, false);
    const s = arena([r, g]);
    const res = resolveAction(s, 'rogue', ability('test-psychic-blade', g), scriptedRng([2]));
    expect(res.targets[0].outcome).toBe('miss');
    expect(res.userLost).toEqual(['hidden']);
    const e = rogue('rogue', 3, 4);
    applyCondition(e, 'hidden', 3, false);
    const s2 = arena([e, gloom('g', 4, 4)]);
    resolveAction(s2, 'rogue', ability('test-expose', s2.units[1]), scriptedRng([]));
    expect(e.conditions.map((c) => c.id)).toEqual(['hidden']); // debuff verb: not an attack
  });

  it('the AI never plans a gated ability it cannot use', () => {
    const r = hero('wren', 3, 4);
    const g = gloom('g', 4, 4, { abilities: ['test-deathblow'] });
    const s = arena([r, g]);
    const c = chooseAction(s, 'g', createRng(5));
    expect(c.ability).not.toBe('test-deathblow');
  });
});

describe('Steady Hands (5.3.5)', () => {
  it('stand still and act twice; the third action is refused', () => {
    const r = rogue('rogue', 3, 4);
    const g = gloom('g', 5, 4, { hp: 60, maxHp: 60 });
    const s = arena([r, g]);
    startTurn(s, r);
    const one = resolveAction(s, 'rogue', ability('test-psychic-blade', g), scriptedRng([15, 2]));
    expect(one.ok).toBe(true);
    expect(s.turn).toMatchObject({ actions: 1, acted: false });
    const two = resolveAction(s, 'rogue', ability('test-psychic-blade', g), scriptedRng([15, 2]));
    expect(two.ok).toBe(true);
    expect(s.turn).toMatchObject({ actions: 2, acted: true });
    expect(resolveAction(s, 'rogue', ability('test-psychic-blade', g), scriptedRng([15, 2])).error).toMatch(/already acted/);
    expect(moveUnit(s, 'rogue', { x: 3, y: 5 }).ok).toBe(false);
  });

  it('moving first gives up the extra action', () => {
    const r = rogue('rogue', 3, 4);
    const g = gloom('g', 6, 4);
    const s = arena([r, g]);
    startTurn(s, r);
    expect(moveUnit(s, 'rogue', { x: 4, y: 4 }).ok).toBe(true);
    resolveAction(s, 'rogue', ability('test-psychic-blade', g), scriptedRng([15, 2]));
    expect(s.turn).toMatchObject({ actions: 1, acted: true });
  });

  it('hit and run still works: one action, then move, and the extra action is gone', () => {
    const r = rogue('rogue', 3, 4);
    const g = gloom('g', 5, 4);
    const s = arena([r, g]);
    startTurn(s, r);
    resolveAction(s, 'rogue', ability('test-psychic-blade', g), scriptedRng([15, 2]));
    expect(s.turn?.acted).toBe(false);
    expect(moveUnit(s, 'rogue', { x: 2, y: 4 }).ok).toBe(true);
    expect(s.turn).toMatchObject({ moved: true, actions: 1, acted: true });
  });

  it('a unit without the trait still gets exactly one action', () => {
    const w = hero('wren', 3, 4);
    const g = gloom('g', 4, 4, { hp: 60, maxHp: 60 });
    const s = arena([w, g]);
    startTurn(s, w);
    resolveAction(s, 'wren', ability('blade', g), scriptedRng([15, 2]));
    expect(s.turn).toMatchObject({ actions: 1, acted: true });
  });

  it('Wait uses up every action', () => {
    const r = rogue('rogue', 3, 4);
    const s = arena([r, gloom('g', 9, 8)]);
    startTurn(s, r);
    resolveAction(s, 'rogue', { type: 'wait' }, scriptedRng([]));
    expect(s.turn?.acted).toBe(true);
  });

  it('the AI acts again with movement off the table', () => {
    for (let seed = 1; seed <= 12; seed++) {
      const target = hero('wren', 4, 4, { hp: 90, maxHp: 90 });
      const g = gloom('g', 5, 4, { hp: 40 });
      g.traits.push({ kind: 'extra-action-if-stationary', actions: 1 });
      const s = arena([target, g]);
      startTurn(s, g);
      const rng = createRng(seed);
      const out = runEnemyTurn(s, 'g', rng);
      if (out.moved) {
        expect(out.followUps).toHaveLength(0);
        expect(s.turn?.actions).toBe(1);
      } else {
        expect(out.followUps.length).toBe(1);
        expect(s.turn?.actions).toBe(2);
        expect(out.followUps[0].choice.moveTo).toBeNull();
      }
      expect(s.turn?.acted).toBe(true);
    }
  });
});

describe('XP by enemy level and role kill bonus (5.3.6)', () => {
  it('multiplies action XP by X(L) of the enemy, on top of the level-gap multiplier', () => {
    withTuning({ xp: { valueByEnemyLevel: [1, 2, 3] } as never });
    const w = hero('wren', 3, 4);
    const g = gloom('g', 4, 4, { hp: 60, maxHp: 60 }); // level 2: X = 2; gap 1: x0.5
    const s = arena([w, g]);
    const r = resolveAction(s, 'wren', ability('blade', g), scriptedRng([15, 2]));
    expect(r.xp).toEqual([expect.objectContaining({ amount: 10, reason: 'action' })]); // 10 * 0.5 * 2
  });

  it('a monster own xpValue overrides the table', () => {
    withTuning({ xp: { valueByEnemyLevel: [1, 2, 3] } as never });
    campaign().monsters.gloomling.xpValue = 4;
    const w = hero('wren', 3, 4);
    const g = gloom('g', 4, 4, { hp: 60, maxHp: 60 });
    const r = resolveAction(arena([w, g]), 'wren', ability('blade', g), scriptedRng([15, 2]));
    expect(r.xp[0].amount).toBe(20);
  });

  it('kill bonus scales by the role multiplier and by X(L)', () => {
    withTuning({ xp: { valueByEnemyLevel: [1, 1, 1.5], killBonusByProfile: { boss: 4 } } as never });
    const w = hero('wren', 3, 4);
    const b = boss('b', 4, 4, { hp: 1 }); // level 3 boss: gap 0
    const s = arena([w, b]);
    const r = resolveAction(s, 'wren', ability('blade', b), scriptedRng([15, 2]));
    const kill = r.xp.find((x) => x.reason === 'kill');
    expect(kill?.amount).toBe(180); // 30 * 4 * 1.5
    expect(r.xp.find((x) => x.reason === 'action')?.amount).toBe(15); // 10 * 1.5
  });

  it('heal XP is measured against the highest-level living enemy', () => {
    withTuning({ xp: { valueByEnemyLevel: [1, 3, 3] } as never });
    const w = hero('wren', 3, 4);
    w.abilities = ['guard'];
    const g = gloom('g', 9, 8); // reference: level 2, X = 3, gap 1: 0.5
    const s = arena([w, g]);
    const r = resolveAction(s, 'wren', { type: 'ability', abilityId: 'guard' }, scriptedRng([]));
    expect(r.xp).toEqual([expect.objectContaining({ amount: 9 })]); // buffApplied 6 * 0.5 * 3
  });

  it('with the slice defaults nothing moves: X = 1 and no role bonus', () => {
    const w = hero('wren', 3, 4);
    const g = gloom('g', 4, 4, { hp: 60, maxHp: 60 });
    const r = resolveAction(arena([w, g]), 'wren', ability('blade', g), scriptedRng([15, 2]));
    expect(r.xp[0].amount).toBe(5);
  });
});
