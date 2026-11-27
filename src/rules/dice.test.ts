import { describe, expect, it } from 'vitest';
import { avgDice, constantRng, createRng, dice, diceDistribution, formatDice, maxDice, minDice, probAtLeast, rollDice, scriptedRng } from './index';

describe('dice', () => {
  it('parses string forms', () => {
    expect(dice('1d8')).toEqual({ fixed: 0, count: 1, sides: 8 });
    expect(dice('4+1d4')).toEqual({ fixed: 4, count: 1, sides: 4 });
    expect(dice('2d6+3')).toEqual({ fixed: 3, count: 2, sides: 6 });
    expect(dice('10')).toEqual({ fixed: 10, count: 0, sides: 0 });
    expect(dice({ fixed: 1, count: 2, sides: 3 })).toEqual({ fixed: 1, count: 2, sides: 3 });
    expect(() => dice('banana')).toThrow();
  });
  it('computes bounds and formats', () => {
    const d = dice('4+1d4');
    expect([minDice(d), maxDice(d), avgDice(d)]).toEqual([5, 8, 6.5]);
    expect(formatDice(d)).toBe('4+1d4');
    expect(formatDice(dice('1d8'))).toBe('1d8');
  });
  it('distribution sums to 1 and probAtLeast agrees', () => {
    const { probs } = diceDistribution(dice('2d6'));
    expect(probs.reduce((a, b) => a + b, 0)).toBeCloseTo(1);
    expect(probAtLeast(dice('2d6'), 7)).toBeCloseTo(21 / 36);
    expect(probAtLeast(dice('1d4'), 5)).toBe(0);
  });
});

describe('rng', () => {
  it('is deterministic per seed and differs across seeds', () => {
    const a = createRng(42);
    const b = createRng(42);
    const seqA = Array.from({ length: 10 }, () => a.d(20));
    expect(seqA).toEqual(Array.from({ length: 10 }, () => b.d(20)));
    const c = createRng('other');
    expect(Array.from({ length: 10 }, () => c.d(20))).not.toEqual(seqA);
  });
  it('d() stays in range', () => {
    const r = createRng(1);
    for (let i = 0; i < 2000; i++) {
      const v = r.d(6);
      expect(v).toBeGreaterThanOrEqual(1);
      expect(v).toBeLessThanOrEqual(6);
    }
  });
  it('scripted rng returns queued rolls then falls back, and rejects illegal faces', () => {
    const r = scriptedRng([20, 3]);
    expect(r.d(20)).toBe(20);
    expect(r.d(8)).toBe(3);
    expect(r.remaining()).toBe(0);
    expect(r.d(6)).toBeGreaterThanOrEqual(1);
    expect(() => scriptedRng([9]).d(8)).toThrow();
  });
  it('rollDice sums faces plus fixed', () => {
    const r = rollDice(dice('4+1d4'), constantRng(3));
    expect(r.total).toBe(7);
    expect(r.rolls).toEqual([3]);
  });
});
