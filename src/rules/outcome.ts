import { getCondition, getMonster } from '../campaign';
import type { TargetResult, Unit } from './types';
import { endConditionsOnDamage } from './units';

/** A target record with nothing done to it yet. */
export function blankTarget(u: Unit, actor: Unit): TargetResult {
  return {
    unitId: u.id,
    name: u.name,
    x: u.x,
    y: u.y,
    outcome: 'none',
    roll: null,
    damage: 0,
    diceRolls: [],
    healed: 0,
    manaRestored: 0,
    hpBefore: u.hp,
    hpAfter: u.hp,
    manaBefore: u.mana,
    manaAfter: u.mana,
    conditionsApplied: [],
    conditionsCancelled: [],
    conditionsEnded: [],
    conditionsRemoved: [],
    knockedOut: false,
    revived: false,
    friendlyFire: u.side === actor.side && u.id !== actor.id,
    lines: [],
  };
}

/** A unit at 0 HP: down, stripped of conditions, and gone from the field if its monster flees at zero. */
export function koUnit(u: Unit): void {
  u.hp = 0;
  u.knockedOut = true;
  u.conditions = [];
  if (u.kind === 'monster' && getMonster(u.defId).fleesAtZero) u.fled = true;
}

/** Take HP off a unit, handling knock-out and conditions that end on damage. */
export function applyDamage(u: Unit, amount: number, t: TargetResult, newlyDown: Unit[]): void {
  u.hp = Math.max(0, u.hp - amount);
  t.hpAfter = u.hp;
  if (u.hp === 0 && !u.knockedOut) {
    koUnit(u);
    t.knockedOut = true;
    newlyDown.push(u);
  } else if (!u.knockedOut) t.conditionsEnded.push(...endConditionsOnDamage(u));
}

export function condName(id: string): string {
  return getCondition(id).name;
}
