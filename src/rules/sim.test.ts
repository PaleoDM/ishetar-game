import { describe, expect, it } from 'vitest';
import { createRng, simulate } from './index';
import { ember, gloom, hero } from './testkit';

describe('combat simulator', () => {
  const wren = hero('wren', 0, 0);
  const g = gloom('g', 1, 0);
  const N = 40000;

  it('attack odds match the d20 math: +5 vs DEF 12 is 65% normal hits + 5% crits, 30% misses', () => {
    const r = simulate(wren, 'blade', g, N, createRng(11));
    expect(r.rollType).toBe('attack');
    expect(r.hitPct).toBeCloseTo(70, 0);
    expect(r.critPct).toBeCloseTo(5, 0);
    expect(r.missPct).toBeCloseTo(30, 0);
    expect(r.missPct + r.hitPct).toBeCloseTo(100, 5);
    expect(r.minDamage).toBe(1);
    expect(r.maxDamage).toBeLessThanOrEqual(16); // crit: 8 + 1d8
    expect(r.maxDamage).toBeGreaterThan(8);
    // 0.65 * 4.5 + 0.05 * (8 + 4.5)
    expect(r.avgDamage).toBeCloseTo(0.65 * 4.5 + 0.05 * 12.5, 1);
    expect(r.histogram[0].damage).toBe(0);
    expect(r.histogram.reduce((n, h) => n + h.count, 0)).toBe(N);
    expect(r.expectedXp).toBeGreaterThan(0);
  });

  it('land Defense lowers the hit rate; Guarded too', () => {
    const open = simulate(wren, 'blade', g, N, createRng(5));
    const rubble = simulate(wren, 'blade', g, N, createRng(5), { landDefense: 2 });
    expect(open.hitPct - rubble.hitPct).toBeCloseTo(10, 0);
    const guarded = simulate(wren, 'blade', g, N, createRng(5), { defenderConditions: ['guarded'] });
    expect(guarded.hitPct).toBeCloseTo(rubble.hitPct, 5);
  });

  it('save odds: Frost Lance vs Resilience +1 against Magic 13 is passed 45% of the time', () => {
    const r = simulate(wren, 'frost-lance', g, N, createRng(7));
    expect(r.rollType).toBe('save');
    expect(r.savePct).toBeCloseTo(45, 0);
    expect(r.failPct).toBeCloseTo(55, 0);
    expect(r.conditionPct).toBeCloseTo(55, 0); // Slowed only on a failed save
    expect(r.minDamage).toBe(2); // floor(5/2)
    expect(r.maxDamage).toBe(8);
    expect(r.avgDamage).toBeCloseTo(0.55 * 6.5 + 0.45 * 3.25, 0);
  });

  it('holy-ground Resilience raises the pass rate', () => {
    const base = simulate(wren, 'frost-lance', g, N, createRng(7));
    const holy = simulate(wren, 'frost-lance', g, N, createRng(7), { landResilience: 1 });
    expect(holy.savePct - base.savePct).toBeCloseTo(5, 0);
  });

  it('is deterministic for a seed and does not mutate the units', () => {
    const a = simulate(wren, 'blade', g, 500, createRng(3));
    const b = simulate(wren, 'blade', g, 500, createRng(3));
    expect(a).toEqual(b);
    expect(g.hp).toBe(14);
    expect(g.conditions).toHaveLength(0);
  });

  it('works for monsters attacking heroes and reports no XP for them', () => {
    const e = ember('e', 5, 5);
    const r = simulate(e, 'cinder-spit', wren, 2000, createRng(2));
    expect(r.expectedXp).toBe(0);
    expect(r.conditionPct).toBeGreaterThan(0);
    expect(() => simulate(wren, 'guard', g, 10, createRng(1))).toThrow();
  });
});
