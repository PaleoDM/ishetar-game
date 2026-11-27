import { type MonsterDef, enemyXpValue, getMonster, killBonusMultiplier, levelGapMultiplier, tuning } from '../campaign';
import { livingUnits } from './grid';
import type { BattleState, LevelUpInfo, Unit, XpAward } from './types';
import { grantXp } from './units';
import type { EffectRoll } from './roll';

export { levelGapMultiplier };

/** Base XP for a damaging action's outcome against one target (before multipliers). */
export function damageActionXp(outcome: EffectRoll['outcome'], conditionLanded: boolean): number {
  const ACTION_XP = tuning().xp.action;
  let xp: number;
  switch (outcome) {
    case 'crit':
      xp = ACTION_XP.attackCrit;
      break;
    case 'hit':
      xp = ACTION_XP.attackHit;
      break;
    case 'miss':
      xp = ACTION_XP.attackMiss;
      break;
    case 'fail':
      xp = ACTION_XP.saveFailed;
      break;
    case 'saved':
      xp = ACTION_XP.savePassed;
      break;
  }
  return xp + (conditionLanded ? ACTION_XP.conditionLanded : 0);
}
export const healActionXp = (restored: number) => {
  const a = tuning().xp.action;
  return restored > 0 ? Math.min(a.healCap, a.healBase + restored) : 0;
};
export const restoreActionXp = (restored: number) => {
  const a = tuning().xp.action;
  return restored > 0 ? Math.min(a.restoreCap, a.restoreBase + restored) : 0;
};

/** The monster definition behind an enemy unit, or null for a unit that is not a monster. */
const monsterDefOf = (u: Unit): MonsterDef | null => (u.kind === 'monster' ? getMonster(u.defId) : null);

/** The yardstick enemy for heals, buffs, cleanses and zones (no single enemy to compare to): the highest-level one still up. */
export function referenceEnemy(s: BattleState): Unit | null {
  const alive = livingUnits(s, 'enemy');
  const pool = alive.length ? alive : s.units.filter((u) => u.side === 'enemy');
  let best: Unit | null = null;
  for (const u of pool) if (!best || u.level > best.level) best = u;
  return best;
}

/** Level of the reference enemy (1 when there is none). */
export const referenceEnemyLevel = (s: BattleState): number => referenceEnemy(s)?.level ?? 1;

/**
 * Everything that scales XP earned from one enemy (power-curve 12.2): the level-gap multiplier for
 * the hero against it, times X(L), the XP value of an enemy of its level (or its own `xpValue`).
 */
export function enemyXpFactor(hero: Pick<Unit, 'level'>, enemy: Unit): number {
  return levelGapMultiplier(hero.level, enemy.level) * enemyXpValue(monsterDefOf(enemy), enemy.level);
}

/** The same factor for support actions, measured against the reference enemy. */
export function supportXpFactor(s: BattleState, actor: Pick<Unit, 'level'>): number {
  const ref = referenceEnemy(s);
  return ref ? enemyXpFactor(actor, ref) : levelGapMultiplier(actor.level, 1) * enemyXpValue(null, 1);
}

export function recordContribution(s: BattleState, enemy: Unit, hero: Unit): void {
  if (enemy.side === hero.side) return;
  const list = (s.contributors[enemy.id] ??= []);
  if (!list.includes(hero.id)) list.push(hero.id);
}

/**
 * Kill bonus (D-051): split evenly among contributors (damaged it or put an effect on it),
 * killer included, plus anyone who buffed/healed one of those contributors THIS round.
 * Each share is scaled by that hero's level against the enemy's.
 */
export function killXp(s: BattleState, enemy: Unit): XpAward[] {
  const direct = s.contributors[enemy.id] ?? [];
  const set = new Set(direct);
  for (const a of s.assists) if (a.round === s.round && direct.includes(a.allyId)) set.add(a.helperId);
  const ids = [...set].filter((id) => s.units.some((u) => u.id === id && u.side === 'hero'));
  const awards: XpAward[] = [];
  const def = monsterDefOf(enemy);
  const killBonus = tuning().xp.killBonus * (def ? killBonusMultiplier(def) : 1);
  const value = enemyXpValue(def, enemy.level);
  for (const id of ids) {
    const hero = s.units.find((u) => u.id === id) as Unit;
    const mult = levelGapMultiplier(hero.level, enemy.level);
    const amount = Math.round((killBonus * mult * value) / ids.length);
    const extra = value !== 1 ? ` x${value} value` : '';
    awards.push({ unitId: id, amount, reason: 'kill', detail: `${enemy.name} down: ${killBonus} split ${ids.length} ways x${mult}${extra}` });
  }
  return awards;
}

/** Add XP to the heroes and apply level-ups. */
export function applyAwards(s: BattleState, awards: XpAward[]): LevelUpInfo[] {
  const totals = new Map<string, number>();
  for (const a of awards) totals.set(a.unitId, (totals.get(a.unitId) ?? 0) + a.amount);
  const ups: LevelUpInfo[] = [];
  for (const [id, total] of totals) {
    const u = s.units.find((v) => v.id === id);
    if (u) ups.push(...grantXp(u, total));
  }
  return ups;
}
