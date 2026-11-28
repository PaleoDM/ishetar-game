// Building block: the `extra-turn` trait (power-curve 15.2, D-083). A unit with it gets extra initiative slots, each
// rolled separately, so a boss acts more than once a round; conditions, burns, zones and resolve count once per round.
import { describe, expect, it } from 'vitest';
import { applyCondition, createRng, endTurn, scriptedRng, startNextTurn, startRound } from './index';
import { arena, gloom, hero, twin } from './testkit';
import { getMonster } from '../campaign';
import type { BattleState } from './types';

/** Speed 0 everywhere, so the rolls alone set the order. */
const flat = (s: BattleState) => s.units.forEach((u) => (u.speed = 0));
const turnsOf = (s: BattleState, rng: ReturnType<typeof scriptedRng>, n: number) => {
  const seq: { id: string | null; extra: boolean }[] = [];
  for (let i = 0; i < n; i++) {
    const t = startNextTurn(s, rng);
    seq.push({ id: t.unitId, extra: s.turn?.extra === true });
  }
  return seq;
};

describe('extra-turn trait', () => {
  it('is on the slice test boss as data', () => {
    expect(getMonster('test-boss-twice').traits).toEqual([{ kind: 'extra-turn', slots: 1 }]);
    expect(getMonster('test-boss').traits).toEqual([]);
  });

  it('rolls one extra initiative slot, separately, after every unit has rolled once', () => {
    const w = hero('wren', 1, 1);
    const t = twin('t', 8, 5);
    const g = gloom('g', 9, 6);
    const s = arena([w, t, g]);
    flat(s);
    // first rolls in unit order: wren 10, twin 15, gloom 3; then the twin's extra slot: 20
    const init = startRound(s, scriptedRng([10, 15, 3, 20]));
    expect(s.order).toEqual(['t', 't', 'wren', 'g']);
    expect(init.map((e) => e.total)).toEqual([20, 15, 10, 3]);
    expect(init[0].text).toContain('(extra turn)');
    expect(init[1].text).not.toContain('extra');
  });

  it('the extra slot can fall anywhere in the round, not just after the first', () => {
    const w = hero('wren', 1, 1);
    const t = twin('t', 8, 5);
    const s = arena([w, t]);
    flat(s);
    startRound(s, scriptedRng([20, 2, 10])); // wren 20; twin 2; twin extra 10
    expect(s.order).toEqual(['wren', 't', 't']);
    s.round = 0;
    startRound(s, scriptedRng([5, 15, 12])); // wren 5; twin 15; extra 12: both twin slots before wren
    expect(s.order).toEqual(['t', 't', 'wren']);
  });

  it('a battle without the trait rolls exactly as before (one d20 per unit)', () => {
    const w = hero('wren', 1, 1);
    const g = gloom('g', 9, 6);
    const s = arena([w, g]);
    const a = createRng(5);
    const b = createRng(5);
    startRound(s, a);
    b.d(20);
    b.d(20);
    expect(a.d(20)).toBe(b.d(20));
    expect(s.order).toHaveLength(2);
  });

  it('gives the unit two turns in the round and marks the later one', () => {
    const w = hero('wren', 1, 1);
    const t = twin('t', 8, 5);
    const s = arena([w, t]);
    flat(s);
    const rng = scriptedRng([10, 20, 5, 30, 30, 30]);
    expect(turnsOf(s, rng, 3)).toEqual([
      { id: 't', extra: false },
      { id: 'wren', extra: false },
      { id: 't', extra: true },
    ]);
    expect(s.turn?.actions).toBe(0); // each turn has its own action budget
  });

  it('counts conditions, burns and resolve once per round, on the first turn only', () => {
    const w = hero('wren', 1, 1);
    const t = twin('t', 8, 5);
    const s = arena([w, t]);
    flat(s);
    applyCondition(t, 'burning', 3, false, 2);
    applyCondition(t, 'slowed', 2, false);
    t.conditions.forEach((c) => delete c.fresh);
    const hp = t.hp;
    const rng = scriptedRng([10, 20, 5]);
    startNextTurn(s, rng); // t, turn 1: burns
    expect(t.hp).toBe(hp - 2);
    startNextTurn(s, rng); // ends t's first turn: one tick. wren next
    expect(t.conditions.map((c) => [c.id, c.turns])).toEqual([['burning', 2], ['slowed', 1]]);
    startNextTurn(s, rng); // t's extra turn: no second burn
    expect(t.hp).toBe(hp - 2);
    expect(s.turn?.extra).toBe(true);
    const events = endTurn(s); // ends the extra turn: nothing ticks
    expect(events).toEqual([]);
    expect(t.conditions.map((c) => [c.id, c.turns])).toEqual([['burning', 2], ['slowed', 1]]);
  });

  it('a sleeping holder is skipped, and a knocked-out one loses its later slot', () => {
    const w = hero('wren', 1, 1);
    const t = twin('t', 8, 5);
    const s = arena([w, t]);
    flat(s);
    applyCondition(t, 'asleep', 3, false);
    t.conditions.forEach((c) => delete c.fresh);
    const rng = scriptedRng([10, 20, 5, 30, 30, 30]);
    const first = startNextTurn(s, rng);
    expect(first.unitId).toBe('wren'); // both of the sleeper's slots are skipped on the way
    expect(first.events.filter((e) => e.type === 'skipped' && e.unitId === 't')).toHaveLength(1);
    const s2 = arena([hero('wren', 1, 1), twin('t', 8, 5), gloom('g', 9, 6)]);
    flat(s2);
    const r2 = scriptedRng([10, 20, 1, 5]);
    startNextTurn(s2, r2); // twin's first turn
    s2.units[1].hp = 0;
    s2.units[1].knockedOut = true;
    startNextTurn(s2, r2); // wren
    const next = startNextTurn(s2, r2); // the twin's second slot is skipped: it is down
    expect(next.events.some((e) => e.type === 'skipped' && e.unitId === 't' && e.reason === 'knocked-out')).toBe(true);
  });
});
