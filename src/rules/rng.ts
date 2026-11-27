/**
 * Seedable RNG. Everything random in the rules goes through an `Rng`, so battles are
 * reproducible and tests can inject exact rolls with `scriptedRng`.
 */
export interface Rng {
  /** Uniform float in [0, 1). Used by AI choice and drops. */
  float(): number;
  /** Roll one die: integer in [1, sides]. All game dice (d20, damage dice) use this. */
  d(sides: number): number;
  /** Integer in [min, max] inclusive. */
  int(min: number, max: number): number;
  pick<T>(items: readonly T[]): T;
}

function hashSeed(seed: number | string): number {
  if (typeof seed === 'number') return seed >>> 0;
  let h = 1779033703 ^ seed.length;
  for (let i = 0; i < seed.length; i++) {
    h = Math.imul(h ^ seed.charCodeAt(i), 3432918353);
    h = (h << 13) | (h >>> 19);
  }
  return h >>> 0;
}

function fromFloat(float: () => number): Rng {
  const rng: Rng = {
    float,
    d: (sides) => Math.floor(float() * sides) + 1,
    int: (min, max) => min + Math.floor(float() * (max - min + 1)),
    pick: (items) => items[Math.floor(float() * items.length)],
  };
  return rng;
}

/** Deterministic mulberry32 generator. Same seed, same sequence. */
export function createRng(seed: number | string = 1): Rng {
  let a = hashSeed(seed);
  return fromFloat(() => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  });
}

export interface ScriptedRng extends Rng {
  /** How many scripted rolls are still queued. */
  remaining(): number;
  /** Queue more rolls. */
  push(...rolls: number[]): void;
}

/**
 * Test RNG: `d(sides)` returns the queued rolls in order (throws if a queued value is not a
 * legal roll for that die, which catches tests whose roll order is wrong). When the queue
 * is empty it falls back to a seeded generator. `float()`, `int()` and `pick()` always use
 * the fallback so AI/drop randomness never eats scripted dice.
 *
 * Draw order inside resolveAction, per target: the d20 (attack or save) FIRST, then the
 * damage dice. A crit draws one set of damage dice: the re-roll (the maxed set is automatic). Initiative draws one
 * d20 per living unit in `state.units` order.
 */
export function scriptedRng(rolls: number[], fallbackSeed: number | string = 7): ScriptedRng {
  const queue = [...rolls];
  const fallback = createRng(fallbackSeed);
  return {
    float: () => fallback.float(),
    int: (min, max) => fallback.int(min, max),
    pick: (items) => fallback.pick(items),
    d(sides) {
      if (queue.length === 0) return fallback.d(sides);
      const v = queue.shift() as number;
      if (!Number.isInteger(v) || v < 1 || v > sides) throw new Error(`scripted roll ${v} is not valid for a d${sides}`);
      return v;
    },
    remaining: () => queue.length,
    push: (...more) => void queue.push(...more),
  };
}

/** RNG whose every die shows `value` (clamped to the die). Handy for "always roll max/min". */
export function constantRng(value: number): Rng {
  return {
    float: () => 0.5,
    d: (sides) => Math.min(Math.max(1, value), sides),
    int: (min) => min,
    pick: (items) => items[0],
  };
}
