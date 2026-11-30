import { type AbilityDef, type ConditionRider, UNTIL_BROKEN, getCondition } from '../campaign';
import { type DiceSpec, rollDice } from './dice';
import type { Rng } from './rng';
import type { RollDetail, Unit } from './types';
import { type PlannedCondition, abilityDamage, effectiveStat, hasCondition, hasTrait, planCondition, riderMagnitude, statShift } from './units';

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
export function rollAttack(rng: Rng, attacker: Unit, target: Unit, land: Land, attackBonus = 0): RollDetail {
  const natural = rng.d(20);
  const base = target.defense;
  const cond = statShift(target, 'defense');
  const targetNumber = base + land.defense + cond;
  const attack = effectiveStat(attacker, 'attack') + attackBonus;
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
export function rollSave(rng: Rng, caster: Unit, target: Unit, land: Land, saveBonus = 0): RollDetail {
  return rollSaveAgainst(rng, effectiveStat(caster, 'magic'), target, land, saveBonus);
}

/** Save against a fixed Magic number (a terrain zone remembers its caster's Magic). `saveBonus` is a gear bonus to the target's Resilience (Wardstone). */
export function rollSaveAgainst(rng: Rng, magic: number, target: Unit, land: Land, saveBonus = 0): RollDetail {
  const natural = rng.d(20);
  const cond = statShift(target, 'resilience');
  const modifier = target.resilience + land.resilience + cond + saveBonus;
  const total = natural + modifier;
  const targetNumber = magic;
  const success = total >= targetNumber;
  let text = `SAVE d20 ${natural} ${signed(modifier)} = ${total} vs MAG ${targetNumber}`;
  const parts = [land.resilience ? `${signed(land.resilience)} land` : '', cond ? `${signed(cond)} cond` : '', saveBonus ? `${signed(saveBonus)} gear` : ''].filter(Boolean);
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

/** A duration or magnitude that was rolled, for the readout ("Hold 1d4 = 3"). */
export interface TimingRoll {
  dice: DiceSpec;
  rolls: number[];
  total: number;
}

export interface RiderTurns {
  turns: number;
  /** Set when the duration came from dice (the full duration, before any halving on a passed save). */
  roll: TimingRoll | null;
}

/**
 * How many turns a rider lands for. Fixed riders just read `turns`; a rider with dice rolls them (a rider that lasts until
 * broken never counts down). A passed save uses the rider's fixed `savedTurns` when it has one (the original's Hold: 1d4 on a
 * failed save, 1 on a pass), without rolling anything; otherwise a strong condition is cancelled (`cancelWhenSaved` says an
 * attack-then-save cancels even a weak one) and a weak one is halved, minimum 1.
 */
export function rollRiderTurns(rng: Rng, rider: ConditionRider, passed: boolean, cancelWhenSaved = false): RiderTurns {
  if (passed && rider.savedTurns !== undefined) return { turns: rider.savedTurns, roll: null };
  if (passed && (cancelWhenSaved || (!rider.untilBroken && getCondition(rider.id).strength === 'strong'))) return { turns: 0, roll: null };
  let turns = rider.untilBroken ? UNTIL_BROKEN : rider.turns;
  let roll: TimingRoll | null = null;
  if (rider.turnsDice && !rider.untilBroken) {
    const r = rollDice(rider.turnsDice, rng);
    roll = { dice: rider.turnsDice, rolls: r.rolls, total: r.total };
    turns = Math.max(1, r.total);
  }
  if (passed && !rider.untilBroken) turns = Math.max(1, Math.floor(turns / 2));
  return { turns, roll };
}

/** The magnitude a rider lands with: dice are rolled once, here, and kept for the condition's whole life (Poison's 1d4 a turn). */
export function rollRiderMagnitude(rng: Rng, rider: ConditionRider, sourceLevel: number): { magnitude: number; roll: TimingRoll | null } {
  if (!rider.magnitudeDice) return { magnitude: riderMagnitude(rider, sourceLevel), roll: null };
  const r = rollDice(rider.magnitudeDice, rng);
  return { magnitude: Math.max(1, r.total), roll: { dice: rider.magnitudeDice, rolls: r.rolls, total: r.total } };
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
  /** Total damage dealt to the target, bonus dice and the damage rune included. */
  damage: number;
  /** The flat part of it that came from a damage rune (already in `damage`). */
  flat: number;
  /** The ability's own dice faces. */
  diceRolls: number[];
  /** Bonus dice from the actor's conditions, in the order they were rolled (after the ability's dice). */
  bonus: BonusRoll[];
  /** The condition that lands (after immunity and the boss rules), or null. */
  condition: PlannedCondition | null;
  /** The rider that did not land, and why. */
  conditionCancelled: string | null;
  cancelReason: 'immune' | 'resolve' | null;
  /** The rider's duration and magnitude, when they were rolled from dice (for the readout). */
  durationRoll: TimingRoll | null;
  magnitudeRoll: TimingRoll | null;
}

function rollBonus(rng: Rng, actor: Unit, crit: boolean, ability: AbilityDef): BonusRoll[] {
  const out: BonusRoll[] = [];
  const add = (conditionId: string, dice: DiceSpec) => {
    if (crit) {
      const again = rollDice({ fixed: 0, count: dice.count, sides: dice.sides }, rng);
      out.push({ conditionId, dice, amount: dice.fixed + dice.count * dice.sides + again.total, rolls: again.rolls });
    } else {
      const r = rollDice(dice, rng);
      out.push({ conditionId, dice, amount: r.total, rolls: r.rolls });
    }
  };
  for (const c of actor.conditions) {
    const dice = getCondition(c.id).bonusDamage;
    if (dice) add(c.id, dice);
  }
  // Dice the ability itself adds while its user holds a condition (Psychic Dagger: +1d10 while Hidden).
  for (const b of ability.bonusDamage ?? []) if (hasCondition(actor, b.userHas)) add(b.userHas, b.damage);
  return out;
}

/**
 * The pure dice math of one damaging ability against one target (no state change). Shared by
 * resolveAction and the combat simulator. Draw order: the d20 first, then the ability's damage dice,
 * then bonus dice from the actor's conditions (only for the 'damage' verb).
 */
/** Gear bonuses for one roll: Ambusher's Ring on the attack, Wardstone on the target's save. */
export interface RollMods {
  attackBonus?: number;
  saveBonus?: number;
}

export function rollDamageEffect(rng: Rng, ability: AbilityDef, actor: Unit, target: Unit, land: Land, mods: RollMods = {}): EffectRoll {
  const spec = ability.damage ? abilityDamage(ability, actor.level) : null;
  const flat = spec ? actor.damageBonus ?? 0 : 0;
  const dmgRoll = (crit: boolean) => (spec ? rollDamage(rng, spec, crit) : { amount: 0, rolls: [] as number[] });
  const bonusRoll = (crit: boolean) => (spec && ability.verb === 'damage' ? rollBonus(rng, actor, crit, ability) : []);
  const rider = ability.condition;
  let outcome: EffectRoll['outcome'];
  let roll: RollDetail | null = null;
  let saveRoll: RollDetail | null = null;
  let damage = 0;
  let diceRolls: number[] = [];
  let bonus: BonusRoll[] = [];
  // Whether the rider can land at all, whether the target passed a save against it, and whether a pass cancels it outright.
  let landing = false;
  let passed = false;
  let cancelWhenSaved = false;

  if (ability.roll === 'attack' || ability.roll === 'attack-then-save') {
    roll = rollAttack(rng, actor, target, land, mods.attackBonus ?? 0);
    if (roll.success) {
      const d = dmgRoll(roll.crit);
      bonus = bonusRoll(roll.crit);
      damage = d.amount + bonus.reduce((n, b) => n + b.amount, 0) + flat;
      diceRolls = d.rolls;
      outcome = roll.crit ? 'crit' : 'hit';
      landing = true;
      if (ability.roll === 'attack-then-save') {
        // Two stages (Stunning Strike): the blow landed in full; the rider lands only if the target also fails its save.
        // A passed save cancels it outright unless the rider names `savedTurns`. A miss never reaches the save.
        saveRoll = rollSave(rng, actor, target, land, mods.saveBonus ?? 0);
        passed = saveRoll.success;
        cancelWhenSaved = true;
      }
    } else outcome = 'miss';
  } else if (ability.roll === 'save') {
    roll = rollSave(rng, actor, target, land, mods.saveBonus ?? 0);
    const d = dmgRoll(false);
    bonus = bonusRoll(false);
    const full = d.amount + bonus.reduce((n, b) => n + b.amount, 0) + flat;
    diceRolls = d.rolls;
    landing = true;
    passed = roll.success;
    if (passed) {
      damage = spec ? halfDamage(full) : 0;
      outcome = 'saved';
    } else {
      damage = full;
      outcome = 'fail';
    }
  } else {
    const d = dmgRoll(false);
    bonus = bonusRoll(false);
    damage = d.amount + bonus.reduce((n, b) => n + b.amount, 0) + flat;
    diceRolls = d.rolls;
    outcome = 'hit';
    landing = true;
  }

  let condition: PlannedCondition | null = null;
  let conditionCancelled: string | null = null;
  let cancelReason: EffectRoll['cancelReason'] = null;
  let durationRoll: TimingRoll | null = null;
  let magnitudeRoll: TimingRoll | null = null;
  if (rider) {
    // Durations and magnitudes written as dice are rolled here, after everything else (so a rider with fixed numbers draws nothing).
    const rt = landing ? rollRiderTurns(rng, rider, passed, cancelWhenSaved) : { turns: 0, roll: null };
    const rm = rt.turns > 0 ? rollRiderMagnitude(rng, rider, actor.level) : { magnitude: riderMagnitude(rider, actor.level), roll: null };
    durationRoll = rt.roll;
    magnitudeRoll = rm.roll;
    const plan = planCondition(target, rider.id, rt.turns, rm.magnitude);
    condition = plan.landed;
    conditionCancelled = plan.cancelled;
    cancelReason = plan.reason;
  }
  return { outcome, roll, saveRoll, damage, flat, diceRolls, bonus, condition, conditionCancelled, cancelReason, durationRoll, magnitudeRoll };
}
