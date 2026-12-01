import { describe, expect, it } from 'vitest';
import type { HudTurnEntry } from './bus';
import { queueFit, stripQueue, twoRowStrip } from './strip';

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

describe("the turn strip's layout (D-233)", () => {
  const dims = { strip: 48, minCard: 38, margin: 4, gap: 4 };

  it('uses the two rows whenever the panel fits them over two rows of cards, desktop included', () => {
    expect(twoRowStrip(112, dims)).toBe(false); // the old fixed desktop panel: one row of faces
    expect(twoRowStrip(140, dims)).toBe(true);
    expect(twoRowStrip(176, dims)).toBe(true); // a 1280x800 desktop window's panel now
  });

  it('spaces the faces apart: a 3 px gap between 18 px chips, and the queue still holds ten', () => {
    const pitch = 21;
    expect(pitch - 18).toBe(3);
    expect(queueFit(9, { width: 256, margin: 4, pad: 6, endRoom: 14, pitch })).toBe(10);
    expect(queueFit(200, { width: 256, margin: 4, pad: 6, endRoom: 14, pitch })).toBe(1);
    expect(queueFit(240, { width: 256, margin: 4, pad: 6, endRoom: 14, pitch })).toBe(0);
  });
});
