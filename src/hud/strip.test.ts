import { describe, expect, it } from 'vitest';
import type { HudTurnEntry } from './bus';
import { stripQueue } from './strip';

const e = (id: string, o: Partial<HudTurnEntry> = {}): HudTurnEntry => ({ id, name: id, portraitKey: '', side: 'hero', knockedOut: false, active: false, done: false, ...o });

describe('the turn strip', () => {
  it('reads now, next and the rest of the round, without the units that have acted or are down', () => {
    const q = stripQueue([e('a', { done: true }), e('b', { active: true }), e('c', { knockedOut: true }), e('d'), e('e'), e('f')]);
    expect(q.now?.id).toBe('b');
    expect(q.next?.id).toBe('d');
    expect(q.rest.map((x) => x.id)).toEqual(['e', 'f']);
  });

  it('has no "now" before the round\'s first turn, and keeps a unit\'s later slot', () => {
    const q = stripQueue([e('a'), e('boss'), e('b'), e('boss', { extra: true })]);
    expect(q.now).toBeUndefined();
    expect(q.next?.id).toBe('a');
    expect(q.rest.map((x) => `${x.id}${x.extra ? '2' : ''}`)).toEqual(['boss', 'b', 'boss2']);
  });
});
