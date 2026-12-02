import { describe, expect, it } from 'vitest';
import { planXpBar, xpMaxOf } from './xpbar';

describe('planXpBar', () => {
  it('shows a new card as it is, with nothing to animate', () => {
    expect(planXpBar(undefined, { level: 3, xp: 40 })).toEqual({ from: 40, to: 40, levelUp: false });
  });

  it('fills from the old XP to the new XP within a level', () => {
    expect(planXpBar({ level: 3, xp: 40 }, { level: 3, xp: 55 })).toEqual({ from: 40, to: 55, levelUp: false });
  });

  it('does not animate when nothing was earned', () => {
    expect(planXpBar({ level: 3, xp: 40 }, { level: 3, xp: 40 })).toEqual({ from: 40, to: 40, levelUp: false });
  });

  it('fills to full then restarts on a level-up', () => {
    expect(planXpBar({ level: 3, xp: 90 }, { level: 4, xp: 12 })).toEqual({ from: 90, to: 12, levelUp: true });
  });

  it('just shows the number when XP goes backwards (a different battle or a reload)', () => {
    expect(planXpBar({ level: 3, xp: 90 }, { level: 3, xp: 5 })).toEqual({ from: 5, to: 5, levelUp: false });
    expect(planXpBar({ level: 4, xp: 10 }, { level: 3, xp: 50 })).toEqual({ from: 50, to: 50, levelUp: false });
  });
});

describe('the party card\'s XP maximum', () => {
  const toNext = (level: number) => (level <= 1 ? 50 : 100);
  it('is the published one, else the level\'s own cost: never a guess, so a first draw at level 1 reads /50', () => {
    expect(xpMaxOf({ level: 1 }, toNext)).toBe(50);
    expect(xpMaxOf({ level: 2 }, toNext)).toBe(100);
    expect(xpMaxOf({ level: 1, xpMax: 50 }, toNext)).toBe(50);
    expect(xpMaxOf({ level: 3, xpMax: 120 }, toNext)).toBe(120);
  });
});
