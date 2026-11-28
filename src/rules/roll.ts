import { type AbilityDef, getCondition } from '../campaign';
import { type DiceSpec, rollDice } from './dice';
import type { Rng } from './rng';
import type { RollDetail, Unit } from './types';
import { type PlannedCondition, abilityDamage, effectiveStat, hasTrait, planCondition, riderMagnitude, statShift } from './units';

export interface Land {
  defense: number;
  resilience: number;
}

/**
 * Attack odds for d20 + bonus vs a target number. Nat 1 always misses, nat 20 always hits as
 * a crit, otherwise total >= target hits. All fractions of 1.
 */
export function attackOdds(attackBonus: number, targetNumber: number): { normal: number; crit: number; miss: number; hit: number } {
  const needed = Math.max(2, targetNumber - attackBonus);
  const normalFaces = Math.max(0, 19 - needed + 1);
  const normal = normalFaces / 20;
  const crit = 1 / 20;
  return { normal, crit, hit: normal + crit, miss: 1 - normal - crit };
}

/** P(target passes): d20 + resilience mod >= caster Magic. No auto-pass or auto-fail faces. */
export function saveOdds(resilienceMod: number, casterMagic: number): number {
  return Math.min(1, Math.max(0, (21 - (casterMagic - resilienceMod)) / 20));
}

const signed = (n: number) => (n >= 0 ? `+${n}` : `${n}`);

/**
 * Attack roll: the attacker's d20 + Attack (with condition shifts) vs the target's Defense + land +
 * condition shifts. Nat 1 always misses; a natural 20, or a natural roll at or above the attacker's
 * `crit-range` trait, always hits as a crit.
 */
export function rollAttack(rng: Rng, attacker: Unit, target: Unit, land: Land): RollDetail {
  const natural = rng.d(20);
  const base = target.defense;
  const cond = statShift(target, 'defense');
  const targetNumber = base + land.defense + cond;
  const attack = effectiveStat(attacker, 'attack');
  const total = natural + attack;
  const critMin = Math.min(20, hasTrait(attacker, 'crit-range')?.min ?? 20);
  const autoMiss = natural === 1;
  const crit = !autoMiss && natural >= critMin;
  const success = !autoMiss && (crit || total >= targetNumber);
  const bonuses = [land.defense ? `${signed(land.defense)} land` : '', cond ? `${signed(cond)} cond` : ''].filter(Boolean);
  let text = `d20 ${natural} ${signed(attack)} = ${total} vs DEF ${targetNumber}`;
  if (bonuses.length) text += ` (${base} ${bonuses.join(' ')})`;
  if (autoMiss) text += ' NAT 1 miss';
  else if (crit) text += natural === 20 ? ' NAT 20 CRIT' : ` NAT ${natural} CRIT`;
  return { kind: 'attack', natural, modifier: attack, total, targetNumber, targetLabel: 'DEF', breakdown: { base, land: land.defense, conditions: cond }, success, crit, autoMiss, text };
}

/** Save: the TARGET rolls d20 + Resilience + land + condition shifts vs the caster's Magic (with its shifts). */
export function rollSave(rng: Rng, caster: Unit, target: Unit, land: Land): RollDetail {
  return rollSaveAgainst(rng, effectiveStat(caster, 'magic'), target, land);
}

/** Save against a fixed Magic number (a terrain zone remembers its caster's Magic). */
export function rollSaveAgainst(rng: Rng, magic: number, target: Unit, land: Land): RollDetail {
  const natural = rng.d(20);
  const cond = statShift(target, 'resilience');
  const modifier = target.resilience + land.resilience + cond;
  const total = natural + modifier;
  const targetNumber = magic;
  const success = total >= targetNumber;
  let text = `SAVE d20 ${natural} ${signed(modifier)} = ${total} vs MAG ${targetNumber}`;
  const parts = [land.resilience ? `${signed(land.resilience)} land` : '', cond ? `${signed(cond)} cond` : ''].filter(Boolean);
  if (parts.length) text += ` (RES ${signed(target.resilience)} ${parts.join(' ')})`;
  return { kind: 'save', natural, modifier, total, targetNumber, targetLabel: 'MAG', breakdown: { base: target.resilience, land: land.resilience, conditions: cond }, success, crit: false, autoMiss: false, text };
}

/** Damage dice. A crit counts the dice as their maximum PLUS rolls them again (fixed part once). */
export function rollDamage(rng: Rng, spec: DiceSpec, crit: boolean): { amount: number; rolls: number[] } {
  if (!crit) {
    const r = rollDice(spec, rng);
    return { amount: Math.max(1, r.total), rolls: r.rolls };
  }
  const again = rollDice({ fixed: 0, count: spec.count, sides: spec.sides }, rng);
  return { amount: Math.max(1, spec.fixed + spec.count * spec.sides + again.total), rolls: again.rolls };
}

export const halfDamage = (full: number) => Math.max(1, Math.floor(full / 2));

/** Turns of a rider after a PASSED save: strong conditions are cancelled, weak ones shortened. */
export function riderTurnsOnSave(rider: { id: string; turns: number; savedTurns?: number }): number {
  if (rider.savedTurns !== undefined) return rider.savedTurns;
  if (getCondition(rider.id).strength === 'strong') return 0;
  return Math.max(1, Math.floor(rider.turns / 2));
}

/** Extra dice a held condition adds to a damaging ability (Hidden's sneak attack). A crit maxes them and rolls them again. */
export interface BonusRoll {
  conditionId: string;
  dice: DiceSpec;
  amount: number;
  rolls: number[];
}

export interface EffectRoll {
  outcome: 'hit' | 'crit' | 'miss' | 'fail' | 'saved';
  roll: RollDetail | null;
  /** attack-then-save: the target's save, rolled only when the attack hit (after the damage dice), else null. */
  saveRoll: RollDetail | null;
  /** Total damage dealt to the target, bonus dice included. */
  damage: number;
  /** The ability's own dice faces. */
  diceRolls: number[];
  /** Bonus dice from the actor's conditions, in the order they were rolled (after the ability's dice). */
  bonus: BonusRoll[];
  /** The condition that lands (after immunity and the boss rules), or null. */
  condition: PlannedCondition | null;
  /** The rider that did not land, and why. */
  conditionCancelled: string | null;
  cancelReason: 'immune' | 'resolve' | null;
}

function rollBonus(rng: Rng, actor: Unit, crit: boolean): BonusRoll[] {
  const out: BonusRoll[] = [];
  for (const c of actor.conditions) {
    const dice = getCondition(c.id).bonusDamage;
    if (!dice) continue;
    if (crit) {
      const again = rollDice({ fixed: 0, count: dice.count, sides: dice.sides }, rng);
      out.push({ conditionId: c.id, dice, amount: dice.fixed + dice.count * dice.sides + again.total, rolls: again.rolls });
    } else {
      const r = rollDice(dice, rng);
      out.push({ conditionId: c.id, dice, amount: r.total, rolls: r.rolls });
    }
  }
  return out;
}

/**
 * The pure dice math of one damaging ability against one target (no state change). Shared by
 * resolveAction and the combat simulator. Draw order: the d20 first, then the ability's damage dice,
 * then bonus dice from the actor's conditions (only for the 'damage' verb).
 */
export function rollDamageEffect(rng: Rng, ability: AbilityDef, actor: Unit, target: Unit, land: Land): EffectRoll {
  const spec = ability.damage ? abilityDamage(ability, actor.level) : null;
  const dmgRoll = (crit: boolean) => (spec ? rollDamage(rng, spec, crit) : { amount: 0, rolls: [] as number[] });
  const bonusRoll = (crit: boolean) => (spec && ability.verb === 'damage' ? rollBonus(rng, actor, crit) : []);
  const rider = ability.condition;
  let outcome: EffectRoll['outcome'];
  let roll: RollDetail | null = null;
  let saveRoll: RollDetail | null = null;
  let damage = 0;
  let diceRolls: number[] = [];
  let bonus: BonusRoll[] = [];
  let turns = 0;

  if (ability.roll === 'attack' || ability.roll === 'attack-then-save') {
    roll = rollAttack(rng, actor, target, land);
    if (roll.success) {
      const d = dmgRoll(roll.crit);
      bonus = bonusRoll(roll.crit);
      damage = d.amount + bonus.reduce((n, b) => n + b.amount, 0);
      diceRolls = d.rolls;
      outcome = roll.crit ? 'crit' : 'hit';
      turns = rider?.turns ?? 0;
      if (ability.roll === 'attack-then-save') {
        // Two stages (Stunning Strike): the blow landed in full; the rider lands only if the target also fails its save.
        // A passed save cancels it outright unless the rider names `savedTurns`. A miss never reaches the save.
        saveRoll = rollSave(rng, actor, target, land);
        if (saveRoll.success) turns = rider?.savedTurns ?? 0;
      }
    } else outcome = 'miss';
  } else if (ability.roll === 'save') {
    roll = rollSave(rng, actor, target, land);
    const d = dmgRoll(false);
    bonus = bonusRoll(false);
    const full = d.amount + bonus.reduce((n, b) => n + b.amount, 0);
    diceRolls = d.rolls;
    if (roll.success) {
      damage = spec ? halfDamage(full) : 0;
      outcome = 'saved';
      turns = rider ? riderTurnsOnSave(rider) : 0;
    } else {
      damage = full;
      outcome = 'fail';
      turns = rider?.turns ?? 0;
    }
  } else {
    const d = dmgRoll(false);
    bonus = bonusRoll(false);
    damage = d.amount + bonus.reduce((n, b) => n + b.amount, 0);
    diceRolls = d.rolls;
    outcome = 'hit';
    turns = rider?.turns ?? 0;
  }

  let condition: PlannedCondition | null = null;
  let conditionCancelled: string | null = null;
  let cancelReason: EffectRoll['cancelReason'] = null;
  if (rider) {
    const plan = planCondition(target, rider.id, turns, riderMagnitude(rider, actor.level));
    condition = plan.landed;
    conditionCancelled = plan.cancelled;
    cancelReason = plan.reason;
  }
  return { outcome, roll, saveRoll, damage, diceRolls, bonus, condition, conditionCancelled, cancelReason };
}
