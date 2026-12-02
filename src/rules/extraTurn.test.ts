// Building block: the `extra-turn` trait (D-083). A unit with it gets extra initiative slots, each rolled separately, so a boss
// acts more than once a round. Burns and zones count once per round; a condition turn is one full round of its turns (D-258).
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

  it('burns once per round, on the first turn only, and counts a condition turn over a full round of its turns (D-258)', () => {
    const w = hero('wren', 1, 1);
    const t = twin('t', 8, 5);
    const s = arena([w, t]);
    flat(s);
    applyCondition(t, 'burning', 3, false, 2);
    applyCondition(t, 'exposed', 2, false);
    t.conditions.forEach((c) => delete c.fresh);
    const hp = t.hp;
    const rng = scriptedRng([10, 20, 5]);
    startNextTurn(s, rng); // t, turn 1: burns
    expect(t.hp).toBe(hp - 2);
    startNextTurn(s, rng); // ends t's first turn: half a round of its turns, so nothing counts down yet. wren next
    expect(t.conditions.map((c) => [c.id, c.turns])).toEqual([['burning', 3], ['exposed', 2]]);
    startNextTurn(s, rng); // t's extra turn: no second burn
    expect(t.hp).toBe(hp - 2);
    expect(s.turn?.extra).toBe(true);
    const events = endTurn(s); // ends the extra turn: a full round of its turns, so each counts down once
    expect(events).toEqual([]);
    expect(t.conditions.map((c) => [c.id, c.turns])).toEqual([['burning', 2], ['exposed', 1]]);
  });

  it('Held 1 covers the next two turns of a two-turn unit, wherever they fall (D-258, Hold on Vessan)', () => {
    // Both of the twin's turns come after the caster's: both are skipped, and it is free in the next round.
    const s = arena([hero('wren', 1, 1), twin('t', 8, 5)]);
    flat(s);
    const rng = scriptedRng([20, 10, 5, 20, 10, 5]); // wren, t, t each round
    expect(startNextTurn(s, rng).unitId).toBe('wren');
    applyCondition(s.units[1], 'held', 1, false);
    const next = startNextTurn(s, rng);
    expect(next.events.filter((e) => e.type === 'skipped' && e.unitId === 't')).toHaveLength(2);
    expect(next.unitId).toBe('wren');
    expect(s.units[1].conditions).toEqual([]);
    expect(startNextTurn(s, rng).unitId).toBe('t');
    // The twin's turns fall either side of the caster's: its later turn this round and its first next round are skipped.
    const s2 = arena([hero('wren', 1, 1), twin('t', 8, 5)]);
    flat(s2);
    const r2 = scriptedRng([10, 20, 5, 10, 20, 5]); // t, wren, t each round
    expect(startNextTurn(s2, r2).unitId).toBe('t');
    expect(startNextTurn(s2, r2).unitId).toBe('wren');
    applyCondition(s2.units[1], 'held', 1, false);
    const a = startNextTurn(s2, r2);
    expect(a.events.filter((e) => e.type === 'skipped' && e.unitId === 't')).toHaveLength(2);
    expect(a.unitId).toBe('wren');
    expect(startNextTurn(s2, r2).unitId).toBe('t');
    expect(s2.turn?.extra).toBe(true);
  });

  it('a Held holder is skipped, and a knocked-out one loses its later slot', () => {
    const w = hero('wren', 1, 1);
    const t = twin('t', 8, 5);
    const s = arena([w, t]);
    flat(s);
    applyCondition(t, 'held', 3, false);
    t.conditions.forEach((c) => delete c.fresh);
    const rng = scriptedRng([10, 20, 5, 30, 30, 30]);
    const first = startNextTurn(s, rng);
    expect(first.unitId).toBe('wren'); // both of the held unit's slots are skipped on the way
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
