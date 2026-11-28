// The power-curve damage, heal and zone budgets (planning/design/power-curve.md 4, 6, 9) as functions, and the check that
// every ability in content/ishetar stays within its budget. Pure formulas plus a Monte Carlo check through the rules engine's
// own `simulate()` (src/rules/sim.ts), so the dice, the hit and save math and the conditions are the real ones.
//
//   budgetOf(ability, anchorLevel)  the expected damage, per target, the guide allows an ability of that cost, shape and riders
//   checkAbilities(env)             simulate every damaging ability of the five heroes at its anchor level, compare, report
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const T = JSON.parse(readFileSync(fileURLToPath(new URL('./fixtures/powercurve-tables.json', import.meta.url)), 'utf8'));
export const S = (L) => T.scale_2_1[L - 1];
export const m = (c) => T.costCurve_4_3[c];
export const area = (shape) => T.areaFactor_4_4[shape] ?? 1;
export const rangeTax = (range) => T.rangeTax_4_1[range] ?? 1;
const AVG_ATTACK_HIT = 0.7; // power-curve 3.2: a hero's attack on a standard monster
const AVG_SAVE_FAIL = 0.55; // 3.2: a hero spell on a standard monster

/** Impact values in Strikes (power-curve 7.1) of the conditions abilities ride on, for a standard 1 to 3 turn duration. */
export const IV = { slowed: 0.7, rooted: 0.8, held: 1.5, asleep: 0.9, exposed: 0.7, frail: 0.6, poisoned: 0.75, burning: 0.75, guarded: 0.6, blessed: 0.8 };

/** An average -> "fixed+NdS" (spell-style damage keeps most of its average in the fixed part, power-curve 4.2). */
export function toDice(avg, spell = false) {
  avg = Math.max(1, avg);
  const sides = avg >= 18 ? 8 : avg >= 6 ? 6 : 4;
  const mean = (sides + 1) / 2;
  let count = Math.max(1, Math.round((avg * (spell ? 0.35 : 0.45)) / mean));
  let fixed = Math.round(avg - count * mean);
  if (fixed < 0) { fixed = 0; count = Math.max(1, Math.round(avg / mean)); }
  return fixed ? `${fixed}+${count}d${sides}` : `${count}d${sides}`;
}

/** Attack-roll ability: average on a hit at anchor level L (4.3 table, range tax 4.1, area 4.4, friendly-fire premium 4.5). */
export const atkAvg = (L, cost, shape = 'single', range = 1, ff = 1) => 4.5 * S(L) * m(cost) * rangeTax(range) * area(shape) * ff;
/** Spell: average on a failed save (an attack's average on a hit is 1.2 times a spell's, 4.2). */
export const spellAvg = (L, cost, shape = 'single', ff = 1) => (4.5 * S(L) * m(cost) * area(shape) * ff) / T.attackOverSpell;
/** Heal: m(c) x 0.71 x the ladder base (6.1), then the area factor. */
export const healAvg = (L, cost, shape = 'single') => 4.5 * S(L) * T.ladderStrike * m(cost) * area(shape);
/** The share of an ability's budget left for damage once a rider takes its impact value (times the chance it lands). */
export function damageShare(cost, rider, roll) {
  if (!rider) return 1;
  const iv = IV[rider.id] ?? 0.7;
  const strong = ['held', 'rooted', 'asleep'].includes(rider.id);
  // attack-then-save: the rider needs the hit AND a failed save, and a passed save cancels it outright
  const land = roll === 'attack-then-save' ? AVG_ATTACK_HIT * AVG_SAVE_FAIL : roll === 'attack' ? AVG_ATTACK_HIT : strong ? AVG_SAVE_FAIL : AVG_SAVE_FAIL + (1 - AVG_SAVE_FAIL) * 0.5;
  return Math.max(0.3, 1 - (iv * land) / m(cost));
}

/** Friendly-fire premium (power-curve 4.5). */
export const ffFactor = (ab) => (ab.friendlyFire === 'all' ? (ab.shape === 'self' ? 1.3 : 1.2) : ab.shape === 'self' || ab.shape === 'diamond' ? 0.9 : 1);

/** What a gate buys (power-curve 4.6): must not have moved x1.25, must be Hidden x1.5, leaves the user Exposed x1.25; stacked up to x2. */
export function gateMult(ab) {
  let g = 1;
  if (ab.gates?.notMoved) g *= 1.25;
  if (ab.gates?.userHas?.includes('hidden')) g *= 1.5;
  if (ab.afterUse?.userGains?.some((r) => r.id === 'exposed')) g *= 1.25;
  return Math.min(2, g);
}

/** The slot-1 modifier on the cantrip ladder per hero (power-curve 4.1). */
export const SLOT1_MOD = T.slot1Modifier_4_1;
export const ladderAvg = (L) => T.ladderAvg_4_1[Math.min(10, L) - 1];

/**
 * The average damage ON A LANDED hit (an attack's hit, a spell's failed save) the guide allows an ability learned at `anchor`.
 * Slot 1 (`slot1Hero` given) follows the cantrip ladder times the hero's modifier at `anchor`; every other ability is priced on
 * the cost curve, with the range tax (attacks), the area factor, the friendly-fire premium, what its rider takes, and its gates.
 */
export function budgetAvg(ab, anchor, slot1Hero = null) {
  if (slot1Hero) return ladderAvg(anchor) * SLOT1_MOD[slot1Hero];
  // A roll-less (auto-hit) damage ability pays 15% for its reliability (a PM call: the guide prices only attacks and saves).
  const base = ab.roll === 'attack' || ab.roll === 'attack-then-save' ? atkAvg(anchor, ab.cost, ab.shape, ab.range, ffFactor(ab)) : spellAvg(anchor, ab.cost, ab.shape, ffFactor(ab)) * (ab.roll === 'none' ? 0.85 : 1);
  return base * damageShare(ab.cost, ab.condition, ab.roll) * gateMult(ab);
}
