import { type DiceSpec, parseDice } from '../campaign';
import type { Rng } from './rng';

export type { DiceSpec };
export type DiceInput = DiceSpec | string;

/** Parse "1d8", "4+1d4", "2d6+3", "10" or pass a DiceSpec through. The parser lives with the content types. */
export const dice = (input: DiceInput): DiceSpec => parseDice(input);

export const maxDice = (d: DiceSpec) => d.fixed + d.count * d.sides;
export const minDice = (d: DiceSpec) => d.fixed + d.count;
export const avgDice = (d: DiceSpec) => d.fixed + (d.count * (d.sides + 1)) / 2;

export function formatDice(d: DiceSpec): string {
  const die = d.count > 0 ? `${d.count}d${d.sides}` : '';
  if (!die) return String(d.fixed);
  return d.fixed ? `${d.fixed}${d.fixed > 0 ? '+' : ''}${die}` : die;
}

export interface DiceRoll {
  total: number;
  /** Individual die faces. */
  rolls: number[];
  fixed: number;
}

export function rollDice(d: DiceSpec, rng: Rng): DiceRoll {
  const rolls: number[] = [];
  for (let i = 0; i < d.count; i++) rolls.push(rng.d(d.sides));
  return { total: d.fixed + rolls.reduce((a, b) => a + b, 0), rolls, fixed: d.fixed };
}

/** Probability distribution of the total: index i is P(total === min + i). */
export function diceDistribution(d: DiceSpec): { min: number; probs: number[] } {
  let probs = [1];
  for (let i = 0; i < d.count; i++) {
    const next = new Array(probs.length + d.sides - 1).fill(0) as number[];
    probs.forEach((p, j) => {
      for (let f = 0; f < d.sides; f++) next[j + f] += p / d.sides;
    });
    probs = next;
  }
  return { min: d.fixed + d.count, probs };
}

const atLeastCache = new Map<string, number>();
/** P(total >= n). Cached; used heavily by the AI. */
export function probAtLeast(d: DiceSpec, n: number): number {
  const key = `${d.fixed}:${d.count}:${d.sides}:${n}`;
  const hit = atLeastCache.get(key);
  if (hit !== undefined) return hit;
  const { min, probs } = diceDistribution(d);
  let p = 0;
  probs.forEach((pr, i) => {
    if (min + i >= n) p += pr;
  });
  atLeastCache.set(key, p);
  return p;
}
