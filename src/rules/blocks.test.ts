import { afterEach, describe, expect, it } from 'vitest';
import { useSliceCampaign } from '../campaign/testing';
import { applyCondition, canStillMove, cleansable, createRng, moveUnit, resolveAction, runEnemyTurn, scriptedRng, validateAction } from './index';
import { arena, gloom, hero, rogue } from './testkit';
import type { Action, Unit } from './types';

afterEach(() => useSliceCampaign());

const ability = (id: string, target: { x: number; y: number }): Action => ({ type: 'ability', abilityId: id, target });
const startTurn = (s: ReturnType<typeof arena>, u: Unit) => {
  s.turn = { unitId: u.id, moved: false, acted: false, actions: 0 };
};

describe('cleanse (5.3.3)', () => {
  it('removes every debuff, never a buff, and reports them (D-261)', () => {
    const w = hero('wren', 3, 4, { abilities: ['test-restoration'] });
    const ally = hero('ally', 4, 4);
    applyCondition(ally, 'poisoned', 3, false, 2); // aiValue 1.2
    applyCondition(ally, 'exposed', 3, false); // aiValue 2.5
    applyCondition(ally, 'blessed', 3, false); // a buff: never a default target
    const g = gloom('g', 9, 8);
    const s = arena([w, ally, g]);
    expect(cleansable(ally, { kinds: ['debuff'] })).toEqual(['exposed', 'poisoned']);
    const r = resolveAction(s, 'wren', ability('test-restoration', ally), scriptedRng([]));
    expect(r.ok).toBe(true);
    expect(r.targets[0]).toMatchObject({ outcome: 'restore', conditionsRemoved: ['exposed', 'poisoned'] });
    expect(ally.conditions.map((c) => c.id)).toEqual(['blessed']);
    expect(r.summary).toContain('cleansed of Exposed, Poisoned');
  });

  it('a cleanse that removes a condition from an ally is an action that works (D-207)', () => {
    const w = hero('wren', 3, 4, { abilities: ['test-restoration'] });
    const ally = hero('ally', 4, 4);
    applyCondition(ally, 'poisoned', 3, false, 2);
    const g = gloom('g', 9, 8);
    const s = arena([w, ally, g]);
    const r = resolveAction(s, 'wren', ability('test-restoration', ally), scriptedRng([]));
    expect(r.xp[0]).toMatchObject({ unitId: 'wren', amount: 5, reason: 'action', label: 'buff' });
  });

  it('an item cleanse (Antidote) removes only the listed condition, and is refused when there is none', () => {
    const w = hero('wren', 3, 4);
    const g = gloom('g', 9, 8);
    const s = arena([w, g]);
    s.bag.antidote = 2;
    expect(validateAction(s, 'wren', { type: 'item', itemId: 'antidote' })).toMatch(/nothing to cleanse/);
    applyCondition(w, 'poisoned', 3, false, 2);
    applyCondition(w, 'exposed', 3, false);
    const r = resolveAction(s, 'wren', { type: 'item', itemId: 'antidote' }, scriptedRng([]));
    expect(r.ok).toBe(true);
    expect(r.targets[0].conditionsRemoved).toEqual(['poisoned']);
    expect(w.conditions.map((c) => c.id)).toEqual(['exposed']);
    expect(s.bag.antidote).toBe(1);
  });

});

describe('Hidden ends on an attack', () => {
  it('a miss still spends Hidden, and a debuff verb does not', () => {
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
    expect(canStillMove(s, 'rogue')).toBe(false); // the menu offers no Move after both actions (note 64)
    expect(moveUnit(s, 'rogue', { x: 3, y: 5 }).ok).toBe(false);
  });

  it('after one action and no move, it may still move (hit and run), so Move stays offered', () => {
    const r = rogue('rogue', 3, 4);
    const g = gloom('g', 5, 4, { hp: 60, maxHp: 60 });
    const s = arena([r, g]);
    startTurn(s, r);
    expect(canStillMove(s, 'rogue')).toBe(true);
    resolveAction(s, 'rogue', ability('test-psychic-blade', g), scriptedRng([15, 2]));
    expect(canStillMove(s, 'rogue')).toBe(true);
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
