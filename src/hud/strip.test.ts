import { describe, expect, it } from 'vitest';
import type { HudTurnEntry } from './bus';
import { compactStripLayout, stripQueue } from './strip';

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

describe('the compact turn strip (note 53)', () => {
  const spec = { width: 256, margin: 4, pad: 6, chip: 18, pitch: 17, startX: 28, endRoom: 14, nameChars: 7, charW: 6 };

  it('has room for NOW and NEXT with seven-letter names and still shows part of the round after them', () => {
    const l = compactStripLayout(spec);
    expect(l.nameW).toBe(42);
    expect(l.nowX).toBe(28);
    expect(l.nextX - l.nowX).toBeGreaterThanOrEqual(spec.chip + 4 + l.nameW); // NOW's face and name end before NEXT's face begins
    expect(l.queueX - l.nextX).toBeGreaterThanOrEqual(spec.chip + 4 + l.nameW);
    expect(l.maxQueue).toBeGreaterThanOrEqual(3);
    expect(l.queueX + l.maxQueue * spec.pitch).toBeLessThanOrEqual(spec.width - spec.margin - spec.pad - spec.endRoom); // the chips stop before the "+n" mark
  });

  it('never gives a negative number of chips on a narrow row', () => {
    expect(compactStripLayout({ ...spec, width: 120 }).maxQueue).toBe(0);
  });
});
