import { getHero, getMonster, tooWeakForXp, tuning } from '../campaign';
import { livingUnits } from './grid';
import type { BattleState, Unit, XpAward } from './types';
import { addXp, maxLevelOf } from './units';

/**
 * XP and levelling (D-207, systems-spec §1). Every number is in rules.json `xp`.
 *
 * - An action earns `works` when it works (a hit, a heal, a buff or debuff that lands) and `fails` when it misses or is
 *   resisted, plus `perPoint` per MP or Ki spent and `perExtraTarget` per extra target an area ability affects, and never
 *   more than `cap` in all. When the cap bites it trims the area bonus first, then the MP/Ki bonus, then the base.
 * - When an enemy falls, every hero who helped earns `kill.helper` (`kill.boss` for a boss). The final blow earns nothing extra.
 * - A hero below the party's highest level earns `catchUp` extra on everything: one more award, "+N catch-up".
 * - An enemy `noXpLevelGap` levels or more below a hero gives that hero nothing: no action XP, no kill XP.
 * - Levels happen after the battle (D-208): XP piles up live, `levelUp` pays it out (units.ts, drops.ts `concludeBattle`).
 */

/** One target of an action, as far as XP is concerned. */
export interface XpTarget {
  /** The foe, for a hostile action. Null for a heal, a buff, a restore, a cleanse or a zone. */
  foe: Unit | null;
  /** The action did something to it: a hit, a failed save, a heal that healed, a buff that took. */
  worked: boolean;
  /** It was affected at all (a passed save that still took half damage counts; a miss does not). */
  affected: boolean;
}

/** What one hero action did, for `actionXp`. */
export interface XpTally {
  targets: XpTarget[];
  /** The word for an action that worked: hit, heal, buff, debuff. */
  workedLabel: string;
  /** The word for one that did not: miss, resisted. */
  failedLabel: string;
  /** MP or Ki spent. */
  spent: number;
  detail: string;
}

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

/** The highest level in the hero party. */
export const partyTopLevel = (s: BattleState): number => s.units.filter((u) => u.side === 'hero').reduce((m, u) => Math.max(m, u.level), 1);

/** Whether a hero is behind the party (and so earns the catch-up bonus). Heroes at the level cap never are. */
export const isCatchingUp = (s: BattleState, hero: Pick<Unit, 'level'>): boolean => hero.level < partyTopLevel(s);

/** "MP", or "Ki" for a hero whose pool is Ki. */
export const poolLabel = (u: Unit): string => (u.kind === 'hero' && getHero(u.defId).poolName === 'Ki' ? 'Ki' : 'MP');

/** The awards for one hero action (before catch-up). Empty when the action earns nothing. */
export function actionXp(s: BattleState, actor: Unit, tally: XpTally): XpAward[] {
  if (actor.side !== 'hero') return [];
  const x = tuning().xp.action;
  // Nothing to learn from a foe far below the hero. A support action is measured against the toughest foe still up.
  const targets = tally.targets.filter((t) => (t.foe ? !tooWeakForXp(actor.level, t.foe.level) : true));
  if (targets.length === 0) return [];
  if (targets.every((t) => !t.foe)) {
    const ref = referenceEnemy(s);
    if (ref && tooWeakForXp(actor.level, ref.level)) return [];
  }
  const worked = targets.some((t) => t.worked);
  const parts: { amount: number; label: string }[] = [{ amount: worked ? x.works : x.fails, label: worked ? tally.workedLabel : tally.failedLabel }];
  if (tally.spent > 0 && x.perPoint > 0) parts.push({ amount: tally.spent * x.perPoint, label: poolLabel(actor) });
  const extra = Math.max(0, targets.filter((t) => t.affected).length - 1);
  if (extra > 0 && x.perExtraTarget > 0) parts.push({ amount: extra * x.perExtraTarget, label: 'area' });
  let over = parts.reduce((n, p) => n + p.amount, 0) - x.cap;
  for (let i = parts.length - 1; i >= 0 && over > 0; i--) {
    const cut = Math.min(parts[i].amount, over);
    parts[i].amount -= cut;
    over -= cut;
  }
  return parts.filter((p) => p.amount > 0).map((p) => ({ unitId: actor.id, amount: p.amount, reason: 'action', label: p.label, detail: tally.detail }));
}

export function recordContribution(s: BattleState, enemy: Unit, hero: Unit): void {
  if (enemy.side === hero.side) return;
  const list = (s.contributors[enemy.id] ??= []);
  if (!list.includes(hero.id)) list.push(hero.id);
}

/**
 * Kill bonus (D-207): every hero who helped earns the same, `kill.helper` or `kill.boss`, not split. "Helped" is damaging or
 * affecting the enemy during the fight, or healing or buffing, this round, an ally who did.
 */
export function killXp(s: BattleState, enemy: Unit): XpAward[] {
  const direct = s.contributors[enemy.id] ?? [];
  const set = new Set(direct);
  for (const a of s.assists) if (a.round === s.round && direct.includes(a.allyId)) set.add(a.helperId);
  const k = tuning().xp.kill;
  const amount = enemy.kind === 'monster' && getMonster(enemy.defId).boss ? k.boss : k.helper;
  const awards: XpAward[] = [];
  for (const id of set) {
    const hero = s.units.find((u) => u.id === id && u.side === 'hero');
    if (!hero || tooWeakForXp(hero.level, enemy.level)) continue;
    awards.push({ unitId: id, amount, reason: 'kill', label: 'kill', detail: `${enemy.name} down` });
  }
  return awards;
}

/** Add the catch-up award (D-207) for each hero who is behind the party: a fraction of everything it just earned. */
export function withCatchUp(s: BattleState, awards: XpAward[]): XpAward[] {
  const frac = tuning().xp.catchUp;
  if (frac <= 0) return awards;
  const totals = new Map<string, number>();
  for (const a of awards) totals.set(a.unitId, (totals.get(a.unitId) ?? 0) + a.amount);
  const out = [...awards];
  for (const [id, total] of totals) {
    const hero = s.units.find((u) => u.id === id);
    if (!hero || !isCatchingUp(s, hero)) continue;
    const bonus = Math.round(total * frac);
    if (bonus > 0) out.push({ unitId: id, amount: bonus, reason: 'catch-up', label: 'catch-up', detail: 'catch-up' });
  }
  return out;
}

/** Bank the XP on the heroes. It does not level anyone: that happens after the battle (D-208). */
export function applyAwards(s: BattleState, awards: XpAward[]): void {
  const totals = new Map<string, number>();
  for (const a of awards) totals.set(a.unitId, (totals.get(a.unitId) ?? 0) + a.amount);
  for (const [id, total] of totals) {
    const u = s.units.find((v) => v.id === id);
    if (u) addXp(u, total);
  }
}

/** A hero at the game's top level (D-237: level 4, until the user designs what comes after): XP does nothing for it. */
export function atLevelCap(u: Unit | undefined): boolean {
  return !!u && u.kind === 'hero' && u.level >= maxLevelOf(getHero(u.defId));
}

/** Finish a batch of awards: add catch-up, bank it. Returns what to report: nothing for a hero at the top level, who earns nothing. */
export function settleAwards(s: BattleState, awards: XpAward[]): XpAward[] {
  const all = withCatchUp(s, awards).filter((a) => !atLevelCap(s.units.find((v) => v.id === a.unitId)));
  applyAwards(s, all);
  return all;
}
