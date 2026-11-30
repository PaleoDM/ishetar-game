import { getAbility, getCondition, tooWeakForXp, tuning } from '../campaign';
import type { ConditionInstance, Unit } from './types';
import type { Rng } from './rng';
import { rollDamageEffect } from './roll';

export interface SimOptions {
  /** Land effect on the defender's tile. */
  landDefense?: number;
  landResilience?: number;
  /** Conditions to put on the defender (id or id+turns). Replaces its current ones when given. */
  defenderConditions?: (string | ConditionInstance)[];
}

export interface SimResult {
  n: number;
  abilityId: string;
  rollType: 'attack' | 'save' | 'attack-then-save' | 'none';
  /** Attack abilities: percent of trials that were normal hits, crits (nat 20) or misses (incl. nat 1). hitPct includes crits. */
  hitPct: number;
  critPct: number;
  missPct: number;
  /** Save abilities: percent where the target passed / failed the save. */
  savePct: number;
  failPct: number;
  /** Percent of trials where the rider condition actually landed. */
  conditionPct: number;
  /** Mean damage over all trials (misses count as 0). */
  avgDamage: number;
  /** Mean damage over trials that did damage. */
  avgDamageWhenLanded: number;
  /** Lowest / highest damage among trials that did damage. */
  minDamage: number;
  maxDamage: number;
  /** damage -> count, ascending, including 0 for misses. */
  histogram: { damage: number; count: number; pct: number }[];
  /** Mean action XP for a hero attacker (kill bonus excluded). */
  expectedXp: number;
}

/**
 * Monte Carlo an ability against a defender using the exact same dice code as battles.
 * Neither unit is modified. For the combat tester screen.
 */
export function simulate(attacker: Unit, abilityId: string, defender: Unit, n: number, rng: Rng, opts: SimOptions = {}): SimResult {
  const ability = getAbility(abilityId);
  if (ability.verb !== 'damage' && ability.verb !== 'debuff') throw new Error(`${ability.name} does not roll damage`);
  const target: Unit = opts.defenderConditions
    ? { ...defender, conditions: opts.defenderConditions.map((c) => (typeof c === 'string' ? { id: c, turns: 2, magnitude: getCondition(c).magnitude } : { ...c })) }
    : defender;
  const land = { defense: opts.landDefense ?? 0, resilience: opts.landResilience ?? 0 };
  // Action XP only (D-207): 5 when it works, 3 when it misses or is resisted. The MP and area bonuses depend on the ability, not the roll.
  const earns = attacker.side === 'hero' && !tooWeakForXp(attacker.level, defender.level);
  const x = tuning().xp.action;

  let hit = 0;
  let crit = 0;
  let miss = 0;
  let saved = 0;
  let failed = 0;
  let cond = 0;
  let total = 0;
  let landed = 0;
  let min = Infinity;
  let max = 0;
  let xp = 0;
  const hist = new Map<number, number>();
  for (let i = 0; i < n; i++) {
    const fx = rollDamageEffect(rng, ability, attacker, target, land);
    if (fx.outcome === 'hit') hit++;
    else if (fx.outcome === 'crit') crit++;
    else if (fx.outcome === 'miss') miss++;
    else if (fx.outcome === 'saved') saved++;
    else failed++;
    if (fx.condition) cond++;
    total += fx.damage;
    if (fx.damage > 0) {
      landed++;
      min = Math.min(min, fx.damage);
      max = Math.max(max, fx.damage);
    }
    hist.set(fx.damage, (hist.get(fx.damage) ?? 0) + 1);
    if (earns) xp += fx.outcome === 'hit' || fx.outcome === 'crit' || fx.outcome === 'fail' ? x.works : x.fails;
  }
  const pct = (c: number) => (n ? (c / n) * 100 : 0);
  return {
    n,
    abilityId,
    rollType: ability.roll,
    hitPct: pct(hit + crit),
    critPct: pct(crit),
    missPct: pct(miss),
    savePct: pct(saved),
    failPct: pct(failed),
    conditionPct: pct(cond),
    avgDamage: n ? total / n : 0,
    avgDamageWhenLanded: landed ? total / landed : 0,
    minDamage: landed ? min : 0,
    maxDamage: max,
    histogram: [...hist.entries()].sort((a, b) => a[0] - b[0]).map(([damage, count]) => ({ damage, count, pct: pct(count) })),
    expectedXp: n ? xp / n : 0,
  };
}
